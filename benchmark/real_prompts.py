"""Free check of real_prompts.txt (numbered prompts under English/Hinglish/Gujarati headings).
A second set under the same heading, e.g. "for English :-", is scored as "English 2".
Run:  python -m benchmark.real_prompts"""
import re
import sys
from collections import Counter
from pathlib import Path

from prompt_optimizer import Optimizer, Settings

sys.stdout.reconfigure(encoding="utf-8")


def read(path="real_prompts.txt"):
    groups, name = {}, "?"
    text = Path(path).read_text(encoding="utf-8-sig")
    for block in re.split(r"\n\s*\n|\n(?=(?:for\s+)?\w+(?:\s+Prompts)?\s*:-)", text):
        block = block.strip()
        if m := re.match(r"(?:for\s+)?(English|Hinglish|Gujarati)(?:\s+Prompts)?\s*:-\s*", block):
            name = m.group(1)
            while name in groups:
                name = f"{m.group(1)} {int((name.split() + ['1'])[1]) + 1}"
            groups[name] = []
            block = block[m.end():]
        for item in re.split(r"(?m)^(?=\s*\d+\.\s)", block):
            if m := re.match(r"\s*\d+\.\s+([\s\S]+)", item):
                groups[name].append(m.group(1).strip())
    return groups


if __name__ == "__main__":
    opt = Optimizer(Settings(mode="live", log_path="", timeout_ms=2000))
    shown = []
    print(f"{'group':12}{'prompts':>8}{'changed':>8}{'before':>8}{'after':>8}{'saved':>8}  not changed because")
    for g, texts in read().items():
        rs = [opt.optimize(t) for t in texts]
        a, b = sum(r.original_tokens for r in rs), sum(r.sent_tokens for r in rs)
        print(f"{g:12}{len(rs):8}{sum(r.version_used != 'original' for r in rs):8}{a:8}{b:8}{(a - b) / a:8.1%}  {dict(Counter(r.fallback_reason for r in rs if r.fallback_reason))}")
        shown += [(g, i, r) for i, r in enumerate(rs, 1) if r.version_used != "original"]
    for g, i, r in shown:
        print(f"\n[{g} #{i}: {r.original_tokens} -> {r.sent_tokens} {r.rules_used}]\n  BEFORE {r.original}\n  AFTER  {r.text}")
