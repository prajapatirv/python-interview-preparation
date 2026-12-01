# AWS backend engineering and project discussion

Questions 172–197 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Trace an asynchronous image-processing job

An S3 upload feeds SQS and a Lambda consumer. A worker finishes generating a thumbnail and times out before deleting its message. The visibility timeout expires and another worker receives it. Derive the output identity from the input object version, make publication idempotent, and record the version processed. Track oldest queue age alongside errors because retries can mask slow progress. Isolate the output prefix to avoid recursive notifications.

## AWS — Java Backend Engineer / Compute, containers & deployment

### Q172 [mid] EC2 vs ECS vs EKS vs Lambda; when would you choose each?
qid: 0b049c90dde4
objective: comparison

**60-second answer**

EC2 gives host and OS control with patching responsibility. ECS schedules containers with AWS-native operations, including Fargate for managed compute. EKS fits teams needing Kubernetes APIs and their ecosystem. Lambda runs event-driven handlers with managed scaling and bounded execution duration. Compare startup latency, utilization and operational ownership against the workload.

**The concepts in practice**

A long-running Spring API using standard containers and a small operations team might fit ECS on Fargate. If the workload requires a custom host agent, specific hardware or low-level tuning, EC2 gives more control. A team already operating Kubernetes controllers and policies may value EKS. A short bursty event transformation can suit Lambda if its duration, startup and concurrency constraints fit.

**Interview follow-up**

How would you justify cost? Compare the same workload including idle capacity, startup spikes, network and storage charges, operational staffing and recovery objectives. A service running continuously near full utilization has different economics from a sporadic job.

### Q173 [mid] How does AWS Lambda work? Cold starts, concurrency, timeout and memory settings.
qid: 6a9d7fedeed1

**60-second answer**

Lambda initializes an execution environment, loads the Java runtime and handler, invokes it and may reuse the environment. Reuse clients across calls while keeping request data local. Cold starts affect tail latency. Memory setting also influences CPU allocation. Bound timeout and downstream concurrency, and measure initialization separately from handler duration.

**The concepts in practice**

A cold Java invocation loads runtime, classes and initialization code before the handler runs. Reused environments can retain an SDK client and connections, reducing setup, but cannot be relied on to retain durable state. At 200 requests/s averaging 250 ms, about 50 concurrent executions are needed at steady state, with extra headroom for variance.

**Interview follow-up**

What experiment would you run? Separate initialization time from handler duration, vary memory and measure duration, error rate and cost per completed job. A larger memory setting may lower runtime; shorter duration alone does not prove lower cost.

### Q174 [mid] Lambda synchronous vs asynchronous invocation; retries and DLQ / destinations.
qid: e22ab6169ccd
objective: comparison

**60-second answer**

For direct synchronous calls the caller receives the result and decides whether to retry. Asynchronous invocation queues the event and Lambda normally retries function errors up to two additional times. Configure event age, attempts and a failure destination or DLQ. SQS event-source mappings instead follow queue visibility and redrive settings. Make each handler replay-safe.

**The concepts in practice**

For synchronous API Gateway→Lambda, the client sees the request outcome and the caller's retry policy matters. For asynchronous event invocation, acceptance means Lambda queued the event; the handler may subsequently fail and be tried again. For SQS, the poller reads from the queue and failed messages can reappear after visibility expiry. Identify the invocation path before specifying retries. [AWS invocation retries](https://docs.aws.amazon.com/lambda/latest/dg/invocation-retries.html)

**Interview follow-up**

Where do terminal failures go? Configure an async failure destination or DLQ for the async invocation path, and a redrive policy on the source queue for SQS. Alert on failure destinations and make replay safe after partial completion. [AWS Lambda retry behavior](https://docs.aws.amazon.com/lambda/latest/dg/invocation-retries.html)

### Q175 [senior] How do you deploy a Spring Boot service on EC2, ECS or EKS?
qid: 21ace0bc071a

**60-second answer**

Build and test one immutable version. On EC2 run the JAR under a supervised service or bake an image and roll an autoscaling group. On ECS deploy a task-definition revision pointing to the image digest. On EKS update a Deployment behind a Service. Inject configuration and workload identity, pass readiness checks, drain old traffic and retain the prior version.

**The concepts in practice**

Promote one tested image digest from staging to production. In ECS create a new task definition revision, update the service, wait for healthy target registrations and let old tasks drain. In EKS apply the new pod template and observe rollout and readiness. For EC2 rotate immutable instances behind a load balancer or supervise a versioned JAR with controlled rollback.

**Interview follow-up**

What proves a deploy actually works? Check an application-level read/write flow, error rate, saturation and the new version's share of traffic. A successful container start alone cannot detect invalid DB permissions or a schema incompatible with old instances.

### Q176 [mid] Docker image layers, multi-stage builds, health checks and container resource limits.
qid: b656bb1636d4

**60-second answer**

Docker caches filesystem layers, so separating dependencies from frequently changing app code improves rebuilds. A multi-stage build copies only runtime artifacts into the final image. Set CPU and memory limits and leave headroom beyond JVM heap for metaspace, stacks and native buffers. Separate liveness from readiness so a slow dependency cannot trigger a restart storm.

**The concepts in practice**

For an image containing application code plus dependencies, a code-only edit should ideally rebuild only a late layer. Build in a JDK stage and copy the artifact to a suitable runtime stage. A container limit of 1 GiB cannot all become Java heap because native buffers, loaded classes, code cache and stacks also need memory.

**Interview follow-up**

What produces the symptom “killed without Java heap error”? The container can exceed its memory limit before the heap is full. Inspect termination reason and resident memory alongside heap and GC metrics. Use graceful shutdown and allow enough termination time for in-flight work.

### Q177 [senior] How does Kubernetes manage pods, deployments, services, ingress and autoscaling?
qid: 92c2f2273c4f

**60-second answer**

A Pod runs one or more colocated containers. A Deployment reconciles replica sets and rolling updates. A Service supplies a stable address over ready pods. An Ingress with a controller routes external HTTP traffic. HPA adjusts replica counts from metrics; scaling pods still needs node capacity and a dependency able to absorb the added load.

**The concepts in practice**

During a Deployment rollout, new pods become endpoints only after readiness succeeds. A Service balances across eligible backends, and an Ingress controller can route requests for /orders to that Service. HPA may request more replicas when CPU rises, but unschedulable pods cannot help until nodes have capacity. Requests and limits affect scheduling and observed utilization.

**Interview follow-up**

How would you diagnose pods running but no traffic? Check labels against the Service selector, endpoint readiness, target port, ingress routing and health checks in order. Each layer can be healthy in isolation while the route between two layers is broken. [Kubernetes probe behavior](https://kubernetes.io/docs/concepts/workloads/pods/probes/)

### Q178 [senior] Blue-green vs canary vs rolling deployment; rollback strategy.
qid: 3093473f1d60
objective: comparison

**60-second answer**

Blue-green keeps two environments and switches traffic quickly at extra capacity cost. Canary sends a subset to the new version and compares health. Rolling gradually replaces old replicas. Choose rollback thresholds on errors and tail latency, and retain compatible schema and event formats because old and new processes may overlap or resume after rollback.

**The concepts in practice**

For a risky serializer change, send a small canary a representative fraction of traffic. Compare error rate, latency and decoded payload correctness against the control cohort. If it fails, stop increasing traffic and route back. Blue-green offers rapid switching when two complete environments fit the budget; rolling updates usually keep both versions active during transition.

**Interview follow-up**

What can prevent rollback even if the previous image is available? A destructive database migration or irreversible event format change. Use an expand-and-contract rollout and support old readers before shifting all writers to the new format.

## AWS — Java Backend Engineer / Storage, databases & messaging

### Q179 [mid] S3 storage classes, versioning, lifecycle policies, encryption and pre-signed URLs.
qid: 1a7a08c8936f

**60-second answer**

Choose S3 storage class from access frequency, retrieval delay and cost. Versioning preserves earlier object versions and lifecycle rules transition or expire versions. Use server-side encryption with appropriate key permissions. A pre-signed URL delegates a specific operation for bounded time under the signer's permissions. Treat it as a bearer credential and scope key and lifetime tightly.

**The concepts in practice**

For signed upload of a customer invoice, authorize the customer first, generate a unique object key and a short-lived signed operation, and validate the uploaded object before use. With versioning, replacing a key creates a new version; lifecycle rules can expire noncurrent versions to control retained cost. Archive tiers change restore time and retrieval cost.

**Interview follow-up**

Does URL expiry remove the object or revoke all access? Expiry restricts the signature's use subject to credential lifetime and policy. The object persists under its own permissions. Keep the URL out of logs and consider version-specific reads where content identity matters.

### Q180 [senior] S3 event notifications; avoiding duplicate event processing.
qid: a70ebb1fa2db

**60-second answer**

S3 notifications can repeat and arrive out of order. Identify the object by bucket, key and version where available, and use event type plus sequencer where appropriate for same-key events. Claim work conditionally and couple completion with the durable effect or an idempotent sink. Avoid triggering the same pipeline on its own output prefix.

**The concepts in practice**

An uploader overwrites reports/today.csv twice. Deduplicating only on key would discard the second legitimate version. With versioning, fetch the specific notified version, derive a stable job identity and write output to a separate prefix. If the older event arrives last, a conditional version/progress check prevents it overwriting a newer result.

**Interview follow-up**

What if a worker crashes after storing an “in progress” marker? A permanent marker could suppress the job forever. Use an expiring lease or resumable state and an idempotent output so abandoned work can be reclaimed safely. [S3 event notification semantics](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-how-to-event-types-and-destinations.html)

### Q181 [mid] RDS vs DynamoDB; relational vs NoSQL data modeling.
qid: 7491bde1f457
objective: comparison

**60-second answer**

RDS fits relational constraints, joins and transactions with relatively flexible queries. DynamoDB fits known key-based access patterns at distributed scale. Model an order history around customer key and time-ordered sort key if the dominant query is recent customer orders. Price the secondary indexes and write amplification needed for other views.

**The concepts in practice**

For “list the last 20 orders for customer C,” a DynamoDB partition key for C and sortable time-plus-ID sort key permits one bounded query. For “join orders, refunds and tax lines under several evolving report filters,” a relational schema and indexed queries may be easier to evolve. Both services require explicit capacity, backup and recovery planning.

**Interview follow-up**

How would you handle an access pattern added six months later? Evaluate a secondary index or derived read model, estimate backfill time and write amplification, and test hot keys. A table scan on each interactive request is rarely a viable long-term access plan.

### Q182 [senior] DynamoDB partition key, sort key, GSI, LSI, hot partitions and capacity modes.
qid: 7ab3f38624b8

**60-second answer**

Partition key determines distribution, while a sort key orders items within that key. A GSI permits an alternate partition and sort key with eventual reads. An LSI retains the table partition key with a different sort key and is defined at creation. Provisioned and on-demand modes change capacity management. Neither cures an extremely skewed partition key.

**The concepts in practice**

For a table keyed by customer and order timestamp, a GSI keyed by order status can serve a new query but may concentrate writes under a few status values. Add a justified bucket such as date or shard when needed, knowing the reader must query multiple buckets. An LSI changes the per-customer ordering but keeps the same distribution key.

**Interview follow-up**

Can a strongly consistent read of the base table guarantee the corresponding GSI query is up to date? GSI propagation is asynchronous. Read the authoritative table for a read-after-write decision requiring fresh state. [DynamoDB read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)

### Q183 [senior] DynamoDB conditional writes, transactions, TTL and optimistic locking.
qid: 99f1a07552a5

**60-second answer**

A conditional update such as version=expected atomically rejects a stale write while incrementing the version on success. A transaction can coordinate multiple item checks and mutations at higher cost. TTL deletion is asynchronous, so filter expired items or test expiry during critical operations. Use conditional creation for a deduplication record.

**The concepts in practice**

A client reads version 4 and asks to update the item with a condition that version still equals 4. The winning update sets version 5; the competing writer's condition fails and it must reload before revising its decision. For a reservation affecting stock and an idempotency marker, put both conditional changes into one transaction when supported.

**Interview follow-up**

Can TTL enforce that an expired reservation is instantly unavailable? Background deletion may lag. Check the expiry value in the request's business condition. Treat physical removal as cleanup and plan for clock requirements when deciding expiry. [DynamoDB TTL semantics](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html)

### Q184 [mid] SQS Standard vs FIFO; visibility timeout, long polling, DLQ and redrive.
qid: d5c1cdeea0ce
objective: comparison

**60-second answer**

Standard queues favor throughput with possible duplicates and best-effort order. FIFO orders within each message group and deduplicates sends within a bounded window. A received message becomes temporarily invisible and must be deleted after success. Extend visibility for long jobs, use long polling to reduce empty polls, and redrive DLQ messages after resolving the cause.

**The concepts in practice**

A worker receives a message, begins a 90-second job and has a visibility timeout of 30 seconds. Another worker can receive the same message before the first finishes. Extend visibility while making progress or choose a suitable initial timeout, and delete only after the effect is durable. If the worker disappears, visibility expiry enables recovery.

**Interview follow-up**

Why can FIFO still need consumer idempotency? FIFO send deduplication and message-group ordering do not atomically couple your database update to DeleteMessage. A crash between those calls can repeat a completed effect. [SQS visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

How does long polling help, and what is its limit? A receive with WaitTimeSeconds greater than zero (at most 20, or set ReceiveMessageWaitTimeSeconds on the queue) waits until a message arrives or the wait ends. Short polling returns immediately and queries only a subset of servers, so it can return empty even when messages exist. Long polling queries all servers, cutting empty responses and request cost. The client's read timeout must exceed the wait time. It lowers cost and latency but does not change visibility, ordering or duplicate behaviour, so the worker still deletes only after the effect is durable. [SQS long polling](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-short-and-long-polling.html)

### Q185 [fresher] SNS vs SQS; fan-out pattern; SNS to SQS subscription.
qid: cdd6e5f00b7f
objective: comparison

**60-second answer**

SNS pushes a publication to subscribers. SQS buffers work for consumers that pull at their own pace. Subscribe separate queues for billing and analytics to one order topic, grant the topic permission to send to each queue, and use filters for selective delivery. Each team can retry and drain its backlog independently.

**The concepts in practice**

For OrderPlaced, publish once to SNS and subscribe separate SQS queues for billing and analytics. A billing worker deleting its message does not remove the copy queued for analytics. Each queue can set its own DLQ and scale against its downstream capacity. Multiple workers on a single queue instead compete for work.

**Interview follow-up**

What failure should you monitor before the worker even sees a message? Topic-to-queue delivery can fail due to resource policy or encryption-key permissions. Track publishing, subscription delivery and worker consumption separately so a quiet queue is not mistaken for healthy processing.

### Q186 [mid] EventBridge vs SNS vs SQS; event-driven architecture use cases.
qid: 2a54ccb8c86f
objective: comparison

**60-second answer**

EventBridge routes structured events with content-based rules across sources and targets. SNS suits straightforward push fan-out. SQS supplies durable work buffering and backpressure. For an order-created integration, route matching events through EventBridge to a fulfillment queue, then let workers scale to the backlog. Define schema ownership and failure destinations.

**The concepts in practice**

For partner events arriving in a shared bus, use EventBridge rules to select event type and attributes and route matching events to distinct targets. A fulfillment queue smooths bursts when workers scale slowly. An SNS topic can implement simpler fan-out where the publisher and subscriber model already fits. Define event identity and schema before choosing routing infrastructure.

**Interview follow-up**

What if a consumer needs deterministic ordering or historical replay? State the exact required ordering scope, retention and replay window. A router by itself does not establish order across downstream workers. Choose storage and consumer processing semantics to meet those requirements.

### Q187 [mid] Kinesis vs Kafka; shards, ordering and consumer scaling.
qid: 6316111dbc47
objective: comparison

**60-second answer**

Kinesis Data Streams uses shards and partition keys, while Kafka uses partitions and offsets. Consumers checkpoint progress and can replay within retention. Key choice controls ordering and hot spots. Compare managed integration, retention, client ecosystem and consumer throughput. More consumers in one Kafka group cannot increase active partition readers beyond partition count.

**The concepts in practice**

For device readings, choose a key that keeps one device's records together while distributing many devices across shards or partitions. Consumers maintain progress and can reread retained history to build a new projection. A single hot device can dominate one shard/partition even when aggregate throughput is low; splitting it changes the ordering contract.

**Interview follow-up**

What would distinguish Kinesis from managed Kafka in a design review? Compare the consumer libraries and connector ecosystem your team already operates, throughput distribution, retention/replay needs and operational controls. Show how each proposed design would recover from a stalled consumer.

## AWS — Java Backend Engineer / Security, networking, observability & operations

### Q188 [mid] IAM users, roles, policies and least-privilege access; role assumption.
qid: bf66b0c1b4a9

**60-second answer**

IAM users are long-lived identities. Roles provide temporary credentials through an assumption flow controlled by a trust policy. Permissions policies scope allowed actions, resources and conditions. Give a task role read access only to the required object prefix, and keep deployment permissions on a separate role. Evaluate explicit denies and resource policies when debugging.

**The concepts in practice**

In ECS, the task execution role supports infrastructure actions such as pulling an image or sending logs, while the application task role grants the running code its data access. To read invoices grant the app role only the required bucket actions and key prefix, and any necessary KMS permissions. Avoid embedding an IAM user's access key in the image.

**Interview follow-up**

Why can an allow policy still yield AccessDenied? Check the assumed principal, resource policy and explicit denies including organization guardrails. For cross-account role use, both the trust relationship and permission to assume the role matter. [Amazon ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)

### Q189 [mid] Secrets Manager vs SSM Parameter Store vs KMS.
qid: d7e8d73d9655
objective: comparison

**60-second answer**

Secrets Manager stores secrets with versioning and rotation workflows. Parameter Store handles hierarchical configuration and SecureString parameters. KMS manages encryption keys and cryptographic operations. A Spring service can fetch a secret with workload credentials, use KMS-backed decryption where permitted and cache briefly while supporting rotation.

**The concepts in practice**

For a rotating database password, store the secret with a rotation workflow and allow the service role to fetch only that secret. The app may cache it, then refresh on expiry or a credential failure with a bounded policy. Parameter Store suits ordinary environment configuration; a KMS key controls cryptographic operations underlying encrypted values.

**Interview follow-up**

What breaks during rotation? A pool might hold old sessions while new connections request a cached obsolete password. Test the overlap and refresh behavior without logging secrets. Also test recovery permissions, since an operator may restore the database under a different role.

### Q190 [senior] How does envelope encryption work? Encrypting data in S3 and RDS.
qid: 61a511dabec5

**60-second answer**

Envelope encryption uses a data key to encrypt the payload and a KMS key to wrap the data key. Store the encrypted data key with ciphertext and restrict decryption permissions. S3 SSE-KMS and RDS encryption manage this integration for their respective storage. Plan key access for restore and recovery as well as normal reads.

**The concepts in practice**

A service encrypting a large object can use a short-lived plaintext data key locally and store the wrapped data key alongside ciphertext. On read, an authorized principal asks KMS to unwrap the data key, then decrypts the data. The master key remains within KMS. For managed storage, the service integrates this workflow on your behalf.

**Interview follow-up**

What must a disaster recovery test verify? That the restored service principal can use the intended KMS key and restore/read representative data. Recovering bytes without the needed key permissions can still leave a service unavailable.

### Q191 [mid] VPC, public/private subnets, route tables, NAT Gateway and Security Groups.
qid: 91b3111d2044

**60-second answer**

A VPC contains subnets and route tables. A public subnet has a route to an internet gateway; a workload also needs suitable addressing and permissions for direct internet access. Private workloads can reach external IPv4 endpoints through a NAT gateway without accepting unsolicited inbound connections. Stateful security groups restrict traffic, for example allowing DB ingress only from the app group.

**The concepts in practice**

An application in a private subnet sends traffic for a public IPv4 endpoint through its subnet route to a NAT gateway, which itself needs appropriate public routing. To connect to RDS within the VPC, traffic can stay private and the DB security group can allow connections from the application security group. No public DB address is required.

**Interview follow-up**

How do you isolate a timeout? Check DNS resolution, routing, subnet ACLs, security groups and destination listener. An IAM permission grant cannot fix a missing network route; conversely a successful TCP connection does not establish database authentication.

### Q192 [mid] ALB vs NLB; health checks and target groups.
qid: 1f35432e3226
objective: comparison

**60-second answer**

ALB routes HTTP traffic by application-level attributes such as host and path. NLB handles transport-level flows such as TCP and UDP and suits workloads needing static addresses or non-HTTP protocols. Register backends in target groups and configure health checks that reflect ability to serve. Drain connections before terminating a healthy target.

**The concepts in practice**

A storefront and an order API share a hostname but use different HTTP paths. An ALB listener can route each path to a different target group. A custom TCP service can fit NLB because HTTP parsing is unnecessary. Define health checks against a meaningful target port and coordinate deregistration delay with application shutdown.

**Interview follow-up**

What if a target reports healthy but production calls fail? The health check may exercise only a shallow endpoint. Run an independent synthetic business request and inspect target versus load-balancer error metrics before concluding the application is healthy.

### Q193 [mid] CloudWatch Logs, Metrics, Alarms and dashboards; custom application metrics.
qid: 8f5341c58728

**60-second answer**

CloudWatch Logs stores diagnostic events, Metrics stores time series, Alarms evaluate thresholds or anomaly conditions and dashboards display trends. Publish request count, failure count and duration distributions by bounded dimensions such as route and environment. Keep request IDs in logs. Alert on user-facing symptoms and use resource saturation metrics for diagnosis.

**The concepts in practice**

For checkout, publish completed request count, errors and a latency distribution. Build an alarm on error rate with a traffic floor so one failing test request during an idle night does not page everyone. Link from the dashboard to logs filtered by route and trace ID. Keep customer/order IDs out of metric dimensions to control cardinality.

**Interview follow-up**

How can an average be misleading? A small group of requests waiting seconds can leave average latency acceptable while p99 breaches the SLO. Compare percentiles, throughput and sample count over the same window.

### Q194 [mid] CloudTrail vs CloudWatch; tracing with X-Ray / OpenTelemetry.
qid: 514ed4d8f926
objective: comparison

**60-second answer**

CloudTrail records AWS API activity, useful for discovering who changed a role before an outage. CloudWatch shows operational logs, metrics and alarms. Distributed traces link request spans across services. Instrument with OpenTelemetry, propagate trace context, and export to a backend such as X-Ray. Sampling affects which individual traces are available.

**The concepts in practice**

Suppose error rate rises immediately after a policy deployment. CloudWatch metrics establish timing and impact; application logs reveal AccessDenied; CloudTrail management events can identify the policy change and actor. A trace shows which service call actually failed and how the failure propagated back to the client.

**Interview follow-up**

Can you assume every data access is in CloudTrail? Event coverage and selected data events depend on configuration. Verify logging before relying on it for an audit. Trace sampling also means absence of a trace is insufficient evidence that a request never occurred.

### Q195 [senior] How do you troubleshoot Lambda timeout, throttling, out-of-memory and permission errors?
qid: ed63b8ce9bb7

**60-second answer**

For timeout inspect duration near the configured limit and trace blocked network or database calls. For throttling compare concurrency against reserved or regional capacity and downstream limits. For OOM compare maximum memory and allocation profiles, including JVM native usage. For permission errors inspect the exact denied action, resource, execution role and any key or resource policy.

**The concepts in practice**

If a Lambda runs exactly to the timeout, break duration into initialization, outbound connection and downstream work. If many requests never start and throttles rise, inspect concurrency quotas and burst arrival instead. For an out-of-memory case check memory usage plus native allocations, then measure the effect of memory configuration or smaller batches.

**Interview follow-up**

How do permissions errors differ? They often identify a denied action and resource. Verify the actual execution role, resource and key policies; increasing timeout or memory will not fix a permission denial. Reproduce with the same trigger path and execution identity.

### Q196 [architect] How do you design a highly available and fault-tolerant backend on AWS?
qid: 344c53da0694

**60-second answer**

Start with availability target, recovery time and acceptable data loss. Spread stateless replicas across availability zones behind a load balancer, use multi-AZ database failover and buffer async work durably. Enforce deadlines and replay safety. Test zone loss and restore backups. Cross-region recovery requires an explicit data replication, routing and failback plan.

**The concepts in practice**

Choose explicit objectives, for example a 30-minute recovery time and five-minute maximum acceptable data loss, as hypothetical requirements. Multiple AZs can cover an instance or zone failure, while a regional outage needs a tested regional recovery plan. Replication can also copy accidental deletes, so keep recoverable backups and test point-in-time restore.

**Interview follow-up**

How do you know the design meets its objectives? Time a failover drill from detection to successful customer operations and compare recovered data to the last acknowledged writes. Include DNS, KMS, secrets, queue consumers and downstream dependencies in the exercise.

### Q197 [senior] How do you manage infrastructure using CloudFormation or CDK and deploy through CI/CD?
qid: 9931b24a7290

**60-second answer**

CloudFormation reconciles declared resources as stacks. CDK synthesizes constructs into CloudFormation templates. In CI validate and synthesize, review a change set for replacement or deletion, deploy with a constrained role and verify health before promotion. Handle stateful resource retention and backward-compatible migrations explicitly. Detect drift and exercise rollback before a production emergency.

**The concepts in practice**

For an ECS service update, synthesize a CDK stack, inspect the CloudFormation change set and flag replacement of stateful resources. Deploy a reviewed artifact and template, wait for service health and verify an actual request. A separate environment should differ through explicit parameters or account context while retaining the same source definition.

**Interview follow-up**

What if rollback is blocked by data state? Define retention and backup policies and split destructive migrations into separate releases. Detect manual drift before rollout so a stack update does not unexpectedly replace an operator's emergency change.

## Quick senior-level project discussion

These are rehearsal examples. Substitute your own ownership, constraints, measurements and outcomes when answering.

### P1 [senior] Walk through one backend service you owned, including APIs, data model, traffic and dependencies.
qid: 5e080ecd64b4
objective: behavioral

**60-second answer**

Start at one request. For an order service, POST /orders accepts a cart and an idempotency key. In one transaction it stores the order, lines and an outbox event. Payment and fulfillment consume events and report state transitions. Explain why the order ID is the aggregate key, which calls are on the latency-critical path, and how a client retrieves pending status. Give measured peak requests per second, p95 and database headroom from your own service. Mark which design decisions you personally owned.

**The concepts in practice**

Imagine the interviewer asks where correctness lives during a checkout timeout. Draw client→order API→database as the synchronous path and outbox→payment worker as the asynchronous path. Explain the unique constraint that prevents duplicate orders, the state a customer can see while payment is pending, and how an operator identifies stuck work. Name the operation you personally changed.

**Interview follow-up**

If asked about scale, connect measured traffic to capacity. For example estimate concurrency as request rate times service time, then explain which resource saturated first on your own measurements. Distinguish direct observations from estimates and avoid giving a rehearsal number as production evidence.

### P2 [senior] Describe a production incident, its root cause and permanent fix.
qid: 0007afe85381
objective: behavioral

**60-second answer**

Example: checkout latency rises while CPU stays flat. Traces show requests waiting for database connections and thread samples show a payment call inside an open transaction. Temporarily limit payment concurrency to restore capacity. Move remote work outside the transaction and use a persisted pending state with reconciliation. Prove the cause by injecting a slow dependency under load and comparing pool wait and completion rates before and after the change.

**The concepts in practice**

Construct a timeline with an observation, a hypothesis and a test. Example: p95 rose while CPU stayed flat; traces showed pool waits; slow payment calls overlapped open transactions. Limit concurrency to restore service, then separate the external call from the database transaction. Show the same failure injection before and after the permanent fix.

**Interview follow-up**

What alternative explanation did you rule out? Compare query execution time with connection acquisition time and check database utilization. End with detection latency, user impact and the specific alert or invariant that would catch a recurrence earlier.

Fill in your own incident:

The example above is a rehearsal pattern, not your history. Replace each blank with something you can defend from your own experience: symptom and how it was noticed; the first hypothesis and what disproved it; the evidence that confirmed the cause (a trace, thread dump or metric, with its value); the mitigation and how long recovery took; the permanent fix and how you proved it; the alert or invariant added afterwards. If you cannot fill a blank, choose a different incident rather than inventing one.

### P3 [senior] What performance improvement did you deliver and how did you measure it?
qid: 33ee79c73b26
objective: behavioral

**60-second answer**

For an order listing, establish request mix, dataset size, query count, warm-up and baseline p95. Trace a page that loads one customer per order, replace repeated round trips with a projection, then rerun the same workload. Inspect the query plan and payload size as well as latency. Describe the trade-off if the endpoint now fetches extra columns. Use measured before/after figures and check correctness for empty pages and repeated customers.

**The concepts in practice**

Explain how you isolated causation. Warm both versions, use identical representative datasets and concurrency, and inspect both correctness and latency distributions. For a page with 20 orders and distinct customers, compare the SQL count versus page size before and after a projection. Lowering query count while doubling payload size might still harm total performance.

**Interview follow-up**

What if your “after” period had less traffic? A simple time comparison is confounded. Run a controlled replay or concurrent canary with comparable cohorts and report sample size, p95, CPU and database load together.

### P4 [senior] How did you change a database schema without downtime?
qid: 2ed9e9eaecd4
objective: behavioral

**60-second answer**

To rename a required column, add a nullable replacement, deploy compatible writers and backfill in bounded, resumable batches. Account for old binaries still writing only the old field. Reconcile mismatches after they retire, switch reads behind a flag and verify invariants. Enforce constraints using the engine's online facilities where available. Remove the old field in a later release after the rollback window.

**The concepts in practice**

During a column rename, an old binary can write to the old field after a batch already backfilled that row. Cover the mixed-version window with a compatible writer or synchronization strategy, reconcile differences, and verify read parity before moving readers. Bound batches so lock time, replica lag and transaction log growth stay manageable.

**Interview follow-up**

Where is the rollback point? Before dropping the old column, a flag can send reads back if it still reflects current writes. Once cleanup removes old data or changes its meaning, rolling back the image alone cannot restore compatibility.

### P5 [senior] Which design decision changed after a scaling or reliability issue?
qid: 94ed1cf29268
objective: behavioral

**60-second answer**

Example: analytics events were keyed only by tenant to preserve order, and one large tenant saturated a partition. Establish which operations truly require order. If order is per shipment, repartition by shipment ID and version events. Cut over at a known boundary or reconcile overlapping streams. Compare maximum partition lag, end-to-end event age and lost or repeated state transitions. Explain why adding consumers alone could not drain the hot partition.

**The concepts in practice**

For the hot-tenant example, quantify both the aggregate lag and the worst partition's event age. If global order per tenant is a genuine requirement, sharding by shipment would violate it. Establish that only shipment updates require order, then define a migration fence or versioned replay process to avoid applying old and new streams twice.

**Interview follow-up**

Which observation would make you reject your own redesign? If most transactions span multiple shipments with a strict shared ordering requirement, split keys may trade speed for wrong results. Discuss another option such as optimizing the serial processor or revisiting the domain invariant.

### P6 [senior] How do you review code, mentor engineers and ensure quality across services?
qid: 6005bdb8b56c
objective: behavioral

**60-second answer**

Walk through a concrete review. For a retrying payment consumer, ask the author to trace a crash after charge and before acknowledgment. Pair on an idempotency test, agree on the persistence boundary and let the author implement and explain it. Capture the case in a shared contract suite for other consumers. Describe how you tracked recurrence and review turnaround, and how you would handle disagreement over the additional complexity.

**The concepts in practice**

Walk through a review conversation. Ask a teammate to draw what happens when a payment provider succeeds and the consumer crashes before acknowledgment. Together write a test that redelivers the event, then let the teammate choose and explain the idempotency boundary. Document the accepted decision and where it applies across services.

**Interview follow-up**

How would you measure mentoring effectiveness? Look for the engineer independently applying the reasoning in a later review and for fewer duplicate-effect incidents. Review speed alone can reward superficial approvals; pair it with escaped defects and qualitative feedback.
