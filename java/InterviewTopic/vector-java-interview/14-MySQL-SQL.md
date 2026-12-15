# Module 14 — MySQL and SQL (P0)

Hypothetical interview exercises using MySQL 8.0 semantics (InnoDB). Sample tables are fictional. Documentation: [MySQL 8.0 reference manual](https://dev.mysql.com/doc/refman/8.0/en/).

Sample schema used across this module:

```sql
-- tenants, learners, courses, enrollments (illustrative)
CREATE TABLE learner (id BIGINT PRIMARY KEY, tenant_id BIGINT NOT NULL, name VARCHAR(100) NOT NULL, dept VARCHAR(50));
CREATE TABLE course (id BIGINT PRIMARY KEY, tenant_id BIGINT NOT NULL, title VARCHAR(200) NOT NULL);
CREATE TABLE enrollment (
  id BIGINT PRIMARY KEY AUTO_INCREMENT, tenant_id BIGINT NOT NULL,
  learner_id BIGINT NOT NULL, course_id BIGINT NOT NULL,
  status VARCHAR(20) NOT NULL, enrolled_at DATETIME NOT NULL, due_at DATETIME NOT NULL, completed_at DATETIME NULL,
  UNIQUE KEY uq_enrol (tenant_id, learner_id, course_id),
  KEY ix_due (tenant_id, status, due_at)
);
```

### Q201 [senior] INNER, LEFT, RIGHT and FULL joins: what does each return, and how do you emulate FULL in MySQL?
qid: vector-java-201
tags: vector, sql
objective: concept

**Start here: the concepts**
Joins combine rows from two tables on a condition. The join type decides what happens to rows without a match.

**What the interviewer is checking**
Whether you can predict row counts and handle the left-join filter trap.

**How I answer it**
- INNER: only matching rows. LEFT: all left rows, with NULLs for unmatched right columns. RIGHT: mirror of left. MySQL has no `FULL OUTER JOIN`; use `LEFT JOIN ... UNION ... RIGHT JOIN`.
- Learners with no enrolments: `SELECT l.name FROM learner l LEFT JOIN enrollment e ON e.learner_id = l.id AND e.tenant_id = l.tenant_id WHERE e.id IS NULL;` (anti-join).
- Trap: putting a right-table filter in `WHERE` (`WHERE e.status = 'DONE'`) turns a left join into an inner join; put it in the `ON` clause to keep unmatched left rows.
- Many-to-many or one-to-many joins multiply rows; aggregate carefully (`COUNT(DISTINCT ...)`).
- `NOT EXISTS` is often the clearest anti-join and handles NULLs safely; `NOT IN` with a NULL in the subquery returns no rows.
- `USING` and `NATURAL JOIN` save typing but can break when columns change; prefer explicit `ON`.

**Trade-offs and what can go wrong**
Joining on non-indexed columns causes scans. A missing tenant condition in a join can leak cross-tenant rows.

**Practical check**
Build the schema with two learners (one enrolled, one not) and predict the output of the anti-join before running it.

**Follow-ups to expect**
- *`NOT IN` versus `NOT EXISTS`?* The first fails on NULLs; the second does not.
- *Cross join?* Cartesian product; legitimate for generating combinations.

**60-second answer**
Inner keeps matches, left keeps all left rows, MySQL emulates full outer with a union, and filters on the right table belong in ON for left joins. NOT EXISTS is my safe anti-join.

**Further reading**
- [JOIN clause](https://dev.mysql.com/doc/refman/8.0/en/join.html)

### Q202 [senior] Find the second highest salary per department, and the top N per group, using window functions and without them.
qid: vector-java-202
tags: vector, sql, coding
objective: coding

**Start here: the concepts**
Ranking inside groups is the classic use of window functions (MySQL 8.0+). Older approaches use correlated subqueries or self joins.

**What the interviewer is checking**
Window function fluency and the difference between `ROW_NUMBER`, `RANK` and `DENSE_RANK`.

**How I answer it**
- `SELECT * FROM (SELECT e.*, DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) r FROM employee e) t WHERE r = 2;`
- `ROW_NUMBER` gives unique ranks (ties broken arbitrarily); `RANK` leaves gaps after ties; `DENSE_RANK` has no gaps, which is what "second highest salary" usually means.
- Top 3 per group: same pattern with `r <= 3`; add a tie-breaker in `ORDER BY` for deterministic output.
- Without windows: `WHERE salary = (SELECT MAX(salary) FROM employee x WHERE x.dept = e.dept AND x.salary < (SELECT MAX(salary) FROM employee y WHERE y.dept = e.dept))`, which is harder to read and slower.
- Overall second highest: `SELECT DISTINCT salary FROM employee ORDER BY salary DESC LIMIT 1 OFFSET 1;` (returns no row if only one distinct value; wrap in an outer select to get NULL).
- Other windows: `LAG/LEAD` (previous completion), running totals (`SUM() OVER (ORDER BY ...)`), `NTILE`.
- Window functions run after `WHERE`, `GROUP BY`; filter on their result requires a subquery or CTE.

**Trade-offs and what can go wrong**
Window sorts over large unindexed partitions are expensive. `LIMIT` without a unique order is non-deterministic.

**Practical check**
Create ties in salary (two people at the top) and compare RANK, DENSE_RANK and ROW_NUMBER outputs.

**Follow-ups to expect**
- *Why can't I use a window function in WHERE?* Logical order of evaluation: windows run later.
- *CTE versus subquery?* Equivalent for the optimiser in most cases; CTEs improve readability.

**60-second answer**
DENSE_RANK over a partition ordered by salary descending, filtered in an outer query, gives the second highest per department. I add a tie-breaker and test ties.

**Further reading**
- [Window functions](https://dev.mysql.com/doc/refman/8.0/en/window-functions.html)

### Q203 [senior] Indexing: B-tree, composite order, the leftmost-prefix rule, covering indexes, and how to design one for overdue assignments (Q21).
qid: vector-java-203
tags: vector, sql, indexing
objective: design

**Start here: the concepts**
InnoDB indexes are B+ trees. A secondary index stores the indexed columns plus the primary key, sorted, which allows range scans and ordered reads.

**What the interviewer is checking**
Designing from the query shape, not from habit.

**How I answer it**
- Composite index order: equality columns first, then the range or sort column. Query `WHERE tenant_id = ? AND status = 'OPEN' AND due_at < NOW() ORDER BY due_at` suits `(tenant_id, status, due_at)`.
- Leftmost-prefix: `(a, b, c)` serves filters on `a`, `a,b`, `a,b,c`, but not `b` alone; a range on `b` stops use of `c` for filtering.
- Covering index: if all selected columns are in the index, MySQL reads only the index (`Using index` in EXPLAIN); add small columns to avoid table lookups.
- Selectivity: indexes on low-cardinality columns alone (a boolean) rarely help; combine them.
- Sorting: an index matching the `ORDER BY` avoids a filesort.
- Avoid functions on indexed columns (`WHERE DATE(due_at) = ...`); rewrite as a range. Type mismatches (comparing string to number) prevent use.
- Prefix indexes for long strings; descending indexes are honoured in MySQL 8.0.
- Cost: every index slows INSERT/UPDATE and uses storage; remove unused ones (`sys.schema_unused_indexes`).
- The primary key is the clustered index; a wide or random PK (UUID v4) bloats secondary indexes and fragments pages; prefer sequential keys or ordered UUIDs.

**Trade-offs and what can go wrong**
Too many overlapping indexes waste memory. An index added without checking the plan may not be used.

**Practical check**
Run EXPLAIN on the overdue query before and after adding `ix_due`; look at `key`, `rows` and `Extra`.

**Follow-ups to expect**
- *Clustered versus secondary index?* The clustered index holds the row data ordered by PK.
- *Why does `LIKE '%abc'` not use an index?* A leading wildcard prevents ordered lookup.

**60-second answer**
Design composite indexes with equality columns first, then range or sort, keep leftmost-prefix and covering in mind, avoid functions on indexed columns and verify with EXPLAIN, balancing write overhead.

**Further reading**
- [How MySQL uses indexes](https://dev.mysql.com/doc/refman/8.0/en/mysql-indexes.html)

### Q204 [senior] Read an `EXPLAIN` output and fix a slow query: what do `type`, `key`, `rows` and `Extra` tell you?
qid: vector-java-204
tags: vector, sql, performance
objective: debugging

**Start here: the concepts**
`EXPLAIN` shows the optimiser's plan; `EXPLAIN ANALYZE` (8.0.18+) also runs the query and reports actual rows and times.

**What the interviewer is checking**
Reading the plan and making a specific change, not just "add an index".

**How I answer it**
- `type`: from best to worst `const`, `eq_ref`, `ref`, `range`, `index` (full index scan), `ALL` (full table scan).
- `key`: the index chosen; `possible_keys` lists candidates; NULL means none used.
- `rows`: estimated rows to examine; compare with the rows returned for efficiency; a large ratio signals waste.
- `Extra`: `Using filesort` (sort not satisfied by an index), `Using temporary` (temp table for GROUP BY/DISTINCT), `Using index` (covering), `Using where`, `Using index condition`.
- Fix: add or reorder an index, rewrite non-sargable predicates, reduce selected columns, avoid `SELECT *`, limit joined rows early, update statistics (`ANALYZE TABLE`), or paginate by keyset.
- Verify using `EXPLAIN ANALYZE` actual times; compare before and after on production-like data.
- Optimiser hints are a last resort.

**Trade-offs and what can go wrong**
Plans change with data volume and statistics; a plan that is good on 1,000 rows may fail on 10 million. Do not trust estimates alone.

**Practical check**
Take a query using `ORDER BY due_at` without an index and see `Using filesort`, then add the index and see it disappear.

**Follow-ups to expect**
- *What does `rows` mean for a join?* Estimated rows per loop iteration of that table.
- *`type=index` is good?* It scans the whole index, which is still a full scan.

**60-second answer**
I read type, key, rows and Extra, look for ALL scans, filesorts and temporary tables, change the index or query accordingly, then confirm with EXPLAIN ANALYZE on realistic data.

**Further reading**
- [EXPLAIN output format](https://dev.mysql.com/doc/refman/8.0/en/explain-output.html)

### Q205 [senior] ACID, isolation levels, MVCC and what InnoDB's REPEATABLE READ actually guarantees.
qid: vector-java-205
tags: vector, sql, transactions
objective: concept

**Start here: the concepts**
ACID: atomic, consistent, isolated, durable. Isolation levels define which anomalies concurrent transactions may observe. InnoDB implements isolation using MVCC snapshots and locks.

**What the interviewer is checking**
MySQL-specific accuracy, not generic textbook tables.

**How I answer it**
- READ UNCOMMITTED: dirty reads allowed. READ COMMITTED: each statement sees the latest committed data. REPEATABLE READ (InnoDB default): a consistent snapshot for the transaction, taken at the first consistent read. SERIALIZABLE: reads take shared locks.
- MVCC: undo logs hold older row versions so plain `SELECT` does not block writers.
- Locking reads (`SELECT ... FOR UPDATE`, `FOR SHARE`) read the latest committed version and lock rows, ignoring the snapshot.
- InnoDB's REPEATABLE READ uses next-key locks (record plus gap) for locking reads, preventing phantoms for those queries; a plain snapshot read still does not see others' inserts, but a later `UPDATE` can touch rows that were inserted by others, causing surprising results.
- READ COMMITTED reduces gap locking and deadlocks and is the common choice in other databases; some MySQL shops choose it deliberately with row-based binlog.
- Durability: redo log and `innodb_flush_log_at_trx_commit=1` for strict durability.
- Spring: `@Transactional(isolation = ...)` sets the level for the new transaction.

**Trade-offs and what can go wrong**
Long transactions keep old undo versions, bloating history and slowing purges. Assuming REPEATABLE READ prevents lost updates is wrong: use locking reads or version checks.

**Practical check**
Two sessions: update a row in A (uncommitted), read in B under READ COMMITTED and REPEATABLE READ; then commit and re-read in B.

**Follow-ups to expect**
- *Does InnoDB allow phantom reads at RR?* Not for consistent snapshots, but writes and locking reads can reveal them.
- *What is a gap lock?* A lock on the range between index records preventing inserts.

**60-second answer**
InnoDB uses MVCC snapshots with REPEATABLE READ by default; locking reads and writes see the latest data and use next-key locks. Long transactions and lost-update assumptions are the pitfalls.

**Further reading**
- [InnoDB transaction isolation levels](https://dev.mysql.com/doc/refman/8.0/en/innodb-transaction-isolation-levels.html)

### Q206 [senior] Diagnose a MySQL deadlock from `SHOW ENGINE INNODB STATUS` and prevent it.
qid: vector-java-206
tags: vector, sql, debugging, concurrency
objective: debugging

**Start here: the concepts**
A deadlock is a cycle of transactions each waiting for a lock another holds. InnoDB detects it and rolls back the cheaper victim with error 1213.

**What the interviewer is checking**
Reading the evidence and fixing the access pattern.

**How I answer it**
- Symptom: occasional `Deadlock found when trying to get lock; try restarting transaction` (SQLState 40001), which Spring may surface as `CannotAcquireLockException`.
- Evidence: `SHOW ENGINE INNODB STATUS` section "LATEST DETECTED DEADLOCK" lists both transactions, the statements, locks held and waited; enable `innodb_print_all_deadlocks` to log every one.
- Typical cause: two transactions updating the same rows in different orders, or range updates with gap locks colliding, or a foreign key check plus insert pattern.
- Fixes: access rows in a consistent order (sort IDs before updating), keep transactions short, index the columns used in `WHERE` so fewer rows are locked, consider READ COMMITTED to reduce gap locks, use `SELECT ... FOR UPDATE` consistently.
- Application: retry the whole transaction a limited number of times with jitter for deadlock errors; keep operations idempotent.
- Avoid user interaction or remote calls while holding locks.
- Monitor `Innodb_deadlocks` status variable and alert on increases.

**Trade-offs and what can go wrong**
Retrying a non-idempotent action can duplicate effects. Shortening a transaction may weaken atomicity; weigh carefully.

**Practical check**
Reproduce with two sessions updating rows A then B and B then A, then read the status output and apply ordered updates.

**Follow-ups to expect**
- *Deadlock versus lock wait timeout?* The first is a detected cycle; the second is waiting past `innodb_lock_wait_timeout` (error 1205).
- *Does a missing index worsen it?* Yes, scanning locks more rows.

**60-second answer**
Read the latest detected deadlock, find the opposing lock order or range locks, fix by ordering access, shortening transactions and indexing, and retry deadlock victims safely with idempotent work.

**Further reading**
- [InnoDB deadlocks](https://dev.mysql.com/doc/refman/8.0/en/innodb-deadlocks.html)

### Q207 [senior] Offset versus keyset pagination, in SQL, with index design.
qid: vector-java-207
tags: vector, sql, performance
objective: comparison

**Start here: the concepts**
`LIMIT n OFFSET m` reads and discards m rows. Keyset pagination remembers the last seen sort key and asks for rows after it.

**What the interviewer is checking**
Performance reasoning with a concrete query (see Q166).

**How I answer it**
- Offset: `SELECT ... ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 100000` scans 100,020 index entries; cost grows with page depth; also unstable under concurrent inserts.
- Keyset: `WHERE tenant_id = ? AND (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 20` uses an index on `(tenant_id, created_at, id)` and is constant-time per page.
- MySQL supports row constructors `(a, b) < (x, y)`, but the optimiser may use the index less effectively than the expanded form `(a < x) OR (a = x AND b < y)`; verify with EXPLAIN.
- The cursor is the last row's `(created_at, id)`, encoded (and signed if tampering matters) in an opaque token.
- Limits: no random page access or total count by default; provide counts separately if required.
- Always include a unique tie-breaker in the sort and the index.

**Trade-offs and what can go wrong**
Mixed sort directions need care and an index matching them. Changing sort order invalidates cursors.

**Practical check**
Load 1 million rows and time page 1 and page 5,000 with each method.

**Follow-ups to expect**
- *Why is offset unstable?* Inserts or deletes before the offset shift rows between pages.
- *How do I show the total?* A separate cached count or an estimate.

**60-second answer**
Offset cost grows with depth, keyset stays flat using the last key and a matching composite index with a unique tie-breaker. I trade away random page jumps.

**Further reading**
- [Row constructor expression optimisation](https://dev.mysql.com/doc/refman/8.0/en/row-constructor-optimization.html)

### Q208 [senior] Normalisation, constraints and schema design: model enrolments, certificates and audit history.
qid: vector-java-208
tags: vector, sql, design
objective: design

**Start here: the concepts**
Normalisation removes redundancy to prevent update anomalies. Constraints make the database enforce invariants even when application code has bugs.

**What the interviewer is checking**
Enforcing correctness in the schema and knowing when to denormalise.

**How I answer it**
- First to third normal form: atomic columns, no partial dependencies, no transitive dependencies; denormalise deliberately for read models and reports.
- Constraints: `PRIMARY KEY`, `FOREIGN KEY` (InnoDB), `UNIQUE (tenant_id, learner_id, course_id)`, `NOT NULL`, `CHECK` (enforced from MySQL 8.0.16), generated columns.
- Duplicate enrolment prevention is a unique index, not an `if exists` check.
- Certificates: one per completion (`UNIQUE (enrollment_id)`), immutable record with issue timestamp, template version and a hash of the stored file; status transitions through a controlled set.
- Audit history: append-only table with `who`, `what`, `when`, `before/after` JSON (the `JSON` type) and correlation ID; no updates or deletes allowed for the application user.
- Soft deletes complicate uniqueness; if used, include a `deleted_at` in unique keys or use a partial pattern via a generated column.
- Character set `utf8mb4` and a proper collation; case sensitivity affects uniqueness.
- Money as `DECIMAL`, time as `DATETIME`/`TIMESTAMP` in UTC, enums as lookup tables or `VARCHAR` with a check.

**Trade-offs and what can go wrong**
Foreign keys add locking and overhead on very large tables; some teams skip them and rely on application logic, which is riskier. Over-normalised reporting schemas require heavy joins.

**Practical check**
Insert a duplicate enrolment and show the unique-index violation, then translate it to a 409.

**Follow-ups to expect**
- *Why `utf8mb4`?* The legacy `utf8` is a three-byte subset and cannot store all Unicode.
- *`TIMESTAMP` versus `DATETIME`?* Timestamp converts using the session time zone and has a range limited to 2038 in the classic type; verify your version.

**60-second answer**
Normalise to third form, enforce rules with unique, foreign key, not null and check constraints, store audit as append-only, use utf8mb4, DECIMAL and UTC time, and denormalise only for measured read needs.

**Further reading**
- [Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table.html)

### Q209 [senior] SQL injection prevention beyond prepared statements: dynamic filters, sorting and least privilege.
qid: vector-java-209
tags: vector, sql, security
objective: concept

**Start here: the concepts**
Parameter binding protects values. Identifiers (table, column, sort direction) cannot be bound, so they need whitelists.

**What the interviewer is checking**
Complete defence rather than the slogan "use PreparedStatement".

**How I answer it**
- Bind all values via `PreparedStatement`, JPA named parameters or `NamedParameterJdbcTemplate`.
- Map a user-supplied sort key to a whitelisted column name (`Map.of("due", "due_at")`) and validate direction against `ASC|DESC`.
- Never concatenate user strings into SQL, JPQL or native queries, including `LIKE` patterns (bind the pattern and escape wildcards).
- Stored procedures can still be injectable if they build dynamic SQL internally.
- Least privilege: the application account has only needed `SELECT/INSERT/UPDATE/DELETE` on its schema, no `DROP`, no `FILE`, no access to other schemas; migrations use a separate account.
- Error messages must not reveal SQL (Q101); log internally.
- Validate and limit input length; use WAF rules as defence in depth.
- Test with injection payloads in the security test suite.

**Trade-offs and what can go wrong**
Whitelisting needs maintenance when columns change; centralise it. ORMs do not make dynamic JPQL string building safe.

**Practical check**
Pass `due_at; DROP TABLE x` as a sort parameter and confirm the whitelist rejects it with a 400.

**Follow-ups to expect**
- *Why can't identifiers be parameters?* The SQL plan depends on them.
- *Second-order injection?* Stored malicious data used later in a dynamic query.

**60-second answer**
Bind values, whitelist identifiers and sort directions, never concatenate, use least-privilege database accounts, hide SQL errors and test with injection payloads.

**Further reading**
- [OWASP SQL injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

### Q210 [senior] Replication, read replicas and connection pooling: what changes for the application?
qid: vector-java-210
tags: vector, sql, scaling
objective: design

**Start here: the concepts**
MySQL replication copies the primary's binary log to replicas, usually asynchronously. Replicas serve reads; the primary takes writes.

**What the interviewer is checking**
Consistency consequences and operational awareness.

**How I answer it**
- Replication lag means a replica may be seconds behind; read-your-writes can fail if a read hits a replica right after a write.
- Routing: send writes and transactional reads to the primary; route only lag-tolerant, read-only queries to replicas (`@Transactional(readOnly = true)` with a routing `DataSource`).
- Failover: promote a replica; the application must reconnect; with Aurora MySQL or RDS Multi-AZ failover is managed, but DNS caching and connection pool validation matter (`connectionTestQuery`/`validationTimeout`, `max-lifetime`).
- Connection pooling: pool per instance; total connections = instances × pool size must stay under `max_connections`; consider RDS Proxy for many short-lived clients such as Lambda.
- Semi-synchronous replication or Group Replication reduces data-loss risk at a latency cost.
- Monitor replica lag, connection counts, slow queries and replication errors.
- Schema migrations replicate; long DDL can lag replicas.

**Trade-offs and what can go wrong**
Reading from replicas for authorisation or uniqueness checks causes stale decisions. Failover without retry logic produces a burst of errors.

**Practical check**
Insert a row, read it immediately from a delayed replica (simulate lag) and design the read-your-writes fix.

**Follow-ups to expect**
- *How do you get read-your-writes?* Read from the primary for a short period after a write or use a causal token.
- *Why RDS Proxy?* It multiplexes connections and speeds failover handling.

**60-second answer**
Replicas lag, so I route only tolerant reads there, handle failover with pool validation and retries, size pools against max_connections and monitor lag and connection counts.

**Further reading**
- [MySQL replication](https://dev.mysql.com/doc/refman/8.0/en/replication.html)

### Q211 [senior] Practical SQL exercise set: write the query for each of these 10 reporting questions.
qid: vector-java-211
tags: vector, sql, coding
objective: coding

**Start here: the concepts**
These ten exercises use the sample schema above. Write each query yourself, then compare with the answer line.

**What the interviewer is checking**
Speed and correctness on typical SQL screening questions.

**How I answer it**
1. Enrolments per course: `SELECT course_id, COUNT(*) FROM enrollment WHERE tenant_id = ? GROUP BY course_id;`
2. Courses with more than 100 completions: add `WHERE status='DONE' ... HAVING COUNT(*) > 100`.
3. Learners with no enrolment: anti-join from Q201.
4. Overdue open assignments: `WHERE tenant_id = ? AND status = 'OPEN' AND due_at < NOW()` using `ix_due`.
5. Completion rate per course: `AVG(status = 'DONE')` gives a fraction because the boolean expression evaluates to 0 or 1.
6. Duplicate enrolments (if no unique key existed): `GROUP BY tenant_id, learner_id, course_id HAVING COUNT(*) > 1`.
7. Delete duplicates keeping the lowest ID: `DELETE e FROM enrollment e JOIN enrollment k ON e.tenant_id = k.tenant_id AND e.learner_id = k.learner_id AND e.course_id = k.course_id AND e.id > k.id;`
8. Average days to complete per department: `AVG(DATEDIFF(completed_at, enrolled_at))` joined to learner by department.
9. Latest completion per learner: window `ROW_NUMBER() OVER (PARTITION BY learner_id ORDER BY completed_at DESC) = 1`.
10. Running total of completions per day: `SUM(COUNT(*)) OVER (ORDER BY day)` over a grouped subquery.
- Always check NULL behaviour, tenant filters and index use for each.

**Trade-offs and what can go wrong**
Duplicates deletion must be run in a transaction after a backup; add the unique index afterwards to prevent recurrence. `AVG` over NULL `completed_at` ignores those rows.

**Practical check**
Create 20 rows of sample data and verify each query's expected output by hand.

**Follow-ups to expect**
- *Why `HAVING` and not `WHERE`?* HAVING filters after aggregation.
- *How would you index query 4?* `(tenant_id, status, due_at)`.

**60-second answer**
Group and count for per-course metrics, HAVING for aggregate filters, anti-joins for missing data, window functions for latest or running values and unique indexes to prevent duplicates after cleanup.

**Further reading**
- [Aggregate functions](https://dev.mysql.com/doc/refman/8.0/en/aggregate-functions.html)

### Q212 [senior] Troubleshooting scenarios: ten MySQL production symptoms, with first checks.
qid: vector-java-212
tags: vector, sql, debugging
objective: debugging

**Start here: the concepts**
For each symptom, state the hypothesis, the evidence to collect, the fix and the prevention.

**What the interviewer is checking**
Structured reasoning across typical incidents.

**How I answer it**
1. Slow query after data growth: EXPLAIN ANALYZE, missing or unused index, plan change; add the index or rewrite.
2. `Too many connections`: pool sizes times instances exceed `max_connections`; check `SHOW PROCESSLIST`, lower pool sizes, add RDS Proxy.
3. Lock wait timeout: find the blocking transaction (`performance_schema.data_lock_waits` / `sys.innodb_lock_waits`), long-running or idle-in-transaction session; fix the code path.
4. Deadlocks: Q206.
5. Replica lag: long transactions or DDL on the primary, underpowered replica; check `SHOW REPLICA STATUS`, split big batches.
6. Disk full: binary logs, temp tables, runaway table growth; purge logs, enlarge storage, find the growth source.
7. Connection reset or "Communications link failure": idle timeout (`wait_timeout`) shorter than the pool's `max-lifetime`, failover, or network security group; align settings.
8. Wrong results after migration: collation or time zone difference, implicit conversion; compare sample queries.
9. High CPU on MySQL: top queries from `performance_schema.events_statements_summary_by_digest`, missing indexes, too many connections running.
10. Failed schema migration half-applied: inspect the Flyway history table, repair, restore from snapshot if needed, and adopt expand-and-contract (Q188).
- Capture evidence before changing anything.

**Trade-offs and what can go wrong**
Restarting the database erases in-memory state (buffer pool warm-up). Killing a long transaction rolls it back, which can itself take long.

**Practical check**
Pick two scenarios and write the exact commands or queries you would run in the first five minutes.

**Follow-ups to expect**
- *Which tool finds top queries?* `performance_schema` digests or the slow query log with `pt-query-digest`.
- *How do you prevent connection exhaustion?* Pool limits, proxies and per-service quotas.

**60-second answer**
For each symptom I gather evidence with the right MySQL view or log, fix the specific cause such as index, pool size, lock holder or timeout mismatch, and add monitoring or a guardrail so it is caught earlier next time.

**Further reading**
- [Performance Schema](https://dev.mysql.com/doc/refman/8.0/en/performance-schema.html)
