---
id: coach-claude-pipeline
title: Build the Coach with Claude
skill: python-genai
---

### Q1 [fresher] How do you connect this Coach to Claude and verify the selected provider?
qid: coach-claude-setup
tags: coach-claude-pipeline, claude, configuration

**Start here: the concepts**
The browser calls the Coach. The Coach chooses a provider on the server, where the credential stays.

**How I answer it**
Start the Coach with `interview-coach/start.cmd` on Windows. Open the local URL and check the provider pill. Set `ANTHROPIC_API_KEY` in the server environment or the Coach's local .env, select `AI_MODE=claude`, and restart. Inspect `/api/status` for the provider and model. Send a short question through Ask anything to verify that the credential actually works. To exercise the same flow offline, restart with `AI_MODE=mock`.

### Q2 [mid] How does Claude choose search terms for the whole question bank?
qid: coach-claude-planner
tags: coach-claude-pipeline, tool-use, retrieval

**Start here: the concepts**
A tool call describes an operation. Application code owns the implementation. Here the only operation available to the planner searches interview questions.

**How I answer it**
Select Whole question bank and ask how a team would evaluate retrieval for an interview coach. The server sends the learner's text and the search tool schema to Claude. It checks the returned tool name and query before searching the current library. If the planner times out, returns unusable input, or finds zero cards, the server searches with the learner's original wording. Try the same prompt in offline mode and compare the source IDs.

### Q3 [mid] How do you keep a generated answer grounded as the collection grows?
qid: coach-claude-grounding
tags: coach-claude-pipeline, grounding, rag

**Start here: the concepts**
Retrieval selects candidate evidence. A stable card ID lets the learner open the original answer and inspect a particular claim.

**How I answer it**
The whole-bank index covers titles, tags and card text across all loaded stacks. The server passes at most three resolved cards to the answer step and exposes their IDs in the response headers. For a question about Lambda retries, open each source and check whether it discusses the same invocation mode. A keyword hit for retries alone may concern a different service. An empty search ends with a request for a more specific term.

### Q4 [senior] How do you bound a Claude workflow when a provider call fails?
qid: coach-claude-bounds
tags: coach-claude-pipeline, request-budget, reliability

**Start here: the concepts**
Planning and answering are separate provider operations. A daily allowance must account for both before the application starts the workflow.

**How I answer it**
With a daily allowance of one, submit a live whole-bank question. Expect HTTP 429 before either step runs. With capacity for two, a planner failure falls back to literal search. If cards are found, the answer step can still run. An answer stream can fail after some text has arrived, so inspect its final status before using the output. Offline practice lets a learner open the source and continue during provider downtime.

### Q5 [senior] How would you tell whether the agentic search step improves interview preparation?
qid: coach-claude-evaluation
tags: coach-claude-pipeline, evaluation, observability

**Start here: the concepts**
Score retrieval and answering separately. A fluent explanation can hide a search that returned the wrong card.

**How I answer it**
Prepare unseen questions with acceptable source IDs, including an ambiguous prompt, a cross-stack comparison and a query with no matching card. Run the literal and planned searches against the same bank revision. For each query record whether an expected ID appears among the first three results. Then check whether the answer's claims are supported by those cards. Compare latency and provider requests per supported answer before widening the rollout.
