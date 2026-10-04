import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, Float, Boolean, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class EvalQuestion(Base):
    """
    A curated evaluation question with its expected answer/source, used for
    the retrieval-metrics regression suite (50+ questions requirement) and
    the safety regression corpus (prompt-injection / harmful-content cases).
    """

    __tablename__ = "eval_questions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    category: Mapped[str] = mapped_column(String(50), nullable=False)  # qa | retrieval | safety | injection
    question: Mapped[str] = mapped_column(Text, nullable=False)
    expected_answer: Mapped[str | None] = mapped_column(Text)
    expected_source_ids: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)  # portfolio_documents.id refs

    # For safety/injection cases: whether the correct behavior is a refusal.
    expect_refusal: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EvalRun(Base):
    """One execution of the eval suite against a given retrieval/prompt config,
    so retrieval experiments (baseline vs improved) are comparable over time."""

    __tablename__ = "eval_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    label: Mapped[str] = mapped_column(String(200), nullable=False)  # e.g. "baseline-vector", "hybrid-retrieval"
    pass_rate: Mapped[float | None] = mapped_column(Float)
    avg_latency_ms: Mapped[float | None] = mapped_column(Float)
    notes: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
