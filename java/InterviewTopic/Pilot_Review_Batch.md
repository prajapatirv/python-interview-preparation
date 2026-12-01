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
