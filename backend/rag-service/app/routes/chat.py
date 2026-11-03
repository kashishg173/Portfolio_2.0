from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.clients import llm_worker
from app.db.session import get_db
from app.services.retrieval import search_documents

router = APIRouter(prefix="/chat", tags=["chat"])

# Must match llm-worker-service's app/services/llm.py NO_ANSWER_PHRASE exactly
# — duplicated rather than imported since the two are separate services/
# deployments with no shared package between them.
NO_ANSWER_PHRASE = "I don't have verified information for that."

# Below this similarity, a retrieved chunk is considered too weak to trust as
# grounding. INTERIM value, not properly calibrated: observed so far that a
# genuinely relevant match scores ~0.10-0.15, while a topically-similar-but-
# wrong match (e.g. same person/company mentioned, wrong fact) can score as
# high as ~0.40-0.51 with all-MiniLM-L6-v2 on this corpus — similarity alone
# does not cleanly separate "good answer" from "bad answer" for this model.
# This threshold mainly reduces token usage per request for now; it is NOT a
# reliable safety filter. Recalibrate once the evaluation dataset exists
# (see docs/build-plan.md) — more real question/answer pairs are needed
# before this number means anything precise.
MIN_RELEVANT_SIMILARITY = 0.08


class ChatRequest(BaseModel):
    message: str
    # Reverted from 3 back to 5 (2026-10-17 eval run): top_k=3 combined with
    # MIN_RELEVANT_SIMILARITY=0.08 caused several clearly-answerable eval
    # questions to be refused or matched to the wrong source — the correct
    # chunk was sometimes outside the top 3. Costs more tokens per request;
    # correctness took priority until retrieval is better calibrated.
    top_k: int = Field(default=5, ge=1, le=10)


class SourceCard(BaseModel):
    document_id: str
    title: str
    source_label: str
    similarity: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceCard]


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Synchronous, non-streaming grounded chat: retrieve relevant facts, ask
    the LLM to answer using only those facts, return the answer plus the
    source cards that back it up (Evidence Mode).

    This is deliberately the simple first version — rag-service still calls
    llm-worker-service synchronously over HTTP rather than via Pub/Sub, and
    there's no SSE streaming yet. Those are added in later steps once this
    baseline is proven to work end-to-end (see docs/build-plan.md).
    """
    results = search_documents(db, request.message, request.top_k)
    relevant = [r for r in results if r.similarity >= MIN_RELEVANT_SIMILARITY]

    if not relevant:
        return ChatResponse(answer=NO_ANSWER_PHRASE, sources=[])

    answer = llm_worker.generate_answer(
        question=request.message,
        context_chunks=[r.document.content for r in relevant],
    )

    return ChatResponse(
        answer=answer,
        sources=[
            SourceCard(
                document_id=str(r.document.id),
                title=r.document.title,
                source_label=r.document.source_label,
                similarity=r.similarity,
            )
            for r in relevant
        ],
    )
