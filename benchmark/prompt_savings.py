"""Free check (no paid AI): token savings and a before/after file for a person to review.
Run:  python -m benchmark.prompt_savings"""
import statistics
import sys
from collections import Counter
from pathlib import Path

from prompt_optimizer import Optimizer, Settings
from tests.helpers import prompts

sys.stdout.reconfigure(encoding="utf-8")
opt = Optimizer(Settings(mode="live", log_path=""))      # default limits, Steps 4 and 5 off
rows = [(g, opt.optimize(t)) for _, g, _, t in prompts()]

print(f"{'group':6}{'prompts':>8}{'changed':>8}{'before':>8}{'after':>8}{'saved':>8}")
for name in ["en", "hi", "gu", "tr", "all"]:
    rs = [r for g, r in rows if name in (g, "all")]
    a, b = sum(r.original_tokens or 0 for r in rs), sum(r.sent_tokens or 0 for r in rs)
    print(f"{name:6}{len(rs):8}{sum(r.version_used != 'original' for r in rs):8}{a:8}{b:8}{(a - b) / a:8.1%}")
times = sorted(r.time_ms for _, r in rows)
print("Not changed because:", dict(Counter(r.fallback_reason for _, r in rows if r.fallback_reason)))
print(f"Time: median {statistics.median(times)} ms, 95% under {times[int(len(times) * .95)]} ms, max {times[-1]} ms")

out = Path(__file__).with_name("review.md")
with out.open("w", encoding="utf-8") as f:
    f.write("# Check by hand: is the meaning the same?\n")
    for i, (g, r) in enumerate(rows, 1):
        if r.version_used != "original":
            f.write(f"\n**{i} ({g})** {r.original_tokens} → {r.sent_tokens}, {', '.join(r.rules_used)}\n\n- Before: {r.original}\n- After: {r.text}\n")
print("Review file:", out)
