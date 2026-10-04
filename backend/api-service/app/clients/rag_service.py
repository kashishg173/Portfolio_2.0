import os

import httpx

RAG_SERVICE_URL = os.environ.get("RAG_SERVICE_URL", "http://localhost:8001")


async def list_projects() -> list[dict]:
    """Calls rag-service's internal API — api-service never touches the
    database directly, keeping the two services independently deployable."""
    async with httpx.AsyncClient(base_url=RAG_SERVICE_URL) as client:
        response = await client.get("/internal/portfolio/projects")
        response.raise_for_status()
        return response.json()


async def get_project(slug: str) -> dict | None:
    async with httpx.AsyncClient(base_url=RAG_SERVICE_URL) as client:
        response = await client.get(f"/internal/portfolio/projects/{slug}")
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
