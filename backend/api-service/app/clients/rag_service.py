import os

import httpx

RAG_SERVICE_URL = os.environ.get("RAG_SERVICE_URL", "http://localhost:8001")
INTERNAL_API_TOKEN = os.environ.get("INTERNAL_API_TOKEN", "")


class RagUnavailable(Exception):
    """rag-service failed or timed out."""


def _client(timeout: float = 10.0) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=RAG_SERVICE_URL,
        timeout=timeout,
        headers={"X-Internal-Token": INTERNAL_API_TOKEN},
    )


async def list_projects() -> list[dict]:
    """Calls rag-service's internal API — api-service never touches the
    database directly, keeping the two services independently deployable."""
    async with _client() as client:
        response = await client.get("/internal/portfolio/projects")
        response.raise_for_status()
        return response.json()


async def get_project(slug: str) -> dict | None:
    async with _client() as client:
        response = await client.get(f"/internal/portfolio/projects/{slug}")
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()


async def chat(message: str, top_k: int = 5) -> dict:
    """Proxies to rag-service's public /chat endpoint. Note: /chat itself is
    not under /internal/ since it's rag-service's own public-facing route,
    but the frontend still goes through api-service for it, same as
    projects, to keep one consistent entry point."""
    try:
        async with _client(timeout=30.0) as client:
            response = await client.post("/chat", json={"message": message, "top_k": top_k})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        raise RagUnavailable(str(exc)) from exc
