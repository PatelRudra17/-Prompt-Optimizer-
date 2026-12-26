"""Step 5: a very short "Only the email." for clearly small tasks."""
from .textutil import rx

_MAKE = r"(?:write|draft|compose|create|make|give|suggest)\b[^.?!\n]{0,40}\b"
_TASKS = [
    (rx(rf"\b{_MAKE}e?-?mail\b(?!\s+(?:template|validat|system|marketing|strategy|campaign|address|app|id))|\be?-?mail\s+(?:likh|lakh|bana)"), "Only the email."),
    (rx(rf"\b{_MAKE}caption\b|\bcaption\s+(?:likh|lakh|bana)"), "Only the caption."),
    (rx(r"\btranslate\b"), "Only the translation."),
    (rx(rf"\b{_MAKE}title\b"), "Only the title."),
]
_BLOCK = rx(r"\b(?:explain|why|how|tips?|reasons?|versions?|options?|alternatives?|different|variations?|examples?|steps?|code|program|function|script|analy\w+|compare|detail\w*|samjha\w*|kaise|kyu|only\s+the)\b")


def answer_limit(masked, original):
    """Look at masked text so "don't write an email" is never treated as the task."""
    if _BLOCK.search(original):
        return ""
    found = [text for pattern, text in _TASKS if pattern.search(masked)]
    return found[0] if len(found) == 1 else ""


def append(text, limit):
    text = text.rstrip()
    return f"{text} {limit}" if text[-1:] in ".!?।" else f"{text}. {limit}"
