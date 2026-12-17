# Vector Solutions · Basic to advanced scenario practice

Start at Q31 and follow Maya through one fictional learning portal. She manages North Academy and studies at South Academy. The first feature is a team completion report. A second ticket adds an optional plain-language summary. The examples assume Java 21, Spring MVC, Boot 3.5 and Security 6.5. The first 30 senior cards remain the priority interview set.

## Basic · understand the actors

### Q31 [fresher] Who signs Maya in, and who decides whether she can see a report?
qid: vector-security-ai-031
tags: vector, p0, security, reporting

**Start here: the concepts**
Authentication, authorization and record ownership.

**How I answer it**
ZITADEL authenticates Maya and issues credentials to the portal. Spring Security establishes an identity for the incoming API call. The reports service then checks whether that identity may perform this operation on this organization’s data. Maya manages North Academy and learns at South Academy. The same person should therefore see a North team report and only her own South completions. I would demonstrate both outcomes using the same signed-in user.

**The live scenario**
The UI hides South’s team button. A reviewer asks what enforces the restriction. Trace the reports service method and the tenant predicate in its query. A hidden button improves navigation but provides no server-side decision.

**Follow-ups to expect**
- What identifies Maya across name changes? Use the trusted issuer and subject pair.
- Where do you put business ownership? In the service policy and data-access contract.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/authorization/index.html)

### Q32 [fresher] What is the difference between a browser session and a bearer token?
qid: vector-security-ai-032
tags: vector, p0, security, reporting

**Start here: the concepts**
Two credentials on two different hops.

**How I answer it**
When Maya signs in to the backend for frontend (BFF), the browser receives a session cookie. On a later request that cookie lets the BFF recover her authenticated session. The BFF keeps her OAuth tokens server-side and calls the reports API with an access token in the Authorization header. Each hop has its own credential, lifetime and failure behavior. The records API can independently validate each call while the browser still has a stateful session.

**The live scenario**
Maya stays signed in but the API returns 401 after some time. Check whether the server-side access token expired and whether the client can renew it. Reauthenticate if renewal is unavailable. Logging out the browser on every downstream error hides the cause.

**Follow-ups to expect**
- Who stores a refresh token if one is issued? The confidential BFF protects it server-side.
- What protects a cookie-authenticated POST? Spring’s CSRF check together with the session policy.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/client/index.html)

### Q33 [fresher] What can you learn by reading a JWT, and when may you trust it?
qid: vector-security-ai-033
tags: vector, p0, security, reporting

**Start here: the concepts**
A claim is an assertion until the recipient validates the credential.

**How I answer it**
I can read the header and payload of a signed JWT to understand its format. The issuer identifies the authority, the audience names the intended recipient, and expiry limits the validity period. Before using any of those claims for access I let the configured decoder verify the signature and token policy, including the expected issuer, audience and time limits. Only then do I translate trusted scopes and roles to permissions.

**The live scenario**
The portal team sees Maya’s name in an ID token and expects it to open a report. Check which token the BFF forwarded. Acquire an access token for the records audience and test it against the real decoder.

**Follow-ups to expect**
- What does kid mean? A key identifier used with the trusted key set.
- Can a signed token contain confidential text safely? Signing alone leaves the contents readable.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/oauth2/resource-server/jwt.html)

### Q34 [fresher] What does it mean to integrate Claude on this project?
qid: vector-security-ai-034
tags: vector, p0, claude, reporting

**Start here: the concepts**
Engineering assistance and a customer-facing model invocation have different entry points.

**How I answer it**
For development I would use an approved Claude interface to understand a ticket, review a design or suggest tests. A developer checks the output and the released feature can run without calling a model. A separate product requirement might ask for a plain-language report summary. That introduces a server-side API call, customer data handling, latency and cost. I would ask which outcome product wants before creating a dependency, and describe only my actual tool use as experience.

**The live scenario**
The ticket says ‘use Claude for reporting.’ Ask whether the deliverable is a deterministic CSV, a narrative summary, or assistance writing the CSV feature. A CSV has exact values and can be built and tested in Java; a narrative needs an evaluated generation step.

**Follow-ups to expect**
- Who approves generated code? The normal human code owners.
- Does enabling Claude Code enable a runtime integration? A runtime feature requires its own service configuration and credentials.

**Further reading**
[code.claude.com](https://code.claude.com/docs/en/overview)

## Mid-level · implement and diagnose the report

### Q35 [mid] Walk me from Maya clicking “North team completions” to rows appearing on screen.
qid: vector-security-ai-035
tags: vector, p0, security, reporting

**Start here: the concepts**
Follow the credential and the decision at every hop.

**How I answer it**
On first sign-in the BFF redirects the browser to ZITADEL with a registered callback and PKCE challenge. On callback it verifies the login transaction, exchanges the code and validates the OIDC result. On the report click, the browser sends its session cookie to the BFF. The BFF forwards a records access token to the API. Spring selects the API chain, validates the bearer token and builds an Authentication. The service checks Maya’s manager grant for North; the repository selects North rows. The BFF returns the result. A repeat click reuses the session and a usable access token.

**The live scenario**
Whiteboard the request twice. On the second pass change the selected organization to South. The session and authentication can still succeed; the manager-only operation stops at the organization authorization decision before a report query runs.

Browser → BFF → ZITADEL sign-in → registered BFF callback → server-side code exchange → browser session.

```text
Browser -- session cookie --> BFF -- access token --> Spring Security filter chain
                                                            |
                                          signature, issuer, audience, time checks
                                                            |
                                                  MVC / reports service
                                                            |
                                             North manager grant check
                                                            |
                                              MySQL query scoped to North
```

**Follow-ups to expect**
- Where does Spring MVC receive the request? After the servlet security filters allow it through to DispatcherServlet.
- What proves isolation? A test where Maya manages North, learns in South and receives no South team rows.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/architecture.html)

### Q36 [mid] If we supported a local password login, what would Spring do differently?
qid: vector-security-ai-036
tags: vector, p0, security, reporting

**Start here: the concepts**
A password authentication provider has a different credential-verification job from a resource server.

**How I answer it**
For form login, the login filter builds an unauthenticated username/password token and submits it to the AuthenticationManager. ProviderManager chooses a supporting provider. DaoAuthenticationProvider loads user details and uses PasswordEncoder.matches to check the submitted password against the encoded value. On success the configured form login flow establishes the security context and saves it for the session. In the ZITADEL OIDC design the provider handles the password or passkey ceremony; the portal handles the callback.

**The live scenario**
An engineer proposes querying the stored hash and comparing it with a newly encoded input. A salted encoder can yield a different encoded string each time. Use the matching API and exercise success, failure and account-state paths in tests.

**Follow-ups to expect**
- Does UserDetailsService verify passwords? It loads the account and its stored credentials.
- Should reports receive the submitted password? Its API accepts an access token.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/authentication/passwords/dao-authentication-provider.html)

### Q37 [mid] How do you change a ZITADEL role into a Spring permission that is safe to use?
qid: vector-security-ai-037
tags: vector, p0, security, reporting

**Start here: the concepts**
Define precisely which project and organization a role belongs to.

**How I answer it**
I would start with a synthetic example of the tenant’s actual access-token claim shape. For the configured project, I read the role keys and organization IDs. I keep scopes for API capabilities and build separate authorities for known organization-role pairs. At request time I resolve the selected internal tenant to its provider organization ID and check the exact pair. If the claim is absent or in an unexpected shape, the requested manager permission is absent. The full Java converter is on Q13.

**The live scenario**
North managers start getting 403 after an IAM configuration change. Compare a newly issued test token with the fixture: project, assertion settings, nested organization and role spelling. Correct the mismatch and rerun North-allow and South-deny tests.

**Follow-ups to expect**
- Why can’t we use ROLE_MANAGER alone? It loses which organization assigned the role.
- Is a scope an organization role? A scope expresses granted API access; business membership needs its own check.

**Further reading**
[zitadel.com](https://zitadel.com/docs/guides/integrate/retrieve-user-roles)

### Q38 [mid] A learner and a manager use the same list endpoint. How do you implement the two views?
qid: vector-security-ai-038
tags: vector, p0, security, reporting

**Start here: the concepts**
Select the permitted dataset before counting or paging.

**How I answer it**
The controller accepts a tenant selection and paging inputs. A service resolves the authenticated subject and checks the selection against trusted grants. A manager gets a tenant-qualified query. A learner gets a query qualified by both tenant and owner. If neither applies, the request ends before data access. I apply the same predicates when computing totals, enforce a page-size limit and choose a stable ordering. This keeps list content and metadata consistent.

**The live scenario**
In South, Maya sees one row but the page says ‘45 learners.’ The list query filters by owner and the count query filters only by tenant. Share the same specification for both and assert the row contents and total in a database-backed test.

**Follow-ups to expect**
- If a user supplies ownerId, can we trust it? Derive learner identity from the validated subject.
- Why avoid in-memory filtering? It can leak totals and break pagination even when displayed rows look correct.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-data/jpa/reference/jpa/specifications.html)

### Q39 [mid] Why can a report GET work while the browser’s summary POST fails?
qid: vector-security-ai-039
tags: vector, p0, security, reporting

**Start here: the concepts**
Distinguish session CSRF, preflight and business authorization.

**How I answer it**
I first identify the failing hop and HTTP method. On the browser-to-BFF POST, the session cookie may be valid while the CSRF token is absent or stale after login. If the frontend is cross-origin, I also inspect whether the browser’s OPTIONS preflight succeeded. On the BFF-to-API call I instead inspect the bearer credential and business permission. I use the correlation ID to locate the decision before changing the configuration.

**The live scenario**
The failure happens after a new login and no model request appears in telemetry. Reproduce the normal UI session: obtain a fresh CSRF token using the configured SPA pattern, submit it in the expected header and check the resulting status. Keep a test for a missing CSRF token.

**Follow-ups to expect**
- Can CORS grant a manager role? It controls browser cross-origin access.
- Why is the model log empty? A BFF security filter can reject a POST before the controller starts.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/exploits/csrf.html)

### Q40 [mid] How would you use Claude to turn the report ticket into a reviewable pull request?
qid: vector-security-ai-040
tags: vector, p0, claude, reporting

**Start here: the concepts**
Give the assistant bounded work with acceptance evidence.

**How I answer it**
I would agree examples with product first: a North manager can read a North report, a South learner can read their own records, and a user without either grant is denied. I would give Claude the approved module paths and synthetic examples, ask it to trace the existing endpoint, and review its plan. Then I would request one small change and its tests. I would run the tests, inspect the SQL boundary and review the diff before submitting it to the usual peer review.

**The live scenario**
Planning prompt: “Read the report controller, service, repository and their tests. Trace how tenant selection reaches the query. Propose a minimal change for these three examples. Identify missing requirements and stop before editing.” If it proposes a schema change, check the existing tenant index and query plan first.

**Follow-ups to expect**
- When is chat enough? For a bounded design or code excerpt with approved context.
- Who owns the acceptance criteria? Product and engineering agree them, and the engineer verifies delivery.

**Further reading**
[code.claude.com](https://code.claude.com/docs/en/best-practices)

### Q41 [mid] Product wants a ‘Summarize this report’ button. Where exactly does the Claude call go?
qid: vector-security-ai-041
tags: vector, p0, claude, reporting

**Start here: the concepts**
Place a model API call after authorization and data minimization.

**How I answer it**
I would add a BFF action backed by an application service. The service authenticates the request, authorizes the selected report and obtains an approved aggregate such as assigned and completed counts for the reporting period. It passes only those facts to a server-side model client using a managed provider credential. Java calculates the numbers. Claude proposes the wording. The service checks the result and returns it beside the authoritative figures. The customer’s bearer token, individual learner rows and the model API key stay out of the prompt.

**The live scenario**
North has 42 assignments and 36 completions. The model writes ‘all learners completed training.’ Reject the unsupported conclusion and show the deterministic counts. For this simple case, discuss whether a template already satisfies product before funding the integration.

Java 21 teaching excerpt. The collaborators are application-specific interfaces. The report service resolves the actor from Spring's authenticated context, checks manager access and queries by the authorized tenant. Only the aggregate DTO reaches the model adapter.

```java
import java.time.YearMonth;

// Records and method inside the summary service
record SummaryFacts(int assigned, int completed) {}
record SummaryView(SummaryFacts figures, String narrative) {}

SummaryView summarize(TenantId selection, YearMonth month) {
    var report = reports.readAuthorizedManagerAggregate(selection, month);
    var facts = new SummaryFacts(report.assigned(), report.completed());
    if (facts.assigned() == 0) {
        return new SummaryView(facts, "No assignments in this period.");
    }
    var baseline = "%d of %d assignments completed."
        .formatted(facts.completed(), facts.assigned());
    // The adapter enforces a deadline and represents temporary failure as empty.
    var narrative = modelClient.proposeWording(facts)
        .filter(text -> summaryPolicy.accepts(text, facts))
        .orElse(baseline);
    return new SummaryView(facts, narrative);
}
```

An open-ended factuality check is difficult to guarantee. For high-assurance output, constrain the model to selecting approved wording variants and let Java insert every figure. If that yields no advantage over the baseline, ship the template.

**Follow-ups to expect**
- Can the browser call the provider with our key? Keep the provider credential on the server.
- Does the model choose the tenant? The application resolves and authorizes the report before creating model input.

**Further reading**
[platform.claude.com](https://platform.claude.com/docs/en/api/messages/create)

### Q42 [mid] How would you test the summary endpoint without paying for a model call in every build?
qid: vector-security-ai-042
tags: vector, p0, claude, reporting

**Start here: the concepts**
Verify access, payload and output behavior independently.

**How I answer it**
I inject a model-client interface. An HTTP-level test proves a denied request never reaches that client. With a permitted user I capture the outbound request to a stub and check the allowed fields, tenant-specific counts and absence of identifiers. I separately test malformed content, a timeout and an unsupported numeric claim. A small approved evaluation set exercises the real provider outside routine unit tests, because a stub cannot measure summary quality.

**The live scenario**
Seed North with 36 completions and South with 7. For a North request assert the captured facts contain 36, the result matches the fixture and South contributes nothing. Include a permitted tenant with zero rows to catch accidental fallback to an unfiltered query.

| Request | Expected API result in this design | Model adapter |
|---|---|---|
| Anonymous | 401 | Never called |
| Authenticated South learner requests South manager summary | 403 | Never called |
| North manager, 42 assigned and 36 completed | 200 with North figures | Only approved aggregate sent |
| North manager, zero assignments | 200 with empty-period message | Never called |
| North manager, provider unavailable | 200 with figures and fallback wording | Attempt bounded by deadline |

**Follow-ups to expect**
- Should tests assert the exact prose? For a live model, assert required facts and a quality rubric.
- What should a denied caller cost? Zero outbound model calls.

**Further reading**
[docs.spring.io](https://docs.spring.io/spring-security/reference/6.5/servlet/test/mockmvc/oauth2.html)

### Q43 [mid] How should the portal behave if Claude is slow, overloaded or unavailable?
qid: vector-security-ai-043
tags: vector, p0, claude, reporting

**Start here: the concepts**
Keep an optional enrichment off the critical report-read path.

**How I answer it**
I would render the authorized figures independently and give the summary request its own timeout, concurrency limit and tenant budget. For an interactive call I choose a short deadline based on the user experience. A transient failure may justify a bounded retry within the remaining budget. Expensive summaries can use an asynchronous job with an idempotency key. When generation fails, the UI can still show the figures and a clear summary status.

**The live scenario**
Provider latency jumps while database latency stays flat. Compare queue time, model time, timeout counts and cost per completed summary. Disable enrichment for the pilot if needed. Returning ‘no completions’ would misrepresent a provider failure as a business result.

**Follow-ups to expect**
- Which errors merit retries? Consider rate limits and transient server errors with backoff and available deadline.
- Should an unavailable model block report export? The deterministic export can proceed independently.

**Further reading**
[platform.claude.com](https://platform.claude.com/docs/en/api/errors)

### Q44 [mid] Which production observations separate an IAM failure from a bad AI response?
qid: vector-security-ai-044
tags: vector, p0, claude, reporting

**Start here: the concepts**
Instrument the business operation as a sequence of decisions.

**How I answer it**
I attach a correlation ID across the BFF, records service and model client. I record the operation and outcome at authentication, tenant authorization, query execution and summary generation. I use low-cardinality reason codes and latency histograms. I keep credentials and raw prompts out of ordinary logs. This lets on-call answer whether a customer was denied, the report was empty, or valid figures simply lacked a narrative.

**The live scenario**
The UI says ‘summary unavailable.’ A 403 with zero model calls suggests an authorization decision. A successful authorized query followed by a model timeout suggests provider dependency failure. A successful provider response rejected by the fact checker points to an output-quality issue.

**Follow-ups to expect**
- What belongs in an audit event? The governed actor reference, action, authorized tenant, outcome and time.
- Which metric reveals waste? Provider calls per successfully delivered summary alongside input/output usage.

**Further reading**
[opentelemetry.io](https://opentelemetry.io/docs/concepts/observability-primer/)

## Advanced · defend the production design

### Q45 [senior] A manager loses access while a summary job is queued. Who may receive the result?
qid: vector-security-ai-045
tags: vector, p1, claude, reporting

**Start here: the concepts**
Authorization has a time dimension across job creation, execution and delivery.

**How I answer it**
I persist the job with an internal subject reference, tenant, report version and purpose. Before reading facts, the worker checks current entitlement under our agreed freshness requirement. Before download, the application verifies that the requesting user may read that tenant’s report version now. If the grant was removed after generation, delivery is denied and stored artifacts follow the retention policy. The worker uses its own narrowly scoped identity; a queue message does not grant customer privileges.

**The live scenario**
Test three transitions: removal before execution, removal during generation and removal before retrieval. Assert what happens to the model call, stored result and download in each case. If policy requires preventing disclosure to the provider after removal, explicitly define the authorization instant for dispatch.

**Follow-ups to expect**
- Can we retract data already sent to the provider? Treat dispatch as a disclosure and minimize what is sent.
- How do we bound stale entitlement decisions? Set an explicit cache window or perform a current authoritative check for the sensitive step.

**Further reading**
[www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc7662.html)

### Q46 [senior] Could a shared summary cache expose another customer’s data? Design the key and the checks.
qid: vector-security-ai-046
tags: vector, p1, claude, reporting

**Start here: the concepts**
Equal-looking questions can have different authorized answers.

**How I answer it**
I would authorize each request before looking up its result. For a shared tenant-level aggregate, I would key on tenant, authorized view, report snapshot and generation configuration. A learner-specific view needs the subject or an equivalent scope fingerprint. I would cache only results whose visibility contract I can express and invalidate or expire them as inputs change. On retrieval I recheck the current caller’s entitlement; putting a tenant in a key alone cannot enforce access.

**The live scenario**
North and South ask ‘summarize May’ and have different results. Populate the North cache, request South, then request the narrower learner view within North. Verify isolation, cache hit behavior and stale-report invalidation in that order.

**Follow-ups to expect**
- When skip caching? If fine-grained entitlements cannot be represented reliably or reuse is negligible.
- Why version the prompt? A reviewed wording-policy change can make older summaries inappropriate.

**Further reading**
[cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

### Q47 [senior] The model gives a plausible explanation for a completion-rate drop. Can we publish it?
qid: vector-security-ai-047
tags: vector, p1, claude, reporting

**Start here: the concepts**
Separate a measured change from an unsupported causal claim.

**How I answer it**
If our approved input only says 36 of 42 assignments were completed, the system cannot conclude why. I would define allowed claims, require evidence for comparisons and compute denominators and rounding in Java. For compliance-sensitive publication I would require a human reviewer or use a constrained template. I would evaluate summaries for factual consistency, privacy and abstention with examples covering empty cohorts, changed definitions and small samples.

**The live scenario**
Suppose the previous month counted learners and this month counts assignments. A percentage-point comparison is misleading even if both arithmetic calculations are correct. Include metric definitions in the report and suppress the comparison when they differ.

**Follow-ups to expect**
- What if the model always produces valid JSON? Schema validity says little about factual support.
- How would you measure a pilot? Track factual error rate on reviewed cases, human corrections, latency and cost per accepted result.

**Further reading**
[platform.claude.com](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)

## Architecture · choose an approach

### Q48 [architect] Would you choose a template, a Claude API integration or retrieval-augmented generation for this feature?
qid: vector-security-ai-048
tags: vector, p1, claude, reporting

**Start here: the concepts**
Choose the smallest design that satisfies the information requirement.

**How I answer it**
For counts and one sentence of fixed wording I would start with a deterministic template. If customers need varied plain-language explanations across authorized metrics, I would pilot a constrained model call with a fact-checking evaluation and fallback. If they ask which policy document explains a deadline, I need current cited evidence, so I would add entitlement-filtered retrieval and validate the citations. I would evaluate each design on the same representative questions and measure correctness, cost and latency before expanding it.

**The live scenario**
In a design review, classify ‘How many are overdue?’, ‘Explain this month in plain English’ and ‘Which policy requires this renewal?’ Trace exactly which data each option needs and where access is checked. A single model call is unnecessary for the count and insufficient evidence for the policy answer.

**Follow-ups to expect**
- Who calculates overdue status? The versioned business rules in the application.
- What if no accessible policy supports the answer? Return an explicit insufficient-evidence result.

**Further reading**
[platform.claude.com](https://platform.claude.com/cookbook/capabilities-retrieval-augmented-generation-guide)
