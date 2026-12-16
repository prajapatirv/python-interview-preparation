# Module 08 — Resiliency and fault tolerance

Illustrative interview practice. Numbers are example settings to explain reasoning; tune them from measurements. Library examples use Resilience4j 2.x with Spring Boot 3.

### Q87 [mid] Explain the circuit breaker pattern and its three states.
qid: jcq-087
tags: j2ee-cqrs, resilience, circuit-breaker
objective: concept

**Start here: the concepts**
A circuit breaker stops calling a failing dependency for a while so callers fail fast instead of waiting, and so the dependency can recover.

**What the interviewer is checking**
States, what triggers transitions and what the caller does while open.

**How I answer it**
- Context: the payment gateway starts timing out and every request thread waits two seconds before failing.
- Closed: calls pass through and results are recorded in a sliding window (count-based or time-based). If the failure rate or slow-call rate crosses a threshold, the breaker opens.
- Open: calls fail immediately with `CallNotPermittedException` (or run the fallback) without touching the dependency, for `waitDurationInOpenState`.
- Half-open: after the wait, a limited number of trial calls go through. If they succeed, it closes; if they fail, it opens again.
- Resilience4j settings: `slidingWindowSize=10`, `failureRateThreshold=50`, `slowCallDurationThreshold`, `minimumNumberOfCalls`, `waitDurationInOpenState=30s`, `permittedNumberOfCallsInHalfOpenState`, and which exceptions count (business exceptions like "insufficient funds" must not open the breaker).
- Use `@CircuitBreaker(name="paymentGateway", fallbackMethod="...")` and expose state through Actuator and metrics; alert when it opens.

**Trade-offs and what can go wrong**
Counting business rejections as failures opens the breaker for healthy dependencies. `minimumNumberOfCalls` too low causes flapping.

**Practical check**
Make a stub fail, send 20 calls and watch the transitions closed, open, half-open and closed in the metrics.

**Follow-ups to expect**
- *One breaker per dependency or per endpoint?* Per dependency and operation group with distinct failure behaviour.
- *Where does it live?* In the caller, around the client call.

**60-second answer**
A circuit breaker counts failures and slow calls; past a threshold it opens and fails fast, after a wait it lets a few trial calls through in half-open state and closes if they succeed. I exclude business exceptions and alert when it opens.

**Further reading**
- [Resilience4j CircuitBreaker](https://resilience4j.readme.io/docs/circuitbreaker)

### Q88 [senior] How should retries be designed: backoff, jitter, idempotency and budgets?
qid: jcq-088
tags: j2ee-cqrs, resilience, retry
objective: design

**Start here: the concepts**
A retry recovers from transient failures but multiplies load. It is safe only for idempotent operations and only with delay and limits.

**What the interviewer is checking**
Awareness of retry storms and of where retries are layered.

**How I answer it**
- Context: a downstream recovers from a short outage and thousands of clients retry at the same second, knocking it over again (thundering herd).
- Backoff: exponential delay (for example 200 ms, 400 ms, 800 ms) with a maximum, plus jitter (random variation) so clients spread out.
- Limit attempts (two or three) and total time; the overall deadline must be shorter than the caller's own timeout.
- Retry only transient errors: timeouts, connection resets, `503`, `429` (honouring `Retry-After`); never `400`, `401`, `403`, `404`, or business failures.
- Only idempotent operations, or those protected by an idempotency key (Module 03, Q29). A payment `POST` without a key must not be retried blindly.
- Retry budget: cap the proportion of calls that are retries so a failure does not triple traffic.
- Avoid retry at several layers. Application, client library, mesh and broker retries multiply (Module 05, Q54).
- Resilience4j: `@Retry(name=..., fallbackMethod=...)` with `waitDuration`, `enableExponentialBackoff`, `exponentialBackoffMultiplier`, `enableRandomizedWait`, `retryExceptions` and `ignoreExceptions`.

**Trade-offs and what can go wrong**
Retries hide a degrading dependency until the situation is severe, so count retries as a metric and alert on their rate.

**Practical check**
Calculate total requests when 1,000 clients each retry three times with and without jitter during a 5-second outage.

**Follow-ups to expect**
- *Retry before or after the breaker?* Retry wraps the breaker so each attempt is recorded, and the open breaker stops further attempts.
- *Retry on read timeouts for `POST`?* Only with an idempotency key.

**60-second answer**
I retry only transient errors on idempotent operations with exponential backoff and jitter, two or three attempts, within an overall deadline and a retry budget, and I avoid stacking retries across layers.

**Further reading**
- [Timeouts, retries and backoff with jitter (AWS Builders' Library)](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

### Q89 [senior] A slow downstream is taking all your threads. Which pattern protects the rest of the service?
qid: jcq-089
tags: j2ee-cqrs, resilience, bulkhead
objective: debugging

**Start here: the concepts**
A bulkhead limits the resources a single dependency can consume so that its failure cannot exhaust shared resources, like compartments in a ship.

**What the interviewer is checking**
That you diagnose thread exhaustion and combine bulkheads with timeouts.

**How I answer it**
- Context: service B responds in eight seconds instead of 200 ms. Service A has 200 request threads; soon all wait on B and even endpoints that never call B stop responding.
- Evidence: thread dump or metrics show threads blocked in B's client, rising active-thread count, growing latency on unrelated endpoints.
- Semaphore bulkhead: limits concurrent calls to a dependency (for example 20 for B); excess calls fail fast with `BulkheadFullException` or wait briefly (`maxWaitDuration`). Works well with blocking code and virtual threads.
- Thread-pool bulkhead: a dedicated bounded pool and queue per dependency (payment gateway 20, fraud 10, notifications 5); isolates stack and queueing but adds thread hand-off.
- Always pair with timeouts so slots are released, and with a circuit breaker so you stop sending traffic.
- With virtual threads, thread limits no longer protect you; use semaphore bulkheads and connection pool limits deliberately (Module 01, Q2).
- Fallback: degrade the feature (skip enrichment, show cached data) instead of failing the whole request.

**Trade-offs and what can go wrong**
A bulkhead sized too small rejects healthy traffic; size it from latency and throughput (Little's law: concurrency equals rate times latency).

**Practical check**
Slow a stub to eight seconds, then show that with a bulkhead of 20 the unrelated endpoints stay fast.

**Follow-ups to expect**
- *Bulkhead versus rate limiter?* A bulkhead limits concurrency, a rate limiter limits calls per time.
- *Kubernetes equivalent?* Separate deployments or resource limits per workload.

**60-second answer**
A bulkhead caps concurrent calls to each dependency, using semaphores or dedicated pools, so a slow service cannot consume all threads. I combine it with timeouts and a circuit breaker, size it from rate times latency and degrade the affected feature.

**Further reading**
- [Resilience4j Bulkhead](https://resilience4j.readme.io/docs/bulkhead)

### Q90 [senior] How do you choose timeouts, and why must they be nested correctly?
qid: jcq-090
tags: j2ee-cqrs, resilience, timeouts
objective: design

**Start here: the concepts**
Every remote call needs a timeout. Without it a hung dependency holds a thread, a connection and memory indefinitely.

**What the interviewer is checking**
Data-driven values and the relationship between layers.

**How I answer it**
- Context: a gateway calls service A, which calls service B and the database.
- Types: connect timeout (establishing a connection, short, around 0.5 to 1 s), read or response timeout (waiting for data) and an overall deadline for the whole operation.
- Choose from latency data: set the read timeout a little above the dependency's p99 or p99.9, not at the average and not at a round 30 seconds.
- Nesting: the caller's timeout must be longer than the sum of the callee's attempts, otherwise the caller gives up while the callee keeps working and retries. Propagate a deadline (a header with remaining time) so downstream work stops when the caller has left.
- Where: HTTP clients, database (`spring.datasource.hikari.connection-timeout`, query timeouts), message consumers (`max.poll.interval.ms`), gateways and load balancers (idle timeouts), and thread-pool queue waits.
- Resilience4j `TimeLimiter` bounds futures; set client-level timeouts in the HTTP library for blocking calls.
- Alert on timeout rate and use it as a signal for the circuit breaker (slow-call threshold).

**Trade-offs and what can go wrong**
A timeout means the outcome is unknown; for writes, follow up with a status query or rely on idempotency. Too-tight timeouts cause false failures during normal variance.

**Practical check**
Draw the timeout chain for one request and check each layer's value is greater than the next layer's total.

**Follow-ups to expect**
- *Why not infinite?* Resources leak and failures cascade.
- *What about long operations?* Make them asynchronous and return a status resource.

**60-second answer**
I set connect, read and overall deadline timeouts from measured percentiles, nest them so the outer one exceeds the inner attempts, propagate the deadline downstream and treat a timeout as an unknown outcome that needs idempotency or a status check.

**Further reading**
- [Hikari configuration](https://github.com/brettwooldridge/HikariCP#gear-configuration-knobs-baby)

### Q91 [senior] What do rate limiting and load shedding protect, and how do they differ?
qid: jcq-091
tags: j2ee-cqrs, resilience, rate-limiting
objective: comparison

**Start here: the concepts**
Rate limiting enforces fairness per client. Load shedding protects the service itself when total demand exceeds capacity by rejecting some work early.

**What the interviewer is checking**
That you distinguish the two and know how to prioritise what to drop.

**How I answer it**
- Context: a flash sale doubles traffic and a single partner also sends a burst.
- Rate limiting: per client or tenant limits (token bucket), `429` with `Retry-After` (Module 03, Q33).
- Load shedding: when queue length, CPU or latency passes a threshold, reject lower-priority requests immediately (`503` with `Retry-After`) so the important ones still complete. Examples: shed reporting before payment creation; shed anonymous before authenticated.
- Implementation: concurrency limits (adaptive limiters), bounded queues that reject rather than grow, priority classes at the gateway, and health-based admission control.
- Back-pressure: let queues and consumers signal producers (reactive streams, bounded Kafka consumer queues, `429` from services).
- Autoscaling helps but is slower than a spike; shedding is the immediate defence.
- Test with load tests that push past capacity and check the service degrades predictably instead of collapsing.

**Trade-offs and what can go wrong**
Unbounded queues turn overload into huge latency and memory growth. Shedding without telling clients how to retry causes retry storms.

**Practical check**
Load-test beyond capacity with and without a bounded queue and compare the latency of accepted requests.

**Follow-ups to expect**
- *Which requests are protected?* Revenue and safety critical operations first, defined by product with SRE.
- *Where do you shed?* As early as possible, at the gateway or load balancer.

**60-second answer**
Rate limiting keeps individual clients fair; load shedding keeps the whole service alive by rejecting low-priority work early when demand exceeds capacity. I use bounded queues, priority classes and clear `429` or `503` responses with `Retry-After`.

**Further reading**
- [Using load shedding to avoid overload (AWS)](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/)

### Q92 [architect] A ledger service is down and the breaker is open. May the payment service return a fallback "success"?
qid: jcq-092
tags: j2ee-cqrs, resilience, fallback, payments
objective: design

**Start here: the concepts**
A fallback is a deliberate degraded behaviour. For reads, a cached or default value can be acceptable. For money-moving writes, pretending to succeed is never acceptable.

**What the interviewer is checking**
Judgement about correctness over availability for financial writes.

**How I answer it**
- Context: a payment must be posted to the ledger and the ledger service is unavailable.
- Never return a fake success or claim funds moved. A false success is worse than a visible failure.
- Option 1: fail fast with `503 Service Unavailable` and `Retry-After`, with an idempotency key so the client can retry safely.
- Option 2: accept the request into a durable queue or outbox, return `202 Accepted` with a status resource and a `PENDING` state, and process when the ledger recovers; the customer sees "processing", not "completed".
- Make the pending state honest in the UI, send a notification when it completes or fails, and set a maximum age after which the payment is cancelled and any hold released.
- For reads (balance, history), fall back to a cached or read-model value with a visible "as of" time.
- Test the fallback paths and document who is paged when the breaker opens and when the queue depth grows.

**Trade-offs and what can go wrong**
A durable queue with no consumer-lag alerting hides an outage for hours. Holding funds without a timeout traps customer money.

**Practical check**
Open the breaker in a test and assert the API returns `202` with `PENDING`, not `200`, and that the ledger receives the entry exactly once after recovery.

**Follow-ups to expect**
- *Where is a stale fallback fine?* Display data such as exchange-rate indications, with a timestamp.
- *How do you reconcile after recovery?* Match accepted requests with ledger entries and report breaks.

**60-second answer**
For money-moving writes I never fake success. I either fail fast with `503` and `Retry-After`, or durably accept the request as pending with `202` and a status resource, process it on recovery and reconcile. Reads can fall back to cached data with an "as of" time.

**Further reading**
- [Graceful degradation](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/)

### Q93 [senior] In what order do Resilience4j decorators apply, and how do you configure them for one client call?
qid: jcq-093
tags: j2ee-cqrs, resilience, resilience4j
objective: coding

**Start here: the concepts**
When several decorators wrap one call, the order decides behaviour. In Spring Boot's annotations the default aspect order is Retry on the outside, then CircuitBreaker, RateLimiter, TimeLimiter and Bulkhead closest to the call.

**What the interviewer is checking**
That you know the order and its consequences, and how to configure each part.

**How I answer it**
- Context: a payment gateway client with all the protections.
- Order (outermost to innermost): `Retry` then `CircuitBreaker` then `RateLimiter` then `TimeLimiter` then `Bulkhead` then the call. So each retry attempt passes through the breaker (the open breaker stops retries) and the bulkhead guards the real call.
- Configure in `application.yml` under `resilience4j.*` with named instances: `circuitbreaker.instances.paymentGateway` (window 10, failure rate 50, wait 30s), `retry.instances.paymentGateway` (max attempts 3, backoff with jitter), `bulkhead.instances.paymentGateway` (max concurrent 20), `timelimiter.instances.paymentGateway` (timeout 2s).
- Fallback methods must match the signature plus an exception parameter; select fallbacks by exception type.
- Observe through Actuator endpoints and Micrometer metrics for each pattern, and alert on breaker state, bulkhead rejections and retry counts.
- Test with failure injection: stubs that fail, hang or slow down.
- Keep annotations on a bean called through its proxy (the same self-invocation rule as `@Transactional`).

**Trade-offs and what can go wrong**
Reordering decorators changes semantics: a retry inside the breaker counts several attempts as one outcome. A fallback that swallows every exception hides failures from the breaker's metrics.

**Practical check**
Write a test that makes the stub fail three times and assert three attempts, then an open breaker on the fourth call.

**Follow-ups to expect**
- *Custom order?* Set `resilience4j.*.aspect-order` properties when you need a different one.
- *Functional style?* `Decorators.ofSupplier(...)` makes the order explicit in code.

**60-second answer**
By default Retry wraps CircuitBreaker, which wraps RateLimiter, TimeLimiter and Bulkhead around the call. I configure each per dependency with timeouts, a breaker, a small bulkhead and limited retries, add typed fallbacks and test with injected failures.

**Further reading**
- [Resilience4j Spring Boot](https://resilience4j.readme.io/docs/getting-started-3)

### Q94 [senior] What is a cache stampede or thundering herd, and how do you prevent it?
qid: jcq-094
tags: j2ee-cqrs, resilience, caching
objective: debugging

**Start here: the concepts**
A stampede happens when many requests miss a cache or retry at the same moment and all hit the backend together.

**What the interviewer is checking**
Several concrete mitigations and the link to retries.

**How I answer it**
- Context: a popular exchange-rate entry expires and thousands of requests recompute it against the database at once.
- Request coalescing (single flight): only one caller recomputes; others wait for its result (Caffeine's `LoadingCache`, Spring's `@Cacheable(sync = true)`).
- Staggered expiry: add random jitter to TTLs so keys do not all expire together.
- Refresh ahead and stale-while-revalidate: serve the old value while a background task refreshes it.
- Negative caching for missing keys, with a short TTL, to avoid repeated misses for the same absent key.
- Protect the backend with a bulkhead or rate limiter so a miss storm cannot overload it.
- For retries after an outage use exponential backoff with jitter (Q88) and, on the server side, warm caches before taking traffic.
- Redis: use a short lock (`SET key value NX PX`) for recomputation with a fallback when the lock holder dies.

**Trade-offs and what can go wrong**
Locks without expiry deadlock on a crash. Serving stale data must be acceptable for the use case; money balances are not.

**Practical check**
Hit a cold cache with 500 concurrent requests and count backend calls with and without `sync = true`.

**Follow-ups to expect**
- *Local or distributed cache?* Local is fastest but per instance; use Redis for shared state and consistency across replicas.
- *Cache invalidation?* Prefer TTL plus event-driven invalidation for known changes.

**60-second answer**
I coalesce concurrent loads, add jitter to TTLs, refresh ahead or serve stale while revalidating, cache negative results briefly and protect the backend with limits. For retries I use backoff with jitter.

**Further reading**
- [Spring Cache abstraction](https://docs.spring.io/spring-framework/reference/integration/cache.html)

### Q95 [architect] How do you test resilience before production does it for you?
qid: jcq-095
tags: j2ee-cqrs, resilience, testing
objective: design

**Start here: the concepts**
Resilience settings are hypotheses. You verify them by injecting failures and watching the system behave as designed.

**What the interviewer is checking**
A progression from unit-level to production-like experiments.

**How I answer it**
- Context: a team has configured breakers and retries and has never seen them fire.
- Component tests: stubs (WireMock, Toxiproxy) that return errors, delay responses, drop connections and send malformed data; assert breaker state, fallback behaviour and metrics.
- Integration tests with Testcontainers: stop the database or broker container, restore it and assert recovery without manual intervention.
- Load tests (k6, Gatling) that exceed capacity to validate shedding, bulkheads and autoscaling.
- Chaos experiments in a staging environment first: kill pods, add latency, cut a dependency; define a steady-state hypothesis and a blast-radius limit before starting (Chaos Mesh, Litmus, AWS FIS).
- Game days with the on-call team: practise detection, runbooks and rollback.
- Runbooks and alerts: each failure mode has a symptom, a dashboard, an owner and a documented action.
- After incidents, write the failure as a regression test.

**Trade-offs and what can go wrong**
Chaos in production without guardrails causes real incidents. Tests that only check the happy path give false confidence.

**Practical check**
Write a Toxiproxy-based test that adds five seconds of latency and verify the timeout, the breaker and the fallback.

**Follow-ups to expect**
- *What do you measure?* Error rate, latency percentiles, recovery time and the number of manual interventions.
- *How do you avoid harm?* Start small, run in a non-production environment and have an abort switch.

**60-second answer**
I inject faults at each level: stubs and Toxiproxy in tests, container kill tests with Testcontainers, overload tests, staged chaos experiments with a hypothesis and a blast radius, and game days with runbooks. Every incident becomes a regression test.

**Further reading**
- [Principles of Chaos Engineering](https://principlesofchaos.org/)

### Q96 [senior] Design a resilient payment microservice that applies all the patterns.
qid: jcq-096
tags: j2ee-cqrs, resilience, payments, design
objective: design

**Start here: the concepts**
Resilience is layered. Each layer handles a different failure, and none replaces correct business design such as idempotency.

**What the interviewer is checking**
Coherence: which pattern protects against which failure, in what order, with honest limits.

**How I answer it**
- Context (hypothetical): a payment service calling a card gateway, a fraud service and a ledger, behind an API gateway.
- Edge: gateway rate limit per merchant, TLS and token validation, request size limits, correlation id.
- Idempotency on every payment write (Module 03, Q29) so retries by clients and by the platform are safe.
- Outbound calls: timeout (2 s for the gateway), retry (two or three attempts, backoff with jitter, idempotent calls only), circuit breaker (50% over a window of 10, 30 s open), bulkhead per dependency (gateway 20, fraud 10), in that order (Q93).
- Fallbacks by criticality: fraud service down, apply a documented risk policy (hold for review) rather than approve blindly; gateway down, return `503` or accept as `PENDING` in a durable queue (Q92).
- Data: transactional outbox for events (Module 06, Q69), idempotent consumers (Q77), dead letter handling and replay.
- Platform: readiness and liveness probes, graceful shutdown, multiple replicas across zones, autoscaling on lag and latency, pod disruption budgets.
- Operations: traces by payment id, metrics for each pattern, alerts on breaker open, DLT growth, retry rate and saturation, runbooks, chaos tests (Q95).

**Trade-offs and what can go wrong**
Every added layer adds configuration to tune and a way to misbehave. Prefer the simplest set that handles the failures you have evidence for.

**Practical check**
List five failures (slow gateway, fraud outage, duplicate request, broker down, database failover) and name the pattern, the setting and the user-visible outcome for each.

**Follow-ups to expect**
- *How do you prove it works?* Fault-injection tests and game days.
- *What about multi-region?* Active-passive failover with replicated data and a clear RPO and RTO.

**60-second answer**
Rate-limit at the edge, make writes idempotent, wrap each dependency in retry, breaker, bulkhead and timeout in the right order, choose honest fallbacks (pending or `503`, never fake success), use an outbox and idempotent consumers, add probes, graceful shutdown and tracing, and prove it with fault injection.

**Further reading**
- [Resilience4j documentation](https://resilience4j.readme.io/docs/getting-started)
