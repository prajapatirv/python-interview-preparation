# Validation, permissions and rollout

## Source policy and discovery contracts

The only running adapter reads the configured internal Coach library for local use. A source appearing in a technology registry does not authorize redistribution. Keep external integrations disabled until the source owner and project owner approve the intended use and architecture. Track source owner, approved URL/repository or dataset release, license evidence, attribution text, allowed operations, retention, deletion path, scope and expiry. Evaluate collection, storage, model processing, semantic indexing and publication independently.

| Candidate adapter | Targeting and pagination | Permission and failure behavior |
|---|---|---|
| Stack Exchange | Local Stack Overflow CLI verifies an allowlisted tag and collects a bounded page for a completed UTC creation date. | Offline preview is available. Collection requires a reviewed manifest and written permission. The adapter persists the cursor and cooldown in a separate local database. |
| Authorized datasets | Manifest release, file hash and record offset | Verify signed/approved manifest, field-level reuse and withdrawal rules before import. |
| GitHub | Explicitly approved repository, pinned commit, allowlisted paths | Check repository license and separately review third-party files and issue content. Use change cursors. |
| Official documentation | Approved product, version and explicitly allowed pages | Record publisher terms and attribution per edition. Discovery may use metadata-only references when full text lacks permission. |
| Internal bank | Configured skill roots, relative paths and existing question IDs | Local adapter carries source path and label. Exclude private notes from hosted publication until individually cleared. |

For a future remote adapter, return (records, next_cursor, exhausted, retry_after) per bounded page. Advance its cursor in the transaction that stores the page. Retry transient errors with capped exponential backoff and jitter, honoring the source minimum delay. Treat authorization failure as a pause, invalid payload as quarantined evidence and a revoked license as withdrawal. Preserve attribution through canonical merges. Index semantic embeddings only for records explicitly authorized for that operation. Match within language, version and objective, propose neighbors with evidence and require review for cross-source merges.

## Validation and security

Use code and reference evidence attached to a specific digest. Java samples require a pinned JDK, compilation and behavioral assertions. Python samples require pinned dependencies and a regression fixture. SQL samples require a disposable engine matching the dialect and a checked result or invariant. Validate reference targets, edition, claim and date. A successful HTTP fetch cannot establish correctness. Architecture review checks invariants, failure recovery, tenant boundaries, operational observability and quantified workload assumptions.

Trusted repository examples already have CI runners. For submitted snippets design a separate sandbox worker with immutable images, read-only inputs, temporary storage, no network or credentials, dropped privileges and process, CPU, memory, output and elapsed-time limits. Launch it outside the API host trust boundary. Keep submitted code execution disabled until isolation tests pass. The first milestone only stores and presents text.

Suggested quality rubric scores correctness, evidence, clarity, practical relevance and limitations at 0–2 each. A blocking error in correctness or permissions prevents publication at any score. Revalidate on source digest, supported runtime or permission changes and when evidence expires. The local gate records a human decision and evidence text. Hosted operation requires enforced evidence types, authenticated actor, expiration, structured scores and an auditable retraction path.

## Delivery backlog and acceptance

| Phase | Deliverable and exit test |
|---|---|
| Foundation | Real-source inventory, taxonomy, offline transactional sync, immutable review, gaps and read-only browsing. Validate interrupted import, duplicate/replayed page, edited/deleted source and zero implicit approvals. |
| Coverage and pilot | Curate roughly 1,000 distinct validated questions. Prioritize uncovered P0 cells and cases with strong internal evidence. Require ownership, role/type/version, approval and references for every pilot item. Review misclassifications on a stratified sample. |
| Authorized discovery | Sign off each source manifest and ADR, verify tags, simulate quota exhaustion and expired permissions, then approve a bounded collection trial. Add historical and incremental jobs, leases, pause/resume and audit dashboard. |
| Expert processing | Add provider-independent draft/evidence contracts, deterministic mocks, versioned prompts, cached responses and a per-source/model budget. Test malformed output, unsupported claims and provider outage. |
| MVP | 10,000 approved clusters. Add role/experience paths, saved filters, bookmarks, related questions and cross-stack comparisons tied to canonical IDs. Validate accessibility, admin role boundaries and backup restoration. |
| Production scale | Stage a 100,000-record load test. Measure search p95, ingestion throughput, snapshot growth, queue lag, reviewer throughput and cost per approved question. Promote only after SLO and budget review. |

Proposed schedules are six-hour discovery, daily source-answer updates, framework and AI release checks, weekly stale-answer review and missing-cell planning, and monthly full coverage audit. Monitor job age, committed checkpoint, rejected records, quota remaining, cost and overdue validations. Charge AI usage by actual tokens and enforce reservation before dispatch. Batch embeddings and reuse by content/model digest within an authorized scope.

## Architecture decisions

| Decision | Reason and consequence | Revisit when |
|---|---|---|
| ADR 1. Reuse the existing parser and learner IDs | The bank already resolves guides, topic overrides and paired answers. Stable IDs preserve progress. Title or path edits may still change unpinned IDs. | New source formats need their own adapter or stable upstream keys. |
| ADR 2. Use local SQLite and immutable revisions | Offline deployments need no new service. Approval cannot silently carry across edits. Changed snapshots retain membership rows. | Multi-writer deployment or measured query/storage pressure exceeds the pilot budget. |
| ADR 3. Match exact content conservatively | Same-title cards may differ by stack, answer or versions. Preserve aliases and all original answers. | Licensed semantic matching has precision/recall evidence and a human split/merge workflow. |
| ADR 4. Keep discovery offline and publication explicit | Model-generated prose and community material require evidence. Operator review is practical on one trusted workstation. | Source approval, shared authentication, isolated validation and budget controls pass acceptance. |
