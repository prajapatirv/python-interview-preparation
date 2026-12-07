# Spring Boot, HTTP and persistence

Questions 115–144 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Trace a checkout conflict

Two transactions read inventory with version 8. The first decrements stock and updates the version to 9. The second update includes WHERE version = 8 and changes zero rows. Translate the optimistic conflict into a domain decision after rollback. A retry needs a fresh transaction and a fresh stock check. Test the race with separate connections against the production database engine. A single test transaction cannot reproduce this interleaving.

## Spring & Spring Boot / Spring core & Boot internals

### Q115 [fresher] What problem does Spring solve? Explain IoC and Dependency Injection.
qid: 433601e8bed7
objective: concept
roles: backend

**60-second answer**

Spring's container constructs application objects, assembles their dependencies and manages lifecycle and cross-cutting behavior. With constructor injection, CheckoutService receives a PaymentGateway supplied by configuration. This makes dependencies visible and allows a unit test to pass a fake gateway without starting the container.

**The concepts in practice**

Imagine CheckoutService creates new CardGateway() internally. Changing the payment provider now requires editing checkout logic and ordinary tests can accidentally call the provider. Accepting a PaymentGateway constructor parameter separates assembly from use. Spring chooses a configured implementation when constructing the service; a test passes a recording fake and verifies the charge request.

**Mental model and common misconceptions**

Think of a Spring application as two separate things: the objects, and a wiring plan that says which object receives which collaborator. Inversion of control is the principle that the framework, not your code, decides when objects are created and connected; dependency injection is the most common mechanism for it, and callbacks, events and the template-method pattern are other forms of the same principle. The practical payoff is replaceability and testability, not fewer lines of code.

Common misconceptions: "Spring is only dependency injection" (it also supplies transactions, security, caching and scheduling by wrapping beans in proxies); "dependency injection needs a framework" (passing a collaborator to a constructor by hand is dependency injection); "everything should be a bean" (pure domain objects and value objects should stay plain Java).

**Interview follow-up**

Where does inversion of control occur? The application declares needed collaborators and callbacks while the container controls when to create, wire and manage them. DI is one mechanism for achieving that inversion. Domain objects that need no framework services can still be ordinary Java objects.

### Q116 [mid] BeanFactory vs ApplicationContext; bean lifecycle and lifecycle callbacks.
qid: e2b69a53d0b6
objective: comparison
roles: backend

**60-second answer**

BeanFactory provides bean definitions and dependency resolution. ApplicationContext adds facilities such as events, resource loading and application-wide post-processors. A typical singleton is instantiated, injected, processed before initialization, initialized through callbacks such as PostConstruct and then possibly wrapped in a proxy. On context shutdown destruction callbacks release resources.

**The concepts in practice**

At startup a bean definition describes how to construct an object. Post-processors can modify definitions or customize created objects. A bean may therefore be returned to a caller as a transactional proxy. ApplicationContext also publishes events and resolves resources. Initialization order matters when a component expects injected collaborators to be available.

**Mental model and common misconceptions**

The lifecycle is a pipeline: a bean definition (a recipe) becomes an instance, dependencies are injected, post-processors run, initialization callbacks run, and only then is the bean handed out and, later, destroyed. The single most useful fact is that the object a caller receives is often not the one your constructor built: a post-processor can replace it with a proxy after initialization, which is how transactions, caching and security get attached.

Common misconceptions: "PostConstruct runs on the proxy" (it runs on the raw object during initialization, before the proxy exists, so a transactional annotation on that method has no effect); "the container destroys every bean" (it does not manage the destruction of prototype beans, so the caller must release their resources); "BeanFactory and ApplicationContext are rival choices" (Boot always uses an ApplicationContext, which preinstantiates singletons at startup so wiring errors fail fast, whereas a bare BeanFactory creates them lazily on first use).

**Interview follow-up**

What if a constructor starts a thread that calls another method immediately? The bean can escape before injection and post-processing finish. Defer startup work to the appropriate lifecycle stage, and pair any worker creation with a bounded shutdown callback.

### Q117 [fresher] @Component vs @Service vs @Repository vs @Controller.
qid: ee70c10e1d1a
objective: comparison
roles: backend

**60-second answer**

Component is the general scan marker. Service names an application or domain service. Repository identifies persistence components and supports exception translation when configured. Controller participates in MVC request handling. Pick stereotypes by responsibility so readers can follow an order request from controller to service to database.

**The concepts in practice**

Trace GET /orders/7 to an OrderController, an OrderService enforcing ownership and an OrderRepository loading data. All three can be scanned as components, while MVC and persistence infrastructure use the more specific metadata. A class placed outside the scan base package may have the correct annotation and still never be registered.

**Mental model and common misconceptions**

The four annotations are one mechanism with different labels. Service, Repository and Controller are specializations of Component, and component scanning treats them identically. The extra meaning is narrow: Repository enables translation of persistence exceptions into Spring's data-access hierarchy, and Controller is what MVC looks for when it builds its handler mappings. Service carries no extra behavior today; it documents intent.

Common misconceptions: "a Service annotation makes the class transactional" (transactions need their own annotation or configuration); "any annotated class is registered" (scanning covers only the application's base package and below, so a class outside it is silently ignored); "the layer names are enforced" (nothing stops a Repository from calling a Controller, so the layering is a convention you keep).

**Interview follow-up**

How would you diagnose “no qualifying bean”? Check scan scope, active profiles, conditions and candidate type before adding manual new calls. Creating the missing service yourself can bypass transaction, validation and lifecycle processing.

### Q118 [mid] @Bean vs @Component; @Configuration and proxyBeanMethods.
qid: fd039a6c3d44
objective: comparison
roles: backend

**60-second answer**

Component scanning discovers annotated classes. A Bean method registers the object it returns, useful for a third-party client. In full Configuration mode, proxied calls between bean methods return the container-managed instance for that scope. With proxyBeanMethods=false a direct call is ordinary Java. Inject dependencies as method parameters to avoid depending on interception.

**The concepts in practice**

A payment SDK client comes from a vendor JAR. Define a Bean method that builds it with endpoint and timeout settings. For a second Bean that needs it, accept the SDK client as a method parameter. This works even with configuration-method proxying disabled and makes the dependency visible to the container.

**Mental model and common misconceptions**

Ask who owns the construction. With Component you own the class and Spring builds it. With Bean you write the construction code and Spring registers whatever the method returns, which is the only option for classes you cannot annotate, such as a vendor client, and for objects that need conditional or parameterized setup. A Configuration class is, by default, subclassed by Spring so that one Bean method calling another returns the already-registered singleton instead of running the method again.

Common misconceptions: "a Bean method in a Component class behaves like one in a Configuration class" (without the subclassing, which Spring calls lite mode, a call between Bean methods is ordinary Java and creates a second object); "turning proxyBeanMethods off is risky" (Spring Boot's own configurations do it for faster startup, and it is safe as long as dependencies arrive as method parameters); "Bean methods must be instance methods" (a static one is needed for infrastructure beans that must exist before the configuration class itself is processed).

**Interview follow-up**

What bug can a direct call hide? Calling client() from another factory method in lite mode can create a second client and connection pool. Test object identity and resource shutdown if configuration ownership is unclear.

### Q119 [fresher] Constructor vs setter vs field injection; why is constructor injection preferred?
qid: f13d508c2820
objective: comparison
roles: backend

**60-second answer**

Constructor injection requires collaborators up front, supports final fields and works in plain unit tests. Setter injection suits genuinely optional dependencies with defaults. Field injection hides requirements from constructors and complicates tests. A long constructor often indicates a service owns too many responsibilities.

**The concepts in practice**

For OrderService(repository,clock), a unit test can build the exact object and supply a fixed clock. An uninitialized field-injected service can be instantiated successfully and fail later only when handling an order. Constructor injection moves missing required dependencies into the construction contract and supports immutability of fields.

**Mental model and common misconceptions**

A dependency is part of an object's contract, so the constructor is the natural place to declare it: an object that cannot be constructed without its collaborators can never exist in a half-wired state, and its fields can be final. Field injection hides the contract and lets the class be built, by a test or by hand, in a state where it fails later with a NullPointerException.

Common misconceptions: "Autowired is required on a constructor" (when a class has a single constructor it is used automatically); "constructor injection is only about style" (it also exposes design problems, because a constructor with eight parameters is a visible warning that the class does too much); "field injection avoids circular dependencies" (it only hides them, which is why Boot rejects circular references by default and constructor injection reports them at startup).

**Interview follow-up**

When is setter injection appropriate? For a truly optional policy with a safe default, document what happens when the setter is never called. Avoid setters that can swap required collaborators while requests are in flight.

### Q120 [fresher] Singleton, prototype, request and session bean scopes.
qid: 9195a3e1c493
objective: concept
roles: backend

**60-second answer**

Singleton normally gives one instance per bean definition per container. Prototype creates a fresh instance on each lookup, with cleanup left to the caller. Request and session scopes bind instances to web lifetimes. Injecting a prototype directly into a singleton resolves it only once; use a provider or scoped proxy for repeated lookup.

**The concepts in practice**

If a singleton InvoiceService receives a prototype Formatter in its constructor, it holds that one formatter for its own lifetime. ObjectProvider.getObject obtains a fresh prototype at each operation. A request-scoped dependency in a singleton usually needs a provider or scoped proxy that resolves the active request on use.

**Mental model and common misconceptions**

A scope is a lifetime and sharing rule attached to a bean definition. Singleton means one instance per container, which is not the same as the classic design pattern: two containers hold two instances, and nothing stops you building the class yourself. The recurring bug is the captive dependency, where a long-lived bean holds on to a short-lived one that it received only once.

Common misconceptions: "a prototype injected into a singleton is created for each call" (injection happens once, when the singleton is built; use a provider or a lookup to get a fresh one); "singleton means thread-safe" (it means shared, so mutable fields are shared between concurrent requests); "request scope works anywhere" (a request-scoped bean is only valid inside a request, and injecting it into a singleton requires a scoped proxy that resolves the current one on each call).

**Interview follow-up**

Does singleton imply thread safety? A singleton controller can serve concurrent requests. Keep request state on the call stack or in a correctly scoped object. A mutable field holding the current customer can be overwritten by another request.

### Q121 [mid] @Primary vs @Qualifier; @Lazy; circular dependency resolution.
qid: cea720ef06b8
objective: comparison
roles: backend

**60-second answer**

Primary chooses a default among matching beans, while Qualifier narrows the eligible candidates, for example selecting the refund gateway. Lazy defers creation or injects a lazy proxy. A constructor cycle prevents eager construction from finding a starting point. Move shared work into a separate collaborator or revise ownership before considering deferred resolution.

**The concepts in practice**

Suppose CardGateway and WalletGateway implement the same interface. Primary can express the default for most injection sites; Qualifier("refund") marks a specific choice where policy requires it. Lazy creation postpones initialization cost and can also postpone discovery of a configuration error until the first request.

**Mental model and common misconceptions**

Injection resolves by type first, then narrows. If one candidate matches, it is used; if several do, Qualifier selects by name, Primary marks the default, and as a last resort the parameter name is compared with the bean name. An explicit qualifier wins over Primary, so Primary is the default and Qualifier is the exception. Injecting the whole set (a list or a map of the implementations) is the clean way to express a strategy pattern.

Common misconceptions: "two Primary beans of one type are fine" (that fails with a not-unique error); "Lazy fixes a circular dependency" (it postpones the failure and leaves the design problem in place, which is why Boot 2.6 and later reject circular references unless you opt in); "Qualifier is only for names" (it can also be a custom annotation that documents the role of the bean).

**Interview follow-up**

How would you fix A needing B and B needing A? Trace which operation owns the workflow. Extract orchestration into a third service or move a shared policy behind a smaller dependency. A lazy proxy can defer a dependency while leaving the conceptual cycle in place.

### Q122 [senior] How does Spring Boot auto-configuration work? @Conditional annotations.
qid: 7cea8c83e084
objective: concept
roles: backend

**60-second answer**

Boot imports candidate auto-configurations and evaluates conditions on classes, properties, application type and existing beans. A datasource configuration can back off when the user supplies a DataSource. Inspect the condition evaluation report when a component is unexpectedly present or absent, then verify the classpath and effective properties.

**The concepts in practice**

Adding a JDBC driver and a starter changes available classes and may enable a candidate data configuration. A user-defined bean can satisfy a missing-bean check and make a default back off. The resulting graph depends on definitions and configuration conditions, explaining why two services using the same starter can start with different beans.

**Mental model and common misconceptions**

Auto-configuration is a list, not a scan. Boot reads the candidate configuration classes named in a metadata file inside its jars and evaluates the conditions on each one, such as a class being present, a property having a value or no bean of the type existing yet. User-defined beans are registered first, which is why a default can back off when you supply your own: the missing-bean condition then fails.

Common misconceptions: "auto-configuration scans your packages" (it does not; only your own code is scanned); "a missing bean means a bug in Boot" (it nearly always means a condition evaluated false, and the condition report, printed when you run with the debug flag, names the exact predicate); "excluding an auto-configuration removes the need for its dependencies" (an exclusion stops the configuration, but anything else that depends on its beans will fail at startup).

**Interview follow-up**

How would you prove the cause of a missing bean? Inspect the condition report for the specific configuration, the failing predicate and the detected inputs. Then write a small context-startup test covering the property or classpath combination you rely on. [Spring Boot auto-configuration](https://docs.spring.io/spring-boot/reference/using/auto-configuration.html)

### Q123 [mid] Spring Boot starters; embedded server; application startup lifecycle.
qid: 66471ea14d70
objective: concept
roles: backend

**60-second answer**

A starter bundles related dependencies. Auto-configuration reacts to what is on the classpath. SpringApplication prepares the environment and context, loads definitions and refreshes it, creating beans and the embedded web server in a web application. Runners execute before application-ready signaling. Tie traffic admission to readiness when startup includes warm-up.

**The concepts in practice**

A web starter typically brings server and MVC libraries, but a dependency bundle alone does not create an application. During refresh the context constructs appropriate components and the embedded server. A process may bind a port before expensive warm-up completes, so distinguish an open TCP socket from readiness to accept production traffic.

**Mental model and common misconceptions**

A starter is only a dependency descriptor: it contains no code, it just pulls in a coherent set of libraries. The behavior comes from auto-configuration reacting to what is now on the classpath. Startup then follows a fixed order: prepare the environment, create the context, refresh it (which instantiates the singletons and, in a web application, creates and then starts the embedded server), and finally run any runners before announcing readiness.

Common misconceptions: "the server starts first and beans afterwards" (the port is opened at the end of the refresh, after the singletons exist, but runners execute after that, so an open port does not mean warm-up has finished); "a started process is a ready one" (readiness is a separate signal that you drive from health checks); "liveness and readiness are the same probe" (readiness removes an instance from traffic, whereas a failing liveness probe restarts it, so tying liveness to a downstream service can restart a healthy fleet).

**Interview follow-up**

How should a slow warm-up interact with Kubernetes? Use a startup probe or adequate startup budget, then readiness for admission. Making liveness depend on a temporary slow downstream can restart every replica into the same failure.

### Q124 [mid] How do profiles and externalized configuration work?
qid: 31955fe613fa
objective: concept
roles: backend

**60-second answer**

Profiles select environment-specific beans or property documents. Boot combines packaged defaults with external files, environment variables and command-line settings according to property-source precedence. Bind related settings to validated ConfigurationProperties. During incident diagnosis inspect the effective value and its origin while redacting credentials.

**The concepts in practice**

For a service connecting to a development or production database, keep one binary and supply a different URL and credentials externally. A validated configuration object can fail startup on an absent URL or invalid duration. Treat profile choice as deployment input and log the active profiles and safe setting origins for diagnosis.

**Mental model and common misconceptions**

Externalized configuration separates what the code is from where it runs: one artifact, many environments. Boot gathers property sources in a defined order of precedence, with command-line arguments and environment variables overriding files, and profile-specific files overriding the general one. A relaxed binding rule maps an environment variable such as SPRING_DATASOURCE_URL onto the property spring.datasource.url, which is how containers configure an application without editing files.

Common misconceptions: "a profile is a different build" (it only selects beans and property documents at startup); "Value and ConfigurationProperties are interchangeable" (the second binds a typed, validated group of settings and supports relaxed names, so it fails fast on bad values, whereas scattered Value fields do not); "profiles are the place for secrets" (credentials belong in the platform's secret store, injected as environment variables or mounted files).

**Interview follow-up**

How do you test precedence? Launch a context with conflicting file and environment/test overrides and assert the bound value for the actual deployment style. Keep secret values out of diagnostics and avoid assuming that merely editing a packaged default overrides an external value.

## Spring & Spring Boot / Spring MVC, REST & validation

### Q125 [mid] Explain request flow from DispatcherServlet to controller and response.
qid: ca62a684df85
objective: concept
roles: backend

**60-second answer**

A servlet filter chain receives the HTTP request, then DispatcherServlet locates a handler via HandlerMapping. A HandlerAdapter resolves arguments, converts the body, applies validation and invokes the controller. A return-value handler selects view rendering or an HTTP message converter for JSON. Exception resolvers can translate failures into responses.

**The concepts in practice**

For POST /orders, the servlet filter chain can reject unauthorized access before MVC. Otherwise the handler mapping finds the method, the adapter selects a JSON converter and resolves the DTO, and validation may fail before user code executes. On success the method returns a representation which is converted to bytes with an appropriate content type.

**Mental model and common misconceptions**

Picture the request as passing through concentric layers on the way in and unwinding on the way out: the servlet container, the filter chain, the DispatcherServlet, the handler mapping that picks the method, interceptors, argument resolution and body conversion, validation, the controller, then the return-value handling that serializes the response. Each layer can end the request early, and each knows different things.

Common misconceptions: "ControllerAdvice handles every exception" (an exception thrown in a servlet filter happens outside the DispatcherServlet, so the advice never sees it); "a 404 means the controller returned not found" (more often no handler matched the path or method, which is decided before your code runs); "validation happens in the controller" (for a request body, argument resolution validates before your method body starts, so a failure never reaches your code).

**Interview follow-up**

How can you distinguish 404, 415 and a validation failure? A missing route fails handler lookup; unsupported input media type fails body conversion selection; a successfully read DTO can still violate field constraints. Test each through the HTTP entry point.

### Q126 [mid] Filter vs HandlerInterceptor vs AOP; execution order and use cases.
qid: f435dcc98296
objective: comparison
roles: backend

**60-second answer**

Filters wrap the servlet chain, so they can handle headers and security before MVC dispatch. Interceptors wrap mapped handler execution with preHandle and completion hooks. AOP surrounds proxied bean method calls, useful for service timings beyond HTTP. Unwinding occurs in reverse nesting order. A filter can short-circuit before a controller or interceptor runs.

**The concepts in practice**

For an inbound order call, start correlation in a servlet filter, attach handler-specific metadata in an interceptor after route mapping, and time a business method with AOP. An HTTP request rejected by the security chain never reaches that handler. A scheduled job calling the service through its proxy can still trigger the aspect.

**Mental model and common misconceptions**

The three mechanisms differ in what they can see. A filter sees only the servlet request and response, so it suits cross-cutting HTTP concerns such as correlation ids, compression and authentication. An interceptor runs after the handler has been chosen, so it can see which controller method will run. An aspect wraps calls on Spring beans and knows nothing about HTTP, so it also works for scheduled jobs and message consumers. Entry runs outermost to innermost; the completion hooks unwind in reverse.

Common misconceptions: "an interceptor runs before the security filter chain" (filters wrap the whole dispatch, so security has already decided); "an aspect applies to any method call" (only calls that pass through the proxy, so a call inside the same class is not advised); "interceptors see async work" (the handler is dispatched again when an asynchronous request completes, so completion and cleanup logic must allow for that).

**Interview follow-up**

Where would you place cleanup? Put thread-local cleanup in finally at the scope that installed it and consider async redispatch. A service aspect is the wrong place to assume every execution has a servlet request.

### Q127 [fresher] @Controller vs @RestController; @RequestParam vs @PathVariable vs @RequestBody.
qid: 02c6d60c988f
objective: comparison
roles: backend

**60-second answer**

Controller typically resolves view names unless a handler uses ResponseBody. RestController applies response-body semantics across its handlers. PathVariable identifies a resource such as /orders/{id}, RequestParam binds query values such as page size, and RequestBody deserializes a representation. Validate external values before domain updates.

**The concepts in practice**

For GET /orders/42?expand=lines, bind 42 with PathVariable and expand with RequestParam. For POST /orders, bind the JSON payload to a DTO with RequestBody. Returning "order" from an MVC Controller may select a view; from a RestController a string can become response content. The mapping and message converter determine the final response.

**Mental model and common misconceptions**

Map each part of an HTTP request to its natural role: the path identifies the resource, the query string refines how to read it, the body carries a representation, and headers carry metadata. RestController is Controller plus ResponseBody, so return values are written by a message converter instead of being treated as view names.

Common misconceptions: "RequestParam is optional by default" (it is required, and a missing one produces a 400 unless you set a default or mark it optional; the same is true of RequestBody); "binding the body proves the request is allowed" (it proves only that the JSON fit the class, and authorization is a separate check against the authenticated user); "a path variable and a query parameter are interchangeable" (they behave differently for caching, routing and API design, because the path is part of the resource's identity).

**Interview follow-up**

What if the client supplies a customerId in the body? Validate ownership using authenticated identity and server data. Deserialization proves only that the payload fit the DTO; it does not authorize the requested action.

### Q128 [mid] POST vs PUT vs PATCH; idempotency; safe and idempotent HTTP methods.
qid: e3005bdcadb3
objective: comparison
roles: backend

**60-second answer**

POST submits work or creates a subordinate resource. PUT replaces the target representation and is idempotent. PATCH applies partial changes; setting quantity to three is idempotent whereas incrementing it is not. Safe methods such as GET request no state change. Idempotence concerns the intended effect of repeats, so a repeated DELETE may return a different status.

**The concepts in practice**

For PUT /preferences/7 with locale=en, sending the same desired state twice leaves the locale en. PATCH replacing locale can also be idempotent; PATCH adding 1 to a counter is different. With POST /orders the client may lose the first response after commit, so an ordinary second POST can create a second order.

**Mental model and common misconceptions**

HTTP defines three separate properties. A safe method is not meant to change server state (GET, HEAD, OPTIONS). An idempotent method has the same intended effect when repeated (the safe ones plus PUT and DELETE). A cacheable response may be reused. The reason idempotence matters in practice is that clients, proxies and gateways may retry idempotent requests automatically after a timeout, so a method that claims the property but is not idempotent corrupts data under retries.

Common misconceptions: "idempotent means the same response" (the end state is what must match, so a repeated DELETE may return 404); "PATCH is idempotent" (only if the patch states a final value rather than a change, so set quantity to three is, add one is not); "POST can never be made safe to retry" (an idempotency key stored with the first result makes a retry return the original outcome instead of creating a second order); "a GET may update a counter" (prefetchers and crawlers will trigger it).

**Interview follow-up**

Does idempotence promise identical responses? A DELETE may first return 204 and later 404 while leaving the same resource absent. Describe intended resource effects separately from status codes, logs and request metrics. [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110)

### Q129 [senior] How do you design pagination, sorting, filtering and API versioning?
qid: 05c77a9ddefc
objective: design
roles: backend

**60-second answer**

Offset pagination is convenient but becomes expensive at depth and shifts under inserts. A cursor encoding a stable order such as (createdAt,id) supports keyset pagination through indexed comparisons. Bound page size, allowlist sortable fields and parameterize filters. Introduce a new API version for incompatible contracts and preserve older clients during migration.

**The concepts in practice**

Suppose two orders share createdAt=T. A cursor containing only T can skip the second row when the next query uses createdAt>T. Order by (createdAt,id) and continue strictly after the last pair with matching filter and sort direction. An index with the same ordering helps keep reads proportional to page size.

**Mental model and common misconceptions**

Pagination is really a contract about stability while the data changes. Offset paging says "give me rows 40 to 59", which is position-based: the database must walk past every skipped row, so deep pages get slower, and an insert before the window shifts everything, repeating or skipping rows. Keyset paging says "give me rows after this one", which is value-based: it seeks straight into an index, stays fast at any depth and is unaffected by inserts before the cursor.

Common misconceptions: "keyset paging can jump to page 50" (it moves forward and backward from a known row, which is the price of its speed); "the cursor can hold just the timestamp" (rows that share it get skipped, so the cursor needs a unique tiebreaker such as the id); "a total count is free" (counting a large filtered set is itself an expensive query, so offer it only when needed); "sort by any field the client names" (sortable fields must be allowlisted, and each needs an index that matches the order). For versioning, prefer additive, backward-compatible changes first and reserve a new version for genuinely breaking contracts.

**Interview follow-up**

What if a record changes its sort key while a user pages? It can move between pages even with keyset pagination. If snapshot-consistent exports are required, use a snapshot or fixed watermark with clearly defined update semantics.

### Q130 [mid] Global exception handling using @ControllerAdvice and @ExceptionHandler.
qid: 21c8712a4546
objective: concept
roles: backend

**60-second answer**

Centralize exception mappings with RestControllerAdvice and ExceptionHandler. Translate missing orders to 404, invalid input to 400 and conflicting updates to 409 when appropriate. Return a stable error code, safe detail and correlation ID. Log unexpected exceptions once with their stack internally so clients can report a traceable failure.

**The concepts in practice**

For an optimistic order conflict, the domain throws a specific conflict exception. The advice maps it to a stable code such as ORDER_CHANGED plus a safe recovery hint, while logs retain technical context and trace ID. A database connectivity problem deserves a server-side response and different telemetry. Catching Throwable and returning HTTP 200 prevents clients from distinguishing those cases.

**Mental model and common misconceptions**

The design principle is to let the domain say what went wrong and let one place decide how that appears over HTTP. Business code throws meaningful exceptions; a single advice class maps them to a status, a stable machine-readable code and a safe message. A standard problem-details body (RFC 9457, which replaced RFC 7807 and which Spring 6 supports directly) gives clients one predictable shape. The most specific matching exception handler wins.

Common misconceptions: "the advice handles everything" (it applies to exceptions raised while handling a request in a controller, not to those thrown earlier in a servlet filter or after the response has been committed); "return 200 with an error body to keep clients simple" (it breaks monitoring, retries and caches that rely on status codes); "put the stack trace in the response to help the caller" (that leaks internals, so return a correlation id and log the detail once on the server).

**Interview follow-up**

How do you prove the contract? A MockMvc test should assert status, content type and machine-readable code for a conflict and malformed input, and check the absence of stack traces or secrets in unexpected-error responses.

### Q131 [mid] Bean Validation: @Valid vs @Validated; custom validators.
qid: 176450862f57
objective: comparison
roles: backend

**60-second answer**

Valid cascades into nested objects and triggers validation on supported MVC arguments. Spring's Validated supports groups and method-validation integration. Define a custom constraint annotation with a ConstraintValidator for rules such as start preceding end. Keep uniqueness enforced by a database constraint because concurrent requests can pass the same application check.

**The concepts in practice**

In a checkout DTO, validate the top-level list and cascade validation into each address or line item. A class-level constraint can compare startDate and endDate because it sees both fields together. For update groups, decide which fields are optional on an update versus required on creation and test both validation paths.

**Mental model and common misconceptions**

Keep three kinds of rule apart. A constraint on one object's own fields (not blank, positive, start before end) belongs in Bean Validation. A rule that needs other data or state (the account has enough balance) belongs in the service. A rule about uniqueness belongs in the database, because only the database can serialize concurrent requests. Valid, from the Jakarta specification, triggers validation and cascades into nested objects; Validated, from Spring, adds validation groups and, placed on a class, enables validation of method arguments through a proxy.

Common misconceptions: "Valid on a service method parameter works on its own" (it needs the class marked Validated so a proxy applies it); "all validation failures throw one exception" (a failed request body, a failed path or query parameter and a failed method-level check surface as different exception types, which an exception advice must map separately); "a validator that checks the database makes the field unique" (two requests can both pass the check before either inserts).

**Interview follow-up**

Can a validator check “email must be unique”? It may provide early feedback, but two validated requests can still race. Add a database uniqueness constraint and translate its violation to a meaningful API conflict. [Spring MVC validation](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-validation.html)

### Q132 [senior] How do you secure REST APIs? JWT, OAuth2, authentication and authorization.
qid: 6b67a983cbac
objective: design
roles: backend

**60-second answer**

OAuth 2.0 defines delegated access. A resource server can receive a JWT access token, verify its signature with trusted keys, restrict algorithms and validate issuer, audience and expiry. Map trusted claims to authorities, then check resource ownership on each order access. Authentication identifies the caller and authorization decides which operation that caller may perform.

**The concepts in practice**

For GET /orders/9, a valid token for customer A establishes identity and permissions. The service must still verify order 9 belongs to A or that a specific privileged scope permits access. A correctly signed token issued to another audience is invalid for this service. Cache trusted signing keys with a rotation and refresh strategy.

**Mental model and common misconceptions**

Separate four questions. Authentication asks who is calling. Authorization asks what that caller may do, and it has two levels: coarse (a scope or role allows this kind of operation) and fine (this specific order belongs to this caller). Skipping the fine level is the classic broken object-level authorization flaw, which tops the OWASP API Security list. A JWT is a signed envelope, not an encrypted one: anyone holding it can read the claims, and the signature only proves they were not altered.

Common misconceptions: "OAuth 2.0 is an authentication protocol" (it delegates access, and OpenID Connect is the identity layer built on it); "a valid signature means the token is for this service" (the issuer, audience and expiry must also be checked, and the accepted algorithms pinned); "stateless tokens cannot be revoked" (use short lifetimes with refresh-token rotation, or a deny list for emergencies); "401 and 403 are the same" (401 means not authenticated, 403 means authenticated but not permitted).

**Interview follow-up**

What should the API return? Missing or invalid authentication generally leads to 401, and insufficient permission to 403. A deliberate 404 policy can conceal resource existence across tenants. Apply that policy consistently and log the reason internally.

### Q133 [mid] CORS vs CSRF; Spring Security filter chain.
qid: b62bdcb1a447
objective: comparison
roles: backend

**60-second answer**

CORS governs whether browser scripts from another origin can read responses, including preflight handling. CSRF concerns involuntary authenticated state changes with ambient credentials such as session cookies. Use CSRF protection for cookie-authenticated writes. Configure the Spring Security filter chain to handle preflight, extract credentials, authenticate and enforce access rules before dispatch.

**The concepts in practice**

Suppose a browser automatically attaches a session cookie to a state-changing request. The server needs a CSRF policy even if another origin cannot read the response. CORS controls browser access to responses and can trigger preflight for some requests. A server-to-server caller is outside that browser enforcement model.

**Mental model and common misconceptions**

The browser's same-origin policy stops a script on one site from reading responses from another. CORS is the server's opt-in to relax that restriction, and it governs reads only. CSRF is a different problem: browsers attach cookies automatically to a request regardless of which site triggered it, so a hostile page can make your logged-in browser send a state-changing request. CORS does not prevent that request from being sent; it only stops the hostile page from reading the reply.

Common misconceptions: "CORS protects against CSRF" (it does not, because a simple cross-site form post is sent anyway); "an API using bearer tokens in a header needs CSRF protection" (a header is not attached automatically, so the cookie-based attack does not apply, though token theft by script injection remains a separate risk); "a CORS error means the server is down" (the browser blocked reading the response, often because the preflight request was rejected by security before CORS ran, which is why the CORS filter must be ahead of authentication in the Spring Security chain).

**Interview follow-up**

How would you debug a failing browser request? Check whether OPTIONS preflight succeeds with the intended origin, methods, headers and credentials policy. Then separately verify the authentication and CSRF checks on the actual write.

### Q134 [senior] How do you implement API rate limiting and request correlation IDs?
qid: 8f715217d1ff
objective: design
roles: backend

**60-second answer**

A token bucket per tenant or API key permits bounded bursts and refills at the allowed rate. Use an atomic shared counter or gateway enforcement when limits span replicas, and return 429 with retry guidance. Validate or generate a correlation ID at ingress, propagate it through logs and messages, and use trace context for causal spans.

**The concepts in practice**

With a bucket holding 20 tokens and refilling at 5 per second, an idle tenant can burst 20 calls; a sustained overload then gets rejections until more tokens arrive. If each of ten replicas grants that budget independently, the tenant's effective allowance can grow tenfold. Choose local versus coordinated enforcement deliberately.

**Mental model and common misconceptions**

Rate limiting is admission control, and a token bucket expresses it with two numbers: the capacity is the burst you tolerate and the refill rate is the sustained throughput you allow. That is why it is the usual choice for APIs: a client that has been quiet may burst, but cannot exceed the average. A fixed window is simpler but lets a client use the limit twice around a window boundary; a sliding window avoids that at higher cost; a leaky bucket smooths output instead of permitting bursts.

Common misconceptions: "per-instance limits add up to a global limit" (with ten replicas each granting the full budget, the effective limit is ten times larger, so share the counter or enforce at the gateway); "429 alone is enough" (return how long to wait so clients back off instead of hammering); "the limiter should fail closed" (if the shared store is down, deciding between failing open and failing closed is a business decision to make deliberately). A correlation id identifies one request across services, whereas a trace id from W3C trace context links the timed spans of that request; the first is for finding logs, the second for reconstructing the path.

**Interview follow-up**

How do you make a rejection diagnosable? Return the applicable retry guidance, emit tenant-safe aggregate metrics and preserve a validated correlation ID. Do not let arbitrary long client IDs become metric labels or raw log control characters.

## Spring & Spring Boot / Transactions, JPA & testing

### Q135 [senior] How does @Transactional work internally? Proxy-based behavior and self-invocation.
qid: 8ac933a2735d
objective: concept
roles: backend

**60-second answer**

A call through the Spring proxy reaches transaction advice, which resolves propagation and asks the transaction manager to begin or join work. It commits or rolls back on exit. Calling this.otherMethod() inside the target bypasses that proxy, so the inner annotation cannot start its requested transaction. Put the boundary on an externally invoked service or use TransactionTemplate.

**The concepts in practice**

Suppose checkout() calls this.reserve() where reserve declares REQUIRES_NEW. The Java call never leaves the target, so the transaction interceptor cannot suspend or create anything for that annotation. If checkout already has a transaction, reserve runs in that existing context. Moving reserve to another injected service changes the interception path. [Spring transaction reference](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)

**Mental model and common misconceptions**

The key idea is that the advice lives in the proxy, not in your class. Spring wraps the bean; a call from outside enters the wrapper, which begins the transaction, delegates to your code and commits or rolls back. A call from inside the class goes straight to the next method and never touches the wrapper. A second fact completes the picture: the transaction and its database connection are bound to the current thread, so work that moves to another thread, for example an asynchronous method, does not take part in it.

Common misconceptions: "Transactional works on any method" (only on calls that pass through the proxy, and with class-based proxies a private or final method cannot be intercepted, while visibility rules differ between older and newer Spring versions); "putting the annotation on the interface or the class is the same" (it is safest on the concrete class's public methods); "self-invocation is only a transaction problem" (the same bypass affects asynchronous execution, caching and retry annotations, because they are all proxy advice).

**Interview follow-up**

How do you prove that the boundary works? Trigger an outer rollback and inspect committed state from a fresh transaction. If an independently committed reservation was intended, it should persist and its business consequences need explicit handling. [Spring transaction annotations](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)

### Q136 [senior] Propagation: REQUIRED, REQUIRES_NEW, SUPPORTS, MANDATORY, NOT_SUPPORTED.
qid: c6ac004ce024
objective: comparison
roles: backend

**60-second answer**

REQUIRED joins or creates a transaction. REQUIRES_NEW suspends the outer one and commits independently, often needing another pooled connection. SUPPORTS joins if present. MANDATORY rejects calls without an existing transaction. NOT_SUPPORTED suspends an existing transaction for the duration. An independent audit write can survive a business rollback, so label its semantics carefully.

**The concepts in practice**

In checkout REQUIRED, a call to REQUIRED reserve joins the same physical transaction. A failure can mark it rollback-only. An audit method with REQUIRES_NEW can commit even if checkout later rolls back. With MANDATORY, calling outside a transaction is an immediate configuration or usage error. SUPPORTS and NOT_SUPPORTED serve different read and suspension needs.

**Mental model and common misconceptions**

Distinguish a logical transaction from a physical one. With REQUIRED, each annotated method defines a logical scope, but they all share one physical database transaction, and a rollback inside any scope marks the shared transaction as rollback-only. REQUIRES_NEW starts its own physical transaction. If a JDBC outer transaction already holds a connection, it keeps that connection while the inner scope acquires another. That independence is useful for an audit record that must survive and costly when overused.

Common misconceptions: "REQUIRES_NEW is a safer default" (if all pool slots belong to outer transactions waiting for an inner connection, the inner calls can time out); "NESTED and REQUIRES_NEW are the same" (nested uses a savepoint inside the same physical transaction when the transaction manager and driver support savepoints, so the outer rollback still undoes it); "MANDATORY and REQUIRED differ only in name" (MANDATORY fails if there is no transaction, which turns a missing boundary into an immediate error instead of a silent auto-commit); "SUPPORTS gives you a transaction" (it joins one if present and otherwise runs without any).

**Interview follow-up**

Where can REQUIRES_NEW cause a capacity problem? If every worker holds an outer connection and waits for a second inner one, the pool can be exhausted. Size and bound concurrency or redesign the audit write around a durable event.

The classic trap: an inner REQUIRED method that throws joins the outer transaction and marks the shared transaction rollback-only. If the outer method catches that exception and carries on, the commit at the end fails with UnexpectedRollbackException, because the physical transaction can no longer commit. Either let the exception propagate, or give the inner call REQUIRES_NEW when it truly must succeed or fail independently. SUPPORTS adapts to the caller: it runs transactionally inside one and non-transactionally outside, so it suits read helpers. NOT_SUPPORTED suspends the caller's transaction, for example around a long call that should not hold a database connection open.

### Q137 [senior] Isolation levels; dirty read, non-repeatable read and phantom read.
qid: 808e5327d455
objective: comparison
roles: backend

**60-second answer**

Dirty reads expose uncommitted writes. Non-repeatable reads see changed values for the same row and phantom reads see a changed matching set. Read committed prevents dirty reads. Repeatable read protects reread rows, with phantom behavior depending on the engine. Serializable aims for a serial-equivalent history and may abort conflicting work. Retry the entire aborted transaction.

**The concepts in practice**

Session A reads stock=5. B commits stock=4; A's second SELECT can see 4 under read committed. A predicate such as all unpaid orders can also gain rows between statements. PostgreSQL repeatable read uses a consistent snapshot and prevents ordinary phantom reads there, yet concurrent transactions can still violate a cross-row business rule through write skew.

**Mental model and common misconceptions**

Isolation answers a single question: how much of other transactions' work may I see while mine runs? The named phenomena are symptoms, and the levels are defined by which symptoms they allow. Real databases implement this in two ways, with locks or with multi-version snapshots, and the same level name behaves differently across engines: PostgreSQL treats a request for read uncommitted as read committed, its default is read committed, and MySQL's InnoDB defaults to repeatable read.

Common misconceptions: "higher isolation guarantees my business rules" (write skew, where two transactions each read a consistent snapshot and together break a cross-row rule, survives repeatable read, so use a constraint, a lock or serializable); "Spring's isolation setting works on any method" (it takes effect only when a new transaction begins, not when a method joins an existing one); "serializable is just slower" (it can abort transactions, so the application must be able to retry the whole unit of work).

**Interview follow-up**

What does serializable change? The database can abort a transaction whose history cannot safely serialize. Retry the complete decision in a fresh transaction and bound retries under contention. External calls inside a retried block need separate idempotency. [PostgreSQL isolation levels](https://www.postgresql.org/docs/current/transaction-iso.html)

### Q138 [mid] Rollback rules; checked vs unchecked exception behavior.
qid: fbd946739c0d
objective: comparison
roles: backend

**60-second answer**

Spring's usual declarative default rolls back on RuntimeException and Error. A checked exception ordinarily allows commit unless rollbackFor or a configured policy changes that. Catching and suppressing an exception may hide it from the interceptor. A joined transaction already marked rollback-only can still fail at outer commit. Verify by checking persisted state after the call.

**The concepts in practice**

A service debits an account then throws a checked BusinessException. Under ordinary Spring defaults, if it escapes without a matching rollback rule the transaction can commit. If a joined inner scope marks rollback-only, catching the exception in the outer scope does not clear that marker. A later commit attempt can surface UnexpectedRollbackException.

**Mental model and common misconceptions**

The rollback decision is made by the transaction interceptor looking at the exception that escapes the method. That is why what you catch matters: an exception swallowed inside the method never reaches the interceptor. The default follows an old convention: an unchecked exception signals an unexpected failure and rolls back, while a checked exception is treated as a recoverable business outcome and commits.

Common misconceptions: "any exception rolls back" (a checked exception commits unless rollbackFor says otherwise, so a debit followed by a thrown business exception can persist); "catching the exception and returning normally is harmless" (a normal return asks Spring to commit. If a participating inner scope marked the shared transaction rollback-only, the outer commit attempt rolls back and can raise UnexpectedRollbackException); "the only way to roll back is to throw" (you can mark the current transaction rollback-only programmatically, which is useful when a method must return a result instead of throwing); "rules apply across threads" (an exception on another thread never reaches this transaction's interceptor).

**Interview follow-up**

How should you choose rollback rules? Decide whether the exception represents an accepted business outcome or a failed atomic change. Verify the final database records with integration tests for both checked and unchecked paths.

### Q139 [senior] Optimistic vs pessimistic locking; @Version and lost updates.
qid: 16b6e2b38dbe
objective: comparison
roles: backend

**60-second answer**

Optimistic locking includes a version in the update predicate and increments it. If another writer wins, the stale update affects zero rows and JPA reports a conflict. Reload and retry only if the business decision still holds. Pessimistic locking acquires a database lock early, trading fewer conflicts for waiting and deadlock risks. Keep lock duration short.

**The concepts in practice**

Two shoppers both load item 8 with stock=1 and version=12. Writer A decrements stock and commits version 13. B's update WHERE id=8 AND version=12 changes zero rows, so B must reread before deciding whether purchase is possible. Blindly retrying the old update would defeat the inventory invariant.

**Mental model and common misconceptions**

Both techniques protect against a lost update, where two users read the same row and the later write silently overwrites the earlier one. Optimistic locking assumes conflicts are rare and detects them at write time: the update succeeds only if the version still matches, which turns a silent loss into a visible conflict that the application must handle, by retrying with fresh data or by telling the user. Pessimistic locking assumes conflicts are likely and prevents them by locking the row on read, at the cost of waiting and possible deadlocks.

Common misconceptions: "a version column prevents all concurrency bugs" (it protects only the row it is on, so a rule spanning rows, such as total stock across warehouses, needs a constraint or a lock); "retry the same update on conflict" (the data changed, so the decision must be re-evaluated with fresh data); "bulk updates are covered" (JPQL bulk updates bypass automatic optimistic locking. For a versioned update by ID, include the expected version in WHERE, increment the version in SET, and check the affected-row count. Zero rows means the row is missing or its version changed); "optimistic is always faster" (under heavy contention repeated conflicts waste more work than a short lock would).

**Interview follow-up**

When is a pessimistic lock attractive? With very high contention and short transactions, serialization can prevent repeated wasted work. Keep remote calls outside the locked section and acquire multiple locks in a consistent order to reduce deadlocks.

### Q140 [mid] Entity lifecycle; persistence context; dirty checking and flush vs commit.
qid: e466c3dc7054
objective: comparison
roles: backend

**60-second answer**

A new entity becomes managed via persist. Detached objects no longer receive automatic dirty tracking, and merge returns a managed copy. Remove schedules deletion. The persistence context tracks managed changes and flush sends SQL to the database, possibly before a query. Commit finalizes the transaction. A flushed update can still be rolled back.

**The concepts in practice**

Load an order inside a persistence context and change its address. On flush the provider detects a dirty managed entity and issues SQL even without another save call. Detach the entity first and those changes cease to be tracked. merge copies detached state into a managed instance, so later edits should target its returned value.

**Mental model and common misconceptions**

The persistence context is an identity map plus a unit of work: within one context a database row corresponds to one object, and the provider remembers a snapshot of each managed object so it can work out what changed. Changes are not sent when you set a field; they are sent at flush time, which the provider chooses to do before running a query that could see them and at commit. Flush therefore writes SQL, while commit ends the transaction, and a flushed change can still be rolled back.

Common misconceptions: "I must call save to update a managed entity" (dirty checking already does it, and save on a managed object is a no-op for that purpose); "a detached object is tracked" (merge copies detached state into a managed instance. Those copied changes can persist even if you discard the return value. Make subsequent edits on the returned instance); "read-only transactions are only a hint" (in Spring with Hibernate they also skip dirty checking, which saves work on large reads); "the open-session-in-view default is harmless" (Boot keeps the context open through view rendering unless you disable it, which hides lazy loading in the web layer and holds connections longer).

**Interview follow-up**

Why might an INSERT error appear earlier than commit? An explicit flush or query may force SQL emission. Conversely a deferred constraint can fail at commit after flush succeeds. Observe final state through a separate transaction.

### Q141 [senior] Lazy vs eager loading; N+1 problem; fetch join and entity graphs.
qid: 3d0255bbf8e2
objective: comparison
roles: backend

**60-second answer**

Lazy associations load on access within a usable persistence context. Eager specifies availability but need not produce one join. Listing orders then reading each customer can issue 1+n queries. Fetch the needed association with a fetch join, entity graph or DTO projection. Avoid collection fetch joins with offset pagination; page root IDs first and fetch details in a second query.

**The concepts in practice**

Listing 20 orders with 20 distinct customers can produce one order query plus 20 customer queries during mapping. Measure SQL counts for several page sizes; a count rising with N exposes the pattern. A DTO projection can return exactly the fields the response needs, while a targeted fetch plan keeps entity behavior for update use cases.

**Mental model and common misconceptions**

A lazy association is a placeholder, a proxy or an uninitialized collection, that issues its SQL the first time you touch it. The cost is invisible in the Java code, which is why N+1 shows up only in the SQL log: one query for the parents and one more for each child touched in a loop. Fetch type is a mapping-level default that applies to every query, so marking associations eager is usually wrong; keep them lazy and choose the fetch plan per use case with a fetch join, an entity graph or a projection.

Common misconceptions: "eager loading means one join" (it can still produce one extra query per row); "a LazyInitializationException is a Hibernate bug" (it means you touched a lazy association after the persistence context closed, and the fix is to fetch what the use case needs, not to switch to eager); "fetch join two collections" (that triggers a multiple-bag error or a row explosion); "batching is the same as fetch join" (a batch size loads children for many parents in one query, turning 1+N into roughly 1+N/batch, and is a useful second line of defense).

**Interview follow-up**

Why be careful fetching a to-many collection with pagination? The join multiplies rows per order and page limits can apply at the wrong level or force expensive in-memory handling. Page IDs using the root sort first, then fetch the details for those IDs.

### Q142 [mid] Cascade types vs orphanRemoval; owning side of relationships.
qid: 410d80080ca5
objective: comparison
roles: backend

**60-second answer**

Cascade propagates selected entity operations, for example persist from order to lines. orphanRemoval deletes a privately owned child removed from its relationship. The owning side controls the database link, usually the child with the foreign key. Maintain both sides in helper methods and avoid cascading removal into shared reference data.

**The concepts in practice**

Removing an OrderLine from Order.lines with orphanRemoval can delete that child when the unit of work flushes. Cascading persist instead governs what happens when saving a new aggregate. In a bidirectional mapping where OrderLine owns order_id, update both child.order and the parent collection so memory and database state agree.

**Mental model and common misconceptions**

Two independent questions are hidden in this topic. First, which side owns the foreign key? The owning side, the one without mappedBy, is the only side the provider reads to write the column, so changing only the inverse collection saves nothing. Second, which operations propagate and who owns the child's lifecycle? Cascade copies selected operations from parent to child when the unit of work flushes; orphanRemoval deletes a child that is removed from its parent's collection and also removes children when the parent is removed.

Common misconceptions: "cascade is the database's ON DELETE CASCADE" (it is the provider issuing individual operations, and a database rule is separate); "cascade all is a sensible default" (cascading removal into shared reference data deletes things other rows depend on); "update only the collection side of a bidirectional relationship" (set both sides, usually in a helper method, so memory and database agree); "orphanRemoval equals cascade remove" (the first reacts to removal from the collection, the second to removal of the parent).

**Interview follow-up**

What about a Product referenced by many lines? It has an independent lifecycle. Cascading REMOVE from a line into Product could delete shared data or fail with a constraint. Model private children and shared references differently.

### Q143 [mid] JPQL vs native SQL vs derived queries vs JPA Specification.
qid: 5a11241dc830
objective: comparison
roles: backend

**60-second answer**

Derived query names suit short fixed predicates. JPQL queries entities and associations portably. Native SQL exposes database-specific operators and tuned plans. Specifications compose optional criteria such as status and date range. Inspect generated SQL and execution plans for important queries regardless of which interface produced them.

**The concepts in practice**

For a simple lookup by externalId, a derived method is concise. For an order summary joining customer names, JPQL plus projection can keep the result small. For optional status, country and date filters, build predicates using Specifications. For an engine-specific reporting query, native SQL permits the needed window function or hint.

**Mental model and common misconceptions**

Think of the options as a ladder from convenience to control. A derived method is parsed from its name and suits short, fixed predicates. A JPQL query works on the entity model and stays portable. A Specification composes optional conditions at run time. A native query exposes engine features but ties you to one database and returns raw rows unless you map them. A projection or DTO query is orthogonal: it limits which columns are read, whatever style produced the query.

Common misconceptions: "native SQL is faster" (the planner and the indexes decide speed, and JPQL becomes SQL anyway, so look at the plan before switching); "a derived method name can grow indefinitely" (long names are a sign to move to a query or a Specification); "building the query string from user input is fine if it is only a sort field" (every dynamic part must be bound as a parameter or checked against an allowlist, since sort and filter names are an injection route); "an entity is the right return type" (for read-only screens, a projection avoids loading and tracking more than needed).

**Interview follow-up**

What would you inspect before choosing native SQL for speed? Compare generated SQL, indexes, bind values and the execution plan under realistic cardinality. An inefficient predicate or missing index stays inefficient regardless of which repository syntax produced it.

### Q144 [senior] How do you test controllers, services and repositories? JUnit, Mockito, MockMvc, Testcontainers.
qid: 5fbb74c5c37d
objective: design
roles: backend

**60-second answer**

Exercise controllers with MockMvc for routing, serialization, validation and security responses. Instantiate services with JUnit and Mockito or fakes to verify business decisions and failure paths. Use repository integration tests against the real engine in Testcontainers for constraints, locking and dialect behavior. Include a test crossing a real commit boundary for deferred constraint failures.

**The concepts in practice**

For POST /orders, test invalid quantity returns 400 at the controller; separately test OrderService rejects a duplicate with a fake gateway; then use the real production database dialect to test a unique constraint and concurrent inserts. A single mocked repository cannot establish that a migration or transaction boundary behaves correctly.

**Mental model and common misconceptions**

Choose each test by what it can prove. A unit test of a service with fakes or mocks proves business decisions and error paths quickly. A web-layer test proves routing, serialization, validation and security responses, without a server or a database. A repository test against the real database engine proves SQL, constraints, locking and migrations. A few end-to-end tests prove that the pieces are wired together. Mocks verify interactions; only a real database can verify persistence behavior.

Common misconceptions: "an in-memory database is close enough to production" (dialect, constraint and locking differences hide real failures, which is why containerized tests of the production engine are worth the startup cost); "a test annotated as transactional proves commit behavior" (a rollback-by-default test can issue SQL during an automatic or explicit flush. On PostgreSQL, a foreign key declared DEFERRABLE INITIALLY DEFERRED can still pass that flush and fail at commit); "Spring Boot test loads the whole application anyway, so slices are pointless" (slice tests start only the web or the persistence layer and are much faster); "coverage percentage shows quality" (assert outcomes and failure paths, not lines executed).

**Interview follow-up**

Which tests should cross the whole stack? Keep a small set for critical workflows such as replay after a lost response. For a deferred foreign key, insert a child with a missing parent, flush, then assert that committing the transaction fails. Read from a fresh transaction and verify the child is absent. Keep validation combinations and domain edge cases in focused tests. [PostgreSQL constraint timing](https://www.postgresql.org/docs/current/sql-set-constraints.html)
