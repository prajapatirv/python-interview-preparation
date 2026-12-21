# Interview Coach

Scenario-based interview preparation for **Java** and **Python**, from freshers to architects, with an
AI coach (Claude API) and a fully usable offline mode.

It reads **every** question already in this workspace — crib sheets, deep dives, the Q&A guides, the
Python question index — plus the new **scenario answer banks**, organises them by topic, and adds
practice, mock interviews and job-description planning on top.

```bash
./start.sh          # Windows: start.cmd   -> http://127.0.0.1:8100   (stop: ./stop.sh / stop.cmd)
```

First run creates `.venv`, installs `requirements-dev.txt` and copies `.env.example` to `.env`.
With no setup the app runs in **offline mode**: every stored answer, practice, mock-interview scorecards and
search work from the bank itself, at no cost. For the AI coach, run `ant auth login` once (recommended, no key
stored) or put `ANTHROPIC_API_KEY=...` in `.env`, then restart; the AI pill shows which one is in use. See the
workspace README, "AI: offline by default, sign-in optional".

## Learn and use the Claude question-bank pipeline

For a walkthrough of the provider and retrieval pipeline, open **GenAI path → Build the Coach with Claude**. The five cards cover setup, tool selection, retrieval, failure handling and evaluation. Add the tag `coach-claude-pipeline` to a related card in any collection and reload the library to include it in this stage.

In **Ask anything**, choose **Whole question bank** to ground a response in up to three Java, Python or AWS cards. Offline mode searches the original wording. In Claude mode the server first requests search terms using a read-only tool schema, executes the search locally, then streams an explanation from the selected cards. Open the linked sources to check the answer. When a daily limit is configured, the server reserves two request slots upfront, including when retrieval ends early. The existing stack and topic options use one slot. [Claude tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) · [Claude message streaming](https://platform.claude.com/docs/en/build-with-claude/streaming)

## Practice a mock interview without an AI key

1. Open your experience plan and choose **Mock interview on my focus topics**. The selected chips are the plan's core topics. Change them if needed, choose a level and round length, and leave **Local answer comparison** selected.
2. Answer the question from memory. On **Submit answer**, the Coach sends the card ID and your answer to its own server. This mode makes no model or embedding API calls, even when the server has an AI key.
3. Read each reference point alongside the matching words from your response. For example, an answer about using a cooperative-sticky assignor can match that passage on the Kafka rebalancing card. A sentence about an unrelated topic leaves it for review. **Show model answer** opens the full authored explanation.
4. Try the suggested follow-up aloud, then use **Revise answer** to practice again or continue. The summary links to each original question and distinguishes skipped questions. Local comparisons stay in the current round and do not change five-dimension score history.

Cards can supply a **Practice checkpoints** section with one independently assessable claim per bullet. The Java equality contract and GenAI tenant-filter questions use these authored checkpoints. Otherwise the matcher selects up to five distinct passages from the card's concepts, answer, trade-offs, monitoring and spoken summary. It compares meaningful terms in each response passage, recognizes glossary expansions such as JVM and Java virtual machine, and displays the best supporting excerpt when overlap meets the threshold. Use the comparison to spot topics to revisit. Correct paraphrases may have little overlap, and reversing a claim can preserve most of its words. When passages differ in explicit negation or switch between possibility and requirement, **Check the meaning** shows both passages and withholds wording credit. The check cannot catch every reversal. Revising an answer shows how many points were newly matched or lost. Code-only answers without prose require manual comparison against the model answer.

## Study AWS

Select **AWS** to browse 27 topic sets or choose a foundations, architecture or serverless study plan. The 15 PAL cases appear on their matching topic cards. In **Learn**, read the case and expand its original option and reasoning when ready. Choose **Quick answer** for the current recommendation. The [AWS review report](../AWS/README.md) maps each original question and records the independent review status.

## Find and read a question

Choose **Find questions**, enter a title, keyword, acronym or card ID, and select **All questions**, **Java**, **Python**, **AWS** or **GenAI path**. For example, search for `vector database` within GenAI. Open a result to read its explanation and expand **Explain the terms in this answer** when a definition is available. Use **Back to search results** to keep your query, scope and page. **Link to this question** opens the permanent card address you can bookmark or share.

## What a learner can do

| Screen | What it does | Needs a key? |
|---|---|---|
| **Topics** | Every topic for the stack, question counts by source, progress. Inside a topic: filter by experience band (fresher 0–2 · mid 3–6 · senior 6–10 · architect 10+), by source, search; reading list of deep dives; runnable example files. | No |
| **Question card** | Scenario answers render as *live scenario → what they're checking → how I answer → trade-offs → monitoring → follow-ups → 60-second answer*. "I can answer this" tracks progress. | No |
| **Practice mode** | Hides the answer; you type yours first, then get a scorecard, a rewrite, or reveal the model answer. | Better with |
| **Quick revision** | Shows only the 60-second answers. | No |
| **Go deeper** | A second scenario, edge cases and the three hardest follow-ups for that question. | Yes |
| **Ask anything** | Free question ("How can we do rebalancing in Kafka?") answered scenario-first, grounded on the closest bank questions (listed under the answer). | Better with |
| **Mock interview** | Pick topics + level + count; questions come from the bank (scenarios first); each answer is scored on five dimensions; the round ends with averages and your weakest dimension. Scores are kept per topic. | Better with |
| **Job description** | Paste a JD; get matched topics, a study plan, likely questions and stories to prepare. | Better with |
| **Draft a new question** | The AI writes a new scenario question in the bank format; **Save** appends it to the topic's scenario bank (tagged `ai-draft`). | Yes |
| **Check my answer** | In Practice mode: your answer is split into claims, each judged correct / partly correct / incorrect / outdated / could not verify against the bank, with the correction, what was missing, a scorecard and a stronger answer. Every check is stored. | Real verdicts need a key; the mock only confirms what the bank supports |
| **My answers / alternatives** | Save a checked answer under a label (e.g. "Spring Kafka angle"); submit it as *another strong answer*. An automatic gate (no wrong/outdated claim, depth and trade-offs >= 4, >= 40 words) decides whether a reviewer sees it. | Key for a meaningful gate |
| **Review** | Reviewer queue; approving writes `**Another strong answer (<angle>)**` into the question's own Markdown file. | No |
| **Progress** | Average score and wrong-claim rate per topic, weakest questions, repeated mistakes, and the checker eval history. | No |
| **Coverage** | Every question-bearing Markdown file in the repos, its kind, topic and count — and anything not wired in. | No |

Deep link to one question: `#/<stack>/q/<id>`.

## How content is organised (no code changes to add content)

```text
interview-coach/skills/<stack>/_persona.md   stack: content root, guides, index; body = AI persona
interview-coach/skills/<stack>/NN_topic.md   one topic ("skill"): crib, docs, examples, folders, keywords;
                                             body = the AI instruction pack for that topic
<content root>/interview-scenarios/*.md      scenario banks; front matter `skill:` attaches them to a topic
```

Question sources and how each reaches a topic:

| Kind | Source | Topic assignment |
|---|---|---|
| `scenario` | `*/interview-scenarios/*.md` | `skill:` in the bank's front matter |
| `crib` | `java-interview-prep/topics/*.md` | listed in the skill file |
| `deepdive` | `*/deep_dive/*.md` ("Interview questions and full answers") | listed in the skill file |
| `guide` | the Java Q&A guides (mixed topics) | keyword classification (`keywords:`), fallback `general` |
| `index` | `python-interview-prep/QUESTION_INDEX.md` | folder number (`folders:`), else keywords |

`java-interview-prep/QUESTION_INDEX.md` is not read: it is generated from `topics/` by `build_site.py`.

### Scenario answer format (machine-read)

```markdown
### Q12 [senior] How do you handle consumer-group rebalancing in production?
tags: rebalancing, static-membership, kip-848

**The live scenario**
**What the interviewer is really checking**
**How I answer it**
**Trade-offs and what can go wrong**
**How I'd monitor it**
**Numbers I quote**            (optional)
**Follow-ups to expect**       - *question* -> answer
**60-second answer**
**Minimal config**             (optional, at most ~5 lines)
```

Levels: `fresher`, `mid`, `senior`, `architect` (crib levels basic/intermediate/advanced/design map onto them).

A question's id is a hash of its stack, file, label and title, so retitling it resets browser progress and
breaks any `reviewed/` entry for the Answer Map. To retitle without losing either, first pin the current id with
an optional `qid:` line next to `tags:` (lowercase letters, digits and hyphens, 3-64 characters):

```markdown
### Q12 [senior] How do you handle consumer-group rebalancing in production?
tags: rebalancing, static-membership, kip-848
qid: 3f9a1c2b7d40
```

### Objective, roles and scoring rubrics

Two more optional lines go next to `tags:` and `qid:`, in any order:

```markdown
objective: coding
roles: backend, lead
```

`objective` says what the learner is asked to do (`concept`, `comparison`, `coding`, `design`, `debugging`,
`behavioral`; an unknown value is ignored). It is separate from `kind`, which only records which file format a
question came from. `roles` is informational and `/api/round` can filter on both (`?objective=coding&role=backend`).

The objective picks the rubric that **Check my answer** scores with (`app/services/rubrics.py`):

| Rubric | Used for | Dimensions (each 1-5) |
|---|---|---|
| `coach-v1` | everything without a coding or behavioral objective | scenario, depth, trade-offs, monitoring, clarity |
| `coding-v1` | `objective: coding` | correctness, approach and invariant, complexity, edge cases, clarity |
| `behavioral-v1` | `objective: behavioral` | situation, own actions, evidence, outcome, reflection |

Every result and new attempt records its rubric id; attempts stored before rubrics were versioned read as
`coach-v1`. All rubrics use the same 1-5 scale and a plain mean, but they measure different things, so compare
scores only within one rubric id. **Never edit a published rubric: add a new id.** The live mock-interview round
still uses `coach-v1` and the five-dimension local history. The PDF deck's 203 cards each carry a pinned `qid:`.

## Architecture

```text
app/main.py -> app/api/routes.py -> app/services/{library, bank, retrieve, ai, checker, submissions,
                                                  insights, evaluation, auth, store, supabase_store}.py -> app/config.py
```

- `services/bank.py` — parsers for every question format (headings, sections, index bullets).
- `services/library.py` — loads stacks/topics/questions from the skill files; `coverage()`; saving.
  Held in a `LibraryHolder` on `app.state` so `/api/reload` swaps it atomically.
- `services/retrieve.py` — keyword/IDF retrieval for grounding (no vector DB at this size).
- `services/ai.py` — prompt building + two providers behind `stream_answer()`: Claude (streaming,
  system prompt cached per topic, `effort` from config, server-side refusal fallback) and the offline mock.
- `services/checker.py` — answer fact-check (JSON from Claude, normalised; offline mock fallback), `PROMPT_VERSION`.
- `services/store.py` / `supabase_store.py` — attempts and submissions. SQLite (`data/coach.db`, single user)
  by default; Supabase when `SUPABASE_URL` + `SUPABASE_SERVICE_KEY` are set. Schema: `supabase/schema.sql`;
  copy local data with `scripts/migrate_sqlite_to_supabase.py`.
- `services/auth.py` — Supabase bearer token verified against `/auth/v1/user`; reviewer = `app_metadata.role`
  or `COACH_REVIEWERS`. Without Supabase the single local user is also the reviewer.
- `scripts/answer_map/` — builds the shareable Interview Answer Map page from the same banks and tracks; see its README.
- `services/evaluation.py` + `evals/checker_cases.json` + `scripts/run_eval.py` — planted-error eval of the
  checker (error recall, false-alarm rate); needs the Claude provider, the mock is reported as not evaluable.
- `static/index.html` — single page, no CDN, light/dark, hash routing.

Settings (env or `.env`): an `ant auth login` profile (`ANTHROPIC_PROFILE` picks one) or `ANTHROPIC_API_KEY`, `AI_MODE` (`auto`|`claude`|`mock`), `ANTHROPIC_MODEL`
(default `claude-sonnet-5-5`), `AI_EFFORT` (`medium`), `AI_MAX_TOKENS`, `AI_FALLBACKS` (1),
`PORT` (8100), `COACH_ALLOW_SAVE` (1), `COACH_ROOT` (workspace root), `COACH_SKILLS`, `COACH_DATA`,
`SUPABASE_URL` / `SUPABASE_ANON_KEY` / `SUPABASE_SERVICE_KEY`, `COACH_REVIEWERS`, `GATE_MIN_DEPTH`,
`GATE_MIN_TRADEOFFS`, `GATE_MIN_WORDS`.

## Tests

```bash
.venv/Scripts/python.exe -m pytest      # 72 tests; Linux/macOS: .venv/bin/python -m pytest
```

`tests/test_real_repo.py` runs against the real content and is the **"nothing forgotten" canary**:
it fails if any question file is not wired into a topic, if the crib count drops below 473, if a
scenario answer misses a required section, or if the `general` bucket grows (a keyword gap).

## Experience tracks

The Topics tab starts by asking for your experience: **2+ years**, **6+ years**, **Senior engineer** (10+, hands-on), **Architect or lead** (12+), or **All topics**. A track
turns the whole bank into a short plan with topics grouped as *Focus first*, *Also prepare* and *Know the basics*, and
questions grouped as *Basics*, *Applied*, *Advanced* and *Design*. Every topic page can still show all of its questions.

To change a track, edit `skills/<stack>/_tracks.json`, with no code change:

| Field | Meaning |
|---|---|
| `focus` | Topics in the track, each with a `weight` (`core`, `also`, `aware`) and a `why` shown on its card |
| `quota` | How many questions a `core` topic takes at each level; `weights` scale that for the other two |
| `stage_order` | Study order, so a senior track can start with Design |
| `kinds` | Sources to draw from; only use those with reliable level labels |
| `exclude` | Patterns matched against a source path or title: personal project material and one company's domain, which suit your own prep but not a general plan |
| `levels_reliable` | `false` hides the stages, for a stack whose questions aren't labelled (Python today) |

Selection (`app/services/tracks.py`) is repeatable. Questions reported from real interviews come first, sources take turns so
one big list can't fill a stage, and a question that repeats one already chosen is skipped. Which topics matter at which level is an
editorial judgement based on the reported rounds in this repo, not survey data, so adjust it as you learn more.

## Reviewed knowledge bank

The offline discovery engine indexes the Coach library and tracks approval per content revision. Run `python -m app.knowledge sync` from this directory and open **Reviewed bank** to browse approved questions. The [knowledge engine guide](docs/knowledge/README.md) links to the review commands, architecture, taxonomy and rollout criteria.

### Live AI request allowance

Hosted mode defaults to 100 live AI requests per authenticated user per UTC day. Set `AI_DAILY_REQUEST_LIMIT` to change the allowance. Zero disables live requests and -1 removes the limit (the local default). Streaming and answer checks reserve one request before dispatch. A reviewer evaluation reserves one per case. Failed or interrupted requests keep their reservation. Offline mock requests use no allowance.

For an existing Supabase installation, apply the `ai_daily_usage` table and `reserve_ai_requests` function block in [the database schema](supabase/schema.sql) before deploying the application. The hosted allowance is shared across server instances. Saving bank content and reloading it require a reviewer account in hosted mode.
