# Module 09 — Spring MVC (P0)

Hypothetical interview exercises. Servlet stack with Spring Framework 5.3/6.x; `javax.servlet` becomes `jakarta.servlet` from Spring 6. Documentation: [Spring Web MVC](https://docs.spring.io/spring-framework/reference/web/webmvc.html).

### Q136 [senior] Trace one request through DispatcherServlet, from the socket to the JSON response.
qid: vector-java-136
tags: vector, spring-mvc
objective: concept

**Start here: the concepts**
`DispatcherServlet` is the front controller. It delegates to pluggable strategies to find a handler, invoke it and render the result.

**What the interviewer is checking**
A complete ordered flow, including filters before it and failure points.

**How I answer it**
- Server (Tomcat) accepts the connection and passes a request through the servlet filter chain: `CharacterEncodingFilter`, security `FilterChainProxy`, observation and CORS filters, and others.
- `DispatcherServlet.doDispatch`: a `HandlerMapping` (usually `RequestMappingHandlerMapping`) finds a `HandlerExecutionChain` (handler plus interceptors).
- Interceptor `preHandle` methods run in order; a `false` return stops processing.
- A `HandlerAdapter` (`RequestMappingHandlerAdapter`) resolves arguments: `@PathVariable`, `@RequestParam`, `@RequestBody` through `HttpMessageConverter`s (Jackson), `@Valid` validation, `Principal`.
- The controller method runs, calls a service, which calls a repository and the database.
- Return value handlers: `@ResponseBody` or `ResponseEntity` is written by a message converter chosen by content negotiation; for views, a `ViewResolver` renders.
- Interceptor `postHandle` and `afterCompletion`; exceptions go to `HandlerExceptionResolver`s (`@ExceptionHandler`, `@ControllerAdvice`, `ResponseStatusExceptionResolver`).
- Response returns through the filters.

**Trade-offs and what can go wrong**
Failures can occur before the controller (404 no mapping, 405, 415, 400 bind or parse errors, 401 or 403 from security) so a controller log alone is not enough. Enable `logging.level.org.springframework.web=DEBUG` while diagnosing.

**Practical check**
Add a filter, an interceptor and an aspect that each log a line, call one endpoint and verify the order: filter, interceptor pre, aspect, controller, interceptor post, filter.

**Follow-ups to expect**
- *Where does a 404 for an unmapped URL come from?* `DispatcherServlet` finds no handler (Spring 6.1 raises `NoResourceFoundException`).
- *Where is the response body written?* In the return value handler through a converter.

**60-second answer**
Filters, then DispatcherServlet: handler mapping, interceptors, handler adapter with argument resolution and message converters, controller, service and repository, return value handling and serialization, interceptor completion and filters again. Errors route to exception resolvers.

**Further reading**
- [DispatcherServlet](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet.html)

### Q137 [senior] `@RestController` request mapping and binding: `@PathVariable`, `@RequestParam`, `@RequestBody`, `@ModelAttribute`.
qid: vector-java-137
tags: vector, spring-mvc
objective: concept

**Start here: the concepts**
Argument resolvers bind parts of the HTTP request to method parameters, with type conversion and validation.

**What the interviewer is checking**
Correct source of each value and the failures each produces.

**How I answer it**
- `@PathVariable`: URI template segment (`/courses/{id}`); missing or wrong type gives 404 or 400 (`MethodArgumentTypeMismatchException`).
- `@RequestParam`: query string or form field, with `required` and `defaultValue`.
- `@RequestBody`: JSON or XML body through a converter; malformed input throws `HttpMessageNotReadableException` (400); needs the right `Content-Type`.
- `@ModelAttribute`: binds form fields or query parameters onto an object by property name; the default for non-annotated complex types.
- `@RequestHeader`, `@CookieValue`, `@RequestPart` (multipart), `@SessionAttribute` and `@AuthenticationPrincipal` cover other sources.
- Use `@GetMapping`, `@PostMapping` and friends with `consumes` and `produces`.
- Bind to a DTO, not an entity, to prevent mass assignment of fields such as `role` or `id`.

**Trade-offs and what can go wrong**
Using `@ModelAttribute` on public endpoints can bind unexpected properties; restrict with DTOs or `@InitBinder` allowed fields. Path ambiguity (`/courses/{id}` versus `/courses/mine`) resolves to the most specific pattern.

**Practical check**
Call an endpoint with a string for a numeric `@PathVariable` and with missing required param and verify the status codes and error bodies.

**Follow-ups to expect**
- *Query string versus body for filters?* Query for GET filters; body for creation.
- *How do you read the raw body?* `HttpServletRequest` or `@RequestBody String`, noting it can only be read once.

**60-second answer**
Path variables for identity, request params for filters, request body for JSON payloads and model attributes for form binding. I bind to DTOs, validate with @Valid and map binding failures to 400.

**Further reading**
- [Method arguments](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/arguments.html)

### Q138 [senior] Filter versus HandlerInterceptor versus AOP advice: where does each run and what is each for?
qid: vector-java-138
tags: vector, spring-mvc
objective: comparison

**Start here: the concepts**
Filters belong to the servlet container, interceptors to Spring MVC and aspects to the Spring bean proxy layer.

**What the interviewer is checking**
Correct placement of correlation IDs, auth, timing and transaction logic (compare Q15).

**How I answer it**
- Servlet filter: wraps the entire request, before `DispatcherServlet`; can modify or reject requests and wrap request or response objects; use for security, encoding, correlation IDs, rate limiting, request logging.
- `HandlerInterceptor`: knows the matched handler method; `preHandle`, `postHandle`, `afterCompletion`; use for locale, per-handler auditing and timing; does not run for errors that happen before handler mapping or in filters.
- AOP advice: wraps bean method calls, so it applies to services and repositories outside the web layer; use for transactions, caching, metrics, retries.
- Exceptions thrown in a filter are not seen by `@ControllerAdvice`.
- Ordering: filters by `@Order` or `FilterRegistrationBean`; interceptors by registration order; aspects by `@Order`.
- Security filters sit early, so authentication precedes your interceptors.

**Trade-offs and what can go wrong**
Reading the request body in a filter consumes the stream unless wrapped; logging bodies risks sensitive data. Putting business rules in interceptors hides them from tests.

**Practical check**
Generate a correlation ID in a filter, put it in MDC and verify it appears in logs written inside a service method, including when the controller throws.

**Follow-ups to expect**
- *Where do you put CORS handling?* In the security or CORS filter so preflight requests are handled before authentication (Q144).
- *How do you exclude paths?* `addPathPatterns` and `excludePathPatterns` for interceptors; `shouldNotFilter` for filters.

**60-second answer**
Filters for container-level concerns like security and correlation, interceptors for handler-aware web concerns, AOP for service-level cross-cutting logic like transactions and metrics.

**Further reading**
- [HandlerInterceptor](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-config/interceptors.html)

### Q139 [senior] Design a REST controller for enrollments: verbs, status codes, idempotency, DTOs and validation.
qid: vector-java-139
tags: vector, spring-mvc, rest
objective: design

**Start here: the concepts**
A REST contract is its resources, verbs, status codes, representations and error format. Keep it stable and independent of the entity model.

**What the interviewer is checking**
Well-formed API design with idempotency and compatibility in mind.

**How I answer it**
- `POST /api/v1/enrollments` creates and returns `201 Created` with a `Location` header and the representation; `GET /enrollments/{id}` returns 200 or 404; `PUT` replaces (idempotent); `PATCH` partially updates; `DELETE` is idempotent, returning 204.
- Duplicate enrolment returns `409 Conflict`; validation failures `400` (or `422`); unauthenticated `401`; forbidden `403`.
- Idempotency for POST: accept an `Idempotency-Key` header, store the key with the result, return the original response for a repeat.
- Request and response DTOs (records) separate from JPA entities; mapping via MapStruct or manual.
- Pagination: `page`, `size`, sorting with a whitelist of sortable fields, and a capped `size`; for large sets cursor or keyset.
- Version in the path (`/v1`) or media type; add fields compatibly; never remove or retype fields without a new version.
- Document with OpenAPI (springdoc) and test the contract.

**Trade-offs and what can go wrong**
Exposing entities leaks internals and triggers lazy-loading problems. Verbs in URLs (`/enrollUser`) are a RPC smell. Unbounded lists risk memory and timeouts.

**Practical check**
Write MockMvc tests for 201 with Location, 409 on duplicate, 400 on invalid body and idempotent replay returning the same ID.

**Follow-ups to expect**
- *PUT versus PATCH?* PUT replaces the full resource; PATCH sends a partial change.
- *Where is the idempotency key stored?* A table with a unique constraint on the key and tenant.

**60-second answer**
Resource-based URLs, correct verbs and status codes, DTOs and Bean Validation, idempotency keys for create, capped pagination and path or header versioning with additive changes only.

**Further reading**
- [RFC 9110 HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110)

### Q140 [senior] HttpMessageConverters and content negotiation: how does Spring choose JSON versus XML and what does Jackson configuration affect?
qid: vector-java-140
tags: vector, spring-mvc
objective: concept

**Start here: the concepts**
Converters read request bodies and write response bodies for particular media types. Negotiation picks the producible type that best matches `Accept`.

**What the interviewer is checking**
Understanding behind 406, 415 and serialization surprises (extends Q28).

**How I answer it**
- Request: `Content-Type` selects a converter that can read the target type; none gives 415.
- Response: `Accept`, the mapping's `produces` and the available writers determine the type; none acceptable gives 406.
- Boot registers Jackson `MappingJackson2HttpMessageConverter` by default; XML needs `jackson-dataformat-xml` on the classpath, and adding it can change the default for clients sending `Accept: */*`.
- Jackson settings: `spring.jackson.*` properties, a customised `ObjectMapper` bean or `Jackson2ObjectMapperBuilderCustomizer`; unknown properties fail by default in plain Jackson but Boot disables `FAIL_ON_UNKNOWN_PROPERTIES`.
- Dates: ISO-8601 with the `JavaTimeModule` and `write-dates-as-timestamps=false`.
- Null handling, naming strategies and views (`@JsonView`) shape the output; keep the contract documented and tested.
- Serialising entities with bidirectional relations causes infinite recursion; use DTOs.

**Trade-offs and what can go wrong**
Changing global Jackson settings alters every API response; add a contract test. Accepting unknown properties silently can hide client typos.

**Practical check**
Send `Accept: application/xml` to a JSON-only endpoint (406), then send `Content-Type: text/plain` to a JSON-only endpoint (415).

**Follow-ups to expect**
- *How do you version a field rename safely?* Accept both names via `@JsonAlias` for a deprecation period, emit the new name.
- *Why did a `LocalDate` show as an array?* Timestamps feature and missing module configuration.

**60-second answer**
Content-Type picks the reading converter and Accept plus produces picks the writing one. Misses give 415 and 406. I configure Jackson centrally, use ISO dates and DTOs, and pin the contract with tests.

**Further reading**
- [HTTP message conversion](https://docs.spring.io/spring-framework/reference/web/webmvc/message-converters.html)

### Q141 [senior] Bean Validation in MVC: `@Valid` versus `@Validated`, custom constraints and nested objects.
qid: vector-java-141
tags: vector, spring-mvc, validation
objective: coding

**Start here: the concepts**
Jakarta Bean Validation annotations declare constraints; Spring triggers them on request bodies and, with `@Validated`, on method parameters.

**What the interviewer is checking**
Which exception arises where, and how to write a custom constraint.

**How I answer it**
- `@Valid @RequestBody CreateEnrollment req` validates the object; failure throws `MethodArgumentNotValidException` (400) with field errors.
- `@Validated` on a class enables method-level validation of `@RequestParam`, `@PathVariable` constraints (`@Min`, `@Size`); failure throws `ConstraintViolationException` (Spring 6.1 adds `HandlerMethodValidationException`).
- Cascade validation to nested objects and collection elements with `@Valid` on the field.
- Groups (`@Validated(OnCreate.class)`) allow different rules for create and update.
- Custom constraint: an annotation with `@Constraint(validatedBy = ...)` and a `ConstraintValidator<A, T>`; keep validators side-effect-free (a database uniqueness check belongs in the service plus a unique index).
- Boot 3 uses `jakarta.validation`; Boot 2 uses `javax.validation`, a migration rename.
- Always return field-level messages that are safe and consistent (Q98).

**Trade-offs and what can go wrong**
Validation is not authorisation; do not trust client-supplied IDs without ownership checks. Check-then-insert uniqueness validation races under concurrency; rely on the database constraint and translate its exception.

**Practical check**
Create `@FutureDate` and test valid, past and null values; write a MockMvc test asserting a 400 body listing the invalid field names.

**Follow-ups to expect**
- *Why does validation not run on my nested list?* Missing `@Valid` on the field or `@Valid` on the element type (`List<@Valid Item>`).
- *`@NotNull` versus `@NotBlank` versus `@NotEmpty`?* Null only; non-blank string; non-empty collection or string.

**60-second answer**
@Valid triggers body validation, @Validated adds parameter-level validation on the class, nested objects need @Valid, and custom constraints implement ConstraintValidator. Uniqueness still needs a database constraint.

**Further reading**
- [Jakarta Bean Validation](https://beanvalidation.org/3.0/)

### Q142 [senior] File upload and download in Spring MVC: limits, streaming and security.
qid: vector-java-142
tags: vector, spring-mvc, files
objective: design

**Start here: the concepts**
Multipart uploads arrive as `MultipartFile`; downloads should stream through a `Resource` or `StreamingResponseBody` rather than loading files into memory.

**What the interviewer is checking**
Operational and security considerations around files, such as certificate PDFs or imports.

**How I answer it**
- Upload: `@RequestPart("file") MultipartFile`; set `spring.servlet.multipart.max-file-size` and `max-request-size`; validate size, content type and extension, and sniff content rather than trusting the header.
- Do not use the client's filename as a path; generate a safe name and store outside the web root; guard against path traversal (`../`).
- Large files: stream to storage (S3, object store) without buffering whole bodies; for very large files use pre-signed URLs so the client uploads directly to storage.
- Download: return `ResponseEntity<Resource>` with `Content-Disposition`, `Content-Type`, `Content-Length`; for generated content use `StreamingResponseBody` and an async-capable executor.
- Authorise each download against the owner or tenant; do not rely on obscure URLs.
- Scan uploads for malware if the product accepts them from users; process in the background.

**Trade-offs and what can go wrong**
Buffering in memory exhausts the heap under concurrency. Timeouts on proxies and load balancers cut off long transfers.

**Practical check**
Set a 1 MB limit and upload 2 MB; assert the failure (`MaxUploadSizeExceededException`) maps to 413 with the standard error body.

**Follow-ups to expect**
- *Why use pre-signed URLs?* The bytes bypass your application servers.
- *How to resume large downloads?* Support range requests.

**60-second answer**
Set size limits, validate content, generate safe names, stream rather than buffer, authorise each download, and use pre-signed URLs for very large files.

**Further reading**
- [Multipart resolver](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet/multipart.html)

### Q143 [senior] Sessions versus stateless APIs, and async requests in MVC: what are the scaling implications?
qid: vector-java-143
tags: vector, spring-mvc, scaling
objective: comparison

**Start here: the concepts**
A server-side session stores state keyed by a cookie. A stateless API carries everything needed (a token) in each request, so any instance can serve it.

**What the interviewer is checking**
Architectural reasoning for horizontal scaling.

**How I answer it**
- Sessions: simple for server-rendered apps; require sticky routing or a shared session store (Redis through Spring Session) when scaled out; cookies need `HttpOnly`, `Secure`, `SameSite`; CSRF protection is required.
- Stateless tokens (JWT or opaque tokens): no shared session store but revocation and size need design; CSRF risk is lower when tokens are not in cookies.
- Async MVC: returning `Callable`, `DeferredResult` or `CompletableFuture` frees the container thread while work completes elsewhere; useful for long polling or slow downstream calls.
- Servlet threads are scarce in a thread-per-request model: slow downstream calls without timeouts exhaust them; set timeouts and bulkheads.
- WebFlux alternative: non-blocking end to end; needs reactive drivers; virtual threads (Java 21) revive thread-per-request simplicity for blocking code.
- Choose based on workload, team skill and ecosystem; MVC with virtual threads is often the lowest-friction upgrade.

**Trade-offs and what can go wrong**
Reactive code with a blocking call in it blocks event-loop threads and is worse than MVC. Async return types change exception and context propagation behaviour.

**Practical check**
Cause thread-pool exhaustion with a slow dummy downstream (no timeout) and see all requests queue; add a timeout and bulkhead and compare.

**Follow-ups to expect**
- *Spring MVC versus WebFlux?* MVC is blocking and simpler; WebFlux is non-blocking and suits streaming and very high concurrency with reactive stacks.
- *What is session fixation?* Reusing a session ID across login; mitigated by changing the ID on authentication (Spring Security does).

**60-second answer**
Sessions need sticky routing or a shared store, tokens make instances interchangeable. Async MVC and virtual threads relieve thread pressure, and timeouts and bulkheads prevent exhaustion either way.

**Further reading**
- [Asynchronous requests](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-async.html)

### Q144 [senior] CORS: why does the browser call fail while curl works, and how do you configure it safely?
qid: vector-java-144
tags: vector, spring-mvc, security
objective: debugging

**Start here: the concepts**
CORS is a browser rule: a page from one origin may read responses from another only if the server allows it through response headers. curl does not enforce it.

**What the interviewer is checking**
Understanding preflight and the interplay with authentication.

**How I answer it**
- Symptom: browser console shows a CORS error; network tab shows a failed `OPTIONS` preflight or a missing `Access-Control-Allow-Origin` header.
- Preflight: for non-simple requests (custom headers such as `Authorization`, JSON `Content-Type`, methods like PUT) the browser sends `OPTIONS` first; the server must answer with allowed origin, methods and headers and no authentication requirement.
- Spring MVC: `@CrossOrigin` or `WebMvcConfigurer.addCorsMappings`; with Spring Security you must also enable `http.cors(...)` so the CORS filter runs before authentication, otherwise preflight gets 401 or 403.
- With credentials, the origin cannot be `*`; list explicit origins and set `allowCredentials(true)` deliberately.
- Do not reflect arbitrary origins; use an allow-list per environment.
- CORS is not a security boundary against non-browser clients; it does not replace authentication.

**Trade-offs and what can go wrong**
Wide-open CORS plus cookie authentication invites cross-site request abuse. A reverse proxy adding its own CORS headers can duplicate or conflict with the application's.

**Practical check**
Call the API from a page on another local port, observe the preflight failing under security, then enable `cors()` with an allow-listed origin and re-test.

**Follow-ups to expect**
- *Why does `OPTIONS` get 401?* Security filter ran before the CORS handling.
- *Is CORS per-request?* Yes, evaluated by the browser for each cross-origin request.

**60-second answer**
Browsers enforce CORS using response headers and preflight. I configure explicit origins in Spring, enable CORS in the security chain so preflight is not authenticated, and never rely on CORS as access control.

**Further reading**
- [CORS in Spring](https://docs.spring.io/spring-framework/reference/web/webmvc-cors.html)

### Q145 [senior] Migrating a traditional Spring MVC (WAR, XML config) application to Spring Boot: outline the steps.
qid: vector-java-145
tags: vector, spring-mvc, migration
objective: design

**Start here: the concepts**
Migrate incrementally: keep behaviour identical, replace infrastructure with Boot equivalents and prove each step with characterization tests.

**What the interviewer is checking**
A safe, staged plan rather than a rewrite fantasy (Module 16 covers migration more broadly).

**How I answer it**
- Step 0: freeze behaviour with tests for the REST or MVC endpoints (golden responses), plus a dependency inventory.
- Step 1: add the Boot BOM and starters, keep the WAR packaging first and add `SpringBootServletInitializer` so it still deploys to the existing container.
- Step 2: convert XML to Java configuration gradually (`@ImportResource` bridges the old XML while you migrate).
- Step 3: replace manually declared beans with auto-configuration (DataSource, transaction manager, MVC, Jackson), removing duplicates carefully and comparing the `--debug` conditions report.
- Step 4: externalise properties into `application.yml`, profiles and environment variables; remove environment-specific files from the artifact.
- Step 5: switch to an executable JAR with an embedded server; add Actuator health and metrics, container health checks.
- Step 6: upgrade the Boot, Java and Jakarta versions in separate steps, each deployable and reversible.

**Trade-offs and what can go wrong**
Auto-configuration may back off or conflict with existing beans; unexpected defaults (Jackson, error pages, security) change behaviour. Compare responses before and after.

**Practical check**
Run the old and new apps side by side with the same requests and diff the JSON outputs and status codes.

**Follow-ups to expect**
- *What is `@ImportResource` for?* Loading legacy XML bean definitions inside a Java-configured context.
- *WAR or JAR?* JAR for container deployment; keep WAR only when a shared servlet container is mandated.

**60-second answer**
Characterise behaviour, add the Boot BOM and starters, convert XML configuration step by step with ImportResource as a bridge, adopt auto-configuration while comparing the conditions report, then switch to an executable JAR and upgrade versions in small reversible steps.

**Further reading**
- [Spring Boot reference](https://docs.spring.io/spring-boot/reference/index.html)

### Q146 [senior] Show the complete request and response sequence including security filters, controller, service, repository and database, and name the failure points.
qid: vector-java-146
tags: vector, spring-mvc, diagrams
objective: concept

**Start here: the concepts**
A request crosses many layers. For each hop, know the owner, the normal result and the typical failure.

**What the interviewer is checking**
End-to-end understanding that supports debugging.

**How I answer it**
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Servlet filters + Security chain
    participant D as DispatcherServlet
    participant K as Controller
    participant V as Service (proxy)
    participant R as Repository
    participant DB as MySQL
    C->>S: HTTP request (token)
    S->>S: authenticate, authorize, CSRF/CORS
    S->>D: forward if allowed
    D->>K: bind, validate, resolve args
    K->>V: call (transaction begins)
    V->>R: query/save
    R->>DB: SQL via pooled connection
    DB-->>R: rows / error
    R-->>V: entities
    V-->>K: result (commit/rollback)
    K-->>D: DTO
    D-->>C: JSON via converter
```
- Failure points: 401/403 at the security chain; 400/415/406 at binding or negotiation; 404/405 at mapping; 409/422 from service rules; 500 or 503 from database or pool exhaustion; 504 from a timeout downstream.
- Each layer should log with the same correlation ID and produce a metric.

**Trade-offs and what can go wrong**
A diagram that omits transactions and the connection pool hides the most common bottleneck. Ensure the diagram matches the real code and ordering.

**Practical check**
Pick one failure per hop and write the test that triggers it and asserts the status code.

**Follow-ups to expect**
- *Where does a lazy-loading error appear?* During serialization in the controller layer if entities leak.
- *Where does pool exhaustion show?* As connection acquisition timeouts in the service or repository.

**60-second answer**
Client, security filters, DispatcherServlet, controller binding and validation, a transactional service, repository, database and back through converters. Each hop has a distinct failure and status code, and a correlation ID ties them together.

**Further reading**
- [Spring Security architecture](https://docs.spring.io/spring-security/reference/servlet/architecture.html)
