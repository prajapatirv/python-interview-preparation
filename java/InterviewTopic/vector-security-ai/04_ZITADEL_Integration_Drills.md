# Vector Solutions · ZITADEL integration drills

These cards extend Q5 and Q11–Q16 with application types, token format, claim customization, diagnostics, federation, operations and the build-versus-buy decision. The learning portal, customers and numbers are fictional. ZITADEL scope names, settings and defaults change between releases: confirm each against the documentation for the version in use, and treat everything here as study material, not your confirmed experience.

### Q70 [mid] Which ZITADEL application type do you register for the SPA, the BFF and the records API?
qid: vector-security-ai-070
tags: vector, zitadel, oauth, p0

**Start here: the concepts**
A ZITADEL project contains applications, and each application type fixes the client's authentication method and permitted flows. A browser app cannot keep a secret. A server-side app can.

**How I answer it**
A single-page app is a public client: authorization code with PKCE and no client secret. A server-rendered web app or a BFF is a confidential client: authorization code, ideally with PKCE as well, and a client secret or a private key JWT to authenticate at the token endpoint. The records API is registered as an API application. It does not log users in. It exists so ZITADEL can authenticate the API when it calls the introspection endpoint, and so the project has an audience to put in tokens. A scheduled worker is a service user, not an application. I register the exact redirect and post-logout URIs for each environment and keep development-mode allowances such as plain http out of production.

**The live scenario**
A developer registers the BFF as a user-agent (SPA) application to avoid managing a secret. The login works, but the BFF now holds a public client identity, so anyone who copies the client ID can start flows as it. Move it to a web application with a stored secret or key, and keep the secret in a managed secret store.

**Follow-ups to expect**
- Why does a PKCE public client still need exact redirect URIs? The redirect URI is what stops a code being delivered to a different site.
- Does the API application authenticate users? No. Users authenticate with the SPA or BFF application. The API validates the resulting access token.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/manage/console/applications)

### Q71 [senior] Does ZITADEL give your API a JWT or an opaque access token, and how does the Spring configuration differ?
qid: vector-security-ai-071
tags: vector, zitadel, jwt, p0

**Start here: the concepts**
An access token is either a self-contained signed JWT, which the API verifies locally, or an opaque reference string, which the API must send to the introspection endpoint to learn what it means. The format is an application setting, so I confirm it instead of assuming.

**How I answer it**
If the application issues JWT access tokens, the Spring resource server uses `issuer-uri` or `jwk-set-uri`, validates signature, issuer, expiry and my audience check, and needs no per-request call to the provider. If it issues opaque tokens, I configure opaque-token introspection with the API application's credentials. Every uncached request then depends on ZITADEL being reachable, so I bound the timeout and decide whether to cache positive results for a few seconds and accept that revocation is seen late by that amount. I do not configure both on one chain to see which works. I read a sample token, see whether it has three dot-separated parts, and then choose.

**The live scenario**
The API is configured for JWT validation but receives a short random string and returns 401 with "Invalid token" on every request. Check the application's access token type in the console and either switch the type or switch the resource server to introspection. Add an integration test for the chosen mode.

**Follow-ups to expect**
- Which format is easier to revoke? Opaque with introspection, at the cost of a network call.
- Can the API tell an ID token from an access token? Only by claims and audience checks, which is why I validate them.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/integrate/token-introspection)

### Q72 [senior] Roles do not appear in the token. What do you check?
qid: vector-security-ai-072
tags: vector, zitadel, troubleshooting, p0

**Start here: the concepts**
Role claims are not simply present for every token. They depend on what the client requests in scope, on the user having an authorization for the project, and on where the roles are placed (access token, ID token or user-info response).

**How I answer it**
I work through a short list. First, the authorization request: did the client ask for the scope that returns project roles, and, where relevant, the scope that adds my project's audience? Second, does this user actually have a grant for this project and these roles in the organization being used? Third, is the project configured to assert roles, and are they placed where my API reads them (ZITADEL has settings to add roles to the access token and ID token)? Fourth, decode a sanitized sample from a test user and read the real claim name and nesting. I do not rely on a blog's example. Fifth, my converter: does it tolerate the claim being absent, being a map rather than a list, and containing roles from several organizations?

**The live scenario**
A manager gets 403 on every export. The token has the right audience but no roles claim. The cause is that the SPA's authorization request lacked the roles scope, so the fix is in the client request, not in Spring. Add a test that fails if the converter produces no authorities, so the problem is visible in CI.

**Follow-ups to expect**
- What should the converter do with a missing roles claim? Return no authorities, so access is denied by default. It should not throw an exception that turns into a 500.
- Why not read roles from user-info on every request? It adds a dependency and latency, so I prefer the token unless freshness requires otherwise.

**Further reading**
[zitadel.com](https://zitadel.com/docs/apis/openidoauth/claims)

### Q73 [senior] The API needs a claim ZITADEL does not issue, such as your internal tenant ID. How do you add it?
qid: vector-security-ai-073
tags: vector, zitadel, p1

**Start here: the concepts**
There are two places to resolve this: customize the token at the provider, or look the value up in the application. The decision depends on how trustworthy and how fresh the value must be.

**How I answer it**
ZITADEL supports custom logic that can add claims during token creation, through its Actions feature, and users can carry metadata. I would use that for stable, low-risk values, such as an internal user ID, written by an administrator and not editable by the user. For authorization-critical data that changes, for example whether this person is still a manager of Customer A, I prefer the application to look up its own membership table keyed by the verified subject and organization, because a token is a snapshot until it expires. I also keep the claim contract documented and versioned, because every service now depends on it. The exact mechanism name and API have changed between ZITADEL versions, so I check the current documentation first.

**The live scenario**
A team stores `tenantId` in user metadata that the user can edit through a self-service page. A learner changes it and reads another tenant. Make the metadata admin-only or stop trusting it, and verify the tenant from server-side membership.

**Follow-ups to expect**
- Do custom claims increase token size? Yes, and large headers can be rejected by proxies, so keep them small.
- What if the Action fails? Decide whether login should fail or continue without the claim, and test that choice.

**Further reading**
[zitadel.com](https://zitadel.com/docs/concepts/features/actions)

### Q74 [senior] A user logs out of the portal. Is their access token dead?
qid: vector-security-ai-074
tags: vector, zitadel, oauth, p1

**Start here: the concepts**
Logout ends sessions: the application's session, and optionally the provider's single sign-on session. It does not by itself make an already issued self-contained JWT invalid.

**How I answer it**
I describe three layers. The BFF session is destroyed and its cookie cleared. The provider session can be ended with RP-initiated logout, using the registered post-logout redirect URI and an ID token hint. Refresh tokens can be revoked at the token endpoint, which stops new access tokens being minted. Existing JWT access tokens remain acceptable to an API that validates locally until they expire, which is why I keep their lifetime short and for sensitive actions I either use introspection or check a server-side state such as a membership version. I also point out single logout across several applications is not guaranteed unless each one is configured to take part.

**The live scenario**
A terminated manager's laptop is stolen with a live browser tab. The BFF session is destroyed from an admin action, the user is deactivated in ZITADEL, and refresh tokens are revoked. The remaining exposure is the access token lifetime, say five minutes, and the product owner decides whether that is acceptable for exports.

**Follow-ups to expect**
- How would you shrink that window? Shorter lifetimes, introspection on sensitive endpoints, or a version number checked against a fast store.
- Does deactivating a user in ZITADEL invalidate tokens already issued? Do not assume so. Test it in your version.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/integrate/login/oidc/logout)

### Q75 [mid] Login fails with "invalid redirect URI" or a PKCE error. How do you diagnose it?
qid: vector-security-ai-075
tags: vector, zitadel, troubleshooting, p0

**Start here: the concepts**
The redirect URI is compared exactly with the registered list. A PKCE failure means the code verifier sent at the token step does not hash to the challenge sent at the authorization step.

**How I answer it**
For a redirect error I compare three strings character by character: the URI the client sent, the URI registered on the application, and the one the proxy actually exposes. Differences I look for are scheme, host, port, a trailing slash, path case and a base path added by the gateway. Behind a TLS-terminating proxy the application may build `http://` instead of `https://` unless forwarded headers are honoured. For a PKCE error I check that the challenge method is S256, that the verifier is stored per login attempt, not per user, and that two tabs do not overwrite each other's verifier. I read the error and error_description from the provider response, and I do not log the code or tokens.

**The live scenario**
Login works locally and fails in staging with an invalid redirect error. The registered URI is `https://portal.stage.example/login/oauth2/code/zitadel`. The log shows the app sent `http://portal.stage.example/...`. Configure forwarded header handling and add a test that asserts the generated redirect URI.

**Follow-ups to expect**
- Can wildcards simplify this? Avoid them. A broad redirect rule is how codes leak.
- What about the state value? It ties the callback to the browser that started the login and defends against forged callbacks.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/integrate/login/oidc/login-users)

### Q76 [senior] How do you diagnose a 401 from a ZITADEL-protected API without exposing a real token?
qid: vector-security-ai-076
tags: vector, zitadel, troubleshooting, p0

**Start here: the concepts**
A token is a credential. Pasting one into a chat, ticket or online decoder gives it to someone else, so diagnosis works on structure and a few safe claims.

**How I answer it**
I start from the response: the status, the `WWW-Authenticate` header and its `error` field, and the correlation ID. Then I examine the token locally and only its header and payload: `alg`, `kid`, `iss`, `aud`, `exp`, `nbf` and scope. I compare `iss` exactly with the configured issuer string and `aud` with the API's expected audience. I fetch the discovery document and JWKS myself to confirm the `kid` exists and the issuer matches. Then I check the clock: a few seconds of skew can cause `nbf` or `exp` failures. I enable Spring Security debug logging for the decoder in a test environment and mask the Authorization header in all logs. For a fix I write a failing test that reproduces the exact class of failure.

**The live scenario**
After a proxy change, tokens are rejected with an issuer mismatch. The discovery document now lists a different host from the `iss` in tokens. Align the external domain configured in ZITADEL with the URL clients use, rather than disabling issuer validation.

**Follow-ups to expect**
- What should logs contain? Token ID if there is one, subject hash, issuer, audience and the failing check, not the token.
- Is it acceptable to turn off issuer checking temporarily? No. It removes the check that stops tokens from another issuer.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)

### Q77 [senior] A customer wants to sign in with its own corporate identity provider. How does that work with ZITADEL?
qid: vector-security-ai-077
tags: vector, zitadel, federation, p1

**Start here: the concepts**
ZITADEL can act as a broker. It can be configured with an external identity provider, such as an OIDC or SAML provider, so the user authenticates there while the application still receives a ZITADEL token.

**How I answer it**
The application keeps one integration, with ZITADEL, and does not learn about each customer's provider. In ZITADEL I would configure the external provider for that customer's organization, decide how users are matched to existing accounts or provisioned on first sign-in, and map attributes. I would not let an unverified email address from an external provider link to an existing account, because that allows account takeover. I decide who owns lifecycle: if the corporate provider removes an employee, do we hear about it? Federation without provisioning or deprovisioning leaves stale accounts, so I ask whether the customer needs a lifecycle mechanism such as SCIM, if our ZITADEL version supports it, or a periodic reconciliation.

**The live scenario**
Customer B signs in through its provider and sees Customer A's records because account linking matched on a shared email domain. Link on the provider's stable subject for that customer, not on email text, and assert tenant membership from the grant, not from the domain.

**Follow-ups to expect**
- What if the customer changes provider? Plan a re-link process and keep your internal user ID stable.
- Who enforces MFA? Decide whether ZITADEL's policy or the external provider's. State it explicitly.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/integrate/identity-providers/introduction)

### Q78 [mid] How do MFA, passwordless and lockout fit in, and what stays the application's job?
qid: vector-security-ai-078
tags: vector, zitadel, iam, p2

**Start here: the concepts**
With a central identity provider, credential policy is configured there: password rules, multi-factor methods, passkeys and lockout. The application consumes the outcome and decides what it needs.

**How I answer it**
I would set authentication policy in ZITADEL, for example requiring a second factor for managers and administrators, and offering passkeys for passwordless sign-in. The application does not collect passwords. For a sensitive action such as exporting every learner's record, I can request stronger authentication using the authentication context claims that the provider supplies, if the version supports them, and reject tokens that do not show it. I do not hard-code the claim value without reading what my instance issues. Locking out repeated failures is the provider's responsibility for login, while the application still rate-limits its own endpoints.

**The live scenario**
Security asks that exports need MFA. A learner and a manager both authenticate with a password only. Add a policy so the manager's login requires MFA, then test that an export with a token lacking the second factor receives an authorization error with a clear message.

**Follow-ups to expect**
- Is MFA state a claim you trust? Yes, when it comes from the validated token of your issuer.
- What about service accounts? They have no MFA. Use key-based credentials, narrow scopes and rotation.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/manage/console/default-settings)

### Q79 [senior] How do you provision customers and users automatically, and keep an audit trail?
qid: vector-security-ai-079
tags: vector, zitadel, operations, p1

**Start here: the concepts**
Creating organizations, users and grants by hand does not scale or leave a review trail. ZITADEL exposes management APIs, and it records events for changes.

**How I answer it**
Onboarding a customer becomes a script or service: create the organization, assign an initial administrator, create the project grant with the roles that customer may delegate, and record the mapping from ZITADEL organization ID to our tenant ID. The caller is a service user with a narrow administrative role, authenticated with a key, not a personal account. I run the steps idempotently so a retry does not create duplicates and I write the result to our own audit log. The identity provider's event history shows who changed a grant and when, and I would export or forward the events needed by compliance. The exact API surface differs between versions, so I check the current reference rather than copy old calls.

**The live scenario**
An engineer creates a manager grant by hand and forgets the tenant mapping, so the user can sign in but sees nothing. Move that onboarding into code with a checklist and a test that fails if a grant exists without a mapping.

**Follow-ups to expect**
- What permission does the onboarding service need? Only organization and grant management for its scope, not instance administration.
- How do you review changes? Treat the onboarding code and role definitions as code, with pull requests.

**Further reading**
[zitadel.com](https://zitadel.com/docs/apis/introduction)

### Q80 [senior] Cloud or self-hosted ZITADEL: what do you own in each case?
qid: vector-security-ai-080
tags: vector, zitadel, operations, p1

**Start here: the concepts**
With the vendor's cloud service, the provider runs the servers. When self-hosting, your team runs the identity system, which is a critical dependency: if it is down, nobody signs in.

**How I answer it**
Self-hosting means we own deployment and upgrades, a supported database and its backup and restore, TLS certificates and domain setup, secrets for the master key and service keys, scaling and high availability, monitoring and alerting, and incident response. The external domain and TLS termination must be consistent, because the issuer in tokens is derived from it. We would rehearse restoring from backup, not just take backups. With the cloud service, we still own configuration, our application's integration, role design and incident handling for our side, and we depend on the vendor's availability, region options and data-residency terms. I would choose based on compliance, residency, the team's ability to operate a critical service and cost, and I would not claim operations experience I do not have.

**The live scenario**
A database restore is needed after a failed upgrade. If the master encryption key was not stored separately, encrypted data cannot be read. Document where the key lives and test a restore into a clean environment.

**Follow-ups to expect**
- What would you monitor? Login success rate and latency, token endpoint errors, database health, certificate expiry and queue or event backlog.
- Can you change the issuer later? It affects every client and every token, so plan it as a migration, not a setting.

**Further reading**
[zitadel.com](https://zitadel.com/docs/self-hosting/deploy/overview)

### Q81 [architect] Why use ZITADEL instead of building login and tokens with Spring Authorization Server?
qid: vector-security-ai-081
tags: vector, zitadel, architecture, p1

**Start here: the concepts**
Identity is a product area with its own risks and long tail: account recovery, MFA, federation, lockout, audit, consent and administration screens. Spring Authorization Server is a framework for building an authorization server, not a finished identity product.

**How I answer it**
Buying or adopting a dedicated provider lets the team spend effort on the learning domain and not on credential storage and login flows. It brings standards support, admin tooling, multi-tenancy concepts and operational features. The cost is dependence on the provider's model and release cycle, and operating or paying for it. Building on Spring Authorization Server fits when requirements are unusual and the team can staff identity engineering long term. Either way the application keeps its own authorization: which tenant owns which record and which action a role may perform in the domain. I would present this as a trade-off with a recommendation, and compare ZITADEL conceptually with Keycloak, Auth0 and Microsoft Entra ID on hosting model, multi-tenancy, extensibility, cost and team familiarity, without claiming one is best for everyone.

**The live scenario**
A team proposes a custom login page that checks passwords against the learner table because "it is only a small portal". List what they would also need: reset flow, lockout, MFA, audit, session controls, breach handling. Then estimate the maintenance, and decide.

**Follow-ups to expect**
- What would make a custom provider reasonable? Very unusual protocol or data-residency requirements and the staff to own it.
- What moves to the provider and what stays? Authentication and token issuance move. Domain authorization and tenant data stay.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-authorization-server/reference/overview.html)

### Q82 [senior] How would you run a safe local ZITADEL demo and test environment?
qid: vector-security-ai-082
tags: vector, zitadel, testing, p1

**Start here: the concepts**
A reproducible environment lets anyone check the integration without real credentials. It should be disposable and contain only fictional users.

**How I answer it**
I would run a throwaway ZITADEL instance with containers, seed an organization, a project, a SPA or web application, an API application, test users with known roles and a service user, and keep every identifier and key in an untracked environment file with placeholders in the repository. A script creates the fixture and prints the client IDs. The Spring application reads the issuer from an environment variable. For automated tests I prefer a stub issuer with a generated key pair and a JWKS served by WireMock, so continuous integration is fast and deterministic, and I keep a smaller set of tests that run against the real ZITADEL container. Examples with curl use placeholders such as `$CLIENT_ID` and never real values.

**The live scenario**
A new teammate clones the repository and wants to see Customer A and B isolation. They run one script, sign in as each fictional manager and see that the export for A contains none of B's rows. The same scenario runs in CI against the stub issuer.

**Follow-ups to expect**
- Why not point tests at a shared cloud tenant? Shared state makes tests flaky and risks leaking real data.
- How do you keep secrets out of Git? Ignore the env file, scan commits and use a secret manager for anything shared.

**Further reading**
[zitadel.com](https://zitadel.com/docs/self-hosting/deploy/compose)
