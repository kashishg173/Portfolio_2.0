"""
Shared retrieval logic, used by both the standalone /internal/retrieval/search
endpoint (useful for testing/debugging retrieval in isolation) and the /chat
endpoint (which needs the same search as a step before calling the LLM).
"""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PortfolioDocument
from app.services.embeddings import embed_text


@dataclass
class RetrievedDocument:
    document: PortfolioDocument
    similarity: float


def search_documents(db: Session, query: str, top_k: int = 5) -> list[RetrievedDocument]:
    query_vector = embed_text(query)
    distance = PortfolioDocument.embedding.cosine_distance(query_vector)

    rows = db.execute(
        select(PortfolioDocument, distance.label("distance"))
        .where(PortfolioDocument.is_approved.is_(True))
        .where(PortfolioDocument.embedding.is_not(None))
        .order_by(distance)
        .limit(top_k)
    ).all()

    return [RetrievedDocument(document=doc, similarity=1 - distance_value) for doc, distance_value in rows]
