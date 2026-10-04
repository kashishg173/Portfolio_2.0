from fastapi import APIRouter, HTTPException

from app.clients import rag_service

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("")
async def list_projects():
    return await rag_service.list_projects()


@router.get("/{slug}")
async def get_project(slug: str):
    project = await rag_service.get_project(slug)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project
