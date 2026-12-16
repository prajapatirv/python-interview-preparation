# Module 12 — Core Java for senior interviews (the language items in the source PDF)

Illustrative interview practice. These cards cover the PDF's chapter 1 items not handled in Module 01: concurrency choices, strings, exceptions, `Optional`, text blocks, lambdas, Fork/Join, `var`, SOLID, locks, `CompletableFuture`, annotations, references, class loaders and modules. Examples are hypothetical payment-style cases.

### Q121 [senior] ExecutorService, virtual threads or CompletableFuture: how do you choose?
qid: jcq-121
tags: j2ee-cqrs, java-21, concurrency
objective: comparison

**Start here: the concepts**
`ExecutorService` runs tasks on a pool of platform threads. `CompletableFuture` composes asynchronous steps without blocking. Virtual threads let ordinary blocking code scale to very many concurrent tasks.

**What the interviewer is checking**
That you pick by workload (CPU-bound or I/O-bound) and by code complexity, not by fashion.

**How I answer it**
- Context: a reconciliation service that makes 10,000 outbound calls, and a risk calculation that burns CPU.
- CPU-bound work: a fixed pool sized to the number of cores (or `ForkJoinPool` for divide and conquer). More threads than cores only add context switches.
- I/O-bound work: virtual threads (`Executors.newVirtualThreadPerTaskExecutor()`), writing straight-line blocking code and letting the JVM park waiting threads.
- Composition: `CompletableFuture` when you need to combine results (`thenCombine`, `allOf`) or build a non-blocking pipeline; with virtual threads you often need it less, because you can simply call methods in order.
- Always pass your own executor to `CompletableFuture` async methods. The default common pool is shared and sized to the CPU.
- Whatever you choose, bound the real resources (database pool, downstream rate), because the thread pool is no longer the limiter with virtual threads (Module 01, Q2).

**Trade-offs and what can go wrong**
A fixed pool on I/O-bound work caps throughput at pool size. Blocking inside the common pool starves unrelated parallel streams.

**Practical check**
Run 1,000 tasks that sleep 100 ms on a pool of 20 threads and on virtual threads and compare total time.

**Follow-ups to expect**
- *Can virtual threads run CPU work?* They can, but give no speedup over platform threads.
- *Does `CompletableFuture` still matter?* For composition and for APIs already returning futures.

**60-second answer**
CPU-bound work goes on a core-sized pool or Fork/Join, I/O-bound work goes on virtual threads with plain blocking code, and `CompletableFuture` is for composing results. I always supply the executor and bound downstream resources.

**Further reading**
- [java.util.concurrent](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)

### Q122 [mid] String, StringBuilder and StringBuffer: when is each right?
qid: jcq-122
tags: j2ee-cqrs, java-core, strings
objective: comparison

**Start here: the concepts**
`String` is immutable. `StringBuilder` is a mutable, unsynchronised buffer. `StringBuffer` is the older synchronised version of the same idea.

**What the interviewer is checking**
Accurate reasoning about immutability, cost and thread safety.

**How I answer it**
- Context: building a SQL statement, a log line or a message of many parts in a loop.
- `String`: constants, keys and values you pass around. Immutability makes it safe to share and cache (the string pool, hash code caching) and safe as a map key.
- `StringBuilder`: building text in one method or thread. Concatenating in a loop with `+=` creates a new object each pass, so use a builder there.
- `StringBuffer`: every method is synchronised, which is rarely what you need. A builder is almost never shared across threads; if it is, protect it with proper design rather than per-call locks.
- A single expression such as `"a" + b + "c"` is compiled efficiently (`invokedynamic` concatenation since Java 9), so do not replace it with a builder by habit.
- Text composed from user input must be escaped or parameterised: use `PreparedStatement` for SQL and a proper XML or JSON writer, not string building (injection risk).
- `String.formatted(...)` and text blocks improve readability (Q125). String templates were a preview feature in Java 21 and later withdrawn, so do not rely on them.

**Trade-offs and what can go wrong**
Using strings for secrets leaves them in memory until garbage collected; use a `char[]` that you clear for passwords where the API allows. Building SQL by concatenation invites injection.

**Practical check**
Time one million concatenations with `+=` and with a `StringBuilder`.

**Follow-ups to expect**
- *Is `String` really thread-safe?* Yes, because it is immutable.
- *What is `intern()`?* Returns the pooled instance; rarely needed.

**60-second answer**
`String` is immutable and safe to share, `StringBuilder` is for building text in one thread and `StringBuffer` is the legacy synchronised version I avoid. Anything that carries user input goes through parameters or a proper writer, never concatenation.

**Further reading**
- [StringBuilder API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/StringBuilder.html)

### Q123 [mid] Checked versus unchecked exceptions: what is your policy in a Spring Boot service?
qid: jcq-123
tags: j2ee-cqrs, java-core, exceptions
objective: concept

**Start here: the concepts**
Checked exceptions (subclasses of `Exception` other than `RuntimeException`) must be declared or caught. Unchecked ones (`RuntimeException` and `Error`) need not be.

**What the interviewer is checking**
A consistent policy tied to transaction behaviour and API design.

**How I answer it**
- Context: a service layer where a failed payment must roll back and the API must return a clear error.
- Policy: business and validation failures are unchecked domain exceptions (`InsufficientFundsException`, `AccountNotFoundException`, `DuplicateTransactionException`), because callers rarely recover locally and checked exceptions clutter signatures.
- Wrap checked infrastructure exceptions (`IOException`, `SQLException`) at the boundary into an unchecked exception that keeps the cause.
- Spring detail: `@Transactional` rolls back on unchecked exceptions by default, but not on checked ones unless `rollbackFor` is set (Module 02, Q14).
- Handle in one place: `@RestControllerAdvice` maps exceptions to status codes and problem details (Module 03, Q30).
- Never swallow: no empty `catch`; log once with context and a correlation id, then rethrow or translate. Do not log and rethrow at every layer.
- Use try-with-resources for closing, and keep the original exception when a close also fails (suppressed exceptions).
- Do not catch `Exception` or `Throwable` broadly except at a top-level boundary.

**Trade-offs and what can go wrong**
Exceptions as control flow are slow and obscure. A generic `RuntimeException("error")` loses meaning and breaks handling.

**Practical check**
Throw a checked exception inside a `@Transactional` method and confirm the data commits; then add `rollbackFor`.

**Follow-ups to expect**
- *Why did Java have checked exceptions?* To force handling of recoverable conditions; many frameworks moved away from them.
- *Is `Error` catchable?* Technically yes; you should not try to recover from `OutOfMemoryError`.

**60-second answer**
Domain failures are unchecked exceptions with clear names, checked infrastructure exceptions are wrapped with their cause, one advice class maps them to responses, and I never swallow or double-log. I set `rollbackFor` when a checked exception must roll back.

**Further reading**
- [Spring exception handling](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-rest-exceptions.html)

### Q124 [mid] How should you use `Optional` in a service layer?
qid: jcq-124
tags: j2ee-cqrs, java-core, optional
objective: concept

**Start here: the concepts**
`Optional<T>` is a return type that says "a value may be absent", so callers must decide what to do.

**What the interviewer is checking**
Correct use and the known misuses.

**How I answer it**
- Context: `findById` on an account repository where the account may not exist.
- Use for return values: `Optional<Account> findById(String id)`, then `orElseThrow(() -> new AccountNotFoundException(id))`, `map`, `filter` and `flatMap` to chain without null checks.
- Avoid for fields, method parameters, JPA entity attributes and DTO properties: it is not serialisable by default, adds noise and nullability is better expressed by overloads or validation.
- Never return `null` from a method that returns `Optional`, and never call `get()` without checking; prefer `orElseThrow()` (no argument, Java 10+).
- `orElse(x)` evaluates `x` eagerly; use `orElseGet(() -> x)` when building it is costly.
- Collections should return empty collections, not `Optional<List<T>>`.
- Optional is not a replacement for validation: it expresses absence, not invalid input.

**Trade-offs and what can go wrong**
Wrapping everything in `Optional` allocates objects and obscures intent. `Optional.of(null)` throws; use `ofNullable` when unsure.

**Practical check**
Rewrite a chain of null checks around three lookups using `flatMap` and `orElseThrow`.

**Follow-ups to expect**
- *Why not for parameters?* It forces callers to wrap values and still allows a `null` Optional.
- *`Optional` in streams?* `Optional.stream()` helps flatten absent values.

**60-second answer**
Return `Optional` from lookups so callers handle absence with `map`, `orElseThrow` and friends. Do not use it for fields, parameters or DTOs, never return `null` for it, and use `orElseGet` when the fallback is expensive.

**Further reading**
- [Optional API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Optional.html)

### Q125 [mid] How do text blocks help with SOAP, JSON and SQL templates?
qid: jcq-125
tags: j2ee-cqrs, java-17, text-blocks
objective: concept

**Start here: the concepts**
A text block (`"""`) is a multi-line string literal that keeps line breaks and removes common leading indentation. It is final since Java 15.

**What the interviewer is checking**
Practical use and the limits (it is formatting, not safety).

**How I answer it**
- Context: a SOAP envelope, a JSON test payload or a long SQL statement embedded in Java.
- Benefits: no escaped quotes or `\n` noise, readable structure, easy copy-paste from a tool. `String.formatted(...)` fills placeholders.
- Indentation: the closing delimiter position sets the incidental whitespace to strip; `\` at the end of a line suppresses the newline and `\s` keeps trailing space.
- Good fits: test fixtures, sample messages, SQL in repositories, XML templates.
- Not a security feature: substituting user data into a text block is still string building. Use `PreparedStatement` parameters for SQL and XML or JSON libraries for structured output, to avoid injection (XML injection, SQL injection).
- For large production templates, prefer files (resources) or a templating engine, so non-developers can review them and syntax highlighting works.

**Trade-offs and what can go wrong**
Mixed tabs and spaces change the stripped indentation unpredictably. Trailing whitespace is removed unless you ask to keep it.

**Practical check**
Write the same SOAP request with concatenation and as a text block and compare readability.

**Follow-ups to expect**
- *Does it work with `.formatted()`?* Yes, and with `MessageFormat`.
- *Where did string templates go?* A preview that was later withdrawn; do not use it.

**60-second answer**
Text blocks make multi-line SOAP, JSON and SQL readable without escaping, and `formatted` fills values. They do not make data safe: user input still goes through parameters or proper writers.

**Further reading**
- [JEP 378: Text Blocks](https://openjdk.org/jeps/378)

### Q126 [mid] Functional interfaces, lambdas and streams: how do you use them in a processing pipeline?
qid: jcq-126
tags: j2ee-cqrs, java-core, streams
objective: coding

**Start here: the concepts**
A functional interface has exactly one abstract method (`Predicate`, `Function`, `Consumer`, `Supplier`). A lambda or method reference is a short implementation of it. Streams chain operations over collections.

**What the interviewer is checking**
Composition of rules, readability and the pitfalls of streams.

**How I answer it**
- Context: filter suspicious payments and compute totals per account.
- Rules as values: `Predicate<Payment> valid = notExpired.and(sufficientFunds).and(notBlocked)` composes testable business rules; a `Function` or a small interface represents a pricing strategy.
- Streams: `payments.stream().filter(this::isSuspicious).collect(groupingBy(Payment::accountId, summingLong(Payment::minorUnits)))`; `toList()` (Java 16+) returns an unmodifiable list.
- Good habits: keep lambdas short (extract a method), avoid side effects inside `map` and `filter`, prefer `collect` over mutating an outside list, use primitive streams for numbers.
- Money: sum `BigDecimal` with `reduce(BigDecimal.ZERO, BigDecimal::add)` or sum minor units as `long`.
- Pitfalls: a stream cannot be reused; lazy evaluation means nothing runs without a terminal operation; checked exceptions in lambdas need wrapping; do not use `parallelStream()` for I/O or on the shared common pool in a server.
- Readability beats cleverness: a plain loop is fine when it is clearer.

**Trade-offs and what can go wrong**
Overlong pipelines are hard to debug. Parallel streams on small data are slower and share the common pool.

**Practical check**
Rewrite a nested loop into a stream and check both give the same result on a test set including empty input.

**Follow-ups to expect**
- *`map` versus `flatMap`?* One-to-one versus one-to-many flattening.
- *Method reference kinds?* Static, bound instance, unbound instance and constructor.

**60-second answer**
I express rules as composable `Predicate` and `Function` values, use streams with `collect` and no side effects, keep lambdas short, handle money with `BigDecimal` reduce or minor units and avoid parallel streams for I/O.

**Further reading**
- [Stream API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/package-summary.html)

### Q127 [senior] When do you use Fork/Join instead of virtual threads for batch work?
qid: jcq-127
tags: j2ee-cqrs, java-core, concurrency
objective: comparison

**Start here: the concepts**
Fork/Join splits a task recursively into subtasks, runs them on a small pool and lets idle workers steal queued work from busy ones (work stealing). It suits CPU-bound divide-and-conquer.

**What the interviewer is checking**
Understanding that the two tools solve different problems.

**How I answer it**
- Context: a nightly job that scores millions of transactions and then writes results to a database.
- Fork/Join (`ForkJoinPool`, `RecursiveTask`, or parallel streams): CPU-heavy computation that divides cleanly, such as splitting by date range and merging results.
- Virtual threads: many tasks that mostly wait on I/O (database writes, HTTP calls).
- Combine them: compute in a pool sized to the cores, then write with virtual threads bounded by the database pool.
- Sizing: parallelism near the number of cores (a little below when sharing a host); avoid blocking inside Fork/Join tasks because workers stall.
- Monitor pool metrics and use a dedicated pool, not the common pool, in a server.
- For fixed independent chunks, a simple executor and a list of futures may be clearer than recursive tasks.

**Trade-offs and what can go wrong**
Tasks that are too small cost more in overhead than they save. Blocking calls inside the common pool starve parallel streams across the whole JVM.

**Practical check**
Sum a large array sequentially, with a parallel stream and with a `RecursiveTask` threshold and compare times.

**Follow-ups to expect**
- *Why work stealing?* It balances uneven subtasks without central queues.
- *Where does Spring Batch partitioning fit?* Across threads or nodes for I/O-heavy chunks (Module 02, Q21).

**60-second answer**
Fork/Join is for CPU-bound divide-and-conquer with work stealing; virtual threads are for I/O waits. In a batch job I compute in a core-sized pool and write with bounded virtual threads, avoiding blocking in the common pool.

**Further reading**
- [Fork/Join tutorial](https://docs.oracle.com/javase/tutorial/essential/concurrency/forkjoin.html)

### Q128 [mid] What is `var`, and how do you use it responsibly?
qid: jcq-128
tags: j2ee-cqrs, java-17, var
objective: concept

**Start here: the concepts**
`var` lets the compiler infer the type of a local variable from its initialiser. The variable is still statically typed.

**What the interviewer is checking**
Knowledge of the limits and a sensible readability rule.

**How I answer it**
- Context: long generic types such as `Map<String, List<PaymentEvent>>` make code noisy.
- Allowed: local variables with an initialiser, `for` loop variables, try-with-resources variables and (Java 11) lambda parameters. Not allowed: fields, method parameters, return types, or a variable without an initialiser or initialised to `null`.
- Good use: when the type is obvious on the right (`var accounts = new ArrayList<Account>()`, `var conn = dataSource.getConnection()`).
- Poor use: `var result = process();` where the type hides meaning, or numeric literals where `long` versus `int` matters.
- Watch diamond inference: `var list = new ArrayList<>()` infers `ArrayList<Object>`.
- Team rule: use `var` when it improves readability, name variables well and keep the declaration close to its use.
- It is compile-time only; it does not change runtime behaviour or performance.

**Trade-offs and what can go wrong**
Inferred types that are too specific can force changes when the right-hand side changes; and reviewers lose the type without an IDE.

**Practical check**
Convert five declarations to `var` and discard any where a reader cannot tell the type.

**Follow-ups to expect**
- *Is `var` dynamic typing?* No.
- *`final var`?* Allowed.

**60-second answer**
`var` infers a local variable's type at compile time. I use it where the type is obvious from the initialiser and avoid it where it hides meaning; it is not allowed for fields, parameters or returns.

**Further reading**
- [JEP 286: Local-variable type inference](https://openjdk.org/jeps/286)

### Q129 [senior] How do the SOLID principles show up in a Spring Boot payment service?
qid: jcq-129
tags: j2ee-cqrs, java-core, design-principles
objective: design

**Start here: the concepts**
SOLID is five design guidelines: single responsibility, open/closed, Liskov substitution, interface segregation and dependency inversion. They aim to keep code easy to change and test.

**What the interviewer is checking**
Concrete examples from a real service, and knowing the principles are guides, not laws.

**How I answer it**
- Context: a payment service that started as one 2,000-line class.
- Single responsibility: `PaymentService` orchestrates a payment; notifications, auditing and fee calculation live in their own beans. A class should have one reason to change.
- Open/closed: payment methods implement `PaymentProcessor` (`CardProcessor`, `BankTransferProcessor`); a new method adds a class and a bean, and a `Map<String, PaymentProcessor>` injected by Spring selects it, with no edit to the existing code.
- Liskov: any `PaymentProcessor` must honour the contract (same preconditions, no surprise exceptions or null results), so callers need not check the concrete type.
- Interface segregation: small interfaces (`PaymentProcessor`, `Refundable`, `ReportingSource`) instead of one wide one that forces empty methods.
- Dependency inversion: the service depends on a `PaymentRepository` interface or a port, not on `JpaPaymentRepository`; Spring injects the implementation, which also makes tests easy with fakes.
- Balance: do not create interfaces with one implementation by reflex or split classes until the flow is unreadable.

**Trade-offs and what can go wrong**
Over-abstraction costs readability. Violations show up as long `if/else` chains on type, classes that need ten mocks in a test and edits in many places for one change.

**Practical check**
Take one `switch` on payment type and refactor it to strategies, then add a new type without editing the existing ones.

**Follow-ups to expect**
- *Constructor injection versus field injection?* Constructor injection makes dependencies explicit and testable.
- *Where do hexagonal ports fit?* They are dependency inversion at the architecture level.

**60-second answer**
Single-responsibility services, strategy beans for open/closed, honoured contracts for Liskov, small interfaces and dependency inversion through Spring injection of ports. I use them to cut change cost and keep tests simple, without over-abstracting.

**Further reading**
- [SOLID principles](https://en.wikipedia.org/wiki/SOLID)

### Q130 [architect] StampedLock or ReentrantReadWriteLock for a read-heavy shared state?
qid: jcq-130
tags: j2ee-cqrs, java-core, concurrency
objective: comparison

**Start here: the concepts**
`ReentrantReadWriteLock` lets many readers or one writer. `StampedLock` adds optimistic reads: read without locking, then validate that no write happened.

**What the interviewer is checking**
Where each wins and the caveats, and whether you would reach for a lock at all.

**How I answer it**
- Context: an in-memory limits table read on every request and updated rarely.
- Read-write lock: simple, reentrant, supports condition variables and fair mode; readers block while a writer holds the lock.
- StampedLock: `long stamp = tryOptimisticRead(); read fields; if (!validate(stamp)) { stamp = readLock(); re-read; unlockRead(stamp); }`. Optimistic reads take no lock, so read-dominated workloads scale better.
- Caveats: `StampedLock` is not reentrant, has no condition support, and the code is easy to get wrong; copy fields into local variables before validating.
- First ask whether a lock is needed. An immutable snapshot swapped through a `volatile` or `AtomicReference` (copy on write) is simpler and often faster for read-mostly data. `ConcurrentHashMap` and `LongAdder` cover many cases.
- Do not hold locks across I/O (virtual-thread pinning, Module 01, Q3).
- Across several instances Java locks do not apply; use the database (Module 01, Q11).

**Trade-offs and what can go wrong**
Misused optimistic reads can observe inconsistent data if you use fields before validation. Lock upgrades can deadlock.

**Practical check**
Benchmark a read-heavy map guarded by each lock and by an immutable snapshot swap.

**Follow-ups to expect**
- *What is lock striping?* Splitting one lock into several for independent keys.
- *`synchronized` versus `ReentrantLock`?* Lock offers timeouts, interruptibility and fairness.

**60-second answer**
`StampedLock` optimistic reads can beat `ReentrantReadWriteLock` for read-heavy state, but it is not reentrant and easier to misuse. For read-mostly data I often prefer an immutable snapshot swapped atomically, and I never hold locks across I/O.

**Further reading**
- [StampedLock API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/locks/StampedLock.html)

### Q131 [senior] How do you chain CompletableFuture steps for an asynchronous flow, and handle errors?
qid: jcq-131
tags: j2ee-cqrs, java-core, concurrency
objective: coding

**Start here: the concepts**
`CompletableFuture` represents a result that will exist later. You attach steps that run when it completes.

**What the interviewer is checking**
Operators, executors and error handling.

**How I answer it**
- Context: after a payment completes, enrich it, send a notification and write an audit entry without blocking the request thread.
- Start: `supplyAsync(() -> paymentService.process(p), executor)`.
- Transform: `thenApply` (map), `thenCompose` (flatMap for a step that itself returns a future), `thenCombine` (merge two independent futures), `thenAccept` and `thenRun` for side effects, and `allOf` or `anyOf` for groups.
- Errors: `exceptionally` for recovery, `handle` to see result or error, `whenComplete` for logging without changing the result. Exceptions are wrapped in `CompletionException`; unwrap the cause.
- Executors: use `...Async` variants with your own executor so work does not land on the common pool.
- Timeouts: `orTimeout` and `completeOnTimeout` (Java 9+), so a hung step does not wait forever.
- Do not call `join()` or `get()` inside another pipeline stage on the same bounded pool, which can deadlock.
- With virtual threads, sequential blocking code is often simpler (Q121).

**Trade-offs and what can go wrong**
Lost exceptions when no stage handles them; callbacks scatter logic. Propagation of context (trace id, security context) does not happen automatically across threads.

**Practical check**
Make one stage throw and verify `exceptionally` receives a `CompletionException` with the original cause.

**Follow-ups to expect**
- *`thenApply` versus `thenCompose`?* `thenCompose` flattens a nested future.
- *How do you cancel?* Cancellation does not interrupt a running task; design tasks to check state.

**60-second answer**
I start with a supplied executor, chain `thenApply`, `thenCompose` and `thenCombine`, handle errors with `handle` or `exceptionally`, add `orTimeout` and propagate trace context explicitly. For simple sequential I/O I now prefer virtual threads.

**Further reading**
- [CompletableFuture API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html)

### Q132 [senior] How do annotations and Spring Boot's own annotations work internally?
qid: jcq-132
tags: j2ee-cqrs, java-core, spring-boot
objective: concept

**Start here: the concepts**
An annotation is metadata attached to code. It does nothing alone; a compiler, a tool or a framework reads it (at compile time, class-load time or runtime through reflection).

**What the interviewer is checking**
How Spring turns metadata into behaviour: scanning, bean post-processing and proxies.

**How I answer it**
- Context: `@SpringBootApplication` and `@Transactional` appear everywhere, and people treat them as magic.
- Retention and target: `@Retention(RUNTIME)` makes an annotation readable by reflection; `@Target` limits where it applies.
- `@SpringBootApplication` is a meta-annotation: `@Configuration` (bean definitions), `@EnableAutoConfiguration` (conditional configuration from the imports file) and `@ComponentScan` (finds `@Component`, `@Service`, `@Repository`, `@Controller`).
- Stereotypes differ slightly: `@Repository` adds persistence exception translation; the others mark roles.
- Behavioural annotations use proxies: Spring registers bean post-processors that wrap beans (`@Transactional`, `@Async`, `@Cacheable`, `@Validated`, security annotations) in a JDK or CGLIB proxy that adds the cross-cutting behaviour (Module 02, Q14 and Q19).
- Configuration binding: `@ConfigurationProperties` binds environment values to typed classes.
- Custom annotations: define one (`@Auditable`, `@RateLimited`), then read it in an aspect or a `HandlerInterceptor`.
- Limits: proxies do not intercept self-invocation or private methods; compile-time processors (Lombok, MapStruct) work differently.

**Trade-offs and what can go wrong**
Hidden behaviour makes debugging hard; the conditions report and `/actuator/beans` expose what was wired. Too many custom annotations obscure flow.

**Practical check**
Print a bean's class at runtime and see the CGLIB proxy name for a `@Transactional` bean.

**Follow-ups to expect**
- *Meta-annotation?* An annotation placed on another annotation to compose behaviour.
- *Compile-time versus runtime?* Compile-time processors generate code; runtime ones use reflection and proxies.

**60-second answer**
Annotations are metadata. Spring scans them, registers bean definitions and uses post-processors to wrap beans in proxies that add transactions, async execution or caching. `@SpringBootApplication` combines configuration, auto-configuration and component scanning.

**Further reading**
- [Spring annotation-based configuration](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config.html)

### Q133 [architect] What are weak, soft and phantom references, and when do you use them for caches?
qid: jcq-133
tags: j2ee-cqrs, java-core, memory
objective: concept

**Start here: the concepts**
A strong reference keeps an object alive. Weak, soft and phantom references let the garbage collector reclaim the object under different conditions.

**What the interviewer is checking**
Correct semantics and a sober view: use a real cache library for caching.

**How I answer it**
- Context: an in-memory exchange-rate table that is expensive to rebuild.
- `WeakReference`: cleared at the next collection once the object is only weakly reachable. `WeakHashMap` holds keys weakly, useful for metadata attached to objects you do not own, not for a general cache.
- `SoftReference`: cleared only when the JVM is short of memory; historically used for memory-sensitive caches, but behaviour is JVM-dependent and unpredictable.
- `PhantomReference`: cannot get the object; it is enqueued after the object is finalised and reclaimed, for post-mortem cleanup. Prefer `java.lang.ref.Cleaner` for releasing native resources, and avoid `finalize` (deprecated for removal).
- For caches use Caffeine or the Spring Cache abstraction with explicit size limits, time-based expiry and statistics. That gives predictable memory use and metrics.
- Leaks: unbounded maps, static collections and listener registrations are the usual memory leaks, not a missing weak reference.

**Trade-offs and what can go wrong**
Soft-reference caches can cause long garbage-collection pauses under memory pressure and are hard to size. Weak keys disappear unexpectedly.

**Practical check**
Create a weak reference, drop the strong one, call `System.gc()` in a test and observe it cleared (for demonstration only).

**Follow-ups to expect**
- *What is a memory leak in Java?* Objects that remain reachable but are no longer needed.
- *How do you find one?* Heap dump analysis (Eclipse MAT, JFR), compare dominator trees.

**60-second answer**
Weak references are cleared at the next collection, soft ones under memory pressure and phantom ones signal cleanup after reclamation. For production caches I use Caffeine with explicit size and TTL, not reference types.

**Further reading**
- [java.lang.ref](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ref/package-summary.html)

### Q134 [senior] Describe the class loader hierarchy and how it affects application servers and Spring Boot.
qid: jcq-134
tags: j2ee-cqrs, java-core, classloading
objective: concept

**Start here: the concepts**
Class loaders find and define classes at runtime. They form a hierarchy and delegate to their parent first.

**What the interviewer is checking**
The delegation model and the real-world failures it explains.

**How I answer it**
- Context: a `ClassCastException` between two classes with the same name, or two versions of one library on the classpath.
- Hierarchy since Java 9: bootstrap loader (core JDK modules), platform loader (other JDK modules), application (system) loader (classpath); custom loaders sit below.
- Parent-first delegation: a loader asks its parent before loading itself, which protects core classes from being replaced.
- Application servers: servers add a loader for server libraries and one per deployed application (WAR), with web applications often using child-first lookup for their own libraries, so applications are isolated.
- Same class loaded by two loaders is two different types at runtime; that is the `ClassCastException` case.
- Spring Boot's executable JAR uses a launcher with a custom loader to read nested JARs; devtools uses a restart loader for fast reloads.
- Problems: classpath conflicts (two versions of a library), `NoSuchMethodError` from a different version at runtime, leaks when a redeployed application's loader is held by a thread or static (metaspace growth).
- Diagnose with `-verbose:class`, `mvn dependency:tree` and a runtime check of `Class.getProtectionDomain().getCodeSource()`.

**Trade-offs and what can go wrong**
Excluding duplicate transitive dependencies without checking runtime needs can break a feature. Hot redeploys leak metaspace if cleanup is incomplete.

**Practical check**
Print `getClass().getClassLoader()` for a JDK class, a library class and your class.

**Follow-ups to expect**
- *What is metaspace?* Native memory for class metadata, replacing permgen in Java 8.
- *Child-first loading?* Used by web containers and plugin systems to isolate dependency versions.

**60-second answer**
Bootstrap, platform and application loaders delegate parent-first; servers add per-application loaders for isolation. The same class from two loaders is two types, which explains `ClassCastException` and version conflicts. I diagnose with `-verbose:class` and the dependency tree.

**Further reading**
- [ClassLoader API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ClassLoader.html)

### Q135 [architect] What is JPMS, and does it improve security in an application like a payments service?
qid: jcq-135
tags: j2ee-cqrs, java-core, jpms
objective: concept

**Start here: the concepts**
The Java Platform Module System (Java 9) groups packages into modules declared in `module-info.java`, stating what a module `requires` and `exports`.

**What the interviewer is checking**
A realistic view: strong encapsulation of the JDK matters; application-level modules are optional.

**How I answer it**
- Context: Java 17 made JDK internals strongly encapsulated, which affects legacy libraries (Module 01, Q10).
- Declarations: `module com.bank.payment { requires java.sql; exports com.bank.payment.api; }`. Unexported packages are inaccessible even by reflection unless opened (`opens`).
- Benefits: reliable configuration (missing modules fail at startup), strong encapsulation (internal packages truly internal) and smaller runtime images with `jlink`.
- Security angle: a smaller exposed surface and no accidental access to internals help, but modules are not a security boundary against malicious code in the same JVM; the real controls are access management, input validation, dependency hygiene and runtime isolation.
- In practice: most Spring Boot applications run on the classpath, not as named modules; frameworks rely on reflection and need `opens` for it. Teams get module-like discipline with build modules (Maven or Gradle), architecture tests (ArchUnit) and Spring Modulith.
- JDK adoption matters more: use `jdeps` and `jlink` for slim runtimes, and `--add-opens` only as a tracked bridge.

**Trade-offs and what can go wrong**
Libraries not built for modules need automatic-module handling. Splitting an application into modules late is costly.

**Practical check**
Run `jdeps --print-module-deps` on your JAR to see which JDK modules it needs.

**Follow-ups to expect**
- *Does Spring Boot need `module-info`?* No.
- *`opens` versus `exports`?* `exports` allows compile-time access to public types; `opens` allows deep reflection.

**60-second answer**
JPMS gives strong encapsulation and reliable dependencies, and it is why JDK internals are closed in Java 17. For application code most teams use build modules and architecture tests instead, and I do not treat modules as a security boundary.

**Further reading**
- [JEP 261: Module System](https://openjdk.org/jeps/261)
