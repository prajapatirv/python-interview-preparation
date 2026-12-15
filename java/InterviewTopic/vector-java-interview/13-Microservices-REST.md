# Module 13 — Microservices and REST (P0)

Hypothetical interview exercises. Documentation: [Microservices patterns (Richardson)](https://microservices.io/patterns/index.html) · [Resilience4j](https://resilience4j.readme.io/docs/getting-started) · [RFC 9110 HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110).

### Q191 [senior] Monolith, modular monolith or microservices: how do you decide, and when would you not use microservices?
qid: vector-java-191
tags: vector, microservices
objective: comparison

**Start here: the concepts**
Microservices split an application into independently deployable services owned by teams. They solve organisational and scaling problems at the cost of distributed-system complexity.

**What the interviewer is checking**
Maturity: an answer that includes the costs and the cases against.

**How I answer it**
- Start with a well-structured modular monolith: clear module boundaries, one deployable, one database schema per module, enforced dependencies.
- Move to services when there is a real force: independent scaling, independent release cadence for separate teams, different technology needs, fault isolation or regulatory separation.
- Costs: network failure, latency, distributed transactions and eventual consistency, versioned contracts, observability, deployment pipelines per service, operational overhead.
- Do not use microservices when the team is small, the domain is not understood, boundaries keep changing, or the data is tightly transactional across the proposed services.
- Decompose by bounded context (DDD), not by technical layer; avoid a "distributed monolith" where services must deploy together.
- Strangler fig: carve out one capability at a time behind the same API.
- For the practice app: certificates or notifications are plausible first extractions because they are asynchronous and loosely coupled.

**Trade-offs and what can go wrong**
Premature splitting multiplies failure modes. A shared database between services recreates tight coupling.

**Practical check**
List three candidate services in the learning system and for each answer: owns which data, which events it publishes, what breaks if it is down.

**Follow-ups to expect**
- *What is a distributed monolith?* Services that cannot be changed or deployed independently.
- *How do you share reference data?* Via APIs, events and local read models, not a shared table.

**60-second answer**
I begin with a modular monolith and extract services only for real scaling, team or isolation needs, around bounded contexts with their own data. I avoid microservices for small teams, unclear domains or tight transactions.

**Further reading**
- [Monolith first (Fowler)](https://martinfowler.com/bliki/MonolithFirst.html)

### Q192 [senior] Design REST resources, status codes and idempotency for a learner-enrolment API, including versioning and backward compatibility.
qid: vector-java-192
tags: vector, microservices, rest
objective: design

**Start here: the concepts**
Safe methods do not change state; idempotent methods can be repeated with the same effect. Clients and gateways retry, so the contract must tolerate it.

**What the interviewer is checking**
Correct HTTP semantics and a compatibility policy (complements Q139).

**How I answer it**
- GET safe and idempotent; PUT and DELETE idempotent; POST not idempotent by default; PATCH depends on the semantics.
- Make POST safe to retry with an `Idempotency-Key` header stored with a unique constraint; return the original result on a repeat.
- Status codes: 200, 201 with `Location`, 202 for accepted asynchronous work with a status resource, 204, 400, 401, 403, 404, 409, 412 (If-Match failed), 422, 429 with `Retry-After`, 500, 502, 503, 504.
- Versioning: URI (`/v1`) is simplest; media-type versioning is purer; choose one and document it. Additive changes (new optional fields, new endpoints) are compatible; removing or retyping a field or changing semantics is breaking.
- Tolerant reader: clients ignore unknown fields; servers ignore unknown request fields only by policy.
- Deprecation: announce, add `Deprecation`/`Sunset` headers, monitor usage by version, remove after the window.
- Contract tests (Spring Cloud Contract or Pact) catch breaking changes in CI.

**Trade-offs and what can go wrong**
Silent behaviour changes under the same version are breaking even if the schema is unchanged. Idempotency keys need a retention policy.

**Practical check**
Replay the same POST with the same key twice and assert one row and the same response body.

**Follow-ups to expect**
- *PUT versus POST for create?* PUT when the client chooses the ID; POST when the server assigns it.
- *What does 202 mean?* The request is accepted but not completed.

**60-second answer**
Resources and verbs follow HTTP semantics, POST gets idempotency keys, additive changes keep compatibility, breaking changes need a new version and deprecation window, and contract tests guard the API.

**Further reading**
- [Idempotency-Key header draft](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)

### Q193 [senior] Timeouts, retries, jitter, circuit breaker, bulkhead, rate limiting: how do they fit together in one service-to-service call?
qid: vector-java-193
tags: vector, microservices, resilience
objective: design

**Start here: the concepts**
Each pattern limits a different failure: slow calls, transient errors, repeated failure, resource contention and overload.

**What the interviewer is checking**
Ability to set a budget and avoid retry storms (builds on Q102 and Q159).

**How I answer it**
- Timeout budget: the caller's overall deadline must exceed the sum of attempts, and each downstream timeout must be shorter than the caller's, otherwise work continues for abandoned requests.
- Retry only idempotent calls on transient failures with exponential back-off and full jitter, capped attempts, and a retry budget (for example no more than 10% extra load).
- Circuit breaker around the client; when open, fail fast with a defined fallback or error.
- Bulkhead: separate concurrency limits per downstream so one slow service cannot consume all threads.
- Rate limiting: protect yourself from callers (429) and respect others' limits.
- Retries at multiple layers multiply (3 attempts at each of 3 layers is 27 calls); retry at one layer only.
- Observability: counters for attempts, open circuits, rejections; trace spans per attempt.

**Trade-offs and what can go wrong**
Aggressive retries turn a brownout into an outage. Fallbacks that return stale data need explicit business approval.

**Practical check**
Compute the worst-case latency and call amplification for 3 retries across 3 layers and write the numbers down.

**Follow-ups to expect**
- *What is a retry storm?* Many clients retrying simultaneously against a recovering service.
- *Where do deadlines propagate?* In a header or gRPC deadline so downstream work stops when the caller gives up.

**60-second answer**
Consistent timeouts within a deadline budget, retry only idempotent transient failures with jitter at a single layer, circuit breakers and bulkheads per dependency, rate limits at the edge and metrics for each.

**Further reading**
- [Timeouts, retries and backoff with jitter (AWS Builders' Library)](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

### Q194 [senior] Distributed transactions: explain Saga (choreography versus orchestration) and the outbox pattern with an enrolment-and-certificate example.
qid: vector-java-194
tags: vector, microservices, messaging
objective: design

**Start here: the concepts**
Without a shared database transaction, a business process spans services as a sequence of local transactions with compensating actions (a Saga). The outbox pattern makes "update the database and publish an event" reliable.

**What the interviewer is checking**
Understanding of failure windows and consistency models.

**How I answer it**
- The dual-write problem: saving a completion and sending a message are two systems; a crash between them loses or duplicates the event.
- Outbox: write the business row and an `outbox` row in the same local transaction; a relay (poller or CDC such as Debezium) publishes outbox rows to Kafka or RabbitMQ and marks them sent; delivery is at least once.
- Consumers must be idempotent: store processed message IDs with a unique constraint, or make the operation naturally idempotent.
- Saga choreography: services react to events (`CompletionRecorded` triggers certificate issuance, then `CertificateIssued` triggers notification); simple, but flow is implicit.
- Saga orchestration: a coordinator (workflow engine or service) calls steps and compensations explicitly; easier to reason about and monitor.
- Compensation: undo business effects (revoke certificate), which is not always a perfect inverse; design pending states.
- Accept eventual consistency and expose status to users.

**Trade-offs and what can go wrong**
Outbox relay lag, poison messages and ordering across partitions need handling (partition key by aggregate ID). Two-phase commit across services is usually avoided for availability reasons.

**Practical check**
Simulate a crash after the business commit but before publish, restart and confirm the relay still publishes exactly one logical event with an idempotent consumer.

**Follow-ups to expect**
- *Exactly-once?* Practically at-least-once delivery plus idempotent processing.
- *Where does the outbox table live?* In the same database as the business data.

**60-second answer**
Use local transactions, an outbox to publish events reliably, idempotent consumers to handle duplicates and a Saga (usually orchestrated for complex flows) with compensations. Consistency is eventual and visible in status fields.

**Further reading**
- [Transactional outbox pattern](https://microservices.io/patterns/data/transactional-outbox.html)

### Q195 [senior] Kafka or RabbitMQ: delivery guarantees, DLQ, ordering and duplicate handling for a notification pipeline.
qid: vector-java-195
tags: vector, microservices, messaging
objective: comparison

**Start here: the concepts**
Both move messages asynchronously. Kafka is a partitioned, replicated log with consumer-managed offsets; RabbitMQ is a broker with queues, exchanges and acknowledgements.

**What the interviewer is checking**
Correct guarantees and failure handling, not product trivia.

**How I answer it**
- Kafka: ordering per partition (choose a key such as learner ID), consumer groups for scaling, replay by offset, retention; settings: producer `acks=all`, `enable.idempotence=true`, consumer `enable.auto.commit=false`, commit offsets after processing.
- RabbitMQ: queue per consumer type, per-message acks, prefetch, dead-letter exchange (DLX), TTL and routing flexibility; ordering holds per queue with a single consumer.
- Delivery semantics: at-most-once (commit before processing, may lose), at-least-once (process then commit, may duplicate), exactly-once only within Kafka transactions end to end.
- Duplicates are normal: idempotent handlers using a processed-ID table or natural keys; notifications use a unique `(learner, event, channel)` constraint.
- Failures: bounded retries with back-off (retry topics/queues), then a dead-letter topic or queue with alerting and a replay tool.
- Poison messages must not block a partition forever; classify errors as retriable or not.
- Monitor consumer lag, DLQ depth, processing time and rebalance frequency.

**Trade-offs and what can go wrong**
Auto-commit before processing loses messages on crash. Slow consumers trigger rebalances if they exceed `max.poll.interval.ms`.

**Practical check**
Process a message, crash before commit and show the redelivery; then make the handler idempotent and show a single notification.

**Follow-ups to expect**
- *Kafka for tasks or events?* Events and streams; RabbitMQ often fits task queues and complex routing.
- *How do you replay a DLQ?* Fix the cause, then re-publish with a tool and keep the original IDs.

**60-second answer**
Kafka for ordered, replayable streams with consumer-managed offsets, RabbitMQ for flexible routing and task queues. Either way delivery is at-least-once, handlers are idempotent, failures go to bounded retry then a monitored DLQ.

**Further reading**
- [Kafka delivery semantics](https://kafka.apache.org/documentation/#semantics)

### Q196 [senior] API gateway, service discovery and central configuration: what do they do and what replaces Spring Cloud on AWS or Kubernetes?
qid: vector-java-196
tags: vector, microservices, infrastructure
objective: concept

**Start here: the concepts**
A gateway is the single entry point for clients; discovery lets services find each other; central configuration externalises settings.

**What the interviewer is checking**
Concepts first, tools second, and awareness that platforms often provide them.

**How I answer it**
- Gateway responsibilities: routing, authentication offloading, rate limiting, TLS, request transformation, CORS, observability; Spring Cloud Gateway, AWS API Gateway, an ALB or Envoy-based mesh gateway.
- Service discovery: client-side (Eureka with Spring Cloud LoadBalancer) or platform-provided (Kubernetes Services and DNS, AWS Cloud Map, ECS service discovery).
- Central config: Spring Cloud Config, Consul, Kubernetes ConfigMaps and Secrets, AWS Parameter Store and Secrets Manager.
- Service mesh (Istio, Linkerd, App Mesh): mTLS, retries and traffic shifting outside application code.
- The gateway should not hold business logic; keep it thin to avoid a new monolith.
- Authentication at the gateway does not remove the need for authorisation in services (zero trust).
- Health checks and graceful shutdown tie into discovery.

**Trade-offs and what can go wrong**
A gateway is a single point of failure unless replicated. Centralised config changes without versioning can break many services at once.

**Practical check**
Describe how a request moves from the internet to a service on ECS: DNS, load balancer, gateway, discovery and the service, and label the failure points.

**Follow-ups to expect**
- *Do I still need Eureka on Kubernetes?* Usually no; the platform provides discovery.
- *Client-side versus server-side load balancing?* The client picks an instance versus a load balancer proxy.

**60-second answer**
Gateway for edge concerns, discovery for locating instances, central config for settings, and on Kubernetes or ECS the platform often provides discovery and config, so I avoid duplicating it with Spring Cloud unless needed.

**Further reading**
- [Spring Cloud Gateway](https://docs.spring.io/spring-cloud-gateway/reference/)

### Q197 [senior] Distributed tracing, correlation IDs and logging across services: how do you debug a failed request that touched five services?
qid: vector-java-197
tags: vector, microservices, observability, debugging
objective: debugging

**Start here: the concepts**
A trace follows one request across services using propagated identifiers. Logs and metrics are linked to the trace by ID.

**What the interviewer is checking**
A practical flow from a customer report to root cause.

**How I answer it**
- Get an identifier: the customer's request ID or the trace ID returned in the error response (Q98).
- Search centralised logs by trace ID (CloudWatch Logs Insights, Splunk, Elasticsearch); open the trace in the tracing tool (X-Ray, Jaeger, Tempo, Zipkin) to see spans and durations.
- Identify the failing span: error tag, timeout, long wait for a pool, an upstream retry.
- Check service metrics at that time: error rate, latency, saturation, deploy events.
- Propagation: W3C `traceparent` headers on HTTP, trace context in Kafka headers, MDC for log correlation, and in async code explicit context propagation.
- Sampling: keep all error traces or tail-based sampling so failures are not sampled away.
- Fix, then add a metric, an alert or a test that would have caught it.

**Trade-offs and what can go wrong**
Missing propagation in a message hop breaks the trace chain. Logging every payload bloats cost and leaks data.

**Practical check**
Pass a trace ID through two Boot services and a Kafka message in a local demo and confirm the same ID appears in all logs.

**Follow-ups to expect**
- *What is a span?* One unit of work with start, duration and tags inside a trace.
- *Correlation ID versus trace ID?* The trace ID is standardised and carries span context; a correlation ID is a simpler custom identifier.

**60-second answer**
Start from the trace or request ID, view the trace to find the failing span, correlate logs and metrics at that time, fix and add alerting. I ensure propagation through HTTP, messages and async code.

**Further reading**
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)

### Q198 [senior] Backward-compatible contracts and consumer-driven contract testing: how do you avoid breaking clients?
qid: vector-java-198
tags: vector, microservices, testing, rest
objective: design

**Start here: the concepts**
A contract describes what consumers rely on. Consumer-driven contracts let consumers publish expectations that the provider verifies on every build.

**What the interviewer is checking**
Practical processes beyond "be careful".

**How I answer it**
- Rules for safe change: add optional fields; never remove or rename a field without a new version; do not change types, formats or enum meanings; add enum values only if clients tolerate unknowns.
- Consumer tests (Pact or Spring Cloud Contract) generate contract files; the provider's pipeline replays them against the running service and fails if a consumer's expectation breaks.
- Schema checks: an OpenAPI diff tool in CI flags breaking changes; JSON Schema or Avro compatibility rules for events.
- Event contracts: schema registry with backward or full compatibility mode; consumers ignore unknown fields.
- Rollout order: deploy the provider supporting both old and new first, then migrate consumers, then remove the old behaviour.
- Observability of usage: log which clients call deprecated fields.
- During REST rewrites, record real requests and responses from the old system and replay them against the new one (golden master).

**Trade-offs and what can go wrong**
Contracts only cover what consumers declared; unknown consumers can still break. Version proliferation increases maintenance.

**Practical check**
Rename a field in a test provider and watch the contract verification fail before merge.

**Follow-ups to expect**
- *Consumer-driven versus provider-driven?* The first reflects actual use; the second documents the provider's intent.
- *How do you version Kafka events?* Schema registry compatibility and optional fields.

**60-second answer**
Make only additive changes within a version, check OpenAPI or schema diffs in CI, use consumer-driven contract tests and roll out provider first, consumers second, removal last. Replay recorded traffic for rewrites.

**Further reading**
- [Pact documentation](https://docs.pact.io/)

### Q199 [senior] Scaling and data patterns: database per service, CQRS, caching and read replicas: when do they help?
qid: vector-java-199
tags: vector, microservices, scaling, database
objective: design

**Start here: the concepts**
Each pattern trades consistency or complexity for scalability or independence. Choose from a measured bottleneck.

**What the interviewer is checking**
Evidence-driven scaling decisions (supports the 100 to 600 TPS style scenario).

**How I answer it**
- First measure: find the bottleneck (CPU, pool, query, downstream, lock) before adding architecture.
- Scale stateless services horizontally behind a load balancer; the database is usually the bottleneck.
- Read replicas offload reads but add replication lag; route only lag-tolerant reads and avoid reading your own writes from a replica.
- Caching reduces repeat reads; define invalidation and tenant-aware keys.
- CQRS separates write and read models; a denormalised read store updated from events serves heavy queries; adds eventual consistency and operational work.
- Database per service gives autonomy but removes joins and transactions across services; use APIs, events and read models.
- Partitioning or sharding for very large tables when single-node limits are reached; choose a key that avoids hot spots.
- Back-pressure, queues and load shedding protect the system during spikes.

**Trade-offs and what can go wrong**
Premature CQRS or sharding multiplies complexity. A cache can hide load that disappears when it expires (cache stampede).

**Practical check**
Take a 100 TPS service and calculate what is needed for 600 TPS: connections, instances, query efficiency, and which step is the first to fail.

**Follow-ups to expect**
- *Replication lag symptom?* A user saves data, then reads and does not see it.
- *Little's Law?* Concurrency = throughput × latency; it sizes pools.

**60-second answer**
Measure first, scale stateless tiers horizontally, tune queries and indexes, add caches and replicas with their staleness trade-offs, and adopt CQRS or sharding only when a measured limit demands it.

**Further reading**
- [CQRS (Microsoft architecture guide)](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)

### Q200 [senior] Handle failure and idempotency in the enrolment POST that timed out after the database committed (extends Q20).
qid: vector-java-200
tags: vector, microservices, rest, debugging
objective: scenario

**Start here: the concepts**
A timeout tells the client nothing about whether the server committed. The only safe retry is one that the server can recognise as a duplicate.

**What the interviewer is checking**
Complete treatment: key design, storage, concurrency and what the client sees.

**How I answer it**
- Client generates a UUID per logical action and sends it as `Idempotency-Key`; retries reuse it.
- Server: in one transaction, insert `(tenant_id, idempotency_key, request_hash, status)` with a unique constraint, then perform the business insert; commit both.
- A duplicate key with the same request hash returns the stored response (same status and body); a duplicate with a different payload returns 422 or 409.
- Concurrent duplicates: the unique constraint makes one win; the other waits or receives 409 `in progress` and retries.
- The enrolment table's own unique constraint on `(tenant_id, learner_id, course_id)` is the final safety net.
- Expire keys after a window (for example 24 hours) with a cleanup job.
- Observability: count replays, conflicts and timeouts; alert on a surge, which indicates upstream latency.
- Fix the root: why did it time out? Add timeouts, check pool and query performance.

**Trade-offs and what can go wrong**
Storing full responses costs space; store enough to rebuild. Keys scoped without a tenant allow cross-tenant collisions.

**Practical check**
Send the same POST concurrently from two threads and assert one enrolment row and two identical successful responses.

**Follow-ups to expect**
- *What if the payload differs but the key matches?* Reject; the key identifies one request.
- *Is a natural key enough?* Often yes for enrolments; the idempotency key helps generic endpoints.

**60-second answer**
The client reuses an idempotency key, the server stores it with a unique constraint in the same transaction as the business write and returns the original result on replay, with the natural unique constraint as a backstop.

**Further reading**
- [Stripe idempotent requests (design reference)](https://docs.stripe.com/api/idempotent_requests)
