# Core Java, the JVM and concurrency

Questions 86–114 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Trace a visibility bug

Two workers both read a volatile counter at 41, each computes 42 and each writes 42. Volatile visibility was satisfied throughout. AtomicInteger.incrementAndGet() makes that single update atomic. If the counter represents the last seat, use compareAndSet against the observed positive balance and retry on contention. For multiple service instances the reservation invariant must also be enforced by shared storage. Rehearse the distinction between visibility, atomicity and the scope of the invariant.

## Core Java — Java 8 to Java 21 / Java language & version features

### Q86 [fresher] Java 8: lambdas, functional interfaces, default/static methods, Optional, Streams, Date-Time API.
qid: aa78acb73545

**60-second answer**

A lambda implements a target functional interface with one abstract method. Interfaces can share behavior through defaults and namespace helpers with static methods. Streams express bulk transformations and Optional represents an absent result at an API boundary. Use immutable java.time types such as Instant for event timestamps and ZoneId when converting for display.

**The concepts in practice**

Build an expiry filter with Predicate<Order> and pass in an Instant cutoff. Stream the orders, filter by that predicate and map to IDs. Using a Clock supplied to the service lets tests freeze time. An Optional result represents an absent lookup and forces the caller to choose a default or error. A default interface method can add a common implementation for an existing family of clients.

**Interview follow-up**

What if two interfaces provide the same default signature? The implementing class may need an explicit override to resolve the conflict. Static interface helpers are invoked on the declaring interface. A lambda can capture a local cutoff only when it is final or effectively final.

### Q87 [fresher] Java 9: modules, JShell, factory methods, private interface methods.
qid: c7c63949b7ef

**60-second answer**

JPMS modules declare dependencies and exported packages in module-info.java, making boundaries explicit. JShell evaluates snippets interactively. List.of and related factories create unmodifiable collections and reject nulls. Private interface methods share internal code between defaults. An unmodifiable collection can still contain mutable objects.

**The concepts in practice**

Suppose a billing module exports its API package but leaves persistence implementation packages unexported. Consumers must depend on the declared module and use the exported types. Reflection-heavy frameworks may also require targeted opens for runtime reflection. Use JShell to explore a small expression such as List.of("a","b") before adopting it in a migration.

**Interview follow-up**

What happens to code that previously appended to that list? It compiles against List but throws UnsupportedOperationException at runtime. Test mutation assumptions and reflection during upgrades; compilation alone does not exercise these integration boundaries.

### Q88 [fresher] Java 10: local variable type inference (var); limitations of var.
qid: 9dc013bda5f6

**60-second answer**

var infers a local variable's static type from its initializer. It works for initialized locals and loop variables, and cannot replace a field, method return type or ordinary method parameter. A bare null gives insufficient type information. var prices = new ArrayList<Integer>() infers the concrete ArrayList type.

**The concepts in practice**

For var ids = new ArrayList<Long>(), later ids.add("7") still fails type checking. With var ids = new ArrayList<>() and no other type context, inference can produce ArrayList<Object>, allowing types that were never intended. Use an explicit generic argument or target type at the creation site.

**Interview follow-up**

When is spelling the type worth it? A method named load() reveals little about its result, especially if the variable lives across many lines. Keep var when the initializer communicates the type or the type would be cumbersome and incidental.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts that var with the diamond and no target type accepts mixed element types, while an explicit generic argument keeps the element type.

### Q89 [fresher] Java 11: HttpClient, String utility methods, single-file source execution.
qid: b0b71c1a5016

**60-second answer**

Java 11 standardized HttpClient with synchronous send and asynchronous sendAsync. Set connection and request deadlines for remote calls. String.isBlank(), strip() and lines() simplify parsing. Running java Hello.java compiles and runs a single source file for a small demonstration without a separate javac command.

**The concepts in practice**

Construct one reusable HttpClient and a request with a request timeout. send blocks the caller and returns an HttpResponse; inspect statusCode because an HTTP 500 is still a received response. With sendAsync, compose the response stage and handle transport exceptions separately. Building a client per request forfeits reusable connection resources.

**Interview follow-up**

How would you migrate a script? A small Hello.java can run in source-file mode; packaged services still benefit from a repeatable build and dependency management. strip handles Unicode whitespace according to Java's whitespace definition, so check behavior on imported user text.

### Q90 [fresher] Java 14: switch expressions and yield; Java 15: text blocks.
qid: 4f8a80d4fec7

**60-second answer**

A switch expression returns a value and must handle all relevant cases. Arrow cases avoid fall-through and a block can yield its result. Java 15 text blocks express multiline strings such as SQL with defined indentation handling. SQL values still belong in bound parameters.

**The concepts in practice**

For order state, assign a label with a switch expression. An arrow arm returning "pending" supplies one value; an arm doing validation in a block must yield its value. This prevents accidentally flowing into the next case. A multiline SQL text block makes a query plan easier to review while preserving positional parameters.

**Interview follow-up**

How would you test a text block used as a wire payload? Assert significant whitespace and the final newline explicitly. Indentation processing and delimiter placement affect the string; a visually aligned source file can produce a different payload than expected.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts arrow-case grouping, a block arm that yields, text-block indentation stripping, and the final newline: it is kept when the closing delimiter is on its own line and dropped when it follows the last line of text.

### Q91 [fresher] Java 16: records and pattern matching for instanceof.
qid: 02eaa26213f1

**60-second answer**

A record declares components and derives accessors, equality, hash code and a representation, making it useful for an immutable-by-convention DTO. Its component references are final, so copy mutable collections defensively. Pattern matching with instanceof binds a typed variable in the branch where the test succeeds.

**The concepts in practice**

A record Basket(List<String> skus) automatically stores the supplied list reference. If the caller later adds a SKU, the record's visible contents and hash code can change. In the compact constructor assign skus = List.copyOf(skus) when that matches null and mutability requirements. Use instanceof Basket b to bind a checked reference for a branch.

**Interview follow-up**

When is a record a poor replacement? A mutable JPA entity with identity across state changes often needs different equality and lifecycle behavior. A record works well as a query result or command crossing an API boundary.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts that a record stores the list reference (its contents and hash code change when the caller adds to it), that a compact constructor with List.copyOf isolates it and rejects null elements, derived equals and toString, and the instanceof binding.

### Q92 [mid] Java 17: sealed classes, records, pattern matching for instanceof; LTS changes.
qid: bfa50727e993

**60-second answer**

Java 17 finalized sealed types: a sealed result interface can restrict direct implementations to Success and Failure, each declaring its permitted continuation. Records and instanceof patterns were finalized in 16 and are available in 17. An LTS migration also needs build-tool, dependency, runtime flag and integration checks.

**The concepts in practice**

Model a result as sealed interface Outcome permits Paid, Declined, Pending. The compiler restricts direct implementations, so your domain controls valid states. Records representing leaf cases provide value equality. In Java 17, avoid relying on final Java 21 pattern-switch syntax when no preview features are enabled.

**Interview follow-up**

How do you prove an LTS upgrade is safe? Rebuild with the intended release target, run integration tests and start under real container limits. Pay special attention to reflective dependencies and changed runtime defaults. [Oracle language changes](https://docs.oracle.com/en/java/javase/21/language/java-language-changes.html)

### Q93 [mid] Java 21: virtual threads, record patterns, pattern matching for switch, sequenced collections.
qid: b6e4fbf8d1d3

**60-second answer**

Virtual threads make blocking I/O concurrency cheaper. Record patterns deconstruct record fields, and pattern switches dispatch on type with exhaustiveness checks. Sequenced collections standardize first, last and reversed views for ordered collections. For example a sealed payment result can be handled exhaustively with record-pattern switch arms.

**The concepts in practice**

An HTTP aggregator might start a virtual thread per inbound request and use normal blocking client calls. The platform can schedule other runnable tasks while many virtual threads wait. Model a payment outcome as a sealed hierarchy with records, then use a pattern switch to extract fields exhaustively. A sequenced collection exposes a consistent first/last view for ordered data.

**Interview follow-up**

Which change would you use for throughput? Virtual threads address concurrency under blocking waits. Record deconstruction helps express domain logic and has a different motivation. A reversed collection view can reflect mutations in its backing collection, so copy if you need a snapshot. [JEP 444](https://openjdk.org/jeps/444)

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts an exhaustive switch over a sealed hierarchy with record patterns and a guard, and that reversed() on a list is a live view that follows later changes. It needs JDK 21. Virtual threads have their own program: [03_virtual_threads_java21.java](../examples/03_java11_and_modern/03_virtual_threads_java21.java).

### Q94 [senior] Which Java 17/21 features have you used in production? What problem did they solve?
qid: 43a6717bf38a

**60-second answer**

Use an actual migration story and identify the first release supporting the feature. Example rehearsal: replacing transport POJOs with records removed hand-maintained equality and uncovered a mutable list needing List.copyOf. For virtual threads compare concurrent requests, p95, CPU and dependency saturation at equal load. Only claim production use or measured gains you can substantiate.

**The concepts in practice**

A defensible answer has three parts: the constraint, the change and its evidence. For a Java 17 DTO migration, show the old risk (inconsistent equals in cache keys), the replacement (record plus defensive copy) and a regression test using two independently built keys. Explain why you kept mutable persistence entities separate.

**Interview follow-up**

If you have only prototyped Java 21 features, say so and describe the experiment. For a virtual-thread prototype explain your workload, connection limit and measured latency under equal load. Avoid inventing production numbers or equating higher concurrency with lower single-request latency.

## Core Java — Java 8 to Java 21 / OOP, language fundamentals & JVM

### Q95 [fresher] Explain abstraction, encapsulation, inheritance and polymorphism with backend examples.
qid: 31754870bb77

**60-second answer**

Abstraction exposes an operation such as charge through a PaymentGateway. Encapsulation keeps balance updates behind account methods that enforce invariants. Inheritance permits a specialized type to extend shared behavior. Polymorphism lets checkout invoke the same gateway method while runtime dispatch selects a card or wallet implementation. Test the common behavioral contract across implementations.

**The concepts in practice**

Give the interviewer one request: Checkout calls a gateway interface, and at runtime the injected implementation talks to a provider. Account.debit validates the amount and invariant inside the object, so a caller cannot accidentally update only part of the state. Each concept now has an observable responsibility instead of a dictionary definition.

**Interview follow-up**

When would inheritance undermine encapsulation? A subclass that edits protected mutable state can bypass the validation path. Prefer private state and a narrowly defined extension hook, or inject behavior through composition when a true subtype relationship is absent.

### Q96 [fresher] Overloading vs overriding; compile-time vs runtime polymorphism.
qid: ce40aafc2496
objective: comparison

**60-second answer**

Overload selection uses declared argument types at compile time. Overriding selects the implementation of that chosen instance signature by receiver type at runtime. If Object x holds a String, calling log(x) chooses log(Object) even if log(String) exists. A subclass may still override log(Object).

**The concepts in practice**

Suppose Writer has write(Object) and write(String), and JsonWriter overrides write(Object). With Writer w = new JsonWriter() and Object x = "ok", w.write(x) calls JsonWriter.write(Object). Compilation fixes the signature from x's declared type; runtime dispatch selects the override of that signature. Casting x to String changes overload resolution.

**Interview follow-up**

What about static methods and fields? Static methods can be hidden and are selected using declared types. Fields also do not participate in instance method overriding. These distinctions explain why mixing field hiding and polymorphism makes APIs hard to read.

### Q97 [fresher] Interface vs abstract class; composition vs inheritance.
qid: a9a6860d0a7b
objective: comparison

**60-second answer**

An interface models a capability across unrelated types. An abstract class can provide state, initialization and a template method for closely related implementations. Composition delegates work to collaborators, for example injecting RetryPolicy into a client. Use inheritance where subtype behavior satisfies every caller of the base contract.

**The concepts in practice**

For a payment provider, an interface accepts different vendors without forcing shared storage. A base class can help when all implementations genuinely share controlled state and a fixed workflow. A retrying gateway decorator instead wraps any gateway, allowing retries and metrics to be combined independently without multiplying subclasses.

**Interview follow-up**

What is a counterexample to valid substitution? If a subclass silently drops all refunds although the gateway contract promises an explicit success or failure, callers cannot safely substitute it. Move refund capability to a separate interface or return an explicit supported domain outcome.

### Q98 [mid] Immutable class design; String immutability and String pool.
qid: 76ef0bf93f56

**60-second answer**

Keep fields private and final, validate at construction, avoid leaking this, prevent overriding of invariants and defensively copy mutable inputs and outputs. String operations create or reuse immutable values, allowing safe sharing and interning of equal literals. Compare content with equals because separately constructed strings may have different identities.

**The concepts in practice**

For Config(List<Endpoint> endpoints), copying the list prevents later insertion through an alias but does not freeze mutable Endpoint objects. Use immutable elements or copy them too. A final field prevents reassignment of the reference. The string pool can reuse equal literals because String exposes no state-changing operations.

**Interview follow-up**

What is the practical map-key benefit? A stable equals/hashCode means lookup still follows the original bucket after insertion. If computing a derived property lazily, ensure concurrent readers observe a correctly published result without undermining immutability.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts equal-but-distinct strings, intern() returning the pooled instance, a defensively copied list still sharing its mutable elements, and a final list that stays appendable.

### Q99 [fresher] == vs equals(); final vs finally vs finalize(); static keyword.
qid: d4bfddfe2f84
objective: comparison

**60-second answer**

For references == compares identity and equals delegates to value semantics when implemented. final restricts reassignment, overriding or inheritance depending on placement. finally executes cleanup on ordinary control transfer. finalize is an unreliable historical GC hook. static members belong to the class, so mutable static state needs coordination across threads.

**The concepts in practice**

Compare two separately allocated strings containing "paid": equals is true while identity can differ. For a final List, elements may still be appended through the reference. finally normally executes on return or exception; returning from finally can accidentally replace the result or suppress a failure. Use try-with-resources for deterministic cleanup.

**Interview follow-up**

Where does static state live in practice? One instance of a static field per defining class and class loader. Two applications in distinct class loaders need not share it. A static mutable cache also needs limits and thread-safe access.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts == versus equals on strings, final not preventing mutation, and a return inside finally replacing a thrown exception.

### Q100 [mid] Checked vs unchecked exceptions; custom exception design; try-with-resources.
qid: f9d520a22115
objective: comparison

**60-second answer**

Checked exceptions require declaration or handling. RuntimeException subclasses are unchecked. Define exceptions around meaningful recovery decisions, for example a retryable gateway timeout versus an invalid order, preserving causes. try-with-resources closes AutoCloseable resources in reverse declaration order and preserves cleanup failures as suppressed exceptions.

**The concepts in practice**

Imagine a repository read fails and resource close also fails. In try-with-resources, the read failure remains primary and close failures are available via getSuppressed(). A custom StorageUnavailable exception can preserve that cause and permit a caller to choose a bounded retry. An invalid order instead needs caller correction.

**Interview follow-up**

Should every checked exception be wrapped and retried? Base the recovery policy on operation semantics. Retrying a payment after uncertain completion can duplicate a charge. Preserve sufficient context to reconcile it using an idempotency key.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts that the body's exception stays primary, resources close in reverse declaration order, and close failures appear through getSuppressed().

### Q101 [mid] Shallow copy vs deep copy; cloning; serialization basics.
qid: ab8020c16648
objective: comparison

**60-second answer**

A shallow copy duplicates the container and shares nested references. A deep copy reconstructs mutable nested state, preserving shared identity if required. Object.clone normally performs a field-wise shallow copy, so explicit copy constructors clarify intent. Serialization encodes state for reconstruction and needs a compatible schema. Use constrained data formats at untrusted boundaries.

**The concepts in practice**

A shallow copy of Order(lines) gives two Order objects sharing one mutable lines list. Changing a line then changes both visible views. For an independent draft, copy the list and each mutable line, deciding explicitly whether shared references should stay shared. Immutable values can be safely reused across copies.

**Interview follow-up**

When does deep copying encounter cycles? A child may point back to its parent. Track original-to-copy identities before recursing, or implement a domain-specific copy that deliberately excludes back references. Serialization for a long-lived boundary also requires a versioning strategy.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts a shallow copy sharing nested mutable objects, a deep copy that does not, and a parent/child deep copy that terminates by tracking original-to-copy identities.

### Q102 [mid] JVM memory areas; heap vs stack; metaspace; class loading process.
qid: 7733b2a72107
objective: comparison

**60-second answer**

Shared heap stores ordinary objects, per-thread stacks hold frames and local variables, and HotSpot metaspace uses native memory for class metadata. Class loading finds the definition, linking verifies and prepares it and resolves references, and initialization runs static initializers on active use. Excess generated classes can exhaust metaspace even when heap usage is modest.

**The concepts in practice**

A request thread pushes frames as controller→service→repository calls nest. Local references may point at shared heap objects; returning removes the frame but the objects remain reachable if other references exist. Repeated recursive calls can overflow one stack, whereas retained request payloads can exhaust the shared heap. Class metadata has a different memory budget.

**Interview follow-up**

Can class-loader leaks look like heap leaks? A long-lived reference to a loader can retain both its classes and their static object graphs. Inspect loader counts, heap roots and native memory pressure rather than increasing the heap indiscriminately.

### Q103 [senior] JIT compiler; garbage collection; G1 vs ZGC basics.
qid: d6cdcd33ae44
objective: comparison

**60-second answer**

The JIT compiles hot methods using runtime profiles and can deoptimize when assumptions fail. GC reclaims unreachable objects. G1 collects regions and balances throughput with pause targets. ZGC performs much work concurrently to reduce pauses, with CPU and memory headroom costs. Compare pause percentiles, allocation rate and total throughput on a warmed representative workload.

**The concepts in practice**

A warm service may run a method faster after the JIT observes stable receiver types and compiles a hot path. A cold microbenchmark can therefore mislead. GC starts from roots and follows references; an unused value retained in a cache remains live. G1 pause goals are targets, and ZGC's concurrent work still consumes resources.

**Interview follow-up**

Which collector should you choose for a real API? Compare at the same data size, load and heap limit. Report p99 latency, allocation rate, CPU headroom and pauses together. A collector change cannot fix unbounded application retention.

### Q104 [senior] How do you investigate memory leak, high CPU, high GC or OutOfMemoryError?
qid: 619932ce0b6d

**60-second answer**

Identify the OOM category first: heap, direct buffer, metaspace or native thread. Compare post-GC live-set trends and allocation profiles, then inspect dominators and paths to GC roots in a safely captured dump. For high CPU correlate hot threads and repeated stack samples with JFR. Frequent collections with stable live set suggest allocation churn; a rising retained set warrants leak investigation.

**The concepts in practice**

If heap usage falls back to the same floor after each collection while GC frequency rises, start with allocation profiling. If the post-collection floor climbs across comparable workloads, compare retained-size dominators over time. For CPU spikes use several timed stack samples: the same runnable frame repeatedly consuming CPU tells a different story from dozens of threads waiting on I/O.

**Interview follow-up**

What if the container is killed without an OOM stack trace? Compare the container limit and resident memory with heap, native allocations and thread stacks. A JVM heap dump alone cannot explain every memory-limit kill.

## Core Java — Java 8 to Java 21 / Multithreading & concurrency

### Q105 [fresher] Process vs thread; thread lifecycle; Runnable vs Callable.
qid: 45d98084b40e
objective: comparison

**60-second answer**

Processes isolate address spaces, while threads share heap state and keep separate stacks. Java states include NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING and TERMINATED. Runnable returns no value and cannot declare checked exceptions. Callable returns a result or throws, which an executor conveys through a Future.

**The concepts in practice**

A Callable<Invoice> can return an Invoice or throw, and Future.get can surface the failure through ExecutionException. A Runnable models a side effect or task without a typed result. A thread blocked on a Java monitor can appear BLOCKED, whereas a thread waiting in Object.wait appears WAITING unless a timeout was supplied.

**Interview follow-up**

Why can two threads interfere while two processes usually cannot directly share a Java object? Threads address the same heap, so visibility and synchronization matter. Processes normally exchange data through explicit IPC or shared memory managed separately.

### Q106 [mid] synchronized vs volatile; intrinsic lock vs ReentrantLock.
qid: 83bd13d09e52
objective: comparison

**60-second answer**

synchronized provides mutual exclusion and visibility through monitor release/acquire. volatile publishes individual reads and writes, but increment is still read-modify-write. ReentrantLock supports timed or interruptible acquisition and multiple conditions. Always unlock in finally. Use one consistently applied lock for invariants spanning multiple fields.

**The concepts in practice**

Use a volatile shutdown flag when one coordinator publishes stop=true and workers just read it. For a stock count, reading available>0 and decrementing are a compound decision; a volatile field alone permits two successful claims on one item. Protect that check and update with one lock or use an atomic conditional update.

**Interview follow-up**

When would tryLock help? If acquiring a second resource would exceed a request deadline, timed acquisition can fail and let the caller release the first lock. Always release only the locks actually acquired, including when interrupted.

### Q107 [senior] AtomicInteger and CAS; race condition; deadlock and livelock.
qid: b08482d55e7d

**60-second answer**

CAS replaces an expected value atomically. AtomicInteger.incrementAndGet retries when another writer wins. Multiple atomic fields still cannot jointly enforce a transfer invariant. A race makes results depend on interleaving. Deadlock forms a wait cycle, preventable with lock ordering. Livelock has active contenders repeatedly yielding without progress, mitigated by asymmetric or randomized backoff.

**The concepts in practice**

With balance=5, two threads read 5. The first CAS(5,4) succeeds and the second fails; the second must reload and re-evaluate its business predicate. In a transfer between A and B, doing two such updates still leaves a window between debit and credit. Consistent lock order around both accounts can protect the in-process invariant.

**Interview follow-up**

What observation distinguishes deadlock from livelock? In deadlock sampled stacks show blocked waits in a cycle. In livelock threads keep running or retrying while completion counters stay flat. Measure successful work as well as thread activity.

### Q108 [mid] wait(), notify(), notifyAll(); sleep() vs wait().
qid: 6bc2535002b7
objective: comparison

**60-second answer**

Call wait and notify while owning the same object's monitor. wait releases it and reacquires it before returning. Recheck the condition in a while loop for spurious wakeups and competing consumers. notify selects one waiter and notifyAll lets all recheck. sleep pauses a thread while retaining any locks it holds.

**The concepts in practice**

A consumer enters synchronized(queue), loops while the queue is empty and calls wait. Producers can acquire that same monitor because wait releases it. After notification the consumer competes to reacquire the lock and checks again because a different consumer might already have taken the element.

**Interview follow-up**

Why avoid Thread.sleep in the synchronized block? It retains the monitor, so a producer needing that monitor cannot make the condition true. For application code a bounded BlockingQueue packages these coordination rules and supplies put/take operations.

Calling wait without owning the object's monitor throws IllegalMonitorStateException, and wait releases the monitor while it waits, which sleep never does. Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts the exception and a consumer that rechecks its condition in a while loop and sees every item in order.

### Q109 [senior] ExecutorService; thread pool sizing; rejection policies; graceful shutdown.
qid: b5cae6e43370

**60-second answer**

Size CPU pools around effective core capacity and size blocking concurrency against measured wait times and downstream limits. Bound queues so overload becomes visible. Rejection can fail fast or apply caller-runs backpressure where blocking the caller is acceptable. On shutdown stop admission, call shutdown, await with a deadline and interrupt stragglers that honor cancellation.

**The concepts in practice**

A pool with core=4, max=20 and an unbounded work queue typically queues after four busy workers, so the maximum rarely helps. Requests can then appear accepted while queue delay grows. Bound the queue and decide how admission fails. For shutdown, separate refusing new work from waiting for already accepted work to finish.

**Interview follow-up**

Why avoid blindly using CallerRunsPolicy? It can slow a submitting worker usefully, but running blocking work on an event-loop or request-acceptor thread can stall unrelated callers. Measure queue age, active count and rejection rate. [Java concurrency API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)

### Q110 [mid] Future vs CompletableFuture; thenApply vs thenCompose; allOf vs anyOf.
qid: 3d5428fb82ed
objective: comparison

**60-second answer**

Future.get waits for one result. CompletableFuture composes stages: thenApply maps a value and thenCompose flattens an asynchronous result. allOf completes after all inputs and returns Void, so retain original futures for results. anyOf reports the first completion, possibly exceptional. Set timeouts and choose executors deliberately for blocking stages.

**The concepts in practice**

If userFuture yields a user and fetchOrders(user) returns a future, thenApply(fetchOrders) produces a nested future. thenCompose exposes the eventual order list directly. To combine independent user and inventory reads, start both first and use thenCombine for their typed results. Check exceptions at the composed boundary.

**Interview follow-up**

Does a timeout on the returned future stop underlying network work? It need not cancel the transport or remote handler. Configure deadlines on the actual client and ensure the downstream concurrency budget also protects late-running calls.

Cancelling does not stop the work either: CompletableFuture.cancel(true) does not interrupt the thread running the stage, because mayInterruptIfRunning has no effect on it. Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts the nested future from thenApply, the flattened thenCompose, allOf returning null, anyOf failing on an exceptional first completion, and orTimeout failing the returned future while the underlying work still finishes.

### Q111 [senior] ConcurrentHashMap internals; BlockingQueue; producer-consumer problem.
qid: c70280efc646

**60-second answer**

ConcurrentHashMap coordinates per-bin writes and supplies atomic per-key updates. A bounded BlockingQueue coordinates a producer and consumer by making put wait for capacity and take wait for data. This bounds backlog. Define an interruption or end-of-stream policy so consumers can terminate after producers finish.

**The concepts in practice**

A file importer puts records into a queue of capacity 100. Once workers fall behind and all slots fill, put blocks, transferring backpressure to the reader. For counts per customer, merge on ConcurrentHashMap can update one key atomically without serializing every customer's work under an application-wide lock.

**Interview follow-up**

How do workers know the stream has finished? Send enough completion markers after producers finish or coordinate cancellation with a separate lifecycle signal. An empty queue at one point is compatible with the producer sending more records later.

### Q112 [mid] CountDownLatch vs CyclicBarrier vs Semaphore.
qid: ce91ec50aee6
objective: comparison

**60-second answer**

A CountDownLatch opens once after N completions, useful for startup readiness. A CyclicBarrier makes a fixed number of participants rendezvous repeatedly between phases. A Semaphore limits concurrent permit holders, such as database calls. Release in finally only after successful acquisition, and set a wait deadline when protecting a request path.

**The concepts in practice**

For service warm-up wait for three initial caches with a latch of three; each completion decrements once. For iterative simulations, a barrier lets every worker finish time step k before any starts k+1. For a database permitting ten concurrent requests, semaphore permits represent capacity and must be returned after the work finishes.

**Interview follow-up**

What if a worker throws before signaling? Place required cleanup/signaling in finally and expose failure status separately. A latch reaching zero only indicates completion of counting, so the coordinator must also inspect whether initialization succeeded.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) asserts a latch that still opens when one worker fails (so the coordinator must check success separately), a barrier whose workers never start step k+1 before all finish step k and whose action runs once per phase, and a semaphore that refuses a third permit within the deadline.

### Q113 [senior] ThreadLocal use cases and memory-leak risks.
qid: 486a76893598

**60-second answer**

ThreadLocal gives each thread independent context, such as a correlation ID. A pooled worker survives individual requests, so stale values may leak into later requests or retain large objects. Set on entry and remove in finally. When crossing executor boundaries explicitly propagate the required context.

**The concepts in practice**

Serve tenant A and tenant B sequentially on one pooled worker. If tenant A's context is never removed, B may inherit the wrong ID in logs or authorization logic. A try/finally around each request prevents ordinary leaks. A task on another executor has a different thread and needs deliberate context propagation.

**Interview follow-up**

Why can the map entry retain memory after the key becomes unreachable? A worker thread may outlive its tasks and stale entries can retain values until cleanup. Keep the value small and use request-scoped alternatives where the execution model frequently switches threads.

Runnable evidence: [the runnable check](../examples/21_coding_interview/14_product_deck_pilot_core_java_and_concurrency.java) runs two requests on one pooled thread: without remove the second inherits the first tenant, with set in try and remove in finally nothing leaks, and a different thread never sees the value.

### Q114 [senior] Virtual threads vs platform threads; when not to use virtual threads.
qid: ea8969e02dd5
objective: comparison

**60-second answer**

Virtual threads let many I/O-bound tasks block in a thread-per-request style while a smaller group of platform threads executes runnable work. CPU-bound work still competes for the same cores. Limit scarce database connections with a pool or semaphore and measure pinning behavior for your JDK. A million inexpensive threads can still overwhelm a dependency.

**The concepts in practice**

At 1000 requests per second with a 100 ms database wait, about 100 requests are waiting on average even before bursts. Virtual threads make those blocked request contexts cheaper, but a 20-connection database still admits only 20 active calls. Bound admission or queueing at that resource and time out excess demand.

**Interview follow-up**

Would you pool virtual threads to control database access? Give each task a virtual thread and limit the scarce dependency explicitly, for example with a connection pool. Check pinning guidance for the exact deployed JDK because implementation behavior changed after Java 21. [JEP 444](https://openjdk.org/jeps/444)
