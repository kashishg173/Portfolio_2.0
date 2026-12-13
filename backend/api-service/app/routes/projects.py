import time

from fastapi import APIRouter, HTTPException, Request, Response

from app import guards
from app.clients import rag_service

router = APIRouter(prefix="/api/projects", tags=["projects"])

# Browsers may reuse the response briefly, so repeat navigation costs nothing.
BROWSER_CACHE = "public, max-age=60"
# Layered cache, fastest first:
#   1. this instance's memory (10 min)   -> no Redis, no backend call
#   2. Redis, shared by all instances    -> survives cold starts, so a fresh
#      api-service instance never has to wake rag-service (which can take
#      ~50 s to start) just to show the project list
#   3. rag-service                       -> only when Redis has nothing fresh
#   4. the last good copy (stale)        -> if rag-service is down or slow
# Content changes (re-seeding) are picked up by bumping CACHE_VERSION, which
# changes the Redis key; otherwise Redis refreshes from rag-service daily.
MEMORY_TTL_SECONDS = 600
SHARED_FRESH_SECONDS = 24 * 3600

_memory: dict = {"projects": None, "at": 0.0}


async def _all_projects(request: Request) -> list[dict]:
    guards.read_limiter.hit(guards.client_ip(request))
    now = time.time()
    if _memory["projects"] is not None and now - _memory["at"] < MEMORY_TTL_SECONDS:
        return _memory["projects"]

    shared = await guards.shared_get("projects")  # {"at": ..., "projects": [...]} or None
    if shared and now - shared["at"] < SHARED_FRESH_SECONDS:
        _memory.update(projects=shared["projects"], at=now)
        return shared["projects"]

    try:
        projects = await rag_service.list_projects()
    except rag_service.RagUnavailable:
        stale = (shared or {}).get("projects") or _memory["projects"]
        if stale is None:
            raise HTTPException(status_code=503, detail="Projects are temporarily unavailable: please try again shortly.")
        return stale  # last good copy beats an error page
    _memory.update(projects=projects, at=now)
    await guards.shared_set("projects", {"at": now, "projects": projects})
    return projects


@router.get("")
async def list_projects(request: Request, response: Response):
    projects = await _all_projects(request)
    response.headers["Cache-Control"] = BROWSER_CACHE
    return projects


@router.get("/{slug}")
async def get_project(slug: str, request: Request, response: Response):
    # Served from the cached list: random slugs can't cause database reads.
    for project in await _all_projects(request):
        if project["slug"] == slug:
            response.headers["Cache-Control"] = BROWSER_CACHE
            return project
    raise HTTPException(status_code=404, detail="Project not found")
