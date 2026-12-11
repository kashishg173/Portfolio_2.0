from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app import guards
from app.clients import rag_service

router = APIRouter(prefix="/api/chat", tags=["chat"])

MAX_MESSAGE_CHARS = 400


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    turnstile_token: str | None = Field(default=None, max_length=4096)


@router.post("")
async def chat(body: ChatRequest, request: Request):
    message = body.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Please type a question.")

    # Cached answers cost nothing, so they skip the bot check and don't
    # count against the visitor's limit (clicking the suggested questions
    # shouldn't use up anyone's allowance).
    ip = guards.client_ip(request)
    # Flood guard first (in memory): even cached answers cost a Redis read,
    # so a bot hammering one question is stopped before touching Redis.
    guards.chat_flood_limiter.hit(ip)
    cached = await guards.cache_get(message)
    if cached is not None:
        return {**cached, "remaining_today": await guards.remaining_today(ip)}

    await guards.verify_turnstile(body.turnstile_token, ip)
    remaining = await guards.enforce_rate_limit(ip)

    try:
        result = await rag_service.chat(message)
    except rag_service.RagUnavailable:
        raise HTTPException(status_code=503, detail="I can't answer right now — please try again in a moment.")

    if result.get("status") in ("ok", "no_answer"):
        await guards.cache_set(message, result)
    # Per-visitor, so added after caching (the cache is shared by everyone).
    return {**result, "remaining_today": remaining}
