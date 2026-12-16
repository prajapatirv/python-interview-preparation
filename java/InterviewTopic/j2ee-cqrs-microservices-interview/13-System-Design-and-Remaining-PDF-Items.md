# Module 13 — System design scenarios and the remaining PDF items

Hypothetical design exercises. Every figure (TPS, latency budget, sizes) is an illustrative requirement from the source PDF or a worked example, not a measurement of any real system. In an interview, start by clarifying requirements and estimating scale, then design top-down.

### Q136 [architect] Design a high-availability payment processing system: 10,000 TPS, 99.99% uptime, under 200 ms.
qid: jcq-136
tags: j2ee-cqrs, system-design, payments
objective: design

**Start here: the concepts**
Start from the requirements: 10,000 transactions per second, 99.99% availability (about 52 minutes of downtime per year), a 200 ms latency budget and card-data compliance. Then place each concern in a layer.

**What the interviewer is checking**
That you clarify and size before drawing boxes, and tie every component to a requirement.

**How I answer it**
- Context (hypothetical): clients are web, mobile and partner APIs.
- Estimate: 10,000 TPS at 100 ms average service time needs about 1,000 concurrent in-flight requests (Little's law); with headroom for peaks and failures, run many small instances across three availability zones.
- Edge: API gateway for TLS, authentication, rate limiting and routing; WAF and DDoS protection in front.
- Orchestration: a Spring Boot 3 payment service on Java 21 virtual threads, stateless, with idempotency keys on every write (Module 03, Q29).
- Core services: account, fraud, FX, notification and audit services, each owning its data (Module 05, Q49).
- Async backbone: Kafka with three brokers, replication factor 3, `min.insync.replicas=2`, rack-aware placement; events published through a transactional outbox (Module 06, Q69).
- Data: PostgreSQL primary with replicas and automated failover for the ledger; Redis in a highly available setup for idempotency keys, rate-limit counters and cached reference data.
- Resiliency: timeouts, retries with jitter, breakers and bulkheads on every external call (Module 08, Q96), pod disruption budgets, autoscaling on request rate and consumer lag.
- Security: mTLS between services, OAuth2 and JWT for clients, HSM or KMS for card-data keys, tokenisation to keep PAN out of scope (Module 11, Q113).
- Observability: metrics, traces and logs per payment id; alert on error rate and throughput drops.
- Where 99.99% comes from: no single point of failure, multi-zone deployment, fast automated failover, safe deployments and tested recovery (Q95).

**Trade-offs and what can go wrong**
Synchronous cross-service chains multiply latency and reduce availability. A single shared database or a single gateway instance becomes the weakest link.

**Practical check**
Compute the availability of three serial dependencies at 99.9% each (about 99.7%) and say how you would raise it.

**Follow-ups to expect**
- *Multi-region?* Active-passive with a defined RPO and RTO, or active-active with careful conflict handling for the ledger.
- *How do you do hot-key limits?* Partition by account and shard rate-limit counters.

**60-second answer**
I size from the requirement, put a gateway and idempotent stateless services across three zones, use an outbox to Kafka for async work, a replicated PostgreSQL ledger and Redis for idempotency and limits, wrap every external call in resilience patterns and prove it with failure tests.

**Further reading**
- [AWS Well-Architected reliability pillar](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html)

### Q137 [architect] Design real-time fraud detection: 10,000 payments per second, decision in under 50 ms.
qid: jcq-137
tags: j2ee-cqrs, system-design, fraud, kafka
objective: design

**Start here: the concepts**
Fraud scoring sits on the critical path of authorisation, so it has a latency budget. Features are computed from fast stores, and a decision is one of approve, review or block.

**What the interviewer is checking**
A latency budget, the choice of data stores for features, and a feedback loop.

**How I answer it**
- Context (hypothetical): decide in under 50 ms with a very low false-positive rate.
- Budget (example): input handling 5 ms, feature lookup 10 ms, model scoring 20 ms, rules 5 ms, decision 5 ms, about 45 ms in total. State the budget and own it per step.
- Features: velocity counters in Redis (payments per card in the last hour, with TTL), location anomaly (distance from the usual country), device fingerprint match, amount percentile against the customer's history; precompute what you can from a stream (Kafka Streams windows) and look it up at decision time.
- Scoring: a model service (any language) loaded in memory, called over a fast protocol with a strict timeout (about 20 ms at p99) and a default decision on timeout.
- Rules: an explicit rule engine for non-negotiable policies (sanctions, velocity caps) evaluated alongside the model.
- Decision aggregator: combine score and rules into `APPROVE`, `REVIEW` or `BLOCK`, publish the result as an event, and let the payment service proceed only on approval.
- Stores: Redis for hot features, a wide-column or time-series store for history, PostgreSQL for cases and outcomes.
- Feedback: analysts review `REVIEW` cases in a read-model dashboard, confirmed outcomes flow to model retraining, and precision and recall are tracked per segment.
- Failure policy: if scoring is down, apply a documented conservative fallback, never approve blindly (Module 08, Q92).

**Trade-offs and what can go wrong**
Tight budgets leave no room for retries; cap each step and degrade rather than wait. Feature drift makes a model silently worse, so monitor input distributions.

**Practical check**
Write the latency budget table and say which step you would cut first if the total reached 70 ms.

**Follow-ups to expect**
- *Where does it run?* Close to the payment service to avoid network hops.
- *Explainability?* Keep reason codes with each decision for analysts and regulators.

**60-second answer**
A budgeted pipeline: stream-computed features in Redis, a fast model call with a timeout and a default, a rules engine, a decision event, analyst review through a read model, a feedback loop for retraining and a conservative fallback when scoring fails.

**Further reading**
- [Kafka Streams documentation](https://kafka.apache.org/documentation/streams/)

### Q138 [architect] Design an international payment system using SWIFT and ISO 20022.
qid: jcq-138
tags: j2ee-cqrs, system-design, payments, iso-20022
objective: design

**Start here: the concepts**
An international payment passes through validation, screening, FX, message generation, network delivery, tracking and settlement, across organisations with their own cut-offs and statuses.

**What the interviewer is checking**
A staged flow with compliance, idempotency, status tracking and reconciliation, not a single call.

**How I answer it**
- Context (hypothetical): a customer submits `POST /payments/international`.
- Step 1: validate input (limits, IBAN structure and checksum, beneficiary data) and require an idempotency key.
- Step 2: synchronous sanctions screening with a short deadline; high-risk results go to manual review.
- Step 3: obtain and lock an FX quote with an expiry (Module 11, Q118).
- Step 4: AML checks asynchronously through Kafka with a callback; the payment stays `PENDING_COMPLIANCE` until cleared.
- Step 5: approval for high-value payments through maker-checker (Module 11, Q115).
- Step 6: an anti-corruption layer builds the ISO 20022 message (`pacs.008`) and keeps the end-to-end unique reference (UETR) that identifies the payment across the chain (Module 05, Q48).
- Step 7: send through the network connector (API or message-queue based) with timeouts, retries by UETR (so a resend is safe) and an outbox.
- Step 8: track status updates from the network, store them as events and push to the customer by server-sent events (Module 09, Q103).
- Step 9: settlement and reconciliation: match confirmations by UETR, amount and value date, route exceptions (Module 11, Q117).
- Cross-cutting: per-currency cut-off times, regulatory reports from projections, full audit trail from events (Module 06, Q70).

**Trade-offs and what can go wrong**
Resending without a stable reference can pay twice. Cut-off times and holidays make "same day" a business rule that must be configuration, not code.

**Practical check**
Draw the state machine from `RECEIVED` to `COMPLETED` or `FAILED` with the event and compensation for each transition.

**Follow-ups to expect**
- *Where do you store raw messages?* Immutable storage with checksums for audit.
- *What if the network is down at cut-off?* Queue durably and tell the customer the expected execution date.

**60-second answer**
A staged, event-driven flow: validate with an idempotency key, screen, lock FX, run AML asynchronously, approve with maker-checker, build the ISO 20022 message through an anti-corruption layer with a stable UETR, send with safe retries, track status events and reconcile.

**Further reading**
- [ISO 20022](https://www.iso20022.org/)

### Q139 [architect] Design a Kafka-based settlement system with end-of-day batch processing.
qid: jcq-139
tags: j2ee-cqrs, system-design, kafka, batch
objective: design

**Start here: the concepts**
Settlement combines a continuous stream of payment events with a daily cut-off that produces an authoritative result. The design keeps both consistent.

**What the interviewer is checking**
How batch and stream fit together, correctness of totals and restartability.

**How I answer it**
- Context (hypothetical): payments flow all day; at the cut-off the system computes net positions per counterparty and settles.
- Stream side: payment events go to a topic keyed by account or counterparty; a Kafka Streams job maintains running totals per counterparty and per currency in a state store.
- Cut-off: a marker event (or a scheduler that writes one) closes the settlement window; events after it belong to the next window. Use event time and a grace period for late events.
- Batch side: a Spring Batch job (or Streams punctuation) takes the window's data, computes the final netting, writes settlement instructions and a control report. The job is idempotent by settlement date and restartable (Module 02, Q21).
- Controls: totals from the streaming aggregate must equal totals recomputed from the source ledger; mismatches stop the run and alert.
- Output: settlement instructions go out through an outbox, and confirmations come back as events to update status and feed reconciliation.
- Failure handling: re-run safely for the same date; late events after close create adjustment entries, not edits.
- Retention: keep the window's events and results for the regulatory period in an archive (Module 07, Q83).

**Trade-offs and what can go wrong**
Streaming totals can drift from the ledger if events are lost or reordered, so the reconciliation check is the safety net. Time-zone and daylight-saving mistakes shift cut-offs.

**Practical check**
Replay a day's events twice and confirm identical settlement output.

**Follow-ups to expect**
- *Why not pure batch?* Streaming gives intraday visibility and exposure limits.
- *Why not pure streaming?* A regulated cut-off needs a closed, auditable set.

**60-second answer**
Keyed events feed streaming aggregates, a cut-off marker closes the window with a grace period, an idempotent restartable batch job produces the final netting and instructions, controls compare streaming totals with the ledger, and late events become adjustments.

**Further reading**
- [Kafka Streams windowing](https://kafka.apache.org/documentation/streams/developer-guide/dsl-api.html#windowing)

### Q140 [senior] How do you implement observability: logs, metrics and traces?
qid: jcq-140
tags: j2ee-cqrs, ci-cd, observability
objective: design

**Start here: the concepts**
Observability is the ability to understand what a system is doing from its outputs. The three signals are metrics (numbers over time), logs (events) and traces (a request's path).

**What the interviewer is checking**
How the signals work together and how alerts are designed.

**How I answer it**
- Context: a payment fails intermittently and support needs an answer in minutes.
- Metrics: RED for services (rate, errors, duration) and USE for resources (utilisation, saturation, errors); Micrometer to Prometheus; business metrics such as payments by outcome; dashboards in Grafana.
- Logs: structured JSON to stdout, a consistent schema, trace id and span id in the MDC, a business id (payment id), levels used consistently, masked sensitive data, shipped by the platform to a central store (ELK or similar).
- Traces: OpenTelemetry or Micrometer Tracing with W3C context across HTTP and Kafka (Module 05, Q55).
- Alerts: based on symptoms and service-level objectives (error rate, latency percentile, burn rate), not every cause; each alert has a runbook and an owner.
- Workflow: alert on a metric, find the failing path in traces, read the matching logs by trace id.
- Cost control: sampling, retention policies and limits on label cardinality.
- Health: liveness and readiness (Module 02, Q16), synthetic checks and dependency dashboards.

**Trade-offs and what can go wrong**
Too many alerts cause fatigue. Unstructured logs and missing correlation ids make triage slow.

**Practical check**
Pick one failed request, start from the metric spike and reach the exact log line using only the trace id.

**Follow-ups to expect**
- *Percentiles or averages?* Percentiles; averages hide tail latency.
- *What is an SLO?* A target for a service-level indicator, such as 99.9% of requests under 300 ms.

**60-second answer**
RED and USE metrics for alerting, structured correlated logs for detail and distributed traces for the path, tied together by trace and business ids, with SLO-based alerts, runbooks and controlled cost.

**Further reading**
- [Google SRE book: monitoring](https://sre.google/sre-book/monitoring-distributed-systems/)

### Q141 [senior] Design a Kafka payment-event architecture with ordering guarantees and safe offset management.
qid: jcq-141
tags: j2ee-cqrs, system-design, kafka, ordering
objective: design

**Start here: the concepts**
Ordering is per partition, so the key choice defines what is ordered. Offsets record progress, so when they are committed decides what is repeated or lost.

**What the interviewer is checking**
A coherent topic and consumer design linking keys, partitions, commits and idempotency.

**How I answer it**
- Context (hypothetical): payment lifecycle events must reach several services in order per payment.
- Topics: `payment.events` keyed by payment id for lifecycle events, and `account.events` keyed by account id where per-account order matters. Pick partition counts from throughput and the consumer parallelism you need (Module 07, Q71).
- Producer: idempotent, `acks=all`, events written through the outbox so publish is atomic with the state change (Module 06, Q69).
- Consumers: one group per service; process each partition sequentially; handlers are idempotent (Module 07, Q77) and tolerate old versions using an event version.
- Offsets: disable auto commit; commit after the handler's transaction commits. If the process crashes between the commit of the database transaction and the offset, the record is redelivered and the inbox table absorbs it. Commit per batch for throughput.
- Errors: bounded retries then a dead letter topic; use blocking retries where order matters (Module 07, Q76).
- Rebalancing and lag: cooperative assignor, static membership and lag alerts (Module 07, Q74 and Q75).
- Evolution: Schema Registry with compatibility rules (Module 07, Q78).

**Trade-offs and what can go wrong**
Committing offsets before processing loses messages on a crash; processing before committing duplicates them, so idempotency is mandatory. A hot payment id or account id concentrates load.

**Practical check**
Kill the consumer between processing and offset commit and prove the redelivered record changes nothing.

**Follow-ups to expect**
- *Do transactions help?* Only for Kafka-to-Kafka steps (Module 07, Q72).
- *How do you reprocess after a bug?* Reset the consumer group offsets to a timestamp, with idempotent handlers.

**60-second answer**
Key by payment or account id, write events through an outbox, consume per partition with idempotent handlers, commit offsets after the transaction, retry with bounded backoff to a dead letter topic and manage rebalances and lag explicitly.

**Further reading**
- [Kafka consumer offsets](https://kafka.apache.org/documentation/#impl_offsettracking)

### Q142 [mid] How would you build a real-time dashboard with charts using Angular signals?
qid: jcq-142
tags: j2ee-cqrs, angular, real-time
objective: design

**Start here: the concepts**
A dashboard combines an initial snapshot with a stream of updates. Signals hold the current state and drive the views; a charting library renders it.

**What the interviewer is checking**
State flow, performance under frequent updates and correctness after reconnects.

**How I answer it**
- Context: a customer dashboard with balance, spending by category and recent transactions.
- Data flow: load a snapshot with `HttpClient`, then subscribe to a server-sent events stream; merge updates into signals (`balance`, `transactions`), and derive chart series with `computed`.
- State service: a small injectable service owns the signals and exposes read-only views; components stay presentational and `OnPush` (Module 09, Q100).
- Charts: a library such as Chart.js or ngx-charts; feed it only when the derived series changes, and update datasets in place instead of recreating the chart.
- Throttling: batch incoming updates (for example every 250 to 500 ms) so the chart redraws at a steady rate.
- Reconnect: when the stream drops, retry with backoff, refetch the snapshot, then resume the stream so no events are missed (Module 09, Q103).
- Accessibility and clarity: text alternatives for charts, colour-blind-safe palettes, loading and error states.
- Testing: component tests with fake signals and a mocked event source.

**Trade-offs and what can go wrong**
Redrawing on every event freezes the page. Updating signals with mutated objects does not notify readers; replace them.

**Practical check**
Simulate 200 events per second and verify the screen stays responsive with throttling.

**Follow-ups to expect**
- *Where does the aggregation happen?* On the server for heavy aggregations; the client only formats and draws.
- *Server-side rendering?* Rarely useful for authenticated dashboards.

**60-second answer**
A state service holds signals fed by a snapshot plus a stream, `computed` signals derive chart data, `OnPush` components render, updates are throttled, and reconnects refetch the snapshot before resuming the stream.

**Further reading**
- [Angular signals guide](https://angular.dev/guide/signals)

### Q143 [mid] How do you make HttpClient calls from Angular securely?
qid: jcq-143
tags: j2ee-cqrs, angular, security
objective: concept

**Start here: the concepts**
`HttpClient` is Angular's typed HTTP API built on observables. Security comes from how you configure the transport, authentication and error handling around it.

**What the interviewer is checking**
Practical controls for tokens, cross-origin requests and typing.

**How I answer it**
- Context: a banking front end calling APIs on one or more origins.
- Always HTTPS, with HSTS set by the server; never send credentials over plain HTTP.
- Authentication: attach tokens in an interceptor only for your own API origins (Module 09, Q99); prefer `HttpOnly` cookies through a backend-for-frontend to keep tokens away from JavaScript.
- CSRF: with cookie-based sessions use Angular's built-in XSRF support (`withXsrfConfiguration`) and `SameSite` cookies.
- CORS: configured on the server with explicit origins, methods and headers, not `*` with credentials.
- Typing and validation: type responses with interfaces generated from the OpenAPI contract, and validate untrusted data before use; do not trust the shape.
- Cross-site scripting: Angular escapes templates by default; avoid `innerHTML` and `bypassSecurityTrust*`, and set a strict Content Security Policy.
- Errors: map problem-details responses to user messages without exposing internals; do not log tokens or personal data in the console.
- Resilience: timeouts and cancellation (`takeUntilDestroyed`, `switchMap`) and bounded retry only for safe `GET` requests.

**Trade-offs and what can go wrong**
A permissive CORS setup or a token in `localStorage` exposes accounts to script injection. Typed responses are compile-time only, so runtime validation still matters.

**Practical check**
Try to read the access token from the browser console in your app; if you can, reconsider storage.

**Follow-ups to expect**
- *Observable completion?* `HttpClient` observables complete after one response; still unsubscribe from longer chains.
- *Interceptor order?* Interceptors run in the order provided, and in reverse for responses.

**60-second answer**
HTTPS everywhere, tokens attached only to my origins by an interceptor (or cookies through a BFF), XSRF protection for cookie sessions, strict CORS and CSP, typed and validated responses, safe error mapping and bounded retries.

**Further reading**
- [Angular security](https://angular.dev/best-practices/security)

### Q144 [mid] How do Spring profiles manage environment-specific behaviour, and what must they never do?
qid: jcq-144
tags: j2ee-cqrs, spring-boot, configuration
objective: concept

**Start here: the concepts**
A Spring profile is a named group of beans and properties that is active only in certain environments, selected with `spring.profiles.active`.

**What the interviewer is checking**
Correct use and awareness of the production-safety risks.

**How I answer it**
- Context: the same artifact must run in local, test, staging and production.
- Properties: `application-prod.yml` overrides the base file when the `prod` profile is active; `SPRING_PROFILES_ACTIVE=prod` in the deployment sets it. Multiple profiles combine (`prod,eu-region`), and profile groups define sets.
- Beans: `@Profile("prod")` on a bean or configuration class loads it only there; a `@Profile("test")` stub gateway can replace the real client in tests.
- Safety rule: a mock or test adapter, a permissive security configuration or sample data loader must never be loadable in production. Guard them with `@Profile("!prod")` and with startup checks that fail when a forbidden combination is active.
- Prefer configuration to profile-heavy code: too many profiles create untested combinations. Differences between environments should mostly be values (URLs, pool sizes, credentials), not logic.
- Secrets never live in profile files in Git (Module 02, Q18).
- Tests: `@ActiveProfiles("test")` in `@SpringBootTest`, and prefer Testcontainers over an in-memory database that differs from production.

**Trade-offs and what can go wrong**
A forgotten profile in production runs with defaults that may be unsafe. Profiles that change behaviour make production differ from tests.

**Practical check**
Start the app with the `prod` profile and assert (in a test) that no mock gateway bean exists.

**Follow-ups to expect**
- *Profile versus feature flag?* Profiles are fixed at startup; flags change at runtime.
- *`@Profile("!prod")`?* Active in every profile except `prod`.

**60-second answer**
Profiles select property files and beans per environment through `spring.profiles.active`. I keep differences mostly in values, guard mock adapters out of production, keep secrets elsewhere and test that forbidden beans are absent in `prod`.

**Further reading**
- [Spring profiles](https://docs.spring.io/spring-boot/reference/features/profiles.html)
