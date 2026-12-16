# Module 06 — CQRS and Event Sourcing

Illustrative interview practice. Code is shown only in short fragments. Axon Framework annotations are quoted for the 4.x line (Jakarta namespace from 4.9); verify against the [Axon reference](https://docs.axoniq.io/axon-framework-reference/) for the version you use.

### Q56 [mid] What is CQRS, and when does it make sense (and when is it over-engineering)?
qid: jcq-056
tags: j2ee-cqrs, cqrs
objective: concept

**Start here: the concepts**
CQRS (Command Query Responsibility Segregation) uses separate models for changing state (commands) and reading state (queries). A command expresses intent and returns little; a query returns data and changes nothing.

**What the interviewer is checking**
That you can justify it with a real driver and admit when plain CRUD is better.

**How I answer it**
- Context: an account service where balance and history reads outnumber writes by a large factor, writes need strict validation, and reports need joins across aggregates.
- Write model: normalised, enforces invariants, optimised for consistency. Read model: denormalised views shaped for screens, optimised for speed and scaled independently.
- Good reasons: very different read and write load, complex queries across aggregates, different consistency needs, separate teams or evolution speed, or an event-sourced write side.
- Bad reasons: a simple CRUD service where read and write shapes match. The cost is real: two models, synchronisation, eventual consistency and more moving parts.
- Levels: same database with separate classes (cheap), separate read store fed by events (typical), event sourcing on the write side (heaviest).
- Start with the cheapest level that solves the problem and move up when measurements justify it.

**Trade-offs and what can go wrong**
Eventual consistency surprises users and developers. Projection bugs show wrong data; you need rebuild tools and monitoring of projection lag.

**Practical check**
For one service, list the top five queries and the top five commands; if their shapes and load are similar, CQRS is not justified.

**Follow-ups to expect**
- *Is CQRS the same as event sourcing?* No; they combine well but are independent.
- *Does CQRS require messaging?* Not at the simplest level.

**60-second answer**
CQRS separates the command model, which enforces rules, from the query model, which serves reads. I use it when read and write loads or shapes differ a lot or the domain is event-driven, and avoid it for plain CRUD because it adds eventual consistency and operational cost.

**Further reading**
- [CQRS (Fowler)](https://martinfowler.com/bliki/CQRS.html)

### Q57 [senior] How do you implement CQRS in Spring Boot without a dedicated CQRS framework?
qid: jcq-057
tags: j2ee-cqrs, cqrs, spring-boot
objective: design

**Start here: the concepts**
You can get most of the value with plain Spring: separate code paths, a read-optimised data path and a reliable way to update the read side.

**What the interviewer is checking**
Practical, framework-light design with transaction boundaries.

**How I answer it**
- Context: a Spring Boot service that must scale reads independently and keep write logic clean, without adopting Axon.
- Package structure: `command` (write services, domain entities, validation) and `query` (read-only services, DTO projections). Controllers split into command endpoints (`POST`, `PUT`) and query endpoints (`GET`).
- Read side: Spring Data projections, `@Query` returning DTOs, jOOQ or `JdbcClient`; never return JPA entities from queries. Mark query services `@Transactional(readOnly = true)`.
- Routing reads to a replica: an `AbstractRoutingDataSource` that checks `TransactionSynchronizationManager.isCurrentTransactionReadOnly()` (Q68).
- Synchronising a separate read store: publish domain events from the command side and update the read model with `@TransactionalEventListener(phase = AFTER_COMMIT)` in-process, or through a transactional outbox and Kafka across services (Q69).
- Optionally a thin command bus (a `CommandHandler` interface and a map) to keep controllers free of service knowledge.

**Trade-offs and what can go wrong**
Updating the read model inside the write transaction couples them and slows writes; updating it before commit can show data that later rolls back.

**Practical check**
Build one aggregate with a command service, a query service reading a projection and an after-commit listener that updates the projection.

**Follow-ups to expect**
- *Where does validation sit?* Syntactic checks at the API boundary, business rules inside the aggregate.
- *Do I need separate databases?* Not at first; the same database with separate tables or views is a valid first step.

**60-second answer**
I split command and query packages, use projections or jOOQ with read-only transactions for queries, optionally route reads to a replica, and update separate read stores from events after commit or through an outbox. No framework is required for the first levels of CQRS.

**Further reading**
- [Spring Data projections](https://docs.spring.io/spring-data/jpa/reference/repositories/projections.html)

### Q58 [senior] What is Event Sourcing and how does it combine with CQRS in a payment ledger?
qid: jcq-058
tags: j2ee-cqrs, cqrs, event-sourcing
objective: concept

**Start here: the concepts**
Event sourcing stores state as an append-only sequence of events instead of the current row. The current state is rebuilt by replaying the events for an aggregate.

**What the interviewer is checking**
Benefits and costs, and how read models are produced.

**How I answer it**
- Context: an account ledger. Instead of one balance column, store `AccountOpened`, `MoneyDeposited(1000)`, `PaymentMade(200)`, `MoneyDeposited(500)`; replay gives 1,300.
- With CQRS: commands are validated by the aggregate (rebuilt from events), which emits new events; events go to the event store and are published; projections consume them to build balance and history tables.
- Benefits: a complete, tamper-evident audit trail, time travel ("what was the balance last Tuesday"), easy new projections by replaying history, and natural integration through events.
- Costs: a different mindset, event schema evolution (Q65), replay time (snapshots, Q64), eventual consistency on reads and harder ad hoc queries on the write side.
- Use it where history is the point (ledgers, compliance, workflow), not for every service.
- Event stores: Axon Server, EventStoreDB, or an `events` table in PostgreSQL with an aggregate id, a sequence number under a unique constraint, a type and a payload.

**Trade-offs and what can go wrong**
Mistakes are corrected with compensating events, not edits. Personal data in immutable events conflicts with erasure rights unless you encrypt per subject and discard the key (crypto-shredding).

**Practical check**
Replay a list of events into a balance and demonstrate that two concurrent commands on the same aggregate are detected by the sequence-number conflict.

**Follow-ups to expect**
- *How is concurrency controlled?* Optimistic: the expected version must match the stream's latest version.
- *Is the event store a message broker?* No; it is the source of truth, and brokers distribute copies.

**60-second answer**
Event sourcing stores immutable events and rebuilds state by replay. With CQRS, the aggregate validates commands and emits events, and projections build read models from them. It gives audit and replay at the cost of schema evolution, snapshots and eventual consistency.

**Further reading**
- [Event sourcing (Fowler)](https://martinfowler.com/eaaDev/EventSourcing.html)

### Q59 [senior] What is an aggregate, and how would you design an Account aggregate?
qid: jcq-059
tags: j2ee-cqrs, cqrs, ddd
objective: design

**Start here: the concepts**
An aggregate is a cluster of objects treated as one consistency unit, with a root entity that is the only entry point for changes. The aggregate boundary is the transaction boundary.

**What the interviewer is checking**
Whether you protect invariants inside the aggregate and keep it small.

**How I answer it**
- Context: an `Account` with a balance, status and limits; rules: no overdraft, no debit when blocked, daily limit.
- Design: `Account` is the root; `debit(amount)` checks the rules and emits `AccountDebited`; state changes happen only by applying events or through methods on the root.
- Keep aggregates small. A transaction history of ten thousand entries is not part of the aggregate; it is a projection. Loading a huge aggregate slows every command.
- Reference other aggregates by id, never by object, and change only one aggregate per transaction; coordinate others through events or sagas.
- Concurrency: one aggregate instance is updated by one command at a time (optimistic version, or routing by aggregate id in Axon).
- Do not share aggregates across service boundaries; share events and ids.

**Trade-offs and what can go wrong**
Too-large aggregates create contention. Too-small ones push invariants to outside code and break rules under concurrency.

**Practical check**
List every invariant and confirm each can be enforced by the data inside a single aggregate.

**Follow-ups to expect**
- *Entity or aggregate?* An entity has identity; an aggregate is a boundary around entities and value objects.
- *Where do cross-aggregate rules live?* In a domain service or saga, with eventual consistency.

**60-second answer**
An aggregate is a small consistency boundary with one root that enforces invariants. An `Account` aggregate validates debits and emits events, holds only what its rules need, references others by id and changes one aggregate per transaction.

**Further reading**
- [DDD aggregate (Fowler)](https://martinfowler.com/bliki/DDD_Aggregate.html)

### Q60 [senior] How do you design a command handler for a funds transfer, including validation and idempotency?
qid: jcq-060
tags: j2ee-cqrs, cqrs, commands
objective: design

**Start here: the concepts**
A command handler receives an intent, checks it, loads the aggregate, calls a domain method and persists the result. Validation happens at two levels.

**What the interviewer is checking**
Layered validation, idempotency and the right failure semantics.

**How I answer it**
- Context: `TransferFundsCommand(sourceAccountId, targetAccountId, amount, currency, idempotencyKey)`.
- Level 1, syntax at the boundary: Bean Validation (`@NotNull`, `@Positive`, `@Size`) on the request; reject with `400`.
- Level 2, domain rules inside the aggregate: sufficient funds, account active, not blocked, limits; reject with `422` and a stable error code.
- Interceptors before the handler: authentication and ownership checks, rate limit, idempotency (Module 03, Q29) using the key and a processed-commands store.
- Compliance: sanctions screening synchronously before acceptance for high-risk cases; heavier AML analysis asynchronously through events.
- Flow: validate, load aggregate (replay or load row), call `transfer`, store events or state plus outbox in one transaction, return `202` with an id or `201` with the result.
- Failure: a version conflict means someone else changed the account; retry the command with fresh state or return `409`.

**Trade-offs and what can go wrong**
Doing the check outside the aggregate leaves a race between check and write. Returning rich data from a command blurs the model; return an id and let the client query.

**Practical check**
Submit the same transfer twice with the same key and different keys and show one versus two ledger entries.

**Follow-ups to expect**
- *Where does the debit-credit pair live?* In a saga across two aggregates, or one aggregate if they are in the same ledger boundary.
- *Should commands be synchronous?* The API call can be, even if later effects are asynchronous.

**60-second answer**
I validate syntax at the API, domain rules in the aggregate, put authentication, rate limiting and idempotency in interceptors, persist events or state plus an outbox row in one transaction and handle version conflicts by retrying or returning `409`.

**Further reading**
- [Axon command handling](https://docs.axoniq.io/axon-framework-reference/commands/)

### Q61 [architect] A user places an order, is redirected to "My Orders" and the order is missing. How do you handle eventual consistency?
qid: jcq-061
tags: j2ee-cqrs, cqrs, consistency
objective: debugging

**Start here: the concepts**
The read model is updated asynchronously, so a read right after a write can be stale. The design must make that gap invisible or acceptable.

**What the interviewer is checking**
Concrete techniques and the user experience, not just "it is eventually consistent".

**How I answer it**
- Context: a command returned success, the projection has not yet processed the event and the next page shows the old state.
- Option 1: return the created resource, or enough of it, in the command response, and let the UI render it immediately (optimistic UI) while the real view catches up.
- Option 2: read-your-writes using a version token: the command returns the aggregate version or event position; the query call sends `minVersion`; the query side waits briefly or falls back to the write store if it has not reached that version.
- Option 3: for critical reads, query the write model directly and keep the read model for everything else.
- Option 4: show a clear `PENDING` state and push the update with SSE or WebSocket when the projection catches up.
- Measure and alert on projection lag so the gap stays small, and design pages to tolerate it.

**Trade-offs and what can go wrong**
Waiting loops without a timeout tie up threads. Falling back to the write store for everything removes the benefit of CQRS.

**Practical check**
Simulate a 2-second projection delay and show the user flow with and without the version token.

**Follow-ups to expect**
- *Is 202 correct for commands?* Yes when processing is asynchronous; return a status resource or id.
- *Can you avoid the gap entirely?* Only by updating the read model synchronously, which gives up independence.

**60-second answer**
I return the new state or a version token from the command, let the query side honour `minVersion`, show a pending state with a push update, use the write model for the few reads that must be exact and monitor projection lag.

**Further reading**
- [Eventual consistency in CQRS](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)

### Q62 [senior] What is a projection, and how do you rebuild one in production with no downtime?
qid: jcq-062
tags: j2ee-cqrs, cqrs, projections
objective: design

**Start here: the concepts**
A projection is a read model built by handling the event stream. It is disposable: if it is wrong, you can delete it and rebuild it from the events.

**What the interviewer is checking**
That you know projection handlers must be idempotent and that a rebuild is a managed operation.

**How I answer it**
- Context: a bug in the balance projection, or a new field needed on the dashboard.
- Design: `AccountBalanceProjection` handles opened, debited and credited events; `DashboardProjection` is a pre-joined view (balance, last transaction, today's count, limit). Several projections can come from the same events.
- Idempotency: store the last processed event position or sequence per projection and ignore duplicates; use upserts.
- Rebuild without downtime: create `account_balance_v2`, replay events from the start in the background, serve reads from `v1` meanwhile, switch the API to `v2` with a flag when it is within seconds of live, then drop `v1`.
- Large stores: replay in parallel partitioned by aggregate id, and batch writes.
- Axon: tracking event processors with a replay token; resetting the token replays the stream.
- Verify: compare totals between the old and the new view before the switch.

**Trade-offs and what can go wrong**
Handlers with side effects (sending emails) must not run during a replay. Separate projections from reactions.

**Practical check**
Rebuild a projection from 100,000 events into a second table and verify identical totals.

**Follow-ups to expect**
- *How do you monitor lag?* Compare the processor position with the latest event position and alert.
- *What about eventual deletion of old events?* Archive according to retention policy; keep snapshots.

**60-second answer**
Projections are idempotent, disposable read models. To rebuild, I replay the events into a new versioned table, keep serving the old one, verify parity and switch with a flag, and I keep side effects out of projection handlers.

**Further reading**
- [Axon event processors](https://docs.axoniq.io/axon-framework-reference/events/event-processors/)

### Q63 [senior] How does the Axon Framework implement CQRS and event sourcing in Spring Boot?
qid: jcq-063
tags: j2ee-cqrs, cqrs, axon
objective: concept

**Start here: the concepts**
Axon provides the infrastructure: command, event and query buses, an event store (Axon Server or a JDBC store), aggregate support, sagas and event processors, all wired by Spring Boot starters.

**What the interviewer is checking**
Knowledge of the annotations and the flow, plus an honest view of the trade-off of adopting a framework.

**How I answer it**
- Context: a team that wants CQRS and event sourcing without writing the plumbing.
- Commands: callers use `CommandGateway.send(...)`; `@CommandHandler` methods on an `@Aggregate` validate and call `AggregateLifecycle.apply(event)`; `@AggregateIdentifier` marks the id.
- State: `@EventSourcingHandler` methods change aggregate state from events only; they contain no validation, so replay always works.
- Queries: `QueryGateway.query(...)` with `@QueryHandler` methods; subscription queries push updates to clients.
- Projections: `@EventHandler` components run in event processors (tracking or pooled streaming) that keep a token so they resume and can replay.
- Distribution: Axon Server routes commands to the node that owns an aggregate and stores events; alternatives are a JDBC event store and Kafka for publication.
- Sagas: `@Saga` with `@StartSaga`, `@SagaEventHandler`, `@EndSaga`, with state persisted.
- Trade-offs: speeds development and gives sound defaults, but adds a framework and an infrastructure component, and a learning curve; the team must understand event sourcing anyway.

**Trade-offs and what can go wrong**
Business logic in `@EventSourcingHandler` breaks replays. Changing event classes without upcasters breaks old streams.

**Practical check**
Create an aggregate with one command and one event, run two instances and confirm a command for the same id is routed to one node.

**Follow-ups to expect**
- *Without Axon Server?* Use a JDBC event store and a message broker for distribution.
- *Is Axon required for CQRS?* No (Q57).

**60-second answer**
Axon supplies command, event and query buses, an event store and event processors. Aggregates handle commands and apply events, `@EventSourcingHandler` rebuilds state, `@EventHandler` projections run in resumable processors and sagas coordinate steps. I use it when the team commits to event sourcing.

**Further reading**
- [Axon Framework reference](https://docs.axoniq.io/axon-framework-reference/)

### Q64 [architect] What are snapshots in event sourcing and how do you choose a strategy?
qid: jcq-064
tags: j2ee-cqrs, cqrs, event-sourcing
objective: design

**Start here: the concepts**
A snapshot stores an aggregate's state at a given event sequence so loading it needs only the events after the snapshot.

**What the interviewer is checking**
When snapshots are needed and the safe way to use them.

**How I answer it**
- Context: an account with years of activity needs seconds to rebuild; command latency suffers.
- Strategy: take a snapshot after every N events (for example 50 to 500 depending on event size), or when load time exceeds a threshold; measure first, because for short streams a replay is cheap.
- Loading: read the latest snapshot, then events with a higher sequence number.
- Axon: configure an `EventCountSnapshotTriggerDefinition` and a snapshotter; the snapshot is serialised aggregate state.
- Snapshots are a cache, never the source of truth: they can be deleted and recomputed. Never modify events.
- Version snapshots with the aggregate's schema; when the aggregate class changes in an incompatible way, ignore old snapshots and replay.
- Alternative: keep aggregates short-lived by design (for example one ledger per account per month) so streams stay small.

**Trade-offs and what can go wrong**
A snapshot with a stale or incompatible schema causes wrong state. Snapshotting too often wastes storage and write time.

**Practical check**
Measure load time for a stream of 10,000 events with and without a snapshot every 100.

**Follow-ups to expect**
- *Where do you store them?* A separate table or store from the events.
- *Do snapshots affect read models?* No; projections read events.

**60-second answer**
Snapshots cache aggregate state at a sequence so loads replay only the tail. I add them after measuring slow loads, trigger by event count, version them with the aggregate schema and treat them as disposable caches, not as the source of truth.

**Further reading**
- [Axon snapshotting](https://docs.axoniq.io/axon-framework-reference/axon-framework/events/event-processors/)

### Q65 [architect] How do you evolve event schemas in a long-lived event-sourced system?
qid: jcq-065
tags: j2ee-cqrs, cqrs, event-sourcing, versioning
objective: design

**Start here: the concepts**
Events are immutable facts, so you do not edit old events. You change how they are read: upcasting converts an old format to the new one on load.

**What the interviewer is checking**
A principled approach to compatibility, not "we will migrate the table".

**How I answer it**
- Context: `PaymentProcessedV1` must gain `merchantCategory`, and a later release renames a field.
- Additive change: add an optional field with a default; old events deserialise with the default. Prefer this.
- Upcasting: an upcaster transforms `V1` to `V2` while reading (Axon `EventUpcaster`); the stored data stays as it was.
- Versioned types or revision numbers in the event metadata; projections handle both or rely on upcasters so handlers see only the latest shape.
- Weak schema: store JSON or Avro/Protobuf with a schema registry and compatibility rules (backward and forward), which also helps events published to Kafka.
- Copy-and-transform migration into a new stream is a last resort for breaking changes and needs downtime planning.
- Test: keep a corpus of historic events and replay them in CI against the current code; projections must produce correct results.
- Sensitive data: never put personal data into events that cannot be deleted; reference it or encrypt it per subject.

**Trade-offs and what can go wrong**
Silently changing a field's meaning without a new version corrupts every future replay. Removing a field that old consumers read breaks them.

**Practical check**
Upcast a `V1` event, replay a stored `V1` and a new `V2` event and verify both produce the same projection shape.

**Follow-ups to expect**
- *Delete an event?* Not in principle; use compensating events or crypto-shredding for erasure.
- *Who owns the schema?* The producing service, with consumer-driven tests.

**60-second answer**
Events are never edited. I prefer additive, defaulted fields, use upcasters or schema-registry compatibility rules for real changes, keep a historic event corpus that replays in CI and plan erasure with encryption instead of editing the log.

**Further reading**
- [Axon event versioning](https://docs.axoniq.io/axon-framework-reference/events/event-versioning/)

### Q66 [senior] What is the difference between domain events and integration events?
qid: jcq-066
tags: j2ee-cqrs, cqrs, events
objective: comparison

**Start here: the concepts**
Domain events describe something that happened inside one bounded context and are shaped by its model. Integration events are the stable public contract sent to other contexts or services.

**What the interviewer is checking**
Why you do not publish internal events directly to Kafka.

**How I answer it**
- Context: `AccountDebited` carries internal fields (aggregate version, internal ids). Other services should not depend on them.
- Domain event: internal, rich, may change with the model, consumed in the same context (projections, process managers).
- Integration event: `PaymentProcessed {eventId, transactionId, amount, currency, accountId, occurredAt, schemaVersion}`: serialisable, versioned, backward compatible, documented (AsyncAPI) and with a stable topic name.
- Flow: the command handler produces a domain event; a translator maps it to an integration event; the outbox publishes it to Kafka (Q69).
- Include an event id for consumer deduplication and a timestamp for ordering diagnostics; avoid including data the consumer should fetch itself.
- Consumers should tolerate unknown fields and ignore events they do not understand.

**Trade-offs and what can go wrong**
Publishing internal events directly couples every consumer to your internals and makes refactoring a breaking change.

**Practical check**
Map one internal event to an integration event and list the fields you intentionally left out and why.

**Follow-ups to expect**
- *Event notification or event-carried state transfer?* Carry only an id and fetch (small, coupled) or carry the needed state (larger, decoupled); choose by consumer needs and data sensitivity.
- *Who owns the contract?* The publisher, with consumer-driven checks.

**60-second answer**
Domain events are internal and can change; integration events are the versioned public contract for other services. I translate between them in the publishing layer, include an event id and timestamp and keep consumers tolerant of unknown fields.

**Further reading**
- [Domain events versus integration events](https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/domain-events-design-implementation)

### Q67 [senior] What is wrong with using `@EventListener` to update read models, and what do you use instead?
qid: jcq-067
tags: j2ee-cqrs, cqrs, spring-boot, transactions
objective: debugging

**Start here: the concepts**
A plain `@EventListener` runs synchronously inside the publisher's transaction, before it commits.

**What the interviewer is checking**
Understanding of transaction timing and a correct fix.

**How I answer it**
- Context: an order service publishes `OrderCreated` through Spring's `ApplicationEventPublisher`; a listener writes to the read model or calls another service.
- Problem 1: the listener runs before commit; if the transaction later rolls back, the side effect (a message sent, a read row written in another store) has already happened.
- Problem 2: if the listener is `@Async`, it may start before the commit and read data that is not yet visible.
- Fix: `@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)`, which runs only after a successful commit. Write to the read model in a new transaction (`REQUIRES_NEW`) because the original one is already complete.
- Limit: an after-commit listener is not durable. If the JVM dies right after commit and before the listener finishes, the update is lost.
- For durability use the transactional outbox (Q69) or Spring Modulith's event publication registry (`@ApplicationModuleListener`), which persists the event in the same transaction and retries incomplete deliveries.

**Trade-offs and what can go wrong**
Without an active transaction, `@TransactionalEventListener` does nothing unless `fallbackExecution = true`. Exceptions in after-commit listeners do not roll back the original work.

**Practical check**
Publish an event, throw after publishing and confirm the AFTER_COMMIT listener does not run.

**Follow-ups to expect**
- *Can I use `BEFORE_COMMIT`?* Yes, for work that must succeed or fail with the transaction.
- *In-process or Kafka?* In-process within one service; Kafka through an outbox across services.

**60-second answer**
Plain `@EventListener` runs before commit, so side effects can happen for work that later rolls back. `@TransactionalEventListener(AFTER_COMMIT)` fixes the timing, but it is not durable, so for guaranteed delivery I use an outbox or Spring Modulith's event publication registry.

**Further reading**
- [Transaction-bound events](https://docs.spring.io/spring-framework/reference/data-access/transaction/event.html)

### Q68 [senior] How do you route command traffic to a primary database and queries to a read replica in Spring Boot?
qid: jcq-068
tags: j2ee-cqrs, cqrs, spring-boot, database
objective: coding

**Start here: the concepts**
Spring's `AbstractRoutingDataSource` chooses between several `DataSource` objects at runtime using a lookup key. The transaction's read-only flag can be that key.

**What the interviewer is checking**
How routing works and the replication-lag caveat.

**How I answer it**
- Context: read traffic overwhelms the primary and the database has a streaming replica.
- Define two pools, `writeDataSource` (primary) and `readDataSource` (replica), and a routing data source whose `determineCurrentLookupKey()` returns `READ` when `TransactionSynchronizationManager.isCurrentTransactionReadOnly()` is true, otherwise `WRITE`.
- Wrap it in a `LazyConnectionDataSourceProxy`, so the real connection is chosen after the transaction attribute is known; otherwise the connection is acquired too early.
- Query services use `@Transactional(readOnly = true)`; command services use a normal transaction.
- Caveat: replication lag. A read right after a write may miss it. Route read-your-writes cases to the primary (Q61), and monitor replica lag with an alert.
- Pool sizing per data source, health checks for each and a fallback to the primary if the replica is down.
- Cloud alternative: use the database's reader endpoint (for example an Aurora reader endpoint) with a second `DataSource`.

**Trade-offs and what can go wrong**
Forgetting `readOnly = true` silently sends reads to the primary. Routing only by method name is brittle; use the transaction attribute.

**Practical check**
Log which pool served each call and confirm queries hit the replica while a write transaction hits the primary.

**Follow-ups to expect**
- *Does `readOnly` stop writes?* Not by itself; the database or driver may enforce it, so test.
- *Is this CQRS?* It is a read-scaling step; true CQRS also separates the models.

**60-second answer**
I configure two data sources and an `AbstractRoutingDataSource` keyed on the transaction's read-only flag, wrapped in a lazy connection proxy. Queries use read-only transactions and go to the replica, writes go to the primary, and replication lag is handled by routing read-your-writes cases to the primary.

**Further reading**
- [AbstractRoutingDataSource](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/jdbc/datasource/lookup/AbstractRoutingDataSource.html)

### Q69 [architect] How do you implement the Transactional Outbox pattern, and why is a dual write a bug?
qid: jcq-069
tags: j2ee-cqrs, cqrs, outbox, kafka
objective: design

**Start here: the concepts**
A dual write updates the database and publishes to a broker as two separate operations. If one succeeds and the other fails, the system is inconsistent. The outbox writes the event into the same database transaction as the business data and relays it to the broker afterwards.

**What the interviewer is checking**
The failure modes, the relay options and the delivery guarantee.

**How I answer it**
- Context: a payment is saved, the Kafka publish fails, and the fraud and notification services never hear about it.
- Write: in one `@Transactional` method, save the payment and insert an `outbox` row `(id, aggregate_id, event_type, payload, created_at)`. Commit makes both visible or neither.
- Relay option 1: change data capture. Debezium reads the database log and publishes outbox rows to Kafka (its outbox event router transforms them); low latency and no polling load.
- Relay option 2: a polling publisher selects unpublished rows (`FOR UPDATE SKIP LOCKED`), publishes, marks them published. Simple, but needs care for ordering and duplicates.
- Spring Modulith offers an event publication registry that persists events and retries them.
- Guarantee: at-least-once delivery, so consumers must be idempotent (deduplicate by event id; Q77).
- Ordering: key the Kafka record by aggregate id so events for one aggregate stay in order on one partition.
- Housekeeping: delete or archive published outbox rows, and alert on the age of the oldest unpublished row.

**Trade-offs and what can go wrong**
A growing outbox table slows the database. A relay that crashes between publish and mark causes duplicates, which is acceptable only with idempotent consumers.

**Practical check**
Kill the relay after publishing but before marking, restart it and show the consumer deduplicates the repeated event.

**Follow-ups to expect**
- *Why not Kafka transactions?* They cover Kafka writes only, not your relational database.
- *Inbox pattern?* The consumer-side counterpart: store processed message ids with the business update.

**60-second answer**
Dual writes break atomicity. I save the business data and an outbox row in one transaction, then relay the row to Kafka with Debezium CDC or a polling publisher, keyed by aggregate id. Delivery is at-least-once, so consumers deduplicate by event id.

**Further reading**
- [Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html)

### Q70 [architect] Design a CQRS architecture for an international payment flow.
qid: jcq-070
tags: j2ee-cqrs, cqrs, payments, design
objective: design

**Start here: the concepts**
Treat the payment as a long-running business process: commands change aggregates, events move the process forward, and read models serve different audiences.

**What the interviewer is checking**
A coherent end-to-end design with data ownership, consistency and failure handling.

**How I answer it**
- Context (hypothetical): a customer sends an international transfer that needs validation, screening, FX conversion, settlement and notification.
- Write side: `Payment` aggregate (states `INITIATED`, `SCREENED`, `FX_LOCKED`, `SETTLING`, `COMPLETED`, `FAILED`) and `Account` aggregate. Commands arrive through the API with an idempotency key.
- Process: an orchestrated saga advances the payment: reserve funds, sanctions and fraud screening, lock an FX rate with an expiry, send to the settlement channel, post to the ledger, notify. Each step has a timeout and a compensation.
- Events: domain events internally; integration events through an outbox to Kafka, keyed by payment id.
- Read side: a customer status view (updated by projection, pushed by SSE), an operations queue view for exceptions, a reconciliation view and an analytics stream; each built from the same events.
- Consistency: the command side is strongly consistent per aggregate; read models are eventually consistent with version-aware reads for the customer.
- Resilience and compliance: circuit breakers on the external rails, a durable queue for retries, a full audit trail from events, encryption of personal data and a retention policy.
- Observability: one trace per payment, metrics on stage durations, projection lag and the depth of the exception queue.

**Trade-offs and what can go wrong**
A saga without timeouts leaves payments stuck. An FX quote that expires mid-flow needs a defined re-quote or fail path.

**Practical check**
Draw the state machine and mark, for each state, the event that moves it, the compensation and the owner of the data.

**Follow-ups to expect**
- *Where does the ledger live?* A separate double-entry ledger service (Module 11, Q116).
- *How do you handle a duplicate rail callback?* Deduplicate on the rail's reference id.

**60-second answer**
Payment and account aggregates take commands with idempotency keys, an orchestrated saga drives screening, FX, settlement and posting with timeouts and compensations, events go through an outbox to Kafka and separate projections serve customers, operations and reconciliation, all traced by payment id.

**Further reading**
- [Saga orchestration](https://microservices.io/patterns/data/saga.html)
