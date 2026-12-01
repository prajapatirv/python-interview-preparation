# Spring Boot, HTTP and persistence

Questions 115–144 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Trace a checkout conflict

Two transactions read inventory with version 8. The first decrements stock and updates the version to 9. The second update includes WHERE version = 8 and changes zero rows. Translate the optimistic conflict into a domain decision after rollback. A retry needs a fresh transaction and a fresh stock check. Test the race with separate connections against the production database engine. A single test transaction cannot reproduce this interleaving.

## Spring & Spring Boot / Spring core & Boot internals

### Q115 [fresher] What problem does Spring solve? Explain IoC and Dependency Injection.
qid: 433601e8bed7

**60-second answer**

Spring's container constructs application objects, assembles their dependencies and manages lifecycle and cross-cutting behavior. With constructor injection, CheckoutService receives a PaymentGateway supplied by configuration. This makes dependencies visible and allows a unit test to pass a fake gateway without starting the container.

**The concepts in practice**

Imagine CheckoutService creates new CardGateway() internally. Changing the payment provider now requires editing checkout logic and ordinary tests can accidentally call the provider. Accepting a PaymentGateway constructor parameter separates assembly from use. Spring chooses a configured implementation when constructing the service; a test passes a recording fake and verifies the charge request.

**Interview follow-up**

Where does inversion of control occur? The application declares needed collaborators and callbacks while the container controls when to create, wire and manage them. DI is one mechanism for achieving that inversion. Domain objects that need no framework services can still be ordinary Java objects.

### Q116 [mid] BeanFactory vs ApplicationContext; bean lifecycle and lifecycle callbacks.
qid: e2b69a53d0b6
objective: comparison

**60-second answer**

BeanFactory provides bean definitions and dependency resolution. ApplicationContext adds facilities such as events, resource loading and application-wide post-processors. A typical singleton is instantiated, injected, processed before initialization, initialized through callbacks such as PostConstruct and then possibly wrapped in a proxy. On context shutdown destruction callbacks release resources.

**The concepts in practice**

At startup a bean definition describes how to construct an object. Post-processors can modify definitions or customize created objects. A bean may therefore be returned to a caller as a transactional proxy. ApplicationContext also publishes events and resolves resources. Initialization order matters when a component expects injected collaborators to be available.

**Interview follow-up**

What if a constructor starts a thread that calls another method immediately? The bean can escape before injection and post-processing finish. Defer startup work to the appropriate lifecycle stage, and pair any worker creation with a bounded shutdown callback.

### Q117 [fresher] @Component vs @Service vs @Repository vs @Controller.
qid: ee70c10e1d1a
objective: comparison

**60-second answer**

Component is the general scan marker. Service names an application or domain service. Repository identifies persistence components and supports exception translation when configured. Controller participates in MVC request handling. Pick stereotypes by responsibility so readers can follow an order request from controller to service to database.

**The concepts in practice**

Trace GET /orders/7 to an OrderController, an OrderService enforcing ownership and an OrderRepository loading data. All three can be scanned as components, while MVC and persistence infrastructure use the more specific metadata. A class placed outside the scan base package may have the correct annotation and still never be registered.

**Interview follow-up**

How would you diagnose “no qualifying bean”? Check scan scope, active profiles, conditions and candidate type before adding manual new calls. Creating the missing service yourself can bypass transaction, validation and lifecycle processing.

### Q118 [mid] @Bean vs @Component; @Configuration and proxyBeanMethods.
qid: fd039a6c3d44
objective: comparison

**60-second answer**

Component scanning discovers annotated classes. A Bean method registers the object it returns, useful for a third-party client. In full Configuration mode, proxied calls between bean methods return the container-managed instance for that scope. With proxyBeanMethods=false a direct call is ordinary Java. Inject dependencies as method parameters to avoid depending on interception.

**The concepts in practice**

A payment SDK client comes from a vendor JAR. Define a Bean method that builds it with endpoint and timeout settings. For a second Bean that needs it, accept the SDK client as a method parameter. This works even with configuration-method proxying disabled and makes the dependency visible to the container.

**Interview follow-up**

What bug can a direct call hide? Calling client() from another factory method in lite mode can create a second client and connection pool. Test object identity and resource shutdown if configuration ownership is unclear.

### Q119 [fresher] Constructor vs setter vs field injection; why is constructor injection preferred?
qid: f13d508c2820
objective: comparison

**60-second answer**

Constructor injection requires collaborators up front, supports final fields and works in plain unit tests. Setter injection suits genuinely optional dependencies with defaults. Field injection hides requirements from constructors and complicates tests. A long constructor often indicates a service owns too many responsibilities.

**The concepts in practice**

For OrderService(repository,clock), a unit test can build the exact object and supply a fixed clock. An uninitialized field-injected service can be instantiated successfully and fail later only when handling an order. Constructor injection moves missing required dependencies into the construction contract and supports immutability of fields.

**Interview follow-up**

When is setter injection appropriate? For a truly optional policy with a safe default, document what happens when the setter is never called. Avoid setters that can swap required collaborators while requests are in flight.

### Q120 [fresher] Singleton, prototype, request and session bean scopes.
qid: 9195a3e1c493

**60-second answer**

Singleton normally gives one instance per bean definition per container. Prototype creates a fresh instance on each lookup, with cleanup left to the caller. Request and session scopes bind instances to web lifetimes. Injecting a prototype directly into a singleton resolves it only once; use a provider or scoped proxy for repeated lookup.

**The concepts in practice**

If a singleton InvoiceService receives a prototype Formatter in its constructor, it holds that one formatter for its own lifetime. ObjectProvider.getObject obtains a fresh prototype at each operation. A request-scoped dependency in a singleton usually needs a provider or scoped proxy that resolves the active request on use.

**Interview follow-up**

Does singleton imply thread safety? A singleton controller can serve concurrent requests. Keep request state on the call stack or in a correctly scoped object. A mutable field holding the current customer can be overwritten by another request.

### Q121 [mid] @Primary vs @Qualifier; @Lazy; circular dependency resolution.
qid: cea720ef06b8
objective: comparison

**60-second answer**

Primary chooses a default among matching beans, while Qualifier narrows the eligible candidates, for example selecting the refund gateway. Lazy defers creation or injects a lazy proxy. A constructor cycle prevents eager construction from finding a starting point. Move shared work into a separate collaborator or revise ownership before considering deferred resolution.

**The concepts in practice**

Suppose CardGateway and WalletGateway implement the same interface. Primary can express the default for most injection sites; Qualifier("refund") marks a specific choice where policy requires it. Lazy creation postpones initialization cost and can also postpone discovery of a configuration error until the first request.

**Interview follow-up**

How would you fix A needing B and B needing A? Trace which operation owns the workflow. Extract orchestration into a third service or move a shared policy behind a smaller dependency. A lazy proxy can defer a dependency while leaving the conceptual cycle in place.

### Q122 [senior] How does Spring Boot auto-configuration work? @Conditional annotations.
qid: 7cea8c83e084

**60-second answer**

Boot imports candidate auto-configurations and evaluates conditions on classes, properties, application type and existing beans. A datasource configuration can back off when the user supplies a DataSource. Inspect the condition evaluation report when a component is unexpectedly present or absent, then verify the classpath and effective properties.

**The concepts in practice**

Adding a JDBC driver and a starter changes available classes and may enable a candidate data configuration. A user-defined bean can satisfy a missing-bean check and make a default back off. The resulting graph depends on definitions and configuration conditions, explaining why two services using the same starter can start with different beans.

**Interview follow-up**

How would you prove the cause of a missing bean? Inspect the condition report for the specific configuration, the failing predicate and the detected inputs. Then write a small context-startup test covering the property or classpath combination you rely on. [Spring Boot auto-configuration](https://docs.spring.io/spring-boot/reference/using/auto-configuration.html)

### Q123 [mid] Spring Boot starters; embedded server; application startup lifecycle.
qid: 66471ea14d70

**60-second answer**

A starter bundles related dependencies. Auto-configuration reacts to what is on the classpath. SpringApplication prepares the environment and context, loads definitions and refreshes it, creating beans and the embedded web server in a web application. Runners execute before application-ready signaling. Tie traffic admission to readiness when startup includes warm-up.

**The concepts in practice**

A web starter typically brings server and MVC libraries, but a dependency bundle alone does not create an application. During refresh the context constructs appropriate components and the embedded server. A process may bind a port before expensive warm-up completes, so distinguish an open TCP socket from readiness to accept production traffic.

**Interview follow-up**

How should a slow warm-up interact with Kubernetes? Use a startup probe or adequate startup budget, then readiness for admission. Making liveness depend on a temporary slow downstream can restart every replica into the same failure.

### Q124 [mid] How do profiles and externalized configuration work?
qid: 31955fe613fa

**60-second answer**

Profiles select environment-specific beans or property documents. Boot combines packaged defaults with external files, environment variables and command-line settings according to property-source precedence. Bind related settings to validated ConfigurationProperties. During incident diagnosis inspect the effective value and its origin while redacting credentials.

**The concepts in practice**

For a service connecting to a development or production database, keep one binary and supply a different URL and credentials externally. A validated configuration object can fail startup on an absent URL or invalid duration. Treat profile choice as deployment input and log the active profiles and safe setting origins for diagnosis.

**Interview follow-up**

How do you test precedence? Launch a context with conflicting file and environment/test overrides and assert the bound value for the actual deployment style. Keep secret values out of diagnostics and avoid assuming that merely editing a packaged default overrides an external value.

## Spring & Spring Boot / Spring MVC, REST & validation

### Q125 [mid] Explain request flow from DispatcherServlet to controller and response.
qid: ca62a684df85

**60-second answer**

A servlet filter chain receives the HTTP request, then DispatcherServlet locates a handler via HandlerMapping. A HandlerAdapter resolves arguments, converts the body, applies validation and invokes the controller. A return-value handler selects view rendering or an HTTP message converter for JSON. Exception resolvers can translate failures into responses.

**The concepts in practice**

For POST /orders, the servlet filter chain can reject unauthorized access before MVC. Otherwise the handler mapping finds the method, the adapter selects a JSON converter and resolves the DTO, and validation may fail before user code executes. On success the method returns a representation which is converted to bytes with an appropriate content type.

**Interview follow-up**

How can you distinguish 404, 415 and a validation failure? A missing route fails handler lookup; unsupported input media type fails body conversion selection; a successfully read DTO can still violate field constraints. Test each through the HTTP entry point.

### Q126 [mid] Filter vs HandlerInterceptor vs AOP; execution order and use cases.
qid: f435dcc98296
objective: comparison

**60-second answer**

Filters wrap the servlet chain, so they can handle headers and security before MVC dispatch. Interceptors wrap mapped handler execution with preHandle and completion hooks. AOP surrounds proxied bean method calls, useful for service timings beyond HTTP. Unwinding occurs in reverse nesting order. A filter can short-circuit before a controller or interceptor runs.

**The concepts in practice**

For an inbound order call, start correlation in a servlet filter, attach handler-specific metadata in an interceptor after route mapping, and time a business method with AOP. An HTTP request rejected by the security chain never reaches that handler. A scheduled job calling the service through its proxy can still trigger the aspect.

**Interview follow-up**

Where would you place cleanup? Put thread-local cleanup in finally at the scope that installed it and consider async redispatch. A service aspect is the wrong place to assume every execution has a servlet request.

### Q127 [fresher] @Controller vs @RestController; @RequestParam vs @PathVariable vs @RequestBody.
qid: 02c6d60c988f
objective: comparison

**60-second answer**

Controller typically resolves view names unless a handler uses ResponseBody. RestController applies response-body semantics across its handlers. PathVariable identifies a resource such as /orders/{id}, RequestParam binds query values such as page size, and RequestBody deserializes a representation. Validate external values before domain updates.

**The concepts in practice**

For GET /orders/42?expand=lines, bind 42 with PathVariable and expand with RequestParam. For POST /orders, bind the JSON payload to a DTO with RequestBody. Returning "order" from an MVC Controller may select a view; from a RestController a string can become response content. The mapping and message converter determine the final response.

**Interview follow-up**

What if the client supplies a customerId in the body? Validate ownership using authenticated identity and server data. Deserialization proves only that the payload fit the DTO; it does not authorize the requested action.

### Q128 [mid] POST vs PUT vs PATCH; idempotency; safe and idempotent HTTP methods.
qid: e3005bdcadb3
objective: comparison

**60-second answer**

POST submits work or creates a subordinate resource. PUT replaces the target representation and is idempotent. PATCH applies partial changes; setting quantity to three is idempotent whereas incrementing it is not. Safe methods such as GET request no state change. Idempotence concerns the intended effect of repeats, so a repeated DELETE may return a different status.

**The concepts in practice**

For PUT /preferences/7 with locale=en, sending the same desired state twice leaves the locale en. PATCH replacing locale can also be idempotent; PATCH adding 1 to a counter is different. With POST /orders the client may lose the first response after commit, so an ordinary second POST can create a second order.

**Interview follow-up**

Does idempotence promise identical responses? A DELETE may first return 204 and later 404 while leaving the same resource absent. Describe intended resource effects separately from status codes, logs and request metrics. [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110)

### Q129 [senior] How do you design pagination, sorting, filtering and API versioning?
qid: 05c77a9ddefc

**60-second answer**

Offset pagination is convenient but becomes expensive at depth and shifts under inserts. A cursor encoding a stable order such as (createdAt,id) supports keyset pagination through indexed comparisons. Bound page size, allowlist sortable fields and parameterize filters. Introduce a new API version for incompatible contracts and preserve older clients during migration.

**The concepts in practice**

Suppose two orders share createdAt=T. A cursor containing only T can skip the second row when the next query uses createdAt>T. Order by (createdAt,id) and continue strictly after the last pair with matching filter and sort direction. An index with the same ordering helps keep reads proportional to page size.

**Interview follow-up**

What if a record changes its sort key while a user pages? It can move between pages even with keyset pagination. If snapshot-consistent exports are required, use a snapshot or fixed watermark with clearly defined update semantics.

### Q130 [mid] Global exception handling using @ControllerAdvice and @ExceptionHandler.
qid: 21c8712a4546

**60-second answer**

Centralize exception mappings with RestControllerAdvice and ExceptionHandler. Translate missing orders to 404, invalid input to 400 and conflicting updates to 409 when appropriate. Return a stable error code, safe detail and correlation ID. Log unexpected exceptions once with their stack internally so clients can report a traceable failure.

**The concepts in practice**

For an optimistic order conflict, the domain throws a specific conflict exception. The advice maps it to a stable code such as ORDER_CHANGED plus a safe recovery hint, while logs retain technical context and trace ID. A database connectivity problem deserves a server-side response and different telemetry. Catching Throwable and returning HTTP 200 prevents clients from distinguishing those cases.

**Interview follow-up**

How do you prove the contract? A MockMvc test should assert status, content type and machine-readable code for a conflict and malformed input, and check the absence of stack traces or secrets in unexpected-error responses.

### Q131 [mid] Bean Validation: @Valid vs @Validated; custom validators.
qid: 176450862f57
objective: comparison

**60-second answer**

Valid cascades into nested objects and triggers validation on supported MVC arguments. Spring's Validated supports groups and method-validation integration. Define a custom constraint annotation with a ConstraintValidator for rules such as start preceding end. Keep uniqueness enforced by a database constraint because concurrent requests can pass the same application check.

**The concepts in practice**

In a checkout DTO, validate the top-level list and cascade validation into each address or line item. A class-level constraint can compare startDate and endDate because it sees both fields together. For update groups, decide which fields are optional on an update versus required on creation and test both validation paths.

**Interview follow-up**

Can a validator check “email must be unique”? It may provide early feedback, but two validated requests can still race. Add a database uniqueness constraint and translate its violation to a meaningful API conflict. [Spring MVC validation](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-validation.html)

### Q132 [senior] How do you secure REST APIs? JWT, OAuth2, authentication and authorization.
qid: 6b67a983cbac

**60-second answer**

OAuth 2.0 defines delegated access. A resource server can receive a JWT access token, verify its signature with trusted keys, restrict algorithms and validate issuer, audience and expiry. Map trusted claims to authorities, then check resource ownership on each order access. Authentication identifies the caller and authorization decides which operation that caller may perform.

**The concepts in practice**

For GET /orders/9, a valid token for customer A establishes identity and permissions. The service must still verify order 9 belongs to A or that a specific privileged scope permits access. A correctly signed token issued to another audience is invalid for this service. Cache trusted signing keys with a rotation and refresh strategy.

**Interview follow-up**

What should the API return? Missing or invalid authentication generally leads to 401, and insufficient permission to 403. A deliberate 404 policy can conceal resource existence across tenants. Apply that policy consistently and log the reason internally.

### Q133 [mid] CORS vs CSRF; Spring Security filter chain.
qid: b62bdcb1a447
objective: comparison

**60-second answer**

CORS governs whether browser scripts from another origin can read responses, including preflight handling. CSRF concerns involuntary authenticated state changes with ambient credentials such as session cookies. Use CSRF protection for cookie-authenticated writes. Configure the Spring Security filter chain to handle preflight, extract credentials, authenticate and enforce access rules before dispatch.

**The concepts in practice**

Suppose a browser automatically attaches a session cookie to a state-changing request. The server needs a CSRF policy even if another origin cannot read the response. CORS controls browser access to responses and can trigger preflight for some requests. A server-to-server caller is outside that browser enforcement model.

**Interview follow-up**

How would you debug a failing browser request? Check whether OPTIONS preflight succeeds with the intended origin, methods, headers and credentials policy. Then separately verify the authentication and CSRF checks on the actual write.

### Q134 [senior] How do you implement API rate limiting and request correlation IDs?
qid: 8f715217d1ff

**60-second answer**

A token bucket per tenant or API key permits bounded bursts and refills at the allowed rate. Use an atomic shared counter or gateway enforcement when limits span replicas, and return 429 with retry guidance. Validate or generate a correlation ID at ingress, propagate it through logs and messages, and use trace context for causal spans.

**The concepts in practice**

With a bucket holding 20 tokens and refilling at 5 per second, an idle tenant can burst 20 calls; a sustained overload then gets rejections until more tokens arrive. If each of ten replicas grants that budget independently, the tenant's effective allowance can grow tenfold. Choose local versus coordinated enforcement deliberately.

**Interview follow-up**

How do you make a rejection diagnosable? Return the applicable retry guidance, emit tenant-safe aggregate metrics and preserve a validated correlation ID. Do not let arbitrary long client IDs become metric labels or raw log control characters.

## Spring & Spring Boot / Transactions, JPA & testing

### Q135 [senior] How does @Transactional work internally? Proxy-based behavior and self-invocation.
qid: 8ac933a2735d

**60-second answer**

A call through the Spring proxy reaches transaction advice, which resolves propagation and asks the transaction manager to begin or join work. It commits or rolls back on exit. Calling this.otherMethod() inside the target bypasses that proxy, so the inner annotation cannot start its requested transaction. Put the boundary on an externally invoked service or use TransactionTemplate.

**The concepts in practice**

Suppose checkout() calls this.reserve() where reserve declares REQUIRES_NEW. The Java call never leaves the target, so the transaction interceptor cannot suspend or create anything for that annotation. If checkout already has a transaction, reserve runs in that existing context. Moving reserve to another injected service changes the interception path. [Spring transaction reference](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)

**Interview follow-up**

How do you prove that the boundary works? Trigger an outer rollback and inspect committed state from a fresh transaction. If an independently committed reservation was intended, it should persist and its business consequences need explicit handling. [Spring transaction annotations](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)

### Q136 [senior] Propagation: REQUIRED, REQUIRES_NEW, SUPPORTS, MANDATORY, NOT_SUPPORTED.
qid: c6ac004ce024

**60-second answer**

REQUIRED joins or creates a transaction. REQUIRES_NEW suspends the outer one and commits independently, often needing another pooled connection. SUPPORTS joins if present. MANDATORY rejects calls without an existing transaction. NOT_SUPPORTED suspends an existing transaction for the duration. An independent audit write can survive a business rollback, so label its semantics carefully.

**The concepts in practice**

In checkout REQUIRED, a call to REQUIRED reserve joins the same physical transaction. A failure can mark it rollback-only. An audit method with REQUIRES_NEW can commit even if checkout later rolls back. With MANDATORY, calling outside a transaction is an immediate configuration or usage error. SUPPORTS and NOT_SUPPORTED serve different read and suspension needs.

**Interview follow-up**

Where can REQUIRES_NEW cause a capacity problem? If every worker holds an outer connection and waits for a second inner one, the pool can be exhausted. Size and bound concurrency or redesign the audit write around a durable event.

The classic trap: an inner REQUIRED method that throws joins the outer transaction and marks the shared transaction rollback-only. If the outer method catches that exception and carries on, the commit at the end fails with UnexpectedRollbackException, because the physical transaction can no longer commit. Either let the exception propagate, or give the inner call REQUIRES_NEW when it truly must succeed or fail independently. SUPPORTS adapts to the caller: it runs transactionally inside one and non-transactionally outside, so it suits read helpers. NOT_SUPPORTED suspends the caller's transaction, for example around a long call that should not hold a database connection open.

### Q137 [senior] Isolation levels; dirty read, non-repeatable read and phantom read.
qid: 808e5327d455

**60-second answer**

Dirty reads expose uncommitted writes. Non-repeatable reads see changed values for the same row and phantom reads see a changed matching set. Read committed prevents dirty reads. Repeatable read protects reread rows, with phantom behavior depending on the engine. Serializable aims for a serial-equivalent history and may abort conflicting work. Retry the entire aborted transaction.

**The concepts in practice**

Session A reads stock=5. B commits stock=4; A's second SELECT can see 4 under read committed. A predicate such as all unpaid orders can also gain rows between statements. PostgreSQL repeatable read uses a consistent snapshot and prevents ordinary phantom reads there, yet concurrent transactions can still violate a cross-row business rule through write skew.

**Interview follow-up**

What does serializable change? The database can abort a transaction whose history cannot safely serialize. Retry the complete decision in a fresh transaction and bound retries under contention. External calls inside a retried block need separate idempotency. [PostgreSQL isolation levels](https://www.postgresql.org/docs/current/transaction-iso.html)

### Q138 [mid] Rollback rules; checked vs unchecked exception behavior.
qid: fbd946739c0d
objective: comparison

**60-second answer**

Spring's usual declarative default rolls back on RuntimeException and Error. A checked exception ordinarily allows commit unless rollbackFor or a configured policy changes that. Catching and suppressing an exception may hide it from the interceptor. A joined transaction already marked rollback-only can still fail at outer commit. Verify by checking persisted state after the call.

**The concepts in practice**

A service debits an account then throws a checked BusinessException. Under ordinary Spring defaults, if it escapes without a matching rollback rule the transaction can commit. If a joined inner scope marks rollback-only, catching the exception in the outer scope does not clear that marker. A later commit attempt can surface UnexpectedRollbackException.

**Interview follow-up**

How should you choose rollback rules? Decide whether the exception represents an accepted business outcome or a failed atomic change. Verify the final database records with integration tests for both checked and unchecked paths.

### Q139 [senior] Optimistic vs pessimistic locking; @Version and lost updates.
qid: 16b6e2b38dbe
objective: comparison

**60-second answer**

Optimistic locking includes a version in the update predicate and increments it. If another writer wins, the stale update affects zero rows and JPA reports a conflict. Reload and retry only if the business decision still holds. Pessimistic locking acquires a database lock early, trading fewer conflicts for waiting and deadlock risks. Keep lock duration short.

**The concepts in practice**

Two shoppers both load item 8 with stock=1 and version=12. Writer A decrements stock and commits version 13. B's update WHERE id=8 AND version=12 changes zero rows, so B must reread before deciding whether purchase is possible. Blindly retrying the old update would defeat the inventory invariant.

**Interview follow-up**

When is a pessimistic lock attractive? With very high contention and short transactions, serialization can prevent repeated wasted work. Keep remote calls outside the locked section and acquire multiple locks in a consistent order to reduce deadlocks.

### Q140 [mid] Entity lifecycle; persistence context; dirty checking and flush vs commit.
qid: e466c3dc7054
objective: comparison

**60-second answer**

A new entity becomes managed via persist. Detached objects no longer receive automatic dirty tracking, and merge returns a managed copy. Remove schedules deletion. The persistence context tracks managed changes and flush sends SQL to the database, possibly before a query. Commit finalizes the transaction. A flushed update can still be rolled back.

**The concepts in practice**

Load an order inside a persistence context and change its address. On flush the provider detects a dirty managed entity and issues SQL even without another save call. Detach the entity first and those changes cease to be tracked. merge copies detached state into a managed instance, so later edits should target its returned value.

**Interview follow-up**

Why might an INSERT error appear earlier than commit? An explicit flush or query may force SQL emission. Conversely a deferred constraint can fail at commit after flush succeeds. Observe final state through a separate transaction.

### Q141 [senior] Lazy vs eager loading; N+1 problem; fetch join and entity graphs.
qid: 3d0255bbf8e2
objective: comparison

**60-second answer**

Lazy associations load on access within a usable persistence context. Eager specifies availability but need not produce one join. Listing orders then reading each customer can issue 1+n queries. Fetch the needed association with a fetch join, entity graph or DTO projection. Avoid collection fetch joins with offset pagination; page root IDs first and fetch details in a second query.

**The concepts in practice**

Listing 20 orders with 20 distinct customers can produce one order query plus 20 customer queries during mapping. Measure SQL counts for several page sizes; a count rising with N exposes the pattern. A DTO projection can return exactly the fields the response needs, while a targeted fetch plan keeps entity behavior for update use cases.

**Interview follow-up**

Why be careful fetching a to-many collection with pagination? The join multiplies rows per order and page limits can apply at the wrong level or force expensive in-memory handling. Page IDs using the root sort first, then fetch the details for those IDs.

### Q142 [mid] Cascade types vs orphanRemoval; owning side of relationships.
qid: 410d80080ca5
objective: comparison

**60-second answer**

Cascade propagates selected entity operations, for example persist from order to lines. orphanRemoval deletes a privately owned child removed from its relationship. The owning side controls the database link, usually the child with the foreign key. Maintain both sides in helper methods and avoid cascading removal into shared reference data.

**The concepts in practice**

Removing an OrderLine from Order.lines with orphanRemoval can delete that child when the unit of work flushes. Cascading persist instead governs what happens when saving a new aggregate. In a bidirectional mapping where OrderLine owns order_id, update both child.order and the parent collection so memory and database state agree.

**Interview follow-up**

What about a Product referenced by many lines? It has an independent lifecycle. Cascading REMOVE from a line into Product could delete shared data or fail with a constraint. Model private children and shared references differently.

### Q143 [mid] JPQL vs native SQL vs derived queries vs JPA Specification.
qid: 5a11241dc830
objective: comparison

**60-second answer**

Derived query names suit short fixed predicates. JPQL queries entities and associations portably. Native SQL exposes database-specific operators and tuned plans. Specifications compose optional criteria such as status and date range. Inspect generated SQL and execution plans for important queries regardless of which interface produced them.

**The concepts in practice**

For a simple lookup by externalId, a derived method is concise. For an order summary joining customer names, JPQL plus projection can keep the result small. For optional status, country and date filters, build predicates using Specifications. For an engine-specific reporting query, native SQL permits the needed window function or hint.

**Interview follow-up**

What would you inspect before choosing native SQL for speed? Compare generated SQL, indexes, bind values and the execution plan under realistic cardinality. An inefficient predicate or missing index stays inefficient regardless of which repository syntax produced it.

### Q144 [senior] How do you test controllers, services and repositories? JUnit, Mockito, MockMvc, Testcontainers.
qid: 5fbb74c5c37d

**60-second answer**

Exercise controllers with MockMvc for routing, serialization, validation and security responses. Instantiate services with JUnit and Mockito or fakes to verify business decisions and failure paths. Use repository integration tests against the real engine in Testcontainers for constraints, locking and dialect behavior. Include a test crossing a real commit boundary for deferred constraint failures.

**The concepts in practice**

For POST /orders, test invalid quantity returns 400 at the controller; separately test OrderService rejects a duplicate with a fake gateway; then use the real production database dialect to test a unique constraint and concurrent inserts. A single mocked repository cannot establish that a migration or transaction boundary behaves correctly.

**Interview follow-up**

Which tests should cross the whole stack? Keep a small set for critical workflows such as replay after a lost response. Verify both HTTP behavior and durable state. Put numerous validation combinations and domain edge cases in faster focused tests.
