# Module 03 — REST API design and implementation

Illustrative interview practice. Examples use a hypothetical payments API. Status-code and header semantics follow [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110); problem details follow [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457).

### Q24 [mid] What are the REST constraints, and what does a "RESTful" API really mean in practice?
qid: jcq-024
tags: j2ee-cqrs, rest-api
objective: concept

**Start here: the concepts**
REST is an architectural style with six constraints: client-server, stateless, cacheable, uniform interface, layered system and optional code-on-demand. Most "REST" APIs are resource-oriented JSON over HTTP, which sits around level 2 of the Richardson maturity model.

**What the interviewer is checking**
That you can name the constraints and also describe the practical design choices that follow, not recite a definition.

**How I answer it**
- Context: designing a payments API consumed by web, mobile and partner systems.
- Resources are nouns with stable URIs: `/payments`, `/payments/{id}`, `/accounts/{id}/transactions`.
- Methods carry meaning: `GET` reads, `POST` creates or triggers, `PUT` replaces, `PATCH` partially updates, `DELETE` removes.
- Stateless: each request carries what the server needs (token, ids); sessions are not held in the service, so any replica can answer.
- Cacheable: `Cache-Control` and `ETag` on reads that allow it.
- Maturity: level 0 (one endpoint), 1 (resources), 2 (HTTP verbs and status codes), 3 (hypermedia). Level 2 is the common target; hypermedia is used selectively (Q36).
- Contract: publish an OpenAPI description and version the API (Q27).

**Trade-offs and what can go wrong**
Action-style endpoints (`/transferFunds`) are sometimes better modelled as a resource (`POST /transfers`), but not every operation is CRUD. Say so and model the operation as a resource with a state.

**Practical check**
Design `POST /transfers` returning `201` with a `Location` header, then `GET /transfers/{id}` showing status `PENDING`, `COMPLETED` or `FAILED`.

**Follow-ups to expect**
- *Is REST just JSON over HTTP?* No; the constraints, especially statelessness and uniform interface, are the point.
- *REST versus RPC?* REST models resources, RPC models operations; gRPC fits internal low-latency calls.

**60-second answer**
REST means resources identified by URIs, manipulated with standard methods, stateless and cacheable, with a layered architecture. In practice I design nouns and correct status codes, publish an OpenAPI contract, and use hypermedia only where it helps clients.

**Further reading**
- [Richardson maturity model](https://martinfowler.com/articles/richardsonMaturityModel.html)

### Q25 [mid] Which HTTP methods are safe or idempotent, and which status codes do you return?
qid: jcq-025
tags: j2ee-cqrs, rest-api, http
objective: concept

**Start here: the concepts**
A safe method does not change server state (`GET`, `HEAD`, `OPTIONS`). An idempotent method has the same effect when repeated (`GET`, `PUT`, `DELETE`, `HEAD`, `OPTIONS`). `POST` is neither safe nor idempotent; `PATCH` is not idempotent by definition.

**What the interviewer is checking**
Correct semantics and a consistent, defensible status-code policy.

**How I answer it**
- Context: a client times out on a request and retries; the method decides whether that is safe.
- Success: `200` with a body, `201` with `Location` after creation, `202` for accepted-but-not-finished (asynchronous), `204` with no body.
- Client errors: `400` malformed, `401` unauthenticated, `403` authenticated but not permitted, `404` not found, `405` method not allowed, `409` conflict (duplicate, version mismatch), `412` precondition failed (`If-Match`), `415` unsupported media type, `422` semantically invalid, `429` rate limited.
- Server errors: `500` unexpected, `502` or `504` from a failing upstream, `503` unavailable with `Retry-After`.
- Idempotent does not mean "same response": `DELETE` may return `204` then `404`, yet the server state is identical.
- `POST` can be made retry-safe with an idempotency key (Q29).

**Trade-offs and what can go wrong**
Returning `200` with an error in the body breaks clients, monitoring and retries. `404` versus `403` for resources a user may not know about is a security choice; decide it deliberately.

**Practical check**
Write a table of your API's endpoints with method, success code and error codes, then review it for consistency.

**Follow-ups to expect**
- *`400` or `422`?* `400` for syntax, `422` for valid syntax that fails business or validation rules; be consistent.
- *Is `PUT` creating allowed?* Yes when the client chooses the id.

**60-second answer**
`GET`, `PUT` and `DELETE` are idempotent, `POST` and `PATCH` are not by default. I return `201` with `Location` on create, `202` for asynchronous work, `401` versus `403` correctly, `409` for conflicts and `429` or `503` with `Retry-After` when I need clients to back off.

**Further reading**
- [HTTP semantics (RFC 9110)](https://www.rfc-editor.org/rfc/rfc9110)

### Q26 [mid] When do you use `PUT` and when `PATCH`?
qid: jcq-026
tags: j2ee-cqrs, rest-api, http
objective: comparison

**Start here: the concepts**
`PUT` replaces the whole resource with the representation sent. `PATCH` applies a partial change.

**What the interviewer is checking**
That you handle absent versus null correctly and protect against lost updates.

**How I answer it**
- Context: a customer profile where the mobile app edits only the phone number.
- `PUT /customers/{id}` sends the full object; missing fields are set to defaults or rejected. It is naturally idempotent.
- `PATCH` sends only changes, either as JSON Merge Patch (`application/merge-patch+json`: a field set to `null` means remove) or JSON Patch (`application/json-patch+json`: a list of operations).
- In Spring, distinguish "field absent" from "field null" with `JsonNullable`, a `Map`, or a patch library; a plain DTO cannot tell them apart.
- Concurrency: return an `ETag` on read and require `If-Match` on write; a mismatch returns `412`, preventing silent lost updates. Alternatively carry a `version` field.
- Validation after applying the patch, not on the patch itself.

**Trade-offs and what can go wrong**
`PATCH` semantics are not standard across teams; document the media type. Naive field-by-field copying lets clients change fields they should not (mass assignment), so whitelist updatable fields.

**Practical check**
Send `{"phone": null}` as a merge patch and confirm the phone is cleared, not ignored.

**Follow-ups to expect**
- *Is `PATCH` idempotent?* Depends on the operations; "set field" is, "append" is not.
- *Why `If-Match`?* It makes updates conditional and prevents lost updates.

**60-second answer**
`PUT` replaces the resource and is idempotent; `PATCH` applies partial changes and needs a defined patch format. I whitelist updatable fields, distinguish absent from null, and use `ETag` with `If-Match` to avoid lost updates.

**Further reading**
- [JSON Merge Patch (RFC 7396)](https://www.rfc-editor.org/rfc/rfc7396)

### Q27 [senior] How do you version a REST API, and how do you evolve it without breaking clients?
qid: jcq-027
tags: j2ee-cqrs, rest-api, versioning
objective: design

**Start here: the concepts**
Versioning lets you change a contract without breaking existing clients. The better strategy is to evolve compatibly so that a new version is rarely needed.

**What the interviewer is checking**
That you know the options, prefer compatible evolution and describe deprecation as a process.

**How I answer it**
- Context: a partner API with external consumers who cannot upgrade on your schedule.
- Options: URI (`/v1/payments`, simple, visible, cache-friendly), header (`Accept: application/vnd.company.v2+json`, cleaner URIs, harder to test in a browser), query parameter (`?version=2`, easy but easy to omit).
- Compatible changes (no version bump): add optional fields, add endpoints, add enum values only if clients tolerate unknown values. Breaking changes: remove or rename fields, change types, change meaning, tighten validation.
- Tolerant reader rule: clients ignore unknown fields; configure Jackson `FAIL_ON_UNKNOWN_PROPERTIES=false` on the consumer side.
- Deprecation: announce, add `Deprecation` and `Sunset` headers, monitor per-version traffic, contact remaining consumers, then retire.
- Contract tests (consumer-driven) and OpenAPI diffing in CI catch accidental breaks before release.

**Trade-offs and what can go wrong**
Running many versions multiplies test and support cost. Sharing one service layer across versions with mapping adapters keeps the cost down.

**Practical check**
Run an OpenAPI diff between two builds and see which change it flags as breaking.

**Follow-ups to expect**
- *Which style do you prefer?* URI versioning for public APIs for visibility, with additive changes within a version.
- *How long do you support a version?* A published policy, for example twelve months after deprecation.

**60-second answer**
I evolve additively so most changes need no new version, use URI versions for public breaking changes, publish a deprecation and sunset policy, and catch breaks with OpenAPI diffs and consumer contract tests.

**Further reading**
- [Sunset header (RFC 8594)](https://www.rfc-editor.org/rfc/rfc8594)

### Q28 [senior] How do you paginate a large collection, and why is cursor pagination better at scale?
qid: jcq-028
tags: j2ee-cqrs, rest-api, pagination
objective: design

**Start here: the concepts**
Offset pagination (`LIMIT 50 OFFSET 100000`) makes the database scan and discard skipped rows. Keyset (cursor) pagination continues from the last seen key and uses an index.

**What the interviewer is checking**
That you can explain the cost, the consistency issues of offset paging and the cursor design.

**How I answer it**
- Context: a transaction-history endpoint where an account has millions of rows and users scroll back through them.
- Offset problems: cost grows with the offset; rows inserted during paging cause duplicates or gaps.
- Keyset: `WHERE (booked_at, id) < (:lastBookedAt, :lastId) ORDER BY booked_at DESC, id DESC LIMIT 51`, fetching one extra row to know if there is a next page. Requires a composite index matching the sort.
- API shape: `GET /accounts/{id}/transactions?limit=50&cursor=<opaque>` returning `items` and `nextCursor`. The cursor is an opaque, signed or encoded token, so clients do not depend on its content.
- Always cap `limit`; reject unbounded requests, otherwise one call can exhaust memory.
- Offset stays acceptable for small admin tables where users need "page 7 of 40".
- Do not return a total count by default; counting millions of rows is expensive. Offer it only when needed or as an estimate.

**Trade-offs and what can go wrong**
Keyset cannot jump to an arbitrary page. Sort keys must be unique and immutable; include the id as a tiebreaker.

**Practical check**
Compare `EXPLAIN` plans for offset 1,000,000 versus keyset on the same table.

**Follow-ups to expect**
- *Spring Data support?* `Slice` and the newer `ScrollPosition` API support keyset-style scrolling.
- *Streaming exports?* Use an asynchronous export job rather than a huge response.

**60-second answer**
Offset paging gets slower and less consistent as it grows. I use keyset pagination with an opaque cursor, a matching composite index, a capped page size and no default total count.

**Further reading**
- [Spring Data scrolling](https://docs.spring.io/spring-data/commons/reference/repositories/scrolling.html)

### Q29 [senior] How do you make `POST /payments` safe to retry?
qid: jcq-029
tags: j2ee-cqrs, rest-api, idempotency
objective: design

**Start here: the concepts**
Networks fail after the server acted but before the client heard. A retried `POST` then creates a second charge. An idempotency key lets the server recognise the retry and return the original result.

**What the interviewer is checking**
Concurrency handling, storage choice and what is compared, not just "store the key in Redis".

**How I answer it**
- Context: a mobile client times out on `POST /payments` on a weak connection and retries.
- Client sends `Idempotency-Key: <uuid>` generated once per logical operation and reused on retries.
- Server stores `(key, request hash, status, response)`. The first request inserts the row with status `IN_PROGRESS` under a unique constraint, processes, then stores the response.
- Retry with same key and same request: return the stored response. Retry while still in progress: return `409` or wait briefly. Same key with a different request body: return `422`, because the key was reused wrongly.
- Where: the unique constraint in the database is the final guard; Redis with `SET NX` and a TTL can front it for speed. Put the key write in the same transaction as the business write, otherwise a crash leaves them inconsistent.
- TTL: long enough to cover client retry windows (for example 24 hours).
- The same idea applies to consumers (Q77): deduplicate by event id.

**Trade-offs and what can go wrong**
Caching the response without the request hash lets a different payload receive the wrong answer. A key store outside the transaction can accept a key and lose the work.

**Practical check**
Fire the same request twice concurrently and confirm exactly one payment row exists.

**Follow-ups to expect**
- *Why not derive the key from the body?* Two genuine identical payments would be merged.
- *What does the response show on replay?* The original status and body, often with a replay header.

**60-second answer**
The client sends a unique idempotency key. The server inserts it under a unique constraint with an in-progress state, processes, stores the response, and returns that stored response on retries. A reused key with a different body is rejected, and the key write shares the business transaction.

**Further reading**
- [Idempotency-Key header draft](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)

### Q30 [mid] How do you implement consistent error handling in Spring Boot?
qid: jcq-030
tags: j2ee-cqrs, rest-api, spring-boot
objective: coding

**Start here: the concepts**
One central place converts exceptions into a consistent error body and status code. Spring provides `@RestControllerAdvice`, `@ExceptionHandler` and, since Spring 6, `ProblemDetail` for RFC 9457 bodies.

**What the interviewer is checking**
Consistent contract, no leaking of internals, and mapping of validation errors.

**How I answer it**
- Context: each controller returns a different error shape, and stack traces reach clients.
- What I use: a `@RestControllerAdvice` with handlers for domain exceptions (`AccountNotFoundException` to `404`, `InsufficientFundsException` to `422`, `DuplicateRequestException` to `409`) returning `ProblemDetail` with `type`, `title`, `status`, `detail`, `instance` and extension fields such as `errorCode` and `traceId`.
- Validation: `@Valid` on the request body with Jakarta Bean Validation; handle `MethodArgumentNotValidException` and return field-level violations.
- Unknown exceptions: a catch-all returning `500` with a generic message and the trace id; log the full exception server-side.
- Enable `spring.mvc.problemdetails.enabled=true` to get problem details for Spring's own exceptions.
- Do not swallow exceptions; log once, at the boundary, with a correlation id.

**Trade-offs and what can go wrong**
Logging the same exception at every layer floods logs. Detailed messages can leak internals or account data.

**Practical check**
Post an invalid body and confirm a `400` problem detail with a list of field errors and no stack trace.

**Follow-ups to expect**
- *Checked or unchecked domain exceptions?* Unchecked for business failures; they roll back by default.
- *Where do filters' errors go?* Filter exceptions occur before MVC; handle them in the filter or an `AuthenticationEntryPoint`.

**60-second answer**
A `@RestControllerAdvice` maps domain and validation exceptions to `ProblemDetail` responses with stable error codes and a trace id, a catch-all hides internals, and the full exception is logged once with a correlation id.

**Further reading**
- [Spring error responses](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-rest-exceptions.html)

### Q31 [senior] How do HTTP caching and conditional requests work, and how do they help correctness?
qid: jcq-031
tags: j2ee-cqrs, rest-api, caching
objective: concept

**Start here: the concepts**
`Cache-Control` tells clients and proxies how long a response may be reused. An `ETag` identifies a version of a resource; the client sends `If-None-Match` on reads (to get `304 Not Modified`) and `If-Match` on writes (to avoid lost updates).

**What the interviewer is checking**
That you use the same mechanism for performance and for concurrency control.

**How I answer it**
- Context: a reference-data endpoint (currencies, fee tables) hit by every screen, and an editable resource where two users may update at once.
- Reads: `Cache-Control: max-age=300` for reference data; `private, no-store` for account-specific or sensitive data. `ETag` from a version or hash; client revalidates with `If-None-Match` and gets an empty `304`.
- Writes: client sends `If-Match: "<etag>"`; on mismatch return `412 Precondition Failed`, and the client refetches and merges.
- Spring: `ShallowEtagHeaderFilter` for a quick hash-based ETag, or return `ResponseEntity.eTag(...)` from a version column for cheap checks without computing the body.
- Do not cache authenticated, personal responses in shared caches; use `private` or `no-store`.
- Server-side caches (Redis or Caffeine) are separate: define eviction, TTL and what happens on a stale read.

**Trade-offs and what can go wrong**
Shallow ETags still compute the body, so they save bandwidth, not CPU. A wrong `Cache-Control` on personal data can leak it through a shared proxy.

**Practical check**
Call the endpoint twice with `If-None-Match` and confirm `304` and no body.

**Follow-ups to expect**
- *`Last-Modified` versus `ETag`?* `ETag` is stricter; `Last-Modified` has one-second resolution.
- *Where does `Vary` matter?* When the response depends on `Accept` or `Authorization`.

**60-second answer**
`Cache-Control` and `ETag` with `If-None-Match` save bandwidth on reads; `If-Match` with `412` prevents lost updates on writes. Personal data uses `private` or `no-store`.

**Further reading**
- [HTTP caching (RFC 9111)](https://www.rfc-editor.org/rfc/rfc9111)

### Q32 [architect] Which REST API security mechanisms would you combine for a banking or payments API?
qid: jcq-032
tags: j2ee-cqrs, rest-api, security
objective: design

**Start here: the concepts**
Defence in depth: transport security, strong identification of the caller, authorisation, input validation and abuse protection, each at a suitable layer.

**What the interviewer is checking**
That you pick mechanisms by client type and threat, not "use JWT".

**How I answer it**
- Context: three callers: a browser or mobile app (user), partner systems (machine) and internal services.
- Transport: TLS everywhere; mutual TLS for partner and service-to-service calls where certificates are managed.
- User calls: OAuth2 authorization code with PKCE and short-lived access tokens; step-up authentication for high-value actions.
- Machine calls: client credentials flow or mTLS; API keys only for identification and quota, never as the sole authentication for sensitive operations.
- Authorisation: scopes at the gateway, resource-level checks in the service (the caller owns the account), and maker-checker for sensitive changes.
- Request-level: validate input, limit sizes, reject unknown content types, signed requests or webhooks (HMAC) where the receiver must verify origin.
- Abuse: rate limits (Q33), anomaly alerts, audit log of every sensitive call.
- Hygiene: secrets in a vault, no tokens in URLs or logs, CORS restricted to known origins.

**Trade-offs and what can go wrong**
Broken object-level authorisation (changing an id in the URL) is the most common API flaw and no token format prevents it. Test for it explicitly.

**Practical check**
Authenticate as user A and request user B's account id; expect `403` or `404`.

**Follow-ups to expect**
- *API key versus OAuth2?* A key identifies an application; OAuth2 conveys delegated user rights.
- *Where do you validate JWT?* At the gateway for coarse checks and in the service for the final check.

**60-second answer**
TLS everywhere, OAuth2 with PKCE for users, client credentials or mTLS for machines, scopes at the gateway plus resource-level checks in the service, input limits, signed webhooks, rate limiting and an audit trail.

**Further reading**
- [OWASP API Security Top 10](https://owasp.org/API-Security/)

### Q33 [senior] How do you implement rate limiting and throttling for an API?
qid: jcq-033
tags: j2ee-cqrs, rest-api, resilience
objective: design

**Start here: the concepts**
Rate limiting caps how many requests a client may make over a period. The common algorithms are token bucket, leaky bucket and sliding window.

**What the interviewer is checking**
Where you enforce it, what you key on, and what clients see.

**How I answer it**
- Context: a public payments API where one partner's bug or a card-testing attack must not degrade everyone else.
- Where: at the edge (API gateway or Spring Cloud Gateway `RequestRateLimiter` with Redis) for global and per-key limits, plus in-service limits (Resilience4j `RateLimiter` or Bucket4j) to protect expensive operations.
- Key: API key, client id, user or IP; tier limits per plan, for example 100 requests per minute per merchant, and stricter limits for sensitive paths such as login or payment creation.
- Algorithm: token bucket allows bursts up to bucket size while enforcing the average rate.
- Response: `429 Too Many Requests` with `Retry-After` and rate-limit headers so clients can back off.
- Distinguish rate limiting (per client fairness) from load shedding (protecting the server when overloaded, dropping low-priority work).
- Observe: log and graph rejections; a sudden burst on a payment endpoint can indicate an attack.

**Trade-offs and what can go wrong**
Per-instance in-memory limits multiply with replica count; use a shared store for global limits. A Redis outage must have a defined behaviour: fail open or fail closed.

**Practical check**
Send 200 requests in one second against a limit of 100 per minute and verify the `429`s and the `Retry-After` header.

**Follow-ups to expect**
- *Fixed window problem?* Bursts at window boundaries; sliding window or token bucket avoids it.
- *What about distributed fairness?* Central counters or consistent hashing of keys to limiter nodes.

**60-second answer**
I use a token bucket keyed by client at the gateway with a shared Redis store, add in-service limits for expensive operations, return `429` with `Retry-After`, and treat load shedding as a separate overload protection.

**Further reading**
- [Spring Cloud Gateway RequestRateLimiter](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway/gatewayfilter-factories/requestratelimiter-factory.html)

### Q34 [mid] How do you publish and govern an OpenAPI contract?
qid: jcq-034
tags: j2ee-cqrs, rest-api, openapi
objective: design

**Start here: the concepts**
OpenAPI describes endpoints, schemas and errors in a machine-readable file. It can drive documentation, client generation, mock servers and contract checks.

**What the interviewer is checking**
Design-first versus code-first judgement, and use of the contract in CI.

**How I answer it**
- Context: front-end and partner teams waiting for the API while the backend is still being written.
- Design-first: write the OpenAPI document first, review it, generate server interfaces and client SDKs (`openapi-generator`), and implement against them. Parallel work is possible from day one.
- Code-first: `springdoc-openapi` generates the document from controllers; quick, but the contract follows implementation accidents.
- Content: schemas with examples, error responses (problem details), security schemes, pagination parameters and idempotency headers.
- Governance: lint the contract (Spectral), diff it between builds to catch breaking changes, and run consumer contract tests.
- Publish through a developer portal or the Swagger UI behind authentication, not public by accident.

**Trade-offs and what can go wrong**
Generated code can drift from hand-written code if teams edit it; keep generated classes out of version control or regenerate in the build.

**Practical check**
Generate a client from the spec and call a stubbed server; fail the build if the spec and the controller disagree.

**Follow-ups to expect**
- *Spec version?* OpenAPI 3.0 or 3.1; 3.1 aligns with JSON Schema 2020-12.
- *How do you document async APIs?* AsyncAPI for Kafka and AMQP.

**60-second answer**
I prefer design-first: review an OpenAPI contract, generate stubs and clients, lint and diff it in CI and add consumer contract tests. Code-first generation is acceptable for internal services if it is checked for breaking changes.

**Further reading**
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html)

### Q35 [senior] How do you call other services from Spring Boot: RestClient, WebClient or OpenFeign, and which timeouts do you set?
qid: jcq-035
tags: j2ee-cqrs, rest-api, spring-boot
objective: comparison

**Start here: the concepts**
`RestTemplate` is the legacy blocking client. `RestClient` (Spring 6.1/Boot 3.2) is the modern blocking fluent client. `WebClient` is the reactive one. Spring Cloud OpenFeign and HTTP interface clients generate clients from annotated interfaces.

**What the interviewer is checking**
That you choose by programming model and, more importantly, that you never call without timeouts.

**How I answer it**
- Context: the payment service calls a fraud service and a bank gateway.
- Blocking code or virtual threads: `RestClient` or a declarative `@HttpExchange` interface client. Reactive code: `WebClient`. Feign is common in Spring Cloud setups.
- Timeouts are mandatory: connection timeout (for example 500 ms to 1 s) and read or response timeout (set from the downstream's latency percentile, for example 2 s), plus an overall deadline shorter than the caller's own timeout.
- Pool: configure the HTTP client's connection pool size and keep-alive; an unbounded default hides saturation.
- Resilience: wrap with retry (idempotent calls only), circuit breaker and bulkhead (Module 08).
- Propagate trace headers and authentication; map downstream errors to your own error model instead of leaking them.
- Test with WireMock or MockWebServer, including slow and failing responses.

**Trade-offs and what can go wrong**
Default clients may have no timeout, so one slow dependency can hang all threads. Feign hides HTTP details; a mis-set timeout is easy to miss.

**Practical check**
Point a client at a stub that sleeps 10 s and confirm the call fails at the configured timeout.

**Follow-ups to expect**
- *Where do retries go?* Only on idempotent operations, with exponential backoff and jitter.
- *Service discovery?* Use the platform's DNS on Kubernetes; client-side load balancing only when needed.

**60-second answer**
I use `RestClient` or an HTTP interface client for blocking code and `WebClient` for reactive, always with connect and read timeouts, a bounded pool, trace propagation and error mapping, wrapped in retry, circuit breaker and bulkhead.

**Further reading**
- [RestClient](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html)

### Q36 [mid] What are HATEOAS and content negotiation, and when are they worth using?
qid: jcq-036
tags: j2ee-cqrs, rest-api, hateoas
objective: concept

**Start here: the concepts**
HATEOAS means responses include links to related actions, so clients follow links rather than constructing URLs. Content negotiation lets the client choose a representation with the `Accept` header (JSON, XML) and the server choose with `Content-Type`.

**What the interviewer is checking**
That you can state the benefit honestly and not claim hypermedia is always needed.

**How I answer it**
- Context: an order or payment resource whose available actions depend on its state.
- HATEOAS: a payment in `PENDING` state returns links to `cancel` and `capture`; once `COMPLETED` only `refund` is present. The client does not hard-code state rules.
- Spring HATEOAS provides `EntityModel`, `CollectionModel` and `WebMvcLinkBuilder`; formats include HAL.
- Worth it for public APIs with many clients and workflow-like resources; often overkill for internal services where front end and back end change together.
- Content negotiation: `produces = {"application/json", "application/xml"}`; unsupported `Accept` returns `406`; unsupported request type returns `415`. Useful when legacy partners need XML alongside JSON.
- Versioned media types are a form of content negotiation (Q27).

**Trade-offs and what can go wrong**
Links increase payload and test effort. Clients that ignore links gain nothing.

**Practical check**
Return a payment with state-dependent links and verify a client can discover `refund` only after completion.

**Follow-ups to expect**
- *Is HATEOAS part of REST?* Yes, it is the uniform-interface constraint at its fullest; most APIs stop at level 2.
- *HAL?* A common hypermedia JSON format.

**60-second answer**
Hypermedia returns state-dependent links so clients do not hard-code workflow rules; I use it for public, workflow-heavy APIs. Content negotiation selects JSON or XML by `Accept`, with `406` and `415` for unsupported types.

**Further reading**
- [Spring HATEOAS](https://docs.spring.io/spring-hateoas/docs/current/reference/html/)
