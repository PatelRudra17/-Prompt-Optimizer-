"""How good is the model on topics it never saw?  python -m training.evaluate   (after folds 0 to 4)
A mistake is a word the model removed although the label says keep."""
import json
import sys
from pathlib import Path

from prompt_optimizer import nlp
from prompt_optimizer.tokens import count

sys.stdout.reconfigure(encoding="utf-8")


def load():
    return [r for f in sorted((Path(__file__).parent / "scores").glob("fold*.json")) for r in json.loads(f.read_text(encoding="utf-8"))]


def wrong(text, cut, spans):
    """Words in this cut that the labels keep."""
    return [m.group() for m in nlp._WORD.finditer(text) if m.start() >= cut.start and m.end() <= cut.end
            and not any(a < m.end() and b > m.start() for a, b in spans)]


def score(rows, min_score, max_share=0.6):
    before = after = changed = bad = words = bad_words = rejected = 0
    for text, _, spans, scores in rows:
        n = count(text, "gpt-4o")
        cuts = nlp.find_cuts(text, scores, min_score, max_share)
        out = nlp.apply(text, cuts)
        if cuts and nlp.check(text, out, cuts):
            rejected += 1
            cuts, out = [], text
        w = [x for c in cuts for x in wrong(text, c, spans)]
        before, after = before + n, after + count(out, "gpt-4o")
        changed += bool(cuts)
        bad += bool(w)
        bad_words += len(w)
        words += sum(len(c.old.split()) for c in cuts)
    return dict(prompts=len(rows), changed=changed, with_mistake=bad, words_cut=words, wrong_words=bad_words,
                rejected=rejected, saved=f"{1 - after / before:.1%}")


if __name__ == "__main__":
    rows = load()
    groups = {"real": [r for r in rows if r[1][0] in "ab"], "tricky": [r for r in rows if r[1][0] == "t"], "sample": [r for r in rows if r[1][0] == "s"]}
    perfect = [(t, k, s, [float(any(a < m.end() and b > m.start() for a, b in s)) for m in nlp._WORD.finditer(t)]) for t, k, s, _ in groups["real"]]
    print("labels + locks (the ceiling):", score(perfect, 0.5))
    for name, rs in groups.items():
        for t in (0.6, 0.8, 0.9, 0.95, 0.98):
            print(f"{name:7}{t:5}", score(rs, t))
