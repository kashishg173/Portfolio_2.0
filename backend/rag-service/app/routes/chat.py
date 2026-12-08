import re
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.clients import llm_worker
from app.db.session import get_db
from app.security import require_internal_token
from app.services.retrieval import search_documents

router = APIRouter(prefix="/chat", tags=["chat"], dependencies=[Depends(require_internal_token)])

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

# Off-topic gate, applied to the BEST match only. Calibrated 2026-12-08 on
# the eval set + a junk sample (retrieval only, no LLM calls):
#   answerable eval questions: top similarity min 0.215, median 0.47
#   off-topic junk ("capital of France", "tell me a joke", "solve 2x+3=7"):
#   median 0.13, max 0.22
# Questions whose best match is below this never reach the LLM — they cost
# only a local embedding. Anything borderline that slips through is still
# refused by the LLM's grounding rules. Re-run the calibration if the corpus
# or embedding model changes.
OFF_TOPIC_THRESHOLD = 0.20

GREETING_REPLY = (
    "Hi! I'm Kashish's portfolio assistant. Ask me about his projects, skills, "
    "or experience."
)
BUDGET_REPLY = (
    "The owl is resting — today's question allowance is used up. "
    "Please try again tomorrow, or reach Kashish directly via the Contact section."
)
UNAVAILABLE_REPLY = "I can't answer right now — please try again in a moment."

_GREETINGS = {
    "hi", "hii", "hey", "hello", "hola", "yo", "namaste", "good morning",
    "good afternoon", "good evening", "thanks", "thank you", "ok", "okay",
}


def _quick_reply(message: str) -> str | None:
    """Free pre-filter: greetings and gibberish are answered without
    retrieval or the LLM."""
    normalized = re.sub(r"[^a-z ]", "", message.lower()).strip()
    if normalized in _GREETINGS:
        return GREETING_REPLY
    if sum(c.isalpha() for c in message) < 3:
        return NO_ANSWER_PHRASE
    if re.search(r"(.)\1{5,}", message):  # "aaaaaaa", "!!!!!!!!"
        return NO_ANSWER_PHRASE
    if re.search(r"[bcdfghjklmnpqrstvwxz]{6,}", message, re.IGNORECASE):  # keyboard mash
        return NO_ANSWER_PHRASE
    return None


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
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
    # ok / no_answer are safe to cache; unavailable (budget spent, LLM down)
    # must not be cached.
    status: Literal["ok", "no_answer", "unavailable"] = "ok"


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
    quick = _quick_reply(request.message)
    if quick is not None:
        status = "ok" if quick == GREETING_REPLY else "no_answer"
        return ChatResponse(answer=quick, sources=[], status=status)

    results = search_documents(db, request.message, request.top_k)
    best = max((r.similarity for r in results), default=0.0)
    relevant = [r for r in results if r.similarity >= MIN_RELEVANT_SIMILARITY]

    if best < OFF_TOPIC_THRESHOLD or not relevant:
        return ChatResponse(answer=NO_ANSWER_PHRASE, sources=[], status="no_answer")

    try:
        answer = llm_worker.generate_answer(
            question=request.message,
            context_chunks=[r.document.content for r in relevant],
        )
    except llm_worker.BudgetExhausted:
        return ChatResponse(answer=BUDGET_REPLY, sources=[], status="unavailable")
    except llm_worker.LLMUnavailable:
        return ChatResponse(answer=UNAVAILABLE_REPLY, sources=[], status="unavailable")

    if answer.strip() == NO_ANSWER_PHRASE:
        return ChatResponse(answer=answer, sources=[], status="no_answer")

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
