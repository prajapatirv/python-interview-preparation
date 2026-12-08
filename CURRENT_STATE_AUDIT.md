# Interview Labs current state and quality coverage

Measured on 8 December 2026 against the working tree based on `294b299`. Counts below use the cards that Interview Coach actually loads from Markdown. The [master plan](MASTER_PLAN.md) gives the delivery sequence and acceptance criteria.

## Learner-visible inventory

| Measure | Java | Python |
|---|---:|---:|
| Topics | 19 | 10 |
| Cards | 2,386 | 729 |
| Scenario / deep dive / crib / guide / index | 989 / 680 / 473 / 244 / 0 | 1 / 383 / 0 / 0 / 345 |
| Cards with a populated concepts section after foundation merging | 1,647 | 346 |
| Distinct titles counted by the concept coverage metric | 1,203 | 346 |
| Short crib, guide or index cards without a matching concept title | 0 | 0 |
| Cards with an explicit objective / role list | 193 / 78 | 54 / 54 |
| Groups sharing a trimmed, case-folded title within the stack | 443 | 21 |
| Question-bearing files flagged as unwired by the loader | 0 | 0 |

All 3,115 public IDs were unique. The repeated-title counts identify editorial candidates. Several cards can share a title while testing different decisions. Foundation merging also gives some source cards the same curated sections. Preserve source IDs, learner progress and distinct objectives during any consolidation.

The short-answer metric uses fewer than 60 whitespace-separated words and covers only crib, guide and index formats. It cannot establish full coverage of deep dives, correctness, or reading level. The initial Python baseline had one concept title and 338 gaps. Two core batches reduced that to 321. The first scaling batch brought it to 312. The final index pass added foundations to those 312 cards and the seven remaining longer answers. All 345 Python index entries now contain both a quick answer and a worked foundation. Every index ID and example link matched the committed baseline.

## Review evidence

The previous structural pass covered 368 technical foundation cards and 57 leadership cards. The repository's Answer Map review ledger lists 255 Java cards and zero Python cards. Two recorded Java answers differ from their reviewed text. Both revisions received a documentation check on 8 December. Independent human review of the revised text remains open.

| Public ID | Review question |
|---|---|
| `ab7baf0a8719` | Kafka replication and minimum in-sync replicas. Aligned the short and full answers on leader membership, the starting ISR and acknowledgment during failover. Checked against Kafka 4.0 topic configuration. |
| `6363b20d2a3f` | Database transaction deadlock. Corrected the short and full answers on PostgreSQL transaction abort versus Oracle statement rollback. The retry now starts from an explicit business-transaction boundary. |

Ledger membership, successful example execution and factual approval are separate measurements. The knowledge registry records reviewer decisions against a content digest. The pilot also records source checks performed by AI. A global count of current human-approved revisions was not established. The candidate still owns the personal actions and results in leadership answers. [Pilot evidence](java/InterviewTopic/Pilot_Review_Batch.md)

## Implementation and gaps

| Area | Verified implementation | Remaining work or dependency |
|---|---|---|
| Identity and storage | Markdown parser, pinned IDs, derived IDs and SQLite revision records. The library merges foundations by normalized title. | Add explicit concept relationships for ambiguous titles. Test migrations against saved progress before changing identifiers. |
| Offline learning | Stored answers, merged foundations, linked Python examples and section-based learning levels. | Fill missing sections by priority. Check explanations with learners at the intended level. |
| AI integration | Offline and Claude streaming share a Coach entry point. Claude configuration includes a response token limit, prompt caching and fallback behavior. | Validate another live provider, enforce per-user budgets and verify spend accounting under retries. |
| Discovery | Internal sync, exact-content matching, gap planning, a review queue and permission-gated Stack Overflow metadata collection. | Scheduled external discovery, semantic deduplication and withdrawal drills need separate acceptance evidence. |
| GenAI | Java and Python topic packs include RAG, agents and architecture. Only Java and Python have stack definitions. | Map shared objectives before introducing dedicated GenAI navigation. |
| Learner experience | Search, topic navigation, quick revision, practice, mock interviews, confidence tracking and a progress view exist. | Verify mobile and keyboard workflows, cross-role paths, bookmarks and personal notes end to end. |
| Release readiness | CI separates Python checks from Java examples and compilation. The Coach supports local and hosted stores. | Live Supabase integration, AI spend, production load, restore procedures and independent factual approval require dedicated verification. |

## Verification and reproduction

Load `Library.load()` from `app.services.library` in the `interview-coach` directory, then use `coverage()["stacks"]` for source counts and shallow gaps. Count nonempty `bank.section(q, "concepts")` across `lib.questions(stack_id)` for learner-visible cards. For review evidence, run `python scripts/review_status.py --changed` there. Its nonzero exit signals changed reviewed answers.

| Local check | Result |
|---|---|
| Interview Coach | 104 passed. Four live Supabase tests skipped because dedicated test credentials were unavailable. |
| Shared prepkit / pyprep-live / Python interview exercises | 15 / 36 / 73 passed |
| Example runners | All 65 Python examples passed. Java returned 60 passes and one failure during concurrent verification. The affected Java 11 examples directory then passed all three examples on rerun, including the HTTP client. All 61 Java examples have a passing local run. Java used OpenJDK 26.0.1; JavaPrepLive compiled with `--release 21`. CI targets JDK 21. |
| Content checks | 297 index line links and 36 Java/Python pairs passed. The link check covers the index, not every external citation. |
| Lint | Repository Ruff check passed. |

## Changes following the audit

- Offline **Go deeper** now shows the selected card's stored concepts, implementation, trade-offs, answered follow-ups, scenario or spoken answer at the corresponding level. A missing level is identified explicitly. **Explain from basics** uses the selected foundation or shows the stored answer and linked code. Regression tests exercise both paths.
- Java foundations Q16 now tests a retention hypothesis against traffic and cache warm-up, labels incident figures as illustrative, and gives a runnable comparison and HotSpot native-memory diagnostic commands. The diagnostic guidance was checked against the [JDK 21 troubleshooting guide](https://docs.oracle.com/en/java/javase/21/troubleshoot/troubleshooting-guide.pdf).
- Eight existing Python index cards now include a worked foundation alongside the short answer and linked executable code. They cover tuple keys, shared defaults, dictionary insertion order, counting, grouping, queues, cache eviction and layered settings. The real loader preserved all 345 index titles and example links, and the eight enriched cards retained their derived IDs. [Python index](python/python-interview-prep/QUESTION_INDEX.md)
- The second Python batch adds nine explanations covering ordered deduplication, comprehensions, generator memory use, closure binding, exception handling and decorators. All 17 enriched index cards expose concepts and executable excerpts in the offline Coach. All 345 original index IDs and links were checked against the committed baseline.
- Nine scaling cards gained worked explanations on cache invalidation and stampedes, bounded queues, visibility timeouts, jitter, circuit breakers, rate limiting, health probes and graceful shutdown. The loader retained all 345 index IDs and example links. All nine cards returned their own explanation and exposed a linked code excerpt offline.

## Final index pass and remaining scope

The last pass added 319 distinct foundations and revised 26 quick answers, including queue sizing, Kafka offset handling, CPU-bound threading, Airflow scheduling and Terraform state locking. A real-bank regression test requires both a quick answer and a concepts section for each index card, plus a code excerpt where the answer links to a recognized example.

The Coach now exposes 94 existing Java guide introductions headed **Simple answer** as foundations when a fuller matched scenario is unavailable. The learner can still read the original answer and subsequent sections. Offline Basics and Explain returned content for all 3,115 cards. This check exercises selection and rendering inputs; it does not establish that every technical claim is correct.

A dedicated foundation is still absent on 739 Java cards and 383 Python cards outside the index. Many already have detailed answers. Review those answers for suitable authored introductions before adding content. Independent technical approval, candidate-specific leadership outcomes and the later product phases remain open.
