# Java/J2EE, CQRS and microservices interview deck

[Open the Coach topic](http://127.0.0.1:8100/#/java/topic/j2ee-cqrs-microservices) · [All 144 questions](INDEX.md) · [PDF coverage map](PDF-COVERAGE.md) · [Mock interviews](15-Mock-Interviews.md) · [Production scenarios](14-Production-Scenarios.md) · [Sixty-second answers](REVISION.md) · [Source PDF](../Java_Senior_Interview_Prep_GlobalPAYPlus.pdf)

This deck targets the requirement below. Each answer is written as a spoken interview answer with the same shape: the **context** (what problem you were solving), **what we use**, **how it works** and **why it is worth going deeper**, then trade-offs, a practical check, answered follow-ups and a 60-second version.

> Primary skill Java/J2EE. Subskills: CQRS, J2EE, REST API, SOAP API, Spring Boot. Java/J2EE 17/21, Spring Boot, REST/SOAP, microservices, Angular 20.3, CI/CD, and CQRS, Strangler, RESTful and message-driven (Kafka, RabbitMQ) microservice design with resiliency.

**Honest status:** 144 cards with full answers across 13 modules, 12 production scenarios, 5 mock rounds with a key and a runnable exercise file. All 126 numbered items of the source PDF are mapped to a card. This is a study deck, not a record of any employer's system. Banking examples are hypothetical teaching cases. Personal-experience answers (Module 11, Q120) are scaffolds you must fill from your own history.

## Where to start

| If you have | Do this |
|---|---|
| 30 minutes | Read [REVISION.md](REVISION.md) for modules 05, 06 and 08, then answer five cards aloud. |
| One evening | Follow the **requirement map** below: one card per requirement line, then the 60-second answers. |
| Three days | Day 1 Modules 01-03 (language, Boot, REST). Day 2 Modules 05-08 (microservices, CQRS, messaging, resiliency). Day 3 Modules 04, 09-11 and a timed mock on the cards you could not answer. |
| One week | One module per day, two timed mocks at the end, then repeat the cards you marked **revisit**. |

## Requirement map

| Requirement line | Modules | Start with |
|---|---|---|
| Java/J2EE 17/21 | [01](01-Java-17-21-and-Jakarta-EE.md) | Q1, Q2, Q6, Q9, Q10 |
| Spring Boot | [02](02-Spring-Boot-3.md) | Q13, Q14, Q15, Q17, Q20 |
| REST API | [03](03-REST-API.md) | Q24, Q25, Q27, Q28, Q29 |
| SOAP API | [04](04-SOAP-API.md) | Q37, Q38, Q39, Q42, Q44 |
| Microservices, Strangler | [05](05-Microservices-and-Strangler-Fig.md) | Q45, Q46, Q47, Q48, Q52 |
| CQRS | [06](06-CQRS-and-Event-Sourcing.md) | Q56, Q57, Q61, Q67, Q69 |
| Message driven: Kafka, RabbitMQ | [07](07-Messaging-Kafka-and-RabbitMQ.md) | Q71, Q72, Q73, Q76, Q77, Q80 |
| Resiliency | [08](08-Resiliency-and-Fault-Tolerance.md) | Q87, Q88, Q89, Q92, Q93 |
| Angular 20.3 | [09](09-Angular-20.md) | Q97, Q98, Q99, Q100, Q104 |
| CI/CD pipeline | [10](10-CI-CD-and-Deployment.md) | Q105, Q106, Q108, Q109, Q110 |
| Banking domain (from the PDF) | [11](11-Banking-and-Payments-Scenarios.md) | Q113, Q115, Q116, Q117, Q120 |

## How the topics connect

```text
Strangler Fig (05)  ->  routes slices from the monolith to new services (REST 03, SOAP adapters 04)
        |                       |
        v                       v
CQRS + events (06)  ->  outbox -> Kafka / RabbitMQ (07)  ->  idempotent consumers, DLT, lag
        |                       |
        v                       v
Resiliency (08): timeouts, retry+jitter, breaker, bulkhead, honest fallbacks
        |
        v
Spring Boot (02) on Java 17/21 (01), shipped by CI/CD (10), fronted by Angular (09)
```

Five questions tie the whole stack together. Practise them as one story: **Q46** (Strangler), **Q47** (shared data in migration), **Q69** (outbox), **Q77** (idempotent consumer) and **Q96** (resilient payment service).

## Modules

| # | Module | Cards | Notes |
|---|---|---:|---|
| 01 | [Java 17/21 and J2EE to Jakarta EE](01-Java-17-21-and-Jakarta-EE.md) | 12 | Virtual threads, pinning, records, sealed types, GC, `BigDecimal`, `javax` to `jakarta`, migration |
| 02 | [Spring Boot 3](02-Spring-Boot-3.md) | 11 | Auto-configuration, transactions, security, Actuator, JPA, config, AOP, testing, Batch, WebFlux, shutdown |
| 03 | [REST API](03-REST-API.md) | 13 | Constraints, methods, versioning, pagination, idempotency, errors, caching, security, rate limiting, OpenAPI, clients |
| 04 | [SOAP API](04-SOAP-API.md) | 8 | WSDL, contract-first, JAX-WS, JAXB, WS-Security, faults, legacy integration |
| 05 | [Microservices and Strangler Fig](05-Microservices-and-Strangler-Fig.md) | 11 | Boundaries, migration, ACL, data ownership, gateway, discovery, sagas, 12-factor, mesh, tracing |
| 06 | [CQRS and Event Sourcing](06-CQRS-and-Event-Sourcing.md) | 15 | Spring-only CQRS, Axon, aggregates, projections, snapshots, schema evolution, outbox |
| 07 | [Kafka and RabbitMQ](07-Messaging-Kafka-and-RabbitMQ.md) | 16 | Architecture, delivery, ordering, rebalance, lag, DLT, idempotency, registry, exchanges, reliability |
| 08 | [Resiliency](08-Resiliency-and-Fault-Tolerance.md) | 10 | Breaker, retry, bulkhead, timeouts, shedding, fallbacks, stampede, chaos |
| 09 | [Angular 20](09-Angular-20.md) | 8 | Signals, standalone, interceptors, OnPush, lazy loading, forms, real time, RBAC |
| 10 | [CI/CD and deployment](10-CI-CD-and-Deployment.md) | 8 | Pipeline, Docker, Kubernetes, rollout strategies, migrations, GitOps, secrets, Jenkins vs Actions |
| 11 | [Banking and payments](11-Banking-and-Payments-Scenarios.md) | 8 | PCI DSS, ISO 20022, maker-checker, ledger, reconciliation, FX, fraud and AML, your own story |
| 12 | [Core Java for senior interviews](12-Core-Java-for-Senior-Interviews.md) | 15 | PDF chapter 1 leftovers: executors, strings, exceptions, Optional, text blocks, streams, Fork/Join, var, SOLID, locks, CompletableFuture, annotations, references, class loaders, JPMS |
| 13 | [System design and remaining PDF items](13-System-Design-and-Remaining-PDF-Items.md) | 9 | HA payments, fraud, SWIFT, settlement, observability, Kafka ordering, Angular dashboard, secure HttpClient, profiles |

Question levels: 39 mid, 80 senior, 25 architect. Each card carries a `qid:` (`jcq-NNN`), `tags:` and an `objective:` so the Coach can filter, score and rehearse it.

## Corrections to the source PDF

The PDF is a useful checklist, but several statements should not be repeated in an interview. These are the ones found while reading it; every card above uses the corrected version.

| PDF statement | Correction | Card |
|---|---|---|
| Java 21 structured concurrency is stable (chapter 1, Q1) | Structured concurrency and `ScopedValue` are **preview** in Java 21; `StructuredTaskScope` needs `--enable-preview` | Q4 |
| Java 17 sets `--illegal-access=deny` by default (chapter 1, Q14) | `deny` became the default in Java 16; Java 17 **removed** the flag, so `--add-opens` is the only bridge | Q10 |
| `SERIALIZABLE` isolation for "balance check plus debit" (chapter 2, Q4) | A conditional update, row lock or optimistic `@Version` is usually the better, cheaper answer; `SERIALIZABLE` everywhere hurts throughput | Q14 |
| Kafka exactly-once "ensures PaymentDebited is published exactly once" (chapter 5, Q2) | Exactly-once covers Kafka-to-Kafka. Database writes, emails and external calls remain at-least-once and need idempotency | Q72 |
| Angular standalone components "default in Angular 17+" (chapter 7, Q2) | Standalone became the **default in Angular 19**; stable in 15. `effect` and zoneless status also differ by version | Q98 |
| `ZGC (Java 17+, pauseless)` (chapter 1, Q10) | ZGC is production-ready from Java 15 with sub-millisecond pauses, not literally pauseless; **generational** ZGC arrived in Java 21 | Q7 |
| `StringBuffer ... prefer StringBuilder + ThreadLocal` (chapter 1, Q8) | Share a `StringBuilder` per thread or use local variables; avoid sharing mutable builders across threads | Q122 |

Where a claim is version-sensitive, the card names the version and links the official documentation.

## What this deck adds beyond the PDF and the three web guides

- A **SOAP module** that matches the requirement (the PDF has one SOAP question).
- **Strangler Fig migration data handling** (Q47), the scenario the requirement names.
- **Spring-only CQRS** (Q57), read-replica routing (Q68), and the `@EventListener` pitfall (Q67), taken from your worked examples.
- **RabbitMQ reliability and request-reply** (Q81, Q82).
- **Resilience4j decorator order** (Q93) and fallback rules for money-moving writes (Q92).
- Production checks on every card: a practical check you can run, not only a definition.

The three GeeksforGeeks pages you linked are cited as the style target for the **topic coverage** (Java, Spring Boot and Web API question sets). Their wording is not copied; answers are original.

## Rules this deck follows

- Hypothetical scenarios are labelled as hypothetical. Nothing describes a real client's architecture.
- Your own experience is never invented. Q120 and every "CONFIRM" prompt must be filled from your tickets and commits.
- Version-sensitive facts carry their version. Check the linked documentation before quoting a number.
- Code appears only as short fragments, matching the spoken-answer style of the other decks.

## Maintaining the deck

```text
py build_index.py      # checks every card, rebuilds INDEX.md and REVISION.md
```

Add a question by appending a `### Qnn [level] title` card (next free number) with a unique `qid: jcq-nnn` to the right module, then run the script. It fails on duplicate ids, missing sections, unbalanced code fences and references to cards that do not exist. The Coach reads the same Markdown through [`skills/java/20_j2ee_cqrs_microservices.md`](../../../interview-coach/skills/java/20_j2ee_cqrs_microservices.md), so no code change is needed.

## Practice material

| What | File | How to use it |
|---|---|---|
| Five timed mock rounds with an answer key | [15-Mock-Interviews.md](15-Mock-Interviews.md) | Answer aloud, score yourself on context, mechanism, trade-off and evidence |
| 12 production incidents | [14-Production-Scenarios.md](14-Production-Scenarios.md) | Cover the Fix line, state the evidence you would gather first |
| 8 runnable exercises | [coding/EnterprisePatterns.java](coding/EnterprisePatterns.java) | `java coding/EnterprisePatterns.java` (JDK 21+). Idempotency, outbox, circuit breaker, retry with jitter, keyset paging, ledger, saga, sealed events; every check asserts and the file exits 0 |
| Every PDF item mapped to a card | [PDF-COVERAGE.md](PDF-COVERAGE.md) | Proof nothing in the source PDF is left out |
| One-line answers for the night before | [REVISION.md](REVISION.md) | Read the question, answer aloud, then compare |
