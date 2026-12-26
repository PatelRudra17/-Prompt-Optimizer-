"""Rules C09 and C10: remove words that only say the same thing again.

"Same" is never guessed: it comes from the approved lists in rules/synonyms.json.
Words that are not in the lists only match themselves."""
import re

from .textutil import END, PLACEHOLDER, START, WORD, alt, load_rules, rx

_R = load_rules("synonyms")
_CONCEPT = {}
for _name, _forms in _R["groups"].items():
    for _f in _forms:
        _CONCEPT.setdefault(tuple(_f.replace("-", " ").split()), set()).add(_name)
_WEAK, _ADJACENT = set(_R["weak"]), set(_R["adjacent"])
_LONGEST = max(map(len, _CONCEPT))

_WHATEVER = rx(rf"\s*,?\s*{START}{alt(_R['whatever'])}{END}")
_MARKED = rx(rf"\s*,?\s*{START}{alt(_R['markers'])}{END}[^,.;!?।\n]*")
_ANY = r"\s*,\s*(?:or\s+|ya\s+)?|\s+(?:or|ya\s+fir|ya|અથવા\s+તો|અથવા)\s+"
_AND = r"\s*,?\s+(?:and|aur|અને)\s+"
_SEP, _SEP_AND = rx(rf"(?:{_ANY})$"), rx(rf"(?:{_AND})$")

_LEAD = rx(rf"^(?:{_ANY}|{_AND})")
# After ", B" the list must continue or end. "clicks the button, the button should" is not a list.
_LIST_END = rx(rf"(?:\s+actually)?(?=\s*(?:[,.;!?।\n]|$)|\s+(?:or|and|ya|aur|અને|અથવા){END})")


def concepts(text):
    """List of meanings; each is a set because "sum" can mean add or total."""
    found = [w.lower() for w in WORD.findall(PLACEHOLDER.sub(" ", text))]
    out, i = [], 0
    while i < len(found):
        for n in range(min(_LONGEST, len(found) - i), 0, -1):
            hit = _CONCEPT.get(tuple(found[i:i + n]))
            if hit:
                out.append(hit)
                i += n
                break
        else:
            if found[i] not in _WEAK:
                out.append({found[i]})
            i += 1
    return out


def covered(part, rest):
    """True when every meaning in `part` is also in `rest`."""
    have = set().union(*concepts(rest)) if rest else set()
    for name, extra in _R["implied"].items():
        if name in have:
            have |= set(extra)
    return all(c & have for c in concepts(part))


def without_marker(text):
    """The removed words without their joining words, for the verifier."""
    text = _LEAD.sub("", _WHATEVER.sub("", text))
    return re.sub(rf"^\s*,?\s*{START}{alt(_R['markers'])}{END}", "", text, flags=re.IGNORECASE)


def drop_restatements(text, record):
    """C09. Only the same sentence counts, so "blue shoes. a shirt, like a blue shirt" is kept."""
    def whatever(m):
        record("C09", m.group(), "")
        return ""

    def marked(m):
        before = re.split(r"[.!?।\n]", m.string[:m.start()])[-1]
        part = without_marker(m.group())
        if PLACEHOLDER.search(part) or not concepts(part) or not concepts(before) or not covered(part, before):
            return m.group()
        record("C09", m.group(), "")
        return ""
    return _MARKED.sub(marked, _WHATEVER.sub(whatever, text))


def drop_synonyms(text, record):
    """C10. "A, B or C" with one meaning becomes "A"."""
    start = 0
    while True:
        spot = _next_synonym(text, start)
        if not spot:
            return text
        cut_from, cut_to = spot
        record("C10", text[cut_from:cut_to], "")
        text = text[:cut_from] + text[cut_to:]
        # We are inside a real list now, so ", C" and "and C" may follow without more proof.
        while tail := _match_at(text, cut_from, _SEP_AND) or _match_at(text, cut_from, _SEP, in_list=True):
            record("C10", text[cut_from:tail], "")
            text = text[:cut_from] + text[tail:]
        start = max(0, cut_from - 80)


def _next_synonym(text, start):
    for m in WORD.finditer(text, start):
        end = _match_at(text, m.end(), _SEP)
        if end:
            return m.end(), end
    return None


def _match_at(text, pos, sep, in_list=False):
    """If text[pos:] is a separator plus a repeat of the words before pos, return where it ends."""
    left_part = re.split(r"[,.;!?।\n]", text[max(0, pos - 80):pos])[-1]
    left = list(WORD.finditer(left_part))[-5:]
    right = []
    for w in WORD.finditer(text, pos, pos + 100):
        if right and not re.fullmatch(r"[ -]+", text[right[-1].end():w.start()]):
            break
        right.append(w)
        # the separator itself may contain a word such as "or"
        if len(right) == 7:
            break
    for skip in range(min(3, len(right))):
        gap = text[pos:right[skip].start()]
        plain = sep is _SEP and gap == " "
        if not (sep.fullmatch(gap) or plain):
            continue
        for r in range(skip, min(skip + 5, len(right))):
            chunk = text[right[skip].start():right[r].end()]
            if PLACEHOLDER.search(chunk):
                break
            new = concepts(chunk)
            if not new or right[r].group().lower() in _WEAK:
                continue
            for w in reversed(left):
                old_text = left_part[w.start():]
                old = concepts(old_text)
                if PLACEHOLDER.search(old_text) or len(old) > len(new):
                    break
                if len(old) == len(new) and all(a & b for a, b in zip(old, new)) and all(len(c) and c <= set(_R["groups"]) for c in new):
                    if plain and not (len(new) == 1 and old[0] & new[0] & _ADJACENT and old_text.lower() != chunk.lower()):
                        continue
                    end = right[r].end()
                    if "," in gap and not in_list:
                        stop = _LIST_END.match(text, end)
                        if not stop:
                            continue
                        end = stop.end()
                    return end
    return None
