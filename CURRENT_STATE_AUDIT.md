# Interview Labs current state and quality coverage

## Whole-bank Claude search and owner approval, 20 December 2026

The local registry synchronized 3,905 cards in snapshot `cbb977abc8f9c516c565d5ce9acf1189aa72bc27f5cf10ae7e919708de1c68f5`. The owner accepted all pending questions for study. The registry added 2,783 decisions to the 1,122 previously accepted revisions. Its published view now contains all 3,905 active revisions. These counts record owner acceptance of this snapshot.

The GenAI path has 146 cards across eight stages. A live whole-bank Ask request from the AWS view produced the Claude search terms “retrieval evidence for generated answer library”. The response linked the Python Coach grounding card, the Java tenant permissions card and AWS Bedrock card `aws-24-03`. All three original IDs resolved. Headless Chrome rendered the new path and collection selector. The Coach suite passed 122 tests and skipped four hosted integration cases. Ruff and the content link checker passed.

## Store integration and offline feedback, 20 December 2026

All four previously skipped Supabase store contract tests passed locally against PostgreSQL 16 and the official PostgREST 16.8 Windows binary. The temporary database loaded the repository schema with local Supabase-compatible roles and claim helpers. A loopback proxy supplied the `/rest/v1` path. The tests covered attempt order, owner-scoped writes, user filtering and submission review. Calling the budget function through the adapter returned true for the first reservation and false for a second reservation at the daily limit of one. Hosted Supabase Auth, gateway configuration and deployment remain unverified.

The offline checker now awards a factual match only for an exact checkpoint statement on the selected card. Shared terminology can point learners to a reference. The numeric score still measures wording and structure, and paraphrases can remain unverified. The zip and ChainMap cards together exposed six checkpoints through the real loader. All six matched, and the two known incorrect assertions remained unverified. CPython confirmed both worked examples. Saved assessments retain their original scores and checker version.

The local reviewed-bank snapshot is `37a8336b1ccdf9e6f2c16268afe812e46f8a8f45211189cd065c210ea52eb27f`, with 1,122 published revisions after refreshing the two Python cards. The Coach suite passed 119 tests with the hosted fixture unset. The four store integration cases passed separately on the disposable local service.

### Dropped connections at commit

A client submitted a 10-unit credit with event ID E7 against a fresh PostgreSQL 16.7 account at 70. A local TCP relay interrupted the connection in two separate runs. In each run the client’s commit raised a connection error. A second connection observed the writer before replay, then a fresh transaction submitted E7 with the same payload.

| Interruption | Balance and receipts observed before replay | Result of replay |
|---|---|---|
| Relay received the commit request and closed before forwarding it | 70, zero receipts | Claimed E7, applied the credit and stored 80 |
| Server committed and the relay closed before delivering its reply | 80, one receipt | Read the existing result of 80 |

Both runs ended with one receipt and a balance of 80. This exercises the connection-loss case in [SQL foundations Q14](java/java-interview-prep/interview-scenarios/29_sql_foundations.md).

## Current release checks, 19 December 2026

The local Coach loads **3,900 cards** across Java (2,901), Python (729) and AWS (270). The owner accepted the pending material for use and waived further review. The local reviewed-bank registry records 1,122 owner decisions against the active content digests: 469 Java foundation or changed-answer revisions, 383 Python deep dives and 270 AWS cards. The registry snapshot is `2be14db163f6fc5020eb65398419d6fc6faea330b367fbf0d177c38e5dd9ecc3`. The historical Answer Map still identifies 52 revisions changed since its original reader decisions.

| Area | Observed result |
|---|---|
| Python foundations | Added 347 card-specific explanations. All 729 cards returned their own foundation through offline Basics. Compared the edited chapters with Git HEAD for labels, titles, IDs, tags, levels, roles, objectives and link targets. |
| AWS source checks | Completed the remaining 165 imported cards, adding a dated official service reference and a practical exercise to each. All 240 imported cards and all 30 supplements have references. The 15 PAL variants retain their original source IDs. No live AWS resources were created. |
| SQL replay | In PostgreSQL 16, replayed event E7 after each possible outcome of the first transaction: commit and rollback. Starting at 70, both runs finished at 80 with one stored receipt for 80. The exercise selected the two database outcomes explicitly. Network fault injection remains untested. |
| Live checker | On the existing Kafka set, all 9 planted claims matched, error recall was 1.0 and false-alarm rate was 0. On the new Python holdout, verified all six labels with CPython. The live run found all three incorrect claims, matched four of six claim strings overall and raised zero false alarms. Two correct claims had no substring match. Both runs used the same prompt version `155e43d6`. |
| Offline scoring | Compared three correct explanations with plausible incorrect versions. Totals out of 25 were 7/6 for tuple hashing, 8/8 for zip and 9/9 for ChainMap. Word- and length-based scores tied two pairs. Independent learner ratings have not been collected. |
| Access and request budgets | Hosted streaming requires a signed-in user. Saving and reloading require a reviewer. The daily live-request budget defaults to 100 per user in hosted mode and is configurable. PostgreSQL 16 accepted three of eight concurrent reservations against a limit of three, denied direct learner invocation and reset usage on the next UTC day. |
| Local release | Ruff, 65 Python examples, 61 Java examples and JavaPrepLive compilation passed. JDK 23 ran the Java examples and compiled JavaPrepLive with `--release 21`. The content checker passed 297 index links and 36 cross-stack pairs. Both SQLite databases restored with matching row counts and passed integrity checks. Source withdrawal and stale revision visibility are covered by the Coach suite. |
| Local read load | With eight concurrent clients issuing 80 alternating search and card reads, cold p95 was 6,299 ms before serializing index construction and 1,318 ms afterward. Warm p95 was 45 ms. These are single-machine observations. |

The local test suites passed 242 tests (118 Coach, 15 shared prepkit, 36 Python runner and 73 preparation tests). The offline HTTP smoke driver passed status, round, card lookup, search and comparison. Headless Chrome rendered the S3 recovery card at 390 px and 1,280 px. A simulated provider timeout saved the fallback assessment and a subsequent over-budget request received HTTP 429.

The configured test environment lacks a disposable hosted Supabase project. Four live store contract cases therefore skipped. The hosted schema and deployment have not been exercised end to end.

## Historical baseline

Measured on 8 December 2026 against the working tree based on `6d82b68`. Counts below use the cards that Interview Coach actually loads from Markdown. The [master plan](MASTER_PLAN.md) gives the delivery sequence and acceptance criteria.

## Learner-visible inventory

| Measure | Java | Python |
|---|---:|---:|
| Topics | 19 | 10 |
| Cards | 2,386 | 729 |
| Scenario / deep dive / crib / guide / index | 989 / 680 / 473 / 244 / 0 | 1 / 383 / 0 / 0 / 345 |
| Cards with a populated concepts section after foundation merging | 2,386 | 369 |
| Distinct titles counted by the concept coverage metric | 1,927 | 369 |
| Short crib, guide or index cards without a matching concept title | 0 | 0 |
| Cards with an explicit objective / role list | 193 / 78 | 54 / 54 |
| Groups sharing a trimmed, case-folded title within the stack | 443 | 21 |
| Question-bearing files flagged as unwired by the loader | 0 | 0 |

All 3,115 public IDs were unique. The repeated-title counts identify editorial candidates. Several cards can share a title while testing different decisions. Foundation merging also gives some source cards the same curated sections. Preserve source IDs, learner progress and distinct objectives during any consolidation.

The short-answer metric uses fewer than 60 whitespace-separated words and covers only crib, guide and index formats. It cannot establish full coverage of deep dives, correctness, or reading level. The initial Python baseline had one concept title and 338 gaps. Two core batches reduced that to 321. The first scaling batch brought it to 312. The final index pass added foundations to those 312 cards and the seven remaining longer answers. All 345 Python index entries now contain both a quick answer and a worked foundation. Every index ID and example link matched the committed baseline.

## Review evidence

The previous structural pass covered 368 technical foundation cards and 57 leadership cards. The repository's Answer Map review ledger lists 255 Java cards and zero Python cards. The ledger now flags 46 edited Java answer bodies. The two revisions below received a documentation check on 8 December. Independent human review of the revised text remains open.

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
| GenAI | Java and Python topic packs include RAG, agents and architecture. Only Java and Python have stack definitions. | The GenAI path now maps 131 original cards across seven objectives. Include new cards in the inventory during editorial review. |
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

Before the Java and GenAI pass, a dedicated foundation was absent on 739 Java cards and 383 Python cards outside the index. Many already have detailed answers. Review those answers for suitable authored introductions before adding content. Independent technical approval, candidate-specific leadership outcomes and the later product phases remain open.

## Java and GenAI completion on 8 December 2026

All 2,386 Java cards have a populated offline concept section. The 739 newly covered cards reuse explanatory material from the original answers, with new prose for code-first answers, comparison tables and behavioral prompts. The 425 previously drafted foundation cards still need independent factual sign-off. Start with the entries flagged by `python interview-coach/scripts/review_status.py --changed`, record reviewer decisions against the current revision, then continue through the foundation set. A changed body may reflect editorial restructuring.

The Coach's **GenAI path** opens from either stack. Its [question inventory](interview-coach/app/services/genai_path.json) maps 99 Java and 32 Python card IDs. It includes the 109 cards in the two named topic packs and 22 related cards elsewhere. The counts refer to original cards, including related interview variants. Each entry resolves to its original source, language, ID and offline explanation. The 23 new Python introductions bring total Python concept coverage to 369 of 729. The other 360 Python cards fall outside this path.

| Learning objective | Cards |
|---|---:|
| Model and prompt fundamentals | 15 |
| Retrieval and grounding | 27 |
| Tools, agents and memory | 28 |
| Evaluation and observability | 15 |
| Permissions and data handling | 11 |
| Latency, cost and serving | 15 |
| Architecture and delivery | 20 |

For hands-on practice, trace a similarity calculation in the [Java vector search and sampling example](java/java-interview-prep/examples/21_coding_interview/09_vector_search_and_llm_sampling_from_scratch.java), follow a retrieved passage through the [Python RAG example](python/python-interview-prep/10_genai_llm_patterns/02_rag_pipeline_concept.py), then inspect when the [semantic cache](python/python-interview-prep/10_genai_llm_patterns/03_semantic_caching_concept.py) reuses an answer.

The original IDs, source labels and topic assignments matched the previous release for all 3,115 cards. A local browser rendered all 131 GenAI bookmarks, and their HTTP question endpoints returned the original source and a populated concepts section.

Local release checks passed for all 61 Java examples, JavaPrepLive compilation targeting Java 21, all 65 Python examples, Ruff, 297 index line links and 36 cross-language pairs. Across the four test suites, 230 tests passed and four live Supabase cases were skipped without credentials.

## Question discovery and readability

**Find questions** searches the 3,115-card library by title, keywords, common acronym expansions or public ID. Results can be limited to Java, Python or the 131-card GenAI path. Search URLs retain query, scope and page. Each result opens the original card, where readers can return to the results or navigate to its topic.

Cards offer expandable definitions for 22 common Java and GenAI terms. Six source answers now begin with worked examples covering immutability, functional interfaces, equality and hash codes, vector search, document permissions and token sampling. Quick revision falls back to a stored explanation when the card lacks a spoken summary.

Browser verification covered a GenAI-scoped search, opening a result, returning to the same results, loading a direct card bookmark, glossary definitions and keyboard activation. Independent factual review and testing with first-time learners remain open.

## Offline mock interviews

The experience plan's focus-topic button starts a mock setup with local answer comparison selected. Each submission resolves the original question ID and compares response excerpts with up to five passages from its authored answer. The feedback shows the reference and the learner's wording. Revision and model-answer reveal work inside the round. Local comparisons have their own summary and leave the five-dimension score history untouched.

A Chrome walkthrough verified topic preselection, submit, revise, reveal, skip and finish. The unrelated response in that round matched zero of five reference points. API tests exercise relevant and unrelated answers, glossary expansion, missing questions and code-only references. The comparison measures wording overlap. Factual correctness and equivalent paraphrases still require judgment. See the [mock interview guide](interview-coach/README.md#practice-a-mock-interview-without-an-ai-key).

The offline matcher now separates similar wording, missing evidence and claims that need a meaning check. The first two curated checkpoint sets cover Java equality/hash codes and permission-aware GenAI retrieval. Other cards keep their passage-based fallback. In the Java browser regression, reversing the equality rule raised a review flag. Replacing it with a supported paraphrase gained exactly one checkpoint and left the collision rule open. These cases establish specific behavior. A broader quality benchmark still needs independently labeled candidate answers.

## AWS edition

The Coach now loads 3,385 canonical cards across Java, Python and AWS. The AWS edition maps 255 source entries to 240 cards, including 15 PAL variants. The GenAI path includes all ten AWS Bedrock cards and now has 141 entries. See the [AWS import and assessment report](AWS/README.md) for source provenance, checks, coverage gaps and outstanding review.

The AWS bank now includes 30 original CloudFormation, CDK and SageMaker AI questions in addition to the 240 imported topic cards. All ten SQS cards have official documentation check notes. Independent reviewer approval remains open.

All ten imported Lambda cards now have official references and practical checks. Together with earlier work, 26 of 240 imported AWS cards have individual documentation checks; 214 remain.

The SNS service review brings the count to 36 of 240 imported cards with individual documentation checks. All ten SNS cards retain their source IDs and now include practical checks. Independent technical approval remains pending.

On 10 December 2026, all ten EventBridge and Step Functions cards received individual documentation checks and worked interview exercises. This brings the total to 46 of 240 imported cards, with 194 still awaiting source checks. The exercises cover event selection, replay, local-time scheduling, workflow execution and failure handling. Independent technical approval remains pending.

On 14 December 2026, nine EC2 and Auto Scaling cards received documentation checks and worked interview exercises. The legacy purchasing card already had a source check. All ten cards in topic 05 now have references, bringing the imported total to 55 of 240, with 185 outstanding. Independent technical approval remains pending.

On 14 December 2026, all ten Elastic Load Balancing cards received documentation checks and worked interview exercises. Cases include an unhealthy canary target group, an in-flight request during shutdown and a blocked health check port. The imported total is 65 of 240, with 175 outstanding. Independent technical approval remains pending.

## First batch under the approved Java, Coach, Python and AWS priorities

On 14 December 2026, the Java Kafka consumer chapter gained corrections on auto-commit, synchronous commit failure, offset reset and database deduplication. The SQS and Kafka replay cases now link to each other. The 425 Java foundation drafts still await independent factual approval.

The offline Coach comparison matched the Kafka restart checkpoint, flagged a negated claim and left unrelated wording unmatched in three local cases. Headless Chrome verified topic selection state, focus on the comparison heading and focus returning to the answer field on revision. A local SQLite backup restored a saved attempt and pending submission with their original contents and passed its integrity check. Independently graded candidate answers, learner sessions and hosted validation remain open.

All 13 Python generator and iterator cards now have offline foundations. The library loaded 382 of 729 Python cards with concept sections, leaving 347. The chapter's runnable companion completed locally.

All ten Amazon VPC cards gained official sources and worked routing exercises. The imported AWS count is 75 of 240 checked, leaving 165. Amazon S3 is the next AWS topic.

## Kafka foundation review, 14 December 2026

The baseline was `main@7c98c27fc156eb6aba10518b2c51721a2c0df9e1` with no tracked edits. The supplied improvement plan and AWS DOCX were untracked inputs. The historical review ledger listed 255 Java cards and flagged 46 changed answers, including the replication foundation. This batch covers eight related cards from the 425 foundation drafts. Each has a practical check, a dated primary reference and a pending independent review.

| Card in [Kafka foundations](java/java-interview-prep/interview-scenarios/22_kafka_foundations.md) | Stable ID | Registry digest prefix | Claim or failure case checked |
|---|---|---|---|
| Q4, line 168 | `3b851260973d` | `6467d387a1e6` | Keyed routing depends on stable key bytes, partitioning and partition count. Worker completion can reorder effects. |
| Q5, line 224 | `9b64d684d027` | `5af1183dc831` | Commit order determines the replay window. Producer durability and consumer replay are separate decisions. |
| Q6, line 282 | `5bcf6dee1363` | `45fc595935e3` | A lost acknowledgment can leave a send outcome uncertain. Application-level resends can duplicate work. |
| Q7, line 345 | `c0344de889ec` | `e0938410fa7d` | After workers finish 40 and 42, committing 41 preserves the unfinished record. Committing 43 skips it. |
| Q8, line 407 | `157dc43eb0f8` | `fa6a3e3718de` | Classic eager and cooperative assignment have different pause behavior. Static members can retain ownership during short restarts. |
| Q10, line 523 | `8dd0a14b3156` | `320ae51b7d20` | A unique marker and credit share one transaction. External sends require their own duplicate handling. |
| Q13, line 693 | `ab7baf0a8719` | `14eadd712735` | With minimum ISR two, losing an in-sync broker has different outcomes starting from three or two in-sync replicas. |
| Q17, line 911 | `6579667bfef9` | `1890358a5985` | An abort leaves consumed offsets uncommitted and its output hidden from committed readers. External calls can repeat. |

**Evidence.** The four [Java Kafka simulations](java/java-interview-prep/examples/12_kafka) and JavaPrepLive compiled with OpenJDK 26.0.1 using `javac --release 21`. All four simulations exited 0. The ordering model remapped 1,500 of 2,000 keys on a six-to-eight partition change. The twelve-record crash model lost three records with early commit, replayed two with late commit, and produced twelve distinct effects with deduplication. The capacity model now prints both ISR outcomes. A temporary SQLite experiment rolled back a credit before commit, raced two workers with the same ID, then replayed after commit. The final credit was 10, applied once. Kafka broker failover, Streams transactions, Spring listeners and PostgreSQL concurrency were documentation checks only.

**Registry and identity.** The local knowledge registry synchronized 3,385 cards. Its active snapshot was `b4da5cfeef98b73d70268d5fdbfc84106bc90659eea6b217218fa5b02e5bcfff`. All eight cards resolved their own offline Basics explanation and retained their answer and spoken sections. The SHA-256 of the sorted (ID, topic, source) tuples was `3bf8c2e0945ab59b6bf09053fb5791de3378cbd31dcc4343e9fb6633d04d4ac1` before and after. The historical ledger now flags 48 changed answers and exits 1 as designed. All eight new digests await human review. Revert the batch commit and resync the registry to restore the earlier active revisions.

| Plan item | Observed state and next action |
|---|---|
| Existing library and study paths | The loader returned 2,386 Java, 729 Python and 270 AWS cards. Java has 193 explicit objectives and 78 role-tagged cards, Python has 54 of each, and AWS has zero of each. Exact case-folded titles have 443 repeated groups in Java and 21 in Python. The maintained roadmap now reflects the 141-entry GenAI path. |
| Coach evaluation | The offline comparison and curated Kafka checkpoints are implemented. The legacy scorer still uses wording and length cues. Independent labels and held-out assessment results remain outstanding. See [score_answer](interview-coach/app/services/ai.py#L198). |
| Hosted authorization and budgets | Static inspection found reviewer checks on evaluation, a configuration switch on saving, and no explicit user dependency on the AI, save or reload handler signatures. The app factory registers both routers. Deployment exposure and upstream controls remain unverified. Verify hosted identity and per-user budget enforcement before hosted release. See [AI handler](interview-coach/app/api/routes.py#L138), [write routes](interview-coach/app/api/routes.py#L327) and [app factory](interview-coach/app/main.py). |
| Remaining content queues | Python has 382 of 729 dedicated foundations. The AWS queue has 165 imported source checks outstanding. The next Java batch should trace transaction boundaries and proxy calls in the Spring foundations and compare them with the changed-review queue. |

**Local checks.** CPython 3.14.0 on Windows ran the four CI pytest suites: shared prepkit 15 passed, Coach 114 passed and four live Supabase tests skipped without dedicated credentials, Python runner 36 passed, preparation examples suite 73 passed. Each suite exited 0. An initial invocation of a nonexistent preparation-suite tests directory returned 1; collection from its CI working directory passed. Ruff, the 65 Python example runs, 297 index links and 36 cross-language pairs passed. The final scoped real-bank run passed 21 tests.

The full serial Java example check, `bash java/java-interview-prep/verify_examples.sh`, passed 61 of 61 on OpenJDK 26.0.1 (exit 0). The older parallel-run failure remains unexplained. Reproduction entry points are `python interview-coach/scripts/review_status.py --changed`, `ruff check .`, `python scripts/verify_examples.py`, `python scripts/check_content.py` and `python -m pytest` from each CI suite directory.

## Spring foundation review, 15 December 2026

Starting from `76aef4f`, eight [Spring foundation cards](java/java-interview-prep/interview-scenarios/21_spring_boot_foundations.md) received source checks and practical exercises. The references cover Spring Framework bean and transaction behavior and Jakarta Persistence 3.2. Each card retains its public ID and records its pending independent review.

| Card | Stable ID | Registry digest prefix | Learner check |
|---|---|---|---|
| Q2 Bean scopes | `539bad6512af` | `ad60b666ec6c` | Compare two singleton definitions of the same class. |
| Q4 Bean registration | `1990fb06b09a` | `4c880b92d889` | Predict a direct factory call with configuration proxying disabled. |
| Q6 Bean lifecycle | `1f08f29c3a90` | `9f11e8c12e0f` | Place constructor injection and initialization callbacks in order. |
| Q7 AOP proxies | `696d704ef4b8` | `4fe72bcaa14d` | Trace an external interface call and an internal call to the same final implementation method. |
| Q23 Entity states | `4e979f85cabb` | `59fffde33e30` | Identify which object a persistence context tracks after merge. |
| Q26 Declarative transactions | `7338dc63a66d` | `06d19c0f9ffb` | Compare checked and unchecked exceptions at the proxy boundary. |
| Q27 Propagation | `0ac5a26153d2` | `3a76d694afaf` | Predict outer commit after a rollback-only marker or savepoint rollback. |
| Q44 Service boundaries | `9995b521214e` | `5a15d406fc66` | Follow two repository writes through shared and independent transactions. |

The core IoC and AOP examples compiled with OpenJDK 26.0.1 using `javac --release 21` and both ran successfully. The [JDK proxy simulation](java/java-interview-prep/examples/06_spring_core/02_aop_proxy_and_self_invocation.java) logged one transaction around a self-call, rollback on IllegalStateException and commit on IOException under its modeled default rules. A separate SQLite savepoint experiment retained only the outer write. Actual Spring transaction-manager and JPA provider behavior was checked against documentation; these executions used local models.

The full Coach suite passed 114 tests with four credential-dependent Supabase skips. All 297 index links and 36 cross-language pairs passed. Registry sync retained all 3,385 ID/topic/source tuples and verified the eight offline Basics explanations. The historical changed-answer count moved from 48 to 49 (ledger exit 1). The next Java batch should cover database concurrency and transaction retries. To roll back, revert this batch commit and resync the registry.

## Database concurrency and transaction retries, 17 December 2026

Three [SQL foundation cards](java/java-interview-prep/interview-scenarios/29_sql_foundations.md) now include worked PostgreSQL 16 exercises. The checks used PostgreSQL 16.7 in a temporary local cluster. Independent factual review remains open for all three.

| Card | Coach ID | Observed result |
|---|---|---|
| Q9 Isolation | `fd9b0acd83a9` | Two serializable sessions each counted two on-call doctors and updated different rows. One commit failed with a serialization error. A fresh transaction counted one remaining doctor, changing the decision on retry. |
| Q10 Lock waits and deadlocks | `94e9cc8d27a9` | At Read Committed the second conditional stock decrement waited, then returned zero rows after the first committed. In a separate run, acquiring two rows in opposite order produced a deadlock and one surviving transaction. |
| Q14 Optimistic updates and duplicate events | `64c72602c12e` | A stale version matched zero rows. Applying the same 10-unit event twice through a unique event claim updated the account once, taking the balance from 70 to 80 and the version from 1 to 2. |

The PostgreSQL isolation tester scheduled the two-session cases. The version and event replay checks ran through psql. The Coach loader resolved all three IDs with concepts, answers and spoken sections. The full Coach test suite passed with four skips. The content checker passed all 297 index links and 36 cross-language pairs. The historical ledger reported 52 changed answers across the repository (exit 1). The next review can follow a connection loss during commit, when the caller must resolve the original operation's outcome before replaying it.
