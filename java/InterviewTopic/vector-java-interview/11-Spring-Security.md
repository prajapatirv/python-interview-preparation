# Module 11 — Spring Security (P0)

Hypothetical interview exercises. Spring Security 5.7 (Boot 2.7) and 6.x (Boot 3) labelled where the API differs. Documentation: [Spring Security reference](https://docs.spring.io/spring-security/reference/index.html) · [OWASP API Security Top 10](https://owasp.org/API-Security/).

### Q167 [senior] Authentication versus authorisation, and the core Spring Security types that implement each.
qid: vector-java-167
tags: vector, security
objective: concept

**Start here: the concepts**
Authentication establishes who the caller is. Authorisation decides what that caller may do. Spring Security separates the two clearly.

**What the interviewer is checking**
Correct vocabulary and the flow of objects.

**How I answer it**
- `SecurityContextHolder` holds a `SecurityContext` containing an `Authentication` (principal, credentials, authorities, authenticated flag), by default in a thread-local.
- `AuthenticationManager` (typically `ProviderManager`) delegates to `AuthenticationProvider`s; `DaoAuthenticationProvider` uses a `UserDetailsService` and a `PasswordEncoder`.
- `UserDetails` models the user (username, encoded password, authorities, locked and enabled flags).
- Authorisation: `AuthorizationManager` (Spring Security 6) or `AccessDecisionManager` (older) decides for request matchers; method security with `@PreAuthorize`.
- Authorities (`ROLE_ADMIN`, `course:write`) are strings; the `ROLE_` prefix is a convention used by `hasRole`.
- Failure types: `AuthenticationException` leads to 401 through the `AuthenticationEntryPoint`; `AccessDeniedException` leads to 403 through the `AccessDeniedHandler`.

**Trade-offs and what can go wrong**
Authorities versus roles confusion causes silent denial (`hasRole("ADMIN")` expects `ROLE_ADMIN`). Context in a thread-local is not visible in new threads.

**Practical check**
Print `SecurityContextHolder.getContext().getAuthentication()` inside a controller for a logged-in request and a new thread.

**Follow-ups to expect**
- *401 versus 403?* No valid identity versus insufficient permission.
- *Where does the password get checked?* In `DaoAuthenticationProvider` via the `PasswordEncoder`.

**60-second answer**
Authentication fills the SecurityContext through the AuthenticationManager and providers; authorisation checks authorities with request or method rules. Failures map to 401 and 403 through entry point and denied handler.

**Further reading**
- [Authentication architecture](https://docs.spring.io/spring-security/reference/servlet/authentication/architecture.html)

### Q168 [senior] Explain the filter chain: `DelegatingFilterProxy`, `FilterChainProxy` and `SecurityFilterChain`.
qid: vector-java-168
tags: vector, security
objective: concept

**Start here: the concepts**
Spring Security is a set of servlet filters. A standard servlet filter, `DelegatingFilterProxy` (Boot registers it automatically), hands requests to the `FilterChainProxy` bean, which selects a `SecurityFilterChain` by request matcher.

**What the interviewer is checking**
Mechanism, order and where you can plug in.

**How I answer it**
- Multiple chains are possible: for example `/api/**` stateless JWT and `/admin/**` form login, each a `SecurityFilterChain` bean ordered with `@Order`.
- Key filters in order (simplified): `DisableEncodeUrlFilter`, `SecurityContextHolderFilter`, `HeaderWriterFilter`, `CorsFilter`, `CsrfFilter`, `LogoutFilter`, authentication filters (`UsernamePasswordAuthenticationFilter`, `BearerTokenAuthenticationFilter`), `RequestCacheAwareFilter`, `AnonymousAuthenticationFilter`, `ExceptionTranslationFilter`, `AuthorizationFilter`.
- `ExceptionTranslationFilter` converts security exceptions into 401 or 403 responses; it catches exceptions thrown by the filters after it.
- Add a custom filter with `addFilterBefore`/`addFilterAfter` relative to a known filter.
- Debug with `logging.level.org.springframework.security=DEBUG` or `@EnableWebSecurity(debug = true)` in development only.
- Requests ignored by the chain (`web.ignoring()`) bypass security headers; prefer `permitAll` for public paths.

**Trade-offs and what can go wrong**
A catch-all chain first in order shadows more specific ones. A custom filter registered also as a servlet bean runs twice; avoid declaring it as a `@Component` filter without disabling auto-registration.

**Practical check**
Enable debug logging and call a protected endpoint; read the list of filters and the point where authorisation denies.

**Follow-ups to expect**
- *Why is `ExceptionTranslationFilter` near the end?* It wraps the authorisation step to translate its exceptions.
- *Can two chains match?* Only the first matching chain in order is used.

**60-second answer**
DelegatingFilterProxy bridges the servlet container to FilterChainProxy, which picks one SecurityFilterChain. The chain's ordered filters authenticate, translate exceptions and authorise. I add custom filters relative to known ones.

**Further reading**
- [Servlet security architecture](https://docs.spring.io/spring-security/reference/servlet/architecture.html)

### Q169 [senior] Configure a stateless JWT resource server in Spring Security 6 with role-based rules (no token issuance).
qid: vector-java-169
tags: vector, security, jwt, coding
objective: coding

**Start here: the concepts**
A resource server validates bearer tokens issued by someone else (an identity provider). It does not create tokens or store passwords.

**What the interviewer is checking**
Correct modern configuration and safe validation, without inventing issuance.

**How I answer it**
- Dependency: `spring-boot-starter-oauth2-resource-server`; set `spring.security.oauth2.resourceserver.jwt.issuer-uri` (discovers JWKS) or `jwk-set-uri`.
- Define a `SecurityFilterChain` bean: `http.csrf(csrf -> csrf.disable())` only for stateless token APIs, `sessionManagement(s -> s.sessionCreationPolicy(STATELESS))`, `authorizeHttpRequests(a -> a.requestMatchers("/actuator/health/**").permitAll().requestMatchers(HttpMethod.POST, "/api/courses/**").hasAuthority("SCOPE_course:write").anyRequest().authenticated())`, `oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))`.
- Map claims to authorities with a `JwtAuthenticationConverter` (for example the `roles` claim with prefix `ROLE_`).
- Validate: signature (JWKS), `iss`, `exp`/`nbf`, and add an audience validator with `JwtDecoders` customisation.
- No hard-coded secrets; tests supply tokens via `SecurityMockMvcRequestPostProcessors.jwt()` without a real issuer.
- Error responses: customise `authenticationEntryPoint` and `accessDeniedHandler` to return the standard JSON error body.
- Multi-tenant: validate a tenant claim and enforce it in service queries (Q172).

**Trade-offs and what can go wrong**
Disabling CSRF is safe only when no cookie-based authentication exists. Accepting any issuer or skipping audience checks enables token confusion. Long-lived tokens extend breach impact.

**Practical check**
MockMvc tests: no token gives 401; a token without the scope gives 403; a token with the scope gives 200; an expired token gives 401.

**Follow-ups to expect**
- *Opaque tokens versus JWT?* With introspection, enforcement depends on the provider's current token state and the resource server's cache freshness. A locally validated JWT can remain usable until expiry unless the API performs an additional state check. [Token introspection and caching](https://www.rfc-editor.org/rfc/rfc7662.html#section-4)
- *Where do roles come from?* A claim mapped by the converter; verify the claim name with the identity provider.

**60-second answer**
A stateless chain with the oauth2ResourceServer jwt configuration, issuer-based validation, claim-to-authority mapping, method and request rules and tests using jwt post-processors. Issuance stays with the identity provider.

**Further reading**
- [OAuth2 resource server JWT](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)

### Q170 [senior] Migrate from `WebSecurityConfigurerAdapter` to the component-based style, and list the other Security 6 changes.
qid: vector-java-170
tags: vector, security, migration
objective: coding

**Start here: the concepts**
`WebSecurityConfigurerAdapter` was deprecated in Security 5.7 and removed in 6.0. You now declare `SecurityFilterChain` and related beans.

**What the interviewer is checking**
Specific, correct migration steps (tied to the Boot 2 to 3 upgrade).

**How I answer it**
- Old: `class SecurityConfig extends WebSecurityConfigurerAdapter { protected void configure(HttpSecurity http) {...} }`.
- New: `@Bean SecurityFilterChain filterChain(HttpSecurity http) throws Exception { ...; return http.build(); }` in a `@Configuration`.
- `AuthenticationManager`: expose from `AuthenticationConfiguration` or define a bean; replace `configure(AuthenticationManagerBuilder)` with a `UserDetailsService` bean plus a `PasswordEncoder`.
- `web.ignoring()`: replace with `WebSecurityCustomizer` for static resources only; use `permitAll` otherwise.
- `authorizeRequests` becomes `authorizeHttpRequests`; `antMatchers`, `mvcMatchers` and `regexMatchers` become `requestMatchers`.
- Lambda DSL is the norm; the non-lambda chaining style is deprecated.
- `@EnableGlobalMethodSecurity` becomes `@EnableMethodSecurity` (pre/post enabled by default).
- Spring Security 6 requires authorisation on all dispatcher types and defaults to saving the `SecurityContext` explicitly (`SecurityContextHolderFilter`).
- Test the migration with a matrix of URLs by role, comparing the old and new status codes.

**Trade-offs and what can go wrong**
A subtle break: the order of matchers matters, and the first match wins. Default behaviour changes (for example around `requireExplicitSave`) can log users out unexpectedly.

**Practical check**
Create an access-matrix test (URL, method, role, expected status) and run it on both the old and the new configuration.

**Follow-ups to expect**
- *Why remove the adapter?* Component-based configuration is more flexible and testable.
- *How do you keep multiple chains?* Define several `SecurityFilterChain` beans with `securityMatcher` and `@Order`.

**60-second answer**
Replace the adapter with SecurityFilterChain, UserDetailsService and PasswordEncoder beans, rename the matcher and authorize methods, use EnableMethodSecurity and verify behaviour with an access matrix of URLs, methods, roles and statuses.

**Further reading**
- [Spring Security 6 migration](https://docs.spring.io/spring-security/reference/migration/index.html)

### Q171 [senior] Password storage: BCrypt, salting, `DelegatingPasswordEncoder` and upgrading hashes.
qid: vector-java-171
tags: vector, security
objective: concept

**Start here: the concepts**
Passwords must be stored as slow, salted, adaptive hashes so stolen data cannot be reversed cheaply.

**What the interviewer is checking**
Correct primitives and a migration path for legacy hashes.

**How I answer it**
- Never store plaintext or fast hashes (MD5, SHA-1, plain SHA-256).
- BCrypt includes a random salt and a cost factor in its output; choose a work factor so one hash takes roughly 100-250 ms on your hardware and revisit over time. Argon2 and scrypt are alternatives; PBKDF2 is acceptable with high iterations.
- `PasswordEncoderFactories.createDelegatingPasswordEncoder()` stores an id prefix (`{bcrypt}...`), so you can introduce a new algorithm and still verify old hashes.
- Upgrade on login: if `encoder.upgradeEncoding(hash)` is true, re-encode with the verified plaintext and save.
- Compare hashes with the encoder's `matches`, which is constant-time; never compare strings yourself.
- Do not log credentials; rate-limit logins and consider lockout or progressive delay and multi-factor authentication.
- BCrypt truncates input at 72 bytes; pre-hash or choose another algorithm for passphrases.

**Trade-offs and what can go wrong**
Too high a cost makes login a denial-of-service vector. Pepper keys must be stored separately and rotated deliberately.

**Practical check**
Encode the same password twice and show different hashes that both verify; time encoding at costs 10, 12 and 14.

**Follow-ups to expect**
- *Why does BCrypt output differ each time?* A random salt is embedded.
- *Where do you store the cost factor?* In the hash string itself.

**60-second answer**
Use an adaptive salted hash such as BCrypt through the delegating encoder, tune the cost, rehash on login when parameters change and rate-limit authentication.

**Further reading**
- [Password storage](https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html)

### Q172 [senior] Tenant isolation: how do you make sure tenant A can never read tenant B's data, and test it?
qid: vector-java-172
tags: vector, security, multi-tenant
objective: design

**Start here: the concepts**
Tenant isolation is an authorisation property enforced at every data access, not just at the login. The tenant identity must come from the verified token, never from client-supplied parameters.

**What the interviewer is checking**
Defence in depth and tests for the most damaging class of bug (broken object-level authorisation).

**How I answer it**
- Derive `tenantId` from the authenticated principal (a validated claim) and put it in a request-scoped context; clear it in `finally`.
- Every query includes the tenant: repository methods take `tenantId`, or use Hibernate filters / `@TenantId` (Hibernate 6) so it is applied automatically.
- Composite uniqueness and foreign keys include the tenant (for example unique on `(tenant_id, learner_id, course_id)`), and primary lookups use `(tenant_id, id)`.
- Never trust IDs in the URL alone: loading `/enrollments/{id}` must check that the row belongs to the caller's tenant, returning 404 (not 403) to avoid revealing existence.
- Database-level defences where available (separate schemas or row-level security) for high-sensitivity tenants.
- Cache keys, search indexes, file paths and background jobs all carry the tenant.
- Tests: create two tenants, authenticate as A, request B's IDs through every endpoint and assert 404 or empty results; add an architecture test that repositories lack unscoped finders.

**Trade-offs and what can go wrong**
Thread-local tenant context leaks in pooled threads and async work. Hibernate filters do not apply to native queries, so review those.

**Practical check**
Write a parameterised MockMvc test that calls each GET endpoint with another tenant's resource ID and expects 404.

**Follow-ups to expect**
- *Why 404 and not 403?* It avoids confirming that the resource exists in another tenant.
- *What about admin cross-tenant reports?* A separate, explicitly authorised path with its own audit logging.

**60-second answer**
Tenant comes from the verified token, every query and constraint includes it, IDs are checked for ownership, caches and jobs carry it, and tests prove cross-tenant requests return nothing. Context is cleared after each request.

**Further reading**
- [Hibernate multitenancy](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#multitenacy)

### Q173 [senior] CSRF, XSS and SQL injection: what is each, and which Spring defences apply to a REST API?
qid: vector-java-173
tags: vector, security
objective: concept

**Start here: the concepts**
CSRF tricks a browser into sending an authenticated request. XSS injects script that runs in another user's browser. SQL injection alters a query through untrusted input.

**What the interviewer is checking**
Correct threat model per authentication style.

**How I answer it**
- CSRF: relevant when authentication uses cookies or other browser-attached credentials. Spring Security enables CSRF protection by default for browser flows (synchroniser token or double submit cookie, SameSite cookies). For stateless bearer-token APIs the browser does not attach the token automatically, so CSRF is typically disabled, deliberately.
- XSS: an output-encoding concern; JSON APIs should return the correct `Content-Type`, and front ends must encode output; set `Content-Security-Policy`, `X-Content-Type-Options` (Spring Security adds several headers by default).
- SQL injection: use parameterised queries and bound parameters (JPA `:name` parameters, `PreparedStatement`); never concatenate input into JPQL or SQL; whitelist dynamic sort columns; least-privilege database users.
- Also: validate and size-limit inputs, avoid logging raw input into logs that are rendered unsafely, and avoid unsafe deserialization.
- OWASP API Top 10 items: broken object-level authorisation, broken authentication, excessive data exposure, unrestricted resource consumption, broken function-level authorisation.

**Trade-offs and what can go wrong**
Disabling CSRF globally on an app that also uses sessions is a vulnerability. Dynamic ORDER BY from a request parameter is a common injection route.

**Practical check**
Attempt `' OR 1=1 --` against a concatenated query and against a bound-parameter query and compare the outcomes.

**Follow-ups to expect**
- *Does JSON-only mean no XSS?* No; clients may render the content unsafely.
- *Is JPQL immune?* No; concatenated JPQL can be injected too.

**60-second answer**
CSRF matters with cookies, XSS is handled by output encoding and headers, and SQL injection by bound parameters and whitelisted sort fields. For stateless bearer APIs CSRF protection is disabled intentionally and the other defences stay.

**Further reading**
- [CSRF](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)

### Q174 [senior] A signed token gives 401 on one request and a valid token gives 403 on another: how do you tell them apart and what are the usual causes (extends Q16)?
qid: vector-java-174
tags: vector, security, debugging, jwt
objective: debugging

**Start here: the concepts**
401 means the server could not establish who you are. 403 means it knows who you are and you lack permission.

**What the interviewer is checking**
A repeatable troubleshooting path using evidence.

**How I answer it**
- 401 causes: missing or malformed `Authorization` header (`Bearer` prefix, whitespace), expired token (`exp`), not yet valid (`nbf`), wrong issuer or audience, signature failure from a rotated key (`kid` not in JWKS), clock skew, wrong environment's identity provider.
- 403 causes: authenticated principal lacks authority: scope claim not mapped (`scope` versus `scp`), role prefix mismatch (`ROLE_`), rule order in the matchers, method security expression, tenant mismatch, CSRF failure on state-changing browser requests (also 403).
- Evidence: decode the token header and payload (not the secret) to inspect claims and `exp`; enable `logging.level.org.springframework.security=DEBUG` to see the filter that rejected and the reason; call the JWKS endpoint to confirm the key ID.
- The `WWW-Authenticate` response header often says `invalid_token` with a description.
- Fix by correcting the claim mapping, the key set or the rule; add a test for each case.
- Never paste real tokens into third-party tools.

**Trade-offs and what can go wrong**
Allowing generous clock skew widens the replay window. Disabling validation to "see if it works" can ship to production by accident.

**Practical check**
Create four test tokens (expired, wrong issuer, missing scope, valid) and assert 401, 401, 403 and 200 in MockMvc.

**Follow-ups to expect**
- *How is key rotation handled?* Publish the new key before signing with it. An unfamiliar key ID may trigger a JWKS refresh, subject to decoder and cache behavior. If the trusted key cannot be obtained, reject that credential. Test warm and cold instances during rollover. [Spring JWT resource server](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/jwt.html)
- *Why 403 on a POST but 200 on a GET?* Different matcher rules or CSRF.

**60-second answer**
Inspect claims and the WWW-Authenticate header, then use security debug logs. 401 is identity (signature, expiry, issuer, audience), 403 is permission (scope or role mapping, rule order, tenant or CSRF). Each case gets a test.

**Further reading**
- [Bearer token errors (RFC 6750)](https://www.rfc-editor.org/rfc/rfc6750)

### Q175 [senior] Method security with `@PreAuthorize`: ownership checks, SpEL and proxy limits.
qid: vector-java-175
tags: vector, security, coding
objective: coding

**Start here: the concepts**
Method security applies authorisation rules around service methods through a proxy, after request-level rules.

**What the interviewer is checking**
Fine-grained rules such as "a manager may view only their department" and awareness of limits.

**How I answer it**
- Enable with `@EnableMethodSecurity`; annotate methods: `@PreAuthorize("hasAuthority('course:write')")`, `@PreAuthorize("#tenantId == authentication.token.claims['tenant']")`, or `@PreAuthorize("@enrollmentAccess.canView(authentication, #id)")` calling a bean.
- `@PostAuthorize("returnObject.tenantId == authentication.token.claims['tenant']")` checks after loading.
- `@PostFilter` and `@PreFilter` filter collections in memory (bad for large sets; filter in the query instead).
- Same proxy caveats: self-invocation and private methods skip the check.
- Put rules at the service boundary so they apply to every entry point (controllers, messaging listeners, schedulers), not only HTTP.
- Test with `@WithMockUser(authorities = ...)` or JWT post-processors and assert `AccessDeniedException`.
- Keep rules readable; complex logic belongs in a bean with unit tests.

**Trade-offs and what can go wrong**
SpEL strings are not compile-checked; typos fail at runtime. Method security that only protects controllers leaves service entry points open.

**Practical check**
Write tests for allowed, denied and wrong-tenant cases and one for a self-invocation call that wrongly bypasses the rule.

**Follow-ups to expect**
- *Where do I get the current user in a service?* Inject `Authentication` through a helper or use `@AuthenticationPrincipal` in controllers.
- *`hasRole` versus `hasAuthority`?* `hasRole('X')` checks `ROLE_X`.

**60-second answer**
EnableMethodSecurity with PreAuthorize rules at the service boundary, ownership checks delegated to a tested bean, no reliance on PostFilter for large data and tests for denied cases and the proxy limits.

**Further reading**
- [Method security](https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html)

### Q176 [senior] OAuth2 and OIDC in one minute: flows, tokens and where Spring fits.
qid: vector-java-176
tags: vector, security, oauth2
objective: concept

**Start here: the concepts**
OAuth 2.0 delegates access: a client obtains an access token from an authorisation server to call a resource server. OpenID Connect adds identity (an ID token and userinfo) on top.

**What the interviewer is checking**
Right flow for the right client and what each token is for.

**How I answer it**
- Authorization code flow with PKCE: browser or mobile apps and server-side web apps; the standard choice. Implicit and password grants are discouraged or removed in OAuth 2.1.
- Client credentials: service-to-service, no user.
- Refresh tokens: obtain new access tokens without re-login; store securely, rotate and bind where possible.
- Access token: short-lived, sent to the API; ID token: proves authentication to the client, not for calling APIs.
- Spring roles: `spring-boot-starter-oauth2-client` (login and calling APIs), `...-resource-server` (validating tokens), Spring Authorization Server (issuing tokens, if you must).
- Validate on the resource server: signature, issuer, audience, expiry and scopes.
- Use the identity provider's standard (Cognito, Keycloak, Okta) rather than building one.

**Trade-offs and what can go wrong**
Storing tokens in browser local storage exposes them to XSS; prefer secure, HttpOnly cookies handled by a backend-for-frontend. Missing audience checks allow tokens issued for another API.

**Practical check**
Draw the authorization-code-with-PKCE sequence between browser, app, authorisation server and API, labelling each token.

**Follow-ups to expect**
- *What is PKCE?* A code challenge and verifier that stops authorisation code interception.
- *Access token expiry typical?* Minutes to an hour, shorter for sensitive APIs.

**60-second answer**
Authorization code with PKCE for users, client credentials for services, short access tokens and protected refresh tokens. The API validates signature, issuer, audience, expiry and scope; I do not build my own identity provider.

**Further reading**
- [OAuth 2.0 for browser-based apps](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-browser-based-apps)

### Q177 [senior] Dependency and secret security: how do you handle a critical CVE and rotate a leaked key?
qid: vector-java-177
tags: vector, security, devops
objective: scenario

**Start here: the concepts**
Vulnerability management is triage, patch, verify and prevent. Secret leakage response is revoke, replace, investigate.

**What the interviewer is checking**
Calm, sequenced operational response (ties to the Cvent API key rotation and security update experience, which the candidate must describe only as actually performed).

**How I answer it**
- CVE: identify exposure (`./gradlew dependencies`, `dependencyInsight`, SBOM, OWASP Dependency-Check or Snyk), confirm reachability (is the vulnerable code path used?), check the fixed version and compatibility.
- Patch: bump or override the managed version, run the full tests and an integration smoke, release through the normal pipeline; hotfix path for critical cases with a rollback plan.
- Mitigate until patched: WAF rule, config flag, disabling a feature.
- Leaked secret: revoke or rotate immediately at the source, issue a new one through the secret manager, deploy it, then purge the secret from Git history and logs and review access logs for misuse.
- Support dual validity during rotation (old and new key accepted briefly) to avoid downtime for key-based clients.
- Prevent: secret scanning in CI (pre-commit hooks), least-privilege keys, short-lived credentials, automated rotation.
- Record the incident and the follow-up actions.

**Trade-offs and what can go wrong**
Rotating without a transition window breaks clients. Patching without tests risks regressions; patching too slowly risks exploitation.

**Practical check**
Prepare a runbook for "rotate API key X": steps, owners, verification and rollback; rehearse it on a non-production system.

**Follow-ups to expect**
- *How do you prove the fix?* Dependency report shows the new version, plus the scanner passing.
- *Who do you notify?* Security team, service owners and potentially customers per policy.

**60-second answer**
For a CVE I assess exposure, patch and test, mitigate in the interim and add scanning to prevent recurrence. For a leaked key I revoke and rotate immediately with a short overlap, check logs for misuse and add secret scanning.

**Further reading**
- [OWASP Dependency-Check](https://owasp.org/www-project-dependency-check/)
