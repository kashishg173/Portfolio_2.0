"""
Abuse and cost protection for the public API.

Layers, cheapest first:
  1. request size cap       — main.py middleware, before any body is read
  2. in-memory flood limit  — per instance, per IP; rejects floods without
                              touching Redis (protects the Upstash quota)
  3. input size limit       — pydantic, in routes/chat.py
  4. answer cache           — repeat questions never reach the LLM
  5. bot check              — Cloudflare Turnstile token, verified server-side
  6. per-IP question limit  — N per minute and per day, in Redis
The global daily Gemini budget lives in llm-worker-service, the only
service that talks to Gemini.
"""

import hashlib
import ipaddress
import json
import logging
import os
import re
import time
from datetime import datetime, timezone

import httpx
import redis.asyncio as redis
from fastapi import HTTPException, Request

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
RATE_LIMIT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "3"))
RATE_LIMIT_PER_DAY = int(os.environ.get("RATE_LIMIT_PER_DAY", "10"))
# Per-instance flood caps (in memory, no Redis). Generous for humans: a page
# view makes 1-2 project calls; chat is further limited by the Redis limits.
READ_LIMIT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_READS_PER_MINUTE", "120"))
CHAT_FLOOD_LIMIT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_CHAT_FLOOD_PER_MINUTE", "20"))
# How many trusted proxies append to X-Forwarded-For. 0 = use the socket
# peer (local / direct). Cloud Run: verify with DEPLOY.md step 10b. Entries
# a client wrote themselves are never trusted.
TRUSTED_PROXY_COUNT = int(os.environ.get("TRUSTED_PROXY_COUNT", "0"))
TURNSTILE_SECRET_KEY = os.environ.get("TURNSTILE_SECRET_KEY", "")
# Optional: only accept Turnstile tokens solved on these hostnames (comma-
# separated), e.g. "myproject-ai-infra.web.app,myproject-ai-infra.firebaseapp.com".
TURNSTILE_HOSTNAMES = {
    h.strip().lower() for h in os.environ.get("TURNSTILE_EXPECTED_HOSTNAMES", "").split(",") if h.strip()
}
# Set to 1 briefly after deploying to log how the client IP was resolved
# (see DEPLOY.md "Confirm client IP detection"); leave off otherwise.
DEBUG_CLIENT_IP = os.environ.get("DEBUG_CLIENT_IP") == "1"
_log = logging.getLogger("uvicorn.error")
# Bump to invalidate every cached answer (e.g. after re-seeding content).
CACHE_VERSION = os.environ.get("CACHE_VERSION", "1")
CACHE_TTL_SECONDS = int(os.environ.get("CACHE_TTL_SECONDS", str(7 * 24 * 3600)))

TURNSTILE_VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"

_redis = redis.Redis.from_url(REDIS_URL, socket_timeout=2, socket_connect_timeout=2)


def client_ip(request: Request) -> str:
    """Rate-limit identity. IPv6 is bucketed per /64, because one user
    typically controls a whole /64 and could otherwise rotate addresses."""
    raw = request.client.host if request.client else "unknown"
    if TRUSTED_PROXY_COUNT > 0:
        hops = [h.strip() for h in request.headers.get("x-forwarded-for", "").split(",") if h.strip()]
        if len(hops) >= TRUSTED_PROXY_COUNT:
            raw = hops[-TRUSTED_PROXY_COUNT]
    try:
        ip = ipaddress.ip_address(raw)
    except ValueError:
        return "invalid"  # never let arbitrary header text become a key
    resolved = str(ipaddress.ip_network(f"{ip}/64", strict=False)) if ip.version == 6 else str(ip)
    if DEBUG_CLIENT_IP:
        _log.warning(
            "client_ip=%s socket_peer=%s x_forwarded_for=%r trusted_hops=%s",
            resolved,
            request.client.host if request.client else None,
            request.headers.get("x-forwarded-for"),
            TRUSTED_PROXY_COUNT,
        )
    return resolved


# ───────── in-memory flood limiter (no Redis) ─────────

class MemoryLimiter:
    """Fixed one-minute window per IP, held in this instance's memory.

    Runs before anything touches Redis, so a flood costs no Upstash
    commands and no database work. Per instance only — with Cloud Run capped
    at 2 instances, the effective limit is at most double, which is fine for
    a flood guard. Memory is bounded: counters reset every minute and the
    table is capped."""

    MAX_TRACKED_IPS = 50_000

    def __init__(self, per_minute: int):
        self.per_minute = per_minute
        self._window = 0
        self._counts: dict[str, int] = {}

    def hit(self, ip: str) -> None:
        window = int(time.time() // 60)
        if window != self._window or len(self._counts) > self.MAX_TRACKED_IPS:
            self._window, self._counts = window, {}
        count = self._counts.get(ip, 0) + 1
        self._counts[ip] = count
        if count > self.per_minute:
            raise HTTPException(status_code=429, detail="Too many requests: please slow down.", headers={"Retry-After": "60"})


read_limiter = MemoryLimiter(READ_LIMIT_PER_MINUTE)
chat_flood_limiter = MemoryLimiter(CHAT_FLOOD_LIMIT_PER_MINUTE)


# ───────── chat answer cache (Redis, shared across instances) ─────────

def _cache_key(message: str) -> str:
    normalized = re.sub(r"\s+", " ", message.lower()).strip().rstrip("?!. ")
    digest = hashlib.sha256(normalized.encode()).hexdigest()
    return f"chat:cache:v{CACHE_VERSION}:{digest}"


async def cache_get(message: str) -> dict | None:
    try:
        hit = await _redis.get(_cache_key(message))
    except redis.RedisError:
        return None  # cache is an optimisation; a miss is safe
    return json.loads(hit) if hit else None


async def cache_set(message: str, response: dict) -> None:
    try:
        await _redis.set(_cache_key(message), json.dumps(response), ex=CACHE_TTL_SECONDS)
    except redis.RedisError:
        pass


# ───────── shared JSON cache for public reads (Redis) ─────────

SHARED_KEEP_SECONDS = 7 * 24 * 3600  # stale copies kept a week as an outage fallback


async def shared_get(name: str):
    try:
        hit = await _redis.get(f"api:shared:v{CACHE_VERSION}:{name}")
    except redis.RedisError:
        return None
    return json.loads(hit) if hit else None


async def shared_set(name: str, value) -> None:
    try:
        await _redis.set(f"api:shared:v{CACHE_VERSION}:{name}", json.dumps(value), ex=SHARED_KEEP_SECONDS)
    except redis.RedisError:
        pass


# ───────── bot check ─────────

async def verify_turnstile(token: str | None, ip: str) -> None:
    """Rejects requests without a valid, unused Turnstile token solved on
    our own site. Disabled only when no secret is configured (local dev)."""
    if not TURNSTILE_SECRET_KEY:
        return
    if not token:
        raise HTTPException(status_code=403, detail="Please complete the human check and try again.")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            result = (
                await client.post(
                    TURNSTILE_VERIFY_URL,
                    data={"secret": TURNSTILE_SECRET_KEY, "response": token, "remoteip": ip},
                )
            ).json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=503, detail="Couldn't verify the request right now: please try again.")
    if not result.get("success"):
        raise HTTPException(status_code=403, detail="Human check failed: please refresh the page and try again.")
    if TURNSTILE_HOSTNAMES and str(result.get("hostname", "")).lower() not in TURNSTILE_HOSTNAMES:
        raise HTTPException(status_code=403, detail="Human check failed: please refresh the page and try again.")


# ───────── per-visitor question limits (Redis) ─────────

async def remaining_today(ip: str) -> int | None:
    """Questions this visitor has left today (None if Redis is unreachable)."""
    try:
        used = await _redis.get(f"rl:d:{ip}:{datetime.now(timezone.utc):%Y%m%d}")
    except redis.RedisError:
        return None
    return max(0, RATE_LIMIT_PER_DAY - int(used or 0))


async def enforce_rate_limit(ip: str) -> int:
    """Fixed-window counters per minute and per UTC day; returns how many
    questions the visitor has left today. Fails CLOSED: if Redis is down we
    can't count, so we refuse rather than risk cost."""
    now = datetime.now(timezone.utc)
    minute_key = f"rl:m:{ip}:{now:%Y%m%d%H%M}"
    day_key = f"rl:d:{ip}:{now:%Y%m%d}"
    try:
        pipe = _redis.pipeline()
        pipe.incr(minute_key)
        pipe.expire(minute_key, 60)
        pipe.incr(day_key)
        pipe.expire(day_key, 24 * 3600)
        per_minute, _, per_day, _ = await pipe.execute()
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="The assistant is temporarily unavailable: please try again shortly.")
    if per_day > RATE_LIMIT_PER_DAY:
        raise HTTPException(
            status_code=429,
            detail=f"You've reached today's limit of {RATE_LIMIT_PER_DAY} questions. Please come back tomorrow, or reach Kashish via the Contact section.",
        )
    if per_minute > RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=429,
            detail="You're asking a little fast: please wait a minute and try again.",
            headers={"Retry-After": "60"},
        )
    return max(0, RATE_LIMIT_PER_DAY - per_day)
