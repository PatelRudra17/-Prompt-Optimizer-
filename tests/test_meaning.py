"""All sample prompts through the full pipeline with the real meaning model."""
import pytest

from prompt_optimizer import Optimizer, Settings

from .helpers import prompts

ROWS = prompts()


@pytest.fixture(scope="module")
def opt():
    return Optimizer(Settings(mode="live", log_path="", enable_compact=True, enable_answer_limit=True, timeout_ms=5000))


def test_set_size():
    assert len(ROWS) >= 100
    assert all(k in text for _, _, keep, text in ROWS for k in keep if k.isascii() and k[0].isdigit())


@pytest.mark.parametrize("row", ROWS, ids=[r[0] for r in ROWS])
def test_prompt(opt, row):
    _, _, keep, text = row
    r = opt.optimize(text)
    assert r.fallback_reason not in ("crash", "timeout", "lock_failed", "requirement_failed", "question_failed")
    for part in keep:
        assert part not in text or part in r.text
    again = opt.optimize(r.text)                 # a second run must not damage it
    for part in keep:
        assert part not in r.text or part in again.text
