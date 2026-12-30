from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from .project import Version

Section = Annotated[str, Field(max_length=32000, pattern=r"^[^\x00]*$")]


class Content(BaseModel):
    model_config = ConfigDict(extra="forbid")
    objective: Section
    scope: Section
    confirmed_deliverables: Section
    functional_requirements: Section
    non_functional_requirements: Section
    constraints: Section
    timeline: Section
    budget: Section
    responsibilities: Section
    acceptance_criteria: Section


class BriefUpdate(Version):
    brief_content: Content
