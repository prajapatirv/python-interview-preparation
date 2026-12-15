# Coding exercise — count completions across retries

Given an ordered list of completion notifications, count distinct learner-course completions per tenant. IDs are case-sensitive. An identical triple is a replay. The same learner and course in two tenants count independently. Return an empty map for empty input. Assume records and IDs are non-null.

| Tenant | Learner | Course |
|---|---|---|
| north | amy | java |
| north | amy | java |
| north | ben | java |
| south | amy | java |

Expected counts are north = 2, south = 1. Try a solution in ten minutes, explain the time and space bounds, and say what changes if retries can arrive after a process restart.

**After your attempt:** [Open the Java 21 solution and executable checks](EnrollmentCounts.java). From this directory run `java EnrollmentCounts.java`. The program checks empty input, duplicate delivery, distinct courses and tenant isolation.

The straightforward solution searches earlier rows for each event, which takes quadratic time in the worst case. The reference solution uses an immutable composite key and a set. On the sample, its insertion results are true, false, true, true. Under typical hash distribution the pass takes O(n) time and O(u) space for u distinct triples. For durable counting, use a database uniqueness constraint on the same three fields and apply the credit in the same transaction as the successful insert.
