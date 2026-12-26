"""Step 1: decide if the prompt is worth optimizing. Returns a reason to skip, or None."""
from .lock import CODE_LINE, FENCE, PAYLOAD, QUOTE
from .textutil import CLOSE, OPEN, rx

# In these tasks the exact wording is the data, e.g. "translate please kindly wait".
_TEXT_TASK = rx(r"\b(?:translat\w*|anuvad|proofread\w*|paraphras\w*|rephras\w*|rewrite|grammar|spell\w*|typos?|correct\s+(?:this|my|the)|humaniz\w*)\b|अनुवाद|અનુવાદ|ભાષાંતર")


def size_check(text, s):
    if not text.strip():
        return "empty"
    if len(text) > s.max_chars:
        return "too_long"
    if max(map(len, text.split())) > 500:       # not normal writing, and slow to scan
        return "strange_text"
    return None


def gate(text, tokens, s):
    if tokens < s.min_tokens:
        return "short_prompt"
    if OPEN in text or CLOSE in text:
        return "placeholder_in_text"
    code = sum(len(m.group()) for m in FENCE.finditer(text))
    code += sum(len(m.group()) for m in CODE_LINE.finditer(FENCE.sub("", text)))
    if code / len(text) > s.max_code_share:
        return "mostly_code"
    if _TEXT_TASK.search(text) and not (QUOTE.search(text) or PAYLOAD.search(text)):
        return "text_task"
    return None
