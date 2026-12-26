"""NLP step: a small local model marks each word keep or delete. It can never write a word.

The model only gives scores. This file decides: locked parts stay, unsure words stay, and
check() rejects the result if anything except whole marked parts was removed."""
import re
from dataclasses import dataclass
from pathlib import Path

from . import lock
from .textutil import END, START, WORD, alt, load_rules, rx, words

MODEL_DIR = Path(__file__).parent / "models" / "keep_delete"
_WORD = re.compile(r"\S+")
_D = load_rules("details")
_QUESTIONS = set(_D.pop("questions"))
_DETAILS = {w for group in _D.values() for w in group}
_STOP = re.compile(r"[.!?।]+[\"”’)]*$")
_NO = rx(rf"{START}(?:{alt(w for k in ('clause', 'forward') for w in lock._NEG[k])}|\w+n['’]t){END}")


class Tagger:
    def __init__(self, path=MODEL_DIR):
        import torch
        from transformers import AutoModelForTokenClassification, AutoTokenizer
        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
        self.model = AutoModelForTokenClassification.from_pretrained(path, local_files_only=True).float().eval()
        self("warm up")

    def __call__(self, text):
        """Chance (0 to 1) that each word can be deleted. Words past the model's limit get 0."""
        found = _WORD.findall(text)
        enc = self.tokenizer(found, is_split_into_words=True, truncation=True, max_length=512, return_tensors="pt")
        with self.torch.inference_mode():
            p = self.model(**enc).logits[0].softmax(-1)[:, 1].tolist()
        scores = [0.0] * len(found)
        for i, w in reversed(list(enumerate(enc.word_ids()))):     # the first piece of a word wins
            if w is not None:
                scores[w] = p[i]
        return scores


@dataclass
class Cut:
    start: int
    end: int
    old: str


def locked_spans(text):
    """[(start, end, value)] of every locked part of a normal (not masked) text."""
    masked, table = lock.lock(text)
    spans, at, pos = [], 0, 0
    for m in lock.PLACEHOLDER.finditer(masked):
        at += m.start() - pos
        value = lock.unlock(m.group(), table)
        spans.append((at, at + len(value), value))
        at += len(value)
        pos = m.end()
    return spans


def _may_cut(text, a, b, locks):
    """A part with a locked piece can go only if that same piece is also said outside the part."""
    if _NO.search(text[a:b]):
        return False
    rest = f"{text[:a]} ⟂ {text[b:]}".lower()
    old, left = set(words(text[a:b])), set(words(rest))
    if (old & _DETAILS) - left or (old & _QUESTIONS and not left & _QUESTIONS):
        return False                                    # a detail or the question would be lost
    for s, e, value in locks:
        if s < b and e > a:
            if s < a or e > b or not re.search(rf"{START}{re.escape(value.lower())}{END}", rest):
                return False
    return True


def find_cuts(text, scores, min_score, max_share):
    """Neighbouring words the model wants to delete, when it is sure about them as a group."""
    found = list(_WORD.finditer(text))
    locks, cuts, i = locked_spans(text), [], 0
    while i < len(found):
        j = i
        while j < len(found) and scores[j] > 0.5:
            j += 1
            if _STOP.search(found[j - 1].group()):
                break                                   # never join parts of two sentences
        if j > i:
            a, b = found[i].start(), found[j - 1].end()
            if sum(scores[i:j]) / (j - i) >= min_score and _may_cut(text, a, b, locks):
                cuts.append(Cut(a, b, text[a:b]))
        i = max(j, i + 1)
    if sum(len(_WORD.findall(c.old)) for c in cuts) > max_share * len(found):
        return []
    return cuts


def apply(text, cuts):
    """Remove the parts and repair only the punctuation around them."""
    for c in reversed(cuts):
        left, right = text[:c.start], text[c.end:]
        body = left.rstrip()
        stop = _STOP.search(c.old)
        if stop and body and not _STOP.search(body):    # the sentence goes on before the part: keep its full stop
            left = body.rstrip(",;:- ") + stop.group()
        elif c.old.endswith(",") and body and body[-1] not in ",.!?।:;":
            left = body + ","
        text = left + right
    text = re.sub(r"(?<=\S)[ ]{2,}", " ", text)
    return re.sub(r"[ ]+(?=[,.!?।](?:\s|$))|^[ ]+|[ ]+(?=\n)|(?<=\n)[ ]+", "", text).strip()


def check(before, after, cuts):
    """The safety check for this step. Returns the reason to reject, or None."""
    kept, pos = "", 0
    for c in cuts:
        if c.start < pos or before[c.start:c.end] != c.old:
            return "nlp_not_exact"
        kept += before[pos:c.start] + " "
        pos = c.end
    if WORD.findall(kept + before[pos:]) != WORD.findall(after):
        return "nlp_words_changed"                      # must be the original minus the recorded parts, in order
    if before.count("?") != after.count("?"):
        return "nlp_question_lost"
    if len(_NO.findall(before)) != len(_NO.findall(after)):
        return "nlp_negative_lost"
    old, new = set(words(before)), set(words(after))
    if (old & _DETAILS) - new or (old & _QUESTIONS and not new & _QUESTIONS):
        return "nlp_detail_lost"
    lost = {v.lower() for _, _, v in locked_spans(before)}
    if any(not re.search(rf"{START}{re.escape(v)}{END}", after.lower()) for v in lost):
        return "nlp_lock_lost"
    return None
