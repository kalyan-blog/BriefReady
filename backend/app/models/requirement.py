from uuid import UUID

from sqlalchemy import CheckConstraint, Computed, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Requirement(Base):
    __tablename__ = "requirements"
    __table_args__ = (
        CheckConstraint(
            "ai_status IN ('CONFIRMED','UNCLEAR','MISSING') AND user_status_override IN ('CONFIRMED','UNCLEAR','MISSING')",
            "check_status",
        ),
    )
    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    category: Mapped[str] = mapped_column(String(40))
    requirement_text: Mapped[str]
    ai_text: Mapped[str]
    ai_status: Mapped[str] = mapped_column(String(12))
    user_status_override: Mapped[str | None] = mapped_column(String(12))
    effective_status: Mapped[str] = mapped_column(
        String(12), Computed("COALESCE(user_status_override,ai_status)")
    )
    source_quote: Mapped[str | None]
    evidence_start: Mapped[int | None]
    clarification_question: Mapped[str | None]
    reason: Mapped[str]
    user_modified: Mapped[bool] = mapped_column(default=False)
    kind: Mapped[str] = mapped_column(String(40))
    checked: Mapped[bool] = mapped_column(default=False)
    position: Mapped[int]
