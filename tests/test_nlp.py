"""The NLP step with a fake model that wants to delete chosen words, so every guard is tested alone."""
import pytest

from prompt_optimizer import nlp

from .helpers import make


def fake(*parts):
    """A model that is 99% sure about these parts and nothing else."""
    def tagger(text):
        spans = [(text.find(p), text.find(p) + len(p)) for p in parts if p in text]
        return [0.99 if any(a <= m.start() and m.end() <= b for a, b in spans) else 0.01 for m in nlp._WORD.finditer(text)]
    return tagger


def run(text, *parts, **kw):
    return make(tagger=fake(*parts), enable_nlp=True, **kw).optimize(text)


@pytest.mark.parametrize("before,part,after", [
    ("I need a timetable, a study plan, for tonight please help me", "a study plan,", "I need a timetable, for tonight please help me"),
    ("I want a button, like a normal button. Show hello on click", "like a normal button.", "I want a button. Show hello on click"),
    ("What does scarce mean, I mean the word? Give two sentences", "I mean the word?", "What does scarce mean? Give two sentences"),
    ("Mujhe button banana hai matlab normal button. Click pe hello dikhao", "matlab normal button.", "Mujhe button banana hai. Click pe hello dikhao"),
    ("મારે બટન જોઈએ છે એટલે સાદું બટન. હેલો બતાવો", "એટલે સાદું બટન.", "મારે બટન જોઈએ છે. હેલો બતાવો"),
    ("Interview at 11 but exam at 11 so not free at 11. Ask HR", "exam at 11", "Interview at 11 but so not free at 11. Ask HR"),
])
def test_deletes_only_the_part(before, part, after):
    r = run(before, part, disabled_rules={"C09", "C10"})   # these rules would do the same job
    assert (r.text, r.version_used, r.nlp_removed) == (after, "N", [part])


@pytest.mark.parametrize("text,part", [
    ("Write a login page in python and don't use React for it", "don't use React"),
    ("Login page banao python me aur React use mat karo bhai", "React use mat karo"),
    ("Login page banao python me aur React use nhi karna hai", "React use nhi karna"),
    ("મેસેજ લખો પણ એવું ન લાગે કે હું ગુસ્સે છું", "એવું ન લાગે"),
    ("Give me names for a shop, only 5 names in the list", "only 5 names"),
    ("I want to buy shoes, like shoes under ₹1,500 for running", "like shoes under ₹1,500"),
    ("I want a button, like a red button on my page", "like a red button"),
    ("I want a form, a form with name and email on my page", "a form with name and email"),
    ("Exam me bas teen din bache hai padhne ka plan banao", "bas teen din bache hai"),
    ("My bus was late today and what should I tell my boss", "what should I tell my boss"),
    ("Write to my friend Asha, my friend Mira should come too", "my friend Mira"),
])
def test_never_deletes_details(text, part):
    r = run(text, part)
    assert (r.text, r.nlp_removed) == (text, [])


def test_unsure_words_stay():
    text = "I need a timetable, a study plan, for tonight"
    unsure = make(tagger=lambda t: [0.8] * len(t.split()), enable_nlp=True).optimize(text)
    greedy = make(tagger=lambda t: [0.99] * len(t.split()), enable_nlp=True).optimize(text)
    assert unsure.text == greedy.text == text


@pytest.mark.parametrize("after,reason", [
    ("I need a big plan", "nlp_words_changed"), ("I need plan a", "nlp_words_changed"), ("I need a schedule", "nlp_words_changed"),
])
def test_check_catches_bad_edits(after, reason):
    before = "I need a plan, a study plan"
    cut = nlp.Cut(15, 27, before[15:27])
    assert nlp.check(before, after, [cut]) == reason
    assert nlp.check(before, "I need a plan", [cut]) is None


def test_broken_model_sends_original():
    def boom(text):
        raise RuntimeError("broken on purpose")
    r = make(tagger=boom, enable_nlp=True).optimize("I need a timetable, a study plan, for tonight")
    assert (r.text, r.fallback_reason) == (r.original, "crash")


def test_shadow_mode_and_switch():
    text = "I need a timetable, a study plan, for tonight"
    r = run(text, "a study plan,", mode="shadow")
    assert (r.text, r.candidate_text) == (text, "I need a timetable, for tonight")
    assert make(tagger=fake("a study plan,"), enable_nlp=False).optimize(text).text == text
