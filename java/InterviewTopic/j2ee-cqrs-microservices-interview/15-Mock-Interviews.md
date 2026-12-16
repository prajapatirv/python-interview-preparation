# Mock interviews and answer key

Five timed rounds for a senior Java/J2EE role. Say the answer aloud, keep to the time and then compare with the key. In the Coach, use **Mock round on this topic** to practise the same cards with scoring. Card numbers point to the full answers; [REVISION.md](REVISION.md) holds the 60-second versions.

## How to score yourself

For each question give 0 to 2 points on each of four checks: **context** (did you state the problem and use case), **mechanism** (did you explain how it works), **trade-off** (did you name a cost or a failure mode) and **evidence** (did you say how you would verify or measure). Eight is a strong answer, five to seven is acceptable, below five means revisit the card.

## Round 1 — Java 17/21 and Spring Boot (30 minutes)

| # | Question | Time |
|---|---|---|
| 1 | What changed between Java 8 and 17/21 that matters for a backend service? | 3 min |
| 2 | How do virtual threads work, and what would you check before enabling them? | 4 min |
| 3 | Why is `double` wrong for money, and what do you use? | 2 min |
| 4 | Walk through what breaks moving from `javax` to `jakarta` and Spring Boot 3. | 4 min |
| 5 | Explain `@Transactional` propagation and one pitfall that loses data. | 4 min |
| 6 | How would you secure an API with JWT in Spring Security 6? | 4 min |
| 7 | How do you find and fix an N+1 query? | 3 min |
| 8 | What is your testing strategy for a payment service? | 3 min |
| 9 | Live: sketch `switch` over a sealed `PaymentEvent` with a record pattern. | 3 min |

**Key.** 1: Q1. 2: Q2 (mount and unmount, carrier threads) plus the checks: pooling limits and pinning (Q3). 3: Q8 (`BigDecimal` from strings, scale, rounding, `compareTo`, minor units). 4: Q9 and Q10 (imports, libraries, Tomcat 10, OpenRewrite, removed modules). 5: Q14 (self-invocation, checked exceptions, `REQUIRES_NEW`). 6: Q15 (resource server, issuer, audience, `401` versus `403`, ownership checks). 7: Q17 (count statements, `@EntityGraph`, projections). 8: Q20 (slices, Testcontainers, contract tests). 9: Q6 and `coding/EnterprisePatterns.java` exercise 8.

## Round 2 — REST, SOAP and API design (30 minutes)

| # | Question | Time |
|---|---|---|
| 1 | Make `POST /payments` safe to retry. | 5 min |
| 2 | Design pagination for a transaction history with millions of rows. | 4 min |
| 3 | `PUT` versus `PATCH`, and how do you prevent lost updates? | 3 min |
| 4 | How do you version an API for external partners? | 4 min |
| 5 | A partner offers only SOAP. How do you integrate it safely? | 5 min |
| 6 | How do you secure REST for users, partners and internal services? | 4 min |
| 7 | Which status codes do you return for create, conflict, rate limit and unavailable? | 3 min |
| 8 | How do you handle errors consistently in Spring? | 2 min |

**Key.** 1: Q29 (key, request hash, unique constraint, replay, `409` and `422`). 2: Q28 (keyset, opaque cursor, capped limit, no default total). 3: Q26 (merge patch, `ETag` with `If-Match`, `412`). 4: Q27 (additive first, URI versions, sunset policy, contract tests). 5: Q44, Q37, Q39 (ACL, timeouts, breaker, recorded messages). 6: Q32 (TLS, OAuth2 with PKCE, client credentials or mTLS, object-level checks). 7: Q25. 8: Q30.

## Round 3 — Microservices, Strangler and CQRS (40 minutes)

| # | Question | Time |
|---|---|---|
| 1 | When are microservices wrong for a team? | 3 min |
| 2 | Plan a Strangler Fig migration of a banking monolith. | 6 min |
| 3 | Both systems need the same balance during migration. What do you do? | 5 min |
| 4 | Saga or two-phase commit? Choreography or orchestration? | 5 min |
| 5 | When does CQRS make sense and when is it over-engineering? | 4 min |
| 6 | The order is missing right after checkout. Why, and how do you fix it? | 5 min |
| 7 | Explain the outbox pattern and what guarantee it gives. | 5 min |
| 8 | How do you evolve event schemas in an event-sourced system? | 4 min |
| 9 | What is wrong with `@EventListener` for updating a read model? | 3 min |

**Key.** 1: Q45 (modular monolith, prerequisites, distributed monolith). 2: Q46 (gateway first, read paths first, canary, rollback, end date). 3: Q47 (single owner, CDC, shadow traffic, controlled flip, reconciliation). 4: Q52 (blocking and coupling of 2PC; compensation, idempotency, saga state). 5: Q56 and Q57. 6: Q61 (return state, version token, pending state, push). 7: Q69 (atomic write, CDC or polling relay, at-least-once, idempotent consumers). 8: Q65 (additive, upcasters, registry, replay corpus). 9: Q67 (runs before commit; use `AFTER_COMMIT`, then outbox).

## Round 4 — Messaging and resiliency (40 minutes)

| # | Question | Time |
|---|---|---|
| 1 | Explain Kafka partitions, consumer groups and what guarantees order. | 4 min |
| 2 | Does Kafka give exactly-once? Be precise. | 4 min |
| 3 | Events arrive out of order. Diagnose. | 4 min |
| 4 | A poison message blocks the consumer. What do you do? | 5 min |
| 5 | How do you make a consumer idempotent? | 4 min |
| 6 | Kafka or RabbitMQ for these three use cases? | 4 min |
| 7 | Explain circuit breaker, retry, bulkhead and timeout, and how they combine. | 6 min |
| 8 | The ledger is down. May we return success? | 4 min |
| 9 | Downstream is slow and our threads are exhausted. Fix it. | 5 min |

**Key.** 1: Q71 and Q73. 2: Q72 (Kafka-to-Kafka only; external effects need idempotency). 3: Q73 (keys, concurrent handlers, retry topics, version). 4: Q76 (`ErrorHandlingDeserializer`, backoff, dead letter topic, alert, replay). 5: Q77 (inbox table, unique key, same transaction as the update). 6: Q80. 7: Q87, Q88, Q89, Q90, Q93 (order: retry, breaker, rate limiter, time limiter, bulkhead). 8: Q92 (never fake success; `503` or durable `PENDING`). 9: Q89 (bulkhead, timeout, breaker, degrade the feature).

## Round 5 — Angular, CI/CD and design (45 minutes)

| # | Question | Time |
|---|---|---|
| 1 | What are signals, and how do they change a dashboard? | 4 min |
| 2 | How do you refresh a JWT in an interceptor without a storm? | 5 min |
| 3 | Where do tokens live in the browser, and why? | 3 min |
| 4 | Describe your CI/CD pipeline for a Spring Boot service. | 5 min |
| 5 | Blue-green, rolling or canary for a payment change? | 4 min |
| 6 | How do you change a database schema with zero downtime? | 5 min |
| 7 | Design a high-availability payment system for 10,000 TPS. | 10 min |
| 8 | Design a maker-checker flow for a high-value transfer. | 5 min |
| 9 | Tell me about a time you used one of these patterns in production. | 4 min |

**Key.** 1: Q97. 2: Q99. 3: Q99 and Q104 (BFF with `HttpOnly` cookie; avoid `localStorage`). 4: Q105. 5: Q108. 6: Q109 (expand and contract). 7: Q136 (estimate, layers, outbox, replicas, resilience, failure tests). 8: Q115 and Q116. 9: Q120 (supply your own story; do not invent).

## After each round

1. Mark each question **explain**, **trace** or **revisit**.
2. For every **revisit**, read the card, then write its 60-second answer from memory.
3. Retake the round two days later and compare scores.
4. Use the [production scenarios](14-Production-Scenarios.md) as follow-up drills: cover the Fix line and say the evidence you would gather first.
