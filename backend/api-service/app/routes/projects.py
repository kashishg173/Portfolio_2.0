import time

from fastapi import APIRouter, HTTPException, Request, Response

from app import guards
from app.clients import rag_service

router = APIRouter(prefix="/api/projects", tags=["projects"])

# Browsers may reuse the response briefly, so repeat navigation costs nothing.
BROWSER_CACHE = "public, max-age=60"
# Held in this instance's memory: with at most 2 instances, rag-service and
# the database see about 2 requests per TTL no matter how heavy the traffic,
# and no Redis commands are spent on project pages at all. A deploy or env
# change (new revision) starts fresh, so content updates show up then.
CACHE_TTL_SECONDS = 600

_cache: dict = {"projects": None, "at": 0.0}


async def _all_projects(request: Request) -> list[dict]:
    guards.read_limiter.hit(guards.client_ip(request))
    if _cache["projects"] is None or time.time() - _cache["at"] > CACHE_TTL_SECONDS:
        try:
            _cache["projects"] = await rag_service.list_projects()
        except rag_service.RagUnavailable:
            if _cache["projects"] is None:
                raise HTTPException(status_code=503, detail="Projects are temporarily unavailable — please try again shortly.")
            # serve the last good copy rather than failing
        else:
            _cache["at"] = time.time()
    return _cache["projects"]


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
