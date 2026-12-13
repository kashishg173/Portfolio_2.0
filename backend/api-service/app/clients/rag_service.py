import asyncio
import os

import httpx

from app.clients.gcp_auth import id_token_headers

RAG_SERVICE_URL = os.environ.get("RAG_SERVICE_URL", "http://localhost:8001")
INTERNAL_API_TOKEN = os.environ.get("INTERNAL_API_TOKEN", "")
if not INTERNAL_API_TOKEN:
    raise RuntimeError("INTERNAL_API_TOKEN is not set — refusing to start without service auth.")


class RagUnavailable(Exception):
    """rag-service failed or timed out."""


async def _client(timeout: float = 10.0) -> httpx.AsyncClient:
    # Minting/refreshing the Google ID token is blocking I/O (about once an
    # hour), so it runs off the event loop.
    id_headers = await asyncio.to_thread(id_token_headers, RAG_SERVICE_URL)
    return httpx.AsyncClient(
        base_url=RAG_SERVICE_URL,
        timeout=timeout,
        headers={"X-Internal-Token": INTERNAL_API_TOKEN, **id_headers},
    )


async def list_projects() -> list[dict]:
    """Calls rag-service's internal API — api-service never touches the
    database directly, keeping the two services independently deployable."""
    try:
        async with await _client(timeout=45.0) as client:
            response = await client.get("/internal/portfolio/projects")
            response.raise_for_status()
            return response.json()
    except Exception as exc:  # network errors, bad status, or ID-token failure
        raise RagUnavailable(str(exc)) from exc


async def chat(message: str, top_k: int = 5) -> dict:
    """Proxies to rag-service's public /chat endpoint. Note: /chat itself is
    not under /internal/ since it's rag-service's own public-facing route,
    but the frontend still goes through api-service for it, same as
    projects, to keep one consistent entry point."""
    try:
        async with await _client(timeout=55.0) as client:
            response = await client.post("/chat", json={"message": message, "top_k": top_k})
            response.raise_for_status()
            return response.json()
    except Exception as exc:  # network errors, bad status, or ID-token failure
        raise RagUnavailable(str(exc)) from exc
