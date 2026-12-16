# Module 01 — Java 17/21 and J2EE to Jakarta EE

Illustrative interview practice for a Java/J2EE senior role. Payment and banking examples are hypothetical teaching cases, not a description of any employer's system. Every version-sensitive claim names its release; confirm against the [JDK 21 release notes](https://openjdk.org/projects/jdk/21/) before quoting a number you are unsure of.

### Q1 [senior] What changed between Java 8 and Java 17/21 that matters for an enterprise backend?
qid: jcq-001
tags: j2ee-cqrs, java-21, modern-java
objective: concept

**Start here: the concepts**
Java 17 and Java 21 are long-term-support releases. Most enterprise teams jump from Java 8 or 11 straight to 17, then to 21. The language gained cheaper data types, safer branching and lighter threads; the platform gained stronger encapsulation and better garbage collectors.

**What the interviewer is checking**
That you can sort features by what they change in a service (less boilerplate, safer domain code, higher I/O concurrency) and know which ones are final versus preview in each release.

**How I answer it**
- Context: a payments or order service written in Java 8 with Lombok DTOs, `instanceof` chains and a thread-per-request Tomcat.
- Java 17 (final): records (16), sealed classes (17), pattern matching for `instanceof` (16), text blocks (15), switch expressions (14), helpful `NullPointerException` messages (on by default from 15), and `--illegal-access` removed so JDK internals are strongly encapsulated.
- Java 21 (final): virtual threads (JEP 444), sequenced collections, record patterns, pattern matching for `switch`, generational ZGC (opt-in with `-XX:+ZGenerational`).
- Java 21 (still preview): structured concurrency, scoped values, string templates, unnamed patterns. Say "preview" out loud; do not put them in production code without `--enable-preview` and a decision.
- What I do with it: records for commands, queries, events and DTOs; sealed interfaces for closed event hierarchies; virtual threads for blocking I/O services; keep the language level one LTS behind the JVM until libraries catch up.

**Trade-offs and what can go wrong**
New syntax does not fix design. Frameworks must be upgraded together: Spring Boot 3 needs Java 17+, and bytecode-generating libraries that predate the new class-file versions fail at startup.

**Practical check**
Take one Java 8 DTO with Lombok and an `instanceof` chain and rewrite it as a record plus a sealed interface plus a pattern `switch`. Count the lines removed and confirm the tests still pass.

**Follow-ups to expect**
- *Is Java 21 structured concurrency production-ready?* It is a preview API in 21, so it needs `--enable-preview` and may change.
- *Which LTS would you choose today?* The newest LTS your framework and agents support, usually 21 for new services and 17 as the floor for Boot 3.

**60-second answer**
Java 17 gave records, sealed classes, pattern matching for `instanceof`, text blocks and strong encapsulation. Java 21 added final virtual threads, sequenced collections, record patterns and pattern-matching `switch`; structured concurrency and scoped values are still preview. I use records for messages, sealed types for closed event hierarchies and virtual threads for blocking I/O services.

**Further reading**
- [JDK 17 features](https://openjdk.org/projects/jdk/17/)
- [JDK 21 features](https://openjdk.org/projects/jdk/21/)

### Q2 [senior] How do virtual threads work, and when do you use them in a REST or payments service?
qid: jcq-002
tags: j2ee-cqrs, java-21, concurrency
objective: concept

**Start here: the concepts**
A platform thread is a thin wrapper over an operating-system thread, so each costs roughly a megabyte of stack and the OS caps how many you can run. A virtual thread (Java 21, JEP 444) is a Java object scheduled by the JVM onto a small pool of carrier threads. When it blocks on I/O it is unmounted and the carrier runs something else.

**What the interviewer is checking**
That you understand the mechanism (mount/unmount, carrier pool) and the right use case: many concurrent, mostly-waiting tasks, not CPU-bound work.

**How I answer it**
- Context: a Spring MVC service where each request calls a database, an HTTP client and a broker. With 200 Tomcat threads, a slow dependency exhausts the pool and everything queues.
- What I use: `Executors.newVirtualThreadPerTaskExecutor()` or, in Spring Boot 3.2+, `spring.threads.virtual.enabled=true`, which runs Tomcat request handling and `@Async` on virtual threads.
- How it works: the JVM parks the virtual thread's stack on the heap when it blocks, frees the carrier, and resumes it when the I/O completes. Code stays plain blocking code.
- Why I deep dive: the bottleneck moves. The thread pool stops limiting concurrency, so the database connection pool, rate limits and downstream capacity become the real limits and need explicit bounds (semaphores, bulkheads).
- Never pool virtual threads; create one per task and let them end.

**Trade-offs and what can go wrong**
No benefit for CPU-bound work. Unbounded concurrency can overwhelm a connection pool. Pinning (Q3) and `ThreadLocal`-heavy code reduce the gain.

**Practical check**
Run 10,000 tasks that each sleep one second on a fixed pool of 200 platform threads, then on virtual threads; compare wall time. Then call a database with a pool of 10 and watch where tasks wait.

**Follow-ups to expect**
- *Does it replace reactive programming?* For most blocking-style services it removes the need; WebFlux still suits streaming back-pressure.
- *Does it make code faster?* It raises throughput under blocking I/O; single-request latency does not improve.

**60-second answer**
Virtual threads are JVM-scheduled threads that unmount from their carrier when they block, so I can write blocking code and still serve many concurrent requests. I enable them in Spring Boot 3.2+ with one property and then bound the real limits: connection pools and downstream calls. They do not help CPU-bound work.

**Further reading**
- [JEP 444: Virtual Threads](https://openjdk.org/jeps/444)

### Q3 [architect] What is virtual-thread pinning, and how do you find and fix it?
qid: jcq-003
tags: j2ee-cqrs, java-21, concurrency
objective: debugging

**Start here: the concepts**
A virtual thread is pinned when it cannot unmount while blocked, so it holds its carrier thread. In Java 21 this happens when it blocks inside a `synchronized` block or method, or while a native frame is on the stack.

**What the interviewer is checking**
That you know the cause, can diagnose it in production, and know the mitigation and the later JDK change.

**How I answer it**
- Context: after enabling virtual threads, throughput stays flat and a few carrier threads show as busy while requests wait.
- Diagnose: start with `-Djdk.tracePinnedThreads=full` for a stack trace on each pinning event, or record the `jdk.VirtualThreadPinned` JFR event and look at where it fires.
- Fix: replace `synchronized` around blocking calls with `ReentrantLock`; keep critical sections short; upgrade or replace libraries (older JDBC drivers) that block inside `synchronized`.
- Context for later releases: JDK 24 (JEP 491) removes most `synchronized` pinning, but native frames still pin.
- Mitigation if you cannot change code: raise the carrier pool ceiling with `-Djdk.virtualThreadScheduler.maxPoolSize`, as a stopgap.

**Trade-offs and what can go wrong**
`ReentrantLock` needs a `finally` unlock. Short `synchronized` blocks that do not block are harmless; only blocking while holding the monitor hurts.

**Practical check**
Write a test with 1,000 virtual threads that call `Thread.sleep` inside `synchronized`, run with the trace flag, and confirm it reports pinning; then switch to `ReentrantLock` and confirm it disappears.

**Follow-ups to expect**
- *Is `synchronized` now banned?* No, only blocking inside it.
- *How do I monitor it in production?* Alert on the JFR pinned event count and watch carrier-thread saturation.

**60-second answer**
Pinning means a blocked virtual thread cannot release its carrier, usually because it is inside `synchronized` or native code in Java 21. I find it with the pinned-thread trace flag or the JFR event, then use `ReentrantLock` or upgrade the library. JDK 24 removes most monitor pinning.

**Further reading**
- [JEP 444 — pinning](https://openjdk.org/jeps/444#Pinning)

### Q4 [senior] What are structured concurrency and ScopedValue, and are they ready to use?
qid: jcq-004
tags: j2ee-cqrs, java-21, concurrency
objective: concept

**Start here: the concepts**
Structured concurrency treats a group of subtasks as one unit of work: the parent waits for all of them, and if one fails the others are cancelled. `ScopedValue` shares immutable data down a call tree without the leak risk of `ThreadLocal`.

**What the interviewer is checking**
Whether you know both are preview in Java 21 and can explain the problem they solve versus `CompletableFuture`.

**How I answer it**
- Context: a dashboard endpoint that needs balance, recent transactions and a credit limit from three services in parallel.
- What I use: `StructuredTaskScope.ShutdownOnFailure` with `fork()` for each call, then `join().throwIfFailed()`, then read the results. If one call fails, the sibling calls are cancelled and no thread is left running.
- Why it beats raw `CompletableFuture.allOf`: lifetimes are bound to a block, so a failed subtask cannot leak background work, and stack traces show the parent-child relationship.
- `ScopedValue` carries a trace id or tenant for the duration of a request and is inherited by forked subtasks; it is immutable and cheap, which matters when there are millions of virtual threads.
- Status: preview in 21 (`--enable-preview`); API shapes changed in later previews. I prototype with it but keep production on `CompletableFuture` or plain executors until it is final.

**Trade-offs and what can go wrong**
Preview APIs can change or be removed between releases. Compiled classes that use preview features run only on the matching JDK.

**Practical check**
Fork three tasks where one throws after 100 ms and the others sleep 5 s; verify the others are interrupted and the scope exits quickly.

**Follow-ups to expect**
- *Why not `ThreadLocal`?* It is mutable and per-thread, so it is copied or leaked across huge numbers of virtual threads.
- *What replaces `invokeAll`?* A scope with `ShutdownOnSuccess` for "first result wins".

**60-second answer**
Structured concurrency makes a set of parallel subtasks one unit: wait for all, cancel the rest on failure. `ScopedValue` is the immutable, cheap replacement for `ThreadLocal`. Both are preview in Java 21, so I use them for prototypes, not for production code.

**Further reading**
- [JEP 453: Structured Concurrency (Preview)](https://openjdk.org/jeps/453)

### Q5 [mid] How do records change DTO, command and event design, and where must you not use them?
qid: jcq-005
tags: j2ee-cqrs, java-17, records
objective: concept

**Start here: the concepts**
A record is a transparent, shallowly immutable data carrier. The compiler generates the canonical constructor, accessors, `equals`, `hashCode` and `toString`.

**What the interviewer is checking**
That you use records where identity does not matter, can validate in a compact constructor, and know why they do not fit JPA entities.

**How I answer it**
- Context: command, query and event objects in a CQRS service, plus REST request and response bodies.
- What I use: `public record TransferFunds(String from, String to, BigDecimal amount, String idempotencyKey) {}`, with a compact constructor that rejects non-positive amounts and null keys.
- How it works: fields are `final`, so messages are safe to share across threads and to put on a queue. Jackson 2.12+ serialises and deserialises records without annotations.
- Where not: JPA entities need a no-argument constructor, mutable state and proxy subclassing, so records do not fit. Use records for projections (`select new ...` or interface/record projections) instead.
- Caveat: a record holding a mutable `List` is only shallowly immutable; copy defensively with `List.copyOf`.

**Trade-offs and what can go wrong**
Adding a component to a record changes its canonical constructor, which breaks callers and serialised formats. For events, version them (Module 06).

**Practical check**
Create a record with a compact constructor validation, serialise it with Jackson, deserialise a payload with a missing field, and decide whether that should fail.

**Follow-ups to expect**
- *Can a record implement an interface?* Yes; it cannot extend a class.
- *Records versus Lombok `@Value`?* Records are language-level and standard; Lombok adds annotation processing.

**60-second answer**
Records give immutable, value-based data carriers with no boilerplate, which suits commands, events and DTOs. Validate in a compact constructor, copy collections defensively, and keep them out of JPA entities.

**Further reading**
- [JEP 395: Records](https://openjdk.org/jeps/395)

### Q6 [senior] How do sealed types and pattern-matching switch give you exhaustive event handling?
qid: jcq-006
tags: j2ee-cqrs, java-21, pattern-matching
objective: concept

**Start here: the concepts**
A sealed interface lists exactly which types may implement it. When you `switch` over a sealed type, the compiler knows every case and rejects the code if one is missing.

**What the interviewer is checking**
That you connect the feature to a real defect class: a new event type added and silently ignored.

**How I answer it**
- Context: a projection or router that handles `PaymentEvent` values: credit, debit, refund, chargeback.
- What I use: `sealed interface PaymentEvent permits Credit, Debit, Refund, Chargeback {}` with each as a record, and `switch (event) { case Credit c -> ...; case Debit d -> ...; case Refund r when r.amount().signum() > 0 -> ...; case Chargeback x -> ... }`.
- How it works: no `default` is needed. Add a fifth event and every switch that lacks it stops compiling. Guards (`when`) add conditions; `case null` handles null explicitly.
- Why it matters: in a handler chain, a missed event type means funds not posted. Compile-time exhaustiveness is cheaper than a production incident.
- Record patterns (Java 21) deconstruct in place: `case Debit(String acct, BigDecimal amt) -> ...`.

**Trade-offs and what can go wrong**
Sealed hierarchies must live in the same module or package. A `default` branch defeats exhaustiveness; avoid it on sealed types. Events crossing services are serialised, so the sealed type is an in-process guarantee only.

**Practical check**
Add a new permitted record and confirm every `switch` without it fails to compile.

**Follow-ups to expect**
- *Sealed versus enum?* Enums carry no per-case data; sealed records do.
- *Visitor pattern?* Pattern switch replaces most visitors.

**60-second answer**
Sealed interfaces close a hierarchy, and a pattern `switch` over them is checked for exhaustiveness at compile time, so adding an event type forces me to handle it everywhere. Record patterns deconstruct the data in the same line.

**Further reading**
- [JEP 441: Pattern Matching for switch](https://openjdk.org/jeps/441)

### Q7 [senior] Which garbage collector would you choose for a latency-sensitive service in Java 17/21, and how do you tune it?
qid: jcq-007
tags: j2ee-cqrs, jvm, performance
objective: comparison

**Start here: the concepts**
G1 is the default collector since Java 9: region-based, pause target around 200 ms by default. ZGC and Shenandoah do most work concurrently and keep pauses very short. Java 21 adds generational ZGC.

**What the interviewer is checking**
That you start from evidence (GC logs, allocation rate) rather than a flag list, and know the trade-off between pause time and throughput.

**How I answer it**
- Context: an API with a p99 latency objective that shows periodic spikes lining up with GC pauses.
- Evidence first: enable `-Xlog:gc*` or JFR, look at pause time, allocation rate, promotion and heap occupancy after collection. Spikes without pauses are not a GC problem.
- G1: keep as the default; set `-XX:MaxGCPauseMillis` to a realistic target; set `-Xms` equal to `-Xmx` in containers; use `-XX:MaxRAMPercentage` rather than fixed heap in Kubernetes.
- ZGC: for very large heaps or strict tail latency, `-XX:+UseZGC -XX:+ZGenerational` on Java 21 reduces overhead because most objects die young. Expect higher CPU and memory use than G1.
- Fix allocation first: avoid per-request large objects, boxing in hot paths, unbounded caches.

**Trade-offs and what can go wrong**
Lower pause targets cost throughput. Container memory limits that ignore off-heap and metaspace cause OOM kills even when the heap looks fine.

**Practical check**
Replay a load test with G1 and with generational ZGC, compare p99, CPU and RSS, and keep the GC logs.

**Follow-ups to expect**
- *Why set min and max heap equal?* It avoids resize pauses and makes memory use predictable.
- *Shenandoah versus ZGC?* Both are low-pause; availability depends on the JDK vendor build.

**60-second answer**
I measure first: GC logs and allocation rate. G1 is the default and fine for most services; for strict tail latency or large heaps I try generational ZGC on Java 21 and compare p99, CPU and memory under the same load. I fix allocation hot spots before touching flags.

**Further reading**
- [JEP 439: Generational ZGC](https://openjdk.org/jeps/439)

### Q8 [senior] Why never use `double` for money, and how do you model amounts correctly?
qid: jcq-008
tags: j2ee-cqrs, java-core, payments
objective: concept

**Start here: the concepts**
Binary floating point cannot represent most decimal fractions exactly, so `0.1 + 0.2` is not `0.3`. Money needs exact decimal arithmetic with an explicit rounding rule.

**What the interviewer is checking**
That you know the failure, the standard fix and its own traps (`new BigDecimal(double)`, `equals` versus `compareTo`).

**How I answer it**
- Context: interest, fees, tax and balance aggregation where a one-cent drift becomes a reconciliation break.
- What I use: `BigDecimal` built from strings or `valueOf`, never `new BigDecimal(0.1)`; an explicit scale and `RoundingMode`; `compareTo` for comparison because `equals` also compares scale (`2.0` is not equal to `2.00`).
- Alternative: store amounts as `long` minor units (cents) and convert at the edges; this is fast and avoids scale bugs but needs care for currencies with different minor-unit exponents (JPY has 0, KWD has 3).
- Always store the currency with the amount; model `Money(amount, currency)` as a record and refuse arithmetic across currencies.
- Persist as `DECIMAL(19,4)` or integer minor units, never as a float column.

**Trade-offs and what can go wrong**
`BigDecimal` division without a scale throws for non-terminating results. Rounding policy differs by product and regulation; ask which rule applies instead of assuming `HALF_UP`.

**Practical check**
Sum 0.1 ten times as `double` and as `BigDecimal`, then compare `new BigDecimal("2.0").equals(new BigDecimal("2.00"))` with `compareTo`.

**Follow-ups to expect**
- *Where does rounding happen in an invoice?* Per line or on the total depends on the rule; state it and test it.
- *JSR-354?* A money API; many teams write a small `Money` record instead.

**60-second answer**
`double` cannot represent decimal fractions exactly, so money uses `BigDecimal` from strings with an explicit scale and rounding mode, compared with `compareTo`. Alternatively store minor units as `long`. Always carry the currency.

**Further reading**
- [BigDecimal API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html)

### Q9 [senior] What is the difference between `javax.*` and `jakarta.*`, and what breaks when you move from J2EE to Spring Boot 3?
qid: jcq-009
tags: j2ee-cqrs, jakarta-ee, migration
objective: concept

**Start here: the concepts**
Java EE (originally J2EE) moved from Oracle to the Eclipse Foundation and was renamed Jakarta EE. From Jakarta EE 9 the package names changed from `javax.*` to `jakarta.*`. Spring Framework 6 and Spring Boot 3 target Jakarta EE 9+ (Boot 3.x uses Jakarta EE 10), so they use `jakarta.*`.

**What the interviewer is checking**
That you treat it as a namespace-and-dependency migration with a concrete tool path, not as a rename.

**How I answer it**
- Context: a legacy application on Spring Boot 2.7 or a Java EE server, with `javax.persistence`, `javax.servlet`, `javax.validation` and `javax.xml.bind` imports.
- What changes: imports, third-party libraries that still ship `javax` classes, servlet container version (Tomcat 10.1+), Hibernate 6, and any XML configuration naming `javax` classes.
- Path: upgrade to the latest 2.7.x first, fix deprecations, then use OpenRewrite recipes (`UpgradeSpringBoot_3_x`, `JavaxMigrationToJakarta`) to rewrite imports, then fix what remains by hand.
- Libraries without a Jakarta release block you; the Eclipse Transformer can rewrite binaries as a bridge, not a destination.
- JAXB and JAX-WS are no longer in the JDK (removed in Java 11), so they must be added as `jakarta.xml.bind` and a JAX-WS implementation. Relevant for SOAP work (Module 04).

**Trade-offs and what can go wrong**
`javax.*` that remain part of the JDK (`javax.sql`, `javax.crypto`, `javax.net`) must not be renamed. A partial rename gives `ClassNotFoundException` or duplicate-bean errors at startup.

**Practical check**
Run an OpenRewrite dry-run on a sample project and read the diff before applying it; then run the full test suite and a startup smoke test.

**Follow-ups to expect**
- *Can Boot 3 run on Java 11?* No; it requires Java 17+.
- *Is Jakarta EE a competitor to Spring?* They overlap (CDI, JPA, JAX-RS); Spring uses many Jakarta specifications underneath.

**60-second answer**
After Jakarta EE 9 the packages moved from `javax` to `jakarta`, and Spring Boot 3 needs the new names plus Java 17. I upgrade to the last Boot 2.7, run OpenRewrite for the imports, replace blocking libraries, and keep JDK packages like `javax.sql` untouched.

**Further reading**
- [Spring Boot 3.0 migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.0-Migration-Guide)

### Q10 [architect] How do you migrate a legacy Java 8 / J2EE application to Java 17 or 21 safely?
qid: jcq-010
tags: j2ee-cqrs, migration, jvm
objective: design

**Start here: the concepts**
The JDK itself is highly backward compatible; the breakage comes from removed modules, strong encapsulation and old libraries that reach into JDK internals.

**What the interviewer is checking**
That you propose an incremental, measurable plan with a rollback path, not a big-bang upgrade.

**How I answer it**
- Context: a Java 8 application on a J2EE server with Hibernate 5, JAXB, a custom serialiser and Lombok.
- Step 1: inventory. `jdeps --jdk-internals` lists internal API use; dependency reports list library versions; static analysis flags removed APIs.
- Step 2: run the existing tests on Java 11 first (modules removed: JAXB, JAX-WS, CORBA, Java EE modules), add the removed libraries as explicit dependencies.
- Step 3: move to 17: remove `--illegal-access` assumptions; replace `sun.misc.Unsafe` use; upgrade Lombok, Mockito, ByteBuddy, CGLIB, Hibernate and Jackson to versions that read the new class-file format.
- Step 4: use `--add-opens` only as a documented bridge with a ticket to remove it.
- Step 5: build and run in CI on both JDKs for a while; canary in production behind a flag or one instance; compare GC logs, startup time and error rates; keep a rollback image.
- Step 6: modernise language use gradually, never in the same change as the version bump.

**Trade-offs and what can go wrong**
Combining the JDK upgrade with the Jakarta and Boot upgrades makes failures hard to attribute. Sequence them as separate releases when you can.

**Practical check**
Run `jdeps --jdk-internals` on the application JAR and classify each hit as fix, upgrade or add-opens.

**Follow-ups to expect**
- *How do you prove nothing regressed?* Same test suite, same load test, compared GC and latency, and a canary.
- *What about the application server?* Check its certified JDK versions before anything else.

**60-second answer**
I inventory internal API use with `jdeps`, add back the removed Java EE modules as dependencies, upgrade the libraries that read class files or reflect into the JDK, use `--add-opens` only as a tracked bridge, and roll out with a canary and a rollback image. JDK, framework and language modernisation are separate releases.

**Further reading**
- [Oracle JDK migration guide](https://docs.oracle.com/en/java/javase/21/migrate/getting-started.html)

### Q11 [architect] Explain the Java Memory Model and how it applies to a shared balance or counter.
qid: jcq-011
tags: j2ee-cqrs, concurrency, jmm
objective: concept

**Start here: the concepts**
The Java Memory Model defines when a write by one thread is guaranteed visible to another and what reordering is allowed. The guarantee is called happens-before.

**What the interviewer is checking**
That you separate visibility, atomicity and ordering, and choose the right tool for each.

**How I answer it**
- Context: an in-memory limit counter or a cached balance read by many threads.
- Rules that create happens-before: a `volatile` write before a later read of the same variable; unlocking a monitor before a later lock of it; `Thread.start` and `join`; final-field safe publication.
- `volatile` gives visibility and ordering but not atomicity: `count++` is read-modify-write and can lose updates.
- Use `AtomicLong` or `LongAdder` for counters, `synchronized` or `ReentrantLock` for compound invariants, and `StampedLock` optimistic reads when reads dominate and writes are rare.
- In a distributed system the JVM memory model stops at the process boundary; for a shared balance across instances you need database locking (`SELECT ... FOR UPDATE`) or optimistic versioning, not Java locks.

**Trade-offs and what can go wrong**
Double-checked locking without `volatile` is broken. Locks held across I/O cause contention; that is also the pinning trap from Q3.

**Practical check**
Run 8 threads incrementing a `volatile int` one million times each and compare the result with `AtomicInteger` and `LongAdder`.

**Follow-ups to expect**
- *Why is `LongAdder` faster?* It spreads updates across cells, trading exact intermediate reads for less contention.
- *Is `ConcurrentHashMap.get` then `put` atomic?* No; use `compute` or `merge`.

**60-second answer**
Happens-before defines visibility. `volatile` gives visibility but not atomicity, so counters use atomics or adders, and invariants use locks. Across several service instances Java locks do not help; use database row locks or optimistic versioning.

**Further reading**
- [JLS chapter 17: threads and locks](https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html)

### Q12 [senior] How do J2EE / Jakarta EE and Spring compare: EJB, CDI, JAX-RS, JPA?
qid: jcq-012
tags: j2ee-cqrs, jakarta-ee, spring
objective: comparison

**Start here: the concepts**
J2EE was a set of specifications run by an application server (EJB, servlets, JMS, JPA). Spring grew as a lighter container that reuses many of those specs. Jakarta EE is the current name of the specification set; Spring Boot embeds the server instead of deploying into one.

**What the interviewer is checking**
That you know the vocabulary mapping and can say which one you would pick and why, since the role says "Java/J2EE" but the stack is Spring Boot.

**How I answer it**
- Context: a team maintaining EJB session beans and WAR deployments while new services are Spring Boot.
- Mapping: stateless EJB or CDI bean to Spring `@Service`; `@Inject` to `@Autowired` (Spring also supports `@Inject`); container-managed transactions (`@TransactionAttribute`) to `@Transactional`; JAX-RS (`@Path`, `@GET`) to Spring MVC (`@RequestMapping`, `@GetMapping`); JMS to Spring JMS or Spring Kafka/AMQP; JPA is shared: Hibernate underneath in both.
- Deployment: WAR on WildFly/WebLogic/Tomcat versus an executable JAR with embedded Tomcat in a container image. The second suits Kubernetes and CI/CD.
- Why Spring Boot won: starters, auto-configuration, Actuator and a faster feedback loop; Jakarta EE has also modernised with MicroProfile and Quarkus.
- Interview stance: I know both vocabularies and would migrate EJB to Spring beans one module at a time behind the same interfaces.

**Trade-offs and what can go wrong**
Mixed EJB and Spring transaction managers in one call path need care: two transaction managers do not share a transaction unless JTA is configured.

**Practical check**
Pick one EJB with a `@TransactionAttribute(REQUIRES_NEW)` method and write its Spring equivalent, then check propagation with a test.

**Follow-ups to expect**
- *What did EJB give that Spring does not?* Server-managed pooling and remote calls; most teams no longer need them.
- *Is Jakarta EE dead?* No; it is the specification layer that Spring and Quarkus build on.

**60-second answer**
Spring beans replace EJB and CDI beans, `@Transactional` replaces container-managed transactions, Spring MVC or JAX-RS exposes REST, and JPA is the shared persistence API. Boot packages everything as an executable JAR, which fits containers better than WAR deployments.

**Further reading**
- [Jakarta EE specifications](https://jakarta.ee/specifications/)
