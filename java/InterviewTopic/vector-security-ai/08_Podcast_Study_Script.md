# Vector Solutions · Podcast study script

An audio-ready dialogue between an interviewer (Asha) and a senior Java mentor (Dev). It is a script to read aloud or feed to a text-to-speech tool: no audio has been generated. Square brackets are directions, "[pause]" means two seconds of silence. It contains no code. Details that depend on your own work are marked so you can say them in your own words. Everything about ZITADEL and Bedrock versions should be checked against current documentation before the interview.

Runtime: about 25 to 30 minutes at a calm speaking pace. For a longer session, pause at each quiz and answer aloud before listening to the reply.

---

## Part 1 · Welcome and the map (about 2 minutes)

**Asha:** Welcome. Today is revision for a senior Java interview focused on Spring Security, OAuth and OpenID Connect, ZITADEL, and using AI tools such as Claude responsibly. I am Asha, and I will play the interviewer. With me is Dev, a senior mentor.

**Dev:** Thanks, Asha. One rule before we start: speak from what you have actually done. Where something is knowledge and not experience, say so. Interviewers trust honest candidates more than confident ones.

**Asha:** We will cover five things: how a request travels through Spring Security, how OAuth and tokens work, ZITADEL and tenant safety, how to talk about your AI work, and a final quiz.

[pause]

## Part 2 · The request journey (about 5 minutes)

**Asha:** Let us begin. A browser sends a request to a Spring Boot application. What happens before my controller runs?

**Dev:** The request enters the servlet container. Spring registers a single filter, the delegating filter proxy, and that hands off to the filter chain proxy. The chain proxy looks at the request and picks the first security filter chain whose matcher fits. Order matters, so the more specific chain, such as the one for slash api, goes first, and a catch-all chain for the browser comes last.

**Asha:** And inside the chain?

**Dev:** A series of filters. One of them extracts credentials, for example a bearer token from the header. It passes them to the authentication manager, which asks the right provider to validate them. If it succeeds, an authenticated object is stored in the security context for the rest of that request. Then the authorization filter decides whether this caller may reach this path. Finally the controller runs, and method security can add a further check.

**Asha:** Where do 401 and 403 come from?

**Dev:** A 401 means we do not know who you are, or your credential is invalid, and the response should include a challenge header that says what kind of credential is expected. A 403 means we know who you are, and you are not allowed. For a browser chain, an anonymous request is usually redirected to a login page instead of getting a 401. That is a good example of the same application behaving differently by chain.

**Asha:** A common mistake?

**Dev:** Rule order. Rules are evaluated top to bottom, so a broad permit-all placed first makes every later rule unreachable. Also, using a role check with the prefix already included, which then looks for the prefix twice. And ignoring a path completely instead of permitting it, which removes the security filters and the headers they add.

**Asha:** Stateless APIs, are they safe by default?

**Dev:** No. Stateless means no server session. You still need authorization on every request, rate limiting, input validation, and a check that the specific record belongs to this caller.

[pause]

## Part 3 · OAuth, OpenID Connect and tokens (about 6 minutes)

**Asha:** Explain OAuth to someone who confuses it with login.

**Dev:** OAuth is about delegated authorization: an application gets limited access to an API on behalf of a user or on its own behalf. OpenID Connect adds a layer on top that tells the application who the user is, through an ID token. So OAuth answers what may this client do, and OpenID Connect answers who signed in.

**Asha:** Walk me through a browser sign-in.

**Dev:** The recommended flow is authorization code with PKCE. The application sends the user to the identity provider with a client identifier, an exact redirect address, the scopes it wants, a state value, and a challenge derived from a secret it just created. The user signs in at the provider. The provider redirects back with a short-lived code. The application then calls the provider's token endpoint, sends the code and the original secret, and the provider checks that the secret matches the challenge. Only then does it issue tokens. The code alone is useless to an attacker who intercepts it.

**Asha:** Three tokens: access, ID and refresh.

**Dev:** The access token is for the API. The ID token is for the client, to say who signed in, and should not be sent to the API. The refresh token lets the client get new access tokens, and it only ever goes to the provider's token endpoint. For a browser application I prefer a backend for the frontend, where the server holds the tokens and the browser holds only a secure cookie.

**Asha:** What does my API check on a token?

**Dev:** The signature, using keys from the provider's published key set, with an algorithm I fix in advance, never one the token header chooses. The issuer must match exactly. The audience must include this API, which is the check people forget. Expiry and not-before, allowing a small clock skew. Then scopes or roles, and then, separately, whether this user may touch this tenant and this record.

**Asha:** If a user logs out, is their token dead?

**Dev:** Not necessarily. Logging out ends sessions. A self-contained token stays valid until it expires, unless the API checks with the provider each time. So keep lifetimes short, revoke refresh tokens, and for sensitive actions consider introspection or a server-side check.

**Asha:** Test question. My test uses the mock JWT helper and passes. What did it prove?

**Dev:** It proved your authorization rules work for a given principal. It did not prove signature, issuer or audience validation, because the helper skips the decoder. You need a smaller set of tests with real signed tokens and a stub key server, including a wrong audience and a rotated key.

[pause]

## Part 4 · ZITADEL and tenant safety (about 6 minutes)

**Asha:** Give me the ZITADEL model in one minute.

**Dev:** There is an instance, and inside it organizations. A project belongs to an organization and holds applications and roles. Users receive grants, which give them roles in a project. A project grant shares a project with another organization, which can then assign a permitted subset of roles to its own users. I would say plainly that I confirm exact terms in the documentation for the version in use.

**Asha:** Which application types do we register?

**Dev:** A single-page app is a public client with PKCE and no secret. A backend for the frontend is a confidential client that authenticates with a secret or key. The records API is an API application, used for introspection and as an audience. A scheduled worker is a service user, with a key, not a person.

**Asha:** Roles are missing from my token. Go.

**Dev:** First, did the client ask for the scope that returns project roles, and the one that adds the project's audience? Second, does this user have a grant for this project? Third, is the project set to put roles in the token I am reading, the access token or the ID token? Fourth, read the real claim, because its name includes the project identifier and its shape is a map from role to organizations. Fifth, make my converter tolerate a missing claim by granting nothing, so the failure is a clear denial, not a server error.

**Asha:** And the tenant side?

**Dev:** This is the part that decides a security review. A manager role does not say which customer's records. The tenant must come from the validated token or a server-side membership lookup, never from a header the client sends. Every query is filtered by it. When a record belongs to another tenant, return not found, so we do not confirm it exists. And test with two tenants who have the same role and overlapping data, against a real database.

**Asha:** A customer wants to sign in with their own corporate identity provider.

**Dev:** ZITADEL can broker that. The application still trusts only ZITADEL. The danger is account linking: do not link on an email address the external provider did not verify, and link on the provider's stable subject. Also ask who tells us when an employee leaves, because federation alone does not deprovision.

**Asha:** Why not build our own login with Spring Authorization Server?

**Dev:** You can, and for unusual requirements it is reasonable. But identity is a long tail: password reset, lockout, multi-factor, audit, federation, administration. A dedicated product saves that effort. Either way, domain authorization stays in our application.

[pause]

## Part 5 · Your own AI and agent work (about 7 minutes)

**Asha:** Your resume mentions Claude through Amazon Bedrock and Amazon Q. How did you use them?

**Dev:** [Say your own words.] The structure I would use is one real task, what context I gave, how I reviewed the result, and what verified it. For example: I asked for a plan before code, I read the diff, ran the build and tests, and checked any unfamiliar API against documentation. I treat the output as untrusted until reviewed.

**Asha:** What did it get wrong?

**Dev:** Have a true example ready: an invented method, a missing edge case, an unsafe default. Then say how you caught it and what you changed afterwards.

**Asha:** Tell me about the Ops Master Agent.

**Dev:** At the Cybage AI Hackathon in August 2026, our team built an agent for infrastructure lifecycle automation. A person describes what they need in natural language, and a seven-stage workflow turns it into Terraform and deploys it on AWS. I led core development, the model integration and the orchestration, using TypeScript, Claude on Bedrock and Terraform. I designed two mandatory human approval gates and an audit trail, and I presented a live demonstration to senior leaders. It was a hackathon prototype, and I say so.

**Asha:** Why fixed stages and not an autonomous agent?

**Dev:** Because changes to cloud infrastructure need to be predictable and reviewable. The orchestrator is ordinary code that moves a request through named stages. The model helps where language is needed: understanding the request, proposing a plan, generating Terraform and explaining results. It does not decide whether to skip validation or approval.

**Asha:** How do you make generated Terraform safe?

**Dev:** Treat it as untrusted. Constrain it to approved modules or a schema. Run format and validate, then produce a plan and compare the plan with the request. Policy checks reject anything outside an allow-list: resource types, regions, sizes, open network access, missing encryption. A person approves the exact saved plan, identified by its hash, so what runs is what was reviewed. The apply role can only create what the allow-list permits, and after apply a verification stage checks reality against the request.

**Asha:** And a prompt injection in the request?

**Dev:** The request text is data. The orchestrator validates every output, the policy rejects dangerous changes, the gates show the real plan, and the permission boundary on the apply role still stops the action if everything above fails. That last layer matters most.

**Asha:** Why Bedrock and not the vendor's API directly?

**Dev:** For an AWS-based company it uses existing identity and roles, so there is no separate long-lived key. Calls can stay on AWS networking, usage appears in the usual logging, billing is in one place, and Guardrails are available. The cost is dependence on AWS's model availability, region and quotas, and sometimes newer model features arrive later. I check current model identifiers and features in the documentation.

**Asha:** What would production need?

**Dev:** An evaluation set of real requests run on every prompt or model change. Durable workflow state so a restart resumes. Threat modelling, role review, monitoring of success rate, cost, latency and how often humans change a plan, and an owner on call. And a pilot in a sandbox account, expanding only when agreed measures are met. I would not claim any of that exists unless it does.

**Asha:** You also took a course on the Model Context Protocol.

**Dev:** MCP is an open protocol so AI applications can discover and call tools and data sources exposed by servers, in a standard way. In an agent it could expose read-only tools such as cost estimates. The risks are the same as any tool: authentication, least privilege, and tool descriptions or results that carry hidden instructions. I describe it as something I studied, not something I ran in production, unless that is false.

[pause]

## Part 6 · Quiz (about 3 minutes)

**Asha:** Quiz time. Answer out loud first. Question one: what are the checks on a JWT at a resource server?

**Dev:** Signature with a fixed algorithm, issuer, audience, expiry and not-before. Then roles and tenant.

**Asha:** Question two: your test with the mock JWT helper passes. Does that prove audience validation?

**Dev:** No. It skips the decoder.

**Asha:** Question three: user logs out. Is an already issued JWT invalid?

**Dev:** Not unless the API checks with the provider. Keep lifetimes short.

**Asha:** Question four: two customers have managers with the same role. What separates their data?

**Dev:** Tenant from the validated token or server-side membership, used in every query, tested against a real database with two tenants.

**Asha:** Question five: why two approval gates?

**Dev:** To stop before committing to a plan and before the irreversible apply, with the reviewer seeing the real diff, and approval tied to the plan hash.

**Asha:** Question six: the model suggests disabling CSRF to fix a failed post. What do you do?

**Dev:** Find out why it failed. If a cookie session exists, send the token from the frontend instead of disabling protection.

[pause]

## Part 7 · Closing (about 2 minutes)

**Asha:** Final advice?

**Dev:** Three things. Know the request path well enough to explain it without notes. Prepare two real stories, one about a security or migration problem and one about AI-assisted work, with what you personally did and verified. And ask good questions at the end: how authentication responsibilities are divided, how upgrades are tested, what the policy on AI tools is, and how impact is measured.

**Asha:** Thank you, Dev. And to everyone listening: practise aloud, use the mock mode on the cards, and be honest about what you know.

[End of script]
