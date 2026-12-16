# Production scenarios (12)

Hypothetical incidents for practice. Every figure is illustrative, not from a real system. Each scenario follows the same loop: **Symptom, Hypotheses, Evidence, Fix, Validation, Prevention.** Say the evidence step out loud in an interview, because guesses without evidence are the most common weak answer. Card links point to the question that explains the mechanism.

### S01 — Duplicate payments after a mobile timeout
- **Symptom:** a few customers are charged twice; each complained of a spinner and a retry.
- **Hypotheses:** the client retried a `POST` that had succeeded; a platform retry (gateway or mesh) repeated it; the consumer processed a redelivered event twice.
- **Evidence:** two ledger entries with different request ids but the same payload and a few seconds apart; gateway logs show a retry after a `504`; no idempotency key on the request.
- **Fix:** require an `Idempotency-Key`, store it under a unique constraint in the payment transaction, and return the stored response on replay. Void the duplicate and notify the customer.
- **Validation:** fire the same request twice concurrently in a test and see one ledger posting. **Prevention:** an idempotency check in the API contract tests and a gateway rule that never retries non-idempotent calls without a key. Cards: [Q29](03-REST-API.md), [Q54](05-Microservices-and-Strangler-Fig.md), [Q88](08-Resiliency-and-Fault-Tolerance.md).

### S02 — Virtual threads enabled, throughput flat, latency worse
- **Symptom:** after enabling virtual threads on a Boot 3.2 service, throughput did not rise and the database pool shows constant waiting.
- **Hypotheses:** the bottleneck was always the connection pool; pinning in a driver; unbounded concurrency now overwhelms a downstream.
- **Evidence:** pool-wait metrics, `-Djdk.tracePinnedThreads=full` output, active connection count versus pool size, downstream latency.
- **Fix:** bound concurrency with a semaphore or bulkhead sized to the database and downstream, replace `synchronized` around blocking calls with `ReentrantLock`, raise the pool only if the database can take it.
- **Validation:** load test shows the pool no longer saturating and p99 steady. **Prevention:** a capacity note for every dependency and a pinned-thread alert from JFR. Cards: [Q2](01-Java-17-21-and-Jakarta-EE.md), [Q3](01-Java-17-21-and-Jakarta-EE.md), [Q89](08-Resiliency-and-Fault-Tolerance.md).

### S03 — Startup fails after moving to Spring Boot 3
- **Symptom:** `ClassNotFoundException: javax.servlet.Filter` or `NoSuchMethodError` at startup.
- **Hypotheses:** a library still uses `javax.*`; a transitive dependency has an older Hibernate or Jackson; a removed JDK module.
- **Evidence:** `mvn dependency:tree`, the stack trace's class, `jdeps --jdk-internals` on the JAR.
- **Fix:** upgrade to a Jakarta-compatible version of the library, or replace it; run OpenRewrite for imports; add `jakarta.xml.bind` and a runtime if JAXB is used.
- **Validation:** context-load test and a smoke test in CI. **Prevention:** dependency upgrades through a bot, and a build that fails on `javax.servlet` imports. Cards: [Q9](01-Java-17-21-and-Jakarta-EE.md), [Q10](01-Java-17-21-and-Jakarta-EE.md), [Q41](04-SOAP-API.md).

### S04 — Data committed although the method threw
- **Symptom:** a failed transfer left a debit but no credit.
- **Hypotheses:** a checked exception does not roll back; the transactional method was called from the same class; a `REQUIRES_NEW` call committed independently.
- **Evidence:** read the exception type; check whether the call went through the proxy; inspect propagation on each method.
- **Fix:** add `rollbackFor`, move the method to another bean, and remove the independent transaction from the money path (keep it only for audit).
- **Validation:** a test that throws a checked exception and asserts no change. **Prevention:** an architecture rule and a review checklist item for `@Transactional`. Cards: [Q14](02-Spring-Boot-3.md), [Q19](02-Spring-Boot-3.md), [Q123](12-Core-Java-for-Senior-Interviews.md).

### S05 — Consumer lag grows after a deployment
- **Symptom:** lag climbs on one partition and decisions arrive late.
- **Hypotheses:** a rebalance storm; a poison message retried in a blocking loop; a hot key; a slow database call.
- **Evidence:** consumer-group describe output per partition, rebalance counts in logs, the offset that is stuck, handler timing.
- **Fix:** move the poison record to a dead letter topic, cap retries, use cooperative assignment and static membership, add consumers up to the partition count, fix the slow call.
- **Validation:** lag drains and stays under the objective during the next deploy. **Prevention:** time-based lag alerts and a poison-message test. Cards: [Q74](07-Messaging-Kafka-and-RabbitMQ.md), [Q75](07-Messaging-Kafka-and-RabbitMQ.md), [Q76](07-Messaging-Kafka-and-RabbitMQ.md).

### S06 — Order events processed out of order
- **Symptom:** an `OrderShipped` event is handled before `OrderPaid`; the projection shows the wrong state.
- **Hypotheses:** no record key; different keys per event type; a concurrent consumer thread pool; a retry topic reprocessing late.
- **Evidence:** partition and offset for each event; producer code; handler threading model.
- **Fix:** key by order id, process each partition sequentially, include a version in the event and ignore or park older ones.
- **Validation:** replay a recorded stream and get the same final state. **Prevention:** an event-ordering contract test. Cards: [Q73](07-Messaging-Kafka-and-RabbitMQ.md), [Q62](06-CQRS-and-Event-Sourcing.md), [Q141](13-System-Design-and-Remaining-PDF-Items.md).

### S07 — The order is missing right after checkout
- **Symptom:** after placing an order the "My orders" page is empty for a few seconds.
- **Hypotheses:** projection lag; the read replica is behind; a cache served the old list.
- **Evidence:** compare the write store with the read model; projection position versus the latest event; replica lag metric; cache TTL.
- **Fix:** return the created order in the command response, honour a `minVersion` in queries, show a pending state and push updates; route read-your-writes to the primary.
- **Validation:** simulate a two-second projection delay and check the flow. **Prevention:** projection-lag alert and a UX rule for asynchronous results. Cards: [Q61](06-CQRS-and-Event-Sourcing.md), [Q68](06-CQRS-and-Event-Sourcing.md).

### S08 — The ledger service is down and checkout keeps failing
- **Symptom:** the breaker is open; the product team asks to "just return success".
- **Hypotheses:** ledger outage; slow calls tripped the breaker; a deployment broke compatibility.
- **Evidence:** breaker metrics and slow-call rate, ledger health, recent releases.
- **Fix:** do not fake success. Accept requests into a durable queue as `PENDING` (`202`) or fail fast with `503` and `Retry-After`; process on recovery and reconcile.
- **Validation:** after recovery every accepted request has exactly one ledger entry. **Prevention:** a runbook, a queue-depth alert and a test of the fallback path. Cards: [Q87](08-Resiliency-and-Fault-Tolerance.md), [Q92](08-Resiliency-and-Fault-Tolerance.md), [Q69](06-CQRS-and-Event-Sourcing.md).

### S09 — Every service retries and the dependency never recovers
- **Symptom:** after a short outage the downstream stays overloaded; request rates are three to nine times normal.
- **Hypotheses:** retries at several layers; no jitter; clients retry non-idempotent calls.
- **Evidence:** request counts per layer, retry metrics, timing of retries aligned to the second.
- **Fix:** one retry layer, exponential backoff with jitter, a retry budget, a breaker, and load shedding at the dependency.
- **Validation:** a fault-injection test with a five-second outage recovers within the objective. **Prevention:** document who owns retries; alert on retry ratio. Cards: [Q54](05-Microservices-and-Strangler-Fig.md), [Q88](08-Resiliency-and-Fault-Tolerance.md), [Q91](08-Resiliency-and-Fault-Tolerance.md).

### S10 — A column rename breaks the old version during rollout
- **Symptom:** during a rolling release some pods throw `column not found` errors.
- **Hypotheses:** the migration ran before all pods updated; the new code does not read the old column.
- **Evidence:** schema history table, pod versions at the time, the failing SQL.
- **Fix:** roll back the application or restore compatibility; redo as expand, dual-write, backfill and contract across releases.
- **Validation:** old and new versions both pass the test suite against the intermediate schema. **Prevention:** a CI check that runs the previous version's tests against the new schema. Cards: [Q108](10-CI-CD-and-Deployment.md), [Q109](10-CI-CD-and-Deployment.md).

### S11 — A Strangler cutover shows mismatched balances
- **Symptom:** after routing reads to the new service, some balances differ from the monolith.
- **Hypotheses:** replication lag in CDC; rounding or status mapping differences; a write path still hitting the monolith.
- **Evidence:** a reconciliation query by account and day; CDC lag; mapping tests; list of writers.
- **Fix:** switch reads back (the rollback path), fix the mapping, close the stray write path, re-run shadow comparison until parity.
- **Validation:** zero mismatches over a defined window. **Prevention:** shadow traffic comparison before every cutover and a single owner of writes. Cards: [Q46](05-Microservices-and-Strangler-Fig.md), [Q47](05-Microservices-and-Strangler-Fig.md), [Q48](05-Microservices-and-Strangler-Fig.md).

### S12 — A token refresh storm after the access token expires
- **Symptom:** at the top of the hour the identity provider rate limits the front end and users are signed out.
- **Hypotheses:** parallel requests each trigger a refresh; rotation invalidates the token for the second call; clocks drift.
- **Evidence:** network log showing several refresh calls within milliseconds; identity-provider errors.
- **Fix:** a single in-flight refresh shared by queued requests, one retry per request, a jittered early refresh, and a clean sign-out on failure.
- **Validation:** five parallel requests with an expired token cause one refresh. **Prevention:** an interceptor test and monitoring of refresh failures. Cards: [Q99](09-Angular-20.md), [Q15](02-Spring-Boot-3.md).
