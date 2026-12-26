"""Whole pipeline on prompts the model never saw:  python -m training.holdout_test"""
import sys

from prompt_optimizer import Optimizer, Settings
from prompt_optimizer.textutil import words
from training.data import tricky

sys.stdout.reconfigure(encoding="utf-8")
opt = Optimizer(Settings(mode="live", log_path="", timeout_ms=5000, min_tokens=1))
good = bad = missed = 0
for text, _, spans in tricky("holdout.txt"):
    r = opt.optimize(text)
    allowed = {w for a, b in spans for w in words(text[a:b])}
    lost = [w for part in r.nlp_removed for w in words(part) if w not in allowed]
    good += bool(r.nlp_removed and not lost)
    bad += bool(lost)
    missed += bool(spans and not r.nlp_removed)
    print("BAD " if lost else "cut " if r.nlp_removed else "    ", text, "\n       ->", r.text if r.text != text else "(same)")
print(f"good cuts {good}, bad cuts {bad}, repeats missed {missed}")
