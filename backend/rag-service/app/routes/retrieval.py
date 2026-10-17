from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.retrieval import search_documents

router = APIRouter(prefix="/internal/retrieval", tags=["retrieval"])


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)


class SearchResult(BaseModel):
    document_id: str
    title: str
    content: str
    source_type: str
    source_label: str
    project_id: str | None
    similarity: float  # 1.0 = identical, 0.0 = unrelated (cosine similarity, not distance)


@router.post("/search", response_model=list[SearchResult])
def search(request: SearchRequest, db: Session = Depends(get_db)):
    """
    Finds the portfolio_documents most relevant to the given query. Only
    approved, embedded documents are ever eligible — this is the structural
    enforcement of the strict source allow-list (an unapproved fact can
    never be retrieved or cited).
    """
    results = search_documents(db, request.query, request.top_k)

    return [
        SearchResult(
            document_id=str(r.document.id),
            title=r.document.title,
            content=r.document.content,
            source_type=r.document.source_type,
            source_label=r.document.source_label,
            project_id=str(r.document.project_id) if r.document.project_id else None,
            similarity=r.similarity,
        )
        for r in results
    ]
