# Vector Solutions · Study plans and questions for the interviewer

A companion to the question cards, not a question bank. Card numbers refer to the Vector security topic in the coach. Everything here is preparation guidance, not a prediction of what will be asked, and nothing in it should be presented as your own experience unless it is.

## Before you start: facts to confirm about yourself

Write short answers to these first, because the strongest interview answers come from real project details.

- Which Spring Boot and Spring Security versions did you use, and was the app session based, stateless OAuth2 or SAML?
- Which identity provider and flows? Did you configure ZITADEL, integrate it, or only study it?
- What did your last security migration involve, and what was your part?
- Which Claude product did you use (chat, Claude Code, API) and for which tasks? Which suggestion did you correct?
- One real requirement, one defect, one migration and one code review you can discuss in STAR form.

## Seven-day plan (about 2 hours a day)

| Day | Focus | Cards | Output |
|---|---|---|---|
| 1 | Request lifecycle, chains, 401 vs 403 | Q1–3, Q49–50, Q58, Q68, Q83, Q85 | Explain the filter chain aloud in 3 minutes |
| 2 | OAuth 2.0, OIDC, PKCE, tokens | Q4, Q51, Q60, Q61, Q74 | Draw the code + PKCE flow from memory |
| 3 | JWT validation, resource server, tests | Q5–7, Q20, Q64, Q84, Q86 | List what the API checks on every token |
| 4 | ZITADEL model and integration | Q11–13, Q15–16, Q70–73 | Whiteboard Customer A and B |
| 5 | Tenant isolation, production hardening | Q9, Q14, Q17–18, Q62, Q63, Q89 | Explain a cross-tenant leak and its test |
| 6 | Claude and AI-assisted delivery | Q21–27, Q40, Q65–67, Q69 | A truthful 90-second answer about your own use |
| 7 | Java and migration, mock interview | Q28–30, Q76–82, then a timed mock | Score yourself; revisit the weakest topics |

## Three-day plan

- **Day 1:** Q1–7, Q60, Q61, Q83–85. Chains, tokens and validation.
- **Day 2:** Q11–17, Q62, Q70–76, Q89. ZITADEL, tenancy and diagnosis.
- **Day 3:** Q21–27, Q65–69, Q28–30, then one timed mock with the Mock me mode.

## Final-hour revision

1. Say the request path out loud: container, `FilterChainProxy`, chain, authentication, authorization, controller.
2. List the checks on a token: signature, algorithm, issuer, audience, expiry and not-before, then tenant and role.
3. Say why a role alone does not protect a record.
4. Say the 401 vs 403 rule and where `WWW-Authenticate` comes from.
5. Say your AI workflow in order: clarify, plan, small change, tests, review, scans, staged release, with what you personally verified.
6. Read the corrections list below.

## Claims people often get wrong

- Logout or refresh token revocation does not instantly invalidate an already issued JWT access token.
- `jwt()` in MockMvc does not exercise signature, issuer or audience validation.
- `hasRole("ROLE_X")` looks for `ROLE_ROLE_X`.
- CORS is a browser rule, not authentication.
- A stateless API still needs authorization, rate limiting and tenant checks.
- A UUID in a URL is not an access control.
- Passwords are hashed, not encrypted.

## Five questions to ask the interviewer

Phrase these around what you want to learn. Do not assume their stack.

1. How are authentication and authorization responsibilities divided between the identity provider and the services?
2. What does the modernization roadmap look like for Java, Spring and security libraries, and how are upgrades tested?
3. Which quality gates must a change pass before release, and how are security findings handled?
4. What is the team's policy on AI tools: approved tools, data allowed in prompts, and how generated code is reviewed?
5. How do you measure whether engineering practices, including AI assistance, are improving delivery and quality?

## Mock interview order (60 minutes)

5 minutes introduction and project background, 15 minutes Spring Security and OAuth, 15 minutes ZITADEL and troubleshooting, 10 minutes coding or migration, 10 minutes Claude and AI delivery, 5 minutes behavioural questions and yours for them. Use the Mock me mode on any card, one question at a time, and score yourself: correctness 3, mechanism 2, example 2, trade-offs 2, communication 1.
