"""Step 3: approved clean-up rules. Every change goes into the change list."""
import re
from dataclasses import dataclass

from . import restate
from .textutil import END, PLACEHOLDER, START, alt, load_rules, rx, words

_F, _P, _S = load_rules("filler"), load_rules("phrases"), load_rules("spelling")
VERBS = r"(?:write|explain|give|tell|make|create|build|list|describe|suggest|show|help|summari[sz]e|compare|draft|design|generate|provide|prepare|act|solve|find|plan|recommend|teach)"
PLEASE = r"(?:please|pls|plz|kindly)"
# "can you write a ..." is a request. "can you make money from ..." is a real question.
_SURE = (r"(?:(?:write|draft|make|create|design|prepare|suggest)\s+(?:me|a|an|some)\b|(?:give|tell|show|help|teach)\s+me\b"
         r"|(?:explain|describe)\s+(?:me|the|how|what|why|to)\b)")
_SENT = r"(?:^|(?<=\n)|(?<=[.!?।] )|(?<=\band )|(?<=\bthen ))"
_HEAD = r"(?:^|(?<=\n)|(?<=[.!?।] ))"
# "umm" but not "UMM" (a name) or "Umm Kulthum". "hmm" can mean Hidden Markov Model, so it needs a comma or dots.
_UMM = ["u" + "m" * n for n in range(2, 7)] + ["u" + "h" * n for n in range(2, 7)] + ["uhm"]
_HMM = ["h" + "m" * n for n in range(2, 7)]
_SOUND = rf"(?-i:[Uu](?:m{{2,6}}|h{{2,6}}|hm)){END}(?!\s+(?:⟦|(?-i:[A-Z][a-z])))"
# In "ends with please" or "when users type please" the word is content.
_BEFORE_PLEASE = "".join(rf"(?<!\b{w})" for w in (
    "with without to of for and or the a an than is as like from in on by not type typing write writing shout add put use "
    "include print show using adding ask asks hear".split()))


@dataclass
class Change:
    rule: str
    old: str
    new: str


_SUBS = [
    ("C02", rx(r"!{2,}"), "!"),
    ("C02", rx(r"\?{2,}"), "?"),
    ("C07", None, _S),
    ("C15", rx(rf"{_HEAD}(?:{_SOUND}[ ,.…]*|(?-i:[Hh]m{{2,6}})(?:,|\.{{2,}}|…)[ ,.…]*)(?=\S)"), ""),
    ("C15", rx(rf"{START}{_SOUND}(?:\.{{2,}}|…)?[ ,]*"), ""),
    ("C03", rx(rf"^\s*{alt(_F['greetings'])}(?:\s+(?:sir|bhai|there))?(?:\s*[,!.]+\s*|\s+(?={alt(_F['openers'])}{END}|(?:i|can|could|please|mujhe)\b))"), ""),
    ("C03", rx(rf"{_HEAD}{alt(_F['openers'])}{END}(?!\s+(?:far|many|much|long|that|called)\b)[ ,]*(?=\S)"), ""),
    ("C05", None, {**_P["hinglish"], **_P["hindi_gujarati"]}),
    ("C04", rx(rf"{_SENT}(?:can|could|would|will)\s+you\s+(?:{PLEASE}\s+)+(?={VERBS}\b)"), ""),
    ("C04", rx(rf"{_SENT}(?:can|could|would)\s+you\s+(?={_SURE})"), ""),
    ("C04", rx(rf"{_SENT}{alt(_F['request_openers'])}\s+(?:{PLEASE}\s+)*(?={VERBS}\b)"), ""),
    ("C04", rx(rf"{_SENT}(?:{PLEASE}\s+)+(?={VERBS}\b)"), ""),
    ("C04", rx(rf"(?<=[.!?\n])\s*{alt(_F['closers'])}[\s.!]*$"), ""),
    ("C13", rx(rf"{_BEFORE_PLEASE},?\s+{PLEASE}(?=[\s.!?]*$)"), ""),
    ("C06", None, _P["english"]),
]
_MAPS = {id(m): rx(rf"{START}{alt(m)}{END}") for _, p, m in _SUBS if p is None}


def _vocab():
    """Words the rules may remove, and words they may add."""
    gone, added = words("sir bhai there can could would will you please pls plz kindly " + " ".join(_UMM + _HMM)), words("")
    for group in _F.values():
        gone += words(" ".join(group))
    for table in (*_P.values(), _S):
        gone += words(" ".join(table))
        added += words(" ".join(table.values()))
    return set(gone), set(added)


REMOVABLE, ADDABLE = _vocab()

# "put the cards in order to ..." is about sorting; "a large number of my ..." is not "many my ...".
_SKIP_C06 = rx(r"\b(?:arrang\w*|sort\w*|put|organi[sz]\w*|rank\w*|cards?)\b[^.!?\n]*\bin\s+order\s+to\b"
               r"|\ba\s+large\s+number\s+of\s+(?:my|our|your|his|her|their|its|the|these|those|this|that|them|us|you)\b")
# The prompt may be about these words themselves: "what does umm mean", "a sign that says please".
_ABOUT_WORDS = rx(r"\b(?:say\w*|said|word|phrase|synonyms?|mean|means|meaning|polite\w*|manners|lyrics?|songs?|poems?|rhym\w*|dialogues?"
                  r"|transcri\w*|speech|sounds?|fillers?|sign|called|titled|named|caption|slogan)\b")
_SKIP = {"C06": _SKIP_C06, "C13": _ABOUT_WORDS, "C15": _ABOUT_WORDS}
# Here a repeat can be on purpose.
_SKIP_C08 = rx(r"\b(?:lyrics?|songs?|danc\w*|chants?|rhym\w*|poems?|repeat\w*|twice|sequence|pattern|dialogue|mantra)\b")


def substitute(text, rule, pattern, new, changes):
    def repl(m):
        value = new(m) if callable(new) else new
        changes.append(Change(rule, m.group(), value))
        return value
    return pattern.sub(repl, text)


def tidy(text):
    text = re.sub(r"(?<=\S)[ ]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return re.sub(r"[ ]+(?=[,.!?](?:\s|$))", "", text).strip()


def clean(text, table, disabled=()):
    changes = []
    before = text
    if "C01" not in disabled:
        text = tidy(text)
        if text != before:
            changes.append(Change("C01", "", ""))
    for rule, pattern, new in _SUBS:
        if rule in disabled or (rule in _SKIP and _SKIP[rule].search(text)):
            continue
        if pattern is None:
            mapping = new
            pattern, new = _MAPS[id(mapping)], lambda m, t=mapping: t[" ".join(m.group().lower().split())]
        text = tidy(substitute(text, rule, pattern, new, changes))
    for rule, run in (("C09", restate.drop_restatements), ("C10", restate.drop_synonyms)):
        if rule not in disabled:
            text = tidy(run(text, lambda *c: changes.append(Change(*c))))
    if "C08" not in disabled and not _SKIP_C08.search(text):
        text = tidy(_drop_repeats(text, table, changes))
    return text, changes


def _key(clause, table):
    for k in reversed(list(table)):
        clause = clause.replace(k, table[k])
    found = [w.lower() for w in re.findall(r"[^\s,.;!?।]+", clause)]
    return tuple(w for w in found if w != "hi"), "hi" in found


def _drop_repeats(text, table, changes):
    """Remove a clause only when the very next clause says the same thing."""
    parts = re.split(r"((?:,(?!\d)|[;!?।\n]|\.(?=\s|$))+\s*)", text)
    kept = []                                   # [clause, separator, key, has_hi]
    for i in range(0, len(parts), 2):
        sep = parts[i + 1] if i + 1 < len(parts) else ""
        key, has_hi = _key(parts[i], table)
        if kept and len(key) >= 2 and key == kept[-1][2]:
            last = kept[-1]
            drop = last[0] if has_hi else parts[i]
            changes.append(Change("C08", drop, ""))
            if has_hi:
                last[0] = parts[i]
            last[1], last[3] = sep, last[3] or has_hi
        else:
            kept.append([parts[i], sep, key, has_hi])
    return "".join(c + s for c, s, *_ in kept)


def dropped_locks(changes):
    return [p for c in changes if c.rule == "C08" for p in PLACEHOLDER.findall(c.old)]
