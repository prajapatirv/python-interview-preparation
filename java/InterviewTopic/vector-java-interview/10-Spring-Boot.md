# Module 10 — Spring Boot (P0, deepest module)

Hypothetical interview exercises. Spring Boot 2.7 (Java 8+), Boot 3.x (Java 17+, Jakarta EE 9+, Spring Framework 6) are labelled; verify exact versions against the [Boot system requirements](https://docs.spring.io/spring-boot/system-requirements.html). Documentation: [Spring Boot reference](https://docs.spring.io/spring-boot/reference/index.html).

### Q147 [senior] Spring vs Spring MVC vs Spring Boot: what does Boot actually add?
qid: vector-java-147
tags: vector, spring-boot
objective: comparison

**Start here: the concepts**
Spring Framework is the core container and libraries. Spring MVC is its servlet web module. Spring Boot is an opinionated layer that auto-configures and packages them.

**What the interviewer is checking**
That you can say precisely what Boot does rather than "it makes things easy".

**How I answer it**
- Starters: curated dependency sets with managed versions through the Boot BOM (`spring-boot-starter-web`, `-data-jpa`, `-security`, `-test`).
- Auto-configuration: classes that create beans when conditions hold (classpath contents, existing beans, properties).
- Embedded server (Tomcat by default), so the application is a runnable JAR.
- Externalised configuration with a defined precedence and profiles; `@ConfigurationProperties` binding.
- Production features: Actuator (health, metrics, info), graceful shutdown, structured logging defaults.
- Developer tooling: Devtools, test slices, Docker Compose and Testcontainers integration (Boot 3.1+).
- It does not replace Spring concepts; you still use IoC, MVC and transactions.

**Trade-offs and what can go wrong**
Convention hides configuration, so debugging needs the conditions report. Starters can pull unwanted transitive dependencies; exclude deliberately.

**Practical check**
Start a minimal Boot app with only the web starter, call `/actuator/beans` or run with `--debug` and count the auto-configured beans, then add JPA and see the new ones.

**Follow-ups to expect**
- *Can I use Boot without the embedded server?* Yes, package as WAR with `SpringBootServletInitializer`.
- *Does Boot lock me to Spring MVC?* No; WebFlux and non-web applications also work.

**60-second answer**
Boot adds starters with managed versions, conditional auto-configuration, an embedded server, externalised configuration and production features. The underlying Spring concepts remain, so I debug with the conditions report.

**Further reading**
- [Getting started with Boot](https://docs.spring.io/spring-boot/reference/using/index.html)

### Q148 [senior] Walk through `SpringApplication.run` startup in order.
qid: vector-java-148
tags: vector, spring-boot
objective: concept

**Start here: the concepts**
`SpringApplication.run` builds the environment, creates and refreshes the context, then runs application runners.

**What the interviewer is checking**
An accurate ordered flow, building on Q11 and Q123.

**How I answer it**
- Create `SpringApplication`, deduce the web application type (servlet, reactive, none), load `ApplicationContextInitializer`s and `ApplicationListener`s from `META-INF/spring.factories` (Boot 2.x) or the newer imports files.
- Publish `ApplicationStartingEvent`; prepare the `Environment` from property sources and profiles (`ApplicationEnvironmentPreparedEvent`).
- Print the banner; create the `ApplicationContext` (for a servlet app, `AnnotationConfigServletWebServerApplicationContext`).
- Prepare the context: apply initialisers, register the main class as a configuration source (`ApplicationContextInitializedEvent`).
- `refresh()`: process configuration classes and auto-configuration imports, register beans, start the embedded web server during `onRefresh`/`finishRefresh`, instantiate singletons.
- `ApplicationStartedEvent`, then runners (`ApplicationRunner`, `CommandLineRunner`), then `ApplicationReadyEvent`; readiness state changes to ACCEPTING_TRAFFIC.
- Failures publish `ApplicationFailedEvent` and the `FailureAnalyzer` prints a friendly message.

**Trade-offs and what can go wrong**
Slow runners delay readiness; long-running work should be asynchronous or in a job. A port conflict or missing property fails during refresh with a clear analysis.

**Practical check**
Add listeners for each event type and a runner; print the order, and induce a failure with a missing required property.

**Follow-ups to expect**
- *Where is the web server started?* During context refresh in the web-server application context.
- *Difference between `ApplicationStartedEvent` and `ApplicationReadyEvent`?* Started occurs after refresh before runners; ready after runners.

**60-second answer**
Build the app, prepare the environment, create the context, refresh it with auto-configuration and the embedded server, run runners and publish the ready event. Failures go through failure analyzers.

**Further reading**
- [SpringApplication](https://docs.spring.io/spring-boot/reference/features/spring-application.html)

### Q149 [senior] What does `@SpringBootApplication` consist of, and what goes wrong when you move the main class?
qid: vector-java-149
tags: vector, spring-boot
objective: concept

**Start here: the concepts**
It is a meta-annotation combining `@SpringBootConfiguration` (a `@Configuration`), `@EnableAutoConfiguration` and `@ComponentScan`.

**What the interviewer is checking**
Understanding of scanning boundaries (compare Q13).

**How I answer it**
- `@ComponentScan` scans the package of the annotated class and its subpackages only; beans in sibling or parent packages are invisible, causing 404s for controllers or missing-bean errors.
- Fix by moving the main class up to a root package, or `scanBasePackages`/`@ComponentScan` explicitly; avoid scanning `com` broadly.
- `@EnableAutoConfiguration` imports candidate configurations from `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` (Boot 2.7+/3), filtered by conditions.
- `exclude` or `spring.autoconfigure.exclude` removes specific auto-configurations.
- Custom `TypeExcludeFilter` and `AutoConfigurationExcludeFilter` keep auto-config classes out of ordinary component scanning.
- Test slices use `@SpringBootConfiguration` discovery, so a misplaced main class also breaks tests ("Unable to find a @SpringBootConfiguration").

**Trade-offs and what can go wrong**
Component scanning of broad packages adds unintended beans, including test configuration. Splitting configuration across modules needs `@Import` or additional scanning.

**Practical check**
Move the controller to a package outside the main class's tree and see all requests 404; fix with scanBasePackages.

**Follow-ups to expect**
- *Why 404 and not a startup error?* The controller bean simply was never registered.
- *Where did `spring.factories` go for auto-configuration?* Replaced by the `.imports` file for auto-configuration in 2.7/3.0.

**60-second answer**
It is configuration plus auto-configuration plus component scanning of its own package tree. Moving the class or controllers outside that tree silently hides them, so I keep the main class at the root.

**Further reading**
- [Using @SpringBootApplication](https://docs.spring.io/spring-boot/reference/using/using-the-springbootapplication-annotation.html)

### Q150 [senior] How does auto-configuration decide what to create, and how do you debug it?
qid: vector-java-150
tags: vector, spring-boot, debugging
objective: debugging

**Start here: the concepts**
Each auto-configuration class is guarded by conditions. It applies only when the conditions pass, and it backs off when you define your own bean.

**What the interviewer is checking**
Ability to answer "why did Boot pick this bean" with evidence (extends Q12).

**How I answer it**
- Common conditions: `@ConditionalOnClass`, `@ConditionalOnMissingBean`, `@ConditionalOnBean`, `@ConditionalOnProperty`, `@ConditionalOnWebApplication`, `@ConditionalOnResource`.
- `@ConditionalOnMissingBean` is the back-off mechanism: declare your own `ObjectMapper` or `DataSource` and the default disappears.
- Ordering: `@AutoConfiguration(after = ..., before = ...)` controls relative order, because `@ConditionalOnBean` depends on definitions already registered.
- Debug: run with `--debug` or `debug=true` to print the conditions evaluation report (positive matches, negative matches, exclusions, unconditional classes); `/actuator/conditions` shows the same at runtime; `/actuator/beans` lists beans.
- Typical fix: a bean you defined replaced Boot's customised one, losing settings such as Jackson modules; use a customizer bean instead of replacing.
- Exclude with `@SpringBootApplication(exclude = ...)` only when you provide the replacement.

**Trade-offs and what can go wrong**
Overriding defaults loses their configuration; customisers are safer. Version upgrades change what auto-configures; re-read the report after upgrading.

**Practical check**
Define your own `ObjectMapper` bean, then look at the conditions report entry for `JacksonAutoConfiguration` and note the `@ConditionalOnMissingBean` result.

**Follow-ups to expect**
- *How does `@ConditionalOnClass` avoid class loading errors?* Conditions are evaluated using ASM metadata, not by loading the class.
- *How do I see why a bean was created?* The `beans` and `conditions` endpoints.

**60-second answer**
Conditional annotations guard each auto-configuration and `@ConditionalOnMissingBean` lets my beans win. I diagnose with --debug or the conditions endpoint and prefer customisers over replacing beans.

**Further reading**
- [Auto-configuration](https://docs.spring.io/spring-boot/reference/features/developing-auto-configuration.html)

### Q151 [senior] Write a custom starter: what are the pieces and the conventions?
qid: vector-java-151
tags: vector, spring-boot, coding
objective: design

**Start here: the concepts**
A starter is usually two modules: an auto-configuration module with the logic and a thin starter module that brings dependencies. Conventions keep them discoverable and non-intrusive.

**What the interviewer is checking**
Packaging knowledge and conditional design, relevant to internal shared libraries.

**How I answer it**
- Auto-configuration class annotated `@AutoConfiguration`, registered in `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`.
- Properties class with `@ConfigurationProperties("acme.audit")` and a prefix, validated, with the `spring-boot-configuration-processor` generating metadata for IDE hints.
- Beans guarded by `@ConditionalOnMissingBean`, `@ConditionalOnProperty` (a kill switch) and `@ConditionalOnClass` for optional integrations.
- Naming: third-party starters use `acme-spring-boot-starter`; `spring-boot-starter-*` is reserved for Spring.
- Do not use component scanning inside the library; define beans explicitly so apps can override them.
- Test with `ApplicationContextRunner` for both enabled and backed-off scenarios.
- Document properties and give safe defaults; version it with a clear compatibility range.

**Trade-offs and what can go wrong**
Auto-configuration surprises consumers; make behaviour opt-in where side effects exist. Transitive dependencies in starters can force versions on consumers.

**Practical check**
Write a starter that registers an `AuditLogger` bean, and test with `ApplicationContextRunner` that a user-defined bean replaces it.

**Follow-ups to expect**
- *Why two modules?* Separate logic from dependency aggregation, allowing optional dependencies.
- *How does Boot 2.x register it?* In `META-INF/spring.factories` under `EnableAutoConfiguration`.

**60-second answer**
An auto-configuration class registered through the imports file, a validated properties class, conditional beans that back off, tests with ApplicationContextRunner and a clear name and documentation.

**Further reading**
- [Creating your own starter](https://docs.spring.io/spring-boot/reference/features/developing-auto-configuration.html#features.developing-auto-configuration.custom-starter)

### Q152 [senior] Externalised configuration: give the precedence order and handle secrets and profiles properly.
qid: vector-java-152
tags: vector, spring-boot, config
objective: concept

**Start here: the concepts**
Boot merges many property sources in a defined order, with later sources overriding earlier ones. Profiles add environment-specific layers.

**What the interviewer is checking**
Knowing the order well enough to answer "why is my setting ignored".

**How I answer it**
- Roughly from lowest to highest: defaults set in code, `application.properties` or `.yml` inside the JAR, profile-specific files, files outside the JAR, OS environment variables, Java system properties, command-line arguments; test properties override in tests. (Verify against the documented list for your version.)
- Relaxed binding: `my.retry-limit`, `MY_RETRYLIMIT` and `my.retryLimit` bind to the same property.
- Profiles: `spring.profiles.active=prod`; Boot 2.4+ `spring.config.import` and `spring.config.activate.on-profile`; profile groups.
- Typed configuration: `@ConfigurationProperties` with `@Validated`; fail at startup for invalid values.
- Secrets: never in the repo; inject through environment variables, mounted files, or a secrets manager (AWS Secrets Manager, Vault) with `spring.config.import`.
- `@Value` is fine for one-off values; do not scatter many.
- Inspect with `/actuator/env` (secured and sanitised) to see which source supplied a value.

**Trade-offs and what can go wrong**
Same property in YAML and properties files confuses precedence. Exposing `/actuator/env` unprotected leaks configuration. Boot 3 changed some property names, so review the migration guide.

**Practical check**
Set `server.port` in the file, an environment variable and a command-line argument; confirm which wins.

**Follow-ups to expect**
- *How do you reload config without restart?* Spring Cloud refresh or restart; most Boot apps restart.
- *YAML versus properties?* Equivalent; YAML needs care with indentation and cannot be used with `@PropertySource`.

**60-second answer**
Command line beats system properties, which beat environment variables, which beat files and defaults. I bind typed, validated properties, keep secrets in a manager and check actual sources through the env endpoint.

**Further reading**
- [Externalized configuration](https://docs.spring.io/spring-boot/reference/features/external-config.html)

### Q153 [senior] `@ConfigurationProperties` with validation: show a typed retry configuration and how to test binding (see Q29).
qid: vector-java-153
tags: vector, spring-boot, config, coding
objective: coding

**Start here: the concepts**
A properties class turns a prefix of keys into a typed, validated object. Constructor binding makes it immutable.

**What the interviewer is checking**
Reliable configuration handling and testability.

**How I answer it**
- Define a record: `@ConfigurationProperties("enrollment.retry") @Validated record RetryProperties(@Min(1) @Max(5) int maxAttempts, @NotNull Duration backoff) {}`.
- Boot 3: constructor binding for records works without `@ConstructorBinding`; Boot 2.x needs `@ConstructorBinding` on the class or constructor.
- Enable with `@EnableConfigurationProperties` or `@ConfigurationPropertiesScan`.
- `Duration` and `DataSize` bind from strings like `500ms` or `10MB`.
- Defaults via `@DefaultValue`; nested records for groups.
- Test: use `ApplicationContextRunner.withPropertyValues("enrollment.retry.max-attempts=0")` and assert the context fails with a binding or validation message; another run with valid values asserts the bound object.
- Add the configuration processor for IDE metadata.

**Trade-offs and what can go wrong**
Silent defaults for invalid values hide misconfiguration. Relaxed binding means typos in keys are ignored unless `ignoreUnknownFields=false` is used.

**Practical check**
Bind `backoff=abc` and read the failure analysis, then run the valid case.

**Follow-ups to expect**
- *`@Value` versus `@ConfigurationProperties`?* The latter groups, validates and documents properties.
- *How do you bind a list of objects?* Indexed keys (`servers[0].host`) or YAML lists.

**60-second answer**
A validated immutable properties record, registered by scanning or enabling, bound from relaxed keys and tested with ApplicationContextRunner for both invalid and valid inputs.

**Further reading**
- [Type-safe configuration properties](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.typesafe-configuration-properties)

### Q154 [senior] Actuator, health, readiness and liveness: how do you design probes for Kubernetes or ECS?
qid: vector-java-154
tags: vector, spring-boot, ops
objective: design

**Start here: the concepts**
Liveness answers "should this process be restarted?" Readiness answers "should this instance receive traffic?" Health indicators check dependencies.

**What the interviewer is checking**
Avoiding restart storms and traffic to unready instances.

**How I answer it**
- Boot exposes `/actuator/health/liveness` and `/actuator/health/readiness` when running on Kubernetes (or with `management.endpoint.health.probes.enabled=true`).
- Liveness should reflect only internal unrecoverable state (deadlock, corrupted state), never a downstream dependency; otherwise an outage of the database restarts all pods.
- Readiness may include critical dependencies the instance needs to serve; also becomes OUT_OF_SERVICE during graceful shutdown.
- Configure `server.shutdown=graceful` and `spring.lifecycle.timeout-per-shutdown-phase`.
- Startup probe for slow starts; do not use a long `initialDelaySeconds` as a hack.
- Expose only needed endpoints (`management.endpoints.web.exposure.include=health,info,metrics,prometheus`), on a separate management port if possible, secured.
- Custom `HealthIndicator` for important checks, with timeouts so a slow check does not hang the probe.

**Trade-offs and what can go wrong**
A readiness check that calls a slow dependency makes the whole fleet unready at once. Showing health details publicly leaks internals; set `show-details=when-authorized`.

**Practical check**
Implement a readiness check that fails while a warm-up flag is false (see Q11) and verify the load balancer holds traffic until it flips.

**Follow-ups to expect**
- *Why must liveness exclude the database?* A database outage would trigger mass restarts without fixing anything.
- *What does graceful shutdown do?* Stops accepting new requests and lets in-flight ones finish within a timeout.

**60-second answer**
Liveness only for self-inflicted unrecoverable states, readiness for traffic eligibility including critical dependencies, graceful shutdown, a startup probe and secured, limited actuator exposure.

**Further reading**
- [Actuator health probes](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html#actuator.endpoints.kubernetes-probes)

### Q155 [senior] Observability in Boot: logging, metrics with Micrometer, and tracing. What would you wire for a production API?
qid: vector-java-155
tags: vector, spring-boot, observability
objective: design

**Start here: the concepts**
Logs explain events, metrics show trends and alerts, traces follow one request across services. Correlation IDs connect them.

**What the interviewer is checking**
Practical choices with names and signals.

**How I answer it**
- Logging: SLF4J with Logback; structured JSON (Boot 3.4 adds built-in structured logging) with fields for trace ID, user or tenant ID (hashed where needed) and request ID; levels per package set through configuration; no sensitive data.
- Metrics: Micrometer is built in; HTTP server request timers (`http.server.requests`), JVM, GC, thread pool, Hikari pool and cache metrics; export to Prometheus, CloudWatch or Datadog.
- Custom business metrics (counters for enrolments, completion failures) with low-cardinality tags only; no user IDs as tags.
- Tracing: Boot 3 uses Micrometer Tracing with OpenTelemetry or Brave; propagate W3C trace context headers; Boot 2 used Spring Cloud Sleuth.
- Alerts on RED signals: rate, errors, duration (p95/p99), plus saturation (pool usage, queue depth).
- Put the trace ID in error responses so support can find logs.

**Trade-offs and what can go wrong**
High-cardinality tags blow up metric storage. Verbose debug logging impacts performance and cost. Sampling traces trades detail for overhead.

**Practical check**
Add a `Timer` around a service method, call it and read it from `/actuator/metrics/your.metric`; confirm the tag set is small.

**Follow-ups to expect**
- *What is cardinality?* The number of unique tag combinations, each a separate time series.
- *Sleuth versus Micrometer Tracing?* Sleuth is for Boot 2; Micrometer Tracing replaces it for Boot 3.

**60-second answer**
Structured logs with trace IDs, Micrometer metrics including pools and business counters with low-cardinality tags, distributed tracing with W3C context and alerts on rate, errors, latency and saturation.

**Further reading**
- [Boot Actuator metrics](https://docs.spring.io/spring-boot/reference/actuator/metrics.html)

### Q156 [senior] HikariCP tuning and pool exhaustion: symptoms, causes, fixes.
qid: vector-java-156
tags: vector, spring-boot, database, debugging
objective: debugging

**Start here: the concepts**
HikariCP is Boot's default pool. A request needs a connection from the pool; when none is free it waits until `connectionTimeout` and then fails.

**What the interviewer is checking**
Reasoning about pool size relative to the database and holding time.

**How I answer it**
- Symptom: `HikariPool-1 - Connection is not available, request timed out after 30000ms`; latency spikes; threads waiting in `getConnection`.
- Evidence: Hikari metrics (`hikaricp.connections.active`, `.pending`, `.timeout`), thread dumps showing waiters, database `SHOW PROCESSLIST` for long transactions.
- Causes: leaked connections (unclosed or long transactions), slow queries, remote calls inside `@Transactional`, `REQUIRES_NEW` nesting, open-in-view holding a connection through view rendering (`spring.jpa.open-in-view` default true), pool too small or too large.
- Sizing: small pools usually win; start near `core_count * 2 + effective_spindle_count` or measure; total across all instances must stay below the database's `max_connections`.
- Settings: `maximum-pool-size`, `minimum-idle`, `connection-timeout`, `max-lifetime` (below any proxy or firewall idle timeout), `leak-detection-threshold` for finding leaks.
- Fix the holding time first: shorten transactions, move remote calls outside, add indexes.

**Trade-offs and what can go wrong**
Increasing the pool only moves the bottleneck onto the database. Too many instances times pool size can exceed `max_connections`.

**Practical check**
Set pool size 2 and run 10 concurrent slow requests; observe pending counts and timeouts, then shorten the transaction.

**Follow-ups to expect**
- *Why disable open-in-view?* It keeps the connection and session open during response rendering, hiding lazy-loading and extending connection hold times.
- *How do you detect a leak?* `leakDetectionThreshold` logs a stack trace for connections held too long.

**60-second answer**
Pool exhaustion is usually long or leaked connection holding, not a small pool. I confirm with Hikari metrics and thread dumps, shorten transactions, disable open-in-view and size pools against the database's total limits.

**Further reading**
- [HikariCP configuration](https://github.com/brettwooldridge/HikariCP#gear-configuration-knobs-baby)

### Q157 [senior] Caching with `@Cacheable`: eviction, consistency and the traps.
qid: vector-java-157
tags: vector, spring-boot, caching
objective: design

**Start here: the concepts**
Spring's cache abstraction wraps method results in a cache through a proxy. `@Cacheable` reads, `@CachePut` writes and `@CacheEvict` removes.

**What the interviewer is checking**
Awareness of staleness, proxy limits and multi-instance behaviour.

**How I answer it**
- Enable with `@EnableCaching`; choose a provider: Caffeine (local, with size and TTL) or Redis (shared across instances).
- Key design: default key is the method arguments; for tenant-scoped data include the tenant in the key to avoid cross-tenant leaks.
- Self-invocation bypasses the proxy, so the cache is not used.
- Consistency: write-through or evict on update; with several instances a local cache serves stale data until expiry, so use short TTLs or a distributed cache or invalidation events.
- Cache stampede: many requests recomputing a hot key simultaneously; `sync = true` serialises loading per key.
- Cache only immutable or defensively copied values; never cache entities with lazy associations.
- Do not cache failures unintentionally; `unless` and `condition` expressions control it.
- Monitor hit ratio, evictions and load time.

**Trade-offs and what can go wrong**
A cache can hide an unindexed query and mask the real fix. Serialization format changes between releases can break Redis-cached values on rolling deploys.

**Practical check**
Cache a lookup, change the database row directly and observe stale data; add eviction on update and verify freshness.

**Follow-ups to expect**
- *Why include the tenant in the key?* Otherwise tenant B can receive tenant A's cached data.
- *What is `sync=true`?* Only one thread computes a missing value per key.

**60-second answer**
Pick Caffeine or Redis, design keys including the tenant, evict on writes, handle stampedes with sync, avoid self-invocation and entity caching, and watch hit ratio and staleness.

**Further reading**
- [Cache abstraction](https://docs.spring.io/spring-framework/reference/integration/cache.html)

### Q158 [senior] RestTemplate, RestClient and WebClient: which would you use and how do you set timeouts and retries?
qid: vector-java-158
tags: vector, spring-boot, rest-client
objective: comparison

**Start here: the concepts**
Three HTTP clients exist in Spring. `RestTemplate` is blocking and in maintenance mode, `WebClient` is reactive (and can be used blocking), and `RestClient` is the modern blocking fluent client added in Spring Framework 6.1 / Boot 3.2.

**What the interviewer is checking**
Version-aware choice and operational settings.

**How I answer it**
- Boot 2 / Spring 5: `RestTemplate` for blocking calls; `WebClient` if reactive.
- Boot 3.2+ / Spring 6.1+: prefer `RestClient` for new blocking code; it shares converters and supports declarative HTTP interfaces.
- Always configure timeouts: connect and read (response) timeouts through the underlying request factory (JDK HttpClient, Apache HttpClient, Reactor Netty).
- Build clients from the Boot-provided builder (`RestClient.Builder`, `RestTemplateBuilder`, `WebClient.Builder`) so metrics, tracing and message converters are applied.
- Retries only for idempotent calls with back-off (Resilience4j or Spring Retry), plus a circuit breaker.
- Error handling: translate 4xx and 5xx into domain exceptions in one place.
- Propagate correlation and trace headers; avoid logging authorisation headers.

**Trade-offs and what can go wrong**
No timeout means threads wait indefinitely during a partner outage. Creating a new client per request wastes connections; reuse one with connection pooling.

**Practical check**
Stub a slow server with WireMock delaying 5 s and verify a 2 s read timeout produces your domain exception.

**Follow-ups to expect**
- *Is `RestTemplate` deprecated?* It is in maintenance mode; not removed.
- *Can `WebClient` be blocking?* Yes via `.block()`, but only outside event-loop threads.

**60-second answer**
RestClient for new blocking code on Boot 3.2 and up, RestTemplate on older apps, WebClient for reactive. Whatever the client I set timeouts, pool connections, retry only idempotent calls and translate errors.

**Further reading**
- [REST clients](https://docs.spring.io/spring-boot/reference/io/rest-client.html)

### Q159 [senior] Resilience4j in Boot: circuit breaker, retry, bulkhead and rate limiter, and how they compose.
qid: vector-java-159
tags: vector, spring-boot, resilience
objective: design

**Start here: the concepts**
Resilience patterns protect a service from a failing dependency: a circuit breaker stops calling it, retry repeats transient failures, a bulkhead isolates capacity and a rate limiter caps call rates.

**What the interviewer is checking**
Understanding of composition order and sensible thresholds.

**How I answer it**
- Circuit breaker states: closed, open (fail fast), half-open (probe); configured with failure rate threshold, sliding window and wait duration.
- Retry: max attempts, wait with exponential back-off and jitter, retry-on and ignore exceptions.
- Bulkhead: limit concurrent calls (semaphore) or isolate with a thread pool, preventing one slow dependency from consuming all threads.
- Time limiter for async calls; rate limiter for outgoing quotas.
- Typical order (outermost to innermost): retry, circuit breaker, rate limiter, time limiter, bulkhead; in Resilience4j's default aspect ordering retry wraps the circuit breaker. Verify in documentation for your version.
- Fallbacks: choose a business-meaningful result (cached data) or an explicit error; never a silent fake success for writes.
- Metrics and events via Micrometer to alert on open circuits.

**Trade-offs and what can go wrong**
Retries inside an open circuit are wasted; poorly set thresholds cause flapping. Annotation-based use inherits the proxy self-invocation limitation.

**Practical check**
Stub a dependency failing 70% of the time; configure a circuit breaker with a 50% threshold and confirm it opens and later half-opens.

**Follow-ups to expect**
- *Bulkhead versus rate limiter?* Concurrency cap versus rate over time.
- *Why not retry on 400s?* The request will fail the same way.

**60-second answer**
Time limit and bulkhead protect resources, a circuit breaker fails fast during outages, retries with jitter handle blips, and fallbacks are explicit and business-safe. I monitor open circuits and test the thresholds.

**Further reading**
- [Resilience4j Spring Boot](https://resilience4j.readme.io/docs/getting-started-3)

### Q160 [senior] Testing in Boot: `@SpringBootTest` versus slice tests, and how do you keep tests fast?
qid: vector-java-160
tags: vector, spring-boot, testing
objective: comparison

**Start here: the concepts**
`@SpringBootTest` loads the full context. Slices (`@WebMvcTest`, `@DataJpaTest`, `@JsonTest`, `@RestClientTest`) load only the beans relevant to one layer.

**What the interviewer is checking**
A layered test strategy (also see Module 15).

**How I answer it**
- `@WebMvcTest(Controller.class)` plus `MockMvc` and `@MockBean` (Boot 3.4 introduces `@MockitoBean`) for controller, validation, serialization and advice behaviour.
- `@DataJpaTest` for repositories with an embedded or Testcontainers database; transactional and rolled back by default.
- `@SpringBootTest(webEnvironment = RANDOM_PORT)` for a few end-to-end checks using `TestRestTemplate` or `WebTestClient`.
- `@JsonTest` for DTO serialization contracts.
- Speed: the Spring test context cache reuses contexts with identical configuration; avoid `@DirtiesContext` and varying `@MockBean` sets that create many contexts.
- Use Testcontainers for real MySQL instead of H2 when SQL dialect behaviour matters; share one container per test run with a singleton pattern.
- Keep most tests as plain unit tests with Mockito and no Spring.

**Trade-offs and what can go wrong**
`@SpringBootTest` everywhere makes the suite slow. H2 can pass tests that MySQL would fail (case sensitivity, locking, SQL modes).

**Practical check**
Write one unit test, one `@WebMvcTest` and one `@DataJpaTest` for an enrollment feature; time the suite and count contexts created.

**Follow-ups to expect**
- *`@MockBean` versus `@Mock`?* `@MockBean` replaces a bean in the Spring context; `@Mock` is plain Mockito.
- *How do you test security?* `spring-security-test` with `@WithMockUser` or JWT post-processors.

**60-second answer**
Mostly unit tests, slices for web and persistence behaviour, and a few full-context tests. I keep contexts consistent for caching and use Testcontainers when database behaviour matters.

**Further reading**
- [Testing Spring Boot applications](https://docs.spring.io/spring-boot/reference/testing/index.html)

### Q161 [senior] Packaging and running: executable JAR versus WAR, layered JARs, Docker images and graceful shutdown.
qid: vector-java-161
tags: vector, spring-boot, docker
objective: concept

**Start here: the concepts**
Boot repackages the application into an executable fat JAR with an embedded server. WAR packaging is for deploying into an external servlet container.

**What the interviewer is checking**
Modern deployment habits and container-friendly packaging.

**How I answer it**
- JAR: `java -jar app.jar`; the Boot loader reads nested jars; production containers should run as a non-root user with a read-only filesystem where possible.
- WAR: extend `SpringBootServletInitializer`, mark the embedded Tomcat starter `provided` (Maven) or `providedRuntime` (Gradle).
- Layered JAR (default in Boot 2.4+): splits dependencies, snapshot dependencies, resources and application classes into layers so Docker rebuilds only the application layer.
- Image options: multi-stage Dockerfile using `java -Djarmode=tools extract` (Boot 3.3; `layertools` in older versions) or `bootBuildImage` / `spring-boot:build-image` with Cloud Native Buildpacks.
- Graceful shutdown: `server.shutdown=graceful` and a timeout; the orchestrator's termination grace period must exceed it.
- Use `exec` form `ENTRYPOINT` so the JVM receives SIGTERM.
- JVM memory settings for containers (Q122).

**Trade-offs and what can go wrong**
Shell-form entrypoints swallow signals, causing abrupt kills. Fat images slow deploys; layering and slim base images help.

**Practical check**
Build an image with layers and change only application code; confirm only the last layer is rebuilt.

**Follow-ups to expect**
- *Why not run as root?* A container escape or compromise has greater impact.
- *Native images?* GraalVM native builds start fast but require AOT processing and test effort; treat as optional.

**60-second answer**
An executable layered JAR in a multi-stage or buildpack-built image, running as non-root with an exec-form entrypoint and graceful shutdown. WAR only when a shared container is required.

**Further reading**
- [Packaging Boot applications](https://docs.spring.io/spring-boot/reference/packaging/index.html)

### Q162 [senior] Scheduling and async in Boot: `@Scheduled`, multi-instance duplication and shutdown behaviour.
qid: vector-java-162
tags: vector, spring-boot, scheduling
objective: debugging

**Start here: the concepts**
`@Scheduled` runs a method on a timer inside every running instance. Scaling out therefore multiplies the job.

**What the interviewer is checking**
Operational awareness: duplicate execution, exception behaviour and thread pool size.

**How I answer it**
- `fixedRate` starts at fixed intervals; `fixedDelay` waits after completion; `cron` uses a time expression with an optional zone.
- Default scheduler is single-threaded; one slow job delays others. Set `spring.task.scheduling.pool.size`.
- An uncaught exception in a fixed-rate task is logged; in plain `ScheduledExecutorService` it would cancel; verify the behaviour and still catch inside.
- Multi-instance duplication: use a distributed lock (ShedLock with a database table or Redis), a database row claim (`UPDATE ... WHERE status='NEW'` with affected row check), or run scheduling in one dedicated instance or an external scheduler (EventBridge or a Kubernetes CronJob).
- Make jobs idempotent and resumable; record last successful run.
- Graceful shutdown: allow in-flight jobs to finish within a timeout.
- Time zones and DST can skip or duplicate cron runs; test with a fixed `Clock`.

**Trade-offs and what can go wrong**
A lock with a TTL shorter than the job allows a second instance to start. Locks without TTL can stick after a crash.

**Practical check**
Run two instances locally with a job writing a row; show duplicates, then add a claim query or ShedLock and verify one run.

**Follow-ups to expect**
- *Why prefer an external scheduler?* Observability, retries and single execution managed by the platform.
- *Cron in a different time zone?* The `zone` attribute.

**60-second answer**
@Scheduled runs on every instance, so I make jobs idempotent and guard them with a lock or row claim, size the scheduler pool, catch exceptions and consider an external scheduler for critical jobs.

**Further reading**
- [Task execution and scheduling](https://docs.spring.io/spring-boot/reference/features/task-execution-and-scheduling.html)

### Q163 [senior] Boot 2 versus 3 versus 4: what changes matter in a migration, and how do you verify them?
qid: vector-java-163
tags: vector, spring-boot, migration
objective: comparison

**Start here: the concepts**
Boot 3.0 raised the baseline to Java 17 and moved to Spring Framework 6 and Jakarta EE 9+ (`javax.*` to `jakarta.*`). Later versions continue to move forward; verify each release's notes.

**What the interviewer is checking**
Specific, verified migration items, with an honesty flag where you have not verified.

**How I answer it**
- Boot 2.7 is the stepping stone: upgrade to the latest 2.7.x first, fix deprecations, then move to 3.0.
- Java 17 minimum for Boot 3; Boot 2.x supports Java 8 through 17/19 depending on patch version.
- Namespace: `javax.persistence`, `javax.servlet`, `javax.validation` become `jakarta.*`; OpenRewrite recipes automate most of it.
- Spring Security 6: `WebSecurityConfigurerAdapter` removed (use `SecurityFilterChain` beans), `authorizeRequests` replaced by `authorizeHttpRequests`, lambda DSL, `antMatchers` replaced by `requestMatchers`.
- Hibernate 6: query and ID-generation changes, SQL dialect differences; test thoroughly.
- Property renames and removals (use `spring-boot-properties-migrator` temporarily).
- Trailing slash matching disabled by default in Spring 6; some URLs change behaviour.
- Observability: Sleuth replaced by Micrometer Tracing.
- Boot 3.x minor releases add features such as `RestClient` (3.2), virtual threads (3.2), Docker Compose support (3.1), structured logging (3.4). Boot 4 requires reading its own release notes; do not guess.

**Trade-offs and what can go wrong**
Third-party libraries lacking Jakarta support block the move; check each. Big-bang upgrades hide the cause of regressions.

**Practical check**
Compile a Boot 2.7 sample with `javax` imports on Boot 3 and read the errors, then apply an OpenRewrite recipe or manual change and rerun the tests.

**Follow-ups to expect**
- *Why upgrade to 2.7 first?* Deprecation warnings point to what 3.0 removes.
- *What if a library is not Jakarta-ready?* Upgrade, replace, or run a transformed artifact temporarily.

**60-second answer**
Upgrade to the last 2.7, then Java 17 and Boot 3 with the javax to jakarta rename, Security 6 and Hibernate 6 changes, property and tracing migrations, verified by characterization tests. I check release notes for later versions rather than assuming.

**Further reading**
- [Spring Boot 3.0 migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.0-Migration-Guide)

### Q164 [senior] Startup failure diagnosis: the application "fails to start". Give a checklist with typical messages.
qid: vector-java-164
tags: vector, spring-boot, debugging
objective: debugging

**Start here: the concepts**
Boot prints a `FailureAnalyzer` report for known failures. Read the first "Caused by" and the description before the long stack trace.

**What the interviewer is checking**
A calm, ordered troubleshooting method.

**How I answer it**
- Port in use: "Web server failed to start. Port 8080 was already in use": find the process or change `server.port`.
- Missing bean: `NoSuchBeanDefinitionException`/"required a bean of type ... that could not be found": scanning, profile, conditional or a missing starter.
- Two candidates: `NoUniqueBeanDefinitionException`: qualifier or primary.
- Cycle: `BeanCurrentlyInCreationException` or the Boot 2.6+ circular reference failure.
- Database: "Failed to determine a suitable driver class" (driver and URL missing), `Communications link failure`, `Access denied`; check URL, credentials, network and security group.
- Flyway or Liquibase failures: checksum mismatch or failed migration; do not edit applied scripts.
- Binding: `BindException` or "Failed to bind properties under ..." with the invalid value.
- Class version: `UnsupportedClassVersionError`: JDK older than the compile target.
- `NoSuchMethodError` or `ClassNotFoundException`: dependency conflict (use `dependencyInsight`).
- Run with `--debug` for the conditions report and `--trace` for deeper logs.

**Trade-offs and what can go wrong**
Retrying blindly wastes time; reproduce locally with the same profile and properties. Changing many variables at once hides the cause.

**Practical check**
Introduce each of three faults (bad port, missing property, duplicate bean) and read each analyzer message.

**Follow-ups to expect**
- *Where are the logs in a container?* Standard output and the orchestrator's log tooling.
- *How do you catch these before production?* A context-load test and a startup smoke test in CI.

**60-second answer**
Read the analyzer description and the first cause, classify it as port, bean wiring, configuration binding, database, migration or classpath, reproduce with the same profile and use the debug report. A context-load test in CI catches most of them early.

**Further reading**
- [Failure analyzers](https://docs.spring.io/spring-boot/reference/features/spring-application.html#features.spring-application.startup-failure)

### Q165 [senior] Security hardening checklist for a Boot service before production.
qid: vector-java-165
tags: vector, spring-boot, security
objective: design

**Start here: the concepts**
Hardening reduces attack surface and limits damage: secure defaults, minimal exposure, patched dependencies and verified configuration.

**What the interviewer is checking**
Concrete controls, not generalities.

**How I answer it**
- Actuator: expose only needed endpoints, secure them, separate management port, `show-details=when-authorized`; never expose `env`, `heapdump` or `threaddump` publicly.
- Authentication and authorisation on every endpoint by default (deny by default), with tests for 401 and 403.
- Transport: TLS at the edge or in the app; HSTS; secure cookies.
- Error handling without stack traces (`server.error.include-*=never`).
- Input validation, DTOs to avoid mass assignment, parameterised queries only.
- Secrets from a manager or environment, rotated, never in images or Git.
- Dependencies: scan with OWASP Dependency-Check or a similar tool, enable Dependabot or Renovate, keep Boot patch versions current.
- Container: non-root user, minimal base image, read-only filesystem, resource limits.
- Security headers, CORS allow-list, rate limiting on public endpoints, request size limits.
- Audit logging for sensitive actions, with access-controlled logs.

**Trade-offs and what can go wrong**
Overly strict settings can break legitimate clients; roll out with monitoring. A checklist not enforced in CI decays.

**Practical check**
Run a script against a running instance to confirm sensitive actuator endpoints return 401 or 404 for anonymous callers.

**Follow-ups to expect**
- *What is mass assignment?* Binding client-supplied fields onto an entity so users set fields they should not.
- *How do you handle a CVE in a transitive dependency?* Override the managed version or exclude it, then rerun tests and scans.

**60-second answer**
Deny by default, secure and minimise actuator, hide error details, validate input and use DTOs, manage and rotate secrets, scan and patch dependencies and run containers as non-root with limits. I enforce the list with tests and CI.

**Further reading**
- [Spring Boot security features](https://docs.spring.io/spring-boot/reference/features/security.html)

### Q166 [senior] Open the API to pagination and filtering safely: what contract and pitfalls would you design?
qid: vector-java-166
tags: vector, spring-boot, rest, database
objective: design

**Start here: the concepts**
Pagination limits the data returned per request. Offset pagination is simple; keyset (seek) pagination scales better for deep pages.

**What the interviewer is checking**
Performance awareness and API consistency (see Q18 and Module 14).

**How I answer it**
- Spring Data supports `Pageable` and `Page<T>`/`Slice<T>`; `Page` runs an extra `count` query that can be expensive; `Slice` avoids it.
- Cap page size (for example max 100) and validate sort fields against a whitelist to prevent unexpected sorting or injection.
- Always include a deterministic sort with a unique tie-breaker (ID), otherwise pages overlap or skip rows.
- Offset pagination at `OFFSET 100000` forces the database to scan and discard rows; use keyset: `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT ?` with a matching index.
- Return a stable envelope: items, next cursor or page info, not entities.
- With fetch joins on collections, paging happens in memory (Hibernate warns `HHH000104`); page IDs first, then fetch associations.
- Document the contract and test boundaries (empty, last page, size 0).

**Trade-offs and what can go wrong**
Keyset pagination cannot jump to arbitrary pages. Data changing between requests can still shift offset pages.

**Practical check**
Compare `EXPLAIN` for offset 100000 and a keyset query on 1 million rows.

**Follow-ups to expect**
- *Why add an ID tie-breaker?* Equal sort values make order undefined across pages.
- *Count queries for totals?* Cache them or provide approximate totals.

**60-second answer**
Cap the size, whitelist sort fields, use a unique tie-breaker, prefer keyset for deep or large sets, avoid collection fetch-join paging, and return a stable envelope of DTOs.

**Further reading**
- [Spring Data pagination](https://docs.spring.io/spring-data/commons/reference/repositories/query-methods-details.html)
