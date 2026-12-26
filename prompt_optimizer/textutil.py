"""Shared text helpers. Python's \\b breaks on Hindi/Gujarati vowel signs, so
word edges are defined here."""
import json
import re
from collections import Counter
from pathlib import Path

W = r"\w\u0900-\u0963\u0966-\u097f\u0a80-\u0aff"
START = rf"(?<![{W}'’])"
END = rf"(?![{W}'’])"
OPEN, CLOSE = "⟦", "⟧"
PLACEHOLDER = re.compile(r"⟦L\d+⟧")
WORD = re.compile(rf"[{W}]+(?:['’][{W}]+)*")


def load_rules(name):
    return json.loads((Path(__file__).parent / "rules" / f"{name}.json").read_text(encoding="utf-8"))


def alt(phrases):
    """Regex group for a phrase list, longest first, flexible spaces."""
    ordered = sorted(phrases, key=len, reverse=True)
    return "(?:" + "|".join(re.escape(p).replace(r"\ ", r"\s+") for p in ordered) + ")"


def rx(pattern):
    return re.compile(pattern, re.IGNORECASE)


def words(text):
    """Lower-case word counts, ignoring placeholders."""
    return Counter(w.lower().replace("’", "'") for w in WORD.findall(PLACEHOLDER.sub(" ", text)))
