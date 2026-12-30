from app.schemas.brief import Content

TBC = "To be confirmed"


def build(items):
    confirmed = [i for i in items if i.status == "CONFIRMED"]

    def section(category=None, kind=None):
        lines = [
            i.requirement_text
            for i in confirmed
            if (not category or i.category == category) and (not kind or i.kind == kind)
        ]
        return "\n".join(lines) or TBC

    return Content(
        objective=section("Scope").splitlines()[0],
        scope=section("Scope"),
        confirmed_deliverables=section(kind="deliverable"),
        functional_requirements=section(kind="functional"),
        non_functional_requirements=section(kind="non-functional"),
        constraints=section(kind="constraint"),
        timeline=section("Deadline"),
        budget=section("Budget"),
        responsibilities=section("Responsibilities"),
        acceptance_criteria=section("Acceptance criteria"),
    ).model_dump()
