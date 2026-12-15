# Module 05 — Exception handling (P0)

Hypothetical interview exercises. Documentation: [Exceptions tutorial](https://docs.oracle.com/javase/tutorial/essential/exceptions/index.html) · [Spring MVC exception handling](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-exceptionhandler.html).

### Q95 [senior] Explain try/catch/finally flow, including what happens when both try and finally return or throw.
qid: vector-java-095
tags: vector, exceptions
objective: concept

**Start here: the concepts**
`finally` runs after the try (and a matching catch) completes, whether normally or exceptionally. It can override the outcome if it itself returns or throws.

**What the interviewer is checking**
Output-prediction precision and awareness of the swallowed-exception trap.

**How I answer it**
- `try { return 1; } finally { x = 2; }` returns 1: the return value is computed before finally runs; later assignments to a primitive local do not change it.
- `try { throw A; } finally { return 2; }` returns 2 and silently discards A.
- `try { throw A; } finally { throw B; }` propagates B; A is lost (unless you add it as suppressed).
- If the try returns a mutable object, changes made in finally are visible through that reference.
- `finally` does not run if the JVM exits (`System.exit`), the thread is killed or the machine fails.
- Catch order matters: more specific before more general; the compiler rejects unreachable catches.
- Multi-catch (`catch (A | B e)`) requires unrelated types and makes `e` effectively final.

**Trade-offs and what can go wrong**
Never return or throw from finally in production code; it masks failures. Use try-with-resources to close resources.

**Practical check**
Write three methods covering the cases above and predict, then run. The repository's exception example deliberately shows the return-in-finally warning.

**Follow-ups to expect**
- *Can finally change the thrown exception?* Yes, by throwing another; prefer suppressed exceptions.
- *Does a catch block run for `Error`?* Only if it catches `Error` or `Throwable`; usually it should not.

**60-second answer**
Finally always runs on normal and exceptional exit, except for JVM termination. A return or throw inside finally overrides the earlier outcome and hides exceptions, so I avoid it and use try-with-resources.

**Further reading**
- [The finally block](https://docs.oracle.com/javase/tutorial/essential/exceptions/finally.html)

### Q96 [senior] try-with-resources and suppressed exceptions: what is the close order and what if close fails too?
qid: vector-java-096
tags: vector, exceptions
objective: concept

**Start here: the concepts**
Any `AutoCloseable` declared in the try header is closed automatically in reverse order. If both the body and `close()` throw, the body exception is primary and close failures are attached as suppressed.

**What the interviewer is checking**
Knowledge of the fix to the old finally-masks-exception problem.

**How I answer it**
- Resources close in reverse declaration order, before any catch or finally block runs.
- If the body throws A and close throws B, A propagates and `A.getSuppressed()` contains B.
- If only close throws, that exception propagates.
- Resources must be effectively final variables or declared in the header (Java 9 allows existing effectively final variables).
- Initialisation failure of a later resource closes the earlier ones.
- JDBC: wrap `Connection`, `PreparedStatement` and `ResultSet` in one try-with-resources so they close in the right order.
- Implement `AutoCloseable.close()` as idempotent and have it not throw where possible.

**Trade-offs and what can go wrong**
A `close()` that blocks or does network I/O can hang the caller. Wrapping streams (`new BufferedReader(new FileReader(...))`) in one header line is fine, but constructing the inner resource outside could leak if the outer constructor throws.

**Practical check**
Create two resources that print on close and one that throws; run the body failing and verify the order and suppressed list.

**Follow-ups to expect**
- *Does it work with a null resource?* Yes, null resources are skipped.
- *Where do suppressed exceptions show in logs?* Logging frameworks print them under "Suppressed:".

**60-second answer**
Try-with-resources closes in reverse order and keeps the body's exception primary, attaching close failures as suppressed. It replaces fragile nested finally blocks.

**Further reading**
- [try-with-resources](https://docs.oracle.com/javase/tutorial/essential/exceptions/tryResourceClose.html)

### Q97 [senior] Design a custom exception hierarchy for an enrollment API and decide checked versus unchecked.
qid: vector-java-097
tags: vector, exceptions, design
objective: design

**Start here: the concepts**
A small hierarchy of domain exceptions, carrying useful context, lets one boundary translate them to stable error responses.

**What the interviewer is checking**
Pragmatic hierarchy depth, cause preservation and mapping to HTTP semantics.

**How I answer it**
- Base: `abstract class DomainException extends RuntimeException` with an error code and safe message.
- Specifics: `NotFoundException` (404), `ConflictException` such as `DuplicateEnrollmentException` (409), `ValidationException` (400/422), `ForbiddenException` (403).
- Technical failures (database down, partner timeout) stay as infrastructure exceptions, mapped to 503 or 502 and not leaked verbatim.
- Include identifiers in the message for logs, but keep client messages safe (no SQL, no stack traces, no personal data).
- Provide constructors accepting a `cause`; never lose the original exception.
- Unchecked for these because Spring rolls back on unchecked by default and callers rarely recover locally.
- Avoid one exception class per error code; use a code field.

**Trade-offs and what can go wrong**
Too many classes bloat the codebase; too few lose meaning. Checked domain exceptions force every layer to declare them and push people towards catch-and-wrap noise.

**Practical check**
Throw `DuplicateEnrollmentException` from a service and assert a controller test returns 409 with the standard error body.

**Follow-ups to expect**
- *Where do you log?* Once, at the boundary, with the correlation ID; not at every layer.
- *Should exceptions carry HTTP codes?* Better to map in the advice so the domain stays web-agnostic.

**60-second answer**
A small unchecked hierarchy with codes and causes, domain exceptions kept web-agnostic, technical failures distinguished, and one advice that maps them to HTTP with safe messages.

**Further reading**
- [@ControllerAdvice](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-advice.html)

### Q98 [senior] Build a consistent REST error contract with `@ControllerAdvice` and `ProblemDetail`.
qid: vector-java-098
tags: vector, exceptions, spring, rest
objective: design

**Start here: the concepts**
One advice class converts exceptions into a standard error payload. Spring 6 / Boot 3 supports RFC 7807-style `ProblemDetail` directly.

**What the interviewer is checking**
Consistency, safety and awareness of version support.

**How I answer it**
- `@RestControllerAdvice` with `@ExceptionHandler` methods per exception type, returning `ProblemDetail` (Spring 6+) or a custom `ErrorResponse` record in older versions.
- Fields: type, title, status, detail, instance, plus extension members such as `code`, `traceId` and per-field `errors`.
- `MethodArgumentNotValidException` yields 400 with field errors; map `ConstraintViolationException`, `HttpMessageNotReadableException` (malformed JSON) and `DataIntegrityViolationException` (often 409).
- Extending `ResponseEntityExceptionHandler` handles standard MVC exceptions consistently; enable `spring.mvc.problemdetails.enabled=true` in Boot 3 for the defaults.
- Add a catch-all handler for `Exception` returning 500 with a generic message and a trace ID; log the stack trace with that ID.
- Never include stack traces or SQL in responses; ensure error responses for security failures (401, 403) follow the same contract through custom entry point and access-denied handlers.

**Trade-offs and what can go wrong**
Handler precedence: the most specific type wins, and local controller handlers override advice. Errors from filters occur before MVC, so advice does not catch them.

**Practical check**
Write MockMvc tests for 400 (bad body), 404, 409 and 500 asserting the same JSON shape and no stack trace in the body.

**Follow-ups to expect**
- *Why does a 401 from a filter not use my advice?* It is thrown in the filter chain, outside DispatcherServlet.
- *How do clients correlate?* The `traceId` appears in both the body and logs.

**60-second answer**
One @RestControllerAdvice returns ProblemDetail or a standard error record with a code and trace ID, covers validation, malformed JSON, conflicts and a catch-all, and security errors follow the same shape through their own handlers.

**Further reading**
- [Error responses (ProblemDetail)](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-rest-exceptions.html)

### Q99 [senior] Spring `@Transactional` rollback rules: which exceptions roll back, and what are the traps?
qid: vector-java-099
tags: vector, exceptions, spring, transactions
objective: concept

**Start here: the concepts**
By default Spring rolls back on `RuntimeException` and `Error`, not on checked exceptions.

**What the interviewer is checking**
A very common interview probe linking exception design to data integrity.

**How I answer it**
- Checked exception thrown from a transactional method: the transaction commits unless configured: `@Transactional(rollbackFor = Exception.class)`.
- `noRollbackFor` lets chosen runtime exceptions commit.
- Catching the exception inside the method and swallowing it makes the proxy see normal completion, so it commits.
- Exception thrown in a nested call to another transactional bean marks the shared transaction rollback-only; the outer commit then throws `UnexpectedRollbackException`, even if the outer code caught the inner exception.
- `REQUIRES_NEW` runs in a separate transaction so its commit is independent (see Q14).
- Programmatic: `TransactionAspectSupport.currentTransactionStatus().setRollbackOnly()`.
- Rollback happens when the exception leaves the proxy, which also requires the call to go through the proxy.

**Trade-offs and what can go wrong**
Blanket `rollbackFor = Exception.class` changes semantics for business exceptions meant to commit. Documented per class is clearer than scattered attributes.

**Practical check**
Throw a checked `IOException` after a save and confirm the row persists. Add `rollbackFor` and confirm it rolls back.

**Follow-ups to expect**
- *Why `UnexpectedRollbackException`?* The inner participation marked the whole transaction rollback-only.
- *Should the controller be transactional?* No; place it on the service boundary.

**60-second answer**
Unchecked exceptions and errors roll back, checked ones commit by default, swallowing an exception also commits, and an inner failure can mark the whole transaction rollback-only. I set rollbackFor deliberately and test it.

**Further reading**
- [Rolling back a declarative transaction](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/rolling-back.html)

### Q100 [senior] Exceptions in lambdas, streams and async code: how do you handle them?
qid: vector-java-100
tags: vector, exceptions, streams
objective: coding

**Start here: the concepts**
Standard functional interfaces do not declare checked exceptions, and asynchronous code reports failure through its result object, not the calling stack.

**What the interviewer is checking**
Practical patterns instead of try/catch noise.

**How I answer it**
- Lambda that calls a method throwing a checked exception: wrap into an unchecked exception inside a small helper, or define a functional interface with `throws` and an adapter.
- Prefer a total function: return a result object (`Result<T>` or `Optional`) so a stream can continue and report failures at the end.
- In `map` steps, decide the policy: fail fast, skip and log, or collect failures; never swallow silently.
- `CompletableFuture`: exceptions wrap in `CompletionException`; use `handle` or `exceptionally`; remember unobserved failures vanish.
- `ExecutorService.submit` stores the exception in the Future; `execute` sends it to the thread's uncaught handler.
- Scheduled tasks: an exception thrown from a `scheduleAtFixedRate` task cancels later runs; catch inside the task.
- Spring `@Async void` needs an `AsyncUncaughtExceptionHandler`.

**Trade-offs and what can go wrong**
Wrapping everything in `RuntimeException` loses type information; use a specific wrapper that preserves the cause. Parallel streams may surface any one of several exceptions.

**Practical check**
Process 10 IDs where two fail and produce a report of successes and failures without stopping the batch.

**Follow-ups to expect**
- *Why does a scheduled job suddenly stop?* An uncaught exception cancels subsequent executions of a fixed-rate task.
- *How do you find lost async errors?* Add handlers, logs and a failure metric.

**60-second answer**
I wrap checked exceptions deliberately, model per-item results so batches report failures, handle futures with handle or exceptionally, and catch inside scheduled tasks so they keep running.

**Further reading**
- [CompletableFuture exception handling](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html)

### Q101 [senior] How do you stop sensitive data leaking through exceptions and logs?
qid: vector-java-101
tags: vector, exceptions, security
objective: design

**Start here: the concepts**
Exception messages and stack traces flow to logs, monitoring tools and sometimes to API clients. They may contain SQL, personal data, tokens or internal paths.

**What the interviewer is checking**
Security thinking within exception handling, and the OWASP "security misconfiguration" link.

**How I answer it**
- Client responses: generic message plus an error code and trace ID; never the stack trace, SQL, class names or file paths (`server.error.include-stacktrace=never`, `include-message=never` as Boot settings).
- Logs: log the exception with its stack once, with the trace ID; do not log request bodies containing passwords, tokens or personal data; mask known fields.
- Do not put secrets into exception messages (for example connection strings with passwords).
- Database exceptions can echo values; translate them (`DataIntegrityViolationException`) to a neutral message.
- Authentication failures use one message for unknown user and wrong password, to avoid account enumeration.
- Restrict log access, set retention and treat logs as sensitive data.
- Validate this with tests asserting the response body of failures.

**Trade-offs and what can go wrong**
Too little detail slows diagnosis; solve it with the trace ID linking the safe client message to the full server log. Debug logging enabled in production can leak payloads.

**Practical check**
Trigger a unique-constraint violation and an authentication failure; assert neither response contains SQL text, stack frames or whether the username exists.

**Follow-ups to expect**
- *Should 500 responses say what failed?* No, a generic message with an ID.
- *Where do you redact?* At the logging layer with a masking filter and in serializers via `@JsonIgnore` or DTOs.

**60-second answer**
Clients get a safe message, code and trace ID; the full details stay in access-controlled logs with masking. I test error bodies for leaks and use identical messages for login failures.

**Further reading**
- [OWASP error handling cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html)

### Q102 [senior] Retry, timeout and exception translation for a flaky partner API: how do you design the failure handling?
qid: vector-java-102
tags: vector, exceptions, resilience
objective: design

**Start here: the concepts**
Retry only transient failures, bound total time, and translate partner errors into domain exceptions so callers do not depend on the vendor's types.

**What the interviewer is checking**
Judgement about idempotency and retry storms.

**How I answer it**
- Classify: network timeout, 502/503/504 and 429 may be transient; 400, 401, 404 and validation errors are not retried.
- Set connect and read timeouts explicitly; the total budget includes retries.
- Exponential back-off with jitter; limit attempts; honour `Retry-After`.
- Retry only idempotent operations, or send an idempotency key so a duplicate request is harmless.
- Circuit breaker opens after a failure rate threshold so a failing partner is not hammered; a bulkhead limits concurrency to it.
- Translate: catch the client library's exceptions in an adapter and throw `PartnerUnavailableException` or `PartnerRejectedException`; keep the cause.
- Spring options: Resilience4j annotations or Spring Retry (`@Retryable`); order matters when combined (retry inside circuit breaker, typically).

**Trade-offs and what can go wrong**
Retries multiply load during an outage; budgets and jitter matter. Retrying inside a transaction holds a connection longer; keep remote calls outside long transactions.

**Practical check**
Stub a partner that fails twice then succeeds; assert three attempts, the delay pattern (with a fake clock) and a single side effect thanks to the idempotency key.

**Follow-ups to expect**
- *Why jitter?* Without it, clients retry in lockstep and cause synchronized spikes.
- *Fallback value or error?* Depends on the business meaning; stale data may be acceptable for display but not for payment.

**60-second answer**
Retry only transient, idempotent calls with timeouts, capped back-off with jitter and a circuit breaker; translate vendor errors in an adapter so the domain sees stable exceptions.

**Further reading**
- [Resilience4j documentation](https://resilience4j.readme.io/docs/getting-started)

### Q103 [senior] `Error` versus `Exception`: should you ever catch `OutOfMemoryError` or `StackOverflowError`?
qid: vector-java-103
tags: vector, exceptions, jvm
objective: concept

**Start here: the concepts**
`Error` subclasses signal serious JVM-level problems that applications generally cannot recover from. Catching them is rare and deliberate.

**What the interviewer is checking**
Judgment about when catching is justified (top-level isolation) and when it is wrong.

**How I answer it**
- `StackOverflowError`: usually runaway recursion; fix the algorithm or convert to iteration. Catching it can leave data structures mid-update.
- `OutOfMemoryError`: heap exhaustion, metaspace, direct buffers or inability to create threads. State may be inconsistent; the safest response is to log if possible, dump the heap (`-XX:+HeapDumpOnOutOfMemoryError`) and exit (`-XX:+ExitOnOutOfMemoryError`) so an orchestrator restarts a clean process.
- Acceptable catch: a task-isolation boundary that rejects one oversized request (for example large upload) and releases references, and only if you can prove state is intact.
- `AssertionError` from tests, `NoClassDefFoundError` and `LinkageError` signal packaging problems; fix the classpath.
- Containers: set memory limits and JVM flags so the JVM, not the kernel OOM killer, reports the failure.

**Trade-offs and what can go wrong**
Catching `Throwable` broadly hides these errors and leaves a zombie service. Restart-on-OOM can create a crash loop if the cause is a leak; alert on restarts.

**Practical check**
Recurse without a base case and print the depth reached; then run a program with `-Xmx32m` allocating lists with `-XX:+HeapDumpOnOutOfMemoryError` and open the dump.

**Follow-ups to expect**
- *Why `ExitOnOutOfMemoryError`?* A partially failed JVM can behave unpredictably.
- *Different OOM messages?* "Java heap space", "Metaspace", "Direct buffer memory", "unable to create native thread".

**60-second answer**
Errors mean the JVM is in trouble. I generally let them propagate, capture a heap dump and let the process restart, catching them only at deliberate isolation boundaries.

**Further reading**
- [Troubleshooting OutOfMemoryError](https://docs.oracle.com/en/java/javase/21/troubleshoot/troubleshooting-memory-leaks.html)

### Q104 [senior] A method throws in `finally` after the try block already failed. Show how you keep both failures visible.
qid: vector-java-104
tags: vector, exceptions, coding
objective: coding

**Start here: the concepts**
Java 7 introduced `Throwable.addSuppressed`, which attaches a secondary exception to a primary one without replacing it.

**What the interviewer is checking**
Practical handling of cleanup failures when try-with-resources is not available.

**How I answer it**
- Hold the primary exception in a local variable: `Throwable primary = null;`.
- In `catch (Throwable t) { primary = t; throw t; }` (precise rethrow keeps the compile-time type).
- In `finally`, wrap cleanup in its own try/catch: if cleanup throws and `primary != null`, call `primary.addSuppressed(cleanupError)`; otherwise throw the cleanup error.
- Better: adapt the cleanup to `AutoCloseable` and use try-with-resources, which does exactly this.
- Log suppressed exceptions at the point you handle the primary one.
- For `Closeable` collections, close each element and aggregate failures instead of stopping at the first.

**Trade-offs and what can go wrong**
Manual code is easy to get wrong; wrap it once in a utility (like Guava's `Closer`) if you cannot use TWR. Suppression is invisible if nobody prints the full stack trace.

**Practical check**
Create a resource whose `close` throws and a body that throws; assert `primary.getSuppressed().length == 1`.

**Follow-ups to expect**
- *What is precise rethrow?* From Java 7, rethrowing a caught `Throwable` that is effectively final preserves the narrower thrown types.
- *Can you suppress yourself?* No, `IllegalArgumentException` (self-suppression is forbidden).

**60-second answer**
Keep the primary exception, attach cleanup failures with addSuppressed, and prefer try-with-resources, which does it automatically.

**Further reading**
- [Throwable.addSuppressed](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Throwable.html#addSuppressed(java.lang.Throwable))

### Q105 [senior] A REST endpoint returns 500 for bad input. How do you find where validation should have caught it and fix it?
qid: vector-java-105
tags: vector, exceptions, spring, debugging
objective: debugging

**Start here: the concepts**
Bad input should produce a 4xx. A 500 means an exception escaped that nobody classified, such as `NullPointerException` or `NumberFormatException` from the service.

**What the interviewer is checking**
A debugging flow from symptom to a regression test.

**How I answer it**
- Reproduce the exact request (body, headers, parameters) and read the logged stack trace with the trace ID.
- Locate the first application frame: which layer failed? Missing validation on the DTO, a null path variable, an unchecked parse.
- Fix at the boundary: Bean Validation annotations (`@NotNull`, `@Size`, `@Pattern`, custom constraints) with `@Valid` on `@RequestBody`; `@Validated` for path and query parameters.
- Map `MethodArgumentNotValidException`, `ConstraintViolationException` and `HttpMessageNotReadableException` to 400 with field-level messages.
- Domain rules (enrollment closed) throw domain exceptions mapped to 409 or 422.
- Add a regression test using MockMvc with the failing payload, plus boundary values (empty, too long, wrong type).
- Search for similar endpoints with the same gap.

**Trade-offs and what can go wrong**
Validating twice (DTO and service) is acceptable for defence in depth, but keep rules in one place when possible. Do not expose internal field names that reveal the data model if that matters.

**Practical check**
Send `{"courseId": null}` and `{"courseId": "abc"}` and make both return 400 with distinct, safe messages.

**Follow-ups to expect**
- *Where does `@Valid` go for nested objects?* On the nested field as well to cascade validation.
- *400 versus 422?* Both are used; pick one and apply it consistently.

**60-second answer**
I reproduce, read the first application frame, add Bean Validation at the boundary, map validation and parse exceptions to 400 with a standard body, add a MockMvc regression test and look for the same gap elsewhere.

**Further reading**
- [Bean Validation in Spring](https://docs.spring.io/spring-framework/reference/core/validation/beanvalidation.html)
