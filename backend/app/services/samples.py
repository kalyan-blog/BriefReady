"""Hand-authored examples. Each tagged sentence is its own evidence, never a model result."""

from dataclasses import dataclass

from fastapi import HTTPException

from app.schemas.analysis import Category, Extraction, Preview
from app.services.brief_service import build
from app.services.readiness_service import critical, readiness
from app.services.validation_service import assess


@dataclass(frozen=True)
class Sample:
    title: str
    sentences: tuple[tuple[str, str, str], ...]

    @property
    def source(self):
        return " ".join(text for _, _, text in self.sentences)


BAKERY = Sample(
    "Juniper Bakery website",
    (
        ("Scope", "deliverable", "Build a website for Juniper Bakery."),
        ("Features", "functional", "Include a weekly menu and a custom cake enquiry form."),
        ("Features", "decision", "Maybe add online payments later."),
        ("Deadline", "constraint", "We need it ready soon."),
        ("Responsibilities", "decision", "Our team will supply the photos."),
    ),
)
CONFERENCE = Sample(
    "Fieldwork conference registration",
    (
        ("Scope", "deliverable", "Build a registration page for the Fieldwork conference."),
        ("Features", "functional", "Email each attendee a ticket with a QR code."),
        ("Budget", "constraint", "We have a budget of $2500."),
        ("Budget", "constraint", "Finance set a limit of $1800."),
        ("Deadline", "constraint", "Launch by September 15."),
        ("Acceptance criteria", "decision", "Each ticket must scan successfully at check-in."),
    ),
)
SAMPLES = {s.title: s for s in (BAKERY, CONFERENCE)}


def sample_for(source: str) -> Sample:
    for sample in SAMPLES.values():
        if sample.source == source:
            return sample
    raise HTTPException(403, "Demo workspaces can only use the included sample requests.")


def sample_preview(sample: Sample) -> Preview:
    extraction = Extraction(
        applicable=list(Category),
        items=[
            {
                "category": category,
                "kind": kind,
                "status": "CONFIRMED",
                "source_quote": text,
                "requirement_text": text,
            }
            for category, kind, text in sample.sentences
        ],
    )
    # Curated tags reference literal full sentences. Apply the same conflict and gap checks.
    evidence = {
        i: "SUPPORTED"
        for i, item in enumerate(extraction.items)
        if item.requirement_text in sample.source
    }
    items = assess(sample.source, extraction, evidence)
    return Preview(
        original_request=sample.source,
        title=sample.title,
        model_name="Curated sample (no AI)",
        requirements=items,
        readiness_score=readiness(items),
        critical=critical(items),
        brief=build(items),
    )
