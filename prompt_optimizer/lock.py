"""Step 2: replace parts that must not change with placeholders, and unlock."""
import re

from .textutil import CLOSE, END, OPEN, PLACEHOLDER, START, W, alt, load_rules, rx

_NEG = load_rules("negations")
_LANG = "english|hindi|hinglish|gujarati|marathi|tamil|telugu|bengali|punjabi|urdu|spanish|french|german"

CODE_LINE = re.compile(
    r"^(?:[ \t]{4,}\S.*|\t.*|.*[;{}]\s*|\s*(?:def|class|import|from|return|const|let|var|function|public|private|#include)\s.*"
    r"|\s*(?:SELECT|INSERT|UPDATE|DELETE)\s.*|\s*</?[a-zA-Z][^>\n]*>.*|.*\t.*|.*\|.*\|.*|[^\s,]+(?:,[^\s,]+){2,}\s*)$",
    re.MULTILINE)
FENCE = re.compile(r"```.*?(?:```|\Z)", re.DOTALL)
# Text after "this:" or after a line ending in ":" is treated as pasted data.
PAYLOAD = re.compile(r"(?:(?<=:)[ \t]*\n|(?i:\b(?:this|following|below|text|paragraph|sentence|message|email)):[ \t]*)(?P<body>\S[\s\S]*)")
QUOTE = re.compile(r"\"[^\"\n]+\"|“[^”\n]+”|‘[^’\n]+’|(?<!\w)'[^'\n]+'(?!\w)")

_BEFORE_CLAUSES = [
    FENCE,
    re.compile(r"`[^`\n]+`"),
    CODE_LINE,
    re.compile(r"https?://\S+|www\.\S+|(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,80}\.[\w.]+"),
    QUOTE,
    re.compile(r"\b\w{1,80}\([^()\n]{0,500}\)|\b\w*_\w+\b|\b[\w-]{1,80}\.(?:py|js|jsx|ts|tsx|json|html|css|md|txt|csv|pdf|docx?|xlsx?|java|cpp|c|sql|yml|yaml)\b|\b[a-z]+[A-Z]\w*\b"),
]
_AFTER_CLAUSES = [
    rx(rf"{START}(?:in\s+(?:a\s+|an\s+)?(?:table|list|json|markdown|bullet\s+points?|points|{_LANG})|step\s+by\s+step"
       rf"|(?:{_LANG})\s+(?:me|mein|ma)|(?:max|maximum|min|minimum|under|within|about|around)\s+\d[\d,]*(?:\s*(?:-\s*\d+\s*)?(?:words?|lines?|points?|sentences?|pages?|characters?))?){END}"),
    re.compile(r"[₹$€£]?\s?\d(?:[\d,.:/-]*\d)?(?:\s?(?:%|am\b|pm\b|AM\b|PM\b|words?\b|points?\b|lines?\b))?"),
    re.compile(r"(?<=[^\s.!?।:] )[A-Z][\w-]+(?: [A-Z][\w-]+)*"),
]
_BOUNDARY = rx(rf"[;!?।\n]+|,(?!\d)|:(?!\d)|\.(?=\s|$)|{START}(?:and|but|because|so|then|aur|lekin|magar|ki|ane|pan|और|लेकिन|कि|અને|પણ|કે){END}")
_NEGATIVE = rx(rf"{START}(?:{alt(_NEG['clause'])}|[{W}]+n['’]t){END}")
_FORWARD = rx(rf"{START}{alt(_NEG['forward'])}{END}")


def lock(text):
    """Return (masked text, {placeholder: value}). Values may hold earlier placeholders."""
    if OPEN in text or CLOSE in text:
        raise ValueError("text already contains placeholder marks")
    table = {}

    def put(value):
        key = f"{OPEN}L{len(table) + 1}{CLOSE}"
        table[key] = value
        return key

    m = PAYLOAD.search(text)
    if m:
        text = text[:m.start("body")] + put(m.group("body"))
    for pattern in _BEFORE_CLAUSES:
        text = pattern.sub(lambda m: put(m.group()), text)
    text = _lock_clauses(text, put)
    for pattern in _AFTER_CLAUSES:
        # Split on placeholders so a pattern never matches the number inside one.
        parts = re.split(r"(⟦L\d+⟧)", text)
        text = "".join(p if PLACEHOLDER.fullmatch(p) else pattern.sub(lambda m: _keep_space(m.group(), put), p) for p in parts)
    return text, table


def _keep_space(value, put):
    core = value.strip()
    left = value[:len(value) - len(value.lstrip())]
    return left + put(core) + value[len(left) + len(core):]


def _lock_clauses(text, put):
    out, pos = [], 0
    for b in list(_BOUNDARY.finditer(text)) + [None]:
        end = b.start() if b else len(text)
        out.append(_lock_clause(text[pos:end], put))
        if b:
            out.append(b.group())
            pos = b.end()
    return "".join(out)


def _lock_clause(clause, put):
    if _NEGATIVE.search(clause):
        return _keep_space(clause, put)
    m = _FORWARD.search(clause)
    return clause[:m.start()] + _keep_space(clause[m.start():], put) if m else clause


def unlock(text, table):
    for key in reversed(list(table)):
        text = text.replace(key, table[key])
    if PLACEHOLDER.search(text):
        raise ValueError("placeholder left over")
    return text
