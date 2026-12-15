# Module 07 — JVM and performance (P1)

Hypothetical interview exercises. Verify flags against your JDK version. Documentation: [HotSpot GC tuning guide](https://docs.oracle.com/en/java/javase/21/gctuning/index.html) · [Java troubleshooting guide](https://docs.oracle.com/en/java/javase/21/troubleshoot/index.html).

### Q116 [senior] Explain JDK, JRE and JVM, and the JVM memory areas you would draw on a whiteboard.
qid: vector-java-116
tags: vector, jvm
objective: concept

**Start here: the concepts**
The JVM executes bytecode; the JRE was the JVM plus libraries; the JDK adds the compiler and tools. Since Java 11 distributions generally ship a JDK, and `jlink` can build custom runtimes.

**What the interviewer is checking**
Precision about memory areas and not confusing them with the Java Memory Model.

**How I answer it**
- Heap: all objects and arrays, shared, divided by the collector into young (Eden, survivor) and old regions.
- Thread stacks: one per thread; frames hold locals, operands and return addresses; `StackOverflowError` when too deep.
- Metaspace: class metadata in native memory (replaced PermGen in Java 8); grows until a limit (`-XX:MaxMetaspaceSize`).
- Code cache: JIT-compiled machine code.
- Direct buffers and native memory: outside the heap (NIO, thread stacks, GC structures).
- Program counter per thread.
- Total process memory is larger than `-Xmx`; container limits must cover heap plus all of these.
- The Java Memory Model (visibility rules) is a different topic from these memory areas.

**Trade-offs and what can go wrong**
Setting heap equal to the container limit invites the kernel OOM killer. Use `-XX:MaxRAMPercentage` (container-aware since Java 10) and leave headroom.

**Practical check**
Run `jcmd <pid> VM.native_memory summary` with `-XX:NativeMemoryTracking=summary` and compare the total with `-Xmx`.

**Follow-ups to expect**
- *Where do static variables live?* Reference variables sit with the class metadata; the objects they point to are on the heap.
- *Where are strings interned?* On the heap since Java 7.

**60-second answer**
Heap for objects, a stack per thread, metaspace for class data in native memory, code cache for JIT output and extra native memory for buffers and threads. Process memory exceeds Xmx, which matters in containers.

**Further reading**
- [JVM memory troubleshooting](https://docs.oracle.com/en/java/javase/21/troubleshoot/troubleshooting-memory-leaks.html)

### Q117 [senior] Class loading and parent delegation: how does it work and when does it break?
qid: vector-java-117
tags: vector, jvm
objective: concept

**Start here: the concepts**
A class loader asks its parent to load a class first, and loads it itself only if the parent cannot. This keeps core classes authoritative.

**What the interviewer is checking**
Understanding behind `ClassNotFoundException`, `NoSuchMethodError` and duplicate-library problems.

**How I answer it**
- Hierarchy (Java 9+): bootstrap loader (core modules), platform loader, application (system) loader; application servers and frameworks add their own loaders.
- Phases: loading, linking (verify, prepare, resolve), initialisation (static initialisers).
- `ClassNotFoundException` is thrown on dynamic loading by name; `NoClassDefFoundError` when a class present at compile time is missing or failed to initialise at runtime.
- `NoSuchMethodError` or `IncompatibleClassChangeError` usually means two versions of a library on the classpath.
- Same class name loaded by two loaders makes two distinct types, which causes `ClassCastException` with identical-looking names.
- Spring Boot's fat JAR uses its own launcher with nested JAR loading; Gradle and Maven dependency conflict resolution decides which version ships.
- Diagnostics: `-verbose:class` or `-Xlog:class+load`, and `./gradlew dependencyInsight`.

**Trade-offs and what can go wrong**
Child-first loading (servlet containers) allows per-app versions but increases conflict risk. Leaking class loaders on redeploy causes metaspace growth.

**Practical check**
Put two versions of a library in the classpath and print the code source from `SomeClass.class.getProtectionDomain().getCodeSource()`.

**Follow-ups to expect**
- *Why is `java.lang.String` always the same?* The bootstrap loader loads it, and parent delegation prevents shadowing.
- *How do you find the source JAR of a class at runtime?* The code source approach above.

**60-second answer**
Loaders delegate to their parent first, then load. Conflicts show as NoSuchMethodError or ClassCastException; I find the duplicate with dependency insight and class-load logging, and resolve versions in the build.

**Further reading**
- [Class loaders and modules](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ClassLoader.html)

### Q118 [senior] Compare G1, ZGC and Parallel GC and say how you would choose and tune.
qid: vector-java-118
tags: vector, jvm, performance
objective: comparison

**Start here: the concepts**
Collectors trade throughput, pause time and memory overhead. G1 is the default since Java 9, ZGC targets very short pauses, Parallel targets throughput.

**What the interviewer is checking**
Evidence-driven tuning, not flag recitation.

**How I answer it**
- G1: region-based, mostly concurrent marking, mixed collections, pause-time goal `-XX:MaxGCPauseMillis` (default 200 ms); good general default.
- ZGC: concurrent, pauses typically under a millisecond independent of heap size; generational ZGC added in Java 21 (`-XX:+UseZGC -XX:+ZGenerational`, default mode in later releases); more CPU and memory overhead.
- Parallel: stop-the-world, maximises throughput for batch jobs.
- Serial for tiny containers.
- Tuning loop: enable GC logging (`-Xlog:gc*`), observe pause distribution, allocation rate and promotion; change one variable; compare.
- Most problems are allocation or retention problems in application code (large objects, caching, leaks), not collector choice.
- Containers: set `-XX:MaxRAMPercentage`, avoid heap sizes that starve native memory.

**Trade-offs and what can go wrong**
Cargo-cult flags from old blog posts can regress performance. Humongous allocations in G1 (objects over half a region) cause fragmentation and long pauses.

**Practical check**
Run the same allocation-heavy program under G1 and Parallel with GC logging and compare pause times and throughput.

**Follow-ups to expect**
- *Young versus old collections?* Minor collections reclaim short-lived objects quickly; mixed or full collections handle older ones.
- *What triggers a Full GC in G1?* Evacuation failure, concurrent mode failure or explicit calls.

**60-second answer**
G1 for general services, ZGC when tail latency matters on large heaps, Parallel for batch throughput. I read GC logs, change one setting at a time and look first for allocation or leak problems in code.

**Further reading**
- [ZGC (Java 21)](https://docs.oracle.com/en/java/javase/21/gctuning/z-garbage-collector.html)

### Q119 [senior] Capture and read a heap dump, a thread dump and a JFR recording: what does each tell you?
qid: vector-java-119
tags: vector, jvm, debugging
objective: debugging

**Start here: the concepts**
A heap dump is a snapshot of objects, a thread dump a snapshot of stacks and lock state, and a JFR recording a low-overhead timeline of events.

**What the interviewer is checking**
Tool fluency and matching tool to symptom.

**How I answer it**
- Memory growth or OOM: heap dump `jcmd <pid> GC.heap_dump file.hprof` (or on OOM with `-XX:+HeapDumpOnOutOfMemoryError`); open in Eclipse MAT or VisualVM; read the dominator tree and the path to GC roots.
- Hung or slow requests: thread dumps `jcmd <pid> Thread.print`, several seconds apart; look for BLOCKED, many threads in the same frame, a lock owner, pool threads waiting on a database.
- CPU, allocation and latency: `jcmd <pid> JFR.start duration=60s filename=rec.jfr`; open in JDK Mission Control to see hot methods, allocation outliers, GC and lock contention.
- Counters live: `jstat -gcutil`, `jcmd <pid> VM.flags`, `jcmd <pid> GC.class_histogram`.
- Heap dumps pause the JVM and contain sensitive data; handle and store them securely.
- In Kubernetes, ensure the dump path is on a volume that survives the container restart.

**Trade-offs and what can go wrong**
A single thread dump can mislead; take at least three. Large heaps produce multi-gigabyte dumps that need analysis machines with enough RAM.

**Practical check**
Leak objects into a static list in a demo, take a class histogram twice and see which class's count grows.

**Follow-ups to expect**
- *Heap dump versus histogram?* The histogram is a quick count by class; the dump gives retention paths.
- *Is JFR safe in production?* It is designed for low overhead; verify settings on your version.

**60-second answer**
Heap dump for retention and leaks, thread dumps for hangs and contention, JFR for CPU, allocation and latency timelines. I capture several samples and treat dumps as sensitive data.

**Further reading**
- [jcmd tool](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jcmd.html)

### Q120 [senior] Strong, soft, weak and phantom references: what are they for?
qid: vector-java-120
tags: vector, jvm
objective: concept

**Start here: the concepts**
Reachability strength decides when the GC may clear a reference: strong never, soft under memory pressure, weak at the next collection when only weakly reachable, phantom after finalisation for cleanup notification.

**What the interviewer is checking**
Realistic use cases rather than trivia.

**How I answer it**
- Strong: ordinary references; the object stays while reachable.
- Soft: memory-sensitive caches (behaviour is JVM-dependent; prefer a real cache library with size limits).
- Weak: canonicalising maps (`WeakHashMap`), listener registries that must not prevent collection, metadata associated with objects.
- Phantom with a `ReferenceQueue`: post-mortem cleanup of native resources, replaced in many cases by `java.lang.ref.Cleaner`.
- `WeakHashMap` holds keys weakly, values strongly: if the value references the key, the entry never clears.
- Do not rely on GC timing for correctness.

**Trade-offs and what can go wrong**
Soft-reference caches create unpredictable memory and latency behaviour. A `WeakHashMap` with interned or cached keys such as small `Integer` values never expires.

**Practical check**
Put an object in a `WeakHashMap`, drop strong references, call `System.gc()` in a demo and watch the entry disappear (demonstration only; do not rely on `System.gc()` in production).

**Follow-ups to expect**
- *Which reference for a bounded cache?* Neither; use a size-bounded cache (Caffeine) with eviction policy.
- *Why Cleaner over finalize?* Predictable registration, no resurrection, runs on a dedicated thread.

**60-second answer**
Strong keeps objects alive; soft yields under memory pressure; weak clears when only weakly reachable; phantom supports post-mortem cleanup. For caches I use a library with explicit size and expiry, and Cleaner instead of finalize.

**Further reading**
- [java.lang.ref package](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ref/package-summary.html)

### Q121 [senior] An API endpoint's p99 jumped from 200 ms to 3 s after a release. Walk through the investigation.
qid: vector-java-121
tags: vector, jvm, performance, debugging
objective: debugging

**Start here: the concepts**
Tail latency is usually waiting, not computing: a lock, a pool, a slow downstream, GC pauses or a changed query plan. Establish where time goes before changing anything.

**What the interviewer is checking**
Systematic reasoning with evidence at each step.

**How I answer it**
- Scope: which endpoints, instances and customers? Compare with the deploy time and the diff.
- Metrics: break down latency by stage (controller, service, database, downstream) using traces; check connection pool wait time, thread pool queue depth, GC pause and error/retry rates.
- Database: slow query log, `EXPLAIN` for new or changed queries; N+1 introduced by a new association fetch is a frequent culprit.
- Downstream: timeouts and retries can multiply latency; check for removed timeouts.
- JVM: GC logs, allocation rate, thread dumps showing waiting on a lock or connection.
- Reproduce on staging with realistic data volume; use a profiler or JFR.
- Mitigate first (roll back, feature-flag off), then fix and add a performance regression test and alert.

**Trade-offs and what can go wrong**
Averages hide tail behaviour; use percentiles and histograms. Fixing the wrong layer wastes time; measure first.

**Practical check**
Create a request that triggers a lazy N+1, observe p99 rise under 50 concurrent users, and fix with a fetch join.

**Follow-ups to expect**
- *Why is p99 worse than the average?* Queuing, GC and lock contention affect a minority of requests heavily.
- *Rollback or fix forward?* If impact is high and the cause unknown, roll back first.

**60-second answer**
Scope against the deploy, break latency down with traces, check pools, GC, queries and downstream calls, mitigate by rolling back or flagging off, then fix the cause and add a regression test and alert.

**Further reading**
- [Micrometer observability](https://docs.micrometer.io/micrometer/reference/)

### Q122 [senior] What are the JVM flags you would set for a containerised Spring Boot service?
qid: vector-java-122
tags: vector, jvm, docker
objective: design

**Start here: the concepts**
Modern JVMs read container limits. You still choose heap share, crash behaviour and diagnostics.

**What the interviewer is checking**
Operational knowledge that avoids OOM kills.

**How I answer it**
- `-XX:MaxRAMPercentage=70` (not a fixed `-Xmx` if the limit may change) leaving room for metaspace, threads, direct memory and the OS.
- `-XX:+ExitOnOutOfMemoryError` so the orchestrator restarts the container; optionally `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps`.
- GC logging: `-Xlog:gc*:file=/logs/gc.log:time,uptime:filecount=5,filesize=20m`.
- `-XX:+UseG1GC` is the default for multi-core containers; with fewer than two CPUs or 1792 MB, the JVM may choose Serial, so check the actual flags with `-XX:+PrintFlagsFinal`.
- Set CPU limits consistently; the JVM sizes thread pools from visible processors (`-XX:ActiveProcessorCount` if needed).
- Thread stack size and `-XX:MaxDirectMemorySize` if using Netty or NIO heavily.
- Spring Boot layered JARs and Cloud Native Buildpacks set sensible memory calculations automatically; verify output.

**Trade-offs and what can go wrong**
A very small heap increases GC frequency; a very large one risks the kernel OOM kill when native memory grows. Test under the real limit.

**Practical check**
Run a container with a 512 MB limit and print `Runtime.getRuntime().maxMemory()` with different `MaxRAMPercentage` values.

**Follow-ups to expect**
- *Why not set Xmx to the limit?* Native memory also counts against the container.
- *How do you know the cause of a container kill?* Exit code 137 and `OOMKilled` status versus a JVM OutOfMemoryError log.

**60-second answer**
Percentage-based heap sizing with headroom, exit on OOM, GC logging, optional heap dumps to a volume and verified CPU awareness. I confirm the effective flags and test under the real limit.

**Further reading**
- [Spring Boot container images](https://docs.spring.io/spring-boot/reference/packaging/container-images/index.html)
