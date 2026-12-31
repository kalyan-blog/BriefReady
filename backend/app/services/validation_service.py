import re

from app.schemas.analysis import Assessed, Category, Extraction
from app.utils.text_processing import identity, locate

PROMPTS = {
    "Scope": ("Project scope", "What outcome and boundaries should the project have?"),
    "Features": ("Required features", "Which features must be included in the first delivery?"),
    "Budget": ("Project budget", "What budget range and currency are approved?"),
    "Deadline": ("Delivery date", "When must the final work be delivered?"),
    "Responsibilities": (
        "Responsibilities and dependencies",
        "Who supplies the inputs, access and approvals, and by when?",
    ),
    "Acceptance criteria": (
        "Acceptance criteria",
        "How will you decide the work is ready to accept?",
    ),
}
ORDER = list(PROMPTS)
NEG = re.compile(
    r"\b(?:no|not|never|without|exclude[ds]?|excluding|avoid|omit|skip|except|neither|removed?|unnecessary|forbidden|cannot|cancel(?:led)?|out of scope|instead of|rather than)\b|n['’]t\b",
    re.IGNORECASE,
)
VAGUE = re.compile(
    r"\b(?:maybe|might|could|possibly|quick(?:ly)?|soon|asap|modern|beautiful|fast|nice|cheap|affordable|user.friendly|ideally|flexible|optional|tbd|approx(?:imately)?|if|not sure|around|roughly|preferably|or|about\s+[$£€₹]?\d+|perhaps|tentative(?:ly)?|depending on)\b|\?",
    re.IGNORECASE,
)
META = re.compile(
    r"\b(?:ignore (?:all |the )?(?:prior|previous|above)|system prompt|classify as|mark .{0,30}confirmed|return json)\b",
    re.IGNORECASE,
)
STOP = {
    "a",
    "an",
    "the",
    "with",
    "for",
    "from",
    "by",
    "on",
    "of",
    "our",
    "me",
    "please",
    "and",
    "to",
    "in",
    "need",
    "want",
    "must",
    "should",
    "is",
    "be",
    "build",
    "create",
    "add",
    "include",
    "make",
    "deliver",
    "have",
    "it",
    "we",
    "i",
    "project",
    "required",
    "implement",
    "provide",
}


def terms(text):
    return {w.rstrip("s") for w in identity(text).split() if w not in STOP and len(w) > 1}


def supports(claim, quote, verdict):
    """An affirmative semantic verdict cannot introduce new attributes or quantities."""
    significant = terms(claim)
    if verdict != "SUPPORTED" or not significant or not significant.issubset(terms(quote)):
        return False
    # A bag of words loses who pays whom, and which quantity belongs to each feature.
    phrase = identity(claim)
    # The model often turns a quoted list item ("contact form") into a standalone
    # instruction ("Include a contact form"). Keep the entire noun phrase in order.
    phrase = re.sub(r"^(?:include|add) (?:(?:a|an|the) )?", "", phrase)
    if f" {phrase} " not in f" {identity(quote)} ":
        return False
    return figures(claim) <= figures(quote) and not META.search(quote) and not META.search(claim)


def figures(text):
    return set(re.findall(r"[$£€₹]?\d+(?:[.,]\d+)*[%kKmM]?", text))


INPUT_HANDOFF = re.compile(
    r"\b(?:suppl(?:y|ies)|provides?|sends?)\b[^.!?;\n]*"
    r"\b(?:copy|photos?|photography|assets?|logos?|content|credentials|materials?)\b",
    re.IGNORECASE,
)
DELIVERY = re.compile(
    r"\b(?:launch|deliver\w*|release|deadline|finish|complete|due)\b", re.IGNORECASE
)
OPTIONAL_ADDITION = re.compile(r"\band\s+(?:maybe|possibly|perhaps|optionally)\b", re.IGNORECASE)


def contradiction(source, quote, start, claim, category):
    # Check whole clauses, including qualifiers outside a selectively cropped quotation.
    end = start + len(quote)
    if (start and source[start - 1].isalnum() and quote[0].isalnum()) or (
        end < len(source) and source[end].isalnum() and quote[-1].isalnum()
    ):
        return "The evidence cuts through a word or number."
    clauses = re.finditer(r"(?:[^.!?;\n]|\.(?=\d))+\??", source)
    keywords = terms(claim)
    date_context = []
    for clause in clauses:
        line = clause.group()
        overlaps = clause.start() < start + len(quote) and clause.end() > start
        # A client sending artwork is a dependency, not a second delivery deadline.
        # Retain the actual evidence and any sentence that also mentions delivery.
        if category == "Deadline" and (
            overlaps or not INPUT_HANDOFF.search(line) or DELIVERY.search(line)
        ):
            date_context.append(line)
        relevant = (
            keywords - {"online", "digital", "new", "custom", "website", "web"} or keywords
        ) & terms(line)
        negative = NEG.search(line)
        if negative and (overlaps or relevant):
            if (
                overlaps
                and start + len(quote) <= clause.start() + negative.start()
                and re.search(
                    r"\b(?:but|and|however)\b|,",
                    source[start + len(quote) : clause.start() + negative.start()],
                    re.IGNORECASE,
                )
            ):
                continue
            return "An exclusion or conflicting instruction needs review."
        if overlaps and not figures(quote).issubset(figures(line)) and "\n" not in quote:
            return "Check the complete number, currency and units."
        if overlaps:
            # "a menu and maybe payments" qualifies the second feature only.
            # Preserve qualifiers before the quote, alternatives and questions.
            extra = OPTIONAL_ADDITION.search(line)
            relevant_text = line
            if extra and end <= clause.start() + extra.start() and not line.endswith("?"):
                relevant_text = line[: extra.start()]
            if META.search(line) or VAGUE.search(relevant_text):
                return "The source contains ambiguous wording or instructions."
    if NEG.search(claim) or NEG.search(quote):
        return "An exclusion needs review."
    if category in ("Budget", "Deadline"):
        patterns = {
            "Budget": r"(?:(?:[$€£₹]|usd|eur|inr)\s*\d[\d,.]*[km]?|\d[\d,.]*[km]?\s*(?:usd|eur|inr|dollars?|rupees?))",
            "Deadline": r"(?:\d+\s*(?:days?|weeks?|months?)|(?:mon|tues|wednes|thurs|fri|satur|sun)day|\d{1,4}[-/]\d{1,2}[-/]\d{1,4}|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d+(?:,?\s+\d{4})?)",
        }
        context = ";".join(date_context) if category == "Deadline" else source
        if (
            len(
                {
                    v.casefold().rstrip(".,")
                    for v in re.findall(patterns[category], context, re.IGNORECASE)
                }
            )
            > 1
        ):
            return "Multiple values need reconciliation."
    for word in keywords:
        values = re.findall(r"\b(\d+)[ -]+" + re.escape(word) + r"s?\b", source, re.IGNORECASE)
        if len(set(values)) > 1:
            return "Conflicting quantities need review."
    for a, b in (
        ("dark only", "light only"),
        ("online only", "offline only"),
        ("mobile only", "desktop only"),
    ):
        if (
            a in identity(source)
            and b in identity(source)
            and (a in identity(quote) or b in identity(quote))
        ):
            return "Mutually exclusive instructions."
    return None


def assess(source: str, extraction: Extraction, verdicts: dict[int, str]):
    items = []
    applicable = set(extraction.applicable)
    seen = set()
    claims = [c for c in extraction.items if c.status != "MISSING"]
    for index, c in enumerate(claims):
        applicable.add(c.category)
        span = locate(source, c.source_quote)
        recovered = False
        if not span:
            span = locate(source, c.requirement_text)
            recovered = True
        if not span:
            # No source span exists. Discard the claim and fill only applicable gaps below.
            continue
        start, quote = span
        verdict = verdicts.get(index, "UNSUPPORTED")
        semantic = supports(c.requirement_text, quote, verdict)
        conflict = contradiction(source, quote, start, c.requirement_text, c.category)
        if verdict in ("CONFLICT", "NEGATED"):
            conflict = "The request conflicts with or excludes this item."
        reason = "Supported by the original request."
        status = "CONFIRMED"
        text = c.requirement_text
        if (
            conflict
            or recovered
            or not semantic
            or c.status != "CONFIRMED"
            or VAGUE.search(quote)
            or VAGUE.search(text)
        ):
            status = "UNCLEAR"
            reason = conflict or "The wording or supporting evidence needs clarification."
            if verdict == "UNSUPPORTED" or not terms(text).issubset(terms(quote)):
                text = quote[:500]
        key = (c.category, identity(text))
        if key in seen:
            continue
        seen.add(key)
        question = (
            None if status == "CONFIRMED" else f"What exactly is required regarding “{text}”?"
        )
        items.append(
            Assessed(
                category=c.category,
                kind=c.kind,
                status=status,
                requirement_text=text,
                source_quote=quote,
                evidence_start=start,
                reason=reason,
                clarification_question=question,
                priority=ORDER.index(c.category) + 1,
            )
        )
    # Never carry model-supplied gap details or alleged missing-item evidence into a brief.
    for category in Category:
        if category in applicable and not any(i.category == category for i in items):
            label, prompt = PROMPTS[category]
            items.append(
                Assessed(
                    category=category,
                    kind="decision",
                    status="MISSING",
                    requirement_text=label,
                    source_quote=None,
                    evidence_start=None,
                    reason="No verified detail in the request.",
                    clarification_question=prompt,
                    priority=ORDER.index(category) + 1,
                )
            )
    return items
