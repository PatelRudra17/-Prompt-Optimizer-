"""Try it:  python -m prompt_optimizer "your prompt"      (or run without text to type prompts)"""
import argparse
import sys

from . import Optimizer, Settings

sys.stdout.reconfigure(encoding="utf-8")
sys.stdin.reconfigure(encoding="utf-8")
p = argparse.ArgumentParser(prog="prompt_optimizer")
p.add_argument("prompt", nargs="*")
p.add_argument("--model", default="gpt-4o")
p.add_argument("--compact", action="store_true", help="turn on Step 4")
p.add_argument("--no-nlp", action="store_true", help="use only the rules")
p.add_argument("--limit", action="store_true", help="turn on Step 5")
a = p.parse_args()
opt = Optimizer(Settings(mode="live", model=a.model, enable_compact=a.compact, enable_answer_limit=a.limit, enable_nlp=not a.no_nlp, log_path=""))


def show(text):
    r = opt.optimize(text)
    print(f"\nSend:    {r.text}\nTokens:  {r.original_tokens} -> {r.sent_tokens}\nVersion: {r.version_used}"
          f"  Rules: {r.rules_used}  Reason: {r.fallback_reason}  Time: {r.time_ms} ms")
    print("Removed by NLP:", r.nlp_removed or "-", "\n")


if a.prompt:
    show(" ".join(a.prompt))
else:
    print("Type a prompt and press Enter. Empty line stops.")
    while (line := input("> ").strip()):
        show(line)
