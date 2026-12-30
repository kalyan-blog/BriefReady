from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ProjectBrief(Base):
    __tablename__ = "project_briefs"
    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), unique=True
    )
    objective: Mapped[str]
    confirmed_deliverables: Mapped[list] = mapped_column(JSONB)
    unresolved_items: Mapped[list] = mapped_column(JSONB)
    brief_content: Mapped[dict] = mapped_column(JSONB)
    edited_fields: Mapped[list] = mapped_column(JSONB, default=list)
    readiness_score: Mapped[float]
