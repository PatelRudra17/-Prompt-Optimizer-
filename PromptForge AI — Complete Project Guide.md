# PromptForge AI — Complete Project Guide

Dec 8, 2026 · Rudra

## 1. Project background (from the ChatGPT handoff)

PromptForge AI is an AI chat platform, not just a prompt-shortening website. Users chat normally; in the background two engines run before the request goes to the chosen main AI model through an API. A Developer API/SDK sits on top so other AI apps can use the same engine. All later sections of this document build on this base.

### The two engines

1. **Prompt Optimizer** — shortens the new prompt only when it is safe and worth it. It keeps the original prompt, protects requirements, negations, numbers and code names, counts real tokens with the target model's tokenizer, and leaves the prompt unchanged when rewriting would not help ("Intelligent No-Optimization").
2. **Context Optimizer** — keeps the full original conversation stored separately and indexes new messages as they arrive. For each new request it uses local hybrid search (meaning-based search plus exact keyword search, recency, project links, protected rules and dependencies) to pick the minimum sufficient context. If that might not be enough, it pulls in more, up to the full relevant history.

### Guardrails for all work on this project

- The 15,000 → ~2,000 token example is only an illustration. It is not a target or a proven result.
- Leaving context out of one request is different from deleting data. Nothing gets deleted by retrieval. No promise of perfect retrieval or identical outputs.
- Prefer local-first retrieval over an LLM rereading the whole history. Extra model calls are fine only when their benefit justifies their cost.
- The real measure of success is total cost per correctly completed task. That includes output and reasoning tokens, caching effects, overhead, retries and infrastructure, not just how many tokens were cut.
- Keep core features separate from future ideas (Context Passport, Time Machine, Cost Router, and so on).
- Be honest about competitors like LLMLingua, Mem0, LiteLLM and LangSmith, and check current prices, models and laws (like India's DPDP Act) with a search instead of relying on old facts.
- Use simple English, explain step by step, and give examples.

## 2. The two-stage idea and first suggestions

Rudra's idea has two stages that share one engine:

- **Stage 1 – Smart Chat:** daily chat tasks (questions, emails, study help). PromptForge optimizes the prompt and context so each answer uses fewer tokens. This optimization is for chat and daily tasks only, not for building.
- **Stage 2 – Smart Builder:** the user says "build me a website/app." PromptForge first turns the prompt into a clean plan, then builds it using far fewer tokens than normal AI builders, so users spend less money.

### 2.1 Honest view

Stage 2 is where the real money and the real pain are. Today's AI builders charge per message or per token, and users complain they run out fast. For example, Bolt's token use grows with codebase size, so the same edit costs more as the project grows, and free users hit daily limits quickly on complex projects. Reviewers also say Bolt's Pro tier rarely covers a full month of active development before overages start. So "build more, spend less" solves a pain people already feel and pay for.

Stage 1 is useful but harder to earn from. Most chat users pay a flat monthly fee, so saving tokens does not lower their bill. It lowers your bill (you pay the API). That is still valuable: lower cost lets you charge less than others or keep more profit. Do not market it to users as "you save money."

Competition is strong. Lovable, Bolt.new, v0, Replit and Cursor are big and well funded, and they already use cost tricks. For example, in Lovable visual edits like color and font changes use zero credits. So "we use fewer tokens" alone will not win. You need a niche + a clear cost advantage.

**Suggestion:** build one engine (PromptForge Engine) and use it in both products. Use Stage 1 to test and improve the engine quickly. Then put most of the energy into Stage 2.

### 2.2 Where tokens are wasted

In chat (Stage 1):

1. The whole old conversation is sent again every turn.
2. Long, repeated, messy prompts.
3. A big expensive model is used even for simple questions ("what is 2+2").
4. The same common questions are answered again and again.

In building (Stage 2) — much bigger waste:

1. The AI rewrites whole files to change one line. Output tokens usually cost several times more than input tokens.
2. The whole codebase is sent every time, even for a small button fix.
3. Error loops. AI writes code, it breaks, AI fixes it, it breaks again. Each loop costs money.
4. Boilerplate is generated from zero. Navbar, login page and footer get written fresh every time.
5. Unclear prompts cause rework. "Make a shop website" → AI guesses → user says "no, not like this" → rebuild. Rework is the biggest hidden cost.
6. Small changes go through the AI. Changing a color or a text through AI is a waste.

### 2.3 How the full system works

Stage 1 – Smart Chat flow:

```
User prompt
|
v
[1] Save original (never changed)
|
v
[2] Is it simple? --yes--> cheap/small model or cache answer
| no
v
[3] Prompt Optimizer (local rules, skip if already short)
|
v
[4] Context Optimizer (local search: pick only needed old messages)
|
v
[5] Check: nothing important lost? --no--> add more context / use original
| yes
v
[6] Send to main AI (with prompt caching)
|
v
[7] Show answer + record real cost
```

- **[2] Model router:** sends easy tasks to a cheap model and hard tasks to a strong model. This alone can save a lot, often more than prompt shortening.
- **[6] Prompt caching:** many providers charge much less for repeated input that starts the same way (system prompt, project rules). Keep that front part fixed so the cache works. If the optimizer changes that front part every time, the cache discount is lost. Optimize the new message, not the stable prefix.

Stage 2 – Smart Builder flow:

```
"Build a website for my bakery"
|
v
[1] Plan step: cheap model turns prompt into a short SPEC
    + asks 2-3 quick questions (pages? colors? contact form?)
|
v
[2] Pick a ready TEMPLATE from your library (no tokens)
|
v
[3] AI generates only the CUSTOM parts (text, sections, logic)
|
v
[4] Run linter/build locally (free) --error--> fix with rules first,
|                                              AI only if needed (max 2 tries)
v
[5] Live preview
|
v
[6] User edits:
    small change (color/text/image) -> visual editor, 0 tokens
    big change -> AI edits only the needed files, using DIFFS
```

- **Spec:** a short structured plan, like `pages: home, menu, contact | style: warm, brown | features: order form`. Much smaller than a long chat history.
- **Diff (patch):** instead of rewriting a 300-line file, the AI says "change line 42 from X to Y." Far fewer output tokens.
- **Repo map:** a small summary of the project (file names, function names) sent instead of the full code. The AI asks for a full file only when it needs it.

### 2.4 Token-saving methods ranked by impact (Stage 2)

| Rank | Method | Why it saves | Type |
|------|--------|--------------|------|
| 1 | Templates + component library | Boilerplate costs 0 tokens | Jugaad |
| 2 | Spec + clarifying questions first | Stops expensive rework | Product idea |
| 3 | Diff edits, not full rewrites | Cuts costly output tokens | Technical |
| 4 | Repo map + send only relevant files | Cuts input tokens | Technical (Context Optimizer) |
| 5 | Local linter/compiler before AI | Many errors fixed for free | Technical |
| 6 | Model routing (cheap for small, strong for hard) | Pay big-model price only when needed | Technical |
| 7 | Visual editor for small changes | 0 tokens for colors/text | Jugaad |
| 8 | Prompt caching (fixed system prompt + design rules) | Discounted repeated input | Technical |
| 9 | Retry limit + "ask user" | Stops endless error loops | Product rule |

The Prompt Optimizer and Context Optimizer fit in at #2 and #4. They are important, but templates, diffs and routing will probably save more. This is an estimate; test it on your own benchmark.

### 2.5 Where to build it (tech stack)

Use what you already know (FastAPI and React); do not learn a new stack for this.

| Part | Suggested choice | Why |
|------|------------------|-----|
| Frontend | React / Next.js | You know React |
| Backend | FastAPI (Python) | You know it; good for AI work |
| Main database | PostgreSQL | Stores original chats safely |
| Vector + keyword search | pgvector + Postgres full-text search | One database instead of Postgres + Qdrant at the start; simpler |
| Embeddings | Small local Sentence Transformers model | No paid API for search |
| Token counting | Each provider's tokenizer (e.g. tiktoken for OpenAI) | Word count is not token count |
| Multi-model access | LiteLLM (open-source gateway) | Do not build provider connections yourself |
| Cache | Redis | Repeated answers, sessions |
| Small local model (optional) | Ollama + a small open model | Free classification/rewrites |
| Builder sandbox (Stage 2) | Docker containers on a server, or in-browser runtime | Generated code runs safely, isolated |
| Hosting (start) | A cheap VPS or Railway/Render | Low cost while testing |

Check current pricing and free tiers of hosting and API providers before choosing; they change often.

### 2.6 Build order

1. **Phase 0 – Benchmark first (1–2 weeks).** Make a test set: about 30 chat tasks and 10 small website tasks. Run them the normal way and record cost and quality. This is the "before" number; without it you can never prove savings to users or judges.
2. **Phase 1 – Smart Chat MVP.** Chat UI + model router + context retrieval + cost dashboard. Run the same test set and compare.
3. **Phase 2 – Smart Builder MVP in a narrow niche.** Do not build "any app" at first. Start with one type: landing pages / small business websites. This connects with Pigeon Designs: design work can become the first template library, and freelance clients can be the first real test users.
4. **Phase 3 – Grow.** More app types, developer API, team plans.

### 2.7 Problems and solutions

| # | Problem | Technical solution | Jugaad / other solution |
|---|---------|--------------------|-------------------------|
| 1 | Optimizer itself costs more than it saves | Local rules + local search, no LLM for every prompt | Skip optimization for short prompts entirely |
| 2 | Shortened prompt changes meaning | Constraint Lock + checks for numbers, "not", names | Show "original vs optimized" and let the user pick; a "send as-is" button |
| 3 | Retrieval misses an important old message | Hybrid search + fallback to more context | Let users pin important messages ("always remember this") |
| 4 | AI builder gets stuck in error loops | Local linter first, max 2 AI fix tries | After 2 fails, ask the user a simple "what's wrong?" question |
| 5 | Big competitors already do this | Measure and publish real cost per finished site | Pick a niche they ignore |
| 6 | No money for API bills as a student | Cheap models for most work, strong model only for hard parts | Startup credit programs, hackathon prizes, BYOK (user brings own API key) at the start |
| 7 | Users do not trust savings claims | Real token/cost dashboard per message | Show "this site cost ₹X to build" after every project |
| 8 | Security of stored chats and code | Encryption, user isolation in vector search, sandboxing | Start with no-login local mode for testing so there is less sensitive data |
| 9 | Users write in Hinglish/Gujarati | Language detection + translation | See jugaad idea 3 below |
| 10 | Prompt caching breaks if you change prompts | Keep system prompt and rules fixed; optimize only the new part | Put all stable info at the top of every request |

### 2.8 Jugaad and out-of-the-box ideas

1. **Template-first, AI-second.** Like a tailor who keeps ready-made shirts and only adjusts the fit. 80% of a bakery site is the same as other shop sites; only the custom 20% needs AI.
2. **"Ask before you build."** Two or three tappable questions (pages, colors, features) cost almost nothing but can save several rebuilds.
3. **Indian language angle.** Text in Indian scripts often uses more tokens than the same meaning in English, depending on the tokenizer. A local step that converts Hinglish/Gujarati prompts into clean English before sending could save tokens and improve results. Measure on real tokenizers before claiming it.
4. **Shared component library.** Build good components once (navbar, pricing table, contact form) and reuse them in every project. Use only your own components, never one user's private code for another user.
5. **Visual editor for small changes.** Click on text → edit it. Click on color → change it. No AI, 0 tokens.
6. **"Cost before build" preview.** Show "this will cost about X credits" before a big change. Users like predictability, and it pushes them to give clearer prompts.
7. **INR pricing** for Indian students, freelancers and small shops. (Later research in Section 10 shows the cheap small-business website space in India is already crowded; see the updated niche there.)

**One-line summary:** build one engine that saves tokens with routing, local retrieval, caching, diffs and templates; prove it with a benchmark; then launch a narrow builder where the cost savings are visible on every project.

## 3. Stage 1: Prompt Optimizer process

The Prompt Optimizer runs nine steps and sends the original prompt whenever optimizing is not clearly safe and worth it.

### 3.1 Where Stage 1 saves tokens

| Place | How much it can save | Why |
|-------|----------------------|-----|
| 1. New prompt (Prompt Optimizer) | Small | Most prompts are short, maybe 20–200 tokens |
| 2. Old chat history (Context Optimizer) | Big | History can be thousands of tokens and is sent again and again |
| 3. Model choice (Router) | Big | Easy question → cheap model |

The Prompt Optimizer is useful, but it is not the biggest saver.

### 3.2 Full flow

```
User prompt
|
v
[0] Save original ---------------------------------+
|                                                  |
v                                                  |
[1] Gate: is it worth optimizing? --no--> send original
| yes                                              |
v                                                  |
[2] Lock important parts (numbers, names,          |
    code, "don't", format)                         |
|                                                  |
v                                                  |
[3] Clean with rules (filler, repeats, spelling)   |
|                                                  |
v                                                  |
[4] Compact the structure                          |
|                                                  |
v                                                  |
[5] (Only if needed) small local AI rewrite        |
|                                                  |
v                                                  |
[6] Count tokens of each version                   |
|                                                  |
v                                                  |
[7] Verify: nothing important lost? --fail--> send original
| pass                                             |
v                                                  |
[8] Decide: saving big enough? --no----------> send original
| yes
v
[9] Unlock parts, send optimized prompt, log savings
```

### 3.3 The steps

**Step 0 – Save the original.** Stored exactly as the user wrote it; never deleted or overwritten. The user sees their own words in the chat. Only the version sent to the AI is optimized.

**Step 1 – Gate: is it worth optimizing?** Count tokens with the target model's tokenizer (the tool that splits text into tokens the way that model does).

- Very short prompt (for example under 30 tokens) → skip. "Hello, how are you?" goes as it is.
- Mostly code or pasted data → skip the code part. Code must not be rewritten.
- Otherwise → continue.

Real-life example: a shopkeeper does not pack a single chocolate in a big box. The 30-token limit is only a starting guess; the benchmark tells the right number.

**Step 2 – Lock the important parts.** Things that must never change are found and replaced with placeholders, so the rewrite cannot damage them.

| Type | Example |
|------|---------|
| Numbers, dates, prices | "5 points", "₹500", "2026" |
| Names, brands, places | "Ahmedabad", "React", "Pigeon Designs" |
| Code, file names, variables | `user_id`, `app.py`, anything in backticks |
| Links, emails | URLs |
| Negations (very important) | "don't", "not", "without", "never", "only", "except" |
| Format requests | "in a table", "under 100 words", "in Hindi" |
| Quoted text | anything inside quotes |

Example: `Write 5 points about React but don't use code` becomes internally `Write [N1] points about [NAME1] but [NEG1] use code`. Removing one "don't" flips the whole meaning: "use code" and "don't use code" are opposite tasks.

**Step 3 – Clean with rules (no AI, free and fast).**

| Rule | Before | After |
|------|--------|-------|
| Remove filler | "I want you to please kindly write" | "Write" |
| Remove repeated request | "make it short… keep it short please" | "keep it short" (once) |
| Fix spelling | "explian websit" | "explain website" |
| Remove extra spaces/symbols | "!!!! ???" | "?" |
| Remove empty openers | "So basically I was thinking that maybe" | (removed) |

- Spelling fix is a hidden saver: a misspelled word often splits into more tokens than the correct word.
- Careful with politeness: removing "please" saves only about 1 token. Never remove a greeting if the greeting is the whole point of the message.
- Finding repeats: split the prompt into sentences and compare each pair with a small local embedding model (turns text into numbers so similar meanings have close numbers). If two sentences are almost the same, keep one.

**Step 4 – Compact the structure.** Long story-style prompts become a short task.

- Before: "I want to make a website for my restaurant and I want that it should work on mobile also and I also want a contact form in it and also a menu section."
- After: "Build a mobile-responsive restaurant website with a menu section and contact form."

A structured format (`Task: … Requirements: …`) is not always shorter; labels and line breaks also cost tokens. Step 6 counts instead of guessing.

**Step 5 – Small local AI rewrite (only when needed).** If rules did not help much and the prompt is long and messy (for example a 300-token rambling message), a small local model (for example through Ollama) can rewrite it.

- Used rarely, not for every prompt.
- Locked placeholders must stay inside its output.
- It is a suggestion only; Step 7 still checks it.
- Indian language extra: for Hinglish or Gujarati prompts, this step can try an English version. Keep it only if the token count really drops and the user did not ask for an answer in that language.

**Step 6 – Count tokens of every version.** Candidates: original, rule-cleaned version, AI-rewritten version (if made). Count each with the target model's tokenizer, never word count.

**Step 7 – Verify nothing important was lost.** Each candidate must pass all checks:

1. Lock check: all placeholders still present (numbers, names, negations, formats).
2. Requirement check: every requirement in the original (mobile, menu, contact form) is in the candidate.
3. Meaning check: embedding similarity between original and candidate is high.
4. Question check: if the original was a question, the candidate is still a question.

Any failure throws the candidate away. Meaning similarity alone is not enough proof, which is why checks 1 and 2 exist.

**Step 8 – Decide if the saving is worth it.** Use the candidate only if it saves at least a minimum number of tokens (for example 15) and at least a minimum percentage (for example 15%). Otherwise send the original. This is Intelligent No-Optimization: sometimes the best optimization is doing nothing.

**Step 9 – Unlock, send and log.** Put real numbers, names and code back, send to the main AI, and log original tokens, optimized tokens, rules used and answer quality (thumbs up/down).

### 3.4 Worked example

User writes (Hinglish mix, messy):

> hello so basically i want ki tum mujhe please ek email likh do mere manager ko ki i will not come tomorrow becoz of fever, and please email short rakhna, short hi rakhna, max 50 words

| Step | What happens |
|------|--------------|
| 1 Gate | Long enough → continue |
| 2 Lock | [NEG1] = "will not come", [N1] = "50 words"; "tomorrow", "fever", "manager" locked |
| 3 Clean | Remove "so basically", "please" ×2, one repeated "short"; fix "becoz" |
| 4 Compact | Turn into task form |
| 5 Language | Try English version |
| 6 Count | Original vs candidate counted |
| 7 Verify | Negation ✓, 50 words ✓, manager ✓, tomorrow ✓, fever ✓ |
| 8 Decide | Big saving → use it |

Sent to AI: "Write a short email to my manager saying I will not come tomorrow due to fever. Max 50 words." The exact token saving depends on the model's tokenizer; measure it rather than guessing.

### 3.5 Rules it always follows

1. Never rewrite code, data, links or quoted text.
2. Never change the system prompt or the fixed front part of the request, because that breaks prompt caching.
3. If not sure, send the original. A wrong answer costs more than a few saved tokens, because the user has to ask again.
4. Always keep a "Send original" button. If users often press it after a certain rule, that rule is bad; remove it. Users train the rules for free.

**Summary:** save original → skip if short → lock important parts → clean with free rules → compact → small AI only if needed → count real tokens → verify nothing lost → use only if the saving is worth it, else send the original.

## 4. Stage 2: Smart Builder process

The builder plans first, starts from a ready template, lets AI fill only the custom parts, fixes errors with free tools, and makes changes as small patches to only the needed files. The running example is a bakery website.

### 4.1 Main idea

- **Normal AI builders:** user prompt → big AI writes every file from zero → error → AI rewrites → user asks a change → AI reads the whole project again and rewrites files.
- **PromptForge builder:** user prompt → clear plan → ready template → AI fills only the custom parts → free tools fix errors → changes are small patches to only the needed files.

Real-life example: a normal builder is like a cook who grows the wheat for every roti. This builder is like a cook who keeps ready dough and only adds the special filling.

### 4.2 Full process

```
User: "Build a website for my bakery"
|
v
[1] Prompt Optimizer (same as Stage 1)
|
v
[2] Clarify: 2-3 quick questions (tappable)
|
v
[3] Make SPEC (short project plan)
|
v
[4] Pick TEMPLATE + components (0 tokens)
|
v
[5] AI fills only the SLOTS (text, menu, colors)
|
v
[6] Assemble project (code, not AI)
|
v
[7] Build + check locally (free) --error--> Error Fix Ladder
| ok
v
[8] Live preview to user
|
v
[9] User asks change --> Edit Router
|-- small visual change -> visual editor (0 tokens)
|-- content change -> update slot (tiny AI call)
|-- new feature -> AI patch on needed files only
|
v
[10] Save project memory + log cost
```

### 4.3 The steps

**Step 1 – Prompt Optimizer.** Same as Stage 1: save the original, lock important parts, clean filler, verify. User wrote: "bhai mere bakery ke liye ek mast website banao, name Sweet Crumbs, Ahmedabad me hai, menu bhi chahiye and order whatsapp pe aaye". Locked: "Sweet Crumbs", "Ahmedabad", "menu", "WhatsApp order".

**Step 2 – Clarify with quick questions.** Before building, ask 2–3 tappable questions:

- Pages? → [Home only] [Home + Menu + Contact] [Full site]
- Style? → [Warm & cozy] [Modern] [Colorful]
- Do you have a logo/photos? → [Yes, upload] [No, use placeholders]

An unclear prompt leads to a wrong build and then a rebuild; one rebuild can cost more than all these questions together. The options can be fixed buttons, not AI, so asking costs almost nothing.

**Step 3 – Make the SPEC.** A cheap model (or rules + the Step 2 answers) produces a short structured project plan:

```
project: Sweet Crumbs bakery website
city: Ahmedabad
pages: home, menu, contact
style: warm, cozy, brown/cream
features: menu list, WhatsApp order button, Google map
language: English
```

From now on the AI reads this short spec, not the long chat. The spec is the project's single source of truth and is updated when the user changes something important.

**Step 4 – Pick template + components (0 tokens).** A template library (ready, tested websites) and a component library (navbar, hero, menu card, contact form, footer, WhatsApp button). Matching the spec with template tags needs no AI:

| Spec says | Picked |
|-----------|--------|
| bakery / food shop | "Food Shop" template |
| warm style | warm color theme |
| WhatsApp order | WhatsApp button component |
| menu | menu-grid component |

This is the biggest token saver: navbar, layout, footer and mobile responsiveness are already written and tested. Pigeon Designs work can become the first templates.

**Step 5 – AI fills only the slots.** Each template has empty slots:

```
hero_title: ____
hero_subtitle: ____
menu_items: [ {name, price, description} ]
about_text: ____
theme_colors: ____
```

The AI gets spec + slot list and returns only small JSON, not full HTML/React code:

```json
{
  "hero_title": "Fresh from our oven to your table",
  "hero_subtitle": "Handmade cakes and breads in Ahmedabad",
  "menu_items": [
    {"name": "Chocolate Truffle Cake", "price": "₹650", "description": "..."}
  ],
  "theme_colors": {"primary": "#8B5E3C", "background": "#FFF8F0"}
}
```

Output tokens are usually the most expensive part, and a few hundred tokens of JSON cost far less than thousands of tokens of code. If the user needs something no template covers (for example a custom cake builder page), only that one part is generated as new code.

**Step 6 – Assemble the project (code, not AI).** Normal Python/JS code puts the JSON into the template files. No tokens. Like filling a form: the form is ready, you write in the boxes.

**Step 7 – Build, check locally, and the Error Fix Ladder.** Run free local tools first: build, linter (finds code mistakes), formatter. If there is an error, climb cheapest first:

```
Level 1: Auto-fix tools (eslint --fix, prettier)           -> 0 tokens
Level 2: Rule fixes (missing import, typo in name)         -> 0 tokens
Level 3: Cheap model, sends ONLY error + 20 nearby lines   -> few tokens
Level 4: Strong model, same small context                  -> more tokens
Level 5: Stop. Ask user / roll back to last working version
```

Rule: maximum 2 AI tries, which stops the fix → break → fix loop where builders burn most of their tokens. Templates are already tested, so errors mostly come only from newly generated custom parts.

**Step 8 – Live preview.** Show the website plus "This build cost: X tokens (≈ ₹Y)". Users trust what they can see.

**Step 9 – Edit Router.** Each change is sorted into one of three types:

| Change type | Example | How it is done | Tokens |
|-------------|---------|----------------|--------|
| Visual | "Make button red", "change this text" | Click-to-edit visual editor | 0 |
| Content | "Add 3 more cakes to menu" | Update the slot JSON only | Very few |
| Feature | "Add online payment page" | AI patch on needed files | Normal, but optimized |

Sorting: simple keyword rules first ("color", "font", "text", "size" → visual), a cheap model only if the rules are not sure. For feature changes, three tricks:

1. **Repo map instead of full code.** Send a small project summary; the AI picks which files it needs and only those are sent. This is the Context Optimizer used on code.

   ```
   pages/Home.jsx -> Hero, MenuPreview
   pages/Menu.jsx -> MenuGrid
   components/WhatsAppButton.jsx
   data/content.json
   ```

2. **Patch (diff) output.** The AI returns only changed lines, for example "In Menu.jsx, after line 24, add: `<PayButton item={item} />`", not the whole 200-line file.
3. **Right model for the job.** Small change → cheap model; big new feature → strong model.

**Step 10 – Save project memory and log cost.** Save spec, repo map, versions (for rollback) and the cost of each step. The next edit starts from this small memory, not the whole chat history.

### 4.4 Request order for prompt caching

Providers give a discount when the start of a request is the same as before. Build every AI request in this order:

```
+--------------------------------------+
| 1. System rules + component docs     | <- never changes (cached)
+--------------------------------------+
| 2. Project spec + repo map           | <- changes rarely (often cached)
+--------------------------------------+
| 3. Only the needed files             | <- changes per edit
+--------------------------------------+
| 4. New user request                  | <- always new
+--------------------------------------+
```

Fixed things on top, changing things at the bottom. Mixing the order loses the discount.

### 4.5 Where each saving comes from

| Normal builder waste | PromptForge fix | Step |
|----------------------|-----------------|------|
| Wrong build from unclear prompt | Quick questions + spec | 2, 3 |
| Boilerplate written from zero | Templates + components | 4 |
| Full code written as output | AI fills slots only (JSON) | 5 |
| Endless error loops | Free tools first, max 2 AI tries | 7 |
| AI used for color/text changes | Visual editor | 9 |
| Whole project sent every edit | Repo map + only needed files | 9 |
| Whole file rewritten | Patch/diff output | 9 |
| Expensive model for everything | Model routing | 3, 7, 9 |
| Repeated input paid full price | Request order for caching | all |

Exact savings cannot be promised until tested. Benchmark: build the same 10 websites the normal way and the PromptForge way, and compare cost and whether the site works correctly.

### 4.6 Rules Stage 2 always follows

1. Never trust generated code blindly. Run it in a sandbox (an isolated container) so bad code cannot harm the server.
2. Always keep versions. Every change can be undone in one click.
3. Correct site > cheap site. If a cheap model keeps failing, switch to the strong one.
4. Start narrow. First only small business websites (bakery, salon, shop, clinic). Add apps later when templates and memory are strong.

**Summary:** optimize prompt → ask 2–3 quick questions → short spec → ready template (0 tokens) → AI fills slots as JSON → code assembles the site → free tools fix errors, AI max 2 tries → preview with cost shown → edits: visual = 0 tokens, content = tiny, features = patches on needed files → save spec + repo map + versions.

## 5. Handling user changes: the Change Ladder

The template is only the starting point, not a cage: the user can change anything, and each change uses the cheapest method that can handle it.

### 5.1 The website is made of blocks

The site is stored as blocks (sections), like LEGO, not as one fixed template:

```
Page: Home
|-- Navbar (variant: simple)
|-- Hero (variant: big image)
|-- Menu (variant: grid, 3 columns)
|-- About
|-- Testimonials
|-- Footer
```

The system saves this as a small page structure file (JSON):

```json
{
  "page": "home",
  "theme": {"primary": "#8B5E3C", "font": "Poppins"},
  "sections": [
    {"type": "hero", "variant": "big-image", "title": "Fresh from our oven..."},
    {"type": "menu", "variant": "grid-3", "items": [...]},
    {"type": "footer", "variant": "simple"}
  ]
}
```

The template is just the first version of this file. Every change edits this file or the code; nothing is locked. Real-life example: a ready-made flat lets you move in on day one, but you can still repaint walls, move furniture, break a wall or add a room.

### 5.2 The six levels (cheapest first)

```
Level 1: Visual edit (color, text, image, font)   -> 0 tokens
Level 2: Change content (menu items, about text)   -> very few tokens
Level 3: Add / remove / move / swap sections       -> few tokens (JSON only)
Level 4: Change how a section looks or works       -> AI patch on 1 file
Level 5: Brand-new section or page                 -> AI writes new code
Level 6: Fully custom design / leave the template  -> normal AI building (still optimized)
```

1. **Level 1 – Visual edit (0 tokens).** "Make the button red." "Change the heading text." "Use a different photo." The user clicks the element and changes it directly, or the system changes the theme value. No AI.
2. **Level 2 – Content change (very few tokens).** "Add 3 more cakes to the menu." "Write a better about section." AI updates only that part of the JSON.
3. **Level 3 – Add / remove / move / swap sections (few tokens).** "Add a testimonials section." "Move the menu above the about section." "I want a different style of hero." The component library has ready sections with variants (hero: big image, split text-left/image-right, slider, video background). AI only edits the section list in JSON: add a block, reorder, or change `"variant": "split"`. No new code.
4. **Level 4 – Change a section's code (AI patch).** "Show menu items as cards with photos in 2 columns, with a 'popular' badge." If no variant matches, the AI edits only that one component file as a patch. The repo map tells it which file; other files are not sent.
5. **Level 5 – Brand-new section or page (AI writes new code).** "Add a cake customizer where users pick size, flavor and message, and see the price." The AI writes new code only for this part, with spec, theme and repo map so it matches the site, then free error checks and the Error Fix Ladder.
6. **Level 6 – Fully custom / leave the template.** "I don't want this layout at all; make it look like this screenshot" or "Build me a gym attendance app." The site is real React code the user owns, so the system works like a normal AI builder, still optimized (spec, repo map, patches, model routing, error ladder, caching). Templates are a speed boost, not a requirement; when nothing matches, the system builds from scratch, more carefully than normal builders.

### 5.3 Example: the bakery owner asks for five changes

| User says | Level | What happens | Cost |
|-----------|-------|--------------|------|
| "Make the theme pink" | 1 | Theme color changed | 0 tokens |
| "Add Red Velvet cake ₹700" | 2 | One menu item added to JSON | Tiny |
| "Add customer reviews section" | 3 | Testimonials block added | Small |
| "Menu cards with photos, 2 columns" | 4 | Patch to Menu component only | Medium |
| "Add cake customizer page" | 5 | New page code written | Larger, but only once |

Only the last change is expensive, and it is a real new feature. A normal builder might spend big tokens on all five.

### 5.4 How the system picks the level

1. Keyword rules first (free): "color", "font", "text", "image" → Level 1; "add item", "change price" → Level 2; "add section", "move", "remove" → Level 3.
2. Check the component library: if a section/variant already exists for the request → Level 3.
3. Cheap model only if unclear: it decides between Levels 4, 5 and 6.
4. Always start low. If a lower level fails or the user is not happy, move one level up.

### 5.5 Stopping all websites from looking the same

1. **Variants:** each section has 3–5 styles; mixing them creates many combinations.
2. **Themes:** colors, fonts, spacing, corner roundness, shadows make sites look very different.
3. **User's own assets:** their logo, photos and brand colors make it feel like theirs.
4. **Levels 4–6** are always open for unique designs.

### 5.6 Jugaad: the library grows by itself

When Level 5 creates the same kind of section many times for different users (FAQ accordion, Instagram gallery), the team turns it into a new tested component. Next time that request becomes Level 3 (cheap) instead of Level 5 (expensive). Build the new component from the common idea; never copy one user's private code into other users' sites without permission. Over time: more users → bigger library → more requests become cheap.

**Summary:** the template is only the first version; the site is blocks (JSON) + real code; every change uses the cheapest level (visual → content → sections → patch → new code → fully custom); variants and themes prevent sameness; when no template fits the system builds from scratch, still optimized; common custom requests become new components.

## 6. How much the process reduces tokens

In a worked example, PromptForge uses about 19,400 tokens against about 180,200 for a wasteful normal builder: about 89% fewer tokens and about 88% lower cost. These numbers are assumptions for an example, not measured results; real savings differ for every project, and only a benchmark gives true numbers.

### 6.1 The example project

Sweet Crumbs bakery website: 3 pages (Home, Menu, Contact), then 5 changes: (1) make the theme pink, (2) add "Red Velvet cake ₹700", (3) add a customer reviews section, (4) show menu as photo cards in 2 columns, (5) add a cake customizer page.

- **Normal builder:** writes full code, sends the whole project on every edit, rewrites whole files, loops on errors.
- **PromptForge builder:** questions + spec + template slots + free error tools + Change Ladder + patches.

### 6.2 First build

Normal builder:

| Step | Input tokens | Output tokens | Why |
|------|--------------|---------------|-----|
| First generation | 3,100 | 12,000 | System prompt (3,000) + prompt (100); writes all code from zero |
| Rebuild ("not this style") | 15,100 | 12,000 | Sends old code again, rewrites everything |
| Error fix ×2 | 31,000 | 8,000 | Each fix sends whole code (15,500), rewrites files |
| **Total** | **49,200** | **32,000** | **81,200 tokens** |

PromptForge builder:

| Step | Input tokens | Output tokens | Why |
|------|--------------|---------------|-----|
| Prompt optimizer | 0 | 0 | Local rules, no paid AI |
| 3 quick questions | 0 | 0 | Fixed buttons, no AI |
| Make spec (cheap model) | 300 | 150 | Short structured plan |
| Pick template | 0 | 0 | Matching by tags, no AI |
| AI fills slots | 2,050 | 800 | Small system prompt + spec + slot list → JSON only |
| Assemble + lint/build | 0 | 0 | Normal code and free tools |
| 1 small error fix | 1,000 | 200 | Only error + nearby lines sent |
| **Total** | **3,350** | **1,150** | **4,500 tokens** |

First build: 81,200 → 4,500 tokens (about 94% less in this example).

### 6.3 The five changes

Normal builder: every edit sends system prompt (3,000) + whole codebase (12,000) + chat history (2,000) + request ≈ 17,000 input tokens, and rewrites whole files.

| Change | Input | Output |
|--------|-------|--------|
| 1. Pink theme | 17,000 | 2,000 |
| 2. Add cake | 17,000 | 1,500 |
| 3. Reviews section | 17,000 | 2,500 |
| 4. Photo menu cards | 17,000 | 3,000 |
| 5. Customizer page | 17,000 | 5,000 |
| **Total** | **85,000** | **14,000 (99,000 tokens)** |

PromptForge builder (Change Ladder):

| Change | Level | Input | Output | Why |
|--------|-------|-------|--------|-----|
| 1. Pink theme | 1 Visual | 0 | 0 | Theme color changed, no AI |
| 2. Add cake | 2 Content | 600 | 100 | Only menu JSON sent and changed |
| 3. Reviews section | 3 Section | 800 | 300 | Adds a ready block to the section list |
| 4. Photo menu cards | 4 Patch | 3,600 | 600 | Only Menu file + repo map; returns changed lines |
| 5. Customizer page | 5 New code | 3,600 | 4,000 | Real new code needed, but only for this page |
| Error fix for page 5 | — | 1,000 | 300 | Small context |
| **Total** | | **9,600** | **5,300 (14,900 tokens)** |

Changes: 99,000 → 14,900 tokens (about 85% less in this example). Change 5 costs almost the same output in both cases (4,000 vs 5,000): a truly new feature needs new code, and no trick removes that. The big savings come from not wasting tokens on everything else.

### 6.4 Full project total

| | Normal builder | PromptForge | Reduction |
|-|----------------|-------------|-----------|
| Input tokens | 134,200 | 12,950 | |
| Output tokens | 46,000 | 6,450 | |
| Total tokens | 180,200 | 19,400 | ≈ 89% less |

In money (cost units): output usually costs more than input. Assuming output costs 5× input (real ratios differ by model; check current prices):

- Normal: 134,200 + (46,000 × 5) = 364,200 cost units
- PromptForge: 12,950 + (6,450 × 5) = 45,200 cost units
- ≈ 88% less cost in this example

Not counted above: the spec step uses a cheap model (those tokens cost even less), and prompt caching discounts the repeated system prompt and spec.

### 6.5 Where the tokens go

Example estimates from this conversation, not measured results:

| Method | Tokens saved | Share of total saving |
|--------|--------------|-----------------------|
| Change Ladder + repo map + patches (edits) | 84,100 | ~52% |
| Error ladder (free tools, small context, max 2 tries) | 37,800 | ~24% |
| Quick questions + spec (no rebuild) | 27,100 | ~17% |
| Templates + AI fills slots only | 11,800 | ~7% |
| **Total saved** | **160,800** | **100%** |

Over a project's life, edits cost the most, not the first build. The Change Ladder, repo map and patches matter most, then error control, then the questions.

### 6.6 Stage 1 example (chat)

A long chat: old history 15,000 tokens, new prompt 100 tokens, answer 1,000 tokens.

| | Normal chat | PromptForge |
|-|-------------|-------------|
| History sent | 15,000 | 1,000 (only relevant parts) |
| New prompt | 100 | 60 (optimized) |
| Answer | 1,000 | 1,000 (same) |
| **Total** | **16,100** | **2,060 (≈ 87% less)** |

Most of the saving comes from sending less history, not from shortening the prompt.

### 6.7 Warnings about these numbers

1. The "normal builder" here is a simple, wasteful one. Real competitors like Bolt, Lovable and v0 already use some tricks (caching, partial edits, free visual edits). Against them the saving will be smaller, maybe much smaller. Never claim "89% less than Lovable" without testing against Lovable.
2. Every project is different. A simple shop site matches templates well (big savings); a unique app with many new features needs lots of new code (small savings).
3. Cheap but broken is not a saving. If a site does not work and the user rebuilds it, everything saved is lost. The real metric is cost per correctly working website.
4. Own costs count too: servers, sandbox, storage, local models.

How to get real numbers: pick 10 real website requests (for example from freelance client work). Build each one (a) the normal way with a plain AI API, (b) with a competitor, (c) with PromptForge. Record tokens, cost, time and whether the site works. That table becomes the proof for users, investors and hackathon judges.

## 7. Output quality and accuracy

The two builders will not give exactly the same output. PromptForge can be more accurate in some cases and less accurate in others if it is not designed carefully, so quality must be protected and measured.

### 7.1 No builder gives the same output twice

AI is not like a calculator. The same prompt given to the same builder two times produces two different websites (different text, slightly different layout or code). The right question is whether quality is the same or better: all requirements met, works without errors, looks good.

### 7.2 Where PromptForge can be more accurate

| Reason | Why it helps |
|--------|--------------|
| Templates are pre-tested | Navbar, layout, mobile view already work; a normal builder writes them fresh each time and can make mistakes |
| Quick questions first | The AI knows what the user wants before building, so there is less guessing |
| Spec keeps requirements safe | In long chats AI can forget early details; reviewers mention some users report context degradation after many iterations in current builders. A short spec keeps the important points in front of the AI |
| Patches instead of full rewrites | Rewriting a whole file can accidentally remove or break unrelated code; a patch touches only the needed lines |
| Less unnecessary context | Too much unrelated code can confuse the AI; focused context helps it concentrate |

Real-life example: a tailor with a ready, well-fitting base shirt makes fewer mistakes than one who cuts new cloth every time.

### 7.3 Where PromptForge can be less accurate (risks)

| Risk | What can go wrong | Example |
|------|-------------------|---------|
| 1. Missing file in context | The repo map does not send a related file, so the change breaks something | Menu card format changed in `Menu.jsx`, but the Home page's menu preview uses the same data and now looks broken |
| 2. Cheap model on a hard task | The router thinks it is easy and quality drops | "Add payment" marked as simple → buggy code |
| 3. Prompt optimizer drops a detail | An important word gets removed | "Don't show prices" becomes "show prices" |
| 4. Template limits | The site looks generic or not what the user imagined | User wanted playful, got a standard layout |
| 5. Old spec | The spec is not updated after a change | User changed to pink, spec still says brown |
| 6. Patch does not apply | The AI's line changes do not match the actual file | Edit fails or lands in the wrong place |
| 7. Stops too early | The max-2-tries rule stops fixing where a normal builder would keep trying | User has to answer a question instead of getting a fix |

A normal builder that sends the whole project every time has fewer missing-context problems, but pays a lot of tokens for that safety.

### 7.4 Protections

| Risk | Solution |
|------|----------|
| 1. Missing file | Dependency check: before editing a file, find all files that import it or use the same data and send those too. If unsure, send more files |
| 2. Cheap model failing | Auto-upgrade: if the cheap model's output fails checks once, retry with the strong model. Payment, login and database tasks are always strong-model |
| 3. Lost detail | Lock + verify from Stage 1: negations, numbers and names must exist in the final prompt, or the original is sent |
| 4. Template limits | Change Ladder: the user can always go up to custom code (Levels 4–6); offer 2–3 different starting designs |
| 5. Old spec | Update the spec automatically after every approved change |
| 6. Patch failure | If a patch does not apply, ask the AI for the full file, for that one file only |
| 7. Stops too early | After 2 failures, roll back to the last working version and ask one simple question; the user never gets stuck with a broken site |

**Golden rule:** when unsure, spend more tokens. Correctness comes first, saving second. A broken site that needs a rebuild costs more than the tokens saved.

### 7.5 Automatic quality checks after every build or edit

These run for free (no AI) before the user sees the result:

1. Build check: the project compiles without errors.
2. Lint check: no code mistakes.
3. Requirement checklist: the result matches the spec (WhatsApp button, menu page, contact form).
4. Link check: all buttons and links go somewhere.
5. Mobile check: a phone-size screenshot shows nothing overflowing or broken.
6. Before/after check: no page changed that was not supposed to (catches risk 1).

If any check fails → fix with the Error Fix Ladder, send more context, or upgrade the model.

### 7.6 Measuring accuracy fairly

Use the same 10 website requests on both builders and measure:

| Metric | What it means |
|--------|---------------|
| Build success rate | % of builds that run without errors |
| Requirement score | Of all requested features, how many are present and working |
| Fix count | How many extra messages the user needed to get it right |
| Broken-by-edit count | How many edits broke something else |
| Blind design rating | People rate both sites 1–10 without knowing which is which |
| Cost per working site | Total cost ÷ sites that actually work correctly |

Example result format (made-up numbers, only to show the layout):

| | Normal builder | PromptForge |
|-|----------------|-------------|
| Build success | 8/10 | 9/10 |
| Requirements met | 85% | 90% |
| Edits that broke something | 3 | 1 |
| Cost per working site | high | low |

If PromptForge wins on both cost and quality, it is a real product. If it is cheaper but worse, fix quality before launch.

**Summary:** compare quality, not exact output; PromptForge can be more accurate (tested templates, spec, patches, focused context) or less accurate (missed context, wrong cheap model, lost details); protect with dependency check, auto model upgrade, lock + verify, spec updates, rollback and free automatic checks; prove it with cost per correctly working website.

## 8. Building our own AI models

Do not build one big AI model from zero. Build small task models early, fine-tune open-weight models later, and keep big API models for hard tasks and as a backup.

### 8.1 Three meanings of "our own AI model"

| Option | What it means | Cost / difficulty | Advice |
|--------|---------------|-------------------|--------|
| A. Train from scratch | Build a ChatGPT/Claude-level model from zero | Huge GPU clusters, huge data, a big research team, enormous money | Not for a startup at this stage |
| B. Fine-tune an open model | Take a free open-weight model and teach it your specific tasks | Medium; possible with rented GPUs | Yes, in a later phase |
| C. Small task models | Tiny models that each do one job (classify, extract, rewrite) | Low; can even run on CPU | Yes, start soon |

Real-life example: a hospital does not build its own medical college to get doctors. It hires senior doctors (big API models) for hard cases and trains its own staff (small models) for routine work. Open-weight model = a model whose files are publicly released so you can download, run and fine-tune it. Fine-tuning = extra training on your own examples so it gets good at your task.

### 8.2 Which parts of PromptForge can use own models

| Job in PromptForge | Model type | Size | Runs on |
|--------------------|------------|------|---------|
| 1. Router: easy or hard task? | Small classifier | Tiny | CPU |
| 2. Edit Level picker: Level 1–6? | Small classifier | Tiny | CPU |
| 3. Lock finder: names, numbers, negations | Rules + small NER model | Tiny | CPU |
| 4. Context search (embeddings) | Open embedding model, fine-tuned later | Small | CPU/small GPU |
| 5. Prompt rewriter | Small language model, fine-tuned | Small (around 1–3B) | Small GPU or good CPU |
| 6. Requirement checker | Small language model or classifier | Small | CPU/small GPU |
| 7. Spec maker + slot filler (JSON) | Fine-tuned open model | Medium (around 3–8B) | GPU |
| 8. Code patches for common edits | Fine-tuned open coding model | Medium–large | GPU |
| 9. Hard new features, complex apps | Big API model (Claude, GPT, Gemini…) | Very large | Provider's servers |

NER = Named Entity Recognition (finds names, places, numbers in text). "B" in 3B = billion parameters, a rough measure of model size. Jobs 1–8 can become own models; job 9 stays with big API models for a long time. This mix is a hybrid system.

### 8.3 Hybrid architecture

```
User prompt
|
v
+-----------------------------------------+
| PromptForge OWN models (your server)    |
|                                         |
| Router -> Lock finder -> Rewriter       |
| Context search -> Requirement checker   |
| Edit level picker                       |
| Spec maker / Slot filler                |
| Common code patches                     |
+-----------------------------------------+
|
|-- Task done by own model? --> Answer / build result
|
+-- Too hard or own model failed?
   |
   v
   Big API model (strong, expensive)
   |
   v
   Answer / build result
```

- Own models handle the many small, repeated jobs cheaply.
- API model handles rare hard jobs and acts as a backup when an own model fails a quality check.
- Over time, as own models improve, more work moves to them and costs go down.

### 8.4 Step by step

1. **Start with APIs + rules and collect data (most important).** Launch with rules for locking, cleaning and routing, and API models for the AI parts. Save training examples only with clear user consent and proper privacy handling: prompt → level needed; prompt → was the cheap model enough; original prompt → accepted optimized prompt; spec → slot JSON that built a working site; edit request → patch that passed all checks. Real-life example: a new shop owner first works with an experienced helper, notes how they handle each customer, then trains new staff from those notes. **Warning:** many AI providers' terms restrict using their outputs to train a competing model. Read each provider's terms and get a legal opinion if unsure. Own rules, team-labeled examples and user-approved data are safer sources.
2. **Build the tiny classifiers (Router, Edit Level picker).** Data: a few thousand labeled prompts, hand-labeled by the team at the start ("change button color" → Level 1). Method: embeddings + a simple classifier, or a fine-tuned small text model (MiniLM / DistilBERT-type). Runs on CPU in milliseconds, almost free. Check its decisions against rules + API on test data.
3. **Improve context search (embeddings).** Start with a ready open embedding model; later fine-tune it on own pairs (question → the old message or file that was actually useful) so it misses less.
4. **Fine-tune a small model for rewriting and checking.** Use LoRA (trains only a small add-on part of the model, needing much less GPU memory and money). Train on (original prompt → good optimized prompt) and (original → list of requirements). Test lock-check pass rate, requirement match, token saving.
5. **Fine-tune a medium model for spec + slot JSON.** Train on (user prompt + answers → spec) and (spec + slot list → JSON that built a working site). JSON output is a narrow, repeated task where small fine-tuned models do well.
6. **Fine-tune a coding model for common edits (later).** Only after many examples of edit → patch that passed checks. Use it for common Level 4 edits; keep the big API model for Levels 5–6 and anything it fails.
7. **Keep the API as backup, probably forever.** New, unusual or very complex tasks are where big models are much stronger. The goal is not zero API; it is API only when really needed.

### 8.5 Tools

| Need | Tools (examples) |
|------|------------------|
| Training / fine-tuning | Hugging Face Transformers, PEFT (LoRA/QLoRA), Unsloth |
| Free/cheap GPUs to start | Google Colab, Kaggle notebooks (free GPU hours), college lab GPUs, hourly rented GPUs |
| Running small models | Ollama, llama.cpp (also on CPU) |
| Running bigger models fast | vLLM |
| Making models smaller/cheaper | Quantization (e.g. 4-bit): runs on cheaper hardware with a small quality loss |
| Testing | The benchmark set |

For base models, look at popular open-weight families (Qwen, Llama, Mistral, DeepSeek and others). New versions come every few months, so check current leaderboards. Check each model's license; some do not allow certain commercial uses.

### 8.6 When an own model is cheaper

| | API model | Own model on your GPU |
|-|-----------|----------------------|
| Cost type | Pay per token | Pay for the GPU every hour, even when idle |
| Low usage (few users) | Cheaper | GPU sits idle, wasted money |
| High usage (many users) | Bills grow | Cheaper per request |
| Quality on hard tasks | Best | Usually weaker |
| Quality on a narrow task (after fine-tuning) | Good | Can match or beat it |
| Privacy | Data goes to provider | Stays on your server |

Tiny models (steps 2–3) are worth it early because they run on CPU. Medium/large models (steps 5–6) are worth it only with enough users to keep the GPU busy.

### 8.7 Challenges and solutions

| Challenge | Technical solution | Jugaad / practical way |
|-----------|--------------------|------------------------|
| No training data at start | Launch with API + rules, collect consented data | Team labels 1–2k examples by hand; use freelance projects as examples |
| Own model weaker than big models | Narrow tasks only + quality checks + API backup | "Try own model first; if check fails → API" |
| GPU is expensive | Small models, LoRA, quantization | Colab/Kaggle free GPUs, college lab, startup credit programs, hackathon prizes |
| New open models release often | Keep training data and pipeline clean so re-training on a new base is easy | Do not marry one model; the data is the real asset |
| License problems | Read each model's license before choosing | Keep a simple "license checked" list |
| Privacy of training data | Clear consent, remove personal info, follow India's DPDP Act | Train first on own and synthetic data |
| Provider terms on using outputs | Read terms; get legal advice | Use human-labeled and user-approved data |
| Maintenance (servers, updates) | Monitoring, automatic tests | Start with only 1–2 own models, add more slowly |

### 8.8 Phase plan

| Phase | What exists | Own models |
|-------|-------------|------------|
| Phase 1 | API + rules, benchmark, data collection | None (rules + ready embedding model) |
| Phase 2 | Router + Edit Level classifier + better embeddings | Tiny models on CPU |
| Phase 3 | Fine-tuned small rewriter + requirement checker | Small model |
| Phase 4 | Fine-tuned spec maker + slot filler | Medium model |
| Phase 5 | Fine-tuned coding model for common edits | Medium–large model |
| Always | Big API model for hard tasks and backup | — |

**Summary:** do not train a giant model from scratch; build small task models early; fine-tune open-weight models (LoRA) later; keep big API models for hard tasks and backup; the real asset is consented data; own GPU models are cheaper only with enough users.

## 9. Investment, hiring and computers

The better order is: build a small version → prove it → get money → hire → rent computers → grow, not get money → hire → buy computers → build.

### 9.1 Why investors do not fund just an idea + computers

Investors put money where they see proof, not only a plan. "We have an idea, give us money to hire people and buy GPUs" gets a no, or a small amount for a big share of the company. "Here is a working product, 200 people use it, our benchmark shows it costs much less per working website, and 10 users already pay ₹299/month" gets better investors, more money and less of the company given away. Real-life example: a bank lends more easily to a shop already running and earning than to someone with only a plan.

### 9.2 Rent GPUs, do not buy them

| | Buy GPU servers | Rent GPUs (cloud) |
|-|-----------------|-------------------|
| Upfront cost | Very high (lakhs to crores) | Zero, pay per hour |
| When idle | Money wasted | Pay nothing |
| New GPU released | Machine gets old | Switch to the new one |
| Electricity, cooling, repair | Your problem | Provider's problem |
| Good for a startup? | No | Yes |

Under the IndiaAI Mission, more than 38,000 high-end GPUs have been made available at about ₹65 per hour for startups, researchers and students. One 2026 comparison put an H100 GPU-hour at about ₹67 through the IndiaAI subsidy, ₹217–400 on a domestic cloud, and roughly ₹1,000 on a big global cloud in Mumbai. Access is approval-based; check eligibility on the official IndiaAI portal. Only buy good laptops for the team; rent everything else.

### 9.3 Funding ladder (smallest money first)

| Step | Source | Typical amount | What you need |
|------|--------|----------------|---------------|
| 1 | Own savings + freelance income | Small | Just start |
| 2 | SSIP 2.0 (Gujarat) through your college | Grant of up to ₹2.5 lakh at many institutes | Student/alumni under 35, a prototype idea |
| 3 | Hackathon prizes + AI/cloud startup credit programs | Varies | A working demo |
| 4 | i-Hub Gujarat programs (e.g. S4 seed support) | Varies | Early MVP |
| 5 | Startup India Seed Fund Scheme (SISFS) through an incubator | Up to ₹20 lakh grant for proof of concept, prototype or product trials | Registered company, DPIIT recognition, incubator approval |
| 6 | Angel investors / pre-seed funds | More | Users, benchmark, team |
| 7 | Seed VCs | Much more | Growth, revenue |

SSIP 2.0 runs for a limited time: launched for January 2022 to March 2027. As a final-year student, apply through the college soon, before the window ends.

SISFS status: one non-official site said new applications closed on 31 May 2026. Check startupindia.gov.in or ask an incubator for the current status.

Grants (steps 2–5) do not take a share of the company. Use them fully before taking investor money.

### 9.4 What to show investors (proof pack)

1. **Working MVP:** Stage 1 chat + a simple Stage 2 builder for small business websites.
2. **Benchmark table:** cost per working website vs a normal builder and at least one real competitor.
3. **Users:** even 100–500 real users plus a few paying ones; freelance clients can be the first users.
4. **Team:** why this team can build it (AI/ML, full-stack, design skills).
5. **Clear plan for the money:** what it is spent on and what result shows in 12–18 months.
6. **Honest competition slide:** Lovable, Bolt, v0 and others, and why the niche is different.

### 9.5 How to spend money once raised

| Area | Share | What it covers |
|------|-------|----------------|
| People (salaries) | ~50–60% | The biggest and most important cost |
| AI + cloud | ~15–20% | API bills, rented GPUs, servers, storage |
| Marketing + sales | ~10–15% | Getting users and paying customers |
| Legal + compliance + accounts | ~5% | Company setup, CA, privacy (DPDP), contracts |
| Buffer | ~10% | For surprises |

These percentages are an example split to adjust. Golden rule: the money should last at least 18 months (runway), because raising the next round often takes 6 months or more.

### 9.6 Hiring order

| Order | Role | Why |
|-------|------|-----|
| 0 | Co-founders (you + 1–2 committed teammates, maybe from the CompilerZ team) | Work for equity, not salary, at the start |
| 1 | Backend / infrastructure engineer | Builder sandbox, databases, scaling, security |
| 2 | ML engineer | Retrieval, routers, fine-tuning small models |
| 3 | Frontend / product engineer | Visual editor, chat UI (design can come from you) |
| 4 | Growth / sales person | Getting small businesses and freelancers to pay |
| Later | Security/compliance, support, more engineers | When users grow |

Jugaad ways to save on hiring early:

- Interns from GTU colleges (paid fairly) for testing, labeling data, building templates.
- Freelancers for one-time work (logo, landing page, legal docs).
- ESOPs (a small share of the company for employees) so good people join for a lower salary.

### 9.7 Mistakes to avoid

| Mistake | Why it is dangerous |
|---------|---------------------|
| Raising money too early | A big share of the company for little money |
| Buying GPU servers | Money stuck in hardware that gets old fast |
| Training an own big model before product-market fit | Burns money before knowing users want the product |
| Hiring too many people fast | Salary costs eat the runway |
| No co-founder agreement | Fights later about ownership. Use vesting (shares earned over 3–4 years) |
| Ignoring legal and privacy | Storing user chats and code needs proper DPDP compliance |
| Not tracking money monthly | Runway runs out unnoticed |

For company registration, share splits, investor agreements and taxes, take advice from a CA and a startup lawyer. The college incubator can usually connect you to them for free or cheap.

### 9.8 Suggested timeline

| Time | What to do |
|------|------------|
| Now – 3 months | Build MVP cheaply (APIs + rules), apply for SSIP through college, run benchmark |
| 3 – 6 months | First users and some paying users, join an incubator, register company, get DPIIT recognition |
| 6 – 12 months | Apply for larger grants and IndiaAI compute; train first small models on rented GPUs; talk to angel investors |
| After raising | Hire 2–4 key people, grow users, then start fine-tuning bigger models |

**Summary:** prove first, then raise; rent GPUs (IndiaAI subsidized GPUs are very cheap for eligible startups); use grants first (SSIP window ends March 2027); spend about half on people with 18 months runway and a buffer; hire backend → ML → frontend → sales slowly; get a co-founder agreement with vesting and proper legal/CA help early.

## 10. Competitors in the market

Many companies already build parts of this. No company found does the exact full combination, but almost every individual piece exists.

### 10.1 Prompt/context compression (like the Stage 1 engine)

This space is very active, with funded, research-heavy teams:

| Company / tool | What it does |
|----------------|--------------|
| Compresr (YC, 2026) | API: send long context plus the query, get back a shorter context that keeps the answer-bearing tokens. Team of four EPFL researchers; the CEO wrote his PhD on LLM context compression |
| The Token Company | Learned compression models that reduce LLM input tokens by up to 66%; has protected spans via tags, very similar to the Constraint Lock idea |
| Morph Compact | Compacts long conversations before each call; claims 50–70% token reduction |
| SuperCompress | Query-aware context compression that cuts input tokens before OpenAI, Claude, Gemini or coding agents |
| Headroom (open source) | Compresses tool outputs, logs and RAG chunks before they reach the model; trended #1 on GitHub in June 2026 |
| Microsoft LLMLingua (open source) | A small LM scores and drops low-information tokens |

All savings numbers are the companies' own claims, not independent tests. A pure "compression API for developers" is already crowded with strong teams; competing there directly would be very hard.

### 10.2 Other pieces of Stage 1

| Piece | Who already does it (examples) |
|-------|-------------------------------|
| Memory layer for AI apps | Mem0 and others |
| Multi-model gateway / routing | LiteLLM, OpenRouter, routing startups like Not Diamond and Martian |
| Monitoring token cost | LangSmith, Langfuse and others |
| Prompt caching, compaction, memory | The big AI providers themselves (Anthropic, OpenAI, Google) keep adding these inside their own products and APIs |

The last row is the biggest risk: if providers make their own chat apps and APIs more efficient, a separate optimization layer becomes less needed. Analysts say the same about compression startups (one article said Compresr could cut a token bill by 10x or get eaten alive by Anthropic).

### 10.3 AI app builders (like Stage 2)

| Company | Notes |
|---------|-------|
| Lovable, Bolt.new, v0, Replit | The big code-generating builders; already use some cost tricks (free visual edits, model tiers) |
| Replit in India | Razorpay announced a strategic partnership with Replit at the AI Impact Summit 2026 to support India's builder ecosystem; big players are actively targeting India |

### 10.4 Cheap AI website builders for Indian small businesses

The earlier suggestion of an "India-focused cheap website builder for small businesses" niche was corrected after research: that niche is already crowded.

| Company | Price signal |
|---------|--------------|
| Hostinger AI Builder | ₹139/month on a 48-month term, renewing at ₹449, with hosting, domain and AI tools |
| Kevo (Indian, Greater Noida) | Free plan; paid plans from INR 40/month |
| DomainIndia AI Builder | AI builds a complete website from a business description in under a minute, from ₹200/month |
| Wix, Durable, Dukaan, others | Templates + AI, already used by Indian businesses |
| Kite (from Appsmith) | AI website builder for freelance web designers and small business owners |

These are already template-based + AI, very cheap, with big marketing budgets. Competing on "cheap small business websites" alone will not work.

### 10.5 Gaps that may still be open

| Gap | Why it may still be open |
|-----|--------------------------|
| "Middle" builder | Template builders (Hostinger, Wix) are cheap but limited; code builders (Lovable, Bolt) are flexible but expensive. The Change Ladder (template speed + real code freedom + cheap edits) sits in between |
| Transparent cost per change | Users complain they cannot predict builder bills; showing "this edit will cost ₹X" before doing it is still rare |
| Tool for Indian freelancers/agencies | Designers building many client sites need speed, low cost, client handover and white-label options; Kite targets this abroad, India-focused options seem thin |
| Indian language prompts | No product found focused on optimizing Hinglish/Gujarati prompts for token cost; needs testing to confirm real savings |
| The full combination | Chat + builder + engine together, measured on cost per correctly completed task. Not found, but not finding it does not prove nobody does it |

### 10.6 Updated suggestion

1. **Do not compete as a compression API.** Strong, funded research teams are already there. Use their open-source tools (LLMLingua, Headroom) inside the product where useful.
2. **Do not compete as a "cheapest website builder."** Hostinger and Kevo already offer AI websites from very low prices.
3. **Compete on flexible-but-cheap building (Change Ladder)** + transparent cost per change + a strong focus on Indian freelancers and small agencies who build many sites.
4. **Validate first:** talk to 20–30 freelancers and agency owners about what they use, what they pay and what annoys them. If many say "Lovable is too costly and Hostinger is too limited," that is the gap.

So many companies in this space means the market is real and people pay for it. The product needs a sharp, specific position, not "everything for everyone."

## 11. Indian companies and comparison with PromptForge

Several Indian companies already work in this space, some big and well funded, one from Gujarat. Overlap is high for the builder (Stage 2) and low for optimized chat and an Indian-language optimization layer.

### 11.1 Indian AI app builders (like Stage 2)

| Company | Where | What they have achieved |
|---------|-------|-------------------------|
| Emergent | Indian startup (twin founders Mukund Jha, CEO, and Madhav Jha, CTO) | Raised $130M Series C at a $1.5B valuation, the sixth Indian unicorn of 2026; annual run-rate revenue above $100M eight months after launch, driven by small businesses and non-technical users. Most users build business apps such as custom CRMs, ERPs, inventory and logistics tools |
| Rocket (Rocket.new) | Surat, Gujarat + Palo Alto | AI website and app building platform used by over 1.5 million people across 180 countries; raised a $15M seed round led by Salesforce Ventures to take on Lovable, Cursor and Bolt. Now also helps users plan what to build before building, close to the quick questions + spec step |
| Appy Pie | Noida | Vibe-coding app builder that turns a plain English idea into a hosted Android and iOS app the user refines, tests and publishes |
| Zoho, Composio, NxtGen | Various | Named among key players in the Indian vibe-coding landscape |

### 11.2 Indian AI website builders

Kevo (Greater Noida), DomainIndia AI Builder, Dukaan and others already offer AI websites in rupees, some at very low prices.

### 11.3 Indian AI cost-control company (like the engine / developer API)

Portkey (Bengaluru): an AI gateway with cost tools. Smart caching reuses results for semantically similar queries, plus cost tracking and smart routing. It raised a $15M Series A, and Palo Alto Networks is set to acquire it to strengthen enterprise AI security. Portkey serves developers and enterprises; it is not a consumer chat app and does not focus on prompt rewriting or conversation memory.

### 11.4 Indian language token cost

- A 2026 study found Marathi still costs 82% more tokens than English on full sentences, and even the best Indic-focused tokenizers need 1.25 to 1.41 times the tokens GPT-4o needs for English to write Marathi and Hindi.
- Sarvam AI (Bengaluru) works on this from the model side. It noted existing multilingual models often need 4 to 8 tokens per word for Indic scripts versus 1.4 for English, and built more efficient tokenizers.

Sarvam fixes it by building new models. No Indian company was found offering a layer that optimizes Indian-language prompts before sending them to existing models (ChatGPT, Claude, Gemini). That does not prove nobody does it, but it looks like a possible gap.

### 11.5 Emergent pricing (credits)

- Free plan: 10 credits/month. Standard: $20/month ($17 annually) for 100 credits. Pro: $200/month ($167 annually) for 750 credits.
- Every action spends credits; Emergent publishes no per-prompt rate card. Unused monthly credits do not roll over.
- Reviews show credits consumed across planning, coding, testing and deploying, with errors looping back to burn more credits.
- Hosting a live app is billed from the same credit balance (around 50 credits per app per month), so a published app keeps drawing credits after the build.

### 11.6 Feature comparison

✅ = yes, ❌ = no, ❓ = not public (not confirmed either way).

| Feature | PromptForge (plan) | Emergent | Rocket (Surat) | Appy Pie | Kevo / DomainIndia | Portkey | Sarvam |
|---------|--------------------|----------|----------------|----------|--------------------|---------|--------|
| Main product | Chat + AI app builder + engine | AI app builder | No-code app/website builder | Template + AI app builder | AI website builder | AI gateway for developers | Indian language AI models |
| Daily chat with prompt optimization | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Conversation memory / context optimizer | ✅ | ❓ | ❓ | ❌ | ❌ | ❌ | ❌ |
| Builds websites/apps from a prompt | ✅ | ✅ | ✅ | ✅ | ✅ (websites) | ❌ | ❌ |
| Plans before building (questions/spec) | ✅ | ✅ (brainstorm mode) | ✅ (planning platform) | ❓ | ❌ | ❌ | ❌ |
| Template-first + AI fills slots | ✅ | ❓ | ❓ | ✅ (no-code base) | ✅ | ❌ | ❌ |
| Real code freedom (custom features) | ✅ | ✅ | ✅ | Limited | Limited | — | — |
| Free visual edits (0 AI cost) | ✅ | ❓ | ❓ | ✅ | ✅ | — | — |
| Cost shown per change before doing it | ✅ | ❌ (credits) | ❓ | ❓ | ❌ (flat plan) | ✅ (for developers) | — |
| Indian language token optimization | ✅ (planned) | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ (own models) |
| Routing / caching / cost tracking | ✅ | ❓ (internal) | ❓ (internal) | ❓ | ❓ | ✅ | — |
| Developer API | ✅ (later) | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| Users / funding | Idea stage | Unicorn, $100M+ ARR | 1.5M+ users, $15M seed | 10M+ users | Small/medium | Being acquired | Well funded |

### 11.7 Company by company

- **Emergent (closest to Stage 2).** Same: builds full web and mobile apps from plain English for small businesses and non-technical users; has a brainstorming mode. Different: a general, powerful builder, not a cost-saving one; credits with no per-prompt rate card. PromptForge's difference: cost-first design + cost of each change shown. Risk: Emergent is huge and could add this anytime.
- **Rocket, Surat (also close to Stage 2).** Same: builds websites, apps, dashboards and landing pages from prompts; plans before building. Different: moving toward strategy, research and competitive intelligence; cost-saving is not its main public pitch. PromptForge's difference: efficiency and cost transparency. Same risk: much bigger.
- **Appy Pie (partly similar).** Same: idea → app, visual editor for refining. Different: produces a hosted app refined visually rather than source code to own, so more no-code and less code freedom. PromptForge's difference: the Change Ladder gives cheap visual edits and real code freedom.
- **Kevo / DomainIndia (similar to the template part only).** Same: template + AI for small business websites, very cheap. Different: limited to simple websites, no custom features, no chat, no engine. PromptForge's difference: custom features through Levels 4–6; they win on price and simplicity.
- **Portkey (similar to the engine/developer API only).** Same: routing, smart caching, cost tracking. Different: built for developers and enterprises, no consumer chat or builder, no prompt rewriting or conversation memory focus. For the developer API part, Portkey is very strong competition.
- **Sarvam (similar to the Indian-language idea only).** Same: tackles the Indian-language token problem. Different: builds new models and tokenizers; PromptForge would be a layer on top of existing models and could even use Sarvam's open models inside the system.

### 11.8 Overlap summary

| PromptForge part | Overlap with Indian companies | Main competitors |
|------------------|-------------------------------|------------------|
| Stage 1: optimized daily chat | Low: no Indian consumer chat product found focused on this | Global: big AI providers' own memory/caching |
| Stage 2: AI builder | High: Emergent and Rocket do the core job | Emergent, Rocket, Appy Pie |
| Template websites | High | Kevo, DomainIndia, Dukaan, Hostinger |
| Developer engine/API | Medium–high | Portkey |
| Indian language token optimization layer | Low (Sarvam works on models, not a layer) | Sarvam (indirectly) |
| Cost shown per change | Low in builders, as far as public info shows | — |

### 11.9 Strengths on each side

What they have that PromptForge does not:

1. **Money:** Emergent is a unicorn; Rocket raised $15M. They can hire top engineers and spend on marketing.
2. **Users and data:** millions of users means lots of data to improve their AI.
3. **Working product and brand:** people already trust them.

What PromptForge can have that they do not (yet):

1. Efficiency as the main goal, not a side feature.
2. Cost shown per change, so users know before they spend.
3. Indian-language prompt optimization on top of any model.
4. Focus on a small group (for example Indian freelancers/agencies) big companies do not serve specially.
5. Optimized daily chat, which none of them offer.

Big companies can copy features. The real advantage has to be focus and speed: serving one group of users better than anyone else.

Good news: the market is proven in India (Emergent and Rocket show Indian teams can build global AI builder products and small businesses pay for them), and Rocket being from Surat shows a Gujarat team can build a product used worldwide. Hard truth: competing head-on as a general AI app builder means fighting a unicorn and a well-funded Gujarat startup plus global players, which is extremely hard for a student team. Developer cost control is already covered by Portkey and global tools.

Where room remains: Indian-language prompt optimizer; tool for Indian freelancers/agencies; transparent cost per change; an efficiency engine sold to smaller builders to cut their own AI bills instead of competing with them.

## 12. Standing out and protecting the work

The suggested position is "India's cost-honest AI builder": build and edit a website in your own language, even on WhatsApp, with a fixed price before you start. Protection comes from keeping the engine private on the server and from many small moats, not from secrecy of the idea.

### 12.1 Three honest truths

1. **"Everyone uses our AI" is not a realistic goal.** Even Emergent and Lovable do not serve everyone. Products win by being the best choice for one group first, then growing; WhatsApp and Zomato started small too.
2. **Nobody can stop 100% of copying.** Big companies can copy any visible feature in weeks. What they cannot easily copy is data, users, relationships, speed and focus.
3. **Ideas are not protected; execution is.** The advantage comes from doing it better and faster.

### 12.2 Suggested positioning

India's cost-honest AI builder: build and edit your website in your own language, even on WhatsApp, with a fixed price before you start.

| Part | Why it is different |
|------|---------------------|
| Cost-honest | Builders like Emergent use credits with no per-prompt rate card; PromptForge shows the exact cost before every action |
| Your own language | Indian languages pay a real "token tax"; general builders do not focus on it |
| On WhatsApp | Big builders are web-dashboard-first; small Indian shop owners live on WhatsApp |
| Fixed price | Only possible because templates + Change Ladder keep costs controlled |

### 12.3 Six unique ideas (strongest first)

1. **Fixed-price guarantee (strongest).** "This website will cost ₹1,499 total, including up to 20 changes. Guaranteed." (₹1,499 is only an example; calculate real prices from benchmark costs.) Customers hate surprise bills; a fixed price is like a printing shop quote. A general builder writing everything from scratch cannot predict its own AI cost, so promising a fixed price is risky for them; the efficiency engine makes it safe. Efficiency becomes something the customer can see and feel.
2. **WhatsApp + voice in Gujarati/Hindi/Hinglish.** A shop owner sends a voice note: "Aaj thi gulab jamun ₹40 na badle ₹50 karo" (from today, change gulab jamun from ₹40 to ₹50). The system understands it, makes a Level 2 change (tiny cost) and replies with a preview link. Meet users where they already are, like ordering from the local kirana shop on WhatsApp. Most daily edits (price, timing, photo, offer) are cheap Levels 1–2. Not verified whether anyone already offers exactly this; it was not seen among the compared companies.
3. **Cost receipt for every change.** After each change show: `Change: Added 3 cakes to menu · Cost: ₹0.40 · Saved vs rebuild: ₹6.20`. Builds trust and doubles as marketing ("Our users saved ₹X lakh this month").
4. **Freelancer & agency mode.** White-label (the freelancer's own brand); client handover where the client makes Level 1–2 edits safely; the freelancer keeps control of bigger changes and can charge a monthly maintenance fee. Freelance design experience gives first-hand knowledge of what these users need; use yourself as customer number one.
5. **Pay only if it works.** The build is charged only when it passes all automatic checks (builds, links work, mobile view correct, requirements met). A bold promise that forces high quality; most competitors charge credits even when errors loop.
6. **Free "Bharat Prompt Saver" extension (growth hack).** A free browser extension that turns Hinglish/Gujarati prompts into clean, short English prompts for any AI chat and shows tokens saved. It is the Stage 1 Prompt Optimizer given away free, like a free sample at a sweet shop. On outside sites like ChatGPT it can only improve the typed prompt, not how that site handles its own history.

### 12.4 How it fits together

```
Free "Bharat Prompt Saver" extension --> brings users
|
v
PromptForge Chat (optimized, Indian languages) --> trust + data
|
v
Builder: fixed price + cost receipts + pay-if-works
|
+------+------+
v             v
Shop owners   Freelancers/agencies
(WhatsApp)    (white-label + handover)
```

One engine underneath, one clear promise on top: honest cost, your language, works or free.

### 12.5 Change the name

"PromptForge" is already used by many products:

- A browser extension that works inside ChatGPT, Gemini, MidJourney and Claude to save, create and run prompts with one click.
- A product on G2 described as an AI-powered prompt engineering workspace to write, optimize and deploy prompts.
- Several Product Hunt launches, including one on March 10, 2026.
- A hackathon project called "PromptForge AI" from August 7, 2026.

Problems: the name probably cannot be trademarked and might draw a legal complaint; people will not find the product on Google; and the name says "prompt tool" while the product is much bigger. Pick a new, unique name, check the Indian trademark registry (IP India) and domain availability, then register the trademark early. A trademark agent or lawyer can run the search properly.

### 12.6 What can be protected, and how

| What | Can it be protected? | How |
|------|----------------------|-----|
| Name & logo | Yes | Trademark registration |
| Code | Yes, automatically | Copyright applies automatically; keep repos private and limit access |
| Engine, prompts, model weights, routing rules | Yes, as trade secrets | Run everything on your server only; never send system prompts, rules or models to the browser or app. Users see results, never the recipe |
| Trained models + data | Yes, as trade secrets | Strict access control, encryption, logs of who accessed what |
| Team knowledge | Yes, with contracts | NDA + IP assignment agreement (everything employees/interns build belongs to the company) + vesting for co-founders |
| The idea itself | No | Cannot be owned by anyone |
| Software patent | Difficult in India | Under Section 3(k) of the Indian Patents Act, computer programs "per se" cannot be patented; some software inventions with a clear technical effect may qualify. Ask a patent attorney before spending money |

Real-life example: Coca-Cola never patented its recipe; it kept it secret inside the company for over 100 years. The result is public, the recipe stays inside the server. Most investors do not sign NDAs: show them what the system achieves (benchmark, users, growth), not exactly how the engine works.

### 12.7 Moats that are hard to copy

A moat is like the water around a fort: it makes attacking hard.

| Moat | Why competitors cannot copy it quickly |
|------|----------------------------------------|
| Data flywheel | Every user edit teaches the router, level picker and models; more users → better system → more users. A copier starts from zero |
| Template & component library | Hundreds of tested, India-specific templates (sweet shop, coaching class, clinic, saree store) take years to build well |
| Freelancer network | Clients freelancers bring stay; later a template marketplace where freelancers sell designs creates a network effect |
| Language depth | Understanding Gujarati/Hindi/Hinglish business requests (prices, local words, voice notes) needs lots of local data and testing |
| Cost advantage | If each site is much cheaper to build, prices can be offered that competitors cannot match without losing money |
| Trust & brand | "Fixed price, works or free" becomes a reputation, which takes years to build |
| Speed | Small teams can ship weekly; big companies take longer to change direction |

No single wall protects the company; many small moats together do.

**Summary:** aim to be the best choice for Indian small businesses and freelancers first; stand out with a fixed-price guarantee, WhatsApp + voice in Indian languages, cost receipts, freelancer mode, pay-only-if-it-works and a free prompt-saver extension; change the name and trademark the new one; keep the engine, prompts and models on the server with private code, NDAs and IP agreements; software patents are difficult in India; real protection comes from data, templates, freelancer network, language depth, cost advantage, trust and speed.

## Sources

Facts about companies, prices, funding and schemes came from web searches during this conversation (November–December 2026). Links still available are listed below. Other figures (Bolt and Lovable pricing, Compresr, The Token Company, Morph, SuperCompress, Headroom, Hostinger, Kevo, DomainIndia, Kite, Replit–Razorpay, Rocket, Appy Pie, Portkey, Sarvam, the Indic token study, IndiaAI GPU pricing, SSIP 2.0 and SISFS) came from search results whose links are no longer at hand; re-check them on the companies' and government's official pages before using them in a pitch.

**Emergent pricing and growth**

- Emergent pricing page
- Emergent help: credits and pricing
- Emergent help: plans and credits
- Usage Pricing: Emergent blueprint
- HostAdvice: Emergent pricing explained
- eesel AI: Emergent AI pricing 2026
- Sacra: Emergent research
- Analytics Vidhya: vibe coding with Emergent (INR prices)

**Existing products named "PromptForge"**

- PromptForge browser extension (Chrome Web Store)
- Prompt Forge on G2
- PromptForge reviews on G2
- PromptForge on Product Hunt (launched March 10, 2026)
- PromptForge AI hackathon project on lablab.ai

**Official portals to check**

- Startup India (SISFS status, DPIIT recognition)
