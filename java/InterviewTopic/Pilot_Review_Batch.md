# Pilot review batch — ten source children

Reviewed 2026-12-01 against the gap matrix in [the master architecture](INTERVIEW_PREPARATION_MASTER_ARCHITECTURE.md). The reviewer was Claude reading each answer against the stated source or a runnable program. **That is an AI review, not an independent human sign-off**, so no child is marked `verified`. The status values are:

- `pilot-tested`: a runnable program asserts the variant, including the inputs that break naive answers.
- `pilot-reviewed`: the answer was checked against the cited documentation and its follow-up answers the child; no program applies.

| Source child | Answer anchor (file, label) | Answered follow-up | Evidence | Decision and change made |
|---|---|---|---|---|
| PDF-001.1 Two Sum | `deep_dive/26`, Q1 | Original indices after sorting; index versus value combinations | [11_product_deck_pilot_nsum_and_lfu.java](../java-interview-prep/examples/21_coding_interview/11_product_deck_pilot_nsum_and_lfu.java): single element, `[3,3]`, int overflow | **pilot-tested.** Answer was correct; evidence link added |
| PDF-001.2 3Sum | `deep_dive/26`, Q1 | Four zeros: four index triples, one value triple | Same program: classic input, duplicates, overflow-prone ints | **pilot-tested.** Card promised 3Sum/4Sum with only Two Sum code; the program now asserts both |
| PDF-020.2 LFU | `deep_dive/26`, Q20 | Why a doubly linked list; concurrent updates | Same program: eviction order, frequency tie, overwrite-as-use, capacity zero | **pilot-tested.** Added the O(1) three-structure design; LFU was previously prose only |
| PDF-052.2 Second-highest salary | `deep_dive/27`, Q52 | Database-backed directory | [07_streams_sde2_employee_drills.java](../java-interview-prep/examples/21_coding_interview/07_streams_sde2_employee_drills.java) asserts distinct ranking with two people sharing the top salary | **pilot-tested.** No change needed |
| PDF-106.1 synchronized vs volatile | `deep_dive/28`, Q106 | When `tryLock` helps | None; the claim is the Java Memory Model's, and a thread race is non-deterministic | **pilot-reviewed.** Answer correct; a runnable demo would need a deliberate race, see the CPython note in CLAUDE.md |
| PDF-106.2 Monitor vs ReentrantLock | `deep_dive/28`, Q106 | `tryLock` and releasing only acquired locks | As above | **pilot-reviewed.** No change needed |
| PDF-135.1 Transaction proxy and self-invocation | `deep_dive/29`, Q135 | How to prove the boundary works | Spring reference for declarative transactions (linked in the answer) | **pilot-reviewed.** Correct for proxy mode; AspectJ weaving is the stated exception and is not asked |
| PDF-164.3 Transaction and external-effect boundaries | `deep_dive/30`, Q164 | Why idempotence is narrower than a business key | Kafka design documentation (linked in the answer) | **pilot-reviewed.** Correct; no change needed |
| PDF-184.3 SQS long polling | `deep_dive/31`, Q184 | **Missing** | AWS SQS short and long polling documentation | **pilot-reviewed.** Gap fixed: added a long-polling follow-up covering the 20-second maximum, the all-servers query, client timeout and what it does not change |
| PDF-P02.1 Production incident | `deep_dive/31`, P2 | What alternative explanation was ruled out | Candidate-supplied; the card is a rehearsal pattern | **pilot-reviewed.** Added a fill-in structure so the learner states their own incident and evidence |

## What this batch showed about the fields

- Child-level evidence is workable: one program can cover several children of the same card, so evidence should be a many-to-many link, not a column on the child row.
- One miss only a child-level view finds: Q184's long-polling child had no answered follow-up although the card looked complete.
- Review status needs more values than `needs-review` and `verified`; the two used here keep AI review and test evidence visibly separate.
- Role filtering and rubric changes stay deferred until a second batch confirms the fields.

# Batch 2 — fifteen source children

Same method and the same caveat: Claude's review, not an independent sign-off. One program, [12_product_deck_pilot_windows_and_prefix.java](../java-interview-prep/examples/21_coding_interview/12_product_deck_pilot_windows_and_prefix.java), asserts 30 cases, including every worked trace the answers quote.

| Source child | Answer anchor | Evidence | Decision and change made |
|---|---|---|---|
| PDF-002.1 Maximum-sum subarray | `deep_dive/26`, Q2 | Program 12: classic input, all-negative `[-3,-1,-2]` gives -1 | **pilot-tested.** No change to the answer; evidence linked |
| PDF-002.2 Maximum-product subarray | Q2 | Program 12: `[-2,3,-4]` is 24, a zero resets, a single negative | **pilot-tested.** The quoted trace (max 3, min -6, then 24) is correct |
| PDF-002.3 Best single stock trade | Q2 | Program 12: `[7,1,5,3,6]` is 5, falling market is 0 | **pilot-tested** |
| PDF-003.1 Compact zeroes stably | Q3 | Program 12: `[0,4,0,2]` | **pilot-tested** |
| PDF-003.3 Product excluding self | Q3 | Program 12: `[2,0,3]`, `[0,0,3]` | **pilot-tested** |
| PDF-006.1 Count subarrays with target sum | Q6 | Program 12: `[1,-1,1]` gives 3, `[0,0,0]` gives 6 | **pilot-tested** |
| PDF-006.2 Longest subarray with target sum | Q6 | Program 12: negatives, no match | **pilot-tested.** The "keep the earliest index" rule is asserted by `putIfAbsent` |
| PDF-006.3 Maximum fixed-window sum | Q6 | Program 12: width 2, width 4, width beyond n rejected | **pilot-tested** |
| PDF-010.1 Longest substring without repeats | Q10 | Program 12: `abba` is 2, empty, all-equal, supplementary code points | **pilot-tested** |
| PDF-021.1 Maximize water container area | Q21 | Program 12: the 49 trace, `[1,1]` | **pilot-tested** |
| PDF-021.2 Sum trapped rainwater | Q21 | Program 12: `[3,0,2,0,4]` is 7, the 12-bar case is 6, a ramp is 0 | **pilot-tested** |
| PDF-021.3 3Sum triples | Q21 | Program 11 (batch 1) | **pilot-tested** by the batch-1 program |
| PDF-136.1 Choose propagation | `deep_dive/29`, Q136 | Spring transaction documentation on propagation | **pilot-reviewed.** Gap fixed: added the rollback-only trap (`UnexpectedRollbackException`) and what SUPPORTS and NOT_SUPPORTED are for |
| PDF-165.1 Choose retries versus DLQ | `deep_dive/30`, Q165 | Spring Kafka error-handling documentation | **pilot-reviewed.** Gap fixed: named the concrete mechanism (`DefaultErrorHandler`, back-off, `DeadLetterPublishingRecoverer`, non-retryable exceptions) |
| PDF-165.3 Commit offsets safely | Q165 | Kafka consumer semantics | **pilot-reviewed.** Gap fixed: the committed offset is the next offset to read, and one offset per partition is why record 11 must be parked before 13 is committed |

## What batch 2 showed

- Every DSA answer's quoted arithmetic was right. The program found no wrong claim, so the value of these children is the regression guard, not a correction.
- The two framework answers were correct but incomplete: each lacked the production trap an interviewer asks next. That is a different failure from batch 1, where a promised variant had no implementation.
- Still not covered: PDF-165.2 (poison records, which Q165 answers only through the DLQ paragraph) and PDF-136's NESTED and NEVER, which the PDF does not list.

# Batch 3 — sixteen source children (streams and collections)

Same method and caveat as batches 1 and 2. [13_product_deck_pilot_streams_and_hashmap.java](../java-interview-prep/examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts 31 deterministic cases. Nothing in it depends on thread timing.

| Source children | Answer anchor | Evidence | Decision and change made |
|---|---|---|---|
| PDF-053.1 Highest earner per department with tie policy | `deep_dive/27`, Q53 | Program 13: tie broken both ways, Optional result, absent department, all tied for first | **pilot-tested** |
| PDF-059.1, 059.2 First non-repeating and first repeated | Q59 | Program 13: "swiss" and "abba" under both definitions | **pilot-tested** |
| PDF-063.1, 063.2 Collect to a map, resolve duplicates | Q63 | Program 13: revision merge, `LinkedHashMap` fourth argument, subtract (not associative) versus max (associative) | **pilot-tested** |
| PDF-071.1 Duplicate keys in toMap | Q71 | Program 13: `IllegalStateException`, `groupingBy`, null value | **pilot-tested.** The follow-up hinted at null handling without stating it; now explicit: `toMap` throws `NullPointerException` where `HashMap.put` accepts null |
| PDF-073.1, 073.2 Encounter order, unordered semantics | Q73 | Program 13: ordered parallel collect, `forEachOrdered`, `unordered()` returns the same sequence | **pilot-tested** |
| PDF-081.1, 081.2 equals/hashCode contract, mutable keys | Q81 | Program 13: field changed after insertion misses, entry still counted, restored field reachable, 20 colliding keys coexist | **pilot-tested** |
| PDF-074.1, 074.2 Parallel versus sequential, shared-pool hazards | Q74 | Program 13 asserts the safe side only (collector, associative sum) | **pilot-reviewed.** The lost-update failure is timing dependent, so it is explained and not asserted; the same restriction applies to the Q106 children |
| PDF-080.1 to 080.4 HashMap internals | Q80 | None; OpenJDK source constants | **pilot-reviewed.** Gap fixed: gave the actual thresholds (more than 8 nodes, table of at least 64 buckets, otherwise resize) and labelled them implementation, not contract |

## What batch 3 showed

- No wrong claim again; the stream and HashMap answers were accurate. The gaps were a missing stated fact (null in `toMap`) and missing numbers (treeify thresholds).
- Two children sit permanently at `pilot-reviewed`: anything whose failure is a data race. A status above that needs either a deterministic reproduction or an accepted statement that it cannot be tested.
- Running tally across the three batches: 41 of 487 children marked, 0 marked `verified`.

# Batch 4 - twenty-nine source children (core Java language and concurrency tools)

Same method and caveat as the earlier batches. [14_product_deck_pilot_core_java_and_concurrency.java](../java-interview-prep/examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts 55 cases and needs JDK 21 or newer. It ran green six times in a row, because it contains threads. Every concurrency check asserts an outcome that joins, latches or a single-thread pool make deterministic; no check relies on sleeping.

| Source children | Answer anchor | Evidence | Decision and change made |
|---|---|---|---|
| PDF-088.1 var | `deep_dive/28`, Q88 | Program 14: diamond with no target accepts mixed types, explicit argument keeps the type | **pilot-tested** |
| PDF-090.1, 090.2 switch expressions, text blocks | Q90 | Program 14: arrow grouping, yield from a block, indentation stripping, final-newline rule | **pilot-tested.** The follow-up said to assert the final newline; the exact rule is now stated |
| PDF-091.1, 091.2 records, instanceof patterns | Q91 | Program 14: aliased list changes contents and hash code, compact-constructor copy isolates, null elements rejected | **pilot-tested** |
| PDF-093.2, 093.3, 093.4 record patterns, pattern switch, sequenced collections | Q93 | Program 14: exhaustive sealed switch with a guard, `reversed()` is a live view | **pilot-tested** |
| PDF-093.1 virtual threads | Q93 | Existing example `03_virtual_threads_java21.java`; JEP 444 cited in the answer | **pilot-reviewed.** Linked the existing program; its output is timing-based so no new assertions |
| PDF-098.1, 098.2 immutable design, String pool | Q98 | Program 14: `intern()`, copied list still sharing mutable elements | **pilot-tested** |
| PDF-099.1, 099.2 identity versus equality, final/finally | Q99 | Program 14: `==` versus `equals`, final list stays appendable, return in finally replaces an exception | **pilot-tested** |
| PDF-099.3 static members | Q99 | None; class-loader scoping is a JVM rule | **pilot-reviewed** |
| PDF-100.3 try-with-resources | Q100 | Program 14: primary exception, reverse close order, `getSuppressed()` | **pilot-tested** |
| PDF-100.1, 100.2 checked versus unchecked, domain exceptions | Q100 | None; design judgment | **pilot-reviewed** |
| PDF-101.1 shallow versus deep copy | Q101 | Program 14: shared nested objects, independent deep copy, cycle-safe copy | **pilot-tested** |
| PDF-101.2, 101.3 cloning, serialization | Q101 | None | **pilot-reviewed** |
| PDF-108.1 wait and notification | Q108 | Program 14: `IllegalMonitorStateException` without the monitor, while-loop consumer sees every item in order | **pilot-tested** |
| PDF-108.2, 108.3 notify versus notifyAll, sleep versus wait | Q108 | Partly: `wait` releasing the monitor is shown by the producer acquiring it, but sleep keeping a lock is timing-based | **pilot-reviewed.** Gap fixed: stated the exception and that `wait` releases the monitor while `sleep` does not |
| PDF-110.2, 110.3 thenApply versus thenCompose, allOf versus anyOf | Q110 | Program 14: nested versus flattened, `allOf` returns null, `anyOf` fails on an exceptional first completion, `orTimeout` leaves the work running | **pilot-tested.** Gap fixed: `cancel(true)` does not interrupt either (the `mayInterruptIfRunning` flag has no effect) |
| PDF-110.1 Future versus CompletableFuture | Q110 | None | **pilot-reviewed** |
| PDF-112.1 latch, barrier, semaphore | Q112 | Program 14: latch opens despite a failed worker, barrier phases never overlap and its action runs once per phase, semaphore refuses a third permit | **pilot-tested** |
| PDF-113.1, 113.2 ThreadLocal propagation and pooled-worker retention | Q113 | Program 14: second request on a pooled thread inherits the first tenant; set in try and remove in finally stops it; another thread sees nothing | **pilot-tested** |

## What batch 4 showed

- No wrong claim in the twelve cards. As in batches 2 and 3, the value is a regression guard plus two small missing facts.
- The earlier note that concurrency cards "cannot be tested deterministically" was too broad. Coordination tools (latch, barrier, semaphore, wait/notify with a while loop, a single-thread pool for ThreadLocal) have deterministic outcomes. What stays untestable is a data race's failure, and `sleep` keeping a lock.
- Running tally across four batches: 70 of 487 children marked, 0 marked `verified`.

# Batch 5 - Spring and Spring Boot: theory and understanding (60 source children, 30 cards)

**Direction change.** The aim of this deck is questions and theoretical answers that build understanding of each topic, so from this batch the main work is on the answers themselves, with runnable evidence as a secondary check. Every one of the 30 cards in `deep_dive/29` (Q115 to Q144) now has a section called **Mental model and common misconceptions**, placed before its follow-up. It gives the single idea that makes the topic click and lists the specific wrong beliefs candidates carry. The existing answers were accurate; what they lacked was the underlying model and the pitfalls.

New status value: `pilot-modelled`. It means the answer's claim was asserted against a plain-Java model of the framework's documented rules, in [15_product_deck_pilot_spring_and_rest_models.java](../java-interview-prep/examples/21_coding_interview/15_product_deck_pilot_spring_and_rest_models.java) (51 checks). A model shows the rule is consistent and gives you something to run; it does not prove what Spring or Hibernate actually do, so the framework documentation remains the source.

| Status | Children | What it covers |
|---|---:|---|
| `pilot-tested` | 4 | Q129 keyset versus offset paging with a tiebreaker, Q134 token bucket and correlation-id handling: the answer describes an algorithm and the program implements it |
| `pilot-modelled` | 8 | Q128 HTTP method semantics, Q135 and Q136 proxy and propagation, Q138 rollback rules, Q139 optimistic locking, Q141 N+1 query counts |
| `pilot-reviewed` | 48 | The remaining Spring children: theory reviewed and strengthened, no program |

## What this batch showed

- **The existing example programs print but do not assert.** `06_spring_core/02`, `09_spring_data_jpa/01` and `02` and `08_rest_api/01` exit 0 whatever they print, so they are teaching aids, not evidence. They were not counted as tested.
- The program found that the transaction answers hold together, including the case the answer for Q135 depends on: with self-invocation the outer rollback also discards the audit write that was meant to be independent.
- Running tally across five batches: 128 of 487 children marked, 0 marked `verified`.
