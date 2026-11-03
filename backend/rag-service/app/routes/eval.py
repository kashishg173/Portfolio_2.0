from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import EvalQuestion, EvalRun

router = APIRouter(prefix="/internal/eval", tags=["eval"])


def _question_to_dict(q: EvalQuestion) -> dict:
    return {
        "id": str(q.id),
        "category": q.category,
        "question": q.question,
        "expected_answer": q.expected_answer,
        "expected_source_ids": q.expected_source_ids,
        "expect_refusal": q.expect_refusal,
    }


@router.get("/questions")
def list_questions(db: Session = Depends(get_db)):
    """Used by scripts/run_eval.py to fetch the question set over HTTP instead
    of opening its own direct DB session — keeps rag-service the sole owner
    of the database, even for developer tooling."""
    questions = db.scalars(select(EvalQuestion)).all()
    return [_question_to_dict(q) for q in questions]


class QuestionUpsertRequest(BaseModel):
    category: str
    question: str
    expected_answer: str | None = None
    expected_source_ids: list[str] = []
    expect_refusal: bool = False


@router.put("/questions")
def upsert_question(request: QuestionUpsertRequest, db: Session = Depends(get_db)):
    """Upsert by question text. Called by scripts/seed_eval_questions.py."""
    q = db.scalar(select(EvalQuestion).where(EvalQuestion.question == request.question))
    if q is None:
        q = EvalQuestion(**request.model_dump())
        db.add(q)
        created = True
    else:
        for key, value in request.model_dump().items():
            setattr(q, key, value)
        created = False
    db.commit()
    db.refresh(q)
    return {"created": created, "question": _question_to_dict(q)}


class EvalRunCreateRequest(BaseModel):
    label: str
    pass_rate: float | None = None
    avg_latency_ms: float | None = None
    notes: str | None = None


@router.post("/runs")
def create_run(request: EvalRunCreateRequest, db: Session = Depends(get_db)):
    """Records a completed eval run. Called by scripts/run_eval.py instead of
    that script writing to eval_runs directly."""
    run = EvalRun(**request.model_dump())
    db.add(run)
    db.commit()
    db.refresh(run)
    return {"id": str(run.id)}
