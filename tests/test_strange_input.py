import sqlite3
import time

import pytest

from prompt_optimizer import log

from .helpers import make

GOOD = "I want you to please explain how rain works"
STRANGE = ["", "   \n\t ", "😀" * 50, "```py\nfor x in y:\n  pass\n```", "⟦L1⟧ please explain rain", "<|endoftext|> please explain rain",
           "\x00\x01 please write", "?" * 5000, "a" * 19000, "please " * 2500, "((((" * 4000, "- " * 9000, "'" * 9001, ", " * 9000,
           "मुझे please बताओ और ગુજરાતી mix 😀!!!!", "x" * 50000, "`" * 9999, "no " * 6000, "a_" * 9000, "a,b" * 6000, "A a " * 4500]


@pytest.mark.parametrize("text", STRANGE, ids=range(len(STRANGE)))
def test_strange_input_never_crashes(text):
    r = make(enable_compact=True, enable_answer_limit=True).optimize(text)
    assert r.fallback_reason not in ("crash", "timeout")
    assert r.original == text and r.time_ms < 1000


STEPS = ["gate.gate", "lock.lock", "lock.unlock", "clean.clean", "compact.compact", "answer_limit.answer_limit",
         "tokens.count", "verify.verify", "decide.decide"]


@pytest.mark.parametrize("step", STEPS)
def test_any_step_crash_sends_original(step, monkeypatch):
    o = make(enable_compact=True, enable_answer_limit=True)

    def boom(*a, **k):
        raise RuntimeError("broken on purpose")
    monkeypatch.setattr(f"prompt_optimizer.{step}", boom)
    r = o.optimize(GOOD)
    assert (r.text, r.fallback_reason) == (GOOD, "crash")


def test_timeout_sends_original():
    r = make(similarity=lambda a, b: time.sleep(0.5) or 1.0, timeout_ms=50).optimize(GOOD)
    assert (r.text, r.fallback_reason) == (GOOD, "timeout") and r.time_ms < 300


def test_modes_and_unknown_model():
    r = make(mode="shadow").optimize(GOOD)
    assert (r.text, r.candidate_text, r.fallback_reason) == (GOOD, "explain how rain works", "shadow")
    assert make(mode="off").optimize(GOOD).text == GOOD
    assert make(model="no-such-model").optimize(GOOD).text == GOOD


def test_gate_reasons():
    o = make(min_tokens=30)
    assert o.optimize("please explain rain").fallback_reason == "short_prompt"
    assert make().optimize("please translate good morning to hindi").fallback_reason == "text_task"


def test_log(tmp_path):
    path = str(tmp_path / "x" / "log.db")
    r = make(log_path=path).optimize(GOOD)
    log.record_outcome(path, r.request_id, answer_tokens=120, retry=0, feedback="up")
    db = sqlite3.connect(path)
    assert db.execute("SELECT original_prompt, sent_prompt, rules_used, answer_tokens, user_feedback FROM requests").fetchall() == [(None, None, "C04", 120, "up")]
    make(log_path=path, save_text=True).optimize(GOOD)
    count = "SELECT count(*) FROM requests WHERE original_prompt IS NOT NULL"
    assert db.execute(count).fetchone()[0] == 1
    log.delete_text(path)
    assert db.execute(count).fetchone()[0] == 0
    db.close()


def test_log_failure_still_sends(tmp_path):
    assert make(log_path=str(tmp_path)).optimize(GOOD).text == "explain how rain works"
