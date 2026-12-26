"""Step 7: four checks. Returns the name of the first failed check, or None."""
import re

from . import clean, compact, restate
from .textutil import PLACEHOLDER, words

_QUESTION_WORDS = set(words(
    "what why how when where which who whose can could should would will do does did is are am was were "
    "kya kyu kyun kaise kab kaha kahan kaun kitna kitne su shu kem kevi kyare kya "
    "क्या क्यों कैसे कब कहाँ कौन कितना શું કેમ કેવી ક્યારે ક્યાં કોણ કેટલા"))
_REMOVABLE = clean.REMOVABLE | compact.REMOVABLE
_ADDABLE = clean.ADDABLE | compact.ADDABLE


def check_locks(before, after, changes):
    expected = PLACEHOLDER.findall(before)
    for p in clean.dropped_locks(changes):
        expected.remove(p)
    return PLACEHOLDER.findall(after) == expected       # same parts, same order


def check_requirements(before, after, changes):
    old, new = words(before), words(after)
    removed, added = words(""), words("")
    for c in changes:
        removed += words(c.old)
        added += words(c.new)
        if c.rule == "C08" and set(words(c.old)) - set(new):
            return False                                # the repeat is not really there
        if c.rule in ("C09", "C10"):
            if not restate.covered(restate.without_marker(c.old), after):
                return False                            # the meaning is not said anywhere else
        elif c.rule != "C08" and set(words(c.old)) - _REMOVABLE:
            return False
        if set(words(c.new)) - _ADDABLE:
            return False
    return old + added == new + removed                 # every difference is explained


def check_question(before, after, changes):
    if len(re.findall(r"\?+", before)) != len(re.findall(r"\?+", after)) + sum("?" in c.old and "?" not in c.new for c in changes):
        return False
    lost = set(words(before)) - set(words(after))
    allowed = set()
    for c in changes:
        if c.rule in ("C03", "C04", "C05", "C06", "C07", "C09", "C10", "P02"):
            allowed |= set(words(c.old))
    return not ((lost & _QUESTION_WORDS) - allowed)


def verify(before, after, changes, original, final, similarity, min_similarity):
    if not check_locks(before, after, changes):
        return "lock_failed"
    if not check_requirements(before, after, changes):
        return "requirement_failed"
    if not check_question(before, after, changes):
        return "question_failed"
    if similarity(original, final) < min_similarity:
        return "meaning_failed"
    return None
