from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (Index("ix_project_owner_activity", "user_id", "updated_at"),)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(150))
    original_request: Mapped[str]
    status: Mapped[str] = mapped_column(String(30), default="completed")
    revision: Mapped[int] = mapped_column(default=1)
    excluded: Mapped[list] = mapped_column(JSONB, default=list)


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    __table_args__ = (UniqueConstraint("project_id", "run_number"),)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    run_number: Mapped[int]
    original_request_snapshot: Mapped[str]
    analysis_result: Mapped[dict] = mapped_column(JSONB)
    workspace_snapshot: Mapped[dict | None] = mapped_column(JSONB)
    model_name: Mapped[str] = mapped_column(String(200))
