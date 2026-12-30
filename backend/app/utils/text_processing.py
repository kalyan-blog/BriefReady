import re

TRANSLATION = str.maketrans("‘’“”–—", "''\"\"--")


def normalized(text):
    """Keep a code point map so even folded Unicode quotes restore exact source spans."""
    chars = []
    offsets = []
    for i, c in enumerate(text):
        if c.isspace():
            if not chars or chars[-1] == " ":
                continue
            c = " "
        for part in c.translate(TRANSLATION).casefold():
            chars.append(part)
            offsets.append(i)
    return "".join(chars).rstrip(), offsets


def locate(source: str, quote: str | None):
    if not quote or not quote.strip():
        return None
    quote = quote.strip()
    start = source.find(quote)
    if start >= 0:
        return start, source[start : start + len(quote)]
    flat, index = normalized(source)
    needle, _ = normalized(quote)
    hit = flat.find(needle)
    if hit < 0 or not needle:
        return None
    start = index[hit]
    return start, source[start : index[hit + len(needle) - 1] + 1]


def identity(text):
    return " ".join(re.findall(r"\w+", text.casefold()))
