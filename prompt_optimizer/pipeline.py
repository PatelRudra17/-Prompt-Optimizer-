"""Runs all steps. Any crash, timeout or doubt sends the original prompt."""
import logging
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as Timeout
from dataclasses import dataclass, field

from . import answer_limit, clean, compact, decide, gate, lock, log, nlp, tokens, verify
from .config import Settings

logger = logging.getLogger("prompt_optimizer")


@dataclass
class Result:
    original: str
    text: str                        # the prompt to send
    candidate_text: str = ""         # optimized prompt, also filled in shadow mode
    version_used: str = "original"   # original / A / B / N (rules + NLP model)
    fallback_reason: str = None
    rules_used: list = field(default_factory=list)
    original_tokens: int = None
    sent_tokens: int = None
    candidate_tokens: int = None
    time_ms: float = 0.0
    nlp_removed: list = field(default_factory=list)   # the exact parts the NLP model deleted
    request_id: str = field(default_factory=lambda: uuid.uuid4().hex)


class Optimizer:
    def __init__(self, settings=None, similarity=None, tagger=None):
        self.s = settings or Settings()
        self.similarity = similarity
        self.tagger = tagger
        self._pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="optimizer")
        if similarity is None and self.s.mode != "off":
            try:                     # load now, not during the first prompt
                from .meaning import Embedder
                self.similarity = Embedder()
            except Exception:
                logger.warning("Embedding model did not load; originals will be sent", exc_info=True)
        if tagger is None and self.s.enable_nlp and self.s.mode != "off":
            try:
                self.tagger = nlp.Tagger()
            except Exception:
                logger.warning("NLP model did not load; only the rules will run", exc_info=True)
        try:
            tokens.count("warm up", self.s.model)
        except Exception:
            logger.warning("No tokenizer for %s; originals will be sent", self.s.model)

    def optimize(self, prompt):
        start = time.perf_counter()
        try:
            r = self._pool.submit(self._run, prompt).result(self.s.timeout_ms / 1000)
        except Timeout:
            r = Result(prompt, prompt, fallback_reason="timeout")
        except Exception:
            logger.warning("Optimizer failed; original sent", exc_info=True)
            r = Result(prompt, prompt, fallback_reason="crash")
        r.time_ms = round((time.perf_counter() - start) * 1000, 1)
        if self.s.log_path:
            try:
                log.save(self.s.log_path, r, self.s)
            except Exception:
                logger.warning("Log failed; prompt still sent", exc_info=True)
        return r

    def _run(self, prompt):
        s = self.s
        r = Result(prompt, prompt)
        if s.mode == "off":
            r.fallback_reason = "off"
            return r
        r.fallback_reason = gate.size_check(prompt, s)
        if r.fallback_reason:        # tokenizing huge or odd text is slow
            return r
        r.original_tokens = r.sent_tokens = tokens.count(prompt, s.model)
        r.fallback_reason = gate.gate(prompt, r.original_tokens, s)
        if r.fallback_reason:
            return r
        if self.similarity is None:
            r.fallback_reason = "no_meaning_model"
            return r

        masked, table = lock.lock(prompt)
        a, a_changes = clean.clean(masked, table, s.disabled_rules)
        drafts = [("A", a, a_changes)]
        if s.enable_compact:
            b, b_changes = compact.compact(a, s.disabled_rules)
            if b:
                drafts.append(("B", b, a_changes + b_changes))

        passed, info, reason = [], {}, "no_saving"
        for name, draft, changes in drafts:
            if not changes:
                continue
            final = lock.unlock(draft, table)
            failed = verify.verify(masked, draft, changes, prompt, final, self.similarity, s.min_similarity)
            if failed:
                reason = failed
                continue
            passed.append((name, final, tokens.count(final, s.model)))
            info[name] = (draft, changes)
        cuts = []
        if self.tagger and s.enable_nlp:
            draft, changes, final, cuts, failed = self._nlp(prompt, masked, table)
            if cuts and not failed:
                passed.append(("N", final, tokens.count(final, s.model)))
                info["N"] = (draft, changes)
            elif failed and not passed:
                reason = failed
        best = decide.decide(passed, r.original_tokens)
        if not best:
            r.fallback_reason = reason
            return r

        name, final, n = best
        draft, changes = info[name]
        r.rules_used = sorted({c.rule for c in changes})
        if name == "N":
            r.rules_used.append("NLP")
            r.nlp_removed = [c.old for c in cuts]
        if s.enable_answer_limit:
            limit = answer_limit.answer_limit(draft, prompt)
            if limit:
                longer = answer_limit.append(final, limit)
                m = tokens.count(longer, s.model)
                if m <= r.original_tokens + s.max_extra_tokens:
                    final, n = longer, m
                    r.rules_used.append("LIMIT")
        r.candidate_text, r.candidate_tokens = final, n
        if s.mode == "live":
            r.text, r.sent_tokens, r.version_used = final, n, name
        else:
            r.fallback_reason = "shadow"
        return r

    def _nlp(self, prompt, masked, table):
        """Version N: the rules without C09 and C10 (the model does their job), then the model's cuts.
        Returns (draft, rule changes, final text, cuts, reason to reject)."""
        s = self.s
        draft, changes = clean.clean(masked, table, {*s.disabled_rules, "C09", "C10"})
        ruled = lock.unlock(draft, table)
        cuts = nlp.find_cuts(ruled, self.tagger(ruled), s.nlp_min_score, s.nlp_max_share)
        if not cuts:
            return draft, changes, ruled, [], None
        final = nlp.apply(ruled, cuts)
        failed = (nlp.check(ruled, final, cuts)
                  or verify.verify(masked, draft, changes, prompt, final, self.similarity, s.min_similarity))
        return draft, changes, final, cuts, failed
