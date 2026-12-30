from uuid import UUID

from pydantic import BaseModel, Field

from .analysis import Preview, Text


class Approval(BaseModel):
    analysis_id: UUID
    preview: Preview
    title: Text = Field(max_length=150)


class Version(BaseModel):
    revision: int = Field(ge=1)


class ProjectUpdate(Version):
    title: Text = Field(max_length=150)


class Answer(Version):
    is_answered: bool
