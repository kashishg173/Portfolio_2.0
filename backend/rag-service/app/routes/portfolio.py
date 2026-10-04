import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Project

router = APIRouter(prefix="/internal/portfolio", tags=["portfolio"])


def _project_to_dict(project: Project) -> dict:
    return {
        "id": str(project.id),
        "slug": project.slug,
        "name": project.name,
        "summary": project.summary,
        "architecture_notes": project.architecture_notes,
        "tradeoffs": project.tradeoffs,
        "tech_stack": project.tech_stack,
        "github_url": project.github_url,
        "demo_url": project.demo_url,
        "is_featured": project.is_featured,
        "display_order": project.display_order,
    }


@router.get("/projects")
def list_projects(db: Session = Depends(get_db)):
    """
    Internal endpoint — called by api-service only, not exposed publicly
    through the frontend-facing gateway. Returns projects for the Projects
    section / Project Explorer.
    """
    projects = db.scalars(select(Project).order_by(Project.display_order)).all()
    return [_project_to_dict(p) for p in projects]


@router.get("/projects/{slug}")
def get_project(slug: str, db: Session = Depends(get_db)):
    project = db.scalar(select(Project).where(Project.slug == slug))
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return _project_to_dict(project)
