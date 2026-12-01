# Distributed services, Kafka and Redis

Questions 145–171 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Trace a consumer crash

An OrderCreated consumer inserts (consumer_name, event_id) under a unique constraint and reserves stock in the same database transaction. It commits, then crashes before acknowledging Kafka. On replay the insert detects a duplicate. Treat that duplicate as a completed event, acknowledge it and leave stock untouched. Inject a second crash before database commit: both writes must roll back, so replay must reserve stock. Testing both sides of the commit proves why the dedupe marker and business effect share one transaction.

## Microservices & Distributed Systems / Architecture & communication

### Q145 [senior] Monolith vs microservices; when should a monolith not be split?
qid: 1a83c3ce0d4e
objective: comparison

**60-second answer**

A monolith gives one deployment and easy local transactions. Microservices give independent releases, ownership and scaling at the cost of network failures, deployment coordination and eventual consistency. Keep a modular monolith when boundaries are changing or one small team owns the whole workflow. Extract a measured bottleneck or independently evolving capability first.

**The concepts in practice**

Consider a team of five shipping catalog and checkout together. Independent packages with explicit interfaces can already isolate most changes while keeping a single transaction for checkout. Extraction becomes attractive when catalog read traffic dominates or another team must release it independently. Quantify the observed release delay, ownership conflict or scaling cost first.

**Interview follow-up**

Which capability would you extract first? Choose a cohesive one with clear data ownership, few synchronous dependencies and an incremental migration path. Measure the operational gain after extraction before repeating the process elsewhere.

### Q146 [architect] How do you identify service boundaries? Domain-driven design basics.
qid: 6cb4a2b9cd43

**60-second answer**

Find bounded contexts by following business language, invariants and ownership. Catalog describes a product, pricing decides a quote and fulfillment reserves stock, each with different change drivers. Keep strongly coupled updates within an aggregate or service when possible. Frequent synchronous back-and-forth and coordinated releases suggest the boundary needs revision.

**The concepts in practice**

Map order placement on a whiteboard. Pricing owns the amount quoted, inventory owns reservation expiry, and orders own the customer-visible lifecycle. Record which invariants must be true at commit and which can converge later. If almost every endpoint must synchronously call three services to change the same invariant, the proposed boundary is suspect.

**Interview follow-up**

Can two contexts use the same word differently? A catalog product carries descriptions and images, while a stock item carries quantities and reservation rules. Different representations can reduce coupling if they share a stable identifier and exchange explicit events.

### Q147 [architect] Database per service; why avoid shared databases?
qid: 7de4b36122ff

**60-second answer**

Give each service authority over its own schema and writes so changes can be deployed independently. Direct reads of another schema couple clients to migrations. For cross-service views replicate events into a query model or compose APIs. Accept freshness lag explicitly. Logical ownership can share a database server while access controls isolate schemas.

**The concepts in practice**

An analytics service directly joining orders tables can break when the order team renames a column. Instead, publish OrderPlaced with the fields guaranteed by its versioned contract and let analytics build a read model. Recovery requires replayable history or a snapshot-plus-catch-up process and a way to measure projection lag.

**Interview follow-up**

How would you handle a customer needing fresh status immediately? Route the critical read to the owner or return a pending state with a status resource. Choose consistency per use case instead of forcing every report into the write transaction.

### Q148 [mid] REST vs gRPC vs messaging; synchronous vs asynchronous communication.
qid: 3c1bf46fcaf2
objective: comparison

**60-second answer**

REST provides interoperable resource-oriented calls. gRPC provides typed contracts and efficient streaming for controlled clients. Messaging buffers work and decouples availability but adds duplicate delivery, lag and correlation concerns. Use a synchronous call when checkout needs an immediate quote and an event when analytics can follow later.

**The concepts in practice**

For checkout pricing, the caller must know the current quote before displaying a payable amount. A synchronous REST or gRPC request expresses that dependency clearly. For sending receipts, publish an event after commit and tolerate eventual delivery. The asynchronous path needs a durable queue, duplicate handling and visibility into failures.

**Interview follow-up**

Does gRPC eliminate distributed failure? Service A can still time out after B applies the action. Use deadlines and replay-safe commands regardless of encoding. Pick gRPC for typed efficient communication when client and infrastructure support the contract.

### Q149 [mid] API Gateway, service discovery, load balancing and centralized configuration.
qid: 919d53dedac9

**60-second answer**

A gateway authenticates and routes external requests. Discovery identifies available service instances, and load balancing selects healthy targets. Central configuration distributes versioned settings with validation and rollback. Cache safe last-known configuration so a control-plane outage need not stop serving requests. Keep business ownership in services.

**The concepts in practice**

Trace a mobile request: gateway checks credentials and routes to Orders; discovery supplies eligible instances; a balancer chooses a healthy instance; the process reads a validated version of its limits. Stale discovery entries can still send work to a draining instance, so use readiness signaling, bounded timeouts and graceful draining.

**Interview follow-up**

What belongs at the gateway versus the order service? Coarse admission and routing can be centralized. Order ownership, inventory invariants and idempotent mutations require authoritative service context. Internal callers must also be subject to those rules.

### Q150 [senior] How do you handle service-to-service authentication and authorization?
qid: 60086fd768c9

**60-second answer**

Use workload identity with short-lived credentials, for example mTLS between services or audience-scoped OAuth client tokens. Authenticate the calling workload and authorize its specific operation. When acting for a user, propagate constrained user context and enforce tenant ownership at the receiving service. Rotate keys and audit denied and privileged calls.

**The concepts in practice**

For Shipping reading one order, issue a short-lived workload credential scoped to orders:read and the target audience. If Shipping acts for a customer, preserve the user and tenant authorization context through a supported delegation mechanism. The receiver checks both service permission and access to that order, and logs the principal chain.

**Interview follow-up**

How do you handle rotation without an outage? Allow an overlap between old and new keys or certificates, refresh trusted metadata and monitor validation failures. Never treat an unverified caller-supplied user or tenant header as proof of identity.

### Q151 [senior] How do you maintain backward compatibility during API changes?
qid: 02f3ee85042d

**60-second answer**

Prefer additive optional fields with safe defaults and tolerant readers. Renaming a required property, changing units or adding an enum value can break older clients. Deploy consumers able to read both formats, then switch writers and remove the old form after usage disappears. Contract-test old and new clients during mixed-version rollout.

**The concepts in practice**

To replace amount with amountMinor and currency, first deploy consumers that can read both forms. Start emitting new fields while keeping the old meaning stable, monitor usage of the legacy form, then remove it after the supported client window. A schema-valid message can still be semantically incompatible if units change beneath the same name.

**Interview follow-up**

How do you handle delayed events and rollback? Test a new consumer against retained old payloads and the previous consumer against new payloads where rollback is supported. Define defaults for absent fields and behavior for unknown enum values.

## Microservices & Distributed Systems / Reliability, consistency & patterns

### Q152 [senior] Timeout vs retry vs circuit breaker vs bulkhead; how do they work together?
qid: 90ed7c148fa3
objective: comparison

**60-second answer**

Bound each call with a deadline derived from the request budget. Retry only transient, replay-safe failures within the remaining time. A breaker stops sending to an unhealthy target and probes recovery. A bulkhead caps concurrent work for that dependency. Without the bulkhead, slow calls can exhaust threads before the breaker opens.

**The concepts in practice**

A checkout request has 800 ms left. Its pricing dependency should get a bounded slice that leaves time to respond. If the call stalls, a bulkhead prevents it borrowing every checkout worker. If transient failures recur the circuit opens; a limited number of half-open probes test recovery while the rest fail quickly.

**Interview follow-up**

When would you skip the retry? When the remaining budget cannot cover a meaningful attempt, the operation is unsafe to replay, or the target is overloaded. Record time spent waiting for a permit separately from time spent on the remote call.

### Q153 [senior] Retry with exponential backoff and jitter; when can retries make an outage worse?
qid: c50932cd1a81

**60-second answer**

Backoff increases delay across attempts and jitter spreads clients over time. Cap attempts, elapsed time and total retry traffic. Three layers each making three attempts can multiply one request into 27 dependency calls. Retry at the layer that understands idempotency and the deadline. Honor backpressure and avoid retrying deterministic validation failures.

**The concepts in practice**

Imagine 1000 clients all time out after one second and retry exactly 100 ms later. Their requests form another synchronized wave against a recovering service. With full jitter choose a delay from zero to the current capped backoff interval. Keep a total budget across attempts and count caller retries and SDK retries together.

**Interview follow-up**

How do you prove retries help? Compare successful logical requests and dependency attempts per request while injecting transient failures and sustained overload. Rising attempt volume without more completed work is a reason to shed load. [AWS Builders’ Library](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

### Q154 [senior] Fallback strategies; rate limiting; load shedding.
qid: 419255a6c81d

**60-second answer**

Serve a timestamped cached catalog or omit optional recommendations if their service fails. For payments return a pending state and reconcile uncertain outcomes. Rate limits allocate capacity among callers, while load shedding rejects excess work early to protect latency. Track fallback usage as a degradation signal even when HTTP status is successful.

**The concepts in practice**

For a catalog page, omit the recommended accessories if the recommendation service is slow; show when a cached description was refreshed. During payment authorization an invented success would be harmful. Return pending or unavailable and reconcile uncertain provider state. Define each fallback's maximum age and who owns the data.

**Interview follow-up**

How should admission controls treat tenants? Set fair per-tenant budgets and reserve enough capacity for critical work. Reject before expensive allocation when possible. Track degraded responses separately so a nominally successful status code cannot hide customer impact.

### Q155 [architect] Saga pattern: choreography vs orchestration; compensating transactions.
qid: 45638433a439
objective: comparison

**60-second answer**

A saga coordinates local commits and compensations. Choreography uses events such as StockReserved and PaymentFailed, while orchestration persists explicit workflow state and commands participants. If payment fails release the reservation using an idempotent command. Compensation can fail too, requiring retries, reconciliation and an operator-visible terminal state.

**The concepts in practice**

In an orchestration example, persist transitions from order-pending to stock-reserved to payment-authorized. A payment rejection triggers release-reservation. If the release message is delivered twice, reservation ID makes the second release a no-op. If the release service stays unavailable, retry with a deadline and expose a reconciliation queue.

**Interview follow-up**

When would choreography become hard to operate? As more services react to each other's events, the full state machine becomes implicit. Correlation IDs help reconstruction, while an orchestrator makes deadlines and compensations explicit at the cost of another durable component.

### Q156 [architect] 2-phase commit vs Saga; why distributed transactions are difficult.
qid: 9018a9061929
objective: comparison

**60-second answer**

Two-phase commit prepares participants and records a coordinator decision before final commit. Prepared resources may hold locks during coordinator or network failure, and every participant needs compatible support. A saga permits intermediate visible states and later semantic compensation. A refund is a new business event and can have fees or timing constraints.

**The concepts in practice**

Imagine a coordinator gets prepared votes from two databases and crashes before both learn the commit decision. Participants may be unable to release resources until recovery establishes that decision. A saga instead commits reservation now and cancels it later if payment fails. Other readers can see the reserved state in the meantime.

**Interview follow-up**

Which invariants force a different design? If two balances must change in one indivisible operation, first consider putting that invariant under one transactional owner. A compensating action cannot erase the fact that another process observed an intermediate state.

### Q157 [senior] How do you achieve idempotency? Idempotency keys and deduplication.
qid: f0fc5588afa6

**60-second answer**

Persist a caller-scoped key, payload fingerprint and result under a unique constraint. Create the order and record success in one transaction. Replays with identical payload receive the recorded result and mismatched reuse is rejected. Define behavior for concurrent in-flight requests and retain keys across the retry horizon. Propagate keys to external payment operations.

**The concepts in practice**

Two concurrent POSTs carry the same client key K. A uniqueness constraint lets one claim K. In its transaction it inserts the order and stores the response identity. After commit a client timeout merely causes a replay to fetch that identity. If K returns with a different payload fingerprint, report a conflict to prevent accidental cross-use.

**Interview follow-up**

What if payment is a remote call? A local unique constraint cannot atomically commit the provider's charge. Reuse a provider idempotency key, persist a pending operation and reconcile its status after uncertain completion. Set retention to cover the real replay window.

### Q158 [senior] At-most-once vs at-least-once vs effectively-once processing.
qid: 3f22cae2501f
objective: comparison

**60-second answer**

Acknowledging before processing risks losing the effect on a crash, giving at-most-once attempts. Acknowledging after durable success allows replay on a crash before acknowledgment. Achieve effectively-once business outcomes by combining at-least-once transport with atomic deduplication and the update in one transaction. Specify which effect the guarantee covers.

**The concepts in practice**

Crash before processing but after acknowledging: the broker may never redeliver, so the effect is lost. Crash after a committed stock reservation but before acknowledging: the broker may redeliver, so the application must recognize the committed event. Commit the event marker with the stock update to make these two outcomes distinguishable.

**Interview follow-up**

Can one transaction protect sending an email? Only if the external effect participates in a compatible protocol. Queue an outbox request, use a provider deduplication token where available and state what delivery or duplicate behavior remains possible.

### Q159 [senior] Outbox pattern; CDC; solving the dual-write problem.
qid: bbe21910c065

**60-second answer**

Writing an order then separately publishing an event leaves a crash window. Insert both the order and an outbox row in the same transaction. A poller or CDC connector publishes committed rows. A relay crash after publish can duplicate events, so consumers deduplicate by event ID. Monitor oldest unpublished age and preserve per-aggregate sequencing.

**The concepts in practice**

An order insert succeeds and the process crashes before publishing OrderPlaced. A separate publisher cannot infer reliably whether a message was already sent by checking the order row alone. The outbox records the publication intent in the same commit. A relay reads it, publishes, and advances its checkpoint. Losing the checkpoint may replay the event.

**Interview follow-up**

How do you operate a slow relay? Alert on age of the oldest committed unpublished event, not just row count. Bound cleanup, keep unique event IDs and test a crash after publish but before the relay records progress.

### Q160 [architect] CAP theorem; eventual consistency; strong consistency; quorum basics.
qid: 35278320b7b8

**60-second answer**

During a partition, a system cannot guarantee both linearizable reads/writes and successful responses from every reachable nonfailed node. Eventual replicas can converge after communication resumes. With N replicas, R+W>N gives overlapping read/write quorums under fixed membership, but overlap alone does not ensure linearizability. Consider concurrent writers and version selection.

**The concepts in practice**

With three replicas, a write acknowledged by two and a read consulting two overlap at least once under a fixed replica set. That arithmetic alone cannot resolve concurrent writes, stale leadership or incorrect version ordering. During a split, refusing writes on the minority can preserve one ordering while making that side unavailable.

**Interview follow-up**

Which business operations can tolerate stale data? A catalog description often can, while accepting the last unit of stock may require a conditional write at an authoritative owner. Describe each operation's observed behavior during partition and recovery.

### Q161 [architect] Distributed locks, leader election, clock skew and split-brain scenarios.
qid: 3b1736ab82a7

**60-second answer**

A lease-based leader may pause past expiry and later issue stale writes after another leader takes over. Use consensus-backed election and monotonically increasing fencing tokens checked by the resource on each write. Wall-clock timestamps from separate machines can disagree. A lock without fencing cannot by itself protect against split-brain effects.

**The concepts in practice**

Leader A obtains lease token 7 and pauses. Its lease expires; B gets token 8 and updates the resource. A resumes and sends a delayed update. A monotonically increasing token checked by storage lets it reject 7 after accepting 8. Merely verifying lease ownership before the send leaves a window for expiry in transit.

**Interview follow-up**

Can client clock timestamps serve as fencing tokens? Clock adjustments and skew can invert order. Use tokens generated by the coordination system and enforced at the resource, and test a pause longer than the lease. [Redis lock discussion](https://redis.io/docs/latest/develop/use/patterns/distributed-locks/)

## Microservices & Distributed Systems / Kafka, Redis & production scenarios

### Q162 [mid] Kafka topics, partitions, offsets, brokers, replication and ISR.
qid: 208c09c42bc6

**60-second answer**

A topic consists of partition logs. An offset identifies position within one partition. Brokers host leaders and replicas. The in-sync replica set tracks replicas sufficiently caught up with the leader. With acks=all and a suitable minimum ISR, writes can fail when too few replicas remain, protecting durability at an availability cost.

**The concepts in practice**

Picture a partition replicated on brokers A, B and C. A is leader and B is in sync while C catches up. With acks=all and min.insync.replicas=2, a write can succeed with A and B in sync. If B leaves the ISR, the write should fail under that policy. An offset identifies a position only inside one partition.

**Interview follow-up**

Does a replication factor of three automatically imply three durable copies for every acknowledgment? The answer depends on ISR, producer acknowledgments and broker configuration. Explain what happens to both write availability and durability as replicas fall behind. [Kafka design](https://kafka.apache.org/41/design/design/)

### Q163 [senior] Consumer groups; partition assignment; rebalancing; ordering guarantees.
qid: 96f287834c0c

**60-second answer**

In a conventional consumer group each partition is assigned to at most one member at a time, and members can own multiple partitions. Membership changes trigger assignment changes. Persist progress and handle revocation without committing unfinished work. Order exists per partition; key related events consistently and serialize their effects if order matters.

**The concepts in practice**

With six partitions and three group members, each may receive two partitions. Scaling to eight members leaves at least two idle for conventional group consumption. During reassignment a new owner can start at the last committed position; any completed but uncommitted work can repeat. Parallel processing behind one consumer can also reorder external effects.

**Interview follow-up**

What if a customer key changes partition after the partition count increases? Old and new records may reside on different partitions. Preserve business order with a migration strategy, stable routing or per-aggregate sequence validation when changing partitioning.

### Q164 [senior] Kafka delivery semantics; idempotent producer; transactions and exactly-once caveats.
qid: f9a985a4387a

**60-second answer**

Idempotent producers suppress duplicates caused by producer retries within Kafka's protocol. Transactions can atomically publish multiple Kafka records and consumed offsets. Consumers using read_committed see committed transactional output. A database write or external payment lies outside this boundary and needs its own deduplication protocol.

**The concepts in practice**

A processor reads record R from Kafka, produces result S and records the consumed offset in one Kafka transaction. If it aborts, a read_committed downstream reader will not see the aborted S; R can be processed again. If the processor separately charged a credit card before abort, Kafka has no mechanism to undo that charge. [Kafka design](https://kafka.apache.org/41/design/design/)

**Interview follow-up**

How is producer idempotence narrower? It protects against duplicate appends from eligible producer retries. Two application-level requests sent as distinct messages can still represent the same business operation, so carry a business key and deduplicate at the effect boundary. [Kafka design](https://kafka.apache.org/41/design/design/)

### Q165 [senior] Retry topic vs DLQ; poison messages; offset commit strategies.
qid: b5fe4b7c8376
objective: comparison

**60-second answer**

Retry transient failures with bounded attempts or delayed retry topics. Send permanently invalid records to a DLQ with event identity, schema and failure context. Commit the next offset after effects or durable handoff succeed, accounting for contiguous completion within a partition. Moving records aside can change business order. Make redrive observable and idempotent.

**The concepts in practice**

For partition offsets 10,11,12, suppose 10 succeeds, 11 fails and 12 finishes in a worker. Committing next offset 13 would skip 11 after a crash unless 11 already has a durable alternate disposition. A retry topic permits later work to proceed but may let a newer event for the same aggregate overtake the failed one.

**Interview follow-up**

What belongs in the DLQ? Preserve original key, payload or safe pointer, source partition/offset, failure category and schema version. Redrive only after fixing the failure and checking that the business effect is idempotent.

In Spring Kafka the usual wiring is a DefaultErrorHandler with a bounded back-off (for example FixedBackOff or ExponentialBackOff) and a DeadLetterPublishingRecoverer that publishes the failed record, with its original topic, partition, offset and exception, to a dead-letter topic. Mark non-retryable exceptions, such as a deserialization or validation failure, so they skip retries. With auto commit disabled the committed offset is the next offset to read, so after finishing offset 12 you commit 13. Kafka stores one offset per partition, not per record, which is why a failed record 11 must be parked durably before 13 is committed.

### Q166 [senior] How do you handle duplicate events and out-of-order events?
qid: 68e2ea0881be

**60-second answer**

Track event ID and aggregate version. Insert the dedupe marker and update state atomically. On replay return success without reapplying the business effect. Ignore superseded updates when safe, and buffer or recover missing predecessors if deltas require contiguous versions. A timestamp alone is unreliable for ordering across producers.

**The concepts in practice**

Suppose a customer's current address version is 5 and event version 4 arrives late. A complete replacement event can usually be dropped as obsolete. With financial deltas, version 7 arriving before 6 cannot safely be applied and forgotten. Detect the gap, fetch missing history or a trusted snapshot, then resume.

**Interview follow-up**

Why keep event ID and aggregate version? An event ID detects repeat delivery of one event; version identifies relative order and missing updates. Make the state update and progress marker atomic so a crash does not turn an unapplied event into a false duplicate.

### Q167 [senior] How do you monitor consumer lag and troubleshoot a growing backlog?
qid: 0fea91ec90a0

**60-second answer**

Inspect per-partition end minus committed offset and age of oldest work. Compare arrival and completion rates with processing latency, errors, rebalances and downstream saturation. One hot partition suggests key skew. All partitions lagging after a release suggests a systemic slowdown. Extra consumers help only where partitions and dependencies allow parallel work.

**The concepts in practice**

Assume arrivals stay at 1000 records/s and successful completions at 800/s. Backlog grows by about 200/s, so restarting consumers without changing capacity cannot drain it. At 1200 completions/s, a backlog of 120000 would need about ten minutes at steady rates. Inspect per-partition skew and processing latency before adding workers.

**Interview follow-up**

Why can lag appear small while users see stale results? Offsets may be committed before external work completes, or a small number of records may be old. Measure event age at the business effect as well as broker offset distance.

### Q168 [mid] Redis cache-aside vs write-through; TTL and invalidation.
qid: cb6d3dbaf2d7
objective: comparison

**60-second answer**

Cache-aside reads cache first, fills on miss and normally invalidates after authoritative writes. Write-through synchronously updates through a cache layer that also persists data. Define behavior on partial failure. TTL bounds ordinary staleness but concurrent old fills can resurrect stale values. Use versioned entries where stale reads would matter.

**The concepts in practice**

Reader A misses the cache and loads price 100. Writer B commits 110 and invalidates the key. A then writes its stale 100 back, so the next reader sees old data until expiry. A versioned entry or coordinated fill/invalidation protocol can reject the older write where freshness matters. Set cache policy per field and business tolerance.

**Interview follow-up**

What if Redis becomes unavailable? Bound how many requests can fall through to the database and allow stale reads only where acceptable. A cache outage otherwise converts an inexpensive request rate into an unmanageable database workload.

### Q169 [senior] Cache stampede, cache penetration, hot keys and distributed caching.
qid: 8fe0e2eecf86

**60-second answer**

Coalesce same-key misses and jitter expiries to limit stampedes. Short negative caching or a Bloom filter reduces misses for absent keys. A hot key can saturate one shard despite balanced overall traffic. Local replicas or brief in-process caching help read-heavy keys, with an explicit freshness budget. Measure per-key skew and eviction rate.

**The concepts in practice**

A popular item expires at noon and 500 requests miss at once. A single-flight loader per key collapses concurrent reads; jitter spreads expirations across many keys. For repeated nonexistent products, cache absence briefly and invalidate on creation if needed. For one hot real product, adding shards alone still maps its one key to one shard.

**Interview follow-up**

How do you validate the fix? Measure origin requests per hot key, cache hit ratio, load duration and stale age during a synchronized expiry test. Monitor negative-cache size so random absent IDs cannot consume the entire cache.

### Q170 [senior] Production: one downstream service is slow--how do you prevent cascading failure?
qid: ad9261477256

**60-second answer**

Trace the slow dependency and cap its concurrency immediately so it cannot exhaust the request pool. Apply a short deadline, stop excessive retries and open the breaker if calls keep timing out. Degrade optional fields or return a retryable response for mandatory ones. Recover gradually and verify queue depth and tail latency return to baseline.

**The concepts in practice**

Suppose pricing slows from 50 ms to 2 s while traffic stays at 100 requests/s. Average concurrent pricing calls can rise from roughly 5 to 200. Thread and connection exhaustion can therefore cascade even if pricing returns no errors. Bound inflight calls, apply timeouts and protect unrelated routes with a separate resource budget.

**Interview follow-up**

How do you recover without another surge? Permit a few probes, grow traffic gradually, and watch successful logical requests and queue age. Reopening every replica's breaker simultaneously can overload a dependency that just recovered.

### Q171 [senior] Production: API latency, error rate or Kafka lag suddenly increases--how do you investigate?
qid: 68729d4cbcdb

**60-second answer**

Scope the increase by route, tenant, release and partition. Overlay traffic, error codes, latency percentiles and saturation with recent changes. Follow a slow trace to separate queue wait, application CPU and remote I/O. For Kafka compare production and consumption slopes. Mitigate the evidenced cause, then reproduce under comparable load and alert on recurrence.

**The concepts in practice**

Start with a time window and one affected route or consumer group. Compare an unaffected region or previous version at similar traffic. If end-to-end latency increased but application CPU stayed flat and pool wait grew, inspect slow queries or longer-held connections before raising CPU. If one Kafka partition lags while others drain, inspect its key distribution.

**Interview follow-up**

How do you communicate during diagnosis? Separate observations from hypotheses and give the next discriminating check. After mitigation, verify the customer-facing indicator, backlog drain and error budget, then reproduce the suspected cause in a controlled test.
