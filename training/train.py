"""Train the keep/delete model on the CPU.
  python -m training.train fold 0     train without fold 0 and save the scores for it (run 0 to 4, then evaluate)
  python -m training.train final      train on everything and save the model the optimizer uses"""
import json
import random
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer

from prompt_optimizer.meaning import MODEL
from prompt_optimizer.nlp import _WORD, MODEL_DIR, Tagger
from training.data import real, samples, tricky

BASE, EPOCHS, BATCH, LR = f"sentence-transformers/{MODEL}", 10, 16, 8e-5
OUT = Path(__file__).parent / "scores"


def fold_of(topic):
    return int(topic[1:]) % 5


def word_labels(text, spans):
    found = list(_WORD.finditer(text))
    # a word belongs to a deleted part when its letters are inside it; ", one" marks only "one"
    return [m.group() for m in found], [int(any(a < m.end() and b > m.start() and len(text[max(a, m.start()):min(b, m.end())].strip(",. ")) > 0
                                                for a, b in spans)) for m in found]


def train(rows, seed=0):
    random.seed(seed)
    torch.manual_seed(seed)
    tok = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    model = AutoModelForTokenClassification.from_pretrained(BASE, num_labels=2, local_files_only=True)
    for p in model.bert.embeddings.parameters():
        p.requires_grad = False
    data = [word_labels(t, s) for t, _, s in rows]
    steps = EPOCHS * ((len(data) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR, weight_decay=0.01)
    plan = torch.optim.lr_scheduler.OneCycleLR(opt, LR, total_steps=steps, pct_start=0.1)
    model.train()
    for epoch in range(EPOCHS):
        random.shuffle(data)
        total = 0
        for i in range(0, len(data), BATCH):
            chunk = data[i:i + BATCH]
            enc = tok([w for w, _ in chunk], is_split_into_words=True, truncation=True, max_length=256, padding=True, return_tensors="pt")
            y = torch.full(enc["input_ids"].shape, -100)
            for r, (_, labels) in enumerate(chunk):
                last = None
                for k, w in enumerate(enc.word_ids(r)):
                    if w is not None and w != last:
                        y[r, k] = labels[w]
                    last = w
            loss = torch.nn.functional.cross_entropy(model(**enc).logits.reshape(-1, 2), y.reshape(-1))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(), plan.step(), opt.zero_grad()
            total += loss.item() * len(chunk)
        print(f"epoch {epoch + 1} loss {total / len(data):.3f}", flush=True)
    return model.eval(), tok


def main():
    rows, start = real() + tricky() + samples(), time.time()
    if sys.argv[1] == "final":
        model, tok = train(rows)
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        model.half().save_pretrained(MODEL_DIR)         # half size on disk
        tok.save_pretrained(MODEL_DIR)
    else:
        k = int(sys.argv[2])
        model, tok = train([r for r in rows if fold_of(r[1]) != k])
        tagger = Tagger.__new__(Tagger)
        tagger.torch, tagger.tokenizer, tagger.model = torch, tok, model
        held = [(t, topic, s, tagger(t)) for t, topic, s in rows if fold_of(topic) == k]
        OUT.mkdir(exist_ok=True)
        (OUT / f"fold{k}.json").write_text(json.dumps(held), encoding="utf-8")
    print(f"done in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
