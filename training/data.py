"""Training examples for the keep/delete model: [(text, topic, [deleted (start, end)])].
Prompts about the same topic in different languages share a topic, so tests can hold the whole topic out."""
import re
from pathlib import Path

from benchmark.real_prompts import read
from prompt_optimizer import clean, lock
from tests.helpers import prompts

HERE = Path(__file__).parent


def _lines(name):
    return [l for l in (HERE / name).read_text(encoding="utf-8").splitlines() if l and not l.startswith("# ")]


def real():
    labels, group = {}, None
    for line in _lines("labels.txt"):
        if line.startswith("## "):
            group = line[3:]
            continue
        number, parts = line.split(":", 1)
        labels[group, int(number)] = [p.strip() for p in parts.split("||")]
    out = []
    for group, texts in read().items():
        for i, text in enumerate(texts, 1):
            spans, used = [], 0
            for part in labels.pop((group, i), []):
                at = text.find(part, used)
                if at < 0:
                    raise ValueError(f"{group} {i}: label not in the prompt: {part}")
                spans.append((at, at + len(part)))
                used = at + len(part)
            out.append((text, f"{'b' if group.endswith('2') else 'a'}{i}", spans))
    if labels:
        raise ValueError(f"labels for unknown prompts: {list(labels)}")
    return out


def tricky(name="tricky.txt"):
    out = []
    for i, line in enumerate(_lines(name)):
        text, spans = "", []
        for piece in re.split(r"(\[\[.*?\]\])", line):
            if piece.startswith("[["):
                piece = piece[2:-2]
                spans.append((len(text), len(text) + len(piece)))
            text += piece
        out.append((text, f"t{i}", spans))
    return out


def samples():
    """Sample prompts after the rules ran: nothing more should be deleted."""
    out = []
    for i, (_, _, _, text) in enumerate(prompts()):
        masked, table = lock.lock(text)
        out.append((lock.unlock(clean.clean(masked, table)[0], table), f"s{i}", []))
    return out
