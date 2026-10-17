from fastapi import APIRouter
from pydantic import BaseModel

from app.services.llm import generate_answer

router = APIRouter(prefix="/internal/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    question: str
    context_chunks: list[str]


class GenerateResponse(BaseModel):
    answer: str


@router.post("", response_model=GenerateResponse)
def generate(request: GenerateRequest):
    """
    Internal endpoint — called by rag-service only. This is the single place
    in the system that talks to the LLM provider. When Pub/Sub decoupling is
    added later (see docs/build-plan.md), this synchronous HTTP call is what
    gets replaced by a queue consumer — the generate_answer() logic itself
    does not need to change.
    """
    answer = generate_answer(question=request.question, context_chunks=request.context_chunks)
    return GenerateResponse(answer=answer)
