# Vector Solutions · Code lab drills

Short, spoken-interview versions of the hands-on tasks: configuration you could sketch on a whiteboard, with the tests that prove it. Snippets assume Java 17+, Spring Boot 3.x and Spring Security 6.x, and are trimmed to the lines that matter, so compile them in your own project before relying on them. The portal, tenants and names are fictional. Check any API name against the reference for the exact version you use.

### Q83 [mid] Sketch the SecurityFilterChain beans for a portal with a public health endpoint, a bearer API and a browser BFF.
qid: vector-security-ai-083
tags: vector, spring-security, coding, p0

**Start here: the concepts**
Each `SecurityFilterChain` bean owns the requests its matcher selects. `FilterChainProxy` uses the first chain that matches, so order and matcher scope decide which rules apply.

**How I answer it**
I give the API its own chain, ordered first and scoped with `securityMatcher`, and a final catch-all chain for the browser.

```java
@Bean @Order(1)
SecurityFilterChain api(HttpSecurity http) throws Exception {
  http.securityMatcher("/api/**")
      .authorizeHttpRequests(a -> a
          .requestMatchers("/api/health").permitAll()
          .requestMatchers("/api/exports/**").hasAuthority("ROLE_MANAGER")
          .anyRequest().authenticated())
      .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
      .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
      .csrf(c -> c.disable());   // bearer header only, no cookie credential
  return http.build();
}
@Bean @Order(2)
SecurityFilterChain web(HttpSecurity http) throws Exception {
  http.authorizeHttpRequests(a -> a.anyRequest().authenticated())
      .oauth2Login(Customizer.withDefaults());   // CSRF stays on for the cookie session
  return http.build();
}
```
The health endpoint returns minimal information. I disable CSRF only on the chain that has no cookie credential, and I say why.

**The live scenario**
A new `/api/v2/**` path returns a login redirect. Because the catch-all chain matched, the request never reached the API chain. Widen the matcher or add a chain, then add an anonymous test that expects 401 with a Bearer challenge, not a redirect.

**Follow-ups to expect**
- What if both chains lack a matcher? The first one swallows everything, and Spring reports the unreachable chain at startup.
- Why not use `web.ignoring()` for health? It bypasses the security filters, including headers. `permitAll` keeps them.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/configuration/java.html)

### Q84 [senior] Show a JwtDecoder with an audience check and a converter for ZITADEL roles.
qid: vector-security-ai-084
tags: vector, zitadel, jwt, coding, p0

**Start here: the concepts**
Issuer validation is built in once you configure an issuer. Audience validation is not automatic, so you add it. Role mapping belongs in a converter that tolerates missing or oddly shaped claims.

**How I answer it**
```java
@Bean
JwtDecoder jwtDecoder(@Value("${app.issuer}") String issuer, @Value("${app.audience}") String audience) {
  NimbusJwtDecoder decoder = (NimbusJwtDecoder) JwtDecoders.fromIssuerLocation(issuer);
  OAuth2TokenValidator<Jwt> aud = new JwtClaimValidator<List<String>>("aud", a -> a != null && a.contains(audience));
  decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(JwtValidators.createDefaultWithIssuer(issuer), aud));
  return decoder;
}
@Bean
JwtAuthenticationConverter jwtAuthenticationConverter(@Value("${app.roles-claim}") String claim) {
  JwtAuthenticationConverter c = new JwtAuthenticationConverter();
  c.setJwtGrantedAuthoritiesConverter(jwt -> {
    Object raw = jwt.getClaim(claim);
    if (!(raw instanceof Map<?, ?> roles)) return List.of();   // missing or wrong shape: no authorities
    return roles.keySet().stream().map(r -> new SimpleGrantedAuthority("ROLE_" + r.toString().toUpperCase())).collect(Collectors.toList());
  });
  return c;
}
```
The claim name comes from configuration because ZITADEL's project role claim name includes the project ID. The role claim is read only after signature, issuer and audience pass. A tenant check still happens separately, from the organization in the claim, against our own membership data.

**The live scenario**
A token for another project in the same ZITADEL instance carries a valid signature and issuer. Without the audience validator the API accepts it. Add that wrong-audience token as a failing test first, then the validator.

**Follow-ups to expect**
- Why `ROLE_` here? So `hasRole("MANAGER")` works. Be consistent, because `hasAuthority("MANAGER")` would then fail.
- Does `fromIssuerLocation` call the provider at startup? It resolves metadata then, so an unreachable IdP can break boot. Decide whether lazy lookup or a fixed `jwk-set-uri` suits your availability needs.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)

### Q85 [senior] Review this configuration. What is wrong with it?
qid: vector-security-ai-085
tags: vector, spring-security, debugging, p0

**Start here: the concepts**
Most security defects in configuration are ordering, scope and defaults, not exotic attacks. I read rules top to bottom as the framework does.

**How I answer it**
```java
http.authorizeHttpRequests(a -> a
        .requestMatchers("/**").permitAll()
        .requestMatchers("/api/admin/**").hasRole("ROLE_ADMIN")
        .anyRequest().authenticated())
    .csrf(c -> c.disable())
    .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()));
// elsewhere: web.ignoring().requestMatchers("/api/reports/**")
```
First, `/**` permitAll matches everything and rules are evaluated in order, so every later rule is dead. Second, `hasRole("ROLE_ADMIN")` looks for `ROLE_ROLE_ADMIN`, because `hasRole` adds the prefix. Third, `web.ignoring()` on the reports path removes security filters entirely, so those endpoints are open and lose security headers. Fourth, CSRF is disabled without a stated reason: acceptable for a pure bearer API, wrong if any cookie session exists. Fifth, there is no audience check and no method-level or tenant check shown. I fix the order, move specific rules before general ones, end with `anyRequest().authenticated()` or `denyAll()`, and write the test matrix that would have caught each item.

**The live scenario**
An anonymous request to `/api/admin/users` returns 200 in staging. The first fix is reordering. The second is a regression test for anonymous, learner and admin on that path, kept in the build.

**Follow-ups to expect**
- Which default is safest? Deny by default: end with `anyRequest().denyAll()` or `authenticated()`.
- How would you catch this in review? A rule that is broader than a later rule is a red flag.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/authorization/authorize-http-requests.html)

### Q86 [senior] How do you accept tokens from two trusted issuers without trusting any issuer the token names?
qid: vector-security-ai-086
tags: vector, spring-security, multi-tenant, coding, p1

**Start here: the concepts**
A multi-issuer resolver picks a decoder by reading the token's `iss` claim. If it fetches keys from whatever issuer the token names, an attacker can name their own server. The resolver must consult a fixed allow-list.

**How I answer it**
```java
JwtIssuerAuthenticationManagerResolver resolver =
    JwtIssuerAuthenticationManagerResolver.fromTrustedIssuers(
        "https://idp-a.example", "https://idp-b.example");
http.oauth2ResourceServer(o -> o.authenticationManagerResolver(resolver));
```
Only issuers in the list are accepted, and each gets a decoder built from its own metadata. I load the list from configuration owned by operations, not from request data. Subject values are only unique per issuer, so the user key is `(issuer, subject)`, which avoids two providers both issuing subject 1042. I confirm the factory method exists in the Spring Security version used. If it does not, I write a resolver that looks the issuer up in an explicit map.

**The live scenario**
A token is signed by a key the attacker controls and claims `iss` as a made-up URL. The resolver must reject it without making any outbound request. Test that no HTTP call is made for an unknown issuer.

**Follow-ups to expect**
- Single issuer with organizations, or several issuers? One issuer with organizations is simpler. Separate issuers suit hard isolation or customers who bring their own provider.
- How are tenants isolated afterwards? By tenant checks in the data layer, not by the issuer alone.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/multitenancy.html)

### Q87 [senior] How does a service call another API with its own identity, and where does the token live?
qid: vector-security-ai-087
tags: vector, oauth, coding, p1

**Start here: the concepts**
For machine-to-machine calls with no user, the caller authenticates itself and receives a token. Spring's authorized client support can fetch and cache that token and attach it to outgoing requests.

**How I answer it**
I register the client with the client credentials grant, or the JWT profile or private key method if the provider supports it, and build an `OAuth2AuthorizedClientManager`. A `WebClient` filter or a `RestClient` interceptor asks it for the token, and it reuses the cached token until shortly before expiry. The client secret or private key comes from a secret manager, not the repository or image. The service user holds only the scope it needs, and I plan rotation with overlap: add the new key, deploy, then remove the old one. Logs mask the Authorization header. When the call is on behalf of a user, I do not forward the browser token blindly: I decide whether to relay it with the right audience or exchange it, where the provider supports exchange.

**The live scenario**
The compliance worker fails every night at 02:00 after a key rotation. The new key was added to the provider but the worker still loads the old one from its secret. Add a startup check that fetches a token, alert on token-endpoint failures, and document the rotation order.

**Follow-ups to expect**
- Where is the token cached? In process memory, per instance, until near expiry.
- Is the worker allowed to read every tenant? Only if the requirement says so. Otherwise it iterates tenants with an audited, scoped query.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/oauth2/client/authorized-clients.html)

### Q88 [senior] How does security context work in a WebFlux service, and what breaks if you block?
qid: vector-security-ai-088
tags: vector, spring-security, webflux, p2

**Start here: the concepts**
Reactive code can hop between threads at each stage, so a `ThreadLocal` security context does not follow it. WebFlux security stores the context in the Reactor subscriber context instead.

**How I answer it**
A reactive chain is a `SecurityWebFilterChain` using `ServerHttpSecurity`, with `oauth2ResourceServer` and a `ReactiveJwtDecoder`. In code I read the principal from `ReactiveSecurityContextHolder.getContext()` or take `@AuthenticationPrincipal` as a method parameter, and I keep the operation inside the reactive pipeline so the context is attached. Calling `SecurityContextHolder` in reactive code returns nothing useful. Blocking calls such as a JDBC query or a synchronous HTTP client on an event-loop thread stall every request, so I move them to a bounded elastic scheduler or use a reactive driver. If the team's data access is blocking JPA, I would argue for Spring MVC with virtual threads rather than forcing WebFlux.

**The live scenario**
A WebFlux endpoint intermittently sees an anonymous user after `publishOn`. The code read the context in a callback outside the subscriber chain. Move the read into the chain with `flatMap`, then add a test with `WebTestClient` and a mutated JWT.

**Follow-ups to expect**
- What is the test tool? `WebTestClient` with `mockJwt()` for fast checks, and the same caveat as MockMvc `jwt()`: no real signature validation.
- Do you need WebFlux at all? Only if the workload and the data stack are reactive end to end.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/reactive/index.html)

### Q89 [senior] Write the integration test that proves tenant isolation in MySQL.
qid: vector-security-ai-089
tags: vector, testing, mysql, p0

**Start here: the concepts**
Isolation is a property of the whole query path. A unit test with a mocked repository cannot prove that the SQL has the predicate. It needs a real database with two tenants' rows in it.

**How I answer it**
I start a disposable MySQL with Testcontainers, apply the same migrations as production, and seed two tenants with overlapping data: the same course and learner names, different organization IDs. Then, as Manager A, I call every read, search, count, export and download path and assert that none of B's rows or IDs appear, that direct access to a B record returns 404, and that pagination totals count only A's rows. I also test an update and delete aimed at a B ID and expect no change. A repository method without a tenant predicate fails a review checklist. For defense in depth I might add database-enforced scoping where the engine supports it, but MySQL has no row-level security, so the application predicate carries the weight.

**The live scenario**
A new "top courses" query ranks across all organizations because its author wrote native SQL. The two-tenant test fails on the totals, which a reviewer eyeballing the response would have missed.

**Follow-ups to expect**
- Is H2 good enough? Not for dialect-specific SQL or index behaviour, so use the production engine.
- How do you keep it fast? One container per test class, rolled-back transactions, and a small seed set.

**Further reading**
[java.testcontainers.org](https://java.testcontainers.org/modules/databases/mysql/)

### Q90 [senior] When is a custom AuthenticationProvider or filter justified, and how do you keep it safe?
qid: vector-security-ai-090
tags: vector, spring-security, coding, p1

**Start here: the concepts**
The standard OAuth2 resource server and login support cover most cases. A custom component adds code that must be correct on every request, so it needs a reason that the standard support cannot meet.

**How I answer it**
Reasons I would accept: a legacy partner authenticates with a signed API key header, or a gateway passes an assertion in a proprietary format. In that case I write an `AuthenticationProvider` that validates the credential and returns an authenticated token with explicit authorities, plus a filter that extracts the credential and delegates to the `AuthenticationManager`. I compare secrets with a constant-time comparison, store only hashes of keys, return the same 401 for unknown and invalid keys, rate-limit failures, and log a key ID but never the key. I place the filter deliberately relative to the standard ones and test the unauthenticated, invalid, revoked and valid cases and the failure responses. A reason I would reject: reimplementing JWT parsing, because the decoder already handles signature, key rotation and claim checks.

**The live scenario**
A reviewer finds a custom filter that parses the JWT payload with Base64 and trusts the role claim. Replace it with the resource server and delete the filter, and add a forged-token test to show it is now refused.

**Follow-ups to expect**
- How do you return a 401 with a challenge from custom code? Through an `AuthenticationEntryPoint`, so the response is consistent with the rest of the chain.
- How are API keys rotated? Support two active keys per client for an overlap period.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/authentication/architecture.html)
