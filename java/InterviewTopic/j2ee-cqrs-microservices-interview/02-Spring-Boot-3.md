# Module 02 — Spring Boot 3

Illustrative interview practice. Boot 3.x requires Java 17+, Spring Framework 6 and Jakarta EE 10 (`jakarta.*`). Verify exact versions against the [Boot system requirements](https://docs.spring.io/spring-boot/system-requirements.html).

### Q13 [mid] How does Spring Boot auto-configuration work, and how would you build a shared starter for several services?
qid: jcq-013
tags: j2ee-cqrs, spring-boot
objective: concept

**Start here: the concepts**
Auto-configuration is a set of `@Configuration` classes that Boot loads only when conditions hold: a class is on the classpath, a bean is missing, a property is set. A starter is a dependency that brings the library plus its auto-configuration.

**What the interviewer is checking**
That you can explain the conditional mechanism and the import file, not just "Boot configures things".

**How I answer it**
- Context: ten microservices each copy the same audit logging, correlation-id filter and error format.
- What I use: a `company-platform-spring-boot-starter` module with an `@AutoConfiguration` class, `@ConditionalOnClass`, `@ConditionalOnMissingBean` (so a service can override), and `@EnableConfigurationProperties` for typed settings.
- How it works: Boot 3 reads class names from `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` (the old `spring.factories` route is for Boot 2.x). `@SpringBootApplication` is `@Configuration` + `@EnableAutoConfiguration` + `@ComponentScan`.
- Why I deep dive: when a bean is not what I expect I run with `--debug` or read `/actuator/conditions` to see which condition matched.
- Governance: version the starter, keep it small, and document the override points.

**Trade-offs and what can go wrong**
A fat shared starter couples all services to its release cycle. Component scanning of shared packages can accidentally register beans in services that should not have them; prefer explicit auto-configuration.

**Practical check**
Create a starter with one bean guarded by `@ConditionalOnMissingBean`, add a service that defines its own bean, and confirm the service's bean wins.

**Follow-ups to expect**
- *How do I exclude an auto-configuration?* `@SpringBootApplication(exclude = ...)` or `spring.autoconfigure.exclude`.
- *Why does order matter?* `@AutoConfigureAfter` and `@AutoConfigureBefore` decide which condition sees which bean.

**60-second answer**
Boot loads auto-configuration classes listed in an imports file and applies them only when their conditions match. I package shared infrastructure as a starter with `@ConditionalOnMissingBean` defaults, and I debug surprises with the conditions report.

**Further reading**
- [Creating your own auto-configuration](https://docs.spring.io/spring-boot/reference/features/developing-auto-configuration.html)

### Q14 [senior] Explain `@Transactional`: propagation, isolation and the pitfalls that bite in payment services.
qid: jcq-014
tags: j2ee-cqrs, spring-boot, transactions
objective: concept

**Start here: the concepts**
`@Transactional` is applied through a proxy. A call from outside the bean goes through the proxy, which opens a transaction, runs the method and commits or rolls back.

**What the interviewer is checking**
Propagation modes with a business reason, default rollback rules, and the proxy-related traps.

**How I answer it**
- Context: a transfer service that debits, credits and writes an audit row; the audit row must survive a failed transfer.
- Propagation: `REQUIRED` (default: join or start), `REQUIRES_NEW` (suspend and start an independent transaction, used for audit), `NESTED` (savepoint, JDBC only), `MANDATORY`, `SUPPORTS`, `NOT_SUPPORTED`, `NEVER`.
- Isolation: the database default (often `READ_COMMITTED` or `REPEATABLE_READ`). For "check balance and debit" I prefer a conditional update (`UPDATE ... SET balance = balance - ? WHERE id = ? AND balance >= ?`), a row lock or optimistic `@Version`, rather than relying on `SERIALIZABLE` everywhere.
- Pitfalls: self-invocation bypasses the proxy; `private` and `final` methods are not intercepted; by default only unchecked exceptions roll back, so a checked exception commits unless `rollbackFor` is set; long transactions around remote calls hold connections; lazy loading outside a transaction throws.
- Fix pattern: move the transactional method to another bean, or inject the bean's own proxy via a small collaborator.

**Trade-offs and what can go wrong**
`REQUIRES_NEW` takes a second connection, so under a small pool it can deadlock the pool. Keep transactions short and never call remote services inside them.

**Practical check**
Write a test where a checked exception leaves data committed, then add `rollbackFor` and confirm rollback.

**Follow-ups to expect**
- *Does `@Transactional` work on `@Async` methods?* The transaction is bound to the executing thread, so it is separate from the caller's.
- *`readOnly = true`?* A hint: Hibernate skips dirty checking and some drivers route to replicas.

**60-second answer**
Transactions are proxy-based, so self-invocation and private methods are not covered, and only unchecked exceptions roll back by default. I use `REQUIRES_NEW` for audit rows, conditional updates or optimistic versions for balance checks, and keep transactions short.

**Further reading**
- [Spring transaction management](https://docs.spring.io/spring-framework/reference/data-access/transaction.html)

### Q15 [senior] How do you secure a Spring Boot 3 API with JWT and OAuth2?
qid: jcq-015
tags: j2ee-cqrs, spring-boot, security
objective: design

**Start here: the concepts**
An authorization server issues signed access tokens (JWT). Each microservice acts as an OAuth2 resource server: it validates the signature, issuer, audience and expiry, then maps claims to authorities.

**What the interviewer is checking**
Current Spring Security 6 configuration style, correct token validation, and authorisation beyond "is logged in".

**How I answer it**
- Context: a browser client and several services behind a gateway. Authentication happens once at the identity provider (Keycloak, Okta or similar); services never see passwords.
- What I use: a `SecurityFilterChain` bean with the lambda DSL: `http.authorizeHttpRequests(a -> a.requestMatchers("/actuator/health/**").permitAll().anyRequest().authenticated()).oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))`.
- How it works: the issuer URI gives the JWKS keys; the decoder validates signature, `exp`, `iss`; I add an audience validator and a `JwtAuthenticationConverter` to map roles or scopes.
- Authorisation: scopes at the edge, `@PreAuthorize` with business rules at method level (`hasRole('PAYMENT_ADMIN') and #amount <= @limits.forUser(authentication)`), and data-level checks (user owns the account).
- Practices: short token lifetime, refresh-token rotation at the identity provider, stateless sessions, CSRF disabled only for pure token APIs, CORS configured explicitly, `401` for missing or invalid tokens and `403` for insufficient rights.
- Service-to-service: client credentials flow or mTLS; propagate the user token only when user context matters.

**Trade-offs and what can go wrong**
A JWT cannot be revoked before expiry without a deny-list or introspection. Putting sensitive data in claims exposes it to anyone holding the token. `WebSecurityConfigurerAdapter` was removed in Spring Security 6.

**Practical check**
Call an endpoint with an expired token, a token with the wrong audience and a token with too few scopes; expect `401`, `401` and `403`.

**Follow-ups to expect**
- *JWT versus opaque token?* Opaque tokens allow instant revocation at the cost of an introspection call.
- *Where do you validate permissions: gateway or service?* Both; the service is the last line of defence.

**60-second answer**
Services are OAuth2 resource servers validating JWT signature, issuer, audience and expiry through a `SecurityFilterChain`. Roles and scopes are mapped to authorities, with method-level rules and data-level ownership checks. I keep tokens short-lived and return `401` for authentication failures and `403` for authorisation failures.

**Further reading**
- [OAuth2 resource server](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)

### Q16 [mid] How do you use Spring Boot Actuator and Micrometer for health checks and metrics?
qid: jcq-016
tags: j2ee-cqrs, spring-boot, observability
objective: concept

**Start here: the concepts**
Actuator exposes operational endpoints. Micrometer is the metrics facade that publishes to Prometheus, Datadog and others.

**What the interviewer is checking**
That you separate liveness from readiness, secure the endpoints and create business metrics, not only JVM metrics.

**How I answer it**
- Context: services on Kubernetes that must be restarted when stuck and removed from the load balancer when a dependency is down.
- What I use: `management.endpoint.health.probes.enabled=true` gives `/actuator/health/liveness` and `/readiness`. Liveness reflects the application's own state; readiness may include dependencies (database, broker) via `management.endpoint.health.group.readiness.include`.
- Custom `HealthIndicator` for a payment gateway or broker, with a timeout so a slow check does not hang probes.
- Metrics: `/actuator/prometheus` via `micrometer-registry-prometheus`; add `Counter payments.failed`, `Timer payments.processing` with tags (type, outcome), avoiding high-cardinality tags such as account id.
- Security: expose only `health` and `info` publicly; everything else behind authentication on a separate management port or network.
- Alerting: rate of failures, p95 latency, pool saturation, consumer lag, circuit state.

**Trade-offs and what can go wrong**
Putting database checks in liveness causes restart storms during a database outage. High-cardinality tags can blow up the metrics backend.

**Practical check**
Stop the database and confirm readiness fails while liveness stays up.

**Follow-ups to expect**
- *Startup probe?* For slow-starting apps so liveness does not kill the pod early.
- *`/actuator/env` risk?* It can reveal configuration; keep it off or sanitised.

**60-second answer**
Liveness says "restart me", readiness says "send me traffic". I expose both through Actuator, add timeout-bound custom indicators, publish Micrometer business metrics without high-cardinality tags, and keep sensitive endpoints private.

**Further reading**
- [Actuator endpoints](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html)

### Q17 [senior] How do you design Spring Data JPA repositories, and how do you avoid N+1 queries?
qid: jcq-017
tags: j2ee-cqrs, spring-boot, jpa
objective: design

**Start here: the concepts**
Spring Data JPA generates repository implementations over Hibernate. The N+1 problem is one query for a list plus one extra query per row for a lazy association.

**What the interviewer is checking**
That you shape queries to the use case and can detect and fix N+1 with evidence.

**How I answer it**
- Context: an account list endpoint that is fast in tests and slow in production.
- Detect: enable SQL logging or Hibernate statistics, or a datasource proxy, and count statements per request.
- Fix: `JOIN FETCH` or `@EntityGraph` for the specific query; `@BatchSize` for lazy collections; projections (interface or record) for read-only views so unneeded columns and sensitive fields never load.
- Pagination with collection fetch joins forces in-memory paging (Hibernate warns); fetch ids first, then details, or batch.
- Dynamic search: `Specification` or Querydsl; complex reports: jOOQ or `JdbcClient` on the query side.
- Auditing: `@EnableJpaAuditing` with `@CreatedDate`, `@LastModifiedBy` for regulators; `@Version` for optimistic locking.
- Set `spring.jpa.open-in-view=false` so lazy loading problems surface in tests instead of in the view layer.

**Trade-offs and what can go wrong**
`FetchType.EAGER` on associations hides N+1 by loading everything everywhere. Fetching two bag collections at once causes `MultipleBagFetchException` and Cartesian products.

**Practical check**
Load 50 accounts with their owners, count statements (51), apply `@EntityGraph`, and confirm 1.

**Follow-ups to expect**
- *Entity or DTO in the controller?* DTO; do not expose entities.
- *Second-level cache?* Use only for read-mostly reference data with clear invalidation.

**60-second answer**
I count SQL statements to find N+1, then fix per use case with `@EntityGraph`, `JOIN FETCH`, `@BatchSize` or a projection. Reads return DTO projections, writes use entities with `@Version`, and I disable open-in-view.

**Further reading**
- [Spring Data JPA projections](https://docs.spring.io/spring-data/jpa/reference/repositories/projections.html)

### Q18 [senior] How do you manage configuration and secrets across environments?
qid: jcq-018
tags: j2ee-cqrs, spring-boot, configuration
objective: design

**Start here: the concepts**
Configuration should differ per environment without a rebuild: same image, different settings. Secrets must never be in the repository.

**What the interviewer is checking**
Precedence rules, typed binding, secret sources and refresh behaviour.

**How I answer it**
- Context: one artifact promoted from dev to test to production with different URLs, pool sizes and credentials.
- Precedence: command-line args and environment variables override `application-{profile}.yml`, which overrides `application.yml`. `SPRING_PROFILES_ACTIVE` selects profiles.
- Typed settings: `@ConfigurationProperties` with `@Validated` fails fast at startup on bad values.
- Shared config: Spring Cloud Config Server backed by Git, or Kubernetes ConfigMaps. `spring.config.import=configserver:...` in Boot 3.
- Secrets: Kubernetes Secrets, cloud secret managers or Vault, injected as environment variables or mounted files; encrypt at rest; rotate. Never log property values.
- Refresh: `@RefreshScope` plus Spring Cloud Bus can change values without restart; I use it only for safe tunables such as thresholds, not for datasource credentials.
- Profiles guard dangerous beans: a mock payment gateway must not be loadable in production.

**Trade-offs and what can go wrong**
A Config Server becomes a startup dependency; use a fail-fast and retry policy. Mixing profile files and environment variables makes the effective value hard to trace; check `/actuator/configprops`.

**Practical check**
Start with a wrong `@ConfigurationProperties` value and confirm the app refuses to start with a clear error.

**Follow-ups to expect**
- *ConfigMap versus Config Server?* ConfigMap is simpler on Kubernetes; Config Server adds Git history and per-service files.
- *How do you rotate a database password?* Secret manager rotation plus a rolling restart or pool refresh.

**60-second answer**
One artifact, externalised settings: environment variables and profile files, typed and validated with `@ConfigurationProperties`, secrets from a secret manager, and refresh only for safe tunables. Profiles prevent test adapters from running in production.

**Further reading**
- [Externalized configuration](https://docs.spring.io/spring-boot/reference/features/external-config.html)

### Q19 [senior] How does Spring AOP work, and how would you write an audit aspect?
qid: jcq-019
tags: j2ee-cqrs, spring-boot, aop
objective: coding

**Start here: the concepts**
AOP separates cross-cutting concerns (audit, timing, security) from business code. Spring AOP wraps beans in a runtime proxy: a JDK dynamic proxy for interfaces or a CGLIB subclass for classes.

**What the interviewer is checking**
Pointcut versus advice, the proxy limits (same as `@Transactional`), and care with sensitive data in audit records.

**How I answer it**
- Context: every state-changing payment method must record who did what, outcome and duration, for a regulator-facing trail.
- What I use: a custom `@Auditable` annotation and an `@Aspect` with `@Around("@annotation(auditable)")` that reads the authenticated user, calls `proceed()`, records success or the exception in a `finally`, and persists the record.
- Design choices: write the audit row in `REQUIRES_NEW` so it survives a business rollback; log identifiers and outcome, not full payloads (card numbers, tokens).
- Limits: self-invocation, private and final methods are not advised; use AspectJ weaving if you truly need them.
- Order matters when combining with `@Transactional`: the aspect's `@Order` decides whether the audit runs inside or outside the transaction.

**Trade-offs and what can go wrong**
An aspect that throws hides the real exception. Heavy aspects on hot paths add latency; measure them.

**Practical check**
Call an `@Auditable` method from the same class and confirm no audit row appears, then call through another bean and confirm it does.

**Follow-ups to expect**
- *Advice types?* Before, after returning, after throwing, after, around.
- *JDK proxy versus CGLIB?* Interface-based versus subclass-based; Boot defaults to CGLIB.

**60-second answer**
A custom annotation plus an `@Around` aspect that records user, method, outcome and duration, written in a separate transaction and without sensitive payloads. It is proxy-based, so calls inside the same class are not intercepted.

**Further reading**
- [Spring AOP](https://docs.spring.io/spring-framework/reference/core/aop.html)

### Q20 [senior] What is your testing strategy for Spring Boot services?
qid: jcq-020
tags: j2ee-cqrs, spring-boot, testing
objective: design

**Start here: the concepts**
Fast unit tests for logic, slice tests for one layer, and a few integration tests against real infrastructure in containers, plus contract tests between services.

**What the interviewer is checking**
That you pick the narrowest test that proves the behaviour and avoid mocking the database when the query is the risk.

**How I answer it**
- Context: a payment service with a controller, domain logic, JPA repository and Kafka producer.
- Unit: plain JUnit 5 and Mockito for domain rules; no Spring context.
- Slices: `@WebMvcTest` for controller mapping, validation and error format; `@DataJpaTest` for repositories; `@JsonTest` for serialisation.
- Integration: `@SpringBootTest` with Testcontainers (PostgreSQL, Kafka) using `@ServiceConnection` (Boot 3.1+); use the real database engine so SQL dialect and locking behave as in production.
- Contracts: Spring Cloud Contract or Pact so consumers and providers agree on REST or message shapes without end-to-end environments.
- CI: tests run in the pipeline on every commit; flaky tests are fixed or quarantined, not retried forever.
- Keep a test pyramid roughly like many unit, fewer integration, very few end-to-end; the exact ratio matters less than the speed and the failure signal.

**Trade-offs and what can go wrong**
`@MockBean` everywhere hides wiring errors. H2 differs from the production database; use it only for logic that is dialect-neutral.

**Practical check**
Replace H2 with a PostgreSQL Testcontainer in one repository test and see if any query behaves differently.

**Follow-ups to expect**
- *How do you test Kafka consumers?* An embedded or containerised broker, and assertions on the outcome, with Awaitility instead of sleeps.
- *What is a good coverage target?* Coverage guides, it does not prove quality; mutation testing is stronger.

**60-second answer**
Unit tests for rules, slice tests for each layer, Testcontainers integration tests against real PostgreSQL and Kafka, and contract tests between services, all in CI. I avoid H2 for dialect-sensitive queries.

**Further reading**
- [Spring Boot testing](https://docs.spring.io/spring-boot/reference/testing/index.html)

### Q21 [senior] When would you use Spring Batch, and how do chunking, restart and partitioning work?
qid: jcq-021
tags: j2ee-cqrs, spring-boot, batch
objective: design

**Start here: the concepts**
Spring Batch runs large, restartable jobs made of steps. A chunk-oriented step reads N items, processes them and writes them in one transaction.

**What the interviewer is checking**
That you know why batch is not a loop in a scheduler: transaction boundaries, restart and error policies.

**How I answer it**
- Context: a nightly settlement or statement job over millions of rows.
- What I use: `Job` with `Step`s; `JdbcCursorItemReader` or paging reader, an `ItemProcessor` for business rules, `JdbcBatchItemWriter` for bulk writes; chunk size tuned from measurements (commonly hundreds to a few thousand).
- Restart: the `JobRepository` stores step execution state and the last committed chunk; a failed run resumes from the checkpoint, not from zero.
- Failure policy: `skip` for bad records with a skip listener that writes them to an error table; `retry` for transient failures.
- Scale: local multi-threaded steps, partitioning (split by id or date range across threads or workers), and remote chunking when needed.
- Idempotency: running the same job parameters twice must not double-post; use job parameters and unique business keys.

**Trade-offs and what can go wrong**
A too-large chunk causes long transactions and big rollbacks. Cursor readers are not thread-safe for multi-threaded steps; use paging readers or partitioning.

**Practical check**
Kill a job midway, restart it with the same parameters and verify it resumes and the final count is correct.

**Follow-ups to expect**
- *Batch versus streaming?* Batch for bounded, scheduled work; streaming for continuous events.
- *Where does the schedule come from?* Kubernetes `CronJob`, a scheduler or Airflow, not `@Scheduled` on every replica.

**60-second answer**
Spring Batch gives chunked transactions, a persisted job repository for restart from the last checkpoint, skip and retry policies, and partitioning for scale. I make jobs idempotent and schedule them from one place so replicas do not run them twice.

**Further reading**
- [Spring Batch reference](https://docs.spring.io/spring-batch/reference/)

### Q22 [senior] Spring MVC with virtual threads or WebFlux: which do you choose?
qid: jcq-022
tags: j2ee-cqrs, spring-boot, webflux
objective: comparison

**Start here: the concepts**
Spring MVC uses a thread per request with blocking code. WebFlux is non-blocking and built on Reactor (`Mono`, `Flux`), using a small number of event-loop threads.

**What the interviewer is checking**
That your choice follows the workload and team skills, and you know what virtual threads changed.

**How I answer it**
- Context: an API gateway-like service with many concurrent outbound calls, and a CRUD service with a relational database.
- MVC plus virtual threads (Boot 3.2+, Java 21): simple imperative code, JDBC works unchanged, readable stack traces. My default for most services.
- WebFlux: end-to-end non-blocking with back-pressure, suited to streaming (SSE, WebSocket feeds), very high fan-out and gateways (Spring Cloud Gateway is reactive). Needs reactive drivers (R2DBC, reactive Mongo) to benefit; one blocking call on an event-loop thread stalls everything.
- Debugging and hiring: reactive stack traces and context propagation are harder; the team must be comfortable with operators.
- Decision rule: choose WebFlux for streaming or back-pressure needs; otherwise MVC with virtual threads and bounded downstream concurrency.

**Trade-offs and what can go wrong**
Mixing blocking JDBC inside WebFlux without `boundedElastic` offloading hurts latency badly. Reactive code does not make a slow database faster.

**Practical check**
Call a blocking `Thread.sleep` inside a WebFlux handler under load and observe the stall, then offload it and compare.

**Follow-ups to expect**
- *RestClient or WebClient?* `RestClient` (Boot 3.2+) for blocking calls, `WebClient` for reactive.
- *Does MVC support SSE?* Yes, with `SseEmitter`.

**60-second answer**
For most services I choose Spring MVC with virtual threads: simple code and plain JDBC. I choose WebFlux for streaming, back-pressure and gateway-style fan-out, and only with non-blocking drivers.

**Further reading**
- [Web on Reactive Stack](https://docs.spring.io/spring-framework/reference/web/webflux.html)

### Q23 [senior] How do you handle graceful shutdown and fast startup in Spring Boot on Kubernetes?
qid: jcq-023
tags: j2ee-cqrs, spring-boot, kubernetes
objective: design

**Start here: the concepts**
When a pod is stopped, Kubernetes sends SIGTERM, waits a grace period and then kills it. A service must finish in-flight work in that window and, when starting, become ready quickly.

**What the interviewer is checking**
That you protect in-flight payments and messages during rolling deployments.

**How I answer it**
- Context: a rolling deployment drops a request mid-payment or loses a Kafka message in progress.
- Shutdown: `server.shutdown=graceful` and `spring.lifecycle.timeout-per-shutdown-phase=30s` stop accepting new requests and wait for active ones. Kafka listeners stop and commit offsets; the pod's `terminationGracePeriodSeconds` must exceed the timeout.
- Readiness: flip readiness to `REFUSING_TRAFFIC` first and add a short `preStop` sleep so the load balancer stops routing before the app stops.
- Startup: lazy initialisation only where safe, trimmed classpath, class data sharing, Spring AOT processing, or GraalVM native images for scale-to-zero. Use a startup probe for slow starts.
- In-flight idempotency still matters: a request cut at the edge will be retried by the client.

**Trade-offs and what can go wrong**
Native images have build-time and reflection restrictions. A short grace period turns every deploy into a source of 502 errors.

**Practical check**
Send continuous traffic during a rolling update and count failed requests; target zero.

**Follow-ups to expect**
- *Why a `preStop` delay?* Endpoint removal and SIGTERM race each other.
- *What about long consumers?* Stop polling and finish the current batch before closing.

**60-second answer**
I enable graceful shutdown with a timeout shorter than the pod's grace period, mark readiness down and delay shutdown slightly so traffic drains, stop consumers cleanly, and keep operations idempotent for retries. Startup is improved with a lean classpath, AOT or native images where justified.

**Further reading**
- [Graceful shutdown](https://docs.spring.io/spring-boot/reference/web/graceful-shutdown.html)
