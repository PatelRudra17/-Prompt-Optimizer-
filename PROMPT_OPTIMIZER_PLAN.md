# Prompt Optimizer: Complete Build Plan

**Status:** Steps 0 to 9 are built and in testing. Shadow mode is the default; Steps 4 and 5 are off. Real prompts, the answer comparison and launch are still to do.
**Scope:** only the Prompt Optimizer. No chat app, Context Optimizer, model router or website builder.

---

## 1. Goal and rules

**Goal:** same or better answers with fewer total tokens.

> Total tokens = prompt tokens + answer tokens + tokens used in retries

**Main rules**

1. If anything is unsure, send the original prompt.
2. Use 0 paid AI tokens to optimize. Only code rules and a small local embedding model are used.
3. Correct meaning comes first. Token saving comes second.
4. Only remove or replace what is on an approved list. The code never guesses.
5. Optimize only the user's new message. Never change the system prompt or old messages, because that can break prompt caching.

**Not in Version 1:** AI rewriting, translation to English, chat history optimization.

---

## 2. Full flow

```
User prompt
   |
[0] Save original
   |
[1] Gate ---------------- short / code / unsure ----> send original
   |
[2] Lock important parts
   |
[3] Clean with rules ---------> version A (cleaned)
   |
[4] Compact ------------------> version B (compacted, only if a pattern matches)
   |
[5] Answer limit (small tasks only, added to A and B)
   |
[6] Unlock, then count tokens of original, A and B
   |
[7] Verify A and B ------ check fails ----> reject that version
   |
[8] Decide -------------- none passes ----> send original
   |
Send the chosen prompt
   |
[9] Log the result

Any crash or timeout, at any step ----> send original
```

---

## 3. Every step in detail

### Step 0: Save original

- Store the exact text, including spaces, emoji and spelling mistakes.
- Never edit or overwrite it. The user always sees their own words in the chat.
- All later steps work on a copy.

### Step 1: Gate

Send the original without changes when:

| Condition | Starting value |
|---|---|
| Prompt is empty or only spaces | always |
| Prompt is short | under 30 tokens |
| Prompt is mostly code or pasted data | over 50% of the text |
| Prompt is extremely long | over 20,000 characters |

If a prompt contains both text and code, optimize only the text and lock the code.
These values are starting guesses. Change them after testing.

### Step 2: Lock

Replace important parts with unique placeholders such as `⟦L1⟧`, so later rules cannot change them.

| Type | Examples |
|---|---|
| Code | code blocks, backticks, `user_id`, `app.py` |
| Links and contacts | URLs, emails, phone numbers |
| Quoted text | anything inside quotes |
| Numbers | 5, ₹500, 50%, 2026, 10:30 am |
| Names | React, Ahmedabad, Sweet Crumbs |
| Format requests | "in a table", "under 100 words", "in Hindi" |
| Negative or limiting clauses | "don't use code", "code use mat karo", "only 3 points" |

**Lock the whole clause, not only the negative word.** In Hinglish and Gujarati the negative word often comes in the middle or at the end ("code use mat karo"), so lock from the previous comma, full stop or joining word to the next one.

**Negative and limiting words to detect**

| Language | Words |
|---|---|
| English | not, don't, never, no, without, only, except, unless, avoid |
| Hinglish | nahi, nahin, mat, bina, sirf, ke alawa |
| Hindi | नहीं, मत, बिना, सिर्फ, केवल |
| Gujarati (English letters) | nathi, nahi, vagar, sivay, fakt |
| Gujarati | નહીં, નથી, વગર, સિવાય, ફક્ત, માત્ર |

**Lock order:** code → links → quotes → negative clauses → format requests → numbers → names.
Bigger parts are locked first, so a number inside a link is not locked twice.

**Finding names:** use capital letters in the middle of a sentence plus a list of known technical names. This will miss names typed in small letters. That is acceptable because Step 3 only changes words on the approved list, so an unknown name is left alone.

If the user's text already contains `⟦` or `⟧`, send the original.

### Step 3: Clean

Rules run in this order. Every rule has an ID and an on/off switch.

| ID | Rule | Before | After |
|---|---|---|---|
| C01 | Extra spaces and blank lines | `write   an email` | `write an email` |
| C02 | Repeated symbols | `help!!!!` | `help!` |
| C03 | Empty openers | `so basically i was thinking that` | *(removed)* |
| C04 | Request filler | `i want you to please write` | `write` |
| C05 | Hinglish filler | `mujhe ye bata do ki` | `batao` |
| C06 | Long phrases | `due to the fact that` | `because` |
| C07 | Known misspellings | `explian` | `explain` |
| C08 | Exact repeated sentences or clauses | `keep it short, keep it short` | `keep it short` |
| C09 | "matlab / એટલે કે / like" part that adds nothing new to the same sentence | `ek button matlab ek normal button` | `ek button` |
| C10 | List of approved same-meaning words | `errors, mistakes and bugs` | `errors` |
| C13 | "please" at the very end | `use simple words please` | `use simple words` |
| C15 | Sounds such as umm, uhh and "hmm," | `umm explain rain` | `explain rain` |

**Starting phrase list (grow it from real prompts)**

| Phrase | Replace with |
|---|---|
| in order to | to |
| due to the fact that | because |
| at this point in time | now |
| in the event that | if |
| a large number of | many |
| i want you to | *(remove)* |
| can you please | *(remove only if the "question" rule below allows it)* |
| so basically | *(remove)* |
| mujhe ye bata do ki | batao |

**Safety rules for cleaning**

- Never fix spelling with a general spell checker. It can break Hinglish words and names.
- Match whole words only. "so" must not match inside "some".
- "can you please write…" is a request, so its opener can be removed. "can you eat this after surgery?" is a real question, so keep it. Remove "can you" only when an approved action word follows, such as write, explain, make or list.
- Do not remove a greeting if the greeting is the whole message.
- C08 ignores capital letters, punctuation and the emphasis word "hi" in Hinglish when comparing. Keep the copy that contains "hi", because it can also mean "only".
- Do not remove repeats inside poems, lyrics, lists or pasted data.

### Step 4: Compact

Shorten story-style requests with fixed patterns. No AI is used. If no pattern matches, skip this step.

| ID | Pattern | Result |
|---|---|---|
| P01 | `I want to make X` | `Make X` |
| P02 | `and I want that it should Y` | `, Y` |
| P03 | `and I also want X in it` | `, X` |
| P04 | `and also X` | `, X` |

**Example**

- Before: "I want to make a website for my restaurant and I want that it should work on mobile also and I also want a contact form in it and also a menu section."
- After: "Make a website for my restaurant, work on mobile, contact form, menu section."

This is the riskiest step, so **build it last** and keep version A as a backup.

### Step 5: Answer limit

Add a very short instruction only when the task is clearly small.

| Task | Text to add |
|---|---|
| Email | Only the email. |
| Caption | Only the caption. |
| Translation | Only the translation. |
| Title or name | Only the title. |

**Do not add it when:**

- the user asks for an explanation, reasons, tips or several versions;
- the task is study help, code, analysis or a detailed answer;
- the user already gave the same instruction;
- the task type is not clear.

Never invent a word limit. Use one only if the user gave it.

### Step 6: Unlock and count

1. Put every locked part back exactly as it was.
2. If any placeholder is missing or left over, reject that version.
3. Count the final text of the original, version A and version B.

| Main model | How to count |
|---|---|
| OpenAI | `tiktoken`, with the correct encoding for the model |
| Claude, Gemini | the provider's token counting API, or a local estimate marked as "estimate" |
| Open models | the model's own Hugging Face tokenizer |

A counting API needs a network call and can be slow. Use a local estimate while the user waits, and use the real token numbers from the main AI's response in the log.

### Step 7: Verify

A version must pass **all four checks**.

| Check | How it works |
|---|---|
| **1. Locks** | Every locked part is present and exactly the same. The number of copies may drop only if rule C08 removed a repeated clause |
| **2. Requirements** | Every important word from the original is still present, or an approved rule recorded why it was removed or replaced. No new words are allowed, except from the phrase list or Step 5 |
| **3. Meaning** | Similarity from a local multilingual embedding model is above the limit. Start at 0.85 and tune it with test prompts |
| **4. Question** | A real question is still a question |

**How check 2 works without AI:** each rule writes every change into a change list (rule ID, old text, new text). The check compares the original with the new version. If a difference is not in the change list, reject the version.

Check 3 is only extra protection. "Use code" and "don't use code" can get a high similarity score, so checks 1 and 2 are more important.

**Suggested embedding model to test first:** `paraphrase-multilingual-MiniLM-L12-v2`. Check its results on Hinglish and Gujarati before trusting it.

### Step 8: Decide

1. Remove every version that failed a check.
2. If no version is left, send the original.
3. Compare token counts **without** the Step 5 text. The new version must be shorter than the original.
4. Choose the shortest one. If two are equal, choose version A because it is safer.
5. The Step 5 text may make the final prompt up to 5 tokens longer than the original. If it adds more, remove the Step 5 text.

### Step 9: Log

| Field | Example |
|---|---|
| request_id | unique ID |
| original_prompt, sent_prompt | saved only with user consent |
| version_used | original / A / B |
| fallback_reason | short_prompt, lock_failed, timeout, crash |
| rules_used | C03, C04, C08 |
| original_tokens, sent_tokens | from the tokenizer |
| answer_tokens | from the main AI's response |
| retry | yes / no |
| user_feedback | up / down / used "Send original" |
| time_ms | time used by the optimizer |
| rules_version | 1.0 |

Without consent, save only the numbers and rule IDs, not the text.
A logging failure must never stop the prompt from being sent.

---

## 4. Full example

**Original**

> hello so basically i want ki tum mujhe please ek email likh do mere manager ko ki i will not come tomorrow becoz of fever, short rakhna, short hi rakhna, max 50 words

| Step | Result |
|---|---|
| 1. Gate | Long enough, continue |
| 2. Lock | "i will not come tomorrow becoz of fever" and "max 50 words" |
| 3. Clean | Remove "hello so basically", "i want ki tum mujhe", "please" and the repeated "short rakhna" |
| 4. Compact | No pattern matches, skip |
| 5. Answer limit | Email task, add "Only the email." |
| 6. Unlock + count | Put locked parts back and count both versions |
| 7. Verify | All four checks must pass |
| 8. Decide | Shorter and safe, so use version A |

**Sent**

> ek email likh do mere manager ko ki i will not come tomorrow becoz of fever, short hi rakhna, max 50 words. Only the email.

"becoz" stays because it is inside a locked clause. This is correct: safety is more important than one spelling fix.

---

## 4b. NLP step (version N)

Version N = rules (without C09 and C10) + a small local model that marks each word keep or delete. Code: `prompt_optimizer/nlp.py`.

- The model only gives scores. It cannot write or change a word.
- A part is deleted only if the model is at least 95% sure (`nlp_min_score`), it has no negative word, and any number, name, colour, day or other detail in it is also said elsewhere in the prompt.
- Check: the result must be exactly the original minus the recorded parts, with every lock, detail and question kept. Then the four normal checks run.
- Turn it off with `enable_nlp=False` or `--no-nlp`. `result.nlp_removed` lists the deleted parts.

**Result on topics the model never saw (300 real prompts, 5 rounds, measured without the other rules):** 5.6% tokens saved, 79 prompts changed, 28 differ from the labels, about 13 of those lose something or break the sentence. This does not pass the launch check "0 meaning changes", so keep shadow mode on.

**To improve it:** correct or add labels in `training/labels.txt` and `training/tricky.txt`, then run
`python -m training.train fold 0` (to 4), `python -m training.evaluate`, `python -m training.train final`, `python -m training.holdout_test`.

---

## 5. Technology

| Part | Choice | Reason |
|---|---|---|
| Language | Python 3.10+ | Good for text work, already installed |
| Rules | `re` and JSON files | Simple, fast, easy to edit |
| Token count | `tiktoken` first | Runs locally |
| Meaning check | `sentence-transformers` | Runs locally, no API cost |
| Log | SQLite | One file, no server needed |
| Tests | `pytest` | Standard Python testing |
| API (later) | FastAPI | Easy to connect to the chat app |

### Folder structure

```
prompt optimizer project/
|-- prompt_optimizer/
|   |-- pipeline.py        # runs all steps, handles crash and timeout
|   |-- gate.py            # Step 1
|   |-- lock.py            # Step 2 and unlock
|   |-- clean.py           # Step 3
|   |-- compact.py         # Step 4
|   |-- answer_limit.py    # Step 5
|   |-- tokens.py          # Step 6
|   |-- verify.py          # Step 7
|   |-- decide.py          # Step 8
|   |-- log.py             # Steps 0 and 9
|   |-- config.py          # limits and on/off switches
|   `-- rules/
|       |-- filler.json
|       |-- phrases.json
|       |-- spelling.json
|       `-- negations.json
|-- tests/
|   |-- prompts.jsonl      # real test prompts
|   |-- test_steps.py
|   |-- test_meaning.py
|   `-- test_strange_input.py
|-- benchmark/
|   `-- compare.py         # original vs optimized answers
`-- requirements.txt
```

### Main function

```python
result = optimize(prompt="...", model="target-model-name")

result.text              # prompt to send
result.version_used      # "original", "A" or "B"
result.original_tokens
result.sent_tokens
result.rules_used        # ["C03", "C08"]
result.fallback_reason   # None, or why the original was used
```

### Settings

```python
MODE = "shadow"            # off / shadow / live
MIN_TOKENS = 30
MAX_CHARS = 20_000
MAX_CODE_SHARE = 0.50
MIN_SIMILARITY = 0.85
MAX_EXTRA_TOKENS = 5
TIMEOUT_MS = 200
ENABLE_COMPACT = False
ENABLE_ANSWER_LIMIT = False
```

Load the tokenizer and embedding model when the app starts, not during the first prompt. Otherwise the first request will reach the time limit.

---

## 6. Error handling

| Problem | Action |
|---|---|
| Any step crashes | Send original, log the error |
| Total time is over the limit | Send original |
| Placeholder is missing or left over | Reject that version |
| Embedding model does not load | Send original for all prompts and show a warning in the log |
| Tokenizer for the model is unknown | Send original |
| Log database fails | Send the prompt normally, skip the log |
| One rule causes mistakes | Turn off that rule only |

---

## 7. Testing

### Test prompts: at least 100

| Group | Number |
|---|---|
| English | 30 |
| Hinglish | 30 |
| Gujarati (both scripts) | 20 |
| Tricky: negatives, prices, dates, names | 20 |

Write these for each prompt: text, language, task type, parts that must stay, and whether it should be optimized. Remove personal information first.

Keep about 30% of the prompts separate and do not look at them while writing rules. They show whether the rules work on new prompts.

### Test types

1. **Rule tests:** each rule has examples that should change and examples that should not.
2. **Meaning tests:** a person compares the original and the new prompt.
3. **Strange input:** empty text, only emoji, only code, very long text, mixed languages, text containing `⟦L1⟧`.
4. **Repeat test:** optimize the result again. The meaning must not be damaged.
5. **Failure tests:** make each step crash on purpose and confirm that the original is sent.
6. **Answer test:** get answers for both prompts, hide which is which, and let a person choose the better one.

The answer test uses paid tokens because it calls the main AI. Start with about 30 prompts.

### Tricky cases that must pass

| Prompt contains | Must not become |
|---|---|
| "don't use code" | "use code" |
| "code use mat karo" | "code use karo" |
| "only 3 points" | "3 points" |
| "₹1,500" | "₹1500" or "₹500" |
| "can you eat this after surgery?" | "eat this after surgery" |
| "translate 'please kindly wait'" | "translate 'wait'" |

---

## 8. Launch checks

All must be true before going live:

- [ ] 0 meaning changes in all test prompts
- [ ] 0 crashes on strange input
- [ ] Every failure test sends the original
- [ ] Answers are equal or better in the blind comparison
- [ ] Average total tokens are lower than before
- [ ] Optimizer finishes within 200 ms for 95% of prompts
- [ ] "Send original" button works
- [ ] User consent is ready before any prompt text is saved

Passing these checks does not prove that errors are impossible. It shows that none were found in the test set, so keep watching after launch.

---

## 9. Build phases

| Phase | Work | Finished when |
|---|---|---|
| **1. Collect** | 100+ real prompts with labels | All four groups are complete |
| **2. Safe base** | Steps 0, 1, 2, 6, 7, 8, 9 and error handling | Text goes through lock and unlock with no change; all failure tests pass |
| **3. Clean** | Step 3 with about 20 filler, phrase and spelling entries | 0 meaning changes in the tests |
| **4. Benchmark** | Compare tokens and answers | Real savings are known |
| **5. Shadow mode** | Run on real use but send the original | No meaning changes in a manual review of at least 100 results |
| **6. Go live** | Send optimized prompts and show the "Send original" button | All launch checks pass |
| **7. Answer limit** | Turn on Step 5 | Answer tokens drop and quality stays the same |
| **8. Compact** | Turn on Step 4 | 0 meaning changes and extra savings are clear |

Repeat all tests after every phase from 3 onward.

---

## 10. What to measure

| Measure | Meaning |
|---|---|
| Meaning errors | Most important, target is 0 in tests |
| Total tokens saved | Prompt + answer + retries |
| Prompt tokens saved | Saving from Steps 3 and 4 only |
| Optimized share | How many prompts were changed |
| Fallback share | How often the original was sent, and why |
| Retry rate | Should not increase |
| "Send original" rate per rule | Shows which rules are bad |

**Honest expectation:** long and repetitive prompts can save a good amount. Short and clear prompts will save almost nothing. Do not promise a saving percentage before the benchmark.

---

## 11. Risks

| Risk | Protection |
|---|---|
| Meaning changes | Locks, change list, four checks, original as backup |
| Hinglish words damaged | Approved lists only, no general spell checker |
| Meaning check is weak in Gujarati | Test it first; if it is weak, send Gujarati prompts as original |
| Savings are too small | Measure in Phase 4 before building more |
| Answer becomes too short | Step 5 only for clear, small tasks |
| Too many rules become hard to manage | Every rule has an ID, tests and a switch |
| Private data in logs | Consent, no text by default, option to delete |

---

## 12. After Version 1

Consider these only if the test results support them:

1. **Small AI rewrite** for very messy prompts. Add it only if:
   `cost saved on the main AI > cost of the rewrite`
2. **More phrases** from real prompts, each with tests.
3. **Better Hindi and Gujarati support.**
4. **Answer limit for short prompts.** The gate currently skips them, but "write a leave email" may also benefit from "Only the email."

---

## 13. Decisions needed before building

| Decision | Suggested choice |
|---|---|
| Which main AI model comes first? | One model only; the token counter depends on it |
| Where will the 100 prompts come from? | Your own chats and friends, with permission |
| Which languages come first? | English and Hinglish, then Gujarati |
| How will it be used first? | Python module with a command line test, then an API |

**First task:** collect the 100 test prompts.
