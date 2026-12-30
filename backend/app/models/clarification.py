from uuid import UUID

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Clarification(Base):
    __tablename__ = "clarification_questions"
    __table_args__ = (UniqueConstraint("requirement_id"),)
    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    requirement_id: Mapped[UUID] = mapped_column(ForeignKey("requirements.id", ondelete="CASCADE"))
    question: Mapped[str]
    priority: Mapped[int]
    is_answered: Mapped[bool] = mapped_column(default=False)
