from pathlib import Path

from prompt_optimizer import Optimizer, Settings


def prompts():
    """[(id, group, parts that must stay, text)]"""
    lines = Path(__file__).with_name("prompts.txt").read_text(encoding="utf-8").splitlines()
    rows = [line.split("|", 2) for line in lines if line]
    return [(f"{g}{i}", g, keep.split(";;"), text) for i, (g, keep, text) in enumerate(rows, 1)]


def make(similarity=lambda a, b: 1.0, tagger=None, **kw):
    """Fast optimizer with a fake meaning model; the other checks are real."""
    base = dict(mode="live", log_path="", min_tokens=1, timeout_ms=5000, enable_nlp=False)
    return Optimizer(Settings(**{**base, **kw}), similarity=similarity, tagger=tagger)
