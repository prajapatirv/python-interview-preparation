# Vector senior Java interview — rapid revision

These are hypothetical interview exercises. Use the spoken answer first, then work through the example and follow-up. The source links identify the relevant API or framework documentation.

### Q1 [senior] A lookup fails after a course key was renamed. Where did HashMap put the entry?
qid: vector-java-001
tags: vector, collections

**Start here: the concepts**
A bucket groups candidate entries. A key’s equality fields define its identity, which must stay stable while the key is stored.

**60-second answer**
A HashMap uses a key’s hash to select a bucket and equality to identify an entry within it. Changing a field used by hashCode after insertion can send a lookup to a different bucket. Use an immutable identifier for the key.

**Practical check**
Insert a key for course 7 and rename its display title. If identity uses only course ID, lookup still succeeds. If title participates in the hash, iteration can still show an entry that get() misses.

**Follow-ups to expect**
- *Would resizing repair the key?* No reliable repair follows from resizing. Rebuild from stable identifiers and fix the key contract.

**Further reading**
- [Related Java answer in Coach](#/java/q/9423eabb2581)
- [Collections reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html)

### Q2 [senior] Two requests initialize an expensive catalogue. How would you publish one instance safely?
qid: vector-java-002
tags: vector, patterns

**Start here: the concepts**
Publication is the point where another thread can see a constructed object. Lazy initialization delays that work until the first use.

**60-second answer**
For lazy process-local initialization I prefer a static holder class. JVM class initialization safely publishes its instance. With double-checked locking the reference must be volatile, and the second null check belongs inside the synchronized block.

**Practical check**
Pause both callers after the first null check. The first constructs the instance. The second acquires the monitor, checks again and reuses it.

**Follow-ups to expect**
- *Will this run once across four pods?* Each class loader has its own static state. For a cluster-wide business effect use durable coordination or a uniqueness constraint.

**Further reading**
- [Related Java answer in Coach](#/java/q/b87b631c8ef7)
- [Patterns reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)

### Q3 [senior] Two independently decoded enrollment keys represent the same learner and course. What must a Set do?
qid: vector-java-003
tags: vector, core-java

**Start here: the concepts**
Business identity answers whether two objects stand for the same enrollment. Java object identity answers whether two references point to the same object.

**60-second answer**
Define equals and hashCode from the same immutable identity fields, including tenant when IDs are tenant-local. Hash equality narrows the search. Equality decides whether the second value is a duplicate.

**Practical check**
Insert (A,7,2) twice, then (B,7,2). Expect two entries. Test with distinct object instances so reference equality cannot accidentally pass.

**Follow-ups to expect**
- *Can different keys have the same hash?* Yes. A legal collision can increase lookup work without merging unequal keys.

**Further reading**
- [Related Java answer in Coach](#/java/q/9423eabb2581)
- [Core Java reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html)

### Q4 [senior] Why can two successful ConcurrentHashMap updates still lose a completion count?
qid: vector-java-004
tags: vector, collections

**Start here: the concepts**
A thread-safe collection protects its operations. Your algorithm may still need several operations to act as one.

**60-second answer**
Individual get and put calls are thread-safe. A read, increment and write across two calls is a compound operation. Use merge(key, 1, Integer::sum) for an atomic per-key increment.

**Practical check**
Both threads read 8 and write 9. Two merge operations instead finish at 10. Keep the mapping function short and free from blocking calls.

**Follow-ups to expect**
- *Does this make a two-key transfer atomic?* No. Use a common lock or a transactional store for an invariant spanning keys.

**Further reading**
- [Related Java answer in Coach](#/java/q/35457e7bc15c)
- [Collections reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)

### Q5 [senior] A shutdown flag works but a volatile counter misses updates. Which primitive fits each?
qid: vector-java-005
tags: vector, concurrency

**Start here: the concepts**
Visibility determines which writes another thread can observe. Atomicity determines whether competing operations can interleave.

**60-second answer**
A volatile flag publishes changes across threads. Incrementing a counter also reads and writes, so use AtomicInteger for a single counter. Use synchronized for a compound invariant or ReentrantLock when timed or interruptible acquisition is needed.

**Practical check**
Two increments read 10 before either writes. Both write 11. Compare with incrementAndGet(), which accounts for both increments.

**Follow-ups to expect**
- *When do you unlock ReentrantLock?* After a successful acquisition, use finally so exceptions cannot strand the lock.

**Further reading**
- [Related Java answer in Coach](#/java/q/7546df4af411)
- [Concurrency reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)

### Q6 [senior] A report executor has 80 workers and only 12 database connections. Would adding threads help?
qid: vector-java-006
tags: vector, concurrency

**Start here: the concepts**
The executor limits how many tasks can run. The connection pool limits how many database sessions those tasks can use at once.

**60-second answer**
Measure queue wait, active workers, connection wait and database latency separately. More workers can increase contention at a saturated database. Bound concurrent database work and the executor queue, then define what callers see on overload.

**Practical check**
If most of the 80 workers wait for 12 connections, shorten transactions or reduce work per query. Load-test throughput and tail latency with realistic query times.

**Follow-ups to expect**
- *Why avoid an unbounded queue?* It converts overload into growing memory use and requests that may expire before execution.

**Further reading**
- [Related Java answer in Coach](#/java/q/c9cc3b5b0fb2)
- [Concurrency reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)

### Q7 [senior] A checked exception escapes checkout after the first database write. What survives?
qid: vector-java-007
tags: vector, exceptions

**Start here: the concepts**
A checked exception must be caught or declared. A rollback rule determines what the transaction manager does when that exception crosses its boundary.

**60-second answer**
Java’s checked exception contract governs callers. Spring’s rollback rules govern the transaction. With default imperative rules an escaping checked exception can allow commit. Configure a specific rollbackFor when that failure must undo the write.

**Practical check**
Call the proxied service, trigger the checked exception, then inspect the row from a fresh transaction. Repeat with the rollback rule enabled.

**Follow-ups to expect**
- *What if the exception was caught inside the method?* The interceptor cannot apply an exception rule to a swallowed error. An already rollback-only transaction can still fail at commit.

**Further reading**
- [Related Java answer in Coach](#/java/q/7338dc63a66d)
- [Exceptions reference](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)

### Q8 [senior] How would you count distinct course completions per department from nested employee records?
qid: vector-java-008
tags: vector, modern-java

**Start here: the concepts**
One learner can produce many completion records. Flattening turns nested collections into a sequence that can be grouped or reduced.

**60-second answer**
Use flatMap to turn each employee’s completions into department and completion-key pairs. Deduplicate using the business identity, then collect counts by department. Use map when each input produces one result, reduce for associative accumulation and collect for a structured result.

**Practical check**
Two employees in Sales both finish Java. Counting distinct courses gives one; counting distinct learner-course completions gives two. State which result the interviewer wants before coding.

**Follow-ups to expect**
- *Would parallelStream make this faster?* Benchmark representative data. Avoid shared mutable accumulators and include the cost of combining results.

**Further reading**
- [Related Java answer in Coach](#/java/q/e476a2e23a0d)
- [Modern Java reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/package-summary.html)

### Q9 [senior] Which dependencies are available during construction and which advice runs during initialization?
qid: vector-java-009
tags: vector, spring-core

**Start here: the concepts**
Dependency injection supplies an object with its collaborators. A lifecycle callback runs at a specified point during bean creation.

**60-second answer**
Spring resolves constructor arguments before constructing the bean. Remaining field and setter injection precede initialization callbacks. A self-call from PostConstruct bypasses transactional proxy advice. Delegate work through an initialized collaborator when it needs a transaction.

**Practical check**
Compare this.loadCatalogue() in initialization with a call to an injected transactional loader. Verify database effects rather than relying on the presence of an annotation.

**Follow-ups to expect**
- *Why prefer constructor injection here?* It makes required collaborators visible and lets a unit test construct the service directly.

**Further reading**
- [Related Java answer in Coach](#/java/q/1f08f29c3a90)
- [Spring Core reference](https://docs.spring.io/spring-framework/reference/core/beans/factory-nature.html)

### Q10 [senior] Trace a malformed JSON request that never reaches the controller.
qid: vector-java-010
tags: vector, spring-mvc

**Start here: the concepts**
A handler maps a request to application code. A converter reads or writes its body, and can fail before application code runs.

**60-second answer**
Servlet filters run before MVC dispatch. DispatcherServlet obtains a handler and adapter; argument resolution and a message converter read the request body before method invocation. A conversion failure can be handled by an MVC exception resolver.

**Practical check**
Send truncated JSON to an authenticated endpoint. Assert the expected 400 contract and verify the service was never called. Repeat with well-formed JSON that violates validation.

**Follow-ups to expect**
- *Where is the response body written?* The return-value handler uses a suitable message converter for a response-body method.

**Further reading**
- [Related Java answer in Coach](#/java/q/ca62a684df85)
- [Spring MVC reference](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet.html)

### Q11 [senior] A Boot process starts its web server but the readiness check never passes. Where do you look?
qid: vector-java-011
tags: vector, spring-boot

**Start here: the concepts**
Listening on a port means the server accepts connections. Readiness indicates whether the application should receive normal traffic.

**60-second answer**
Separate context refresh from application readiness. SpringApplication prepares the environment, creates and refreshes the context, then invokes runners. A blocked runner can delay readiness even after the server starts listening.

**Practical check**
Compare timestamps for port binding, runner entry, runner exit and ApplicationReadyEvent. Give external calls explicit timeouts and check how readiness is reported.

**Follow-ups to expect**
- *Should a slow dependency always fail liveness?* A shared dependency failure can restart every replica. Decide readiness and liveness independently.

**Further reading**
- [Related Java answer in Coach](#/java/q/1f08f29c3a90)
- [Spring Boot reference](https://docs.spring.io/spring-boot/reference/features/spring-application.html)

### Q12 [senior] Why did adding a custom bean change Boot’s choice of implementation?
qid: vector-java-012
tags: vector, spring-boot

**Start here: the concepts**
A conditional bean definition is a default that applies only when its prerequisites hold in the current application context.

**60-second answer**
Auto-configuration evaluates conditions such as class availability, properties and existing beans. A configuration guarded by ConditionalOnMissingBean can back off when the application supplies its own matching bean.

**Practical check**
Inspect the condition evaluation report for the exact configuration and bean type. Compare application contexts with and without the custom bean using a focused context test.

**Follow-ups to expect**
- *Does enabling debug logging fix it?* It reveals why a condition matched. Fix the configuration or dependency responsible.

**Further reading**
- [Related Java answer in Coach](#/java/q/dcd8920dc6f6)
- [Spring Boot reference](https://docs.spring.io/spring-boot/reference/using/auto-configuration.html)

### Q13 [senior] A controller compiled successfully but every request gives 404 after a package move. Why?
qid: vector-java-013
tags: vector, spring-boot

**Start here: the concepts**
Component scanning discovers annotated classes under selected packages. Request mappings are registered from the controller beans it discovers.

**60-second answer**
SpringBootApplication combines configuration, component scanning and auto-configuration. Its package normally anchors component scanning. A controller moved outside that tree can disappear from the registered mappings.

**Practical check**
Inspect registered mappings and whether the controller bean exists. Move the application class to a common root or deliberately configure the scan boundary; then test the actual path.

**Follow-ups to expect**
- *Will scanning more packages always fix a 404?* A registered handler can still have a different path, method, servlet prefix or content constraint. Inspect mappings first.

**Further reading**
- [Related Java answer in Coach](#/java/q/5971c9f60f2e)
- [Spring Boot reference](https://docs.spring.io/spring-boot/reference/using/auto-configuration.html)

### Q14 [senior] Why did the audit row roll back despite REQUIRES_NEW on the audit method?
qid: vector-java-014
tags: vector, spring-core

**Start here: the concepts**
A proxy intercepts a call crossing into a bean. A direct call on this stays inside the target object.

**60-second answer**
In proxy mode an internal this.audit() call bypasses the transaction interceptor. If an outer transaction exists the write can join that transaction. Put the independent audit write on a collaborator and call it through its proxy.

**Practical check**
Force the outer operation to fail after the audit write. Read in a new transaction and compare self-call versus collaborator. Also account for the second connection required while the outer transaction is suspended.

**Follow-ups to expect**
- *Does this work for email sends?* A database rollback cannot recall an email. Persist delivery intent and design retries separately.

**Further reading**
- [Related Java answer in Coach](#/java/q/696d704ef4b8)
- [Spring Core reference](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)

### Q15 [senior] Where would you put request correlation, controller timing and service transaction advice?
qid: vector-java-015
tags: vector, spring-mvc

**Start here: the concepts**
Filters surround servlet processing. MVC interceptors surround handler execution. AOP advice surrounds matched method calls.

**60-second answer**
Use a servlet filter for a correlation ID that should cover requests before handler selection. Use an MVC interceptor for handler-aware timing. Apply transactional advice to the business service so non-HTTP callers share the same boundary.

**Practical check**
Trace a rejected request, a successful controller call and a scheduled service call. Each reaches a different subset of those hooks. Clear thread-local logging state when the request finishes.

**Follow-ups to expect**
- *Can an MVC interceptor time a request rejected earlier by a security filter?* No. Instrument the filter or server boundary for that case.

**Further reading**
- [Related Java answer in Coach](#/java/q/31d79c3cd490)
- [Spring MVC reference](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet.html)

### Q16 [senior] A signed access token yields 401 for one request and a valid token yields 403 for another. How do you distinguish them?
qid: vector-java-016
tags: vector, spring-security

**Start here: the concepts**
Authentication establishes who made a request. Authorization decides whether that principal can act on the particular resource.

**60-second answer**
For a resource server check the matching SecurityFilterChain, token signature and trusted key, issuer, validity window and expected audience configuration. A valid identity may still lack the authority required for the action.

**Practical check**
Test expired, wrong-audience, valid-but-insufficient-scope and allowed tokens. Check tenant authorization at the resource boundary, even when the scope matches.

**Follow-ups to expect**
- *Can you trust a tenant ID supplied only in a request header?* Derive or validate tenant access against the authenticated principal before accessing records.

**Further reading**
- [Related Java answer in Coach](#/java/q/461c26a918d5)
- [Spring Security reference](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)

### Q17 [senior] After merging a detached course, changing its old object does nothing. Why?
qid: vector-java-017
tags: vector, persistence

**Start here: the concepts**
A persistence context is the set of entity instances a manager currently tracks. A detached Java object can still hold data after it leaves that context.

**60-second answer**
A persistence context tracks managed instances. merge copies state into a managed instance and returns it. The detached argument stays detached. Update the managed return value inside the transaction.

**Practical check**
Compare entityManager.contains(detached) with contains(merged). Flush, roll back and reread in a new context to distinguish SQL execution from commit.

**Follow-ups to expect**
- *Must you call save after changing a managed entity?* With an active writable transaction and dirty checking, changes can flush without an extra save.

**Further reading**
- [Related Java answer in Coach](#/java/q/4e979f85cabb)
- [Persistence reference](https://docs.jboss.org/hibernate/orm/6.6/userguide/html_single/Hibernate_User_Guide.html)

### Q18 [senior] The course list takes 51 SQL queries for 50 courses. How do you fix it without breaking paging?
qid: vector-java-018
tags: vector, persistence

**Start here: the concepts**
N+1 describes an access pattern: one query for the parent list and additional queries as each parent is traversed.

**60-second answer**
Capture SQL counts with multiple parents. Loading each lazy association while mapping the response commonly produces one initial query plus one per parent. Choose a DTO projection, batch fetching or a deliberate fetch plan for the view.

**Practical check**
For paginated parents with collections, page parent IDs in deterministic order and load details for those IDs separately. Reassemble in page order and measure query count and row amplification.

**Follow-ups to expect**
- *Why avoid making every association eager?* An eager requirement can still produce secondary selects and fetch unnecessary data on other routes.

**Further reading**
- [Related Java answer in Coach](#/java/q/fde3bb7dba88)
- [Persistence reference](https://docs.jboss.org/hibernate/orm/6.6/userguide/html_single/Hibernate_User_Guide.html)

### Q19 [senior] Why does a second transaction issue SQL for an entity just read in the first?
qid: vector-java-019
tags: vector, persistence

**Start here: the concepts**
A persistence context can reuse the same managed object. Sharing entity data across separate contexts requires a different cache.

**60-second answer**
The first-level cache belongs to a persistence context. A new context has its own identity map. A second-level cache can share eligible entity state across contexts when configured. Query-result caching is a separate decision.

**Practical check**
Read the same ID twice in one context, then clear it and repeat. Check SQL and cache statistics rather than inferring caching solely from response time.

**Follow-ups to expect**
- *Would you cache each learner’s progress by course ID alone?* No. The key must distinguish the learner and tenant, and freshness requirements govern invalidation.

**Further reading**
- [Related Java answer in Coach](#/java/q/18c25cee96f1)
- [Persistence reference](https://docs.jboss.org/hibernate/orm/6.6/userguide/html_single/Hibernate_User_Guide.html)

### Q20 [senior] The enrollment POST timed out after the database committed. How can the caller retry safely?
qid: vector-java-020
tags: vector, microservices

**Start here: the concepts**
An idempotency key identifies a caller’s logical operation across attempts. A transport retry can arrive after the first attempt has succeeded.

**60-second answer**
Use a stable idempotency key scoped to tenant and operation. Store the key, request fingerprint and durable result atomically with enrollment. A repeat with the same payload returns the recorded outcome; a conflicting reuse is rejected.

**Practical check**
Race two requests with the same key. Expect one enrollment and consistent responses. Crash after commit but before the response, then retry. Publish notification intent transactionally when needed.

**Follow-ups to expect**
- *Can a timeout prove the operation failed?* No. The server may have committed before the response was lost.

**Further reading**
- [Related Java answer in Coach](#/java/q/fd58b1f8914f)
- [Microservices reference](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

### Q21 [senior] How would you index a tenant’s overdue assignments without slowing every write unnecessarily?
qid: vector-java-021
tags: vector, mysql

**Start here: the concepts**
A composite index orders rows by successive columns. Its leading columns determine which ranges the engine can seek efficiently.

**60-second answer**
Start with the actual predicate and order. For WHERE tenant_id=? AND status=? ORDER BY due_at,id LIMIT 50, consider (tenant_id,status,due_at,id). Check the plan and representative data before adding it.

**Practical check**
Compare rows examined, sort work and latency before and after. Include a high-volume tenant. The extra index costs storage and maintenance on every affected write.

**Follow-ups to expect**
- *Can this index also serve a global scan ordered only by due_at?* Its leading tenant and status columns change the ordering. Check the separate query shape independently.

**Further reading**
- [MySQL reference](https://dev.mysql.com/doc/refman/8.0/en/explain.html)

### Q22 [senior] Which tests would convince you a Spring Boot authorization change preserved the API contract?
qid: vector-java-022
tags: vector, testing

**Start here: the concepts**
A test slice loads a selected part of the framework. A full integration test exercises the configuration and collaborators that the slice replaces.

**60-second answer**
Separate service-rule tests, MVC slice tests and full integration tests. Use Mockito to isolate the controller’s collaborator and MockMvc to assert status, JSON and error shape. Use a configured security chain and real persistence integration to cover wiring.

**Practical check**
Test one allowed request, one authenticated but forbidden request, malformed input and duplicate enrollment. In rejected cases verify the service side effect did not occur.

**Follow-ups to expect**
- *What can a mocked service never establish?* It cannot prove database uniqueness, transaction rollback or that deployed security configuration matches the slice.

**Further reading**
- [Related Java answer in Coach](#/java/q/aa4712f473ed)
- [Testing reference](https://docs.junit.org/5.11.0/user-guide/)

### Q23 [senior] How would you migrate a Java 8 Boot 2 service to Java 17 and Boot 3 while keeping clients working?
qid: vector-java-023
tags: vector, migration

**Start here: the concepts**
A characterization test records behavior that clients rely on today. It provides a baseline for comparing the migrated application.

**60-second answer**
Inventory the JDK, plugins, dependencies and external contracts. Establish characterization tests on the old app. Follow the Boot 3 migration guide, including Java 17 and the affected Jakarta EE package changes. Upgrade in reversible steps.

**Practical check**
Replay representative success and failure requests against both versions. Compare statuses, headers, JSON, validation and database effects. Keep schema changes compatible while both binaries can run.

**Follow-ups to expect**
- *Should every javax import be rewritten?* No. Determine which API moved to Jakarta EE; Java SE packages such as javax.sql remain.

**Further reading**
- [Related Java answer in Coach](#/java/q/2abdbc45d5b2)
- [Migration reference](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.0-Migration-Guide)

### Q24 [senior] The Gradle build succeeds locally but the rewritten REST API fails in CI. What do you compare?
qid: vector-java-024
tags: vector, migration

**Start here: the concepts**
The wrapper selects a Gradle distribution. The JVM running Gradle and the Java toolchain compiling the project can have different compatibility requirements.

**60-second answer**
Check the committed wrapper, Gradle runtime JVM, compilation toolchain and resolved dependency graph. Then distinguish build incompatibility from a behavior regression by exercising the same contract tests against the produced artifact.

**Practical check**
Run the wrapper version and dependencyInsight for the failing runtime dependency. Align CI with the supported JVM and wrapper combination. Promote the same tested artifact through environments.

**Follow-ups to expect**
- *What makes rollback practical?* Keep the previous artifact and backward-compatible schema, and define the error or latency signal that triggers rollback.

**Further reading**
- [Related Java answer in Coach](#/java/q/3850a84da88c)
- [Migration reference](https://docs.gradle.org/current/userguide/gradle_wrapper.html)

### Q25 [senior] How would you use Claude to help rewrite an endpoint and demonstrate that the rewrite is safe?
qid: vector-java-025
tags: vector, ai-engineering

**Start here: the concepts**
An evaluation case pairs a realistic input with an expected outcome. A change can compile and still violate a contract or expose the wrong data.

**60-second answer**
Give the assistant a bounded change and sanitized examples. Define acceptance tests before reviewing generated code. Independently inspect the diff for altered validation, authorization, queries and error semantics. Describe personal results only when you can substantiate them.

**Practical check**
Use a synthetic request corpus with valid, invalid and cross-tenant cases. Run the same cases on old and new builds. Record regressions, review decisions and the final diff.

**Follow-ups to expect**
- *What would you tell an interviewer if the assistant suggested a plausible but obsolete API?* Explain how you checked the dependency version, read the official API, compiled the change and tested the behavior.

**Further reading**
- [Related Java answer in Coach](#/java/q/597c4abb63c6)
- [AI engineering reference](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
