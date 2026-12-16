# Module 07 — Message-driven design: Kafka and RabbitMQ

Illustrative interview practice. Kafka settings quoted are common defaults or recommendations for Kafka 3.x clients; confirm against the [Kafka documentation](https://kafka.apache.org/documentation/) for your broker version. RabbitMQ notes assume 3.12+ with quorum queues.

### Q71 [mid] Explain Kafka's architecture: brokers, topics, partitions, replicas and consumer groups.
qid: jcq-071
tags: j2ee-cqrs, kafka, messaging
objective: concept

**Start here: the concepts**
Kafka is a distributed, replicated commit log. Producers append records to topics; each topic is split into partitions, each an ordered, append-only log. Consumers read by offset and track their own position.

**What the interviewer is checking**
That you can connect the structure to ordering, parallelism and durability.

**How I answer it**
- Context: a `payment.events` topic read by notification, audit and fraud services.
- Broker: a server holding partitions. Topic: a named stream. Partition: the unit of ordering and parallelism; order is guaranteed only inside one partition.
- Replication: each partition has a leader and followers; the in-sync replica set (ISR) decides which follower can take over; `replication.factor=3` and `min.insync.replicas=2` with `acks=all` tolerates one broker loss without data loss.
- Producer: chooses the partition from the record key hash (same key, same partition) or round robin when there is no key.
- Consumer group: partitions are divided among the group's consumers, one consumer per partition at a time; a different group reads the same records independently, which is how several services share one stream.
- Retention: records stay for a configured time or size regardless of consumption, so consumers can replay.
- Modern clusters use KRaft (no ZooKeeper) from Kafka 3.3 onward as production-ready.

**Trade-offs and what can go wrong**
More consumers than partitions leaves some idle. Changing a topic's partition count later changes key-to-partition mapping and breaks per-key ordering for new records.

**Practical check**
Create a topic with 3 partitions, produce keyed records and show each key always lands in one partition.

**Follow-ups to expect**
- *Why is Kafka fast?* Sequential I/O, page cache, batching and zero-copy transfer.
- *How many partitions?* Size from target throughput divided by per-partition throughput, and the desired maximum consumer parallelism.

**60-second answer**
Topics are split into ordered, replicated partitions. Keys map to partitions, a consumer group shares partitions among its members and each group tracks its own offsets. Replication with `acks=all` and `min.insync.replicas=2` gives durability, and retention allows replay.

**Further reading**
- [Kafka introduction](https://kafka.apache.org/intro)

### Q72 [senior] What delivery guarantees does Kafka give, and what does exactly-once really cover?
qid: jcq-072
tags: j2ee-cqrs, kafka, delivery-semantics
objective: concept

**Start here: the concepts**
At-most-once can lose messages, at-least-once can duplicate them and exactly-once means each record's effect happens once. Kafka offers exactly-once within Kafka; effects outside Kafka still need idempotency.

**What the interviewer is checking**
That you do not oversell exactly-once.

**How I answer it**
- Context: a payment event must not be lost, and a downstream debit must not happen twice.
- Producer: `acks=all`, `enable.idempotence=true` (default since Kafka 3.0), retries on. The broker deduplicates retried batches per producer and partition using sequence numbers.
- Transactions: `transactional.id` lets a producer write to several partitions and commit consumer offsets atomically (the consume-transform-produce loop). Consumers use `isolation.level=read_committed` to see only committed records. Kafka Streams enables this with `processing.guarantee=exactly_once_v2`.
- What it does not cover: a side effect outside Kafka (database update, email, a call to a bank). If the process crashes after the side effect but before the offset commit, the record is redelivered.
- Practical answer for payments: at-least-once delivery plus idempotent processing (a unique key or processed-event table) so duplicates have no effect (Q77), and the outbox on the producing side (Module 06, Q69).
- Offsets: commit after processing succeeds; auto-commit can lose or duplicate work.

**Trade-offs and what can go wrong**
Transactions add latency and complexity, and a stuck transaction blocks `read_committed` consumers until it times out.

**Practical check**
Kill a consumer after it processes a record but before it commits, restart it and watch the record arrive again; then add a dedupe check.

**Follow-ups to expect**
- *Is idempotent producer enough?* It prevents duplicates from producer retries only, within one producer session.
- *Where is exactly-once safe?* Kafka-to-Kafka pipelines such as Kafka Streams.

**60-second answer**
Kafka's idempotent producer and transactions give exactly-once between Kafka topics. Anything outside Kafka is still at-least-once, so I combine `acks=all`, committed-after-processing offsets and idempotent consumers, and I do not claim end-to-end exactly-once.

**Further reading**
- [Kafka message delivery semantics](https://kafka.apache.org/documentation/#semantics)

### Q73 [senior] Events for the same order arrive out of order. Why, and how do you fix it?
qid: jcq-073
tags: j2ee-cqrs, kafka, ordering
objective: debugging

**Start here: the concepts**
Kafka orders records only within a partition. If events for one entity go to different partitions, consumers can see them in any relative order.

**What the interviewer is checking**
Diagnosis from first principles and awareness of the other ways ordering breaks.

**How I answer it**
- Context: `OrderCreated`, `OrderPaid` and `OrderShipped` for the same order arrive as paid, created, shipped.
- Cause 1: records sent without a key, or with different keys, so they land in different partitions.
- Fix: use the entity id (`orderId` or `accountId`) as the record key so all its events go to one partition and one consumer in the group.
- Cause 2: producer retries with several in-flight requests can reorder; idempotent producer keeps order with up to 5 in-flight requests.
- Cause 3: the consumer hands records to a thread pool and processes them concurrently; process each partition (or key) sequentially, or shard work by key.
- Cause 4: a retry topic or dead letter path reprocesses a failed event later than its successors; use a blocking retry for ordered streams or design handlers to tolerate older events (check the aggregate version).
- Cause 5: partition count changed after data was written.
- Defence in depth: include a sequence or version in the event and ignore or park events that arrive out of sequence.

**Trade-offs and what can go wrong**
A hot key concentrates load on one partition. Global ordering needs one partition and loses parallelism; avoid it.

**Practical check**
Produce events without a key and then with the order id as key, and print `partition` and `offset` for each.

**Follow-ups to expect**
- *Can you order across keys?* Not in Kafka; redesign so ordering is needed only per entity.
- *Does `max.in.flight` matter?* Yes when idempotence is off.

**60-second answer**
Order exists only per partition, so I key by the entity id, keep idempotence on, process each partition sequentially, be careful with retry topics, and carry a version so handlers can detect out-of-sequence events.

**Further reading**
- [Producer partitioning](https://kafka.apache.org/documentation/#producerconfigs)

### Q74 [senior] How do consumer groups rebalance, and how does it affect processing and SLAs?
qid: jcq-074
tags: j2ee-cqrs, kafka, consumers
objective: concept

**Start here: the concepts**
A rebalance redistributes partitions among the members of a consumer group when members join, leave, fail or when topic metadata changes.

**What the interviewer is checking**
Causes, effects and mitigation.

**How I answer it**
- Context: during a deployment, consumers pause for seconds and lag spikes.
- Triggers: a pod starts or stops, a consumer misses heartbeats (`session.timeout.ms`), or a handler takes longer than `max.poll.interval.ms` between polls and the consumer is considered failed.
- Effect: with the eager protocol, all consumers stop and reassign (stop-the-world). The cooperative sticky assignor (default alongside range in Kafka 3.x clients, recommended explicitly) moves only the affected partitions.
- Mitigations: static membership (`group.instance.id`) so a restart within the session timeout does not trigger a rebalance; sensible `max.poll.records` and `max.poll.interval.ms` so processing finishes within the interval; graceful shutdown that commits offsets (Module 02, Q23).
- Handle revocation: commit processed offsets in a `ConsumerRebalanceListener` (Spring Kafka does this on its container) so work is not repeated unnecessarily.
- After a rebalance, records between the last commit and the revocation are reprocessed, which is another reason for idempotent handlers.

**Trade-offs and what can go wrong**
Very long processing per record leads to repeated rebalances and duplicate work. Autoscaling consumers aggressively causes rebalance storms.

**Practical check**
Scale a consumer group from two to three and compare eager versus cooperative assignment by watching partition pauses in the logs.

**Follow-ups to expect**
- *What is the group coordinator?* A broker that tracks group membership and offsets.
- *KIP-848?* A newer consumer group protocol moving assignment to the broker; check version support.

**60-second answer**
Rebalances happen on membership changes or missed heartbeats and poll deadlines. I use the cooperative sticky assignor, static membership, bounded processing per poll and graceful shutdown, and I keep handlers idempotent because some records are reprocessed.

**Further reading**
- [Consumer configs](https://kafka.apache.org/documentation/#consumerconfigs)

### Q75 [senior] What is consumer lag, and how do you monitor and reduce it?
qid: jcq-075
tags: j2ee-cqrs, kafka, observability
objective: debugging

**Start here: the concepts**
Consumer lag is the difference between the latest offset in a partition and the offset the consumer group has committed. Growing lag means consumers cannot keep up.

**What the interviewer is checking**
A measure-first approach and a list of levers.

**How I answer it**
- Context: the fraud consumer falls behind during peak and decisions arrive late.
- Measure: `kafka-consumer-groups.sh --describe --group <g>` shows lag per partition; export `records-lag-max` and per-partition lag to Prometheus (Micrometer Kafka metrics, Kafka exporter, Burrow) and alert on lag growth and on time-based lag (age of the oldest unprocessed record).
- Diagnose: is lag on all partitions (capacity) or one (a hot key or a stuck record)? Is processing time per record high (slow database call), or is polling blocked?
- Levers: add consumers up to the partition count; raise listener concurrency; batch processing and bulk writes; tune `fetch.min.bytes`, `max.poll.records`; speed up the slow dependency; add partitions when parallelism is the limit (considering key mapping); move heavy work off the poll thread with a bounded queue.
- Protect the system: lag is fine briefly; define an SLO (for example 99% of records processed within 5 seconds) and alert on the SLO, not on a raw number.
- Compare consumed rate against produced rate; if production exceeds capacity permanently, scale or shed.

**Trade-offs and what can go wrong**
Adding consumers beyond the partition count helps nothing. Async hand-off without back-pressure can lose records on crash or grow memory.

**Practical check**
Produce faster than a consumer processes, watch lag grow, then raise concurrency and watch it drain.

**Follow-ups to expect**
- *Lag after a deploy only?* A rebalance or cold caches; check for a single lagging partition.
- *Retention versus lag?* If lag exceeds retention, records are deleted before they are read.

**60-second answer**
I read lag per partition, alert on time-based lag against an SLO, find whether the cause is capacity, a hot key or a slow dependency, and then add consumers or concurrency up to the partition count, batch writes or fix the slow call.

**Further reading**
- [Monitoring Kafka](https://kafka.apache.org/documentation/#monitoring)

### Q76 [senior] How do you handle a poison message and design retries and a dead letter topic in Spring Kafka?
qid: jcq-076
tags: j2ee-cqrs, kafka, error-handling
objective: design

**Start here: the concepts**
A poison message always fails processing. If the consumer retries it forever, nothing behind it is processed. The fix is bounded retries, then parking the record in a dead letter topic (DLT).

**What the interviewer is checking**
Distinguishing transient from permanent failures, and non-blocking versus blocking retries.

**How I answer it**
- Context: a malformed JSON record, or a record referring to an account that does not exist yet.
- Deserialisation failures happen before your code: wrap the deserialiser with `ErrorHandlingDeserializer` so the failure becomes a recoverable error instead of an infinite loop.
- Classify: permanent (validation, parse errors, business rejection) go straight to the DLT; transient (timeouts, deadlocks) are retried with exponential backoff.
- Blocking retries: `DefaultErrorHandler` with `ExponentialBackOff` and a `DeadLetterPublishingRecoverer`; keeps order but blocks the partition during retries. Configure non-retryable exception types.
- Non-blocking retries: `@RetryableTopic` creates retry topics with delays and a DLT; the main flow continues, at the cost of ordering for failed records.
- DLT record carries original topic, partition, offset, exception and stack trace in headers.
- Operations: alert on DLT growth, provide a tool to inspect and replay corrected records, and keep a retention long enough for investigation.
- Ordered per-entity flows should prefer blocking retries with a short limit, or handlers that tolerate out-of-order events.

**Trade-offs and what can go wrong**
Retrying a non-idempotent side effect duplicates it. A DLT that nobody watches is data loss with extra steps.

**Practical check**
Publish a malformed record, confirm it appears in the DLT after retries and that following records continue.

**Follow-ups to expect**
- *What about RabbitMQ?* Dead letter exchanges and per-queue TTL retry queues serve the same role (Q81).
- *Replay?* Re-publish from the DLT to the original topic after the fix, with idempotency.

**60-second answer**
I wrap deserialisers with `ErrorHandlingDeserializer`, treat permanent errors as non-retryable, retry transient ones with exponential backoff, then send failures to a DLT with diagnostic headers, alert on DLT growth and replay after fixing. Non-blocking retry topics trade ordering for throughput.

**Further reading**
- [Spring Kafka non-blocking retries](https://docs.spring.io/spring-kafka/reference/retrytopic.html)

### Q77 [senior] How do you make a consumer idempotent?
qid: jcq-077
tags: j2ee-cqrs, kafka, idempotency
objective: design

**Start here: the concepts**
Brokers deliver at-least-once, so duplicates happen. An idempotent consumer produces the same final state however many times it receives a message.

**What the interviewer is checking**
Atomicity of the dedupe record and the business update.

**How I answer it**
- Context: a redelivered `PaymentCompleted` event would send a second receipt and post a second ledger entry.
- Inbox table: `processed_events(event_id PRIMARY KEY, processed_at)`. In one database transaction, insert the event id and apply the business change; a unique-violation means it was already processed, so acknowledge and skip.
- Natural idempotency: use `UPDATE ... SET status = 'PAID' WHERE id = ? AND status = 'PENDING'` or an upsert, so a repeat changes nothing.
- Version checks: ignore events whose version is not newer than the stored one, which also handles reordering.
- Side effects outside the database (email, third-party API): pass an idempotency key to them, or record a "sent" state in the same transaction as the decision and send from an outbox.
- Retention: keep processed ids at least as long as the broker can redeliver (retention plus retry windows), then purge.
- Offset commit after the transaction commits; if the commit fails, the redelivery is absorbed by the inbox.

**Trade-offs and what can go wrong**
Checking then inserting in two steps races under concurrency; rely on the unique constraint. Keeping the id store in Redis while the business data is in a database splits atomicity.

**Practical check**
Process the same event twice concurrently and confirm one business change and one inbox row.

**Follow-ups to expect**
- *What if events have no id?* Derive a deterministic key from stable fields (aggregate id and version).
- *Cost?* One indexed insert per message; usually acceptable.

**60-second answer**
I record the event id in an inbox table with a unique key inside the same transaction as the business update, make updates naturally idempotent with status guards or versions, pass idempotency keys to external calls and commit the offset after the transaction.

**Further reading**
- [Idempotent consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html)

### Q78 [senior] What does a Schema Registry do, and how do you evolve Avro or Protobuf event schemas safely?
qid: jcq-078
tags: j2ee-cqrs, kafka, schema-registry
objective: design

**Start here: the concepts**
A schema registry stores versioned schemas for message formats such as Avro, Protobuf or JSON Schema and enforces compatibility rules when producers register changes.

**What the interviewer is checking**
That you can describe compatibility modes and their consequence for deployment order.

**How I answer it**
- Context: many consumers read `payment.events`; a field rename must not break them.
- Messages carry a small schema id; the serialiser fetches the schema from the registry and caches it, so payloads stay compact.
- Compatibility modes: `BACKWARD` (new schema can read old data: consumers upgrade first), `FORWARD` (old consumers can read new data: producers upgrade first), `FULL` (both). Confluent's default is `BACKWARD`; `*_TRANSITIVE` checks against all prior versions.
- Safe changes: add a field with a default, remove a field that had a default, add an optional field; unsafe: rename, change a type, remove a required field. Use aliases or a new field and a deprecation period for renames.
- Enforce in CI: check a proposed schema against the registry before merging, and generate classes from the schema file.
- Choosing the format: Avro is compact and schema-first; Protobuf has strong cross-language support and field numbers; JSON Schema is more readable but larger.

**Trade-offs and what can go wrong**
A registry outage can block producers that cannot cache a schema; plan availability and caching. Plain JSON without a schema drifts silently.

**Practical check**
Register a schema, try a breaking change and see the registry reject it under `BACKWARD`.

**Follow-ups to expect**
- *Subject naming?* Topic-name strategy for one schema per topic, record-name strategy when a topic holds several types.
- *Versus API versioning?* Same principle: additive first, version for breaking changes.

**60-second answer**
The registry versions message schemas and rejects incompatible changes. I use `BACKWARD` or `FULL` compatibility, add fields with defaults, avoid renames, verify schemas in CI and choose Avro or Protobuf for compact, evolvable events.

**Further reading**
- [Schema evolution and compatibility](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html)

### Q79 [mid] What are RabbitMQ's exchange types and how do you use them?
qid: jcq-079
tags: j2ee-cqrs, rabbitmq, messaging
objective: concept

**Start here: the concepts**
In RabbitMQ a producer publishes to an exchange; the exchange routes messages to queues through bindings; consumers read from queues. The exchange type decides the routing rule.

**What the interviewer is checking**
Correct routing semantics with realistic examples.

**How I answer it**
- Context: payment notifications, audit and fraud need different subsets of the same events.
- Direct exchange: routes where the routing key equals the binding key exactly (task queues, `payment.created` to one queue).
- Fanout: copies to every bound queue, ignoring keys (broadcast, cache invalidation).
- Topic: wildcard matching on dotted keys (`payment.*.failed`, `payment.#`): flexible routing by category and region.
- Headers: route by message header values instead of the key; rarely used.
- Default exchange: a direct exchange that routes by queue name.
- Spring AMQP: declare `Queue`, `Exchange` and `Binding` beans, use `RabbitTemplate` to publish and `@RabbitListener` to consume, with JSON converters and explicit acknowledge mode.
- Naming: use a convention that includes the domain and the event or command so routing keys stay readable.

**Trade-offs and what can go wrong**
Topic exchanges with many bindings add routing cost. An unroutable message is dropped silently unless `mandatory` or an alternate exchange is configured.

**Practical check**
Bind two queues to a topic exchange with different patterns and publish three keys, then predict and verify the deliveries.

**Follow-ups to expect**
- *Where do messages wait?* In queues, not exchanges.
- *Streams?* RabbitMQ streams offer Kafka-like replay on a log structure.

**60-second answer**
Exchanges route to queues: direct by exact key, fanout to all, topic by wildcard pattern and headers by attributes. I declare them in Spring AMQP and configure alternate exchanges so unroutable messages are not lost silently.

**Further reading**
- [RabbitMQ tutorials: routing and topics](https://www.rabbitmq.com/tutorials)

### Q80 [senior] Kafka or RabbitMQ: how do you choose?
qid: jcq-080
tags: j2ee-cqrs, kafka, rabbitmq, messaging
objective: comparison

**Start here: the concepts**
Kafka is a distributed log optimised for high-throughput streams, replay and many independent consumers. RabbitMQ is a broker optimised for flexible routing and work distribution where messages are removed once acknowledged.

**What the interviewer is checking**
Decision criteria, not brand loyalty.

**How I answer it**
- Context: an order platform needs an event backbone, plus a task system for sending emails and generating PDFs.
- Kafka fits: event streaming, event sourcing and CQRS projections, replay and reprocessing, several consumer groups reading the same data, very high throughput, ordering per key, stream processing with Kafka Streams.
- RabbitMQ fits: complex routing (topic and headers exchanges), per-message TTL and priority, request-reply, work queues with competing consumers and low-latency delivery of individual tasks.
- Delivery model: Kafka consumers pull and track offsets, so replay is trivial; RabbitMQ pushes to consumers with prefetch, and acknowledged messages are gone.
- Operations: Kafka needs capacity planning for partitions and storage; RabbitMQ needs care for queue length and memory, and quorum queues for durability.
- Both can coexist: Kafka for the event backbone, RabbitMQ for task queues or integrations that need routing features.
- Say the criteria you would verify: required throughput, replay needs, ordering scope, routing complexity, team experience and existing platform.

**Trade-offs and what can go wrong**
Using Kafka as a task queue struggles with per-message retry and delay semantics. Using RabbitMQ as a long-term log is not its design.

**Practical check**
Write a table of three use cases and choose a broker for each, with one reason.

**Follow-ups to expect**
- *Can RabbitMQ replay?* Streams add it; classic and quorum queues do not.
- *Ordering in RabbitMQ?* Per queue with a single consumer; competing consumers lose strict order.

**60-second answer**
I choose Kafka for high-volume event streams, replay, multiple consumer groups and per-key ordering, and RabbitMQ for rich routing, per-message TTL, priorities and task or request-reply work. They can coexist, and my choice follows requirements for replay, throughput and routing.

**Further reading**
- [RabbitMQ streams](https://www.rabbitmq.com/docs/streams)

### Q81 [senior] How do you make RabbitMQ messaging reliable: confirms, acks, DLX and prefetch?
qid: jcq-081
tags: j2ee-cqrs, rabbitmq, reliability
objective: design

**Start here: the concepts**
Reliability has three parts: the producer knows the broker accepted the message, the broker keeps it safely, and the consumer acknowledges only after processing.

**What the interviewer is checking**
End-to-end settings, not only "durable queues".

**How I answer it**
- Context: payment instructions must not be lost when the broker or a consumer restarts.
- Producer: enable publisher confirms (`spring.rabbitmq.publisher-confirm-type=correlated`) and returns for unroutable messages (`publisher-returns` with `mandatory`); retry or park unconfirmed messages (or use an outbox, Module 06, Q69).
- Broker: durable queues, persistent messages (`delivery_mode=2`), and quorum queues (Raft-replicated) for important data instead of classic mirrored queues.
- Consumer: manual or after-processing acknowledgement (`AcknowledgeMode.AUTO` acks on successful return in Spring AMQP); `nack` or reject without requeue for poison messages.
- Dead letter exchange (DLX): configure `x-dead-letter-exchange` on the queue so rejected or expired messages are routed to a parking queue; for delayed retry use a retry queue with TTL that dead-letters back to the main queue, with a bounded attempt count in a header.
- Prefetch: `prefetch` (QoS) limits unacknowledged messages per consumer; a small value gives fair dispatch for slow tasks, a larger one raises throughput.
- Idempotent consumers are still required, because redelivery after a lost ack is normal.

**Trade-offs and what can go wrong**
Requeue loops on a poison message spin the CPU; use a retry limit and the DLX. Very high prefetch makes one slow consumer hoard messages.

**Practical check**
Kill a consumer before it acknowledges and confirm the message is redelivered to another.

**Follow-ups to expect**
- *Mirrored queues?* Deprecated in favour of quorum queues.
- *Lazy queues?* Classic queues now page to disk by default in recent versions.

**60-second answer**
I enable publisher confirms and returns, use quorum queues with persistent messages, acknowledge after processing, send rejects to a DLX with a bounded retry queue, set prefetch for fair dispatch and keep consumers idempotent.

**Further reading**
- [RabbitMQ reliability guide](https://www.rabbitmq.com/docs/reliability)

### Q82 [senior] How do you implement request-reply over RabbitMQ, and when is it a bad idea?
qid: jcq-082
tags: j2ee-cqrs, rabbitmq, messaging
objective: design

**Start here: the concepts**
Request-reply sends a request message with a reply queue and a correlation id; the responder publishes the answer to that queue and the requester matches it by correlation id.

**What the interviewer is checking**
Mechanics, timeouts and the argument for not turning messaging into synchronous RPC everywhere.

**How I answer it**
- Context: a service needs a balance check from another service over the broker rather than HTTP.
- Mechanics: the requester sets `replyTo` and `correlationId` message properties; Spring AMQP's `RabbitTemplate.convertSendAndReceive` handles this using Direct Reply-To (`amq.rabbitmq.reply-to`) or a temporary reply queue and blocks with a configured `replyTimeout`.
- The responder is a `@RabbitListener` method that returns a value; Spring sends it to `replyTo` with the same correlation id.
- Timeouts: always set one; on timeout the requester must treat the outcome as unknown, because the responder may still process the request. For payments, send an idempotency key.
- Scaling: multiple responders compete on the request queue; replies return to the specific requester.
- Bad idea when: the caller needs a synchronous result anyway and a direct HTTP or gRPC call would be simpler, lower latency and easier to trace, or when it creates hidden temporal coupling and chains of waiting threads.
- Better for long-running work: reply asynchronously with an event or a callback and a status resource.

**Trade-offs and what can go wrong**
Blocking on replies ties up threads; with virtual threads this is cheaper but the unknown-outcome problem remains.

**Practical check**
Delay the responder past the timeout and show what your caller does and how a retry avoids a duplicate.

**Follow-ups to expect**
- *Direct Reply-To?* A pseudo-queue that avoids creating a reply queue per request.
- *Alternative?* HTTP with idempotency for simple synchronous needs.

**60-second answer**
Request-reply uses `replyTo` and `correlationId`; Spring AMQP's `convertSendAndReceive` wraps it with a timeout. I treat a timeout as unknown outcome and use idempotency keys, and I prefer direct HTTP or asynchronous status flows when the pattern only adds indirection.

**Further reading**
- [RabbitMQ RPC tutorial](https://www.rabbitmq.com/tutorials/tutorial-six-java)

### Q83 [senior] How do you configure Kafka retention and compaction, and what does regulation change?
qid: jcq-083
tags: j2ee-cqrs, kafka, retention
objective: design

**Start here: the concepts**
Kafka deletes old data by time or size (`cleanup.policy=delete`) or keeps only the latest record per key (`cleanup.policy=compact`). Retention is a storage decision, not an archive strategy.

**What the interviewer is checking**
Matching policy to use and recognising that a topic is not a system of record by default.

**How I answer it**
- Context: a payments event topic, a customer-profile changelog and an audit requirement of seven years.
- Time and size: `retention.ms` (for example 7 days) and `retention.bytes` per partition; segments roll by `segment.bytes` and `segment.ms`, and deletion happens by segment.
- Compaction: for state topics such as customer profile or `KTable` changelogs, keep the last value per key; a `null` value (tombstone) deletes the key after `delete.retention.ms`.
- Regulation: Kafka is not a legal archive. Archive to object storage (S3 with object lock) or a warehouse through Kafka Connect and keep the lifecycle there. Tiered storage can lengthen retention cheaply on supported versions.
- Privacy: personal data in long-retained topics conflicts with deletion rights; avoid it, tokenise it, or encrypt per subject and drop the key.
- Sizing: retention times throughput times replication factor gives the disk requirement.
- Consumers that fall behind retention lose data, so alert on lag relative to retention.

**Trade-offs and what can go wrong**
Compaction is not immediate and does not guarantee a single record per key at read time. Long retention increases recovery time and cost.

**Practical check**
Create a compacted topic, write several values per key, wait for compaction and observe the retained values.

**Follow-ups to expect**
- *Replay after retention expired?* Rebuild from the source of truth or the archive.
- *Infinite retention?* Possible with tiered storage, but decide if Kafka should be the record at all.

**60-second answer**
I use time or size retention for event topics and compaction for keyed state, archive regulated data to immutable object storage through Connect, avoid personal data in long-lived topics and size disks from retention, throughput and replication.

**Further reading**
- [Kafka log compaction](https://kafka.apache.org/documentation/#compaction)

### Q84 [senior] What is Kafka Streams, and how would you use it for real-time fraud scoring?
qid: jcq-084
tags: j2ee-cqrs, kafka, kafka-streams
objective: design

**Start here: the concepts**
Kafka Streams is a Java library for stateful stream processing. It runs inside your application, reads from topics, keeps local state in RocksDB backed by changelog topics and writes results back to topics.

**What the interviewer is checking**
Topology concepts and operational realities such as state and rebalancing.

**How I answer it**
- Context: flag a card that makes more than N payments in 10 minutes, or an amount far above its average.
- Topology: source `payment.initiated`, `filter` and `mapValues`, `groupByKey` on card id, `windowedBy` a tumbling or hopping window, `aggregate` count and sum into a state store, `join` with a `KTable` of risk profiles, then `branch` into `fraud.review` and `fraud.approved`.
- State: local RocksDB stores with changelog topics for recovery; standby replicas shorten failover.
- Time: event time with grace periods for late events; choose windows that match the business rule.
- Guarantees: `processing.guarantee=exactly_once_v2` for Kafka-to-Kafka processing.
- Scaling: parallelism equals the number of input partitions; co-partitioning is required for joins.
- Testing: `TopologyTestDriver` for fast tests without a broker.
- Alternatives: Flink for heavy stateful analytics, or simple consumers plus Redis for basic velocity checks.

**Trade-offs and what can go wrong**
Large state increases restore time after a failure. Repartitioning for a different key adds an internal topic and latency.

**Practical check**
Test a windowed count with `TopologyTestDriver`, including a late event.

**Follow-ups to expect**
- *KStream versus KTable?* A stream of events versus a changelog of latest values per key.
- *Where do ML scores come from?* Call a model service asynchronously and join the result.

**60-second answer**
Kafka Streams runs stateful topologies in my service: key by card, window, aggregate in a fault-tolerant state store, join with risk profiles and branch to review or approve topics, with exactly-once between topics. Parallelism follows input partitions, and state restore time is the main operational concern.

**Further reading**
- [Kafka Streams](https://kafka.apache.org/documentation/streams/)

### Q85 [mid] What is Kafka Connect and where does it fit in data integration?
qid: jcq-085
tags: j2ee-cqrs, kafka, kafka-connect
objective: concept

**Start here: the concepts**
Kafka Connect is a framework for running connectors that move data between Kafka and external systems without custom code: source connectors read into Kafka and sink connectors write out.

**What the interviewer is checking**
Where Connect beats hand-written consumers, and its operational model.

**How I answer it**
- Context: stream database changes to Kafka and land events into object storage and a search index.
- Source examples: Debezium for change data capture from PostgreSQL or MySQL, JDBC source for simple polling, file sources.
- Sink examples: S3, Elasticsearch or OpenSearch, JDBC sink, data warehouse sinks.
- Features: distributed workers with automatic task rebalancing, offset tracking, converters (Avro, JSON) and single message transforms (SMT) for light changes such as routing or masking.
- Errors: configure `errors.tolerance`, `errors.deadletterqueue.topic.name` and logging for sink connectors so bad records do not stop the connector.
- Operations: manage connector configuration as code, secure credentials with config providers, monitor connector and task status and lag.
- For the outbox pattern Debezium's outbox event router reads the outbox table and publishes events (Module 06, Q69).

**Trade-offs and what can go wrong**
SMTs are not a place for business logic. Connector upgrades and schema changes need testing, since a failing task can stall data silently.

**Practical check**
Run a file or JDBC source connector locally and watch records appear on a topic.

**Follow-ups to expect**
- *Connect or custom consumer?* Connect for standard systems; custom code for specific business logic.
- *Exactly-once?* Supported by some source and sink connectors in recent versions.

**60-second answer**
Kafka Connect runs managed source and sink connectors, such as Debezium CDC and S3 or search sinks, with offsets, scaling and dead-letter handling. I use it for standard integrations and keep business logic in services.

**Further reading**
- [Kafka Connect](https://kafka.apache.org/documentation/#connect)

### Q86 [senior] Which Spring Kafka producer and consumer settings do you set for a payments service?
qid: jcq-086
tags: j2ee-cqrs, kafka, spring-boot
objective: coding

**Start here: the concepts**
Defaults favour throughput over safety in some versions and settings; for money-related events I set safety and visibility explicitly.

**What the interviewer is checking**
A reasoned configuration, not a list of properties.

**How I answer it**
- Context: a service publishes payment events and consumes fraud decisions.
- Producer safety: `acks=all`, `enable.idempotence=true`, `retries` high with `delivery.timeout.ms` bounding total time, `max.in.flight.requests.per.connection<=5`; use the entity id as the key; serialiser with the schema registry.
- Producer throughput: `linger.ms` (a few milliseconds) and `batch.size` to batch, `compression.type=lz4` or `zstd`.
- Topic and broker: `replication.factor=3`, `min.insync.replicas=2`, `unclean.leader.election.enable=false`.
- Consumer: `enable.auto.commit=false` with Spring's `AckMode.RECORD` or `BATCH` after processing, `auto.offset.reset` chosen deliberately (`earliest` for new projections, `latest` for notifications), `max.poll.records` and `max.poll.interval.ms` sized to processing time, `isolation.level=read_committed` if reading transactional topics, the cooperative sticky assignor.
- Listener: `concurrency` up to the partition count, `ErrorHandlingDeserializer`, a `DefaultErrorHandler` with backoff and a DLT recoverer (Q76).
- Observability: enable Micrometer observation for traces and metrics.
- Graceful shutdown and idempotent handlers (Module 02, Q23; Q77).

**Trade-offs and what can go wrong**
`acks=all` with `min.insync.replicas=2` makes producers fail when two replicas are down; that is the intended safety, so choose it consciously. `linger.ms` adds latency.

**Practical check**
Stop one broker and confirm producers still succeed; stop two and confirm they fail rather than lose data.

**Follow-ups to expect**
- *Why disable auto commit?* It can commit before processing finishes and lose work.
- *Batch listener?* Higher throughput for bulk writes, at the cost of larger redelivery units.

**60-second answer**
For payments I set `acks=all` with idempotence, replication factor 3 and `min.insync.replicas=2`, key by entity id, disable auto commit, size poll settings to processing time, use the cooperative assignor, wrap deserialisers, configure DLT error handling and keep handlers idempotent.

**Further reading**
- [Spring for Apache Kafka reference](https://docs.spring.io/spring-kafka/reference/)
