# Vector Solutions · Priority 30

**Candidate opening.** “I have 12 and a half years of experience, including five and a half years at Cybage as a Senior System Analyst. My strongest base is Core Java, MySQL and JUnit. I have about four and a half years hands-on with Spring and microservices, and my migration work includes Spring Boot REST rewrites and Java and Gradle upgrades. I used Claude intensively on my last project. I can take one requirement and explain the decisions I owned and how I checked the result.”

**Study contract.** These are P0 preparation priorities. All customer organizations, incidents and design choices below are fictional. Use “I would” for unfamiliar integrations and replace bracketed story details with facts. Examples target Java 21, Boot 3.5.16 and its managed Security 6.5.11 line. Security 7 uses the lambda DSL as a requirement when moving to the newer major. [Boot managed dependencies](https://docs.spring.io/spring-boot/3.5/appendix/dependency-versions/coordinates.html) · [Security 7 migration](https://docs.spring.io/spring-security/reference/migration-7/configuration.html)

**Company context.** Vector describes training and certification records as part of its work. Cybage published a Vector case study on a Claude-powered content system and Claude Code engineering workflows. The case motivates the retrieval exercise. The specific role description, interviewer spelling and internal IAM design remain unverified. [Vector careers](https://www.vectorsolutions.com/about-us/careers/) · [Cybage case study](https://www.cybage.com/success-story/software-hi-tech/we-implemented-a-claude-powered-rag-content-engine-and-a-claude-code-driven-engineering-practice-for-vector-solutions)

**Ten-question diagnostic.** Before reading, answer cards 1, 3, 4, 6, 11, 13, 16, 20, 21 and 28 aloud. Record the first point where you need a hint. Revisit that skill using a different tenant, token type or release constraint.

**Personalize the mock.** Have your interview date, format and JD handy if available. For one real system, jot down the Boot/Security versions you remember, session or bearer model, IdP and grant, one migration decision and your personal verification step. Record whether you configured, integrated or studied ZITADEL. For Claude, identify the interface you actually used and one requirement, defect or review you can describe without sharing confidential details.

**Three-day plan.** Allow 90 minutes a day. Day 1: spend 45 minutes on cards 1–6, 25 on 7–10 and 20 drawing the login flow from memory. Day 2: spend 50 minutes on 11–20, 20 tracing the converter and 20 explaining a failed export. Day 3: use 20 minutes for your actual Claude story, 10 for the Java migration decision and 60 for the mock.

**Seven-day plan.** Use 45 minutes each on days 1–6: filter chains and browser security; OAuth/OIDC and token validation; ZITADEL roles and audiences; tenant ownership and outage drills; AI-assisted delivery and RAG review; Java migration and export consistency. Each day reserve the final 10 minutes for a closed-book answer to yesterday's weakest question. On day 7 run the 60-minute mock. Immediately before the interview, take 10 minutes to trace one login, one tenant decision and one real engineering decision you owned.

**Ten-minute whiteboard.** Spend two minutes clarifying whether removals affect queued exports and who may download them, three on the browser/BFF and worker flows (Q4, Q18), three on permission and data boundaries (Q13–14), and two on a failure and rollback (Q16–17, Q30). The learner reads their own completions; managers read/export inside the granted tenant; the reporting identity reads its assigned subset. Confirm instructor and admin privileges before granting them. Use minimal health information, bounded page sizes and an audit record for export creation and download.

**Spoken design summary.** “I’d begin with a simple acceptance test. A person who manages A and learns in B should get an A management report but see only their own records in B. I’d use ZITADEL for identity and project role assignments, then enforce the learning platform’s record permissions in the records service. The browser would use a BFF session. The scheduled reporter would have a separate machine identity and an explicit tenant assignment. Every query, count and export would carry the authorized tenant. I’d clarify how quickly removed privileges must take effect because that determines whether a cached grant is adequate. Before rollout I’d demonstrate the two-tenant case, a wrong-audience token and removal of access while an export is queued. Those tests give product, security and operations a common definition of success.”

**Questions to ask the interviewer.** What decision would you expect this engineer to own in the first quarter? Where do identity integration and application authorization responsibilities sit? Which modernization effort has the most difficult compatibility constraints? What evidence do reviewers expect before releasing an IAM change? How does the team decide which engineering workflows and data are approved for AI assistance?

**Mock format.** Introduction and actual project (5 minutes), Spring Security and OAuth (15), ZITADEL design and troubleshooting (15), Java coding or migration (10), Claude delivery (10), behavioral discussion and questions (5). Score each answer for correctness (3), mechanism (2), practical evidence (2), security judgment (2) and communication (1). Record the weakest point, improve the spoken answer, then retest with a different constraint.

## Spring Security and OAuth/OIDC

### Q1 [senior] Which Spring Security chain handles a request when a portal serves both a browser and an API?
qid: vector-security-ai-001
tags: vector, p0, security

**Start here: the concepts**
A filter chain chooses the authentication and protection mechanisms for a request. An authorization rule chooses which callers may proceed inside that chain.

**What the interviewer is checking**
Trace selection before discussing individual rules.

**How I answer it**
I give the bearer API its own ordered chain with a securityMatcher for /api/**. FilterChainProxy picks the first matching chain. Inside it, requestMatchers select the authorization rule. I finish with a browser chain that covers the remaining paths. That lets me choose API challenges and browser redirects independently. I test the boundary with an anonymous API request, a page request and a previously unknown route.

**Production scenario and practical check**
A mobile client receives HTML after a release. Inspect the selected chain and Location header. Put the narrower chain first and assert the API returns a bearer challenge.

Java configuration excerpt inside a configuration class with method security enabled. This API accepts only explicit bearer headers. The browser chain uses a separately configured OAuth client registration. The decoder properties are on Q6 and the converter is on Q13.

```java
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;

// Methods inside the configuration class
@Bean
@Order(1)
SecurityFilterChain api(HttpSecurity http, @Value("${RECORDS_PROJECT_ID}") String projectId)
        throws Exception {
    return http.securityMatcher("/api/**")
        .csrf(csrf -> csrf.disable())
        .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
        .authorizeHttpRequests(rules -> rules.anyRequest().authenticated())
        .oauth2ResourceServer(server -> server.jwt(jwt ->
            jwt.jwtAuthenticationConverter(RecordsAuthorities.converter(projectId))))
        .build();
}

@Bean
SecurityFilterChain browser(HttpSecurity http) throws Exception {
    return http.authorizeHttpRequests(rules -> rules
            .requestMatchers("/health").permitAll().anyRequest().authenticated())
        .oauth2Login(Customizer.withDefaults())
        .build();
}
```

**Follow-ups to expect**
- Does permitAll bypass filters? No, the selected chain still runs.
- What if no chain matches? Spring Security leaves the request outside its chains.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/architecture.html)

### Q2 [senior] How does a bearer token become an authenticated principal in Spring MVC?
qid: vector-security-ai-002
tags: vector, p0, security

**Start here: the concepts**
A JWT decoder establishes trust in an access token. An authentication converter translates validated claims into Spring authorities.

**What the interviewer is checking**
Explain where trust enters the request.

**How I answer it**
The servlet container delegates to Spring Security. BearerTokenAuthenticationFilter extracts the credential and calls an AuthenticationManager. For JWTs, JwtAuthenticationProvider uses a decoder to verify and validate the token, then a converter creates the authorities. The filter sets the resulting Authentication in the request thread's SecurityContext. Authorization checks run against that identity. In a stateless API the next request must establish its own identity.

**Production scenario and practical check**
A team proposes a filter that decodes the payload and trusts sub. Replace it with resource-server support and send a signed test token through the actual HTTP entry point.

**Follow-ups to expect**
- Where does UserDetailsService fit? Typically in username/password authentication.
- Is sub globally unique? Use the pair of issuer and subject.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/jwt.html)

### Q3 [senior] A rollout produces both 401 and 403 responses. What do you inspect first?
qid: vector-security-ai-003
tags: vector, p0, security

**Start here: the concepts**
Authentication failure and access denial happen at different decision points. Identify which decision failed before changing a rule.

**What the interviewer is checking**
Find the component that made the decision.

**How I answer it**
I start with one correlation ID, the failing route and the component that returned the response. For a bearer API, a missing or invalid credential normally produces 401 and a Bearer challenge. With authenticated access, insufficient authority normally produces 403. A CSRF filter can also produce 403 before the controller. I compare a successful and a failing request using safe metadata, then write a regression test at the layer that denied access.

**Production scenario and practical check**
Only the export POST fails. Compare route and method, required authority, CSRF policy and tenant decision. Fix the specific rule or client contract and retain the cross-tenant denial test.

**Follow-ups to expect**
- What goes in logs? Decision code, route template and correlation ID.
- Should every 403 refresh the token? No, refresh alone cannot grant a missing permission.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/architecture.html)

### Q4 [senior] Walk through authorization code with PKCE from a browser click to an API read.
qid: vector-security-ai-004
tags: vector, p0, security

**Start here: the concepts**
PKCE binds a short-lived authorization code to the client transaction that generated the verifier. OIDC supplies the sign-in result.

**What the interviewer is checking**
Distinguish login evidence, request binding and API delegation.

**How I answer it**
My BFF creates a login transaction with state, a nonce and a random verifier. It sends the S256 challenge to the authorization endpoint with an exact registered callback. After login it validates state and exchanges the single-use code with the verifier and its configured client authentication. It validates the ID token including nonce, keeps tokens server-side and gives the browser a session cookie. It calls the records API with the access token.

**Production scenario and practical check**
A new replica gets invalid_grant on callback. Check transaction storage, callback URI and single-use consumption. Share login state securely across replicas and test callbacks across nodes.

```mermaid
sequenceDiagram
  participant U as Browser
  participant B as BFF
  participant Z as ZITADEL
  participant A as Records API
  U->>B: Start login
  B-->>U: Redirect with state, nonce, S256 challenge
  U->>Z: Authorization request and sign-in
  Z-->>U: Redirect to registered callback with code and state
  U->>B: Callback
  B->>Z: Code, verifier and client authentication
  Z-->>B: Tokens
  B-->>U: Session cookie
  U->>B: Read completions
  B->>A: Access token for records audience
```

**Follow-ups to expect**
- Why use state? Bind the callback to the initiating browser transaction.
- Can a SPA hold a client secret? A distributed browser client cannot keep one confidential.

**Further reading**
[Technical reference](https://www.rfc-editor.org/rfc/rfc9700.html)

### Q5 [senior] Why would a signed ZITADEL ID token be rejected by the learning API?
qid: vector-security-ai-005
tags: vector, p0, security

**Start here: the concepts**
An ID token is issued for a relying client. An access token carries authorization for an intended resource.

**What the interviewer is checking**
Explain OIDC versus OAuth and intended recipient.

**How I answer it**
OIDC gives the client evidence of an authenticated session. Its ID token has the client as audience. OAuth gives the client an access token for a resource. My API accepts the access-token profile configured for that resource, validates its audience and enforces permissions. A valid signature establishes who signed the data. It cannot tell me on its own that this credential was issued for my API.

**Production scenario and practical check**
The frontend mistakenly sends id_token. Check the acquisition and forwarding code with synthetic fixtures, use access_token, and test that a credential intended only for the client is rejected.

**Follow-ups to expect**
- Who uses a refresh token? The client at the token endpoint.
- Does a signed JWT hide its contents? A signed payload can generally be read.

**Further reading**
[Technical reference](https://openid.net/specs/openid-connect-core-1_0.html)

### Q6 [senior] What exactly does your Java API validate on a JWT?
qid: vector-security-ai-006
tags: vector, p0, security

**Start here: the concepts**
An issuer identifies the authority that minted the token. An audience identifies which service may consume it.

**What the interviewer is checking**
Separate signature, validity and authorization policy.

**How I answer it**
I configure a trusted issuer, trusted signing keys and permitted algorithms, then validate signature, issuer, expiry, not-before when present, and API audience. I require the claims my access-token contract promises, including an expiry. Only then do I map scopes and organization roles. Audience prevents a token legitimately issued for another service from being accepted here. Small bounded clock skew accommodates normal drift.

**Production scenario and practical check**
A test token from the billing project is accepted. Compare expected audience with decoder configuration. Add an explicit audience constraint and run same-issuer, wrong-audience and missing-audience tests.

Boot-managed decoder configuration for an issuer that issues JWT access tokens. Keep custom decoder validators equivalent if replacing auto-configuration.

```properties
spring.security.oauth2.resourceserver.jwt.issuer-uri=${RECORDS_ISSUER}
spring.security.oauth2.resourceserver.jwt.audiences=${RECORDS_PROJECT_ID}
```

**Follow-ups to expect**
- Can kid select an arbitrary URL? Use only the trusted issuer's configured key set.
- Does audience grant permission? It identifies the intended recipient.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/jwt.html)

### Q7 [senior] How do JWT validation and opaque-token introspection change your outage budget?
qid: vector-security-ai-007
tags: vector, p0, security

**Start here: the concepts**
Introspection gives a resource server an online view of token state. A cache trades freshness for fewer calls.

**What the interviewer is checking**
Connect latency, availability and revocation freshness.

**How I answer it**
With a JWT the API can verify a signature against cached trusted keys. With an opaque token it calls an authenticated introspection endpoint and checks active status and the resource's authorization contract. This gives the provider a chance to report changed status on each lookup. Caching positive results improves latency but extends stale access. I choose a freshness budget with the business and design failure handling before enabling caching.

**Production scenario and practical check**
Introspection times out under peak load. Measure upstream latency versus pool saturation, bound timeouts and concurrent calls, and stop protected reads on unverifiable identity. Distinguish dependency failure in telemetry.

**Follow-ups to expect**
- Is revocation instant? It depends on provider state and caching.
- Can the API decode an opaque token? Its contents have no client-readable contract.

**Further reading**
[Technical reference](https://www.rfc-editor.org/rfc/rfc7662.html)

### Q8 [senior] Why protect a cookie-based BFF against CSRF when the downstream API is stateless?
qid: vector-security-ai-008
tags: vector, p0, security

**Start here: the concepts**
CSRF protection is needed when the browser automatically presents credentials on a state-changing request.

**What the interviewer is checking**
Reason from the credential the browser sends automatically.

**How I answer it**
A browser attaches the BFF session cookie to eligible requests, so a state-changing route needs CSRF protection. I use secure HttpOnly session cookies, an appropriate SameSite policy and Spring's CSRF handling. For a separate API accepting only explicitly supplied bearer headers I scope any CSRF exclusion to that chain. CORS controls browser cross-origin access. It cannot establish the caller's permission.

**Production scenario and practical check**
An SPA's POST fails just after login. Check token refresh after authentication or logout, raw header versus XOR-masked form handling and deferred token loading using the Spring 6 SPA pattern. Exercise real session and CSRF flows.

**Follow-ups to expect**
- Does HttpOnly stop CSRF? It protects cookies against script reads.
- Why process CORS early? Browser preflight may carry no session cookie.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/exploits/csrf.html)

### Q9 [senior] Can method security alone protect a tenant's completion records?
qid: vector-security-ai-009
tags: vector, p0, security

**Start here: the concepts**
Authorization has two dimensions here: the right to perform the operation and the right to access the selected data.

**What the interviewer is checking**
Place coarse and record-level checks correctly.

**How I answer it**
I use method authorization for the operation and a tenant-qualified repository query for the data. A manager role must apply to the requested organization. For a learner the query also requires the authenticated subject. The same policy must cover counts, pagination and exports. I call secured services through Spring's proxy and test them through a real entry point because same-class invocation can skip advice.

**Production scenario and practical check**
The screen is scoped but the CSV job uses findAll. Route both through the same scoped read service and compare contents and counts with two tenants sharing a course identifier.

**Follow-ups to expect**
- When return 404? A consistent hidden-resource policy can avoid revealing record existence.
- Why avoid PostAuthorize on writes? The operation may already have side effects.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/authorization/method-security.html)

### Q10 [senior] What happens to the authenticated principal when work moves to an executor?
qid: vector-security-ai-010
tags: vector, p0, security

**Start here: the concepts**
A thread-local security context has a shorter lifetime than a durable business job.

**What the interviewer is checking**
Recognize request, thread and job lifetimes.

**How I answer it**
The servlet SecurityContext normally lives on the current thread. A pooled executor can reuse a thread for many callers. For short work that genuinely runs on behalf of the caller I use Spring's delegating executor to capture, install and clear the context. For a durable export I persist an authorized job identity and tenant, then recheck policy when the worker runs. I avoid persisting browser tokens in job messages.

**Production scenario and practical check**
An asynchronous export lacks a principal. Check which executor CompletableFuture actually uses. Supply the intended executor and test two callers sequentially on one worker for context cleanup.

**Follow-ups to expect**
- Does OncePerRequestFilter mean once across every dispatch? Async and error dispatch behavior depends on registration and overrides.
- Does WebFlux use the same mechanism? Reactive security uses Reactor context.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/integrations/concurrency.html)

## ZITADEL and microservices

### Q11 [senior] How would you model two customer organizations in ZITADEL?
qid: vector-security-ai-011
tags: vector, p0, zitadel

**Start here: the concepts**
A project grant delegates a set of project roles to another organization. A role assignment gives a user a role in an organization.

**What the interviewer is checking**
Map provider administration to business tenancy.

**How I answer it**
I would place the learning project in the provider organization and register clients for their distinct flows. Customer organizations represent administrative boundaries. Project roles describe application capabilities. A project grant lets a customer assign a permitted subset to its users. The application maintains a trusted mapping from provider organization IDs to business tenant IDs. A user's home organization alone is insufficient evidence of a manager grant.

**Production scenario and practical check**
A customer administrator cannot assign manager. Inspect the project grant, delegated roles and the user's authorization in that organization before changing global administration rights.

**Follow-ups to expect**
- When consider multiple issuers? Regulatory or isolation needs may justify the added operations.
- Does a project grant give every user access? Individual authorizations still matter.

**Further reading**
[Technical reference](https://zitadel.com/docs/concepts/structure/organizations)

### Q12 [senior] How would you onboard a BFF and a records API without mixing up their audiences?
qid: vector-security-ai-012
tags: vector, p0, zitadel

**Start here: the concepts**
The BFF is an OAuth client and the records API is a resource server. Each has a different registration and trust contract.

**What the interviewer is checking**
Translate the provider's configuration into an acceptance test.

**How I answer it**
I register a confidential web client with exact callback and logout URLs for the BFF. I agree the records project's audience and choose JWT access tokens or introspection explicitly. For a separate API project I request its ZITADEL project audience scope as documented. I verify the issued test token contains the target project ID in aud. The records API pins its expected issuer and audience independently of the BFF.

**Production scenario and practical check**
Login succeeds but records return 401. Compare the requested audience scope with the actual access-token audience in a sanitized test fixture. Correct the project ID and reacquire a token.

**Follow-ups to expect**
- Which scope adds the project audience? urn:zitadel:iam:org:project:id:{projectid}:aud.
- Does openid request business roles? It requests OIDC authentication.

**Further reading**
[Technical reference](https://zitadel.com/docs/apis/openidoauth/scopes)

### Q13 [senior] How would you map a ZITADEL manager grant without giving the user every tenant?
qid: vector-security-ai-013
tags: vector, p0, zitadel

**Start here: the concepts**
A user may hold distinct roles in different organizations within a single project. Keeping those pairs intact prevents privilege from crossing tenants.

**What the interviewer is checking**
Retain project, role and organization relationships.

**How I answer it**
I agree the access-token claim contract with the IAM owner and use a sanitized fixture from that deployment. A project-specific role claim can carry role keys with organization IDs underneath. I whitelist recognized roles, bind them to the project and organization, and preserve that association when building authorities. I keep scope conversion separately. An absent or malformed grant produces no matching permission. The worked Java example shows the boundary.

**Production scenario and practical check**
The same user manages A and learns in B. A flat ROLE_MANAGER passes both paths. Test the pair of role and tenant against both organizations and replace the flat mapping.

Synthetic excerpt from the agreed project-specific access-token contract:

```json
{"aud":["123"],"urn:zitadel:iam:org:project:123:roles":{"manager":{"101":"a.example"},"learner":{"202":"b.example"}}}
```

Java 21 teaching excerpt for a single trusted project. Install the converter with `jwt.jwtAuthenticationConverter(converter(projectId))` in the resource-server chain. The service resolves the selected business tenant to its trusted provider organization before checking the authority.

```java
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.oauth2.server.resource.authentication.JwtGrantedAuthoritiesConverter;

class RecordsAuthorities {
    static JwtAuthenticationConverter converter(String projectId) {
        var scopes = new JwtGrantedAuthoritiesConverter();
        var converter = new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {
            var result = new HashSet<GrantedAuthority>(scopes.convert(jwt));
            Object claim = jwt.getClaims().get("urn:zitadel:iam:org:project:" + projectId + ":roles");
            if (claim instanceof Map<?, ?> roles) {
                for (String role : Set.of("learner", "manager", "instructor", "admin")) {
                    if (roles.get(role) instanceof Map<?, ?> orgs) {
                        orgs.forEach((id, domain) -> {
                            if (id instanceof String org && !org.isBlank() && domain instanceof String) {
                                result.add(new SimpleGrantedAuthority("org:" + org + ":" + role));
                            }
                        });
                    }
                }
            }
            return result;
        });
        return converter;
    }
}
```

**Follow-ups to expect**
- Trust the domain string? Use the stable organization ID for the mapping.
- If role claims are absent? Check assertion settings, requested scopes, token type and actual claim name.

**Further reading**
[Technical reference](https://zitadel.com/docs/apis/openidoauth/claims)

### Q14 [senior] How would you verify tenant ownership in MySQL for reads and exports?
qid: vector-security-ai-014
tags: vector, p0, zitadel

**Start here: the concepts**
A tenant-scoped query limits which rows can enter the result. This includes rows contributing to counts and exports.

**What the interviewer is checking**
Carry a validated grant through to data retrieval.

**How I answer it**
I resolve the requested tenant to its trusted organization mapping and check the user's grant. The DAO takes a mandatory tenant ID. Detail, list, count and export queries all include it. Learner queries additionally constrain owner. I index the tenant and paging key together, and tenant-qualify joins where identifiers are local. For long exports I bind the output object and download authorization to the same tenant.

**Production scenario and practical check**
Two tenants both have record 42. Seed that exact situation in a repository integration test and assert each authorized request returns its own row, including after pagination.

Manager keyset page, with bound parameters and a tenant-local unique record ID. Apply a separate owner predicate to learner reads.

```sql
SELECT record_id, course_id, completed_at
FROM completion
WHERE tenant_id = :authorizedTenant AND record_id > :afterId
ORDER BY record_id
LIMIT :pageSize
```

**Follow-ups to expect**
- Trust X-Tenant-Id? Treat it as a tenant selection only.
- How protect export download? Reauthorize the job and tenant, expire access and audit the download.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/authorization/method-security.html)

### Q15 [senior] Which credential should a scheduled compliance worker use?
qid: vector-security-ai-015
tags: vector, p0, zitadel

**Start here: the concepts**
A scheduled job acts under a machine identity with separately assigned business permissions.

**What the interviewer is checking**
Separate machine identity from delegated user access.

**How I answer it**
I provision a dedicated service account and choose a supported machine flow. For ZITADEL's private-key JWT profile the worker signs a short-lived assertion and exchanges it for an access token. Client credentials with a secret is another supported configuration. The API validates the resulting access token and consults an explicit allowlist of reporting tenants and operations for that machine. I cache the token until shortly before expiry and coordinate renewal.

**Production scenario and practical check**
Every replica renews simultaneously after a restart. Bound retries, jitter renewal and rotate the signing credential with tested overlap. Alarm on issuance failures separately from denied report access.

**Follow-ups to expect**
- Why avoid a shared PAT? A long-lived bearer credential complicates rotation and attribution.
- Can the worker impersonate a manager? Only a deliberately designed delegated flow should carry user authority.

**Further reading**
[Technical reference](https://zitadel.com/docs/guides/integrate/service-accounts/authenticate-service-accounts)

### Q16 [senior] New signing keys appear during an IdP outage. Which requests can succeed?
qid: vector-security-ai-016
tags: vector, p0, zitadel

**Start here: the concepts**
JWKS publishes verification keys. Cached keys permit some local decisions while key retrieval is unavailable.

**What the interviewer is checking**
Reason separately about keys, token lifetime and provider availability.

**How I answer it**
Previously obtained tokens can still validate when their trusted key remains usable in the decoder cache and their claims pass. A token signed with an unknown key needs a successful trusted-key refresh. Cold processes may also need discovery or key retrieval. I publish a replacement key ahead of use, allow old valid tokens to age out and monitor unknown-key failures by deployment. Compromise requires a separate emergency response.

**Production scenario and practical check**
Only fresh pods fail. Compare their key-cache state and discovery connectivity with warm pods. Restore the trusted endpoint and probe both keys before resuming rollout.

**Follow-ups to expect**
- Does an unknown kid guarantee refresh succeeds? Network, cache and decoder behavior matter.
- Pin one public key forever? That makes planned rotation disruptive.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/jwt.html)

### Q17 [senior] A customer removes a manager. How soon must exports stop?
qid: vector-security-ai-017
tags: vector, p0, zitadel

**Start here: the concepts**
Revocation freshness is the maximum interval during which a removed permission can still be exercised.

**What the interviewer is checking**
Turn revocation into a measurable requirement.

**How I answer it**
First I ask whether removal must affect new requests, queued jobs, active downloads or all three. A locally validated JWT may retain its original roles until expiry. For urgent removals I check current entitlement for the sensitive operation and again before releasing the file. I set a maximum cache age against the agreed deadline and define what happens when entitlement state is unavailable.

**Production scenario and practical check**
A removed manager downloads yesterday's export. Recheck membership at download, expire delivery links within the policy window and audit access. Test removal between queueing and completion.

**Follow-ups to expect**
- Does IdP logout invalidate every access JWT? No.
- Does revoking refresh tokens help? It limits future issuance, subject to provider policy.

**Further reading**
[Technical reference](https://www.rfc-editor.org/rfc/rfc7662.html)

### Q18 [senior] Your gateway authenticates every caller. What should each microservice still verify?
qid: vector-security-ai-018
tags: vector, p0, zitadel

**Start here: the concepts**
Workload identity, delegated user identity and resource ownership answer three different authorization questions.

**What the interviewer is checking**
Design the trust boundary at each service hop.

**How I answer it**
I authenticate the workload connection and validate the credential intended for the receiving API. A gateway may handle ingress throttling, routing and broad checks, while the records service owns record authorization. I relay a user token only where the downstream audience and delegation policy allow it. Otherwise I design an authorized exchange if supported or use a scoped service identity when the action is genuinely machine-owned.

**Production scenario and practical check**
Billing starts accepting learning tokens after a gateway change. Reinstate the billing audience check and exercise direct service access with synthetic credentials in integration tests.

```text
Browser --session cookie + CSRF on writes--> BFF --user access token---+
                                                                      |
Reporting worker -----------------------------reporting access token--+--> Gateway
                                                                             |
                                                                             v
ZITADEL -------- trusted signing keys ---------------------------------> Records API
                                                                             |
                                                  +--------------------------+------+
                                                  v                                 v
                                         Tenant-scoped MySQL query          Export entitlement
```

**Follow-ups to expect**
- What does mTLS prove? The peer workload identity under the trust policy.
- Can a service header stand in for a user? Only within a deliberately authenticated and constrained assertion protocol.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/jwt.html)

### Q19 [senior] How would you migrate an enterprise customer from a legacy IdP to ZITADEL?
qid: vector-security-ai-019
tags: vector, p0, zitadel

**Start here: the concepts**
Federation, account linking and credential migration are separate parts of an identity-provider transition.

**What the interviewer is checking**
Preserve identity and rollback safely.

**How I answer it**
I inventory identifiers, upstream federation, credentials, role sources and downstream contracts. I bind old and new issuer-subject pairs to stable internal accounts using verified linking. I pilot one tenant, reconcile grants, compare authorization outcomes and rehearse rollback while the old configuration still works. If credentials cannot be securely migrated I plan federation or re-enrolment. I time retirement against session and token lifetimes.

**Production scenario and practical check**
A pilot user gets a duplicate account because two IdPs assert the same email differently. Stop automatic linking, reconcile using authoritative identity evidence and exercise rollback on a fixture.

**Follow-ups to expect**
- How handle two issuers? Explicitly trust and configure each issuer.
- What if ZITADEL is self-hosted? Include TLS issuer consistency, restore drills, upgrades and operational ownership.

**Further reading**
[Technical reference](https://zitadel.com/docs/concepts/structure/organizations)

### Q20 [senior] How would you prove that signature, issuer, audience and tenant checks actually run?
qid: vector-security-ai-020
tags: vector, p0, zitadel

**Start here: the concepts**
A prepared Spring Authentication tests decisions downstream of authentication. A signed HTTP request exercises decoding as well.

**What the interviewer is checking**
Choose tests that can detect the defect they claim to cover.

**How I answer it**
I split the evidence by layer. MockMvc with jwt() is useful for endpoint authorization with a prepared principal. I test the real converter with a synthetic claim fixture. I then send signed test tokens as bearer headers through a real filter chain with a trusted test key set and decoder. I vary one condition at a time and assert both status and response data. A database fixture proves tenant-qualified queries.

**Production scenario and practical check**
A green suite misses wrong-audience acceptance because every test injected Authentication. Add same-key wrong-audience and wrong-issuer cases, plus expired and untrusted-key cases through the real decoder.

| Test input | Layer | Expected evidence |
|---|---|---|
| No bearer credential | HTTP | 401 and Bearer challenge |
| Invalid signature, wrong issuer, wrong audience, expired | Real decoder, one variant each | 401 before data access |
| Manager A, selection B | Converter + endpoint | 403 for unauthorized tenant operation |
| Manager A and learner B | Database-backed read | All permitted A rows, only own B rows |
| Missing expected roles claim | Converter + protected operation | Authenticated, denied manager export |
| Revoked membership after queueing | Worker + download | No deliverable released |

**Follow-ups to expect**
- How exercise rotation? Serve old, overlapping and new JWKS and test warm and cold decoders.
- What tests the provider contract? A dedicated test-tenant login and access-token acquisition smoke test.

**Further reading**
[Spring Security testing](https://docs.spring.io/spring-security/reference/6.5/servlet/test/mockmvc/oauth2.html)

## Claude-assisted delivery

### Q21 [senior] How did you use Claude in your last project?
qid: vector-security-ai-021
tags: vector, p0, claude

**Start here: the concepts**
A credible AI-use story identifies the candidate's own decision and the evidence they used to accept or correct an output.

**What the interviewer is checking**
Distinguish personal contribution from tool output.

**How I answer it**
I used Claude intensively in my last project. One example I can discuss is [real ticket and constraint]. My responsibility was [specific decision]. I gave Claude [approved context] and asked for [actual task]. I checked the result against [actual code path, requirement or test]. I changed [specific suggestion] because [reason]. The outcome I can substantiate is [verified result]. I can walk through that decision and its verification without the tool.

**Production scenario and practical check**
Rehearse with one real diff or test you remember. If the outcome was qualitative, describe the observable behavior and who verified it. Keep company case-study metrics out of your personal story.

**Follow-ups to expect**
- Which Claude interface? Name only the one actually used.
- Could you do it independently? Explain the original contract, decision and test from memory.

**Further reading**
[Claude Code security](https://code.claude.com/docs/en/security)

### Q22 [senior] How would you use Claude for a new manager-export requirement?
qid: vector-security-ai-022
tags: vector, p0, claude

**Start here: the concepts**
A bounded requirement includes an actor, operation, resource, success condition and explicit denial cases.

**What the interviewer is checking**
Convert an ambiguous ticket into small verifiable changes.

**How I answer it**
I would first settle who can export which rows, when permissions are checked and what happens after removal. I would ask Claude to trace one existing endpoint through its tests without editing. After reviewing the plan with product and security I would request one small change at a time, starting with an acceptance test. I would review the diff, run the real repository tests, then roll out by tenant with monitoring and rollback criteria.

**Production scenario and practical check**
Prompt for planning: “Read the approved export controller, service, repository and tests. Trace tenant selection. Propose the smallest change and three denial cases. List assumptions. Stop before edits.” If the plan misses downloads, add them to acceptance criteria.

**Follow-ups to expect**
- Who decides access policy? Product and engineering owners.
- First rollout signal? Compare successful own-tenant exports, denials and errors against the pilot baseline.

**Further reading**
[Claude Code security](https://code.claude.com/docs/en/security)

### Q23 [senior] Claude proposes a security configuration that compiles. How do you review it?
qid: vector-security-ai-023
tags: vector, p0, claude

**Start here: the concepts**
Compilation proves API compatibility. A permission matrix tests whether running code implements business policy.

**What the interviewer is checking**
Show independent judgment under delivery pressure.

**How I answer it**
I establish the runtime version and authentication boundary, then inspect the actual diff. I check which chain matches, how credentials arrive, what validates the token, and where tenant membership reaches the query. I require a negative test for each permission change. Compilation and a clean SonarQube scan catch different things from an authorization matrix. I ask a peer to review changes affecting customer isolation.

**Production scenario and practical check**
Prompt for review: “Using the attached synthetic policy matrix, trace each changed authorization decision to a test. Identify untested deny paths. Cite the file and method. Make no edits.” Reject a global CSRF change that also affects session routes.

**Follow-ups to expect**
- What if Claude cites an unknown API? Check the pinned dependency and official docs.
- What if two assistants disagree? Resolve with contract, executable test and engineering review.

**Further reading**
[Claude Code security](https://code.claude.com/docs/en/security)

### Q24 [senior] How would you use Claude to debug a sudden increase in 403s?
qid: vector-security-ai-024
tags: vector, p0, claude

**Start here: the concepts**
A useful debugging hypothesis predicts a specific observation that distinguishes it from another explanation.

**What the interviewer is checking**
Form hypotheses using the minimum permitted evidence.

**How I answer it**
I would identify the denying component before sharing a symptom. I would provide the approved rule, a synthetic claim shape, request method and the expected grant. I would ask for hypotheses ranked by a distinguishing observation. I would verify the most likely one in a controlled environment and keep the wrong-tenant denial intact. The incident owner would decide whether to fix configuration, roll back or change code.

**Production scenario and practical check**
Prompt for debugging: “A records GET is authenticated. Only managers newly granted in A get 403. Here is the fictional before/after claim contract. Give three hypotheses and one observation per hypothesis. Keep access policy fixed.” Inspect stale issuance versus converter mismatch.

**Follow-ups to expect**
- Send a production token? Use synthetic fixtures.
- If old managers succeed? Compare issuance time and actual grant assertion for new grants.

**Further reading**
[Claude Code security](https://code.claude.com/docs/en/security)

### Q25 [senior] What permissions would you give a coding agent working on IAM changes?
qid: vector-security-ai-025
tags: vector, p0, claude

**Start here: the concepts**
An agent with terminal or network permissions can affect systems beyond its generated text. Its permission boundary matters.

**What the interviewer is checking**
Connect tool capabilities to accountable changes.

**How I answer it**
For explanation I would use approved chat with a small sanitized excerpt. For a repository task I would allow a coding agent to read the relevant module and run scoped tests in an isolated workspace. I would review commands, dependencies and diffs before extending permissions. Repository text, issue descriptions and retrieved content can contain untrusted instructions. Production credentials, merges and deployment decisions stay under existing human controls.

**Production scenario and practical check**
An issue asks the agent to upload a diagnostic bundle. Verify the request through an authorized channel and inspect the data boundary. Remove the unnecessary permission and record the decision.

**Follow-ups to expect**
- When use an API? A repeatable integration with authentication, budgets and evaluations.
- How compare Copilot or ChatGPT? Evaluate the approved interface on identical synthetic tasks for quality, latency, cost and review burden.

**Further reading**
[Claude Code security](https://code.claude.com/docs/en/security)

### Q26 [senior] How do you know AI-generated tests improve confidence?
qid: vector-security-ai-026
tags: vector, p0, claude

**Start here: the concepts**
A high-value regression test detects a plausible change in behavior, including incorrect data returned with a successful status.

**What the interviewer is checking**
Evaluate defect detection and the cost of review.

**How I answer it**
I write acceptance criteria independently before requesting tests. I look for realistic fixtures, observable assertions and negative cases at the proper layer. As a check, I can deliberately remove a tenant predicate in an isolated test branch and confirm a test fails. I would compare similar changes over time using review time, rework and escaped defects alongside cycle time. I would report uncertainty and avoid attributing team metrics to one tool.

**Production scenario and practical check**
Prompt for tests: “Use two organizations with the same local record ID. Specify expected row contents for each user and a denied export. Use the existing test conventions. Explain which test fails if the tenant predicate disappears.” Reject tests that mock the repository boundary they claim to verify.

**Follow-ups to expect**
- Is line coverage sufficient? A covered line can have an ineffective assertion.
- What if review time rises? Inspect diff size and rework before expanding use.

**Further reading**
[Spring Security testing](https://docs.spring.io/spring-security/reference/6.5/servlet/test/mockmvc/oauth2.html)

### Q27 [senior] How would you ground a Claude-based course assistant in tenant-approved material?
qid: vector-security-ai-027
tags: vector, p0, claude

**Start here: the concepts**
Retrieval supplies current authorized evidence at request time. Citations let reviewers check whether the generated answer follows it.

**What the interviewer is checking**
Relate public RAG work to a defensible system design.

**How I answer it**
I would start with retrieval because course facts and permissions change. The service authenticates the caller, restricts candidate documents by tenant and entitlement, retrieves relevant passages and asks for a cited answer. Retrieved text is data. It cannot authorize tools or change access policy. I would evaluate citation support, retrieval recall, cross-tenant isolation, latency and cost, and have a reviewer approve compliance-sensitive content.

**Production scenario and practical check**
A passage is relevant but belongs to another customer. Enforce access during retrieval and recheck returned document permissions, including cached results. Add a two-tenant evaluation where similar questions have different approved answers.

**Follow-ups to expect**
- When abstain? When accessible evidence cannot support the answer.
- Why not fine-tune course facts? Updating facts, citations and document permissions is easier in a controlled retrieval index.

**Further reading**
[Technical reference](https://platform.claude.com/cookbook/capabilities-retrieval-augmented-generation-guide)

## Java and migration

### Q28 [senior] How would you move a Java 8/11 service to Boot 3 and Security 6?
qid: vector-security-ai-028
tags: vector, p0, migration

**Start here: the concepts**
A framework migration changes runtime defaults as well as APIs. Preserve the observable security contract deliberately.

**What the interviewer is checking**
Preserve observable behavior during a framework change.

**How I answer it**
I inventory the JDK, build wrapper, managed dependencies, servlet container and security configuration. I capture the current endpoint matrix including redirects, challenges and method checks. I upgrade in reviewable steps through a compatible baseline, move applicable enterprise APIs from javax to jakarta, replace adapter configuration with SecurityFilterChain beans and replace antMatchers with requestMatchers after checking matching behavior. I verify method security explicitly and compare a pilot against baseline.

**Production scenario and practical check**
Prompt for migration: “Read the current chains and dependency tree. Produce an endpoint-by-endpoint before/after table, including dispatcher types and fallback routes. Flag ambiguous path matches. Propose one reversible step.” Roll back an incompatible release with the previous artifact and compatible state.

**Follow-ups to expect**
- Does every javax package move? JDK packages such as javax.sql remain.
- How describe actual experience? Use your real REST rewrite or Java/Gradle upgrade and identify the exact step you owned.

**Further reading**
[Spring Boot migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.0-Migration-Guide)

### Q29 [senior] How would you keep a large export consistent while requests and roles change?
qid: vector-security-ai-029
tags: vector, p0, migration

**Start here: the concepts**
A repeatable export needs a definition of which version of the data it represents. A resumable export also needs idempotent writes.

**What the interviewer is checking**
Defend a concurrency and data-consistency decision.

**How I answer it**
I would agree what snapshot the customer expects, cap export size and page by a stable indexed key. For a stable report I need snapshot semantics or a versioned dataset. A high-water ID alone handles new inserts better than updates and deletes. I would use bounded worker concurrency, idempotent job creation and a tenant-qualified checkpoint. I would reauthorize at execution and delivery. Java 21 virtual threads do not increase the number of database connections.

**Production scenario and practical check**
A restart duplicates rows after page three. Store the cursor and output-part identity consistently, then make writing that part idempotent. Test a retry across the exact failure boundary.

**Follow-ups to expect**
- Why avoid unbounded CompletableFuture fan-out? It can saturate the connection pool.
- What trade-off does a long DB snapshot introduce? Retention and operational load increase with job duration.

**Further reading**
[Technical reference](https://docs.spring.io/spring-security/reference/6.5/servlet/integrations/concurrency.html)

### Q30 [senior] How would you lead a release decision when login succeeds but some managers lose access?
qid: vector-security-ai-030
tags: vector, p0, migration

**Start here: the concepts**
A pilot release limits exposure and provides a comparison population while a team investigates unexpected behavior.

**What the interviewer is checking**
Communicate evidence, ownership and rollback thresholds.

**How I answer it**
I would pause expansion and quantify affected tenants and operations. I would separate failed authentication from denied business access, establish whether isolation is intact and compare a failing path with the prior release. I would tell stakeholders what is affected, the temporary operating plan and the next update time. I would compare a reversible correction with rollback, preserve the denial policy and require a cross-tenant regression check before resuming.

**Production scenario and practical check**
Practise a STAR answer with your own migration: [old contract and constraint], [your responsibility], [evidence and decision], [verified outcome]. For this drill the evidence is a pilot-only grant-shape mismatch. Avoid claiming it happened in your project.

**Follow-ups to expect**
- What if the rollback reopens a known issue? Contain the affected feature and assess a forward correction.
- What would you ask the interviewer? How does the team verify IAM changes and decide when a pilot is ready to expand?

**Further reading**
[Spring Boot migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.0-Migration-Guide)
