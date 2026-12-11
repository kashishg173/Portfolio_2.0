"""
Service-to-service auth and the global daily LLM budget.

Duplicated (not imported) in each service, matching the "no shared package
between services" rule — every service stays independently deployable.
"""

import hmac
import os
from datetime import datetime, timezone

import redis
from fastapi import Header, HTTPException

INTERNAL_API_TOKEN = os.environ.get("INTERNAL_API_TOKEN", "")
# Fail CLOSED: a missing secret must stop the service from starting, never
# silently disable auth.
if not INTERNAL_API_TOKEN:
    raise RuntimeError("INTERNAL_API_TOKEN is not set — refusing to start without service auth.")
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
# Hard ceiling on Gemini calls per UTC day, across ALL visitors. This is the
# backstop if per-IP limits are bypassed (many IPs, bot farms).
DAILY_LLM_BUDGET = int(os.environ.get("DAILY_LLM_BUDGET", "30"))

_redis = redis.Redis.from_url(REDIS_URL, socket_timeout=2, socket_connect_timeout=2)


def require_internal_token(x_internal_token: str = Header(default="")) -> None:
    """Only rag-service may call this service."""
    if not hmac.compare_digest(x_internal_token, INTERNAL_API_TOKEN):
        raise HTTPException(status_code=401, detail="unauthorized")


def consume_daily_budget() -> None:
    """Counts one Gemini call against today's budget, refusing once spent.
    Fails CLOSED: if Redis is unreachable we can't count, so we don't call
    the paid API at all."""
    key = f"llm:calls:{datetime.now(timezone.utc):%Y-%m-%d}"
    try:
        pipe = _redis.pipeline()
        pipe.incr(key)
        pipe.expire(key, 2 * 24 * 3600)
        used, _ = pipe.execute()
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="budget_unavailable")
    if used > DAILY_LLM_BUDGET:
        raise HTTPException(status_code=429, detail="daily_budget_exhausted")
