import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Project, PortfolioDocument
from app.security import require_admin_routes

router = APIRouter(prefix="/internal/portfolio", tags=["portfolio"])
_admin = [Depends(require_admin_routes)]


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


def _document_to_dict(doc: PortfolioDocument) -> dict:
    return {
        "id": str(doc.id),
        "source_type": doc.source_type,
        "source_label": doc.source_label,
        "project_id": str(doc.project_id) if doc.project_id else None,
        "title": doc.title,
        "content": doc.content,
        "has_embedding": doc.embedding is not None,
        "is_approved": doc.is_approved,
        "version": doc.version,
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


class ProjectUpsertRequest(BaseModel):
    slug: str
    name: str
    summary: str
    architecture_notes: str | None = None
    tradeoffs: str | None = None
    tech_stack: list[str] = []
    github_url: str | None = None
    demo_url: str | None = None
    is_featured: bool = False
    display_order: int = 0

    @field_validator("github_url", "demo_url")
    @classmethod
    def _https_only(cls, value: str | None) -> str | None:
        """Links are rendered as clickable hrefs on the public site, so only
        plain https:// URLs are allowed — never javascript:, data:, etc."""
        if value in (None, ""):
            return None
        if not value.lower().startswith("https://") or any(c.isspace() for c in value):
            raise ValueError("must be an https:// URL")
        return value


@router.put("/projects", dependencies=_admin)
def upsert_project(request: ProjectUpsertRequest, db: Session = Depends(get_db)):
    """
    Admin-only content ingestion endpoint (upsert by slug) — this is what lets
    portfolio material be updated without changing application code, per the
    original requirements. Called by scripts/seed_portfolio.py, not by any
    public-facing caller.
    """
    project = db.scalar(select(Project).where(Project.slug == request.slug))
    if project is None:
        project = Project(**request.model_dump())
        db.add(project)
        created = True
    else:
        for key, value in request.model_dump().items():
            setattr(project, key, value)
        created = False
    db.commit()
    db.refresh(project)
    return {"created": created, "project": _project_to_dict(project)}


class DocumentUpsertRequest(BaseModel):
    source_type: str
    source_label: str
    title: str
    content: str
    project_slug: str | None = None


@router.put("/documents", dependencies=_admin)
def upsert_document(request: DocumentUpsertRequest, db: Session = Depends(get_db)):
    """Upsert by title. Clears any existing embedding on content change, so
    embed_documents.py's "WHERE embedding IS NULL" picks it back up."""
    project_id = None
    if request.project_slug:
        project = db.scalar(select(Project).where(Project.slug == request.project_slug))
        if project is None:
            raise HTTPException(status_code=404, detail=f"Project not found: {request.project_slug}")
        project_id = project.id

    doc = db.scalar(select(PortfolioDocument).where(PortfolioDocument.title == request.title))
    if doc is None:
        doc = PortfolioDocument(
            source_type=request.source_type,
            source_label=request.source_label,
            title=request.title,
            content=request.content,
            project_id=project_id,
        )
        db.add(doc)
        created = True
    else:
        content_changed = doc.content != request.content
        doc.source_type = request.source_type
        doc.source_label = request.source_label
        doc.content = request.content
        doc.project_id = project_id
        if content_changed:
            doc.embedding = None
        created = False
    db.commit()
    db.refresh(doc)
    return {"created": created, "document": _document_to_dict(doc)}


@router.get("/documents", dependencies=_admin)
def list_documents(db: Session = Depends(get_db)):
    """Lists every document, regardless of embedding status — used for admin/
    cleanup tooling (e.g. finding orphaned rows after a title rename in
    scripts/seed_portfolio.py) without needing direct DB access."""
    docs = db.scalars(select(PortfolioDocument).order_by(PortfolioDocument.title)).all()
    return [_document_to_dict(d) for d in docs]


@router.get("/documents/unembedded", dependencies=_admin)
def list_unembedded_documents(db: Session = Depends(get_db)):
    """Used by embed_documents.py to find rows needing a fresh embedding,
    without that script needing its own direct DB session."""
    docs = db.scalars(select(PortfolioDocument).where(PortfolioDocument.embedding.is_(None))).all()
    return [_document_to_dict(d) for d in docs]


@router.delete("/projects/{slug}", dependencies=_admin)
def delete_project(slug: str, db: Session = Depends(get_db)):
    """Deletes a project by slug. Used when a project is renamed (its slug
    changes, so the upsert creates a new row and the old one must go).
    Documents that pointed at it are kept, with their project link cleared."""
    project = db.scalar(select(Project).where(Project.slug == slug))
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
    return {"ok": True}


@router.delete("/documents/{document_id}", dependencies=_admin)
def delete_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    """Deletes a document by id — used for cleaning up orphaned rows left
    behind when a seed script renames a title (upsert-by-title can't detect
    that as the same row, so the old-titled row is otherwise never removed)."""
    doc = db.get(PortfolioDocument, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return {"ok": True}


class EmbeddingUpdateRequest(BaseModel):
    embedding: list[float]


@router.put("/documents/{document_id}/embedding", dependencies=_admin)
def set_document_embedding(document_id: uuid.UUID, request: EmbeddingUpdateRequest, db: Session = Depends(get_db)):
    doc = db.get(PortfolioDocument, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.embedding = request.embedding
    db.commit()
    return {"ok": True}
