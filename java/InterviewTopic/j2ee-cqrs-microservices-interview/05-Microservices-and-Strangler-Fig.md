# Module 05 — Microservices design and the Strangler Fig migration

Illustrative interview practice. The banking and payments scenarios are hypothetical teaching cases. Figures such as availability maths are worked examples, not measurements.

### Q45 [mid] When are microservices the right choice, and when is a modular monolith better?
qid: jcq-045
tags: j2ee-cqrs, microservices, architecture
objective: design

**Start here: the concepts**
Microservices are independently deployable services organised around business capabilities, each owning its data. They trade simpler code for a harder distributed system: network failures, data consistency, deployment and observability.

**What the interviewer is checking**
Judgement. A senior candidate explains the cost, not just the benefits.

**How I answer it**
- Context: a team debating whether to split a single payments application.
- Good reasons: independent scaling of hot paths, multiple teams that need to release independently, different technology or compliance boundaries, isolating failure domains.
- Weak reasons: "it is modern", or a small team with one deployment cadence.
- Alternative: a modular monolith with enforced module boundaries (Spring Modulith, package rules, separate Gradle modules) gives most design benefits without network costs, and modules can be extracted later along clean seams.
- Prerequisites before splitting: automated CI/CD, container platform, centralised logging, metrics and tracing, API and event contracts, on-call ownership.
- Boundaries come from the domain (bounded contexts), not from technical layers. Splitting "controller", "service" and "database" into separate services is the wrong cut.

**Trade-offs and what can go wrong**
A distributed monolith (services that must be deployed together and share a database) has all the costs and none of the benefits. Chatty synchronous calls between services show wrong boundaries.

**Practical check**
Draw the call graph of a candidate split; if one user request crosses more than three services synchronously, revisit the boundaries.

**Follow-ups to expect**
- *How small should a service be?* Small enough for one team to own and understand, large enough to hold a complete business capability.
- *Can you start with a monolith?* Often the right choice.

**60-second answer**
I choose microservices for independent scaling, independent release cadence and failure isolation, and only when the platform and team can carry the operational cost. Otherwise a modular monolith gives clean boundaries with simpler operations and can be split later along bounded contexts.

**Further reading**
- [Monolith first (Fowler)](https://martinfowler.com/bliki/MonolithFirst.html)

### Q46 [mid] What is the Strangler Fig pattern, and how do you apply it to a legacy monolith?
qid: jcq-046
tags: j2ee-cqrs, microservices, strangler-fig
objective: design

**Start here: the concepts**
The Strangler Fig pattern replaces a legacy system incrementally. A routing layer in front sends some requests to new services and the rest to the legacy system. Over time the new system takes over every route until the legacy one can be retired.

**What the interviewer is checking**
An incremental, reversible plan with a defined order, not a big-bang rewrite.

**How I answer it**
- Context: a legacy J2EE banking monolith that must be modernised without stopping the business.
- Step 1: put an API gateway or reverse proxy (Spring Cloud Gateway, NGINX, Kong) in front. At first it only forwards everything to the monolith; this alone is safe.
- Step 2: choose a slice with high value and low coupling, usually a read path (payment history, balance view), and build it as a new service.
- Step 3: route that path to the new service, optionally by percentage or user group (canary), keeping the ability to switch back instantly.
- Step 4: continue with write paths and the most coupled areas last (payment processing).
- Step 5: remove dead code and tables from the monolith as each slice is confirmed.
- Keep an anti-corruption layer (Q48) between old and new models, and measure parity before each cutover.

**Trade-offs and what can go wrong**
The migration can stall at 80% with two systems to maintain. Set an end date, track what remains, and do not keep adding features to the legacy side.

**Practical check**
Define the first three slices with their routes, data owner and rollback switch.

**Follow-ups to expect**
- *Why not a rewrite?* Rewrites delay value, freeze the business rules and often miss undocumented behaviour.
- *How do you decide the order?* Value, risk and coupling; start with low coupling and visible benefit.

**60-second answer**
I put a gateway in front of the monolith, extract one low-coupling slice at a time as a new service, shift traffic gradually with the ability to roll back, and retire legacy code per slice. An anti-corruption layer keeps the old model out of the new services.

**Further reading**
- [Strangler Fig pattern](https://martinfowler.com/bliki/StranglerFigApplication.html)

### Q47 [architect] During a Strangler migration both systems need the same customer balance. How do you handle the data?
qid: jcq-047
tags: j2ee-cqrs, microservices, strangler-fig, data
objective: design

**Start here: the concepts**
Both systems cannot freely write the same tables for long. You need a single source of truth at any moment and a controlled way to move it.

**What the interviewer is checking**
Realistic data-migration thinking: ownership, synchronisation, verification and cutover.

**How I answer it**
- Context: a billing module is extracted; the monolith and the new service must both see account balances during the transition.
- Phase 1 (read-only extraction): the new service reads through the monolith's API or a replicated copy; the monolith remains the writer.
- Phase 2 (sync): replicate data with change data capture (Debezium on the transaction log) into the new service's own database; the new service builds its own model. Avoid dual-writes from application code because one write can fail and the other succeed.
- Phase 3 (shadow): send real traffic to both, compare results, and measure mismatches without affecting users.
- Phase 4 (cutover): flip write ownership for that capability to the new service in one controlled step, feature-flagged, with the old path kept as a rollback.
- Phase 5: reverse the sync direction for the legacy consumers that still need the data, then retire it.
- Verify with reconciliation queries (counts, sums, checksums by day) before and after.

**Trade-offs and what can go wrong**
Long dual ownership causes conflicting writes. Schema differences hide semantic differences (status codes, rounding), so test business outcomes, not just row equality.

**Practical check**
Write the reconciliation query that proves balance parity per account between the two databases.

**Follow-ups to expect**
- *Why not a shared database?* It couples releases and schema changes and defeats service autonomy; accept it only as a short-lived step.
- *What about rollback after cutover?* Keep a reverse sync for a defined window.

**60-second answer**
One system owns writes at any time. I replicate with CDC into the new service's own store, run shadow traffic to measure parity, flip write ownership in one controlled step with a rollback path and reconcile before and after. I avoid application-level dual writes.

**Further reading**
- [Debezium documentation](https://debezium.io/documentation/)

### Q48 [mid] What is an Anti-Corruption Layer and where do you need it?
qid: jcq-048
tags: j2ee-cqrs, microservices, ddd
objective: concept

**Start here: the concepts**
An anti-corruption layer (ACL) translates between an external model and your own domain model so the external concepts do not spread into your code.

**What the interviewer is checking**
That you can name concrete places: legacy systems, partner formats, standards like ISO 20022 or SWIFT.

**How I answer it**
- Context: your clean `PaymentOrder` domain object versus a legacy system that uses a 40-field record with cryptic codes, and a partner that sends SWIFT MT or ISO 20022 XML.
- What I build: an adapter or gateway interface in the domain (`LegacyAccountGateway`) with an implementation in an infrastructure module that calls the external system, maps types and error codes and returns domain objects.
- Where: legacy core banking, partner APIs, SOAP services (Module 04), message formats from other bounded contexts.
- Why: when the external model changes you change one mapper; the domain and its tests stay stable; later replacement of the legacy system only touches the ACL.
- Testing: mapping tests with real sample messages, including edge cases and unknown codes; unknown values fail loudly rather than defaulting silently.

**Trade-offs and what can go wrong**
Mappers are code and can have bugs: a wrong currency or sign mapping can move money. Review and test mappings as critical code.

**Practical check**
Write a mapper test with ten real legacy status codes and assert each maps to a domain state, and that an unknown code throws.

**Follow-ups to expect**
- *ACL versus API gateway?* A gateway routes and secures; an ACL translates models.
- *Same as a DTO mapper?* An ACL is a boundary with policy about translation and error handling, not only field copying.

**60-second answer**
An ACL is a translation boundary that maps an external or legacy model to my domain model so external concepts do not leak in. I use it for legacy systems, partner formats and message standards, and I test the mappings heavily.

**Further reading**
- [Domain-driven design: bounded context](https://martinfowler.com/bliki/BoundedContext.html)

### Q49 [senior] How do you split services by bounded context, and how do you handle queries that span services?
qid: jcq-049
tags: j2ee-cqrs, microservices, data
objective: design

**Start here: the concepts**
Each service owns its data (database per service). Other services get that data through its API or events, never by reading its tables.

**What the interviewer is checking**
Boundaries from the domain and workable answers to cross-service reads.

**How I answer it**
- Context: a payments platform with Account, Payment, Fraud and Notification capabilities, and a dashboard that needs data from all of them.
- Find boundaries through event storming and ubiquitous language: where a word changes meaning (a "customer" in onboarding versus billing) is likely a boundary.
- Ownership: Payment owns payment state; Account owns balances and limits; Fraud owns risk decisions. Each can pick the store that suits it, for example PostgreSQL for ledger-like data and a document store for risk profiles.
- Cross-service reads, in order of preference: API composition (a gateway or backend-for-frontend calls services in parallel and merges); a CQRS read model fed by events (Module 06) for frequent or complex views; local replicas of reference data kept up to date from events.
- Avoid distributed joins and synchronous call chains deeper than two or three hops.
- Cross-service writes: sagas, not distributed transactions (Q52).

**Trade-offs and what can go wrong**
Duplicated data is stale by design; accept eventual consistency and define freshness. A shared database "for convenience" brings back coupling.

**Practical check**
For one dashboard screen, list each field and which service owns it, then decide composition or read model.

**Follow-ups to expect**
- *Foreign keys across services?* No; keep ids and validate through the owner.
- *Reporting?* Stream events into an analytical store.

**60-second answer**
I cut services along bounded contexts, give each one its own data store, and serve cross-service reads with API composition or event-fed read models. Writes across services use sagas, and I avoid shared databases and long synchronous chains.

**Further reading**
- [Database per service](https://microservices.io/patterns/data/database-per-service.html)

### Q50 [senior] What does an API gateway do, and what is a backend-for-frontend?
qid: jcq-050
tags: j2ee-cqrs, microservices, api-gateway
objective: concept

**Start here: the concepts**
An API gateway is the single entry point for clients. It routes, authenticates, rate limits and can aggregate responses. A backend-for-frontend (BFF) is a gateway-like service tailored to one client type, such as web or mobile.

**What the interviewer is checking**
Responsibilities and the risk of putting business logic in the gateway.

**How I answer it**
- Context: a web app, a mobile app and partners calling a set of internal services.
- Gateway duties: TLS termination, JWT validation and coarse authorisation, routing by path or header, rate limiting (Q33), request and response transformation, CORS, correlation id injection, canary routing for Strangler migrations (Q46).
- Aggregation: `GET /dashboard` calls account, transaction and notification services in parallel and merges; set per-call timeouts and tolerate partial failure with a degraded response.
- Technology: Spring Cloud Gateway (reactive), Kong, NGINX, or a cloud gateway such as AWS API Gateway.
- BFF: a separate adapter per client type so the mobile app gets a compact payload and the web app a richer one, avoiding a one-size-fits-all API.
- Keep business rules in services. A gateway that grows rules becomes a bottleneck and a monolith in disguise.
- Resilience: the gateway is critical; run several instances, apply circuit breakers per route and return `503` with guidance when a service is down.

**Trade-offs and what can go wrong**
A single gateway is a single point of failure and a team bottleneck. Aggregation logic in it makes releases risky.

**Practical check**
Configure two routes with different rate limits and a circuit breaker on one, then take its backend down and observe the fallback.

**Follow-ups to expect**
- *Gateway versus service mesh?* The gateway handles north-south (client to cluster) traffic; the mesh handles east-west (service to service).
- *Where is authorisation?* Coarse at the gateway, precise in the service.

**60-second answer**
The gateway centralises routing, authentication, rate limiting and aggregation at the edge; a BFF tailors it per client. I keep business rules in services and make the gateway highly available with per-route circuit breakers.

**Further reading**
- [Spring Cloud Gateway](https://docs.spring.io/spring-cloud-gateway/reference/)

### Q51 [mid] How do service discovery and load balancing work on Kubernetes compared with Eureka?
qid: jcq-051
tags: j2ee-cqrs, microservices, kubernetes
objective: comparison

**Start here: the concepts**
Service discovery lets a caller find healthy instances by service name instead of fixed addresses. Load balancing spreads calls across them.

**What the interviewer is checking**
That you do not add Eureka reflexively on Kubernetes.

**How I answer it**
- Context: a service calls `payment-service` and instances come and go during scaling and deployments.
- Eureka or Consul: services register at startup and deregister at shutdown; clients fetch the registry and balance client-side with Spring Cloud LoadBalancer (round robin by default). Health checks remove failing instances.
- Kubernetes: a `Service` gives a stable DNS name (`payment-service.namespace.svc`) and `kube-proxy` or the CNI balances across ready pods; readiness probes decide who receives traffic (Module 02, Q16).
- Trade-off: platform discovery is simpler and language-neutral; client-side balancing offers smarter strategies (weighted, zone-aware) and works across clusters.
- On Kubernetes I use DNS and readiness probes by default; I add client-side logic only when I need it, and a mesh when I need mTLS and traffic splitting.
- Long-lived connections (HTTP/2, gRPC) balance poorly at connection level; use a client-side or mesh balancer for them.

**Trade-offs and what can go wrong**
Stale registry entries send traffic to dead instances. Missing readiness probes send traffic to pods that are not ready.

**Practical check**
Scale a deployment from two to five pods and confirm requests reach the new pods only after readiness.

**Follow-ups to expect**
- *Spring Cloud Kubernetes?* It integrates discovery with the Kubernetes API when needed.
- *Headless services?* Return pod addresses for client-side balancing.

**60-second answer**
On Kubernetes, `Service` DNS plus readiness probes replace Eureka. Eureka and client-side balancing remain useful off Kubernetes or when I need weighted or zone-aware routing; long-lived connections need client-side or mesh balancing.

**Further reading**
- [Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/)

### Q52 [architect] Saga or two-phase commit for distributed transactions, and choreography or orchestration?
qid: jcq-052
tags: j2ee-cqrs, microservices, saga
objective: design

**Start here: the concepts**
Two-phase commit (2PC) makes several resources commit or abort together using a coordinator. A saga is a sequence of local transactions, each with a compensating action if a later step fails.

**What the interviewer is checking**
Why 2PC is a poor fit across services and how sagas stay correct without isolation.

**How I answer it**
- Context: transfer funds: reserve funds, run fraud check, settle; a failure in step three must undo steps one and two.
- 2PC problems: blocking if the coordinator fails after prepare, lock holding across services, limited support in brokers and NoSQL, tight coupling.
- Saga: each service commits locally and emits an event or reply. On failure, run compensations in reverse order (release the reserve, cancel the hold). Compensation is a new business action, not a rollback, so it must be designed and idempotent.
- Choreography: services react to each other's events. Low coupling and good for two to four steps; the flow is hard to see and cyclic dependencies appear.
- Orchestration: a coordinator (saga orchestrator, Axon saga, a state machine, a workflow engine such as Temporal) sends commands and tracks state. Clear visibility and easy timeouts; one more component to run.
- Persist saga state, give each step a timeout and a retry policy, and make every command and handler idempotent.
- Since sagas lack isolation, use semantic locks (a `PENDING` status) to stop other flows acting on half-finished data.

**Trade-offs and what can go wrong**
A compensation that can itself fail needs retry and manual escalation paths. Hidden choreography loops cause surprising behaviour.

**Practical check**
Draw the saga for a transfer with each step's compensation and say what happens if the compensation fails.

**Follow-ups to expect**
- *Which do you recommend for payments?* Orchestration for multi-step flows with money, because visibility and audit matter.
- *Can a saga be rolled back?* It is compensated, not rolled back; intermediate states are visible.

**60-second answer**
2PC blocks and couples services, so I use sagas: local transactions with compensating actions, idempotent steps and persisted state. I choose orchestration for longer money-moving flows for visibility and choreography for short, simple ones, and use pending states to guard against intermediate reads.

**Further reading**
- [Saga pattern](https://microservices.io/patterns/data/saga.html)

### Q53 [mid] What are the 12-factor principles and how do they apply to services you run on containers?
qid: jcq-053
tags: j2ee-cqrs, microservices, twelve-factor
objective: concept

**Start here: the concepts**
The twelve-factor methodology describes how to build services that are portable, scalable and easy to operate in the cloud.

**What the interviewer is checking**
That you connect each principle to a practical choice, not just list them.

**How I answer it**
- Context: a service that works on a developer machine but fails differently in each environment.
- Codebase: one repository per service, many deploys. Dependencies: declared in Maven or Gradle and the image build, nothing installed by hand.
- Config: environment variables and external config (Module 02, Q18), not code. Backing services: databases, brokers and caches as attached resources addressed by URL.
- Build, release, run: immutable images; promote the same image through environments.
- Processes: stateless; sessions in Redis or tokens; any instance can serve any request. Port binding: the app is self-contained with an embedded server.
- Concurrency: scale out with more instances. Disposability: fast start, graceful stop (Module 02, Q23).
- Dev/prod parity: Testcontainers and the same database engine. Logs: write structured JSON to stdout and let the platform ship them.
- Admin processes: one-off tasks such as migrations run as separate jobs.

**Trade-offs and what can go wrong**
Local files, in-memory sessions and scheduled jobs inside every replica break scale-out and cause duplicates.

**Practical check**
Start two instances of your service and verify any request works on either, and scheduled work runs once.

**Follow-ups to expect**
- *Is it still relevant?* Yes, as a checklist; add observability, security and API-first design.
- *Where do secrets go?* Secret manager injected at runtime.

**60-second answer**
Twelve-factor means externalised config, stateless processes, immutable builds, attached backing services, graceful disposability, logs to stdout and parity between environments. It makes services scalable and predictable under Kubernetes.

**Further reading**
- [The Twelve-Factor App](https://12factor.net/)

### Q54 [senior] Do you still need Resilience4j and Spring Cloud if you adopt a service mesh like Istio?
qid: jcq-054
tags: j2ee-cqrs, microservices, service-mesh
objective: comparison

**Start here: the concepts**
A service mesh adds a sidecar proxy (Envoy in Istio) beside every pod. The proxy handles mutual TLS, retries, timeouts, circuit breaking, traffic splitting and telemetry without code changes.

**What the interviewer is checking**
That you know what moves to the infrastructure and what must stay in code.

**How I answer it**
- Context: dozens of polyglot services needing consistent mTLS and basic resilience.
- Mesh gives: service-to-service mTLS and identity, uniform timeouts and retries, outlier detection and connection limits, canary traffic splitting (`VirtualService` weights), and metrics and traces for every hop.
- Code still needs: business-level fallbacks, idempotency, bulkheads tied to business priorities, decisions about what to do when a call fails, and domain-specific retries.
- Danger: mesh retries and application retries multiply. Three retries at two layers become nine calls. Mesh retries on non-idempotent payments can duplicate charges unless the service is idempotent.
- Cost: sidecar latency and memory, operational complexity and a new failure mode; ambient mode in Istio reduces the sidecar overhead.
- My approach: adopt a mesh for security and traffic policy where the platform team can run it; keep application-level resilience and idempotency regardless.

**Trade-offs and what can go wrong**
Two layers configured by two teams create conflicting timeouts. Make the outer timeout larger than the sum of inner attempts, and document who owns what.

**Practical check**
Calculate worst-case calls and latency for application retries times mesh retries on a failing dependency.

**Follow-ups to expect**
- *Mesh or gateway?* They complement each other (east-west versus north-south).
- *When is a mesh overkill?* A handful of services in one language.

**60-second answer**
A mesh offloads mTLS, uniform retries and timeouts, traffic splitting and telemetry, but it cannot decide business fallbacks or make payments idempotent. I keep idempotency and domain-level resilience in code and coordinate retries and timeouts across both layers.

**Further reading**
- [Istio traffic management](https://istio.io/latest/docs/concepts/traffic-management/)

### Q55 [senior] How do you trace one request across REST and Kafka services?
qid: jcq-055
tags: j2ee-cqrs, microservices, observability
objective: design

**Start here: the concepts**
Distributed tracing links the work done by many services into one trace. Each hop is a span; a trace id and parent span id travel with the request.

**What the interviewer is checking**
Propagation across both synchronous and asynchronous hops and correlation with business ids.

**How I answer it**
- Context: a payment fails after passing through a gateway, three REST services and a Kafka consumer, and support needs the whole story.
- What I use: Micrometer Tracing with an OpenTelemetry or Brave bridge (Spring Boot 3 default), exporting to Jaeger, Zipkin or Grafana Tempo; the W3C `traceparent` header for HTTP.
- Kafka: producers add trace context to record headers and consumers continue it (enabled through observation support in Spring Kafka, `spring.kafka.template.observation-enabled` and listener observation).
- Logs: put `traceId` and `spanId` into the MDC so every log line carries them, and add the business key (`paymentId`) as a span tag or log field; search by either.
- Sampling: sample a share of normal traffic and keep all error traces (tail sampling at the collector).
- Pair traces with metrics (rate, errors, duration) and logs; alerts come from metrics, diagnosis from traces and logs.

**Trade-offs and what can go wrong**
Missing propagation through an executor or a message header breaks the trace into pieces. Putting personal data in span attributes creates a compliance problem.

**Practical check**
Send one payment through the stack and confirm a single trace includes the producer and consumer spans.

**Follow-ups to expect**
- *Trace id versus correlation id?* A trace id is generated and propagated by tracing; a correlation id may be a business identifier you also log.
- *How do you handle async gaps?* Links between spans for batch or fan-in consumers.

**60-second answer**
Micrometer Tracing with OpenTelemetry propagates `traceparent` over HTTP and record headers over Kafka, trace and span ids go into the MDC for every log line, and the payment id is attached as a tag. I sample normally and keep error traces.

**Further reading**
- [Spring Boot tracing](https://docs.spring.io/spring-boot/reference/actuator/tracing.html)
