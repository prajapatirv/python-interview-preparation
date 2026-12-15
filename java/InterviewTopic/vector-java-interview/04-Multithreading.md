# Module 04 — Multithreading and concurrency (P0)

Hypothetical interview exercises. Java 8 baseline; virtual threads are final in Java 21. Documentation: [java.util.concurrent](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html) · [JLS chapter 17 (memory model)](https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html).

### Q79 [senior] Describe the thread lifecycle and what `start()` versus `run()` really does.
qid: vector-java-079
tags: vector, concurrency
objective: concept

**Start here: the concepts**
A `Thread` moves through NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING and TERMINATED. `start()` asks the JVM to create an OS (or virtual) thread that then calls `run()`.

**What the interviewer is checking**
Correct states, and the classic mistake of calling `run()` directly.

**How I answer it**
- NEW: constructed, not started. RUNNABLE: eligible to run (running or ready). BLOCKED: waiting to enter a `synchronized` monitor.
- WAITING: `Object.wait()`, `join()`, `LockSupport.park()` with no timeout. TIMED_WAITING: `sleep`, `wait(ms)`, `join(ms)`. TERMINATED: `run()` finished or threw.
- `start()` may be called once; a second call throws `IllegalThreadStateException`.
- Calling `run()` just executes the method on the current thread, with no new thread.
- Uncaught exceptions end only that thread; set an `UncaughtExceptionHandler` or let an executor capture them in a Future.
- Prefer `Runnable` or `Callable` submitted to an executor over extending `Thread`.

**Trade-offs and what can go wrong**
Creating raw threads per task is expensive and unbounded. Daemon threads are killed when the last non-daemon thread exits, so they must not do work that needs completion.

**Practical check**
Print `Thread.currentThread().getName()` inside `run()` when called via `start()` versus `run()`. Use `thread.getState()` before start, while sleeping and after join.

**Follow-ups to expect**
- *Runnable versus Callable?* Callable returns a value and may throw a checked exception.
- *How do you stop a thread?* Cooperative interruption: `interrupt()` and checking `isInterrupted()` or handling `InterruptedException`.

**60-second answer**
Six states from NEW to TERMINATED. start() creates a new thread of execution once; run() is an ordinary method call. I use executors and handle interruption cooperatively.

**Further reading**
- [Thread.State](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Thread.State.html)

### Q80 [senior] Explain the Java Memory Model, happens-before and why unsynchronised code can see stale values.
qid: vector-java-080
tags: vector, concurrency
objective: concept

**Start here: the concepts**
The JMM defines when a write by one thread is guaranteed visible to a read in another. Without a happens-before relationship, the compiler, CPU and caches may reorder or delay writes.

**What the interviewer is checking**
Reasoning from guarantees, not "volatile reads from main memory".

**How I answer it**
- Happens-before edges: program order within a thread; unlock then later lock of the same monitor; volatile write then later volatile read of the same variable; `Thread.start()` before actions in the new thread; thread termination before `join()` returns; final-field freeze at construction end; `ExecutorService.submit` before the task runs; `Future.get` after the task.
- A data race (conflicting access with no happens-before) allows stale values, torn reads of non-volatile `long`/`double` on some JVMs, and surprising reordering.
- `synchronized` provides mutual exclusion and visibility; `volatile` provides visibility and ordering, not atomicity of compound actions.
- Safe publication options: static initialiser, `volatile` field, `final` field, lock-protected access, concurrent collection.
- The JMM is a specification, not a model of hardware caches; do not explain it only as "thread-local caches".

**Trade-offs and what can go wrong**
Bugs that hide on x86 can appear on ARM, or only under JIT optimisation. Tests cannot prove the absence of races; reasoning and tools (jcstress) matter.

**Practical check**
Write a loop `while (!stop) {}` with a non-volatile flag set by another thread; it may never exit after JIT. Mark it volatile and it exits.

**Follow-ups to expect**
- *Is `volatile long` atomic?* Reads and writes of volatile long and double are atomic; `x++` is not.
- *Does `final` give visibility?* Yes for final fields once the constructor completes, provided `this` does not escape.

**60-second answer**
Visibility and ordering are guaranteed only across happens-before edges: locks, volatiles, start/join, executors and safe publication. Without one, stale or reordered reads are legal.

**Further reading**
- [JLS 17.4 — memory model](https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html#jls-17.4)

### Q81 [senior] `synchronized` versus `volatile` versus atomics versus `ReentrantLock`: choose for four scenarios.
qid: vector-java-081
tags: vector, concurrency
objective: comparison

**Start here: the concepts**
Four tools with different guarantees: mutual exclusion plus visibility, visibility only, lock-free single-variable atomic updates and an explicit lock with extra features.

**What the interviewer is checking**
Choosing by invariant, not by habit. Compare with the rapid revision answer (Q5).

**How I answer it**
- Shutdown flag written by one thread and read by others: `volatile boolean`.
- Counter incremented by many threads: `AtomicLong` (CAS) or `LongAdder` for heavy contention; `volatile` alone loses updates.
- Invariant over several fields (balance and history list): `synchronized` or a lock around all of them, because atomics protect one variable.
- Need `tryLock` with timeout, interruptible waiting, fairness or multiple `Condition`s: `ReentrantLock`, always `lock()` then `try/finally unlock()`.
- Read-mostly structure: `ReentrantReadWriteLock` or `StampedLock` (optimistic reads), after measuring.
- `synchronized` is reentrant, simple and automatically released; modern JVMs optimise uncontended locks well, so do not avoid it for speed alone.

**Trade-offs and what can go wrong**
Locking different objects for the same invariant is no protection. Holding a lock while calling out (network, unknown callbacks) invites deadlock. CAS loops can livelock under heavy contention.

**Practical check**
Run 8 threads × 100,000 increments on a plain int, volatile int, `AtomicInteger`, `LongAdder` and a synchronized block; compare totals and elapsed time.

**Follow-ups to expect**
- *`synchronized` on a `String` literal or `Integer`?* Dangerous: shared pooled or cached objects can be locked by unrelated code.
- *Is `AtomicInteger.get()` then `set()` atomic?* No; use `incrementAndGet` or `compareAndSet`.

**60-second answer**
Volatile for a one-writer flag, atomics for single-variable counters, synchronized or locks for multi-field invariants, ReentrantLock when I need timeouts, interruption or conditions. I always match the tool to the invariant.

**Further reading**
- [Atomic package summary](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/atomic/package-summary.html)

### Q82 [senior] Design a deadlock, detect it in production, and fix it.
qid: vector-java-082
tags: vector, concurrency, debugging
objective: debugging

**Start here: the concepts**
Deadlock needs four conditions: mutual exclusion, hold and wait, no pre-emption and a circular wait. Remove one and it cannot happen.

**What the interviewer is checking**
A debugging workflow with real tools, and a lock-ordering fix.

**How I answer it**
- Classic: thread A locks account 1 then 2 while thread B locks account 2 then 1 for opposite transfers.
- Symptoms: requests hang, thread pool saturates, CPU low, no errors in logs.
- Evidence: `jstack <pid>` or `jcmd <pid> Thread.print` shows "Found one Java-level deadlock" with the lock cycle; `ThreadMXBean.findDeadlockedThreads()` can alarm in-process; take several dumps a few seconds apart to see threads not moving.
- Fix: acquire locks in one global order (for example by account ID), or use `tryLock` with timeout and back-off, or avoid holding two locks by redesigning.
- Prevention: keep critical sections small, never call alien code while holding a lock, document lock order, add a deadlock watchdog metric.
- Database deadlocks behave similarly; see Module 14.

**Trade-offs and what can go wrong**
`tryLock` with retry can livelock if both sides retry in sync; add randomised back-off. Lock ordering by `System.identityHashCode` can collide; use a stable ID with a tie-break lock.

**Practical check**
Write the opposite-order transfer, run, capture `jstack` and read the cycle. Add ordered locking and rerun 1,000 transfers across two threads.

**Follow-ups to expect**
- *Livelock versus starvation?* Livelock keeps changing state without progress; starvation means a thread never gets the resource.
- *Can virtual threads deadlock?* Yes, same logic; pinned threads add their own hazards.

**60-second answer**
Opposite lock order creates a cycle. I confirm with thread dumps showing the cycle, fix with a global lock order or tryLock with back-off, and prevent it by shrinking critical sections and never calling foreign code under a lock.

**Further reading**
- [jcmd tool](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jcmd.html)

### Q83 [senior] Size a ThreadPoolExecutor for a CPU-bound task and an I/O-bound task, and explain queue and rejection policy.
qid: vector-java-083
tags: vector, concurrency, performance
objective: design

**Start here: the concepts**
A `ThreadPoolExecutor` has core size, maximum size, a work queue, a keep-alive time and a rejection handler. Its growth order often surprises people.

**What the interviewer is checking**
Quantified reasoning and knowledge of the internal order (core, queue, then max).

**How I answer it**
- Growth order: fewer than core threads, start a thread; otherwise enqueue; only if the queue is full, add threads up to max; if both are full, reject.
- CPU-bound: about the number of cores (N or N+1); more threads add context switching.
- I/O-bound: threads ≈ cores × (1 + wait time / compute time), then bound by the downstream resource (for example 12 database connections cap useful concurrency near 12 regardless of 80 threads).
- Queue choice: bounded `ArrayBlockingQueue` for back-pressure; `SynchronousQueue` (as in `newCachedThreadPool`) grows threads aggressively; unbounded `LinkedBlockingQueue` (as in `newFixedThreadPool`) never grows past core and can exhaust memory.
- Rejection policies: Abort (throws `RejectedExecutionException`), CallerRuns (back-pressure on the submitter), Discard, DiscardOldest, or a custom handler that records a metric.
- Name threads with a `ThreadFactory`, expose pool metrics (active, queue size, completed, rejected).

**Trade-offs and what can go wrong**
CallerRuns on a web thread slows request handling but protects the system. One shared pool for unrelated work lets a slow task starve fast ones; use bulkheads (separate pools).

**Practical check**
Create a pool with core 2, max 4, queue 2 and submit 8 slow tasks; log which are rejected and the thread names, confirming the growth order.

**Follow-ups to expect**
- *Why avoid `Executors.newFixedThreadPool` in production?* The unbounded queue hides overload.
- *Little's Law?* concurrency ≈ arrival rate × latency; it gives a starting estimate.

**60-second answer**
Pool grows core, then queue, then max, then rejects. CPU work gets about one thread per core; I/O work gets cores times one plus wait over compute, capped by the downstream limit. I use bounded queues, a deliberate rejection policy and metrics.

**Further reading**
- [ThreadPoolExecutor](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)

### Q84 [senior] CompletableFuture: chain three remote calls, run two in parallel, and handle failure and timeout.
qid: vector-java-084
tags: vector, concurrency, coding
objective: coding

**Start here: the concepts**
`CompletableFuture` composes asynchronous steps. `thenApply` transforms, `thenCompose` flattens dependent calls, `thenCombine` joins independent results.

**What the interviewer is checking**
Correct combinators, explicit executors and error handling.

**How I answer it**
- Independent calls: start `profile = supplyAsync(getProfile, ioPool)` and `courses = supplyAsync(getCourses, ioPool)`, then `profile.thenCombine(courses, Dashboard::new)`.
- Dependent call: `thenCompose(p -> supplyAsync(() -> getManager(p), ioPool))`.
- Errors: `exceptionally(ex -> fallback)` recovers; `handle((v, ex) -> ...)` sees both; `whenComplete` observes without changing. Exceptions arrive wrapped in `CompletionException`.
- Timeouts (Java 9+): `orTimeout(2, SECONDS)` or `completeOnTimeout(default, 2, SECONDS)`.
- Pass your own executor; the default `ForkJoinPool.commonPool` is for short CPU tasks, and blocking I/O there starves other work.
- `allOf(...)` waits for many; collect results after it completes.
- Avoid `join()` inside another async stage on the same small pool, which can deadlock.

**Trade-offs and what can go wrong**
Cancelling a CompletableFuture does not interrupt the underlying task. Thread-local context (MDC, security) is not propagated automatically. Swallowed exceptions occur when nobody calls `join` or handles the failure.

**Practical check**
Simulate one failing call. Assert the fallback path with `handle` and that the other branch still completes. Use a fake clock or short delay for the timeout test.

**Follow-ups to expect**
- *`thenApply` versus `thenApplyAsync`?* The async variant runs the step on an executor rather than the completing thread.
- *Why not `get()`?* It throws checked exceptions and blocks; the semantics are the same as join otherwise.

**60-second answer**
supplyAsync on my own executor, thenCombine for independent results, thenCompose for dependent ones, handle or exceptionally for failure, orTimeout for deadlines. I never block the common pool and I propagate context explicitly.

**Further reading**
- [CompletableFuture](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html)

### Q85 [senior] What is a race condition versus a data race, with a check-then-act example and a fix?
qid: vector-java-085
tags: vector, concurrency, debugging
objective: debugging

**Start here: the concepts**
A data race is unsynchronised conflicting access to a variable. A race condition is any outcome that depends on timing. You can have one without the other.

**What the interviewer is checking**
Precise vocabulary and the check-then-act pattern.

**How I answer it**
- Example: `if (seats > 0) { seats--; confirm(); }` with a synchronised getter and setter is data-race free but still oversells because another thread can run between check and act.
- Fix inside the JVM: make the whole check and decrement one atomic section (`synchronized`, a lock, or `AtomicInteger.updateAndGet` with a guard).
- Across processes or instances the JVM lock is useless; use a conditional update in the database (`UPDATE ... SET seats = seats - 1 WHERE id = ? AND seats > 0`) and check the affected row count, or optimistic locking with `@Version`.
- Idempotency keys stop duplicate processing from retries.
- Tests: use a barrier to start many threads together, and assert the invariant (no negative seats) over many iterations; failures prove a bug, passes do not prove correctness.

**Trade-offs and what can go wrong**
Locks around remote calls lengthen contention. The database approach scales across instances but needs correct isolation and retry handling.

**Practical check**
Run 200 threads against 100 seats with a naive implementation and observe more than 100 confirmations, then fix with a conditional update.

**Follow-ups to expect**
- *Is `ConcurrentHashMap` enough?* Not for compound invariants.
- *Optimistic or pessimistic here?* Optimistic for rare conflict, pessimistic or a conditional update for hot rows.

**60-second answer**
Check-then-act breaks even with synchronised accessors. I make the compound action atomic in one place, and across instances I rely on a conditional database update or a version check rather than a JVM lock.

**Further reading**
- [Intrinsic locks and synchronization](https://docs.oracle.com/javase/tutorial/essential/concurrency/locksync.html)

### Q86 [senior] CountDownLatch, CyclicBarrier, Semaphore, Phaser: when would you use each?
qid: vector-java-086
tags: vector, concurrency
objective: comparison

**Start here: the concepts**
These are coordination primitives. A latch is one-shot, a barrier is reusable for a group, a semaphore limits concurrent access and a phaser handles dynamic multi-phase parties.

**What the interviewer is checking**
Concrete use cases, and not confusing latch with barrier.

**How I answer it**
- `CountDownLatch(n)`: wait until n events happen once (all services started; start gate to release test threads together). It cannot be reset.
- `CyclicBarrier(n)`: n threads wait for each other at a point, then proceed together, repeatedly; optional barrier action.
- `Semaphore(permits)`: limit concurrent use of a resource, such as 10 concurrent calls to a partner API; `tryAcquire` with timeout for non-blocking behaviour.
- `Phaser`: like a barrier with dynamic registration and phases.
- `Exchanger` and `BlockingQueue` handle hand-offs.
- Always release in `finally` for semaphores and count down in `finally` for latches, otherwise a failure leaves waiters blocked forever.

**Trade-offs and what can go wrong**
A broken barrier (one thread interrupted or timing out) throws `BrokenBarrierException` in all waiters. A semaphore does not enforce thread ownership, so a double release increases permits.

**Practical check**
Use a start-gate latch and a done latch to run 20 workers together and wait for completion in a test, with `await(timeout)` so a bug fails instead of hanging.

**Follow-ups to expect**
- *Semaphore versus thread pool for limiting concurrency?* A semaphore limits calls to one dependency from many pools; a pool limits total threads.
- *Can a latch count be increased?* No.

**60-second answer**
Latch for one-time waiting, barrier for repeated group rendezvous, semaphore to cap concurrency on a resource, phaser for dynamic phases. I always release in finally and wait with timeouts.

**Further reading**
- [Semaphore](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/Semaphore.html)

### Q87 [senior] ThreadLocal: what is it for, and how does it leak in a thread pool?
qid: vector-java-087
tags: vector, concurrency, debugging
objective: debugging

**Start here: the concepts**
`ThreadLocal` gives each thread its own value, stored in a map owned by the thread. In a pool, threads outlive requests, so values can too.

**What the interviewer is checking**
Leak and context-bleed awareness, relevant to security context and logging.

**How I answer it**
- Uses: per-request context (user, tenant, correlation ID), non-thread-safe helpers.
- Leak mechanism: the `ThreadLocalMap` entry key is weak but the value is strong; a long-lived pool thread keeps the value reachable, and in redeployable containers it can pin the whole class loader.
- Bleed: a value set during request 1 remains for request 2 on the same thread if not cleared, leaking tenant or user data.
- Fix: always `remove()` in `finally` (a servlet filter, or a task wrapper), keep values small and immutable.
- Context propagation: values do not follow into new threads or `@Async`; use explicit passing, `TaskDecorator`, or the Micrometer context-propagation library.
- Virtual threads support ThreadLocal, but millions of threads each holding values multiply memory; prefer `ScopedValue` (preview in Java 21) for new code.

**Trade-offs and what can go wrong**
`InheritableThreadLocal` copies at thread creation, which is wrong with pools. Hidden ThreadLocals make code harder to test.

**Practical check**
Set a tenant in a single-thread executor task and not clear it; run a second task and print the stale value. Add `finally remove()` and confirm null.

**Follow-ups to expect**
- *Why must tenant context be cleared?* A cross-tenant leak is a data breach (see Module 20 scenarios).
- *Alternative to ThreadLocal?* Pass a context object or use scoped values.

**60-second answer**
ThreadLocal stores per-thread values, and in pools threads live on, so uncleared values leak memory and data between requests. I clear in finally and propagate context explicitly to async work.

**Further reading**
- [ThreadLocal API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ThreadLocal.html)

### Q88 [senior] Virtual threads in Java 21: what changes, what doesn't, and when would you not use them?
qid: vector-java-088
tags: vector, concurrency, modern-java
objective: concept

**Start here: the concepts**
Virtual threads (JEP 444, final in Java 21) are lightweight threads scheduled by the JVM onto a small pool of carrier OS threads. A blocking call parks the virtual thread and frees the carrier.

**What the interviewer is checking**
Accurate benefits and limits, without hype. Use only if the project targets Java 21.

**How I answer it**
- Create with `Thread.ofVirtual().start(r)` or `Executors.newVirtualThreadPerTaskExecutor()`; do not pool them, create one per task.
- Good for high-concurrency blocking I/O (many HTTP or JDBC calls) with simple, thread-per-request code.
- No gain for CPU-bound work; throughput is still limited by cores.
- Pinning: blocking inside a `synchronized` block (in Java 21) or a native frame can hold the carrier; prefer `ReentrantLock` in hot paths. Later releases reduced synchronized pinning, so check the version.
- Limited resources still limit concurrency: a database pool of 20 connections means 20 useful concurrent queries, so use a semaphore to protect it.
- Spring Boot 3.2+ can use them with `spring.threads.virtual.enabled=true`; verify the version.
- ThreadLocal works but costs memory at scale; observability tools must support them.

**Trade-offs and what can go wrong**
Unbounded thread creation can overwhelm downstream systems; virtual threads remove the thread limit, not the capacity limit. Thread dumps look different (use `jcmd Thread.dump_to_file` for JSON).

**Practical check**
Submit 10,000 tasks that each sleep one second on a virtual-thread executor and on a 200-thread pool; compare total time.

**Follow-ups to expect**
- *Are they green threads?* Similar idea, but scheduled onto carrier threads with full JDK integration.
- *Do they replace reactive code?* They simplify many blocking cases, but reactive backpressure and streaming remain valid.

**60-second answer**
Virtual threads make blocking cheap so thread-per-request scales on I/O-bound workloads. They do not speed up CPU work or remove downstream limits, and I watch for pinning and unbounded fan-out.

**Further reading**
- [JEP 444: Virtual Threads](https://openjdk.org/jeps/444)

### Q89 [senior] Is a Spring singleton service thread-safe? How would you review one?
qid: vector-java-089
tags: vector, concurrency, spring
objective: debugging

**Start here: the concepts**
A singleton bean is shared by every request thread. It is thread-safe only if it has no mutable shared state, or that state is protected.

**What the interviewer is checking**
A review checklist rather than "Spring handles it".

**How I answer it**
- Check fields: any non-final, non-thread-safe field (a `SimpleDateFormat`, an `ArrayList`, a `Map`, a "current user") is a red flag.
- Prefer stateless services; keep request data in method locals or arguments.
- Immutable configuration (final fields set via constructor) is safe.
- If shared state is needed use concurrent collections, atomics or locks, and document the invariant.
- `java.time.format.DateTimeFormatter` is thread-safe; `SimpleDateFormat` is not.
- Check use of `ThreadLocal` and clear it.
- Check scoped beans injected into singletons (needs a proxy).
- Test with concurrent calls and distinct inputs, asserting outputs never mix.

**Trade-offs and what can go wrong**
Synchronising whole service methods becomes a throughput bottleneck. Caches inside a bean need bounded, concurrent structures.

**Practical check**
Create a service with a `StringBuilder` field used per call, hit it from 50 threads and see garbled output; refactor to locals.

**Follow-ups to expect**
- *Is a JPA `EntityManager` thread-safe?* The injected shared proxy is; a raw entity manager is not.
- *Are controllers thread-safe?* They are singletons too, so the same rules apply.

**60-second answer**
Singleton beans serve all threads, so I keep them stateless, make shared state immutable or concurrent and test with parallel calls using distinct inputs.

**Further reading**
- [Bean scopes](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html)

### Q90 [senior] `@Async` in Spring: what can go wrong?
qid: vector-java-090
tags: vector, concurrency, spring, debugging
objective: debugging

**Start here: the concepts**
`@Async` runs a method on a task executor through a proxy. All proxy caveats apply, and the call runs outside the caller's thread, transaction and security context.

**What the interviewer is checking**
A list of concrete failure modes with fixes.

**How I answer it**
- Needs `@EnableAsync` and a call from another bean; self-invocation bypasses the proxy, so the method runs synchronously.
- Default executor: Boot configures a `ThreadPoolTaskExecutor` (`applicationTaskExecutor`); without Boot, Spring may use `SimpleAsyncTaskExecutor`, creating a new thread per task. Configure a bounded pool and queue and a rejection policy.
- Return type `void` hides exceptions from the caller; set an `AsyncUncaughtExceptionHandler`, or return `CompletableFuture` and handle errors.
- Transaction context is not inherited: the async method starts its own transaction if annotated; reading uncommitted data from the caller is impossible, so publish after commit.
- Security and MDC context need propagation (`DelegatingSecurityContextAsyncTaskExecutor`, a `TaskDecorator`).
- Graceful shutdown: configure `waitForTasksToCompleteOnShutdown` and an await timeout.

**Trade-offs and what can go wrong**
A silent queue fills under load and memory grows. Use metrics on executor size and rejections, and decide whether work may be lost on restart (if not, use a durable queue or an outbox).

**Practical check**
Annotate a method and call it from the same class; print thread names and see no switch. Move it to another bean and confirm the async thread name.

**Follow-ups to expect**
- *Why did my emails send before the transaction committed?* The async method ran immediately; use `@TransactionalEventListener(AFTER_COMMIT)`.
- *Is @Async durable?* No; work in memory is lost on crash.

**60-second answer**
@Async is proxy-based, so it needs a cross-bean call; I configure a bounded executor, return a future or install an exception handler, propagate context explicitly and use after-commit events for transactional work.

**Further reading**
- [Task execution and scheduling](https://docs.spring.io/spring-framework/reference/integration/scheduling.html)

### Q91 [senior] Parallel streams: when are they safe and when do they hurt?
qid: vector-java-091
tags: vector, concurrency, streams
objective: concept

**Start here: the concepts**
A parallel stream splits work across the common ForkJoinPool. It helps only for large, CPU-bound, independent, stateless operations on easily splittable sources.

**What the interviewer is checking**
Caution and an understanding of shared-pool risk and non-associativity bugs.

**How I answer it**
- Good: large `ArrayList` or array of numbers with a pure function and an associative reduction.
- Bad: small collections, I/O or blocking calls in the pipeline (they starve the common pool for the whole JVM), `LinkedList` or `Stream.iterate` sources, ordering-sensitive operations.
- Side effects: `forEach(list::add)` on an `ArrayList` from a parallel stream loses elements or throws; use `collect` or concurrent collectors.
- Reducers must be associative and the identity truly neutral, otherwise results vary run to run.
- In a web app, a parallel stream inside a request competes with every other request for the common pool; prefer an explicit executor.
- Measure first with a realistic benchmark (JMH) before adopting it.

**Trade-offs and what can go wrong**
Parallelism adds overhead; for 1,000 items it is often slower. Debugging non-deterministic failures is expensive.

**Practical check**
Sum a list of 10 million longs sequentially and in parallel; then repeat with 1,000 items and compare. Show a broken `forEach(list::add)`.

**Follow-ups to expect**
- *How do you change the parallelism?* Not recommended; a custom `ForkJoinPool` submit trick exists but is fragile.
- *`parallel().forEachOrdered`?* It keeps ordering at a cost.

**60-second answer**
Parallel streams suit large, pure, CPU-bound work on splittable sources. They hurt with blocking calls, small data, side effects and shared pools. I measure before using them in services.

**Further reading**
- [Parallelism (Java Tutorials)](https://docs.oracle.com/javase/tutorial/collections/streams/parallelism.html)

### Q92 [senior] Write a producer–consumer with a bounded queue that shuts down cleanly.
qid: vector-java-092
tags: vector, concurrency, coding
objective: coding

**Start here: the concepts**
A `BlockingQueue` decouples producers from consumers and applies back-pressure when full. Clean shutdown needs a signal consumers understand.

**What the interviewer is checking**
Poison pill or interruption handling, no busy waiting and no lost items.

**How I answer it**
- Use `ArrayBlockingQueue<Task>(capacity)`; producers call `put` (blocks when full), consumers call `take` (blocks when empty).
- Shutdown option 1, poison pill: producers enqueue a sentinel for each consumer; a consumer exits when it receives it, after finishing earlier items.
- Option 2: `ExecutorService.shutdown()` then `awaitTermination`; interrupt consumers only for forced stop, and handle `InterruptedException` by restoring the flag and exiting.
- Do not swallow interruption; use `Thread.currentThread().interrupt()`.
- Handle consumer failures per item (log, count, dead-letter) so one bad task does not kill the loop.
- Test: produce N items, assert all N consumed exactly once using a concurrent set or counter, with `awaitTermination` timeouts.

**Trade-offs and what can go wrong**
An unbounded queue turns slow consumers into memory growth. A poison pill behind a full queue can block the producer; use `offer` with timeout during shutdown.

**Practical check**
Run 2 producers and 3 consumers with 1,000 items each and verify 2,000 results and a clean exit, repeated 100 times.

**Follow-ups to expect**
- *Why not `wait/notify`?* It works but is error-prone; blocking queues encapsulate it.
- *What if order matters?* Use one consumer per partition key.

**60-second answer**
Bounded ArrayBlockingQueue, put and take for back-pressure, poison pills or shutdown plus awaitTermination for a clean stop, and interruption restored rather than swallowed. I test counts across repeated runs.

**Further reading**
- [Interrupts (Java Tutorials)](https://docs.oracle.com/javase/tutorial/essential/concurrency/interrupt.html)

### Q93 [senior] ForkJoinPool and work stealing: what is it, and what should never run inside it?
qid: vector-java-093
tags: vector, concurrency
objective: concept

**Start here: the concepts**
A `ForkJoinPool` runs divide-and-conquer tasks; each worker has a deque and idle workers steal from others' tails, balancing load.

**What the interviewer is checking**
Recognising the shared common pool as a system-wide resource.

**How I answer it**
- `RecursiveTask<V>` returns a value, `RecursiveAction` does not; `fork()` schedules a subtask and `join()` waits; the usual pattern is fork one half and compute the other directly.
- A threshold stops splitting when pieces are small.
- The common pool is used by parallel streams and by `CompletableFuture` async methods without an executor; its size is about cores minus one.
- Blocking tasks (sleep, I/O, locks) reduce effective parallelism; `ManagedBlocker` exists but is rarely appropriate.
- Work stealing improves utilisation for irregular workloads but adds overhead for tiny tasks.
- Use a dedicated pool when isolation matters.

**Trade-offs and what can go wrong**
Too fine a threshold creates overhead; too coarse leaves cores idle. Exceptions propagate to `join` and must be handled.

**Practical check**
Implement a parallel sum over an array with thresholds of 10, 1,000 and 100,000 elements and compare timings.

**Follow-ups to expect**
- *How is it different from ThreadPoolExecutor?* Each worker has its own deque with stealing, designed for recursive tasks.
- *Can virtual threads replace it?* They address blocking I/O; fork-join addresses CPU parallelism.

**60-second answer**
Fork-join splits tasks and steals work between per-thread deques. The common pool is shared by parallel streams and async futures, so blocking work does not belong there.

**Further reading**
- [Fork/Join (Java Tutorials)](https://docs.oracle.com/javase/tutorial/essential/concurrency/forkjoin.html)

### Q94 [senior] Production diagnostics: CPU at 95 percent and requests time out. Walk through what you do.
qid: vector-java-094
tags: vector, concurrency, jvm, debugging
objective: debugging

**Start here: the concepts**
High CPU means either application threads are spinning or computing, or the garbage collector is working hard. Separate the two first.

**What the interviewer is checking**
A repeatable method with real commands and an evidence-first mindset.

**How I answer it**
- Check scope: one instance or all? Recent deploy, traffic change, a cron job?
- OS level: `top -H -p <pid>` lists the hottest native threads; convert the thread ID to hex.
- Thread dump: `jcmd <pid> Thread.print` (several, seconds apart); match the hex `nid` to find the Java thread and its stack.
- GC check: `jstat -gcutil <pid> 1000` or GC logs; high young-GC frequency or a long pause points at allocation or heap pressure, not application logic.
- Typical culprits: infinite or hot loop, regex backtracking, inefficient serialization, an unbounded retry loop, a `HashMap` corrupted by concurrent use (old JDKs), excessive logging.
- Profile with Java Flight Recorder (`jcmd <pid> JFR.start duration=60s filename=...`) for method hotspots.
- Fix, deploy to one instance, compare metrics, then roll out.

**Trade-offs and what can go wrong**
Dumps are snapshots; one dump can mislead. Profilers have overhead (JFR is low, but verify). Restarting hides evidence: capture first.

**Practical check**
Run a small program with a busy loop thread named "hot", find it with `top -H` and `jcmd`, and match the hex ID.

**Follow-ups to expect**
- *CPU low but requests slow?* Look for blocked threads, pool exhaustion or downstream latency.
- *What do you alert on?* CPU, GC pause, pool queue depth, p99 latency and error rate.

**60-second answer**
Scope it, find hot native threads with top -H, map them to Java stacks with thread dumps, check GC separately, profile with JFR, fix one instance first and compare metrics. I capture evidence before restarting.

**Further reading**
- [Java Flight Recorder](https://docs.oracle.com/en/java/javase/21/jfapi/index.html)
