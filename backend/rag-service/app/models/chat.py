import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String, Text, Integer, DateTime, Float, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ChatSession(Base):
    """One visitor's chat session with Ask Kashish. No login exists, so a
    session is identified by a client-generated/cookie id, not a user account."""

    __tablename__ = "chat_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    client_ref: Mapped[str] = mapped_column(String(200), nullable=False)  # cookie/anon id, not PII
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    messages: Mapped[list["ChatMessage"]] = relationship(back_populates="session")


class ChatMessage(Base):
    """
    A single turn in a conversation. Mirrors the PII/non-PII retention split
    from the Daisy spec: message text is the sensitive part and is the only
    field that should ever be subject to opt-out / retention deletion.
    """

    __tablename__ = "chat_messages"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False
    )

    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant
    content: Mapped[str | None] = mapped_column(Text)  # nullable: cleared on opt-out per privacy policy

    # Non-PII operational metrics — retained even if `content` is cleared.
    token_count: Mapped[int | None] = mapped_column(Integer)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    cache_hit: Mapped[bool | None] = mapped_column()
    retrieval_confidence: Mapped[float | None] = mapped_column(Float)
    safety_outcome: Mapped[str | None] = mapped_column(String(50))  # ok | refused_out_of_domain | blocked_injection

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session: Mapped["ChatSession"] = relationship(back_populates="messages")
    citations: Mapped[list["MessageCitation"]] = relationship(back_populates="message")


class MessageCitation(Base):
    """Links an assistant message to the portfolio_documents it was grounded
    in — this is exactly what powers the Evidence Mode source cards."""

    __tablename__ = "message_citations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("chat_messages.id", ondelete="CASCADE"), nullable=False
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("portfolio_documents.id", ondelete="CASCADE"), nullable=False
    )
    similarity_score: Mapped[float | None] = mapped_column(Float)
    rank: Mapped[int] = mapped_column(Integer, default=0)  # position in the retrieved set, 0 = most relevant

    message: Mapped["ChatMessage"] = relationship(back_populates="citations")


class SecurityEvent(Base):
    """
    Flagged messages: prompt-injection attempts, out-of-domain requests,
    rejected content. Logged separately from normal chat, per the safety
    requirements (monitoring + safety regression corpus).
    """

    __tablename__ = "security_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("chat_messages.id", ondelete="SET NULL")
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # prompt_injection | out_of_domain | harmful_content
    raw_input: Mapped[str] = mapped_column(Text, nullable=False)
    detail: Mapped[dict | None] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
