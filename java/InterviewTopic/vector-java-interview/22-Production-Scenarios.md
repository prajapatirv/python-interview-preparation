# Production scenarios (30)

Hypothetical incidents for practice. Every figure is illustrative, not from a real system. Each scenario follows the same loop: **Symptom, Hypotheses, Evidence, Fix, Validation, Prevention.** Say the evidence step out loud in an interview, because guesses without evidence are the most common weak answer. Card links point to the question that explains the mechanism.

### S01 — Startup fails after upgrading Boot to 2.6+: "circular references are prohibited"
- **Symptom:** the app worked on 2.5; on 2.6 it exits at startup with `BeanCurrentlyInCreationException` or "The dependencies of some of the beans form a cycle".
- **Hypotheses:** setter or field injection cycle that earlier versions tolerated; two services calling each other.
- **Evidence:** read the printed cycle path in the failure analysis; draw A to B to A.
- **Fix:** extract the shared logic into a third bean or replace one call with an event; `@Lazy` only as a short-term unblock; do not set `allow-circular-references=true` as the solution.
- **Validation:** a context-load test passes in CI. **Prevention:** an architecture rule on package dependencies. Card: [Q126](08-Spring-Core.md).

### S02 — Data saved although the method threw: a checked exception and self-invocation
- **Symptom:** a failed enrolment leaves a partial row.
- **Hypotheses:** checked exception does not roll back; method called through `this`; exception swallowed.
- **Evidence:** transaction TRACE logs show no transaction or a commit; check the exception type.
- **Fix:** `rollbackFor`, move the method to another bean, rethrow. **Validation:** a test that asserts the row is absent after failure, run without a test-managed transaction. **Prevention:** review rule for `@Transactional`. Cards: [Q99](05-Exception-Handling.md), [Q130](08-Spring-Core.md).

### S03 — Emails sent for enrolments that were rolled back
- **Symptom:** learners receive a confirmation, but no enrolment exists.
- **Hypotheses:** the email is sent inside the transaction or from an `@Async` method before commit.
- **Evidence:** log timestamps show the send before the commit or rollback.
- **Fix:** publish an event and use `@TransactionalEventListener(AFTER_COMMIT)`; make the sender idempotent; for durability use an outbox. **Validation:** test with a forced rollback. **Prevention:** no side effects inside transactions. Cards: [Q53](02-Design-Patterns.md), [Q90](04-Multithreading.md).

### S04 — Course list endpoint goes from 120 ms to 4 s after a release
- **Symptom:** p95 spike on one endpoint only.
- **Hypotheses:** N+1 from a new lazy association; missing index; larger payload.
- **Evidence:** SQL logs show 51 queries for 50 courses; `EXPLAIN` on the slow query.
- **Fix:** entity graph or fetch join, page the IDs first if a collection is fetched, or a DTO projection. **Validation:** query-count assertion in a test. **Prevention:** statistics in CI for list endpoints. Cards: [Q181](12-JPA-Hibernate.md), [Q190](12-JPA-Hibernate.md).

### S05 — "Connection is not available, request timed out after 30000ms"
- **Symptom:** bursts of 500s under load, low CPU.
- **Hypotheses:** pool exhaustion from long transactions, leaks, remote calls inside transactions, open-in-view.
- **Evidence:** Hikari active and pending metrics; thread dump shows many threads in `getConnection`; MySQL `SHOW PROCESSLIST`.
- **Fix:** shorten transactions, move remote calls out, disable open-in-view, set leak detection, size pools against `max_connections`. **Validation:** load test, pending near zero. **Prevention:** alert on pending connections. Card: [Q156](10-Spring-Boot.md).

### S06 — More seats sold than exist
- **Symptom:** a course with 100 seats has 107 enrolments.
- **Hypotheses:** check-then-act race; two app instances; no constraint.
- **Evidence:** reproduce with 200 parallel requests; inspect the code for `if (seats > 0)` then update.
- **Fix:** atomic conditional `UPDATE ... WHERE remaining > 0` and check the affected rows, or `@Version` with retry; unique constraint for duplicates. **Validation:** a concurrency test asserts at most 100. **Prevention:** invariants enforced in the database. Cards: [Q85](04-Multithreading.md), [Q183](12-JPA-Hibernate.md).

### S07 — CPU at 95 percent on one instance
- **Symptom:** one pod hot, latency up.
- **Hypotheses:** hot loop, regex backtracking, GC thrash, runaway retry.
- **Evidence:** `top -H`, hex thread id, `jcmd Thread.print` (three dumps), GC log, JFR.
- **Fix:** repair the hot code path or input validation; cap regex input. **Validation:** CPU back to baseline on one instance first. **Prevention:** per-endpoint timeouts and input limits. Card: [Q94](04-Multithreading.md).

### S08 — Container restarts every few hours with exit code 137
- **Symptom:** `OOMKilled`, no Java OutOfMemoryError in logs.
- **Hypotheses:** heap plus native memory exceeds the limit; leak in direct buffers or thread count.
- **Evidence:** container metrics, `jcmd VM.native_memory`, heap histogram trend over time.
- **Fix:** `MaxRAMPercentage` with headroom, fix the leak, cap thread pools. **Validation:** soak test under the real limit. **Prevention:** memory alert at 80 percent. Cards: [Q122](07-JVM-Performance.md), [Q233](17-AWS-Docker-CICD.md).

### S09 — Requests hang, CPU is low, thread pool full
- **Symptom:** all threads busy, throughput zero.
- **Hypotheses:** deadlock, downstream with no timeout, pool starvation (task waiting on another task in the same pool).
- **Evidence:** thread dumps show BLOCKED or WAITING with a lock cycle, or all threads inside the same client call.
- **Fix:** lock ordering, timeouts and bulkheads, separate pools. **Validation:** fault injection with a slow dependency. **Prevention:** a deadlock watchdog metric. Cards: [Q82](04-Multithreading.md), [Q193](13-Microservices-REST.md).

### S10 — Valid user gets 401 after a key rotation, another gets 403
- **Symptom:** intermittent 401 after a deploy; 403 for a role that should work.
- **Hypotheses:** JWKS cache missing the new `kid`; claim mapped to the wrong authority.
- **Evidence:** token header `kid` versus JWKS; Security DEBUG logs; `WWW-Authenticate` header.
- **Fix:** refresh the key set, correct converter mapping. **Validation:** test tokens for expired, wrong issuer, missing scope. **Prevention:** rotation drill. Cards: [Q16](25-Rapid-Revision.md), [Q174](11-Spring-Security.md).

### S11 — The browser fails, curl works
- **Symptom:** console shows a CORS error on the new front end only.
- **Hypotheses:** preflight blocked by authentication, missing allowed header, wildcard with credentials.
- **Evidence:** network tab shows the `OPTIONS` response and its headers.
- **Fix:** enable CORS in the security chain with an allow-listed origin. **Validation:** browser test from the real origin. **Prevention:** an environment-specific origin list. Card: [Q144](09-Spring-MVC.md).

### S12 — Customers receive the same notification twice
- **Symptom:** duplicate emails after a broker rebalance.
- **Hypotheses:** at-least-once delivery, offset committed after processing, consumer timeout causing redelivery.
- **Evidence:** logs show the same message ID processed twice; consumer lag and rebalance logs.
- **Fix:** idempotent handler with a unique `(learner, event, channel)` key; tune `max.poll.interval.ms`. **Validation:** replay test. **Prevention:** assume duplicates. Cards: [Q194](13-Microservices-REST.md), [Q195](13-Microservices-REST.md).

### S13 — A slow partner API takes the whole service down
- **Symptom:** latency climbs, then every endpoint times out.
- **Hypotheses:** no read timeout, retries amplify load, shared pool.
- **Evidence:** traces show waiting inside the partner client; thread dump shows threads in socket read.
- **Fix:** timeouts, circuit breaker, bulkhead, retry budget. **Validation:** WireMock delay test. **Prevention:** per-dependency dashboards. Cards: [Q102](05-Exception-Handling.md), [Q193](13-Microservices-REST.md).

### S14 — "Deadlock found when trying to get lock" from MySQL
- **Symptom:** occasional 500s on bulk updates.
- **Hypotheses:** updates in different row order; gap locks; missing index locks many rows.
- **Evidence:** `SHOW ENGINE INNODB STATUS`, `innodb_print_all_deadlocks`.
- **Fix:** consistent ordering, shorter transactions, proper index, bounded retry. **Validation:** repeat under load. **Prevention:** alert on `Innodb_deadlocks`. Card: [Q206](14-MySQL-SQL.md).

### S15 — Mobile app breaks after a "harmless" Jackson upgrade
- **Symptom:** clients fail parsing dates.
- **Hypotheses:** timestamps became numbers or arrays; field naming strategy changed.
- **Evidence:** diff of responses before and after for the same request.
- **Fix:** restore ISO-8601 configuration, add a contract test. **Validation:** golden-master replay. **Prevention:** consumer-driven contracts. Cards: [Q140](09-Spring-MVC.md), [Q198](13-Microservices-REST.md).

### S16 — `NoSuchMethodError` only in CI
- **Symptom:** local run is fine; CI fails at runtime.
- **Hypotheses:** two versions of a library; different resolution; stale cache.
- **Evidence:** `dependencyInsight` locally and in CI; class source via the code source location.
- **Fix:** align through a BOM, constraint or exclusion. **Validation:** clean CI build. **Prevention:** dependency locking. Cards: [Q117](07-JVM-Performance.md), [Q223](16-Technology-Migration.md).

### S17 — After the Boot 3 upgrade, every endpoint returns 403
- **Symptom:** requests that worked now fail.
- **Hypotheses:** matcher order, `requestMatchers` semantics, removed adapter configuration not carried over.
- **Evidence:** Security debug logs show the authorisation decision.
- **Fix:** rebuild the chain as a `SecurityFilterChain` and test an access matrix. **Validation:** matrix passes. **Prevention:** matrix test in CI. Card: [Q170](11-Spring-Security.md).

### S18 — Pull request blocked by the Sonar quality gate
- **Symptom:** coverage on new code 62 percent, one new vulnerability.
- **Hypotheses:** untested branches; hard-coded credential in a test fixture.
- **Evidence:** the Sonar issue list and uncovered lines.
- **Fix:** tests for real branches, move the secret to configuration, mark real false positives with a reason. **Validation:** gate green. **Prevention:** secret scanning. Card: [Q245](18-SonarQube.md).

### S19 — Container restarts in a loop (liveness probe)
- **Symptom:** pods never become ready.
- **Hypotheses:** liveness fires before startup completes; a dependency failure inside the liveness check.
- **Evidence:** probe configuration versus measured startup time; pod events.
- **Fix:** startup probe, liveness without external dependencies. **Validation:** staged rollout. **Prevention:** probe design review. Card: [Q154](10-Spring-Boot.md).

### S20 — ALB shows targets unhealthy during every deploy
- **Symptom:** brief 502s while new tasks start.
- **Hypotheses:** health path needs auth, grace period too short, security group blocks the ALB, draining shorter than requests.
- **Evidence:** target health reason codes, service events.
- **Fix:** unauthenticated readiness path, grace period, 100 percent minimum healthy. **Validation:** deploy during a load test. **Prevention:** deployment circuit breaker. Card: [Q235](17-AWS-Docker-CICD.md).

### S21 — A column rename breaks the old version during a rolling deploy
- **Symptom:** errors only while two versions run.
- **Hypotheses:** non-expand-and-contract migration.
- **Evidence:** error message names the missing column; deploy timeline.
- **Fix:** roll back, redo as add, dual-write, backfill, switch, drop later. **Validation:** test with both versions against the schema. **Prevention:** migration review checklist. Cards: [Q188](12-JPA-Hibernate.md), [Q228](16-Technology-Migration.md).

### S22 — An AI-assisted refactor changes pagination behaviour
- **Symptom:** clients see duplicate rows across pages.
- **Hypotheses:** sort lost its tie-breaker; a test was edited to pass.
- **Evidence:** diff review of tests and code, golden-master replay.
- **Fix:** restore the unique tie-breaker and the test. **Validation:** contract replay. **Prevention:** review test changes with extra scrutiny. Cards: [Q249](19-Claude-AI-Engineering.md), [Q166](10-Spring-Boot.md).

### S23 — Users see old data after an update
- **Symptom:** an edit appears only after minutes.
- **Hypotheses:** local cache per instance; missing eviction; replica lag.
- **Evidence:** compare reads across instances and the primary versus replica.
- **Fix:** evict on write, shorter TTL, read from primary after a write. **Validation:** multi-instance test. **Prevention:** document consistency per cache. Cards: [Q157](10-Spring-Boot.md), [Q210](14-MySQL-SQL.md).

### S24 — Messages fail to deserialise after a rolling deploy
- **Symptom:** the consumer logs unknown-property or class errors.
- **Hypotheses:** producer added a field; Java serialization or polymorphic typing in use.
- **Evidence:** failing payload in the DLQ.
- **Fix:** tolerant reader, schema compatibility rules, JSON instead of Java serialization. **Validation:** mixed-version test. **Prevention:** schema registry. Cards: [Q43](01-Core-Java.md), [Q198](13-Microservices-REST.md).

### S25 — One tenant sees another tenant's enrolments
- **Symptom:** a support ticket includes a screenshot of foreign data.
- **Hypotheses:** query without tenant filter; cache key without tenant; ThreadLocal not cleared.
- **Evidence:** reproduce with two test tenants; audit logs.
- **Fix:** scope every query, include tenant in cache keys, clear context, return 404 for foreign IDs; notify security as required. **Validation:** cross-tenant tests for every endpoint. **Prevention:** architecture tests. Cards: [Q87](04-Multithreading.md), [Q172](11-Spring-Security.md).

### S26 — A Flyway migration failed halfway on production
- **Symptom:** the app will not start; the history table has a failed entry.
- **Hypotheses:** DDL is not transactional in MySQL; long lock; script error.
- **Evidence:** the Flyway history table and the schema state.
- **Fix:** repair manually to a known state, `flyway repair`, restore from snapshot if needed. **Validation:** run the corrected script on a production-sized copy. **Prevention:** small idempotent scripts. Cards: [Q188](12-JPA-Hibernate.md), [Q212](14-MySQL-SQL.md).

### S27 — Scheduled job stops running after one failure
- **Symptom:** nightly job silent for three days.
- **Hypotheses:** exception cancelled the schedule (plain executor); single scheduler thread blocked by another job.
- **Evidence:** logs and thread dump of the scheduler thread.
- **Fix:** catch inside the task, size the scheduler pool, alert on missed runs. **Validation:** failure-injection test. **Prevention:** heartbeat metric. Cards: [Q100](05-Exception-Handling.md), [Q162](10-Spring-Boot.md).

### S28 — Deadlines are off by one day for some organisations
- **Symptom:** "due 31 March" shows as 30 March for users abroad.
- **Hypotheses:** `LocalDateTime` stored without a zone; server zone conversion; DST.
- **Evidence:** raw stored values and the organisation zone.
- **Fix:** store `LocalDate` plus zone or `Instant`, convert at the edge, inject a `Clock`. **Validation:** DST-boundary tests. **Prevention:** time conventions in the guidelines. Card: [Q111](06-Modern-Java.md).

### S29 — Large upload takes the service down
- **Symptom:** heap exhaustion when users upload exports.
- **Hypotheses:** whole file buffered in memory; no size limit.
- **Evidence:** heap dump shows large byte arrays.
- **Fix:** size limits, streaming to storage, pre-signed URLs. **Validation:** upload test over the limit returns 413. **Prevention:** request size limits at the edge. Card: [Q142](09-Spring-MVC.md).

### S30 — A retry storm after the partner returns 429
- **Symptom:** the partner rate-limits you harder after you retry.
- **Hypotheses:** retries without jitter, retries at several layers, no `Retry-After` handling.
- **Evidence:** attempt counts per request in traces.
- **Fix:** one retry layer, jitter, honour `Retry-After`, a retry budget, queue the work. **Validation:** simulation with WireMock. **Prevention:** client-side rate limiter. Cards: [Q102](05-Exception-Handling.md), [Q193](13-Microservices-REST.md).
