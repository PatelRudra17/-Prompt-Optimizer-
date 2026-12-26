import pytest

from prompt_optimizer import answer_limit, clean, lock, verify
from prompt_optimizer.clean import Change

from .helpers import make

opt = make()
full = make(enable_compact=True, enable_answer_limit=True)

CHANGES = [
    ("write   an    essay about dogs", "write an essay about dogs"),
    ("I have an exam tomorrow. Please give me a list of topics", "I have an exam tomorrow. give me a list of topics"),
    ("so basically i was thinking that dogs are nice", "dogs are nice"),
    ("Can you please write a story about dogs", "write a story about dogs"),
    ("I want you to please explain rain", "explain rain"),
    ("mujhe ye bata do ki rain kaise hoti hai", "batao rain kaise hoti hai"),
    ("Make me a login page, sign-in page or user authentication page, whatever you call it.", "Make me a login page."),
    ("I need a search bar, search box, search field or whatever it is called where I can search", "I need a search bar where I can search"),
    ("find errors, mistakes and bugs in my code", "find errors in my code"),
    ("save my data, store my information and keep my records in a file", "save my data in a file"),
    ("Mujhe ek button banana hai matlab ek normal button jo click karne wala button hota hai.", "Mujhe ek button banana hai."),
    ("plus addition minus subtraction kar sake", "plus minus kar sake"),
    ("I left due to the fact that it rained", "I left because it rained"),
    ("please explian rain", "explain rain"),
    ("Write a story. Keep it short, keep it short", "Write a story. Keep it short"),
    ("short rakhna, short hi rakhna", "short hi rakhna"),
    ("explain rain. Thanks in advance!", "explain rain."),
    ("Well, explain rain", "explain rain"),
    ("I need your help to write a story about dogs", "write a story about dogs"),
    ("I am looking for you to explain rain", "explain rain"),
    ("batao rain kaise hoti hai. Shukriya!", "batao rain kaise hoti hai."),
    ("kya aap mujhe bata sakte hain ki rain kaise hoti hai", "batao rain kaise hoti hai"),
    ("कृपया मुझे बताइए कि बारिश कैसे होती है", "बताइए बारिश कैसे होती है"),
    ("મને જણાવો કે વરસાદ કેવી રીતે પડે છે", "જણાવો વરસાદ કેવી રીતે પડે છે"),
    ("list things to check prior to buying a car", "list things to check before buying a car"),
    ("tell me what I should eat on a daily basis", "tell me what I should eat daily"),
    ("describe a robot that is able to swim", "describe a robot that can swim"),
    ("list good grammer books", "list good grammar books"),
    ("explain rain in simple words please", "explain rain in simple words"),
    ("explain rain in simple words, please.", "explain rain in simple words."),
    ("umm write a story about dogs", "write a story about dogs"),
    ("Hmm, explain rain", "explain rain"),
    ("make a page, umm, with a menu", "make a page, with a menu"),
    ("make a uhhh page about dogs umm.", "make a page about dogs."),
]
SAME = [
    "can you eat this after surgery?", "can you make money from blogging in India?", "can you explain yourself to a judge?",
    "don't use code", "code use mat karo", "only 3 points", "₹1,500", "hello world program in java",
    "translate 'please kindly wait'", "`in order to`", "```\nx  =  1;;  # in order to\n```",
    "summarize this: please kindly wait in order to enter", "some sofas are soft", "explian_value and teh.py",
    "a\tb\tplease kindly", "I want to learn cooking", "explain cats, give example, explain dogs, give example",
    "End the letter with thanks in advance", "The card should say, thank you", "So far I have read two books", "So many people fail",
    "A large number of my family members like tea", "Put the cards in order to win", "Dance steps: step left, step left, turn",
    "When someone clicks that button, the button should show hello",
    "message aana chahiye matlab hello ka message", "My shoes are blue. I want a shirt, like a blue shirt", "I like black", "I want fruit, like apples",
    "delete data and records", "save my store", "even or odd", "photo or video", "add name, sum price", "black text, white page", "I need a tool like a hammer",
    "check code, delete code", "login or register", "Python code, Java code", "show total and sum",
    "well water is hard, explain it", "Make it red. Actually, make it blue", "explain hmm in machine learning", "Hmm training steps",
    "Umm Kulthum was a singer", "UMM admission dates", "what does umm mean", "remove umm from my transcript",
    "make a sign that says please", "show an alert when users type please", "end the email with please", "teach my son the word please",
    "write a letter to give thanks", "paint it with the help of my brother", "is she able to swim",
    "Write a song that goes clap your hands, clap your hands", "She will have to do it, do it",
]


@pytest.mark.parametrize("before,after", CHANGES)
def test_rule_changes(before, after):
    assert opt.optimize(before).text == after


@pytest.mark.parametrize("text", SAME)
def test_must_not_change(text):
    assert full.optimize(text).text == text


@pytest.mark.parametrize("text", [t for t, _ in CHANGES] + SAME)
def test_lock_unlock_roundtrip(text):
    assert lock.unlock(*lock.lock(text)) == text


def test_repeated_symbols():
    assert clean.clean("Help me now!!!! It is broken????", {})[0] == "Help me now! It is broken?"


def test_compact_example():
    text = ("I want to make a website for my restaurant and I want that it should work on mobile also "
            "and I also want a contact form in it and also a menu section.")
    r = full.optimize(text)
    assert (r.version_used, r.text) == ("B", "Make a website for my restaurant, work on mobile, contact form, menu section.")


def test_plan_example():
    r = full.optimize("hello so basically i want ki tum mujhe please ek email likh do mere manager ko ki i will not come "
                      "tomorrow becoz of fever, short rakhna, short hi rakhna, max 50 words")
    assert r.text == ("ek email likh do mere manager ko ki i will not come tomorrow becoz of fever, short hi rakhna, "
                      "max 50 words. Only the email.")
    assert r.sent_tokens < r.original_tokens


@pytest.mark.parametrize("text,limit", [
    ("write an email to my boss", "Only the email."), ("give me a caption for my cafe", "Only the caption."),
    ("write an email and explain why it works", ""), ("write 3 versions of an email", ""), ("build an email validator", ""),
    ("write an essay on dogs", ""), ("don't write an email", ""), ("write an email, only the email", ""),
])
def test_answer_limit(text, limit):
    assert answer_limit.answer_limit(lock.lock(text)[0], text) == limit


# The verifier must catch bad rules by itself.
@pytest.mark.parametrize("before,after,changes,reason", [
    ("write ⟦L1⟧ points", "write points", [], "lock_failed"),
    ("⟦L1⟧ and ⟦L2⟧", "⟦L2⟧ and ⟦L1⟧", [], "lock_failed"),
    ("write about dogs", "write about", [], "requirement_failed"),
    ("write about dogs", "write about", [Change("C04", "dogs", "")], "requirement_failed"),
    ("write about dogs", "write about cats", [Change("C06", "dogs", "cats")], "requirement_failed"),
    ("write about dogs", "write about", [Change("C08", "dogs", "")], "requirement_failed"),
    ("a red shirt, like a blue shirt", "a red shirt", [Change("C09", ", like a blue shirt", "")], "requirement_failed"),
    ("cats or dogs", "cats", [Change("C10", " or dogs", "")], "requirement_failed"),
    ("is it safe?", "is it safe", [], "question_failed"),
])
def test_verifier_catches_bad_rules(before, after, changes, reason):
    assert verify.verify(before, after, changes, before, after, lambda a, b: 1.0, 0.85) == reason


def test_meaning_score_can_reject():
    r = make(similarity=lambda a, b: 0.1).optimize("please explain rain")
    assert (r.text, r.fallback_reason) == ("please explain rain", "meaning_failed")


def test_rule_switch():
    assert make(disabled_rules={"C08"}).optimize("be kind, be kind").text == "be kind, be kind"
    assert clean.clean("be kind, be kind", {})[0] == "be kind"
