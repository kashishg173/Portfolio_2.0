"""
Abuse and cost protection for the public chat endpoint.

Layers, cheapest first:
  1. input size limit (pydantic, in routes/chat.py)
  2. answer cache       — repeat questions never reach the LLM
  3. bot check          — Cloudflare Turnstile token, verified server-side
  4. per-IP rate limit  — N per minute and per day
The global daily Gemini budget lives in llm-worker-service, the only
service that talks to Gemini.
"""

import hashlib
import ipaddress
import json
import os
import re
from datetime import datetime, timezone

import httpx
import redis.asyncio as redis
from fastapi import HTTPException, Request

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
RATE_LIMIT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "3"))
RATE_LIMIT_PER_DAY = int(os.environ.get("RATE_LIMIT_PER_DAY", "10"))
# How many trusted proxies append to X-Forwarded-For. 0 = use the socket
# peer (local / direct). Cloud Run = 1 (Google's front end appends the real
# client IP as the LAST entry; earlier entries are client-supplied and
# spoofable, so they are never trusted).
TRUSTED_PROXY_COUNT = int(os.environ.get("TRUSTED_PROXY_COUNT", "0"))
TURNSTILE_SECRET_KEY = os.environ.get("TURNSTILE_SECRET_KEY", "")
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
        return raw
    if ip.version == 6:
        return str(ipaddress.ip_network(f"{ip}/64", strict=False))
    return str(ip)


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


async def verify_turnstile(token: str | None, ip: str) -> None:
    """Rejects requests without a valid, unused Turnstile token. Disabled
    only when no secret is configured."""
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
        raise HTTPException(status_code=503, detail="Couldn't verify the request right now — please try again.")
    if not result.get("success"):
        raise HTTPException(status_code=403, detail="Human check failed — please refresh the page and try again.")


async def remaining_today(ip: str) -> int | None:
    """Questions this visitor has left today (None if Redis is unreachable)."""
    try:
        used = await _redis.get(f"rl:d:{ip}:{datetime.now(timezone.utc):%Y%m%d}")
    except redis.RedisError:
        return None
    return max(0, RATE_LIMIT_PER_DAY - int(used or 0))


async def enforce_rate_limit(ip: str) -> int:
    """Returns how many questions the visitor has left today."""
    """Fixed-window counters per minute and per UTC day. Fails CLOSED: if
    Redis is down we can't count, so we refuse rather than risk cost."""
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
        raise HTTPException(status_code=503, detail="The assistant is temporarily unavailable — please try again shortly.")
    if per_day > RATE_LIMIT_PER_DAY:
        raise HTTPException(
            status_code=429,
            detail=f"You've reached today's limit of {RATE_LIMIT_PER_DAY} questions. Please come back tomorrow, or reach Kashish via the Contact section.",
        )
    if per_minute > RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=429,
            detail="You're asking a little fast — please wait a minute and try again.",
            headers={"Retry-After": "60"},
        )
    return max(0, RATE_LIMIT_PER_DAY - per_day)
