"""Steps 0 and 9: SQLite log. Prompt text is stored only with consent."""
import sqlite3
from contextlib import closing
from pathlib import Path

_TABLE = """CREATE TABLE IF NOT EXISTS requests (
    request_id TEXT PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, mode TEXT, model TEXT,
    original_prompt TEXT, sent_prompt TEXT, candidate_prompt TEXT, version_used TEXT, fallback_reason TEXT,
    rules_used TEXT, original_tokens INT, sent_tokens INT, candidate_tokens INT, time_ms REAL, rules_version TEXT,
    answer_tokens INT, retry INT, user_feedback TEXT)"""


def _connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=1)
    db.execute(_TABLE)
    return db


def save(path, r, s):
    text = (r.original, r.text, r.candidate_text) if s.save_text else (None, None, None)
    with closing(_connect(path)) as db, db:
        db.execute(
            "INSERT INTO requests (request_id, mode, model, original_prompt, sent_prompt, candidate_prompt, version_used,"
            " fallback_reason, rules_used, original_tokens, sent_tokens, candidate_tokens, time_ms, rules_version)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (r.request_id, s.mode, s.model, *text, r.version_used, r.fallback_reason, ",".join(r.rules_used),
             r.original_tokens, r.sent_tokens, r.candidate_tokens, r.time_ms, s.rules_version))


def record_outcome(path, request_id, answer_tokens=None, retry=None, feedback=None):
    """Add what happened later: answer tokens, retry, and up / down / send_original."""
    with closing(_connect(path)) as db, db:
        db.execute("UPDATE requests SET answer_tokens=COALESCE(?,answer_tokens), retry=COALESCE(?,retry),"
                   " user_feedback=COALESCE(?,user_feedback) WHERE request_id=?",
                   (answer_tokens, retry, feedback, request_id))


def delete_text(path):
    """Delete all stored prompt text but keep the numbers."""
    with closing(_connect(path)) as db, db:
        db.execute("UPDATE requests SET original_prompt=NULL, sent_prompt=NULL, candidate_prompt=NULL")
