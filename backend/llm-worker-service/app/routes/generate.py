from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.security import consume_daily_budget, require_internal_token
from app.services.llm import LLMError, generate_answer

router = APIRouter(
    prefix="/internal/generate",
    tags=["generate"],
    dependencies=[Depends(require_internal_token)],
)


class GenerateRequest(BaseModel):
    # Bounded so even a compromised caller can't send a huge (expensive) prompt.
    question: str = Field(min_length=1, max_length=500)
    context_chunks: list[str] = Field(max_length=10)


class GenerateResponse(BaseModel):
    answer: str


@router.post("", response_model=GenerateResponse)
def generate(request: GenerateRequest):
    """
    Internal endpoint — called by rag-service only. This is the single place
    in the system that talks to the LLM provider, so the daily budget is
    enforced here: nothing can reach Gemini without passing it.
    """
    consume_daily_budget()
    try:
        answer = generate_answer(question=request.question, context_chunks=request.context_chunks)
    except LLMError:
        raise HTTPException(status_code=502, detail="llm_unavailable")
    return GenerateResponse(answer=answer)
