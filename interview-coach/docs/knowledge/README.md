# Interview Labs Knowledge Engine

## Repository assessment

The baseline inventory from Library.load() on 4 December 2026 contained 2,385 Java cards across 19 topics and 727 Python cards across 10 topics. All 3,112 public IDs were distinct. Grouping by stack and case-folded, trimmed title yielded 464 groups with multiple members. Four Java cards ask “What is a consumer group?” Different answers may test different skills. All baseline cards lacked explicit roles and 2,981 lacked a learning objective. File format is recorded for every card. It cannot stand in for interview type. Two architecture scenarios added with the engine bring the source count to 3,114.

| Area | Evidence and reuse | Gap or decision |
|---|---|---|
| Content | app/services/bank.py parses five Markdown formats. Library.load applies topic tags, combines foundations and preserves pinned IDs. java/InterviewTopic also contains editorial mapping and review evidence. | Ingest the resulting library. Preserve source path, label, body and sections. Review PDF provenance separately before any redistribution. |
| Navigation | static/index.html serves topics, plans, progress, mock interviews, reviews and coverage. tracks.py defines focused learning paths. | Reviewed bank has a separate entry and serves the approved revision. Existing public IDs remain the learner identity. |
| Search | /api/search/{stack} ranks an in-memory pool. Existing coverage checks whether Markdown sources are wired into topics. | Discovery coverage measures published concepts. Title search and cursor pagination are available on the reviewed bank. |
| Persistence | app/services/store.py and supabase_store.py store interactions. supabase/schema.sql supplies hosted tables. | Create a separate rebuildable membership index. Preserve the review database as operator data. |
| AI and evaluation | shared/prepkit, app/services/ai.py, checker.py, rubrics.py and evals/checker_cases.json supply offline mode, interactive generation and scoring. | Keep discovery offline. Evaluation of learner answers does not validate source claims. |
| Operations | Native start scripts, optional Docker Compose, Windows Python CI and Ubuntu JDK 21 checks already exist. | Run local sync independently of API startup. Keep the service readable during rebuilds. |
| Version review | The original opening of Python concurrency deep dive Q1 described a process-wide GIL unconditionally. The same answer later explained free-threaded builds. | Corrected the opening to identify interpreter build and runtime mode. Review the short answer independently from its caveats. [CPython 3.13 free-threading guide](https://docs.python.org/3.13/howto/free-threading-python.html) |

The bank has architecture and AI material inside language stacks. A topic count cannot establish coverage of agent governance, deployment versions or permission revocation. Measure each against a specific learning objective and an approved answer.

## Requirements and traceability

| Requirement | Current implementation | Acceptance for subsequent milestone |
|---|---|---|
| Discover and resume internal records | app/knowledge/engine.py and CLI sync | Interrupt a page, resume, reproduce membership and preserve the previous active snapshot until completion. |
| Organize the ecosystem | taxonomy.json and registry processor | Editors verify concepts, aliases, dependencies and target version matrix against the source owner. |
| Deduplicate with lineage | SHA-256 revision and exact cluster, per-source membership | Show every contributing source. Human decisions merge or split semantic candidates with an audit event. |
| Publish reviewed content | Revision-specific CLI and Coach reviewer decisions, repository evidence, read-only learner view | Enforce structured validation evidence and source permissions before hosted publication. |
| Serve career paths | Existing tracks, roles, level, objective and reviewed filter API | Learner can select experience, framework and role together, bookmark a canonical question and resume from any role path. |
| Detect coverage gaps | Counts distinct approved clusters per configured concept | Rank target cells by priority, version, role, format, subtopic and experience, with separate stale evidence counts. |
| Reliability | Bound pages, atomic SQLite transactions and repeatable local indexing | Drill retry, disk full, restore and source revocation. Establish measured p95 and capacity at 10k and 100k. |
| Cost and privacy | Deterministic local processor, zero model calls | Deny a request before spend exceeds a tenant budget. Verify denial of each unlicensed use independently. |

## Preview Stack Overflow discovery

From `interview-coach`, run `python -m app.knowledge stackoverflow preview --tag python --day 2025-01-01` to inspect the request parameters offline. An authorized operator can use `collect` with the same arguments and `--manifest PATH`. Each invocation verifies the tag or fetches one page. Its JSON result reports the status and any wait before retrying.

The JSON manifest specifies `scope` as `stackoverflow-question-metadata-for-local-interview-review`, a `tags` array, an ISO `expires` date, `project_reviewer`, `license_review`, `attribution`, and a `written_consent_file` path relative to the manifest. Use `python -m app.knowledge stackoverflow leads --tag python` to inspect stored metadata locally.

## Design documents

- [Architecture, storage, APIs and operations](architecture.md)
- [Taxonomy, content, case studies and expert prompts](content.md)
- [Permissions, validation, rollout and decision records](delivery.md)
