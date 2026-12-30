from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

from app.core.config import settings


class Category(StrEnum):
    SCOPE = "Scope"
    FEATURES = "Features"
    DEADLINE = "Deadline"
    BUDGET = "Budget"
    RESPONSIBILITIES = "Responsibilities"
    ACCEPTANCE = "Acceptance criteria"


Status = Literal["CONFIRMED", "UNCLEAR", "MISSING"]
Kind = Literal["deliverable", "functional", "non-functional", "constraint", "decision"]
Text = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500, pattern=r"^[^\x00]+$"),
]


class AnalysisInput(BaseModel):
    original_request: str = Field(min_length=20, max_length=settings().max_request_length)

    @field_validator("original_request")
    @classmethod
    def meaningful(cls, value):
        if len(value.strip()) < 20 or "\x00" in value:
            raise ValueError("Enter at least 20 characters")
        return value


class Candidate(BaseModel):
    category: Category
    requirement_text: Text
    status: Status
    source_quote: str | None = Field(max_length=1200)
    kind: Kind


class Extraction(BaseModel):
    applicable: list[Category] = Field(min_length=1, max_length=6)
    items: list[Candidate] = Field(max_length=60)


class Verdict(BaseModel):
    index: int
    result: Literal["SUPPORTED", "AMBIGUOUS", "CONFLICT", "NEGATED", "UNSUPPORTED"]


class Verification(BaseModel):
    verdicts: list[Verdict] = Field(max_length=60)


class Assessed(Candidate):
    evidence_start: int | None
    reason: str
    clarification_question: str | None
    priority: int


class Preview(AnalysisInput):
    title: Text
    requirements: list[Assessed] = Field(max_length=66)
    readiness_score: float
    critical: list[str]
    brief: dict[str, str]
    model_name: str
