# Module 19 — Claude and AI engineering (P1)

Hypothetical interview exercises. The candidate reports extensive Claude usage in the last project; describe only usage you can substantiate, and do not quote productivity numbers you did not measure. Documentation: [Claude Code documentation](https://docs.anthropic.com/en/docs/claude-code/overview) · [Anthropic API documentation](https://docs.anthropic.com/en/api/getting-started) · [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html) · [Model Context Protocol](https://modelcontextprotocol.io/).

### Q248 [senior] How do you use Claude Code (or a similar coding assistant) on a Java/Spring repository, and what is your workflow?
qid: vector-java-248
tags: vector, ai
objective: concept

**Start here: the concepts**
A coding assistant reads the repository, proposes or makes edits and runs commands. The engineer remains accountable for correctness, security and design.

**What the interviewer is checking**
Whether you use AI as a disciplined tool with verification, not as an oracle.

**How I answer it**
- Orient: ask it to summarise the module structure, entry points and conventions before changing anything; verify the summary against the code.
- Plan: for non-trivial work, request a plan with files to change and tests to add; review and adjust before it edits.
- Small steps: one reversible change at a time in a branch; the assistant runs `./gradlew test` and fixes failures; I review the diff like any pull request.
- Provide context in a project memory file (`CLAUDE.md`): build commands, architecture notes, coding conventions, do-not-touch areas.
- Use it for tests (characterisation tests first), mechanical refactors, explanations of unfamiliar code, log analysis and drafting documentation.
- Keep humans responsible for design decisions, security-sensitive code, schema changes and release decisions.
- Record what the assistant did in the commit or PR description when team policy requires it.

**Trade-offs and what can go wrong**
It can produce plausible but wrong code, invent APIs or ignore project conventions. Large unreviewed diffs hide mistakes.

**Practical check**
Describe a real task from your last project in four steps: context given, plan reviewed, tests run and what you corrected. Use only true details.

**Follow-ups to expect**
- *What did you not delegate?* Design trade-offs, security reviews and approvals.
- *How did you measure benefit?* Only with data you actually have, otherwise qualitative.

**60-second answer**
I give it repository context and conventions, ask for a plan, work in small reversible steps with tests, review every diff and keep design, security and release decisions with humans.

**Further reading**
- [Claude Code best practices](https://docs.anthropic.com/en/docs/claude-code/best-practices)

### Q249 [senior] How do you validate AI-generated code before it reaches production?
qid: vector-java-249
tags: vector, ai, quality
objective: design

**Start here: the concepts**
Generated code gets the same gates as human code, plus extra scepticism about invented APIs, subtle logic errors and missing edge cases.

**What the interviewer is checking**
A layered verification approach.

**How I answer it**
- Compile and run the existing test suite; add tests for the new behaviour, written or reviewed by a human with the expected results independently reasoned.
- Characterisation or golden-master tests for refactors and rewrites (Q217).
- Static analysis (SonarQube, Spotless, SpotBugs), dependency and secret scanning, and a security review for authentication, authorisation, input handling and cryptography.
- Check every new dependency exists, is maintained and licensed appropriately (AI assistants can suggest non-existent or malicious package names).
- Read the code: do I understand each line? If not, simplify or ask for an explanation and verify it.
- Check against official documentation for version-specific APIs (Boot 3 versus 2, Security 6).
- Small, reversible changes behind feature flags; canary rollout and monitoring.
- Peer review as normal; mark AI-assisted changes if policy requires.

**Trade-offs and what can go wrong**
Tests written by the same assistant can share its misunderstanding. Passing tests prove only what the tests assert.

**Practical check**
Ask an assistant for a method with a subtle edge-case bug, then find it through tests and review.

**Follow-ups to expect**
- *What is a hallucinated API?* A method or library that does not exist but looks plausible.
- *Who is accountable for AI code?* The engineer who commits it.

**60-second answer**
Compile, test, add independent tests, run static and security scans, verify dependencies and APIs against official docs, review line by line, ship in small reversible steps and monitor.

**Further reading**
- [OWASP Top 10 for LLM applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

### Q250 [senior] Use Claude to modernise Java/Spring/Gradle code: what does a safe, effective migration prompt and process look like?
qid: vector-java-250
tags: vector, ai, migration
objective: design

**Start here: the concepts**
Good prompts state the goal, constraints, success criteria and what must not change. Good processes keep the assistant inside a verified loop.

**What the interviewer is checking**
Prompt-engineering judgement tied to a concrete migration.

**How I answer it**
- Prompt contents: current and target versions (Java 8 to 17, Boot 2.7 to 3.x), the module scope, the rules ("public API and JSON contract must not change"; "do not edit generated code"; "keep commits small"), and the commands that verify (`./gradlew test`).
- Prefer deterministic tools for mechanical changes (OpenRewrite recipes for javax to jakarta and Boot upgrades) and use the assistant for the long tail: failing tests, custom code and explaining errors.
- Loop: change, build, test, read failures, adjust; stop on unexplained failures and report.
- Ask it to produce a migration checklist and compatibility matrix, then verify each entry against release notes (Q227).
- For Security 6, ask it to propose the new `SecurityFilterChain` and then validate with an access-matrix test (Q170).
- Keep a migration log of decisions, and review diffs per module.
- Protect secrets: do not paste credentials or customer data into prompts; use the approved enterprise setup.

**Trade-offs and what can go wrong**
An assistant may "fix" a failing test by changing the test. Review test changes with extra care.

**Practical check**
Write the prompt for the javax to jakarta step including constraints and verification, and note what you would check in the diff.

**Follow-ups to expect**
- *Why OpenRewrite plus an assistant?* Recipes are repeatable and auditable; assistants handle exceptions.
- *How do you avoid scope creep?* Explicit constraints and small commits.

**60-second answer**
I state versions, scope, constraints and verification commands, use deterministic recipes for mechanical edits, let the assistant handle the long tail in a build-test loop, and review every diff and test change.

**Further reading**
- [OpenRewrite Spring Boot 3 migration recipe](https://docs.openrewrite.org/recipes/java/spring/boot3/upgradespringboot_3_0)

### Q251 [senior] Prompt and context engineering: how do you get reliable output, and what goes into a `CLAUDE.md`?
qid: vector-java-251
tags: vector, ai
objective: concept

**Start here: the concepts**
The model only knows what is in its context. Clear instructions, relevant files and examples improve results; vague requests produce generic code.

**What the interviewer is checking**
Practical craft rather than buzzwords.

**How I answer it**
- Be specific: goal, inputs, constraints, output format, acceptance criteria; give a small example of desired style.
- Provide only relevant context: the files and interfaces involved, not the whole repository.
- Break large tasks into steps; ask for a plan first; review before execution.
- Ask for reasoning on trade-offs when choosing between designs, then decide yourself.
- `CLAUDE.md` content: how to build and test (commands), project structure, coding conventions, architecture rules (layering, transaction boundaries), security rules (no secrets, tenant isolation), things to avoid, and links to key docs.
- Keep the file concise and current; treat it like code with review.
- Use iterative correction: when output is wrong, say exactly what is wrong and why.
- Be aware of context limits: long sessions drift; start fresh with a summary when needed.

**Trade-offs and what can go wrong**
Overlong instructions are ignored or contradict each other. Stale `CLAUDE.md` content misleads.

**Practical check**
Write a 15-line `CLAUDE.md` for the practice application and test whether the assistant follows two of its rules.

**Follow-ups to expect**
- *What is few-shot prompting?* Giving examples to shape output.
- *Why plan before code?* Cheap to correct a plan, expensive to revert a large diff.

**60-second answer**
Specific goals and constraints, relevant context, stepwise plans, explicit acceptance criteria and a concise CLAUDE.md with commands, conventions and rules, kept current and reviewed.

**Further reading**
- [Memory and CLAUDE.md](https://docs.anthropic.com/en/docs/claude-code/memory)

### Q252 [senior] MCP, tools and agents: what is the Model Context Protocol and where does an approval gate belong?
qid: vector-java-252
tags: vector, ai, agents
objective: concept

**Start here: the concepts**
MCP is an open protocol that lets AI applications connect to external tools and data through standard servers. Agents combine a model with tools in a loop.

**What the interviewer is checking**
Conceptual accuracy and safety design, relevant to the AI hackathon project (describe only what you built).

**How I answer it**
- An MCP server exposes tools, resources and prompts; a client (for example an IDE or assistant) discovers and calls them with the model's requests.
- Use cases: querying a database read-only, reading tickets, running diagnostics, fetching documentation.
- Safety: least-privilege credentials per tool; read-only by default; allow-lists of commands; validate and sanitise tool inputs; log every tool call for audit.
- Approval gates: require explicit human approval before any state-changing or irreversible action (deployments, deletes, payments); present the planned action and its impact.
- Prompt injection: content from tools (web pages, tickets) can contain instructions; treat it as untrusted data and never let it widen permissions.
- Observability: trace agent steps, tool calls and outcomes; set budgets and timeouts to limit runaway loops.
- For an ops agent: reading logs and metrics is low risk; scaling or restarting services needs approval; deleting resources is blocked or double-approved.

**Trade-offs and what can go wrong**
Overbroad tool permissions turn a prompt injection into an incident. Too many approval prompts cause fatigue; categorise by risk.

**Practical check**
For an "ops master agent" list five tools, mark each read-only or mutating and decide which need approval.

**Follow-ups to expect**
- *Is MCP only for Anthropic?* It is an open standard adopted by several vendors and tools.
- *Why an audit trail?* Accountability and incident investigation.

**60-second answer**
MCP standardises how assistants reach tools and data. I give each tool least privilege, make mutating actions require human approval, treat tool output as untrusted, and log and bound agent behaviour.

**Further reading**
- [MCP specification](https://modelcontextprotocol.io/specification)

### Q253 [senior] RAG concepts: how would you build retrieval-augmented answers over training content and what are the failure modes?
qid: vector-java-253
tags: vector, ai, rag
objective: design

**Start here: the concepts**
Retrieval-augmented generation gives the model relevant documents at query time instead of relying on memorised knowledge. It reduces hallucination and allows up-to-date, source-cited answers.

**What the interviewer is checking**
Understanding of the pipeline and its quality risks, since the account may use RAG (an unverified lead; treat as hypothetical).

**How I answer it**
- Ingest: split documents into chunks (with overlap and structure awareness), embed them with an embedding model and store vectors plus metadata (tenant, source, version) in a vector store.
- Query: embed the question, retrieve top-k similar chunks (optionally hybrid keyword plus vector search and reranking), build a prompt with the chunks and instructions to answer only from them with citations, call the model.
- Tenant isolation: filter retrieval by tenant metadata in the store itself, never after the fact; a leak here exposes another customer's content.
- Evaluation: a labelled question set with expected sources; measure retrieval recall and answer faithfulness; regression-test after changes to chunking, embeddings or prompts.
- Failure modes: irrelevant retrieval, missing context across chunk boundaries, stale documents, prompt injection hidden in documents, citing wrong sources, and over-long contexts.
- Operations: cost and latency budgets, caching, rate limits, content updates and deletion handling.
- Fallback: say "I do not know" when retrieval confidence is low.

**Trade-offs and what can go wrong**
Bigger chunks keep context but dilute relevance; smaller ones lose context. Embedding model changes require re-indexing.

**Practical check**
Sketch the data flow for a hypothetical "ask a compliance policy" feature with tenant filtering and a citation requirement.

**Follow-ups to expect**
- *RAG versus fine-tuning?* RAG injects current knowledge at query time; fine-tuning changes model behaviour or style.
- *How do you test it?* Golden question sets and automated checks for citations.

**60-second answer**
Chunk and embed content with tenant metadata, retrieve with filters and reranking, prompt the model to answer only from cited sources, evaluate retrieval and faithfulness with a test set and guard against stale or malicious content.

**Further reading**
- [Anthropic: contextual retrieval](https://www.anthropic.com/news/contextual-retrieval)

### Q254 [senior] Using Claude through Amazon Bedrock: what changes versus the direct API, and what do you secure?
qid: vector-java-254
tags: vector, ai, aws
objective: design

**Start here: the concepts**
Bedrock offers foundation models, including Claude, through AWS APIs with IAM-based access, VPC options and AWS-native logging. The request shape and capabilities can differ from the direct API, so verify per model and region.

**What the interviewer is checking**
Cloud integration judgement; confirm what you actually used (the resume mentions Claude via Bedrock and Amazon Q).

**How I answer it**
- Access: IAM roles and policies control `bedrock:InvokeModel`; model access must be enabled per account and region; no API key in the application.
- Network: VPC endpoints (PrivateLink) keep traffic off the public internet.
- Data governance: understand AWS's data handling terms for Bedrock; do not send secrets or personal data unless policy allows and it is redacted or necessary.
- Reliability: handle throttling (`ThrottlingException`), timeouts and retries with back-off; consider cross-region inference profiles and quotas.
- Cost control: token budgets, model choice by task (smaller models for classification), caching and monitoring usage with CloudWatch.
- Logging: model invocation logging to S3 or CloudWatch, with care for sensitive content.
- Guardrails: Bedrock Guardrails for content and sensitive-information filtering where configured.
- From Java: AWS SDK for Java v2 `BedrockRuntimeClient`; wrap behind an interface so the provider can change and tests can stub it.

**Trade-offs and what can go wrong**
Model IDs, quotas and features vary by region; hard-coding them causes failures. Logging full prompts can store sensitive data.

**Practical check**
Define a `TextGenerator` interface with a Bedrock implementation and a fake for tests; show a timeout and throttle handling test.

**Follow-ups to expect**
- *Why wrap the SDK?* Testing, provider changes and consistent error handling.
- *Where do prompts live?* Versioned in code or configuration, reviewed like code.

**60-second answer**
Bedrock gives IAM-controlled, VPC-private access to Claude with AWS logging and quotas. I wrap it behind an interface, handle throttling, control cost, log carefully and protect sensitive data.

**Further reading**
- [Bedrock runtime API](https://docs.aws.amazon.com/bedrock/latest/userguide/api-methods-run.html)

### Q255 [senior] Limits, risks and governance: hallucination, data leakage, licensing and approved tools. How do you speak about them to a client?
qid: vector-java-255
tags: vector, ai, governance
objective: behavioral

**Start here: the concepts**
AI assistance has real value and real risks. Clients care about confidentiality, quality and accountability.

**What the interviewer is checking**
Risk-aware pragmatism and the ability to follow enterprise policy.

**How I answer it**
- Use only approved tools and accounts (enterprise plans with the right data terms); never paste secrets, credentials, customer data or proprietary code into unapproved services.
- Hallucination: verification gates (Q249); do not accept confident but unverified claims.
- Licensing and provenance: be careful with large generated snippets resembling open-source code; follow the organisation's policy.
- Security: review generated code for injection, authentication and authorisation flaws; keep dependency hygiene.
- Privacy: minimise and redact data in prompts and logs.
- Accountability: humans approve merges and releases; document AI assistance where required.
- Measurement: track real outcomes (cycle time, defect rate, review effort) before claiming productivity gains; do not state numbers you have not measured.
- Limits: assistants can lose context in large codebases, struggle with obscure internal frameworks and reflect outdated knowledge of library versions.

**Trade-offs and what can go wrong**
Banning tools drives shadow usage; give people an approved, safe option and training.

**Practical check**
Prepare a two-minute answer to "how do you ensure AI-assisted code is safe for our client?" with only true examples.

**Follow-ups to expect**
- *What would you refuse to do with AI?* Share secrets or customer data, or skip review of security-critical code.
- *How do you handle a client who prohibits AI?* Follow the policy and work without it.

**60-second answer**
Approved tools only, no secrets or customer data in prompts, mandatory verification and review, awareness of licensing and outdated knowledge, and claims limited to what I have measured.

**Further reading**
- [Anthropic usage policy](https://www.anthropic.com/legal/aup)
