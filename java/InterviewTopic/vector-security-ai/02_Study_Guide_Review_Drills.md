# Vector Solutions · Study guide review drills

These exercises extend the Word guide’s servlet, OAuth, identity migration and AI workflow sections. The role and incident examples are fictional. Use Q49–51 and Q56 for applied practice and Q52–55 and Q57 for design and follow-up rounds.

### Q49 [mid] A custom audit filter produces inconsistent events. How do you distinguish dispatch from double registration?
qid: vector-security-ai-049
tags: vector, spring-security, p1

**Start here: the concepts**
A single browser action may involve REQUEST, ASYNC or ERROR dispatches. A servlet filter bean can also be registered with both the servlet container and the Spring Security chain.

**How I answer it**
I would identify the filter instance, dispatcher type, selected chain and event ID in a controlled test. OncePerRequestFilter marks a request while its filtering method runs. Two registrations can therefore produce unexpected ordering or a skipped invocation as well as duplicate work. If the filter belongs in the security chain, I would disable its separate container registration and place it deliberately relative to authentication. I would define whether an audit event represents an attempt or a completed business action.

**The live scenario**
An export times out and error rendering records a second event. Exercise a successful request, async completion and error dispatch. Assert the event count and actor for each, and verify the filter runs in the intended chain.

**Follow-ups to expect**
- Does fixing registration solve async participation? Dispatcher mapping and the filter’s async/error overrides also matter.
- Where should an export-completed event originate? At the durable business outcome so a retry can be deduplicated by job ID.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/architecture.html)

### Q50 [mid] A browser gets a redirect and an API client gets a bearer challenge on the same deployment. Who chose the response?
qid: vector-security-ai-050
tags: vector, spring-security, p1

**Start here: the concepts**
An AuthenticationEntryPoint starts the configured authentication mechanism. A bearer API and a session-based website can choose different entry points.

**How I answer it**
For an anonymous request to a protected page, exception translation can invoke the browser chain’s login entry point, which redirects the user. For a protected bearer API, the entry point normally issues a 401 with a Bearer challenge. A malformed or invalid bearer credential can be rejected by the authentication filter itself before request authorization. An authenticated authorization denial typically invokes the access-denied handler. I follow the selected chain and rejecting filter before attributing a response to token validation.

**The live scenario**
A user reports 403, but the controller and decoder recorded no invocation. Compare the BFF’s CSRF decision with the API’s bearer telemetry. A 403 by itself does not establish that a decoder validated a JWT.

**Follow-ups to expect**
- What should an API client examine besides status? WWW-Authenticate, the responding component and the correlation ID.
- What if the API responds with login HTML? Verify chain ordering and request matching using an anonymous API integration test.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/architecture.html)

### Q51 [mid] What does RFC 9700 actually require when we modernize an OAuth client?
qid: vector-security-ai-051
tags: vector, oauth, p1

**Start here: the concepts**
The OAuth security best current practice uses different requirement strengths for different clients and grants.

**How I answer it**
For a public authorization-code client, PKCE is required. For a confidential client it is recommended; I would select S256 PKCE for our BFF alongside its configured client authentication. The authorization server must support PKCE. The password grant must not be used. The implicit grant and other responses that issue access tokens at the authorization endpoint are discouraged, with narrowly qualified exceptions in the specification. For a new browser client I would use the authorization code flow and keep tokens out of the redirect URL.

**The live scenario**
A reviewer says the BFF’s client secret makes PKCE redundant. Walk through which mechanism authenticates the client and which binds the authorization code to the initiating transaction. Verify the configured client actually sends a challenge and the callback exchange supplies the matching verifier.

**Follow-ups to expect**
- Who holds the verifier? The client that initiated that login transaction.
- Does PKCE validate an ID token? The OIDC client must still validate the token and applicable nonce independently.

**Further reading**
[www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1.1)

### Q52 [senior] Security proposes a BFF; the frontend team wants a direct SPA client. How do you decide?
qid: vector-security-ai-052
tags: vector, oauth, p1

**Start here: the concepts**
Moving token handling across the browser boundary changes session operations, exposure to scripts and deployment cost.

**How I answer it**
I would draw the two paths for one report read. With a BFF, a secure HttpOnly cookie represents a browser session and the server holds the tokens. That adds server-side session operations and CSRF protection. With a direct SPA, a public client uses code plus PKCE and calls the API with its access token. We must plan browser token handling, renewal and cross-origin policy. For this sensitive portal, an existing backend and a small operations team already supporting sessions would favor the BFF. I would revisit that choice for independent API clients.

**The live scenario**
Repeat the whiteboard with a same-origin web deployment, then a mobile client. Identify who can hold a client secret, where logout happens and which layer still enforces tenant scope. A mobile client can have its own registration and use the same resource server.

**Follow-ups to expect**
- Does HttpOnly solve XSS? It limits script access to the cookie, but injected script can still initiate browser actions.
- Does choosing a BFF remove API authorization? The records service remains responsible for its data.

**Further reading**
[www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9700.html)

### Q53 [senior] Two trusted issuers both issue subject 1042. How do you avoid confusing their identities?
qid: vector-security-ai-053
tags: vector, oauth, p1

**Start here: the concepts**
An OAuth subject is scoped to its issuer. During coexistence each issuer also has its own verification keys, audiences and role vocabulary.

**How I answer it**
I would provision a registry of approved issuers and their authentication managers. An incoming issuer value can select a candidate from that registry. Its configured decoder must still verify signature, issuer, intended audience and time validity. I map the verified issuer-subject pair to an internal user and explicitly translate organization grants for each source. An unknown issuer is rejected before any provider discovery. Removing a migrated issuer requires retiring its trust entry and checking the remaining session and token windows.

**The live scenario**
Seed two test identities with the same subject and different business tenants. Assert they see different rows. Exercise an unregistered issuer and assert zero outbound discovery requests. A correct signature from issuer A must still fail with B’s expected issuer or audience.

**Follow-ups to expect**
- Could the same person have two accounts? Link them only using verified migration evidence.
- Does an issuer allowlist establish tenant access? It selects a trusted identity authority; the domain grant and record ownership are separate checks.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/multitenancy.html)

### Q54 [senior] Two tabs trigger token renewal at the same time. Why might the BFF unexpectedly sign the user out?
qid: vector-security-ai-054
tags: vector, oauth, p1

**Start here: the concepts**
With rotating refresh tokens, a successful renewal can replace the credential that another concurrent request is about to use.

**How I answer it**
I would check the provider’s documented rotation, replay and grace-window behavior. Two BFF replicas might both read the same stored refresh token. The first exchange succeeds, while the second presents the superseded token and may trigger replay handling. I would serialize refresh by authorized client and session, reload state after acquiring that coordination, and persist the new token pair atomically. For an ambiguous timeout I follow the provider’s recovery contract; a blind retry could consume a used credential.

**The live scenario**
Use a stub issuer that rotates once and coordinate two simultaneous API reads. Assert one renewal, both callers use the published access token and logs contain no credentials. Test a crash between exchange and local persistence and expect a controlled reauthentication path when recovery is impossible.

**Follow-ups to expect**
- Is rotation mandatory for every refresh token? RFC 9700 requires public clients receiving refresh tokens to use rotation or sender-constraining to detect replay.
- Is an in-memory lock sufficient? Only when all contenders share that process.

**Further reading**
[www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2)

### Q55 [architect] Compliance requires terminated staff to lose access within one minute. Would a Redis token denylist meet that promise?
qid: vector-security-ai-055
tags: vector, oauth, p1

**Start here: the concepts**
A revocation deadline applies to every protected execution path. A denylist keyed only by token ID can cover only credentials identified for revocation.

**How I answer it**
I would first list report reads, queued exports and downloads, and identify the authoritative termination event. A token-ID denylist is useful for a known stolen token. For terminating an entire account I would consider per-subject disabled state or a revocation epoch keyed by issuer and subject, plus stopping renewal. I would budget event delivery, replication and cache lifetimes against sixty seconds. Each sensitive operation must check current state, including a queued worker and final delivery. I would specify what happens when that check cannot run.

**The live scenario**
Terminate a synthetic user with two sessions while one export is queued. Measure the last permitted access in each region, including a pre-existing download link. If the storage link can outlive the deadline, change its lifetime or mediate the download. Alert on delayed revocation events.

**Follow-ups to expect**
- Would rotating the signing key help? It disrupts unrelated users and its effect depends on key caches.
- What happens during a Redis outage? For this strict requirement deny or defer sensitive operations when freshness cannot be established.

**Further reading**
[www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc7009.html)

### Q56 [mid] What belongs in CLAUDE.md for this Java service, and which controls belong elsewhere?
qid: vector-security-ai-056
tags: vector, claude, p1

**Start here: the concepts**
Project instructions give Claude Code persistent repository context. Tool permissions, credential access and CI checks are enforced through their own controls.

**How I answer it**
I would record the build and test commands verified for this repository, where tenant policy lives and one concrete example of an authorization invariant. For a report change, I would ask Claude to trace the controller, service, repository and negative test before editing. I would keep instructions short and update them when conventions change. Tool permissions restrict execution, and CI plus reviewers check the diff. I would describe this as a proposed workflow unless I actually used Claude Code on the project.

**The live scenario**
Example instruction: “Every team-completion query takes an authorized tenant. When changing a query, run the repository test with two tenants sharing a local record ID. Report the command and result.” During review, confirm the test exists and catches a missing predicate.

**Follow-ups to expect**
- Should we store provider keys here? Use approved secret management.
- How do you prove the instruction helped? Review whether the resulting change includes the relevant test and whether that test catches the known failure.

**Further reading**
[code.claude.com](https://code.claude.com/docs/en/memory)

### Q57 [senior] What did Cybage publicly describe at Vector, and how would you relate it to your own Claude use?
qid: vector-security-ai-057
tags: vector, claude, p1

**Start here: the concepts**
A customer-facing content workflow and an internal engineering workflow have different inputs, reviewers and evidence of quality.

**How I answer it**
Cybage describes two applications of Claude at Vector: a retrieval-assisted course-content workflow with subject-matter review, and Claude Code in engineering workflows with human checkpoints. My own confirmed experience is intensive Claude use on my last project. I would describe one actual task, the context I supplied, a suggestion I checked or changed, and what verified the result. The published case gives me an informed question for the interviewer about how their team reviews generated work.

**The live scenario**
For a course draft, trace a statement to an approved source and ask a domain reviewer to validate it. For a Java change, trace an acceptance criterion to a reviewed diff and an executable test. Use the evidence appropriate to each workflow.

**Follow-ups to expect**
- Which result could you claim personally? Only an outcome you observed and can substantiate.
- What would you ask the team? Which decisions require human review before generated content or code can ship?

**Further reading**
[www.cybage.com](https://www.cybage.com/success-story/software-hi-tech/we-implemented-a-claude-powered-rag-content-engine-and-a-claude-code-driven-engineering-practice-for-vector-solutions)
