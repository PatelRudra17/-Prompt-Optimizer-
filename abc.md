The 9-step pipeline

┌──────────────┬───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┬───────────────┐
│     Step     │                                                       What it does                                                        │   Uses AI?    │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 0. Save      │ Store the user's exact prompt, never deleted/overwritten. Only the sent version is optimized.                             │ No            │
│ original     │                                                                                                                           │               │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 1. Gate      │ Count tokens with the target model's tokenizer. Skip if very short (~<30 tokens) or mostly code/pasted data.              │ No            │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│              │ Replace must-not-change parts with placeholders: numbers/dates/prices, names/brands/places, code/filenames/backticks,     │               │
│ 2. Lock      │ links/emails, negations ("don't", "not", "never", "only"…), format requests, quoted text. e.g. Write 5 points about React │ No            │
│              │  but don't use code → Write [N1] points about [NAME1] but [NEG1] use code.                                                │               │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 3. Clean     │ Remove filler, repeated requests, fix spelling, strip extra symbols, drop empty openers.                                  │ No            │
│ (rules)      │                                                                                                                           │               │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 4. Compact   │ Turn rambling story-style prompts into a short task sentence.                                                             │ No            │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 5. Small AI  │ Only if needed (long/messy prompts). Optional local model (e.g. Ollama). Must preserve locked placeholders.               │ Optional      │
│ rewrite      │                                                                                                                           │ (local)       │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 6. Count     │ Count every candidate (original, rule-cleaned, AI-rewritten) with the real tokenizer — never word count.                  │ No            │
│ tokens       │                                                                                                                           │               │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 7. Verify    │ Each candidate must pass all: lock check (placeholders intact), requirement check, meaning check (embedding similarity    │ No            │
│              │ high), question check (question stays a question). Any fail → discard.                                                    │ (embeddings)  │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 8. Decide    │ Use candidate only if it saves ≥ a min absolute tokens (e.g. 15) and ≥ a min % (e.g. 15%). Else send original.            │ No            │
├──────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────────┤
│ 9. Unlock +  │ Restore real values, send to main AI, log original vs optimized tokens, rules used, thumbs up/down.                       │ No            │
│ send + log   │                                                                                                                           │               │
└──────────────┴───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┴───────────────┘


Final combined plan

┌──────────────────┬───────┬─────────────────────────────────────────────────────────────────────────────────────┐
│       Step       │ From  │                                    What it does                                     │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 0. Save original │ Both  │ Store the exact prompt and never change it                                          │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 1. Gate          │ Both  │ Skip short, clear prompts and code; start at about 30 tokens, then test the limit   │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 2. Lock          │ Mine  │ Protect whole phrases such as "don't use code", plus numbers, names, links and code │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 3. Clean         │ Mine  │ Remove filler and repeats, use the phrase dictionary, fix only known misspellings   │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 4. Compact       │ Yours │ Turn a long story into a short task                                                 │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 5. Answer limit  │ Mine  │ Replaces the AI rewrite; adds "Only the email" for small tasks                      │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 6. Count         │ Both  │ Count the original, cleaned and compacted versions with the real tokenizer          │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 7. Verify        │ Yours │ Run all four checks: locks, requirements, meaning, question                         │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 8. Decide        │ Mine  │ Send the shortest version that passes; otherwise send the original                  │
├──────────────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────┤
│ 9. Log           │ Mine  │ Save prompt tokens, answer tokens, rules used, retries and thumbs up/down           │
└──────────────────┴───────┴─────────────────────────────────────────────────────────────────────────────────────┘