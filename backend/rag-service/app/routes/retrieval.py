from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import PortfolioDocument
from app.services.embeddings import embed_text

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
    Finds the portfolio_documents most relevant to the given query, using
    pgvector cosine distance. Only approved, embedded documents are ever
    eligible — this is the structural enforcement of the strict source
    allow-list (an unapproved fact can never be retrieved or cited).
    """
    query_vector = embed_text(request.query)

    distance = PortfolioDocument.embedding.cosine_distance(query_vector)

    rows = db.execute(
        select(PortfolioDocument, distance.label("distance"))
        .where(PortfolioDocument.is_approved.is_(True))
        .where(PortfolioDocument.embedding.is_not(None))
        .order_by(distance)
        .limit(request.top_k)
    ).all()

    return [
        SearchResult(
            document_id=str(doc.id),
            title=doc.title,
            content=doc.content,
            source_type=doc.source_type,
            source_label=doc.source_label,
            project_id=str(doc.project_id) if doc.project_id else None,
            # pgvector gives cosine DISTANCE (0 = identical, 2 = opposite);
            # convert to a similarity score (1 = identical) which is more
            # intuitive to read and to show to a caller/UI later.
            similarity=1 - distance_value,
        )
        for doc, distance_value in rows
    ]
