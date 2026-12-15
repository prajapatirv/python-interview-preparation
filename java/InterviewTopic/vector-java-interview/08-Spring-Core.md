# Module 08 — Spring Core (P0)

Hypothetical interview exercises. Spring Framework 5.3 (Boot 2) and 6.x (Boot 3) are labelled where behaviour differs. Documentation: [Spring Framework reference — core](https://docs.spring.io/spring-framework/reference/core.html).

### Q123 [senior] Explain IoC, the container, `BeanFactory` versus `ApplicationContext`, and what happens at startup.
qid: vector-java-123
tags: vector, spring-core
objective: concept

**Start here: the concepts**
Inversion of Control means the container creates and wires objects instead of your code. `ApplicationContext` is the full-featured container built on `BeanFactory`.

**What the interviewer is checking**
Whether you can narrate startup in order and distinguish definitions from instances.

**How I answer it**
- `BeanFactory`: basic bean creation and dependency injection, lazy by default.
- `ApplicationContext`: adds event publication, message sources, resource loading, environment and profiles, annotation processing, and pre-instantiates singletons.
- Startup (`refresh()`): load bean definitions (component scan, `@Configuration`, imports); run `BeanFactoryPostProcessor`s (placeholder resolution, `@Configuration` class processing); register `BeanPostProcessor`s; initialise the message source and event multicaster; instantiate non-lazy singletons; publish `ContextRefreshedEvent`.
- Bean definitions are metadata (class, scope, constructor args); instances come later.
- Wiring errors (missing bean, ambiguity, cycle) surface at refresh, which is a benefit of eager singletons.
- Boot's `SpringApplication.run` creates the context, then runs `ApplicationRunner` and `CommandLineRunner` beans.

**Trade-offs and what can go wrong**
Large contexts start slowly; lazy initialisation can speed startup but pushes errors to runtime. Heavy work in constructors or `@PostConstruct` slows readiness.

**Practical check**
Add a `BeanFactoryPostProcessor` and a `BeanPostProcessor` that print messages, plus a bean with `@PostConstruct`; observe the order.

**Follow-ups to expect**
- *Why is a `BeanPostProcessor` special?* It runs for every other bean, so it must be created early and cannot itself be post-processed normally.
- *What is a `BeanDefinition`?* The recipe the container uses to create a bean.

**60-second answer**
The container reads bean definitions, post-processes the definitions, registers bean post-processors, instantiates singletons and publishes a refreshed event. ApplicationContext is the production container; BeanFactory is its core.

**Further reading**
- [Container overview](https://docs.spring.io/spring-framework/reference/core/beans/basics.html)

### Q124 [senior] Describe the full bean lifecycle with all callbacks in order.
qid: vector-java-124
tags: vector, spring-core
objective: concept

**Start here: the concepts**
A singleton goes from definition to instantiation, population, initialisation callbacks and finally destruction callbacks at shutdown.

**What the interviewer is checking**
Exact order and where proxies are created.

**How I answer it**
- Instantiate (constructor, or factory method); populate dependencies (setters and fields).
- `*Aware` callbacks (`BeanNameAware`, `ApplicationContextAware`).
- `BeanPostProcessor.postProcessBeforeInitialization` (processes `@PostConstruct` via the common annotation processor).
- `@PostConstruct`, then `InitializingBean.afterPropertiesSet`, then a custom `initMethod`.
- `BeanPostProcessor.postProcessAfterInitialization`: AOP auto-proxy creators usually wrap the bean here, so the final bean may be a proxy.
- Bean is in use.
- On context close: `@PreDestroy`, `DisposableBean.destroy`, custom `destroyMethod`.
- Prototype beans: the container does not call destruction callbacks; the caller must clean up.
- Constructor injection means dependencies are available in the constructor, but advice (such as transactions) is not yet active.

**Trade-offs and what can go wrong**
Calling a `@Transactional` method from `@PostConstruct` runs before the proxy is ready, so no transaction applies. Do heavy initialisation in an `ApplicationRunner` or on `ApplicationReadyEvent`.

**Practical check**
Implement all callbacks in one bean and print each; verify that `@PostConstruct` precedes `afterPropertiesSet`.

**Follow-ups to expect**
- *Where are proxies created?* In `postProcessAfterInitialization` of the auto-proxy creator.
- *Does `@PreDestroy` run on `kill -9`?* No; shutdown hooks need a graceful termination signal.

**60-second answer**
Construct, inject, aware callbacks, before-init post-processors, @PostConstruct, afterPropertiesSet, custom init, after-init post-processors where proxies appear, use, then @PreDestroy and destroy methods on shutdown. Transactions are not active inside @PostConstruct.

**Further reading**
- [Customizing the nature of a bean](https://docs.spring.io/spring-framework/reference/core/beans/factory-nature.html)

### Q125 [senior] Constructor, setter and field injection, `@Autowired`, `@Qualifier`, `@Primary`: resolve a two-candidate ambiguity.
qid: vector-java-125
tags: vector, spring-core
objective: debugging

**Start here: the concepts**
Spring resolves dependencies by type first. When several beans match, it narrows by qualifier, `@Primary`, then parameter or field name.

**What the interviewer is checking**
Reading `NoUniqueBeanDefinitionException` and picking a clean fix.

**How I answer it**
- Failure: `NoUniqueBeanDefinitionException: expected single matching bean but found 2: smsSender, emailSender`.
- Option 1: `@Primary` on the default implementation; others must be requested explicitly.
- Option 2: `@Qualifier("emailSender")` at the injection point, matching a bean name or qualifier value.
- Option 3: inject `List<Sender>` or `Map<String, Sender>` to use all candidates.
- Option 4: name the parameter after the bean (works but is fragile and requires `-parameters`).
- `@Autowired(required = false)`, `Optional<T>` or `ObjectProvider<T>` for optional dependencies.
- Custom qualifier annotations give type-safe selection.
- Missing bean: `NoSuchBeanDefinitionException`; check component scan packages, conditions and profiles.

**Trade-offs and what can go wrong**
`@Primary` can hide a wrong choice for tests; prefer explicit qualifiers where the choice is meaningful. String qualifiers are refactoring-unsafe.

**Practical check**
Create two implementations and reproduce the failure, then fix three ways and note which reads best.

**Follow-ups to expect**
- *Does `@Autowired` need to be written on a single constructor?* Not since Spring 4.3.
- *Can injection happen into a static field?* Not with standard annotations; avoid it.

**60-second answer**
By type first, then qualifier, primary and name. For two implementations I use a qualifier or a primary, or inject the whole collection if all are needed.

**Further reading**
- [Fine-tuning annotation-based autowiring](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/autowired-primary.html)

### Q126 [senior] Circular dependencies: why do they happen, how does Spring behave in Boot 2.6+, and how do you fix them?
qid: vector-java-126
tags: vector, spring-core, debugging
objective: debugging

**Start here: the concepts**
Bean A needs B while B needs A. With constructor injection neither can be created first.

**What the interviewer is checking**
Treating the cycle as a design signal, with version-specific behaviour.

**How I answer it**
- Constructor cycle: `BeanCurrentlyInCreationException` at startup with the cycle path printed.
- Setter or field cycle: historically Spring resolved it with early singleton references; Boot 2.6 and later disables circular references by default (`spring.main.allow-circular-references=false`), so apps that relied on it fail at startup after upgrading.
- Do not just flip the property; it hides a design flaw.
- Fixes in order of preference: extract the shared logic into a third bean both depend on; invert one dependency with an event or interface; move the call into a method parameter.
- Quick unblock: `@Lazy` on one injection point injects a proxy, deferring resolution.
- Detect early with architecture tests and a context-load test in CI.

**Trade-offs and what can go wrong**
`@Lazy` proxies hide the cycle and can cause runtime surprises (first call triggers creation). Early references plus AOP can produce "bean has been injected in its raw version" errors.

**Practical check**
Create `EnrollmentService` and `CertificateService` depending on each other; read the failure message, then extract a `CompletionPolicy` bean and verify startup.

**Follow-ups to expect**
- *Why are constructor cycles unsolvable?* An object cannot be passed before it exists.
- *What was the Boot 2.6 change?* A default change to prohibit circular references.

**60-second answer**
A cycle usually means two services are too entangled. Boot 2.6+ fails fast by default. I extract a third collaborator or an event, using @Lazy only as a short-term unblock.

**Further reading**
- [Circular dependencies](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html#beans-dependency-resolution)

### Q127 [senior] Bean scopes and injecting a shorter-lived bean into a singleton.
qid: vector-java-127
tags: vector, spring-core
objective: concept

**Start here: the concepts**
Scopes define how many instances exist and for how long: singleton, prototype, request, session, application and websocket.

**What the interviewer is checking**
The scoped-proxy and `ObjectProvider` solution to a very common bug.

**How I answer it**
- Singleton (default) one per container; prototype a new instance for each lookup; request and session scopes need a web-aware context.
- Problem: a singleton is wired once, so an injected prototype or request-scoped bean is fixed at that moment and never refreshed.
- Solutions: `@Scope(proxyMode = ScopedProxyMode.TARGET_CLASS)` so the singleton holds a proxy that resolves the current target per call; inject `ObjectProvider<Prototype>` and call `getObject()`; or `@Lookup` method injection.
- Request-scoped data such as the current user is better read from the `SecurityContext` or passed as a method parameter.
- Prototype beans are created, then the container forgets them; destruction callbacks do not run.
- Thread safety: request-scoped beans are per request thread; singletons are shared.

**Trade-offs and what can go wrong**
Request scope outside an active request (async threads, scheduled tasks) throws `IllegalStateException`. Scoped proxies add indirection; use sparingly.

**Practical check**
Inject a prototype counter into a singleton and call it three times; show the same instance. Switch to `ObjectProvider` and see three instances.

**Follow-ups to expect**
- *Why can't a proxy target a final class?* CGLIB subclasses the class.
- *Is the Boot controller singleton?* Yes by default.

**60-second answer**
Singletons are wired once, so shorter-lived beans need a scoped proxy, ObjectProvider or lookup injection. I prefer passing request data explicitly over request-scoped beans.

**Further reading**
- [Scoped beans as dependencies](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html#beans-factory-scopes-other-injection)

### Q128 [senior] `@Configuration` versus `@Component` and `@Bean` methods: what is "lite mode" and why do proxies matter?
qid: vector-java-128
tags: vector, spring-core
objective: comparison

**Start here: the concepts**
`@Configuration` classes are CGLIB-enhanced so that calls between `@Bean` methods return the container's singleton. `@Component` classes with `@Bean` methods run in "lite mode" without that interception.

**What the interviewer is checking**
A subtle correctness point that produces duplicate beans.

**How I answer it**
- In a full `@Configuration` class, `bar()` called inside `foo()` returns the managed singleton `bar`.
- In lite mode (a `@Component` or a class with `proxyBeanMethods = false`), calling `bar()` runs the method again and creates a new object.
- Since Spring 5.2 you can set `proxyBeanMethods = false` for faster startup when `@Bean` methods do not call each other; instead take beans as method parameters.
- Prefer parameters to inter-method calls in either mode.
- `@Bean` is for third-party classes or conditional or computed creation; stereotypes (`@Component`, `@Service`, `@Repository`, `@Controller`) are for your own classes found by scanning.
- `@Import`, `@ComponentScan`, `@ConditionalOn...` and `@Profile` shape which definitions load.

**Trade-offs and what can go wrong**
Final configuration classes cannot be proxied in full mode. Component scanning too broadly adds unintended beans and slows startup.

**Practical check**
Create a configuration with two `@Bean` methods where one calls the other; print object identity in full and lite mode.

**Follow-ups to expect**
- *Stereotype differences?* `@Repository` adds exception translation; `@Service` and `@Component` are semantic.
- *Why does Boot use `proxyBeanMethods = false` in its auto-configurations?* Faster startup and native-image friendliness.

**60-second answer**
Full configuration classes are proxied so bean-method calls reuse singletons; lite mode creates new instances. I pass beans as parameters and disable proxying where no cross-calls exist.

**Further reading**
- [Using @Configuration](https://docs.spring.io/spring-framework/reference/core/beans/java/configuration-annotation.html)

### Q129 [senior] Spring AOP: join point, pointcut, advice, aspect and weaving. Write a timing aspect and state its limits.
qid: vector-java-129
tags: vector, spring-core, aop
objective: concept

**Start here: the concepts**
AOP adds behaviour such as timing or auditing around methods without modifying them. Spring AOP uses proxies and supports method-execution join points on Spring beans.

**What the interviewer is checking**
Vocabulary, proxy mechanics and limitations.

**How I answer it**
- Aspect: a class annotated `@Aspect` containing advice. Join point: a point in execution (in Spring, method execution). Pointcut: an expression that selects join points. Advice: `@Before`, `@AfterReturning`, `@AfterThrowing`, `@After`, `@Around`.
- Example: `@Around("execution(* com.example.service..*(..))")` with `ProceedingJoinPoint.proceed()`, recording elapsed time to a Micrometer timer in a `finally` block.
- Weaving at runtime through a proxy; compile-time or load-time weaving with AspectJ covers more (field access, self-invocation, non-bean objects).
- Limits: only public (and protected for CGLIB) methods of Spring beans, only calls through the proxy, final classes and methods cannot be proxied with CGLIB.
- Ordering: `@Order` on aspects; transaction advice usually has lower precedence than custom retry advice unless configured.
- Boot auto-enables AOP when `spring-boot-starter-aop` is on the classpath.

**Trade-offs and what can go wrong**
An aspect that catches exceptions can alter behaviour. Overly broad pointcuts add overhead and surprise. Always rethrow after logging.

**Practical check**
Apply the aspect to a service and confirm it fires for external calls but not for self-invocation.

**Follow-ups to expect**
- *JDK versus CGLIB proxies?* JDK proxies implement interfaces; CGLIB subclasses; Boot defaults to CGLIB.
- *How do you apply advice to private methods?* AspectJ weaving, or restructure.

**60-second answer**
Aspects package cross-cutting advice selected by pointcuts. Spring AOP uses proxies, so only calls through the proxy to non-final public methods are advised. For other cases I move code to another bean or use AspectJ.

**Further reading**
- [Aspect Oriented Programming with Spring](https://docs.spring.io/spring-framework/reference/core/aop.html)

### Q130 [senior] `@Transactional` internals: how does the proxy start a transaction, and why does self-invocation fail?
qid: vector-java-130
tags: vector, spring-core, transactions
objective: concept

**Start here: the concepts**
`@Transactional` is applied by a proxy that wraps the bean. The proxy's interceptor starts, commits or rolls back around the real method.

**What the interviewer is checking**
Ability to explain the mechanism and show the broken and fixed example (this complements Q14).

**How I answer it**
- At startup an auto-proxy creator sees the annotation and wraps the bean with a `TransactionInterceptor`.
- On a call: interceptor asks the `PlatformTransactionManager` (JPA: `JpaTransactionManager`) for a transaction per the propagation setting, binds the connection or `EntityManager` to the thread via `TransactionSynchronizationManager`, invokes the target, then commits or rolls back by the rollback rules.
- Self-invocation `this.save()` calls the target directly, bypassing the proxy: no transaction, no rollback.
- Fixes: move the method to another bean; inject the bean into itself carefully (`@Lazy`) or use `ApplicationContext` lookup; or AspectJ mode (`@EnableTransactionManagement(mode = ASPECTJ)`).
- Visibility: with proxies the annotated method must be public (Spring 6 relaxes protected and package-private with class-based proxies).
- Thread binding: new threads do not share the transaction.
- `readOnly = true` is a hint; with Hibernate it also avoids dirty checking flushes.

**Trade-offs and what can go wrong**
Long transactions hold connections and locks. Remote calls inside a transaction increase hold time. Keep the boundary at the service method.

**Practical check**
Write `outer()` calling `inner()` annotated `REQUIRES_NEW` in the same class. Show both use one transaction ID in logs (`logging.level.org.springframework.transaction=TRACE`), then move `inner` to another bean.

**Follow-ups to expect**
- *Why does the failure not throw an error?* The annotation is simply never consulted.
- *Propagation of REQUIRED versus REQUIRES_NEW?* Join existing versus suspend and start a new one.

**60-second answer**
A proxy intercepts the call, asks the transaction manager to begin, binds resources to the thread, runs the method and commits or rolls back. Self-invocation skips the proxy, so I move the method to another bean.

**Further reading**
- [Declarative transaction management](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative.html)

### Q131 [senior] Transaction propagation and isolation: explain REQUIRED, REQUIRES_NEW, NESTED, SUPPORTS and the isolation levels.
qid: vector-java-131
tags: vector, spring-core, transactions
objective: comparison

**Start here: the concepts**
Propagation says how a method joins or creates a transaction when called; isolation says what concurrent transactions can see.

**What the interviewer is checking**
Clear definitions with examples and knowing which database facts apply.

**How I answer it**
- REQUIRED (default): join the current transaction or start one.
- REQUIRES_NEW: suspend the current transaction and start an independent one; an audit write that must persist even if the outer fails (holds a second connection).
- NESTED: a savepoint inside the current transaction (JDBC `DataSourceTransactionManager`; JPA's support is limited); rolling back to the savepoint leaves the outer transaction alive.
- SUPPORTS: join if present, otherwise non-transactional. MANDATORY: require an existing one. NOT_SUPPORTED: run without one. NEVER: fail if one exists.
- Isolation: READ_UNCOMMITTED, READ_COMMITTED, REPEATABLE_READ, SERIALIZABLE; anomalies: dirty read, non-repeatable read, phantom read.
- MySQL InnoDB default is REPEATABLE_READ with MVCC; PostgreSQL and Oracle default READ_COMMITTED. State what your database does.
- Isolation is set when a new transaction begins; a joined transaction keeps its existing level.

**Trade-offs and what can go wrong**
`REQUIRES_NEW` inside a loop can exhaust the connection pool (outer holds one, each inner needs another). Deadlock risk if the inner transaction needs rows locked by the outer.

**Practical check**
Call an audit method with REQUIRES_NEW from a method that later throws; verify the audit row persists and the business row does not.

**Follow-ups to expect**
- *Why did REQUIRES_NEW not work in my case?* Self-invocation.
- *Does REQUIRES_NEW see uncommitted outer changes?* No, it is a separate transaction.

**60-second answer**
REQUIRED joins, REQUIRES_NEW suspends and starts independently, NESTED uses savepoints, and the others vary support. Isolation controls anomalies and defaults differ by database; InnoDB uses repeatable read.

**Further reading**
- [Transaction propagation](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/tx-propagation.html)

### Q132 [senior] Spring events, profiles and `@Value`/`Environment`: what are the traps?
qid: vector-java-132
tags: vector, spring-core
objective: concept

**Start here: the concepts**
Events decouple publishers from listeners. Profiles activate groups of beans or properties. `Environment` and `@Value` read configuration from property sources.

**What the interviewer is checking**
Practical hygiene around configuration and event semantics.

**How I answer it**
- Events: `ApplicationEventPublisher.publishEvent(Object)`; listeners via `@EventListener`; synchronous by default, in the publisher's thread and transaction; async needs `@Async` or an async multicaster.
- `@TransactionalEventListener(AFTER_COMMIT)` avoids side effects for rolled-back work.
- Profiles: `@Profile("prod")`, `spring.profiles.active`; Boot 2.4+ uses `spring.config.activate.on-profile` in multi-document files.
- `@Value("${retry.max:3}")` supports defaults; failure at startup if missing and no default; SpEL `#{...}`.
- Prefer type-safe `@ConfigurationProperties` with validation over scattered `@Value` strings.
- Never commit secrets in property files; use environment variables or a secret manager.
- Precedence: command-line arguments, system properties and environment variables override files.

**Trade-offs and what can go wrong**
Too many profiles multiply test paths; profile-specific beans can mask configuration gaps. A listener exception in a synchronous event can roll back the publisher.

**Practical check**
Publish an event inside a transaction that rolls back; compare a plain listener and an AFTER_COMMIT listener.

**Follow-ups to expect**
- *Where do environment variables fit?* They override file-based properties; the full precedence list is in the Spring Boot module.
- *How do you test profile-specific behaviour?* `@ActiveProfiles` in tests.

**60-second answer**
Events are synchronous unless made async, so after-commit listeners protect side effects. Profiles and properties should stay few and typed, with secrets outside the repo.

**Further reading**
- [Environment abstraction](https://docs.spring.io/spring-framework/reference/core/beans/environment.html)

### Q133 [senior] What is a `BeanPostProcessor`, and how would you write a custom one?
qid: vector-java-133
tags: vector, spring-core, coding
objective: coding

**Start here: the concepts**
A `BeanPostProcessor` is a container extension that sees every bean before and after initialisation and may replace it. It is how annotations like `@Autowired` and AOP proxies work.

**What the interviewer is checking**
Understanding of framework internals at a practical level.

**How I answer it**
- Implement `postProcessBeforeInitialization` and `postProcessAfterInitialization`; return the same bean or a wrapper or proxy.
- Example: scan beans for a custom `@Audited` annotation and wrap them in a proxy that records calls; or validate that every `@Component` has a required annotation at startup.
- Register as a `static @Bean` method so the post-processor is created early and does not force its enclosing configuration to initialise too soon.
- `BeanFactoryPostProcessor` works on definitions before any beans exist (for example `PropertySourcesPlaceholderConfigurer`).
- Beans created before all post-processors are registered are not processed by later ones, which logs "not eligible for getting processed by all BeanPostProcessors".
- Keep post-processors fast, since they run for every bean.

**Trade-offs and what can go wrong**
A buggy processor breaks startup in obscure ways. Prefer AOP or events for application-level concerns; reserve processors for infrastructure.

**Practical check**
Write a processor that logs each bean's class name containing `Service` and check that early-created beans produce the "not eligible" log line when misconfigured.

**Follow-ups to expect**
- *Which processor handles `@Autowired`?* `AutowiredAnnotationBeanPostProcessor`.
- *Which creates AOP proxies?* `AnnotationAwareAspectJAutoProxyCreator` (or the Boot-managed auto-proxy creator).

**60-second answer**
A BeanPostProcessor hooks every bean's initialisation and can wrap or replace it. I register it as a static bean, keep it light and use it only for infrastructure concerns.

**Further reading**
- [Container extension points](https://docs.spring.io/spring-framework/reference/core/beans/factory-extension.html)

### Q134 [senior] Draw and explain the container startup and proxy creation flow you would put on a whiteboard.
qid: vector-java-134
tags: vector, spring-core, diagrams
objective: concept

**Start here: the concepts**
A good diagram shows definitions first, post-processing second and instances third, with the proxy produced at the end of bean initialisation.

**What the interviewer is checking**
Whether your mental model matches the real order.

**How I answer it**
```mermaid
sequenceDiagram
    participant App as SpringApplication
    participant Ctx as ApplicationContext
    participant BDR as Bean definitions
    participant BFPP as BeanFactoryPostProcessors
    participant BPP as BeanPostProcessors
    participant Bean as Bean instance
    App->>Ctx: create context
    Ctx->>BDR: scan, import, register definitions
    Ctx->>BFPP: modify definitions (placeholders, config classes)
    Ctx->>BPP: register processors
    Ctx->>Bean: instantiate + inject dependencies
    Bean->>BPP: before init (@PostConstruct)
    Bean->>BPP: after init (create AOP/transaction proxy)
    BPP-->>Ctx: proxy replaces bean in the container
    Ctx->>App: ContextRefreshedEvent, runners
```
- Call out that callers receive the proxy, and the proxy delegates to the target.
- Show a request later flowing: caller, proxy, interceptor chain (transaction, security, cache), target, then back.
- Mention eager singletons versus lazy beans, and where failures appear.

**Trade-offs and what can go wrong**
Diagrams that show proxies created at call time mislead; they are created at startup. A diagram must match the implementation (the sequence above follows `AbstractApplicationContext.refresh()`).

**Practical check**
Set a breakpoint in a `BeanPostProcessor.postProcessAfterInitialization` for a `@Transactional` service and observe it return a CGLIB subclass.

**Follow-ups to expect**
- *Where do component-scanned definitions come from?* The `ConfigurationClassPostProcessor`, a `BeanDefinitionRegistryPostProcessor`.
- *What changes with Spring AOT?* Definitions and some proxies are generated at build time.

**60-second answer**
Definitions load, definition post-processors run, bean post-processors register, singletons are instantiated, and the after-init processors replace beans with proxies. Calls then travel proxy, interceptors, target.

**Further reading**
- [ApplicationContext.refresh javadoc](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/context/support/AbstractApplicationContext.html)

### Q135 [senior] Lazy beans, `@DependsOn` and startup ordering: when do you need them?
qid: vector-java-135
tags: vector, spring-core
objective: concept

**Start here: the concepts**
By default singletons are created eagerly in dependency order. `@Lazy` defers creation to first use; `@DependsOn` forces an order where no direct dependency exists.

**What the interviewer is checking**
Pragmatic use and the downside of hiding failures.

**How I answer it**
- `@Lazy` on a bean or injection point (a proxy is injected); `spring.main.lazy-initialization=true` in Boot makes all beans lazy.
- Benefits: faster startup in development and tests. Costs: configuration errors and slow first requests move to runtime; cold-start spikes under load.
- `@DependsOn("flywayInitializer")` ensures a bean creates after another that it does not inject, for example a schema migration before a JPA consumer (Boot does this for Flyway automatically).
- Implicit ordering of listeners and runners: use `@Order` or `Ordered`.
- Eager validation is valuable for configuration properties; do not make those lazy.
- Readiness probes should reflect completion of startup tasks, not just the web server.

**Trade-offs and what can go wrong**
Global lazy init often hides a broken bean until production. Overuse of `@DependsOn` signals missing explicit dependencies.

**Practical check**
Introduce a bad bean definition; show startup fails eagerly but succeeds lazily until first access.

**Follow-ups to expect**
- *Is lazy init good for prod?* Sometimes for serverless, with warm-up requests; verify the trade-off.
- *How does `@Lazy` on an injection point work?* A lazy-resolution proxy.

**60-second answer**
I keep singletons eager so wiring errors fail startup, use @Lazy for genuinely rare or costly beans, and @DependsOn only for implicit ordering such as migrations.

**Further reading**
- [Lazy-initialized beans](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-lazy-init.html)
