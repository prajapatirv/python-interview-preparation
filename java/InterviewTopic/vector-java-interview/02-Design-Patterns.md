# Module 02 — Singleton and design patterns (P0)

Hypothetical interview exercises on Java 17/21. Documentation: [Spring bean scopes](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html) · [Java SE 21 API](https://docs.oracle.com/en/java/javase/21/docs/api/index.html).

### Q48 [senior] List every way to write a Singleton in Java and rank them for production.
qid: vector-java-048
tags: vector, patterns
objective: comparison

**Start here: the concepts**
A GoF Singleton guarantees one instance per class loader and a global access point. The variants differ in laziness, thread safety and resistance to reflection or serialization.

**What the interviewer is checking**
Whether you know the failure modes of each form and choose the simplest correct one.

**How I answer it**
- Eager static field: `private static final X INSTANCE = new X();` simple, thread-safe by class initialisation, not lazy.
- Synchronized `getInstance()`: lazy and safe but locks every call.
- Double-checked locking: needs `volatile` on the field; without it another thread can observe a partly constructed object.
- Bill Pugh holder: a private static nested class holds the instance; lazy and safe with no locking, relying on JVM class-init guarantees.
- Enum singleton: `enum X { INSTANCE; }` safe against serialization and reflection (the JVM refuses reflective enum construction).
- Ranking: enum or holder for plain Java; in Spring, do not hand-write one at all, declare a bean (default scope is singleton per container).

**Trade-offs and what can go wrong**
Singletons hide dependencies, make tests order-dependent and carry global state. A static-field singleton is per class loader, so each container or plugin loader gets its own.

**Practical check**
Implement the holder idiom, then try to break it: call the private constructor via reflection and read the instance count. Repeat with an enum and observe the exception.

**Follow-ups to expect**
- *Why does DCL need volatile?* Without it, the write that publishes the reference can be reordered before construction completes.
- *Does serialization break a normal singleton?* Yes, deserialising makes a new instance unless `readResolve` returns the existing one.

**60-second answer**
For plain Java I use the holder idiom or an enum; DCL only with volatile. In Spring I let the container manage a single instance, because it is injectable and testable and I avoid static globals.

**Further reading**
- [JLS 12.4.2 — class initialization procedure](https://docs.oracle.com/javase/specs/jls/se21/html/jls-12.html#jls-12.4.2)

### Q49 [senior] Spring singleton scope versus the GoF Singleton: what is actually different?
qid: vector-java-049
tags: vector, patterns, spring
objective: comparison

**Start here: the concepts**
A Spring singleton is one bean instance per container and bean definition. The GoF Singleton is one instance per class loader, enforced by the class itself.

**What the interviewer is checking**
Correct scope vocabulary and the thread-safety consequence.

**How I answer it**
- Spring can host two beans of the same class with different names: both singletons by scope.
- Two application contexts in one JVM each have their own instance.
- The class stays an ordinary class with a public constructor; the container, not the class, limits creation.
- Because one instance serves all threads, a singleton bean must be stateless or safely synchronised; request-specific state belongs in method locals or a request-scoped bean.
- Injecting a prototype or request-scoped bean into a singleton needs a scoped proxy, `ObjectProvider` or a lookup method, otherwise it is injected once.
- Lifecycle: singletons are created eagerly at startup by default, which surfaces wiring errors early; `@Lazy` defers creation.

**Trade-offs and what can go wrong**
Mutable fields in a singleton service (a `SimpleDateFormat`, a per-request user) cause cross-request data leaks. Eager creation lengthens startup in large apps.

**Practical check**
Create a singleton service with a mutable `currentUser` field and call it from two threads with different users; show the leak. Fix by passing the user as an argument.

**Follow-ups to expect**
- *Can one class have two Spring singleton beans?* Yes, with different bean names.
- *How do you get a fresh dependency per call?* `ObjectProvider<T>.getObject()` or a scoped proxy.

**60-second answer**
Spring singleton means one instance per container per definition, not per JVM or class, and the class is unaware of it. It forces stateless design, and prototype or request dependencies need a provider or scoped proxy.

**Further reading**
- [Bean scopes](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html)

### Q50 [senior] When do you choose Factory, Abstract Factory or Builder? Show a Builder with validation.
qid: vector-java-050
tags: vector, patterns
objective: comparison

**Start here: the concepts**
Factory methods hide which class is created. Abstract Factory creates families of related objects. Builder assembles a complex object step by step.

**What the interviewer is checking**
Matching the pattern to the problem and knowing where records or Spring already do the job.

**How I answer it**
- Factory method: `NotificationChannel.of(type)` returns an email or SMS implementation behind one interface; in Spring, inject a `Map<String, NotificationChannel>` keyed by bean name.
- Abstract Factory: one factory produces a coherent set (for example a `UiKit` with button and dialog for one platform); rare in service code.
- Builder: many optional parameters, readability and invariants checked in `build()`. Validate required fields and cross-field rules there so an invalid object never exists.
- Prefer a record with a static factory or a compact constructor when the parameter list is short and all fields are required.
- Builder output should be immutable; the builder itself is a mutable, single-thread helper.

**Trade-offs and what can go wrong**
Telescoping constructors are error-prone; a builder with no validation just moves the problem. Lombok `@Builder` is convenient but hides the validation point unless you customise it.

**Practical check**
Build a `CertificateRequest` through a builder requiring `learnerId` and `courseId` and rejecting an expiry before issue date. Show `build()` throwing for a missing field.

**Follow-ups to expect**
- *Builder versus telescoping versus setters?* Setters leave the object partly constructed and mutable; the builder gives named parameters and one validation point.
- *How does Spring use factories?* `FactoryBean`, `@Bean` methods and `BeanFactory` itself.

**60-second answer**
Factory when the caller should not know the concrete type, Abstract Factory for families, Builder for many optional fields with validation in build(). For small value types I use a record.

**Further reading**
- [Records (Java Tutorials)](https://docs.oracle.com/en/java/javase/21/language/records.html)

### Q51 [senior] Replace an if/else chain for discount rules using Strategy, and show how Spring wires it.
qid: vector-java-051
tags: vector, patterns, spring
objective: design

**Start here: the concepts**
Strategy encapsulates interchangeable algorithms behind one interface so the caller picks or receives one without branching on type.

**What the interviewer is checking**
Open/closed thinking and practical Spring usage (injecting all implementations).

**How I answer it**
- Define `interface PricingRule { boolean applies(Order o); Money discount(Order o); }`.
- Implement each rule as its own `@Component`; Spring injects `List<PricingRule>` into the pricing service.
- The service filters applicable rules and applies them; adding a rule means adding a class, with no edits to the service.
- Ordering and conflict policy must be explicit: `@Order`, a priority field or a documented "best discount wins".
- With a keyed choice, inject `Map<String, Strategy>` (bean name as key) or build an `EnumMap` once.
- Each strategy is stateless, so the singleton is safe; test each strategy in isolation.

**Trade-offs and what can go wrong**
For two or three stable branches a switch is clearer. Hidden ordering between strategies is a classic source of subtle pricing bugs, so assert it in a test.

**Practical check**
Create two rules (percentage and bulk) and a service; test that the best discount is applied and that adding a third rule class requires no change in the service test.

**Follow-ups to expect**
- *Strategy versus State?* Strategy is chosen by the client; State changes by itself as the object moves between states.
- *Lambda instead of a class?* For a one-method interface a lambda is a lightweight strategy.

**60-second answer**
Strategy turns branches into implementations behind an interface. In Spring I inject all of them as a list or map, define ordering explicitly and test each rule separately.

**Further reading**
- [Collection injection](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/autowired.html)

### Q52 [senior] Proxy versus Decorator: how does Spring AOP use the Proxy pattern?
qid: vector-java-052
tags: vector, patterns, spring
objective: comparison

**Start here: the concepts**
Both wrap an object behind the same interface. A proxy controls access (laziness, security, remoting, transactions); a decorator adds behaviour.

**What the interviewer is checking**
Connecting patterns to the framework behaviours you will debug (self-invocation, final classes).

**How I answer it**
- Spring creates a proxy around beans that need advice (`@Transactional`, `@Async`, `@Cacheable`, security annotations).
- JDK dynamic proxies implement the bean's interfaces; CGLIB subclasses the class (default in Boot), so the class and methods cannot be `final` for proxying.
- Callers hold the proxy, so a call goes through interceptors, then to the target.
- Self-invocation (`this.method()`) bypasses the proxy, so advice does not run.
- Decorator example in app code: `RetryingChannel` wrapping `NotificationChannel`, adding behaviour chosen by the developer.
- Hibernate lazy loading also uses proxies for entities.

**Trade-offs and what can go wrong**
Proxy surprises: private or final methods not advised, `getClass()` returning a generated subclass, and `@Transactional` ignored on non-public methods in proxy mode.

**Practical check**
Print `bean.getClass()` for a `@Transactional` service and observe the CGLIB name. Then call a `@Transactional` method from another method of the same class and show no transaction starts.

**Follow-ups to expect**
- *How do you fix self-invocation?* Move the method to another bean, inject a self-proxy deliberately, or use AspectJ weaving.
- *Why did Boot default to CGLIB?* `spring.aop.proxy-target-class=true` avoids ClassCastExceptions when injecting by class.

**60-second answer**
Proxy controls access; Decorator adds responsibility. Spring AOP uses proxies, so advice applies only to calls that go through the proxy. Self-invocation and final or private methods are the usual traps.

**Further reading**
- [Proxying mechanisms](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)

### Q53 [senior] Template Method, Observer and Adapter: one realistic use of each in a Spring service.
qid: vector-java-053
tags: vector, patterns, spring
objective: concept

**Start here: the concepts**
Template Method fixes an algorithm's skeleton and lets subclasses fill steps. Observer notifies subscribers of an event. Adapter makes one interface look like another.

**What the interviewer is checking**
Pattern recognition inside code you already use.

**How I answer it**
- Template Method: `JdbcTemplate`, `RestTemplate` and `TransactionTemplate` own the boilerplate (acquire, execute, release) and accept a callback for the variable step.
- Observer: Spring `ApplicationEventPublisher` and `@EventListener`; completing a course publishes `CourseCompleted`, and independent listeners issue the certificate and notify.
- `@TransactionalEventListener(phase = AFTER_COMMIT)` reacts only if the transaction committed, avoiding emails for rolled-back work.
- Adapter: a `LegacyHrClientAdapter` implements your `EmployeeDirectory` interface and translates calls to a third-party SOAP or REST client, isolating the rest of the code.
- Facade is similar but simplifies a subsystem rather than converting an interface.

**Trade-offs and what can go wrong**
Synchronous listeners run in the publisher's thread and transaction, so a slow listener slows the request and an exception can roll back the publisher. Event ordering is not guaranteed without `@Order`.

**Practical check**
Publish an event in a transaction that later rolls back. Show a normal listener runs and an AFTER_COMMIT listener does not.

**Follow-ups to expect**
- *How do you make a listener asynchronous?* `@Async` with an executor, accepting loss of the caller's transaction and context.
- *Are in-process events durable?* No; for reliability use the outbox pattern.

**60-second answer**
Template method is JdbcTemplate-style skeletons, Observer is Spring events with AFTER_COMMIT for safety, and Adapter shields the domain from a foreign client. I remember in-process events are not durable.

**Further reading**
- [Standard and custom events](https://docs.spring.io/spring-framework/reference/core/beans/context-introduction.html#context-functionality-events)

### Q54 [senior] What is the Repository pattern and how does it differ from a DAO?
qid: vector-java-054
tags: vector, patterns, jpa
objective: comparison

**Start here: the concepts**
A repository models a collection of domain aggregates, with queries phrased in domain terms. A DAO is a thinner data-access wrapper around a table or source.

**What the interviewer is checking**
Domain-driven vocabulary and practical Spring Data usage.

**How I answer it**
- Repository: `EnrollmentRepository.findActiveByLearner(...)` returns domain entities and hides storage details.
- DAO: methods mirror CRUD on a table; often one per table.
- Spring Data JPA generates implementations from interfaces; derived queries, `@Query` and `Specification` cover most needs.
- Repositories should be aggregate-scoped: the aggregate root is saved as a unit, and children are not saved independently.
- Keep transaction boundaries in the service layer, not in the repository.
- Do not return entities from controllers; map to DTOs to avoid lazy loading and over-exposure.

**Trade-offs and what can go wrong**
A repository per entity leads to anaemic services and leaky query logic. Overusing derived-query names produces unreadable method names; switch to `@Query` or specifications.

**Practical check**
Replace a generic `findAll().stream().filter(...)` with a derived query and compare SQL logs to show the filter now happens in the database.

**Follow-ups to expect**
- *Where do custom queries go?* A custom fragment interface and implementation merged into the repository.
- *Why not call repositories from controllers?* It leaks persistence concerns and transaction boundaries.

**60-second answer**
A repository represents an aggregate collection in domain language; a DAO is closer to table access. With Spring Data I define interfaces per aggregate, keep transactions in services and map to DTOs at the edge.

**Further reading**
- [Spring Data JPA reference](https://docs.spring.io/spring-data/jpa/reference/)

### Q55 [senior] Observer, Facade and Decorator all "wrap" things: how do you tell them apart in an interview?
qid: vector-java-055
tags: vector, patterns
objective: comparison

**Start here: the concepts**
Decorator adds behaviour behind the same interface. Facade offers a simpler interface to many collaborators. Observer decouples a notifier from its subscribers.

**What the interviewer is checking**
Intent-based classification: patterns are named by what problem they solve, not by class shapes.

**How I answer it**
- Decorator: same interface in and out, stackable, runtime composition (logging, retry, caching around a client).
- Facade: a new, narrower interface (`EnrollmentFacade.enroll(...)` orchestrating eligibility, seats and notification); callers no longer see the subsystem.
- Observer: one-to-many notification; publisher does not know subscriber types.
- Test question: does the wrapper keep the interface (decorator) or change it (facade or adapter)? Does it call out to unknown listeners (observer)?
- In Spring, a facade service orchestrating several services is common; keep it free of business rules or it becomes a god class.

**Trade-offs and what can go wrong**
Facades can hide transaction scope; document which operations are atomic. Stacked decorators make debugging call chains harder, so log at a single layer.

**Practical check**
Draw three tiny diagrams for a course-enrolment flow (decorated client, facade, event) and label which interface each exposes.

**Follow-ups to expect**
- *Facade versus Mediator?* A facade is one-directional simplification; a mediator coordinates peers who talk to each other.
- *Can a decorator break Liskov?* Yes if it changes contract behaviour, for example swallowing exceptions.

**60-second answer**
Decorator keeps the interface and adds behaviour, Facade simplifies a subsystem with a new interface, Observer broadcasts events to unknown subscribers. I name patterns by intent.

**Further reading**
- [Java SE API — java.util.Observer deprecation note](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Observer.html)

### Q56 [senior] Write a thread-safe lazy cache using the holder idiom and show how to test it deterministically.
qid: vector-java-056
tags: vector, patterns, concurrency
objective: coding

**Start here: the concepts**
A lazily initialised, shared, read-mostly resource must be published once and visible to all threads. Class initialisation gives that guarantee without explicit locks.

**What the interviewer is checking**
Correctness reasoning plus how to test a race without sleeps.

**How I answer it**
- Put the instance in a private static nested class: `private static class Holder { static final Catalog INSTANCE = load(); }`.
- `getInstance()` returns `Holder.INSTANCE`; the JVM runs the initialiser once and safely publishes it.
- If loading can fail, a failed static initialiser poisons the class (`NoClassDefFoundError`); for retryable loads use a `Supplier` memoizer with a lock or `AtomicReference` and retry.
- Deterministic test: start N threads at a `CountDownLatch` barrier, each calls `getInstance()`; assert one instance via a counter incremented in the loader and all references equal.
- Avoid `Thread.sleep`; use latches and bounded `await` with a timeout.
- For per-key lazy values use `ConcurrentHashMap.computeIfAbsent` with a short, side-effect-free function.

**Trade-offs and what can go wrong**
Static holders cannot be reset in tests, so inject the dependency behind an interface for most code. `computeIfAbsent` with a long-running mapping function blocks other updates to the same bin.

**Practical check**
Run 32 threads released together; assert the loader counter is exactly 1. Mutate the code to a non-volatile DCL and see how hard the failure is to reproduce, which is why you reason rather than hope.

**Follow-ups to expect**
- *Why is this lazy?* The nested class is not initialised until `Holder` is first touched.
- *Can I reset it for tests?* Not safely; inject a provider instead.

**60-second answer**
The holder class gives lazy, lock-free, safe publication through JVM class initialisation. I test it with a latch releasing many threads and a load counter, and I use a retryable memoizer when loading can fail.

**Further reading**
- [CountDownLatch](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CountDownLatch.html)

### Q57 [senior] What is Dependency Injection, and why does constructor injection beat field injection?
qid: vector-java-057
tags: vector, patterns, spring
objective: comparison

**Start here: the concepts**
Dependency injection supplies a class's collaborators from outside rather than having it create or look them up. Spring is one container that does this.

**What the interviewer is checking**
A reasoned preference, not a slogan, linked to testing and immutability.

**How I answer it**
- Constructor injection: dependencies are `final`, the object is fully built or not at all, required collaborators are explicit and unit tests need no container.
- Field injection (`@Autowired` on a field): hides dependencies, prevents `final`, requires reflection or a container in tests.
- Setter injection: suits genuinely optional or re-configurable dependencies.
- Since Spring 4.3 a single constructor needs no `@Autowired`.
- Too many constructor parameters is a design smell: the class has too many responsibilities.
- Circular dependencies fail fast with constructor injection (and are disallowed by default in Boot 2.6+), which exposes design problems instead of hiding them.

**Trade-offs and what can go wrong**
Lombok `@RequiredArgsConstructor` reduces boilerplate but hides the parameter list. Field injection remains common in legacy code; refactor gradually.

**Practical check**
Write a unit test for a service with constructor injection using a Mockito mock and no Spring context; try the same with field injection and note the reflection need.

**Follow-ups to expect**
- *What if two beans match a type?* Use `@Qualifier`, `@Primary`, or inject a collection.
- *Is DI the same as IoC?* IoC is the broader principle; DI is one way to achieve it.

**60-second answer**
DI passes collaborators in from outside. I use constructor injection for required dependencies: it makes them final and explicit and keeps unit tests container-free, and it surfaces circular dependencies early.

**Further reading**
- [Constructor-based injection](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)

### Q58 [senior] Design an extensible `ReportExporter` (CSV, PDF, XLSX) so a new format needs no change to existing code.
qid: vector-java-058
tags: vector, patterns, design
objective: design

**Start here: the concepts**
Closed for modification, open for extension: a stable interface plus a registry of implementations selected by key.

**What the interviewer is checking**
A concrete, testable design, using Spring wiring and an explicit failure for unknown formats.

**How I answer it**
- Interface: `String format(); void export(ReportData data, OutputStream out);`.
- Each exporter is a `@Component`; a `ReportExporterRegistry` receives `List<ReportExporter>` and builds a `Map<String, ReportExporter>` at construction, failing on duplicate keys.
- Lookup of an unknown format throws a typed `UnsupportedFormatException` mapped to HTTP 400 (or 406 for `Accept`-driven negotiation).
- Stream to the `OutputStream` instead of building a byte array, so large reports do not exhaust the heap.
- Cross-cutting needs (audit, metrics) wrap the registry call, not each exporter.
- Tests: one contract test run against every exporter through a parameterised test.

**Trade-offs and what can go wrong**
Registries keyed by strings need case and alias normalisation. Library-specific exceptions must be translated at the boundary. Very large exports belong in an asynchronous job with a download link.

**Practical check**
Add a `TsvExporter` class and show that only the new file and one test change.

**Follow-ups to expect**
- *Would an enum switch be wrong?* It is fine for a closed set, but each new format edits the enum and switch.
- *How do you protect memory on huge reports?* Stream and page through the database cursor or keyset.

**60-second answer**
I define an exporter interface, register implementations through Spring collection injection, look them up by format with a clear failure for unknown values, stream the output and run one parameterised contract test across all exporters.

**Further reading**
- [Spring MVC content negotiation](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-config/content-negotiation.html)

### Q59 [senior] What goes wrong with the Singleton when tests run in parallel, and how do you design around it?
qid: vector-java-059
tags: vector, patterns, testing
objective: debugging

**Start here: the concepts**
A static singleton is global mutable state. Tests that share it affect each other, and ordering or parallelism changes results.

**What the interviewer is checking**
Testability reasoning and practical mitigation, not abolishing singletons.

**How I answer it**
- Symptoms: tests pass alone but fail together, or fail only on CI with parallel execution.
- Cause: cached state, counters, configuration or connections held in a static field survive between tests.
- Design out: inject the collaborator through a constructor and let the container own the single instance.
- If a legacy static singleton must stay, add a package-private reset hook used only in tests, or wrap it behind an interface and stub it.
- With Spring tests, context caching shares singleton beans between test classes; use `@DirtiesContext` sparingly, because it recreates the context and slows the suite.
- Prefer stateless beans so sharing is safe.

**Trade-offs and what can go wrong**
Reset hooks in production code are a smell. `@DirtiesContext` everywhere can multiply test time dramatically.

**Practical check**
Create a static counter singleton and two tests that both assume it starts at zero. Run in a random order or in parallel to see failures, then refactor to an injected instance.

**Follow-ups to expect**
- *How does JUnit 5 run tests in parallel?* Through `junit.jupiter.execution.parallel.enabled`; tests must be independent.
- *What is test pollution?* State left behind by one test that alters another.

**60-second answer**
Static singletons leak state across tests. I inject dependencies and let Spring manage single instances, keep beans stateless, and use dirtying of the context only when unavoidable.

**Further reading**
- [JUnit 5 parallel execution](https://junit.org/junit5/docs/current/user-guide/#writing-tests-parallel-execution)

### Q60 [senior] Singleton via enum: why is it safe, and what are its limits?
qid: vector-java-060
tags: vector, patterns
objective: concept

**Start here: the concepts**
The language guarantees each enum constant is instantiated exactly once, by the JVM, and forbids reflective construction and ordinary deserialization of duplicates.

**What the interviewer is checking**
Understanding of why a trick works and where it stops working.

**How I answer it**
- `enum Registry { INSTANCE; ... }` is initialised on first use by class initialisation, which is thread-safe.
- `Constructor.newInstance` on an enum throws `IllegalArgumentException: Cannot reflectively create enum objects`.
- Serialization of enums writes only the name, and deserialization looks up the existing constant, so no second instance.
- Limits: it cannot extend another class (it implicitly extends `Enum`), is not lazy in a way separate from its class loading, and is awkward for a dependency that requires construction-time parameters.
- It can implement interfaces, so tests can substitute behaviour behind an interface.
- Still per class loader.

**Trade-offs and what can go wrong**
Mutable state in an enum singleton is still global state. Treat the enum as a stateless service or a holder of immutable configuration.

**Practical check**
Attempt to build a second instance reflectively and by deserialization on a classic singleton and on an enum, then compare outcomes.

**Follow-ups to expect**
- *Can enum singleton be lazy?* It loads when first referenced; to defer further, hide it behind a method.
- *When would I avoid it?* When I need Spring-managed dependencies injected.

**60-second answer**
Enums are instantiated once by the JVM, resist reflection and deserialization duplicates, and are thread-safe through class initialisation. They cannot extend a class or take injected dependencies, so Spring beans are better in an application.

**Further reading**
- [Enum types](https://docs.oracle.com/javase/tutorial/java/javaOO/enum.html)

### Q61 [senior] How would you explain the Facade and Adapter used when migrating a legacy SOAP client behind a REST service?
qid: vector-java-061
tags: vector, patterns, migration
objective: design

**Start here: the concepts**
Migration is safest when new code depends on an interface you own. An adapter translates between that interface and the legacy client, and a facade presents one simple entry point.

**What the interviewer is checking**
Strangler-style thinking applied with patterns, relevant to the modernization requirement.

**How I answer it**
- Define a domain interface `EmployeeDirectory` with the operations your code actually needs.
- Write `SoapEmployeeDirectory implements EmployeeDirectory` that calls the legacy client and maps its types to domain objects (the Adapter).
- Later write `RestEmployeeDirectory` and switch by configuration or feature flag; both satisfy the same contract tests.
- A facade, such as `EmployeeProfileService`, composes directory, role and department calls into one operation for controllers.
- Keep legacy exceptions and generated classes inside the adapter package so they never spread.
- Run both implementations in a shadow comparison during rollout and compare results before switching.

**Trade-offs and what can go wrong**
The adapter adds mapping code and an extra layer; keep it thin. If the legacy model is lossy, document gaps instead of hiding them.

**Practical check**
Write one contract test class parameterised over both implementations and run it against fakes of each backend.

**Follow-ups to expect**
- *How do you roll back?* Flip the flag; the legacy adapter remains deployable until retired.
- *What if responses differ?* Log both, alert on divergence and fix the mapping before cutover.

**60-second answer**
I own the interface, adapt the legacy client behind it, add the new implementation next to it, prove both against the same contract tests and switch with a flag. Legacy types never leave the adapter.

**Further reading**
- [Strangler fig pattern (Martin Fowler)](https://martinfowler.com/bliki/StranglerFigApplication.html)

### Q62 [senior] What is Dependency Inversion in a layered Spring app, and how do you stop the domain depending on JPA?
qid: vector-java-062
tags: vector, patterns, spring, design
objective: design

**Start here: the concepts**
High-level business rules should depend on abstractions that low-level details implement. The dependency arrow points inward to the domain.

**What the interviewer is checking**
Pragmatism: when separating domain and persistence models is worth the cost.

**How I answer it**
- Domain defines `interface EnrollmentRepository` in its own package using domain types.
- Infrastructure provides `JpaEnrollmentRepository` implementing it with an entity class and mappers.
- The service depends only on the interface; the JPA adapter depends on the domain, never the reverse.
- Cheaper compromise: annotate the domain entity with JPA and accept the coupling for CRUD-style modules, while hiding persistence details from the web layer with DTOs.
- Use the full separation when the domain is rich, long-lived or must survive a storage change; skip it for simple CRUD.
- Enforce direction with package structure and an architecture test (for example ArchUnit).

**Trade-offs and what can go wrong**
Duplicate models need mappers, which cost time and can drift. Premature hexagonal architecture slows a small team.

**Practical check**
Add an ArchUnit-style rule (or a simple import check) that classes in the domain package never import `jakarta.persistence`.

**Follow-ups to expect**
- *Where do transactions live?* In application services, using Spring's `@Transactional` on the outer layer.
- *Is Spring Data an adapter?* It is an infrastructure implementation behind a repository interface.

**60-second answer**
The domain owns the interface and infrastructure implements it. I apply that separation for rich domains and accept annotated entities for simple CRUD, enforcing package direction with a test.

**Further reading**
- [Hexagonal architecture (Alistair Cockburn)](https://alistair.cockburn.us/hexagonal-architecture/)

### Q63 [senior] Name three anti-patterns you have seen or would flag in a code review of a Spring service.
qid: vector-java-063
tags: vector, patterns, review
objective: behavioral

**Start here: the concepts**
Anti-patterns are recurring designs that look convenient and cause predictable defects. Reviewers should name the cost and offer the replacement.

**What the interviewer is checking**
Review judgment and a constructive tone. State only what you have actually seen; otherwise present them as common risks.

**How I answer it**
- Anaemic god service: one service class with all rules and many dependencies; split by capability.
- Entity leakage: returning JPA entities from controllers; leads to lazy loading exceptions, over-posting and accidental data exposure. Use DTOs.
- Catch-and-swallow or catch-log-rethrow at every layer; handle once at the boundary and keep the cause.
- Mutable state in singleton beans; make beans stateless.
- Transaction annotation on controllers or on private methods; place it on public service methods.
- When asked "have you seen this", answer with a concrete, confirmed example from your own work, or say you are describing a common risk.

**Trade-offs and what can go wrong**
Rewriting everything at once is riskier than fixing the pattern when touching the code. Prioritise by blast radius (security, data loss) first.

**Practical check**
Prepare one real review comment from your own history in STAR form: what you saw, what you proposed, what changed.

**Follow-ups to expect**
- *How do you give this feedback to a senior colleague?* Reference evidence, propose an alternative, and agree a small first step.
- *Do you block a merge on it?* Block on security and data correctness; suggest on style.

**60-second answer**
I flag god services, entity leakage, swallowed exceptions, mutable singleton state and misplaced transactions, explain the failure each causes and propose a small incremental fix.

**Further reading**
- [Spring transaction management](https://docs.spring.io/spring-framework/reference/data-access/transaction.html)
