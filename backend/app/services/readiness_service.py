from collections import defaultdict
from statistics import mean

WEIGHTS = {
    "Scope": 25,
    "Features": 25,
    "Deadline": 15,
    "Budget": 10,
    "Responsibilities": 10,
    "Acceptance criteria": 15,
}
VALUES = {"CONFIRMED": 1, "UNCLEAR": 0.5, "MISSING": 0}


def readiness(items):
    groups = defaultdict(list)
    for item in items:
        groups[item.category].append(VALUES[item.status])
    total = sum(WEIGHTS[c] for c in groups)
    return (
        round(sum(WEIGHTS[c] * mean(scores) for c, scores in groups.items()) / total * 100, 1)
        if total
        else 0.0
    )


def critical(items):
    return list(dict.fromkeys(i.requirement_text for i in items if i.status == "MISSING"))
