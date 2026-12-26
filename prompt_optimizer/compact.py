"""Step 4: shorten "I want ... and I also want ..." stories with fixed patterns."""
from .clean import substitute, tidy
from .textutil import rx, words

_JOIN = [
    ("P02", rx(r",?\s+and\s+i\s+(?:also\s+)?want\s+(?:that\s+)?it\s+should\s+"), ", "),
    ("P03", rx(r",?\s+and\s+i\s+also\s+want\s+(?:an?\s+)?(?!to\b|you\b)"), ", "),
]
_REST = [
    ("P04", rx(r",?\s+and\s+also\s+(?:an?\s+)?"), ", "),
    ("P02", rx(r"\s+also(?=[,.]|$)"), ""),
    ("P03", rx(r"\s+in\s+it(?=[,.]|$)"), ""),
    ("P01", rx(r"^i\s+want\s+to\s+(make|build|create|design)\b"), lambda m: m.group(1).capitalize()),
]
REMOVABLE = set(words("and i also want that it should a an in to make build create design"))
ADDABLE = set(words("make build create design"))


def compact(text, disabled=()):
    """Return (text, changes), or (None, []) when no list-style pattern matches."""
    changes = []
    for rule, pattern, new in _JOIN:
        if rule not in disabled:
            text = substitute(text, rule, pattern, new, changes)
    if not changes:
        return None, []
    for rule, pattern, new in _REST:
        if rule not in disabled:
            text = substitute(text, rule, pattern, new, changes)
    return tidy(text), changes
