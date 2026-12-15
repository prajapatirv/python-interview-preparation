# Vector Account — Senior Java Interview Preparation
## Master execution prompt for VS Code / Claude Code / GitHub Copilot

**Study this deck:** [Vector preparation and study routes](vector-java-interview/README.md) · [25 interview questions with answers](vector-java-interview/25-Rapid-Revision.md) · [Open Vector in the local Interview Coach](http://127.0.0.1:8100/#/java/topic/vector-java).

**How to use:** Open your Interview LAB repository in VS Code, add this Markdown file to the workspace, and ask your coding agent: “Read Vector_Java_Interview_Master_Prompt.md completely and execute it. Generate the actual questions, detailed answers, runnable examples and revision materials in the repository, not just a plan. Start with P0 and continue module by module.” Attach the Cybage resume and evaluation email if available. This file is the single instruction document; the generated learning material should be organized into separate files.

## 1. Role, objective and candidate context

Act as a senior Java solution architect, hands-on engineering lead, technical interviewer and interview coach with deep experience in enterprise Java, Spring, persistence, modernization, cloud deployment and production troubleshooting. Prepare me for the Cybage Vector account technical evaluation and potential client rounds. Target a senior hands-on engineer, not a junior candidate or a purely managerial role.

Candidate: Ravikumar Bhalsod, Senior System Analyst, Cybage Software. Use the following figures exactly as communicated in my December 15, 2026 evaluation email; do not infer individual technology durations from combined figures.

| Evaluation criterion | Submitted response |
|---|---|
| Total experience | 12 years 6 months |
| Cybage experience | 5 years 6 months |
| Spring, Spring Boot, Spring Security, JPA, Hibernate, Microservices | 4.5 years combined; 7/10 |
| CI/CD, AWS, Docker | 8+ years as collectively reported; 6/10 |
| Core Java, Singleton, Collections, Multithreading, Exception Handling | 11+ years; 8/10 |
| MySQL and JUnit | 11+ years as reported; 8/10 |
| SonarQube | Hands-on; 6/10; no SonarLint hands-on experience |
| Modernization | REST API rewriting in Spring Boot, Gradle and Java upgrades, security updates |
| AI tools | Extensive Claude usage in last project |

Resume additionally documents Oracle Certified Associate Java SE 8, 4+ years of technical leadership, Python/AWS automation, Quarkus, Dropwizard, Claude via Bedrock and Amazon Q. Recent work is not exclusively Spring; refresh implementation fluency without pretending every technology was used recently. Never invent personal achievements, versions, metrics, responsibilities or client architecture. Ask for missing details in a clearly marked verification section, but continue generating learning material.

### Account research boundary
The previous preparation discussion identified Vector Solutions (enterprise training, safety, compliance and operational readiness SaaS) as a possible client, and mentioned a public Cybage case study about Claude-powered RAG and Claude Code engineering. This identification and the specific opening are not independently verified in this document. If browsing is available, verify using official Cybage and Vector Solutions sources; record URLs and access dates. Otherwise mark these as unverified leads. Do not assume the actual project uses any particular Java version, architecture, database or cloud service. Use learning/compliance examples only as hypothetical exercises. Do not seek confidential customer information.

## 2. Execution contract — generate content, not a roadmap only

1. Inspect the current repository structure, existing question bank, conventions, build files and tests before making changes. Reuse existing relevant content; improve gaps instead of duplicating it. Do not delete unrelated files or overwrite user work. Do not push, deploy or change production systems without permission.
2. Create a dedicated `vector-java-interview/` directory (or integrate into an existing equivalent directory if appropriate). Record that decision in the README. Use Markdown for lessons and question banks, Mermaid for diagrams where useful, and real Java source/test files for labs.
3. Generate the high-priority P0 material first, then complete all modules below. Write actual questions AND answers. Do not leave TODOs, empty files, placeholder answers or merely a table of contents. Split large modules into parts if necessary. Each part must be useful independently.
4. Keep a manifest with unique question IDs, module, priority, difficulty, type, status and file link. Update after each batch. Resume from the manifest if context or execution limits interrupt work. Never claim unfinished modules are complete.
5. Validate technical claims against version-specific official Java, Spring, Hibernate, MySQL, Gradle, Maven, AWS, Docker, JUnit, Mockito, SonarSource and Anthropic documentation when available. Include source links in each module. If offline, flag version-sensitive claims for verification. Use Java 8/11/17/21 as primary enterprise versions; cover later supported releases only with verified compatibility. Distinguish historical behavior from current behavior.
6. Prefer an executable Java 21 practice baseline with a compatible Spring Boot release and Gradle wrapper; verify compatibility rather than guessing versions. For legacy examples use isolated Java 8/Boot 2 or Spring MVC modules, not mixed dependencies. Run available builds and tests; record exact commands and results. Never claim execution if not performed. Avoid paid cloud resources and real credentials.
7. Deliver a 24-hour crash course, 3-day and 7-day plans, top 100 questions, top 25 rapid revision questions, complete detailed bank, coding challenges, debugging scenarios, project-based answers, modernization labs, mock interview rubrics and a readiness tracker. Start actual content generation in the first execution, not just planning.

## 3. Technology-wise syllabus and minimum question counts

The counts below are distinct primary questions; follow-ups and separate coding exercises are additional. Total target is **600 primary questions** (sum of the table). Every topic must have conceptual, practical and senior-level follow-up coverage as applicable.

| ID | Module | Minimum | Study weight |
|---|---|---:|---|
| 01 | Core Java and OOP | 35 | P0 |
| 02 | Singleton and design patterns | 20 | P0 |
| 03 | Collections | 30 | P0 |
| 04 | Multithreading and concurrency | 35 | P0 |
| 05 | Exception handling | 15 | P0 |
| 06 | Modern Java | 30 | P0 |
| 07 | JVM and performance | 20 | P1 |
| 08 | Spring Core | 35 | P0 |
| 09 | Spring MVC | 35 | P0 |
| 10 | Spring Boot | 60 | P0 |
| 11 | Spring Security | 30 | P0 |
| 12 | JPA and Hibernate | 40 | P0 |
| 13 | Microservices and REST | 35 | P0 |
| 14 | MySQL and SQL | 35 | P0 |
| 15 | JUnit and Mockito | 25 | P0/P1 |
| 16 | Technology migration, Gradle, Maven | 35 | P0 |
| 17 | AWS, Docker, CI/CD | 30 | P1 |
| 18 | SonarQube and code quality | 15 | P1 |
| 19 | Claude and AI engineering | 20 | P1 |
| 20 | Resume and project questions | 20 | P0 |

### 01 — Core Java and OOP
OOP, abstraction, encapsulation, inheritance, polymorphism, abstract classes/interfaces, overloading/overriding, compile/runtime dispatch, access modifiers, static/final/finally/finalize (deprecated), pass-by-value, object lifecycle, String pool/immutability, StringBuilder/StringBuffer, wrappers/autoboxing, equals/hashCode contract, immutable classes, defensive copies, cloning, shallow/deep copy, generics/wildcards/type erasure, reflection/annotations, serialization risks, Comparable/Comparator, composition, SOLID and clean code. Include output prediction, tricky code and implementation.

### 02 — Singleton and design patterns
Eager/lazy, synchronized, double-checked locking and volatile, Bill Pugh holder, enum, reflection/serialization/classloader boundaries, Spring singleton scope versus GoF Singleton; Factory, Abstract Factory, Builder, Strategy, Adapter, Facade, Observer, Template Method, Proxy, Decorator, Repository, Dependency Injection. Explain intent, implementation, trade-offs and Spring use. Include thread-safe implementations and tests.

### 03 — Collections
Hierarchy, ArrayList/LinkedList/Vector, HashMap internals (Java 8+ collisions, tree bins, thresholds, resizing, load factor), mutable keys, HashMap/Hashtable/ConcurrentHashMap, LinkedHashMap/TreeMap, sets, queues/deques/priority queues, BlockingQueue, CopyOnWriteArrayList, fail-fast/weakly consistent/snapshot iterators, ConcurrentModificationException, immutable versus unmodifiable collections, complexity and selection trade-offs. Include 25 tricky coding/scenario questions within this bank.

### 04 — Multithreading and concurrency
Thread lifecycle, Runnable/Callable, start/run, monitors and locks, synchronization, volatile visibility versus atomicity, Java Memory Model, happens-before, CAS/atomics, race conditions, deadlock/livelock/starvation, ReentrantLock, ReadWriteLock, Semaphore, CountDownLatch, CyclicBarrier, ExecutorService/ThreadPoolExecutor, queue/rejection policies and sizing, Future/CompletableFuture, ForkJoinPool, producer-consumer, ThreadLocal leaks, concurrent collections, parallel streams, virtual threads in Java 21, Spring singleton thread safety, @Async and context propagation. Include deterministic tests and production diagnostics.

### 05 — Exception handling
Checked/unchecked, Error/Exception, throw/throws, try/catch/finally, try-with-resources, suppressed exceptions, custom exceptions, propagation, lambdas/streams, async errors, ControllerAdvice/ExceptionHandler, REST error contracts, sensitive error details, transaction rollback rules and exception translation.

### 06 — Java 8/11/17/21 and modern Java
Lambdas, functional interfaces, method references, default/static interface methods, Streams, lazy evaluation, map/flatMap, reduce/collect, Optional, collectors/grouping/partitioning, Date/Time, CompletableFuture, modules, var, HTTP client, records, sealed classes, switch expressions, text blocks, pattern matching, virtual threads, migration implications. Include employee/department/course/order/transaction exercises and version labels.

### 07 — JVM and performance
JDK/JRE/JVM, classloading/delegation, heap/stack/metaspace, Java Memory Model vs memory areas, GC basics/G1/ZGC, references, StackOverflowError/OOM, memory leaks, JVM flags, heap/thread dumps, JFR, jcmd, VisualVM/JConsole, CPU profiling, GC pauses and troubleshooting decision trees.

### 08 — Spring Core
IoC/DI, constructor/setter/field injection, BeanFactory/ApplicationContext, bean definitions and lifecycle, scopes/thread safety, stereotypes, configuration/@Bean, @Autowired/@Qualifier/@Primary, scanning, circular dependencies, lazy beans, BeanPostProcessor/BeanFactoryPostProcessor, events, profiles, properties/SpEL, AOP join points/pointcuts/advice, JDK/class-based proxies, self-invocation, transaction proxies and lifecycle. Draw container startup and proxy creation flows.

### 09 — Spring MVC
Front Controller, DispatcherServlet, HandlerMapping/HandlerAdapter, controllers, ModelAndView/ViewResolver, request mapping, path/query/body/model binding, ResponseEntity, converters/Jackson, validation, filters/interceptors/AOP, exception resolvers, content negotiation, CORS, uploads/downloads, sessions, async requests, MVC vs WebFlux, servlet lifecycle, migration from traditional MVC to Boot. Draw complete request and response sequence including security filters, controller, service, repository and database. Include failure points.

### 10 — Spring Boot (60+ questions, deepest module)
Spring vs MVC vs Boot, SpringApplication.run, @SpringBootApplication, auto-configuration discovery/conditions, starters/BOM, embedded server, configuration precedence, profiles, @Value/@ConfigurationProperties, custom starters, conditional beans, runners, REST architecture/DTOs, validation/pagination/errors, logging, Actuator, health/readiness/liveness, Micrometer, HikariCP, caching/Redis, scheduling, async, transactions, RestTemplate/RestClient/WebClient with version context, Resilience4j, OpenAPI, graceful shutdown, testing, JAR/WAR, startup diagnosis, performance and security hardening. Compare Boot 2/3/4 only with verified requirements and migration guidance. Include code, diagnostics and auto-configuration report examples.

### 11 — Spring Security
Authentication/authorization, SecurityFilterChain, DelegatingFilterProxy/FilterChainProxy, SecurityContextHolder, AuthenticationManager/Provider, UserDetailsService, BCrypt, sessions vs stateless, JWT validation, access/refresh tokens, OAuth2/OIDC, RBAC/@PreAuthorize, CSRF/CORS, SQL injection/XSS/broken access control, OWASP API risks, service authentication, migration from WebSecurityConfigurerAdapter, secrets/key rotation and dependency security. Implement a secure resource-server example with JWT validation, role-based authorization and tests; do not invent production token issuance or hardcode credentials.

### 12 — JPA/Hibernate
JDBC/ORM/JPA/Hibernate/Spring Data, persistence context, EntityManager/Session/SessionFactory, entity states, relationship ownership/mappedBy, cascades/orphanRemoval, fetch strategies, LazyInitializationException/N+1, fetch joins/entity graphs, L1/L2/query caches, JPQL/native/Criteria/Specifications, repository hierarchy, save/saveAndFlush/persist/merge, dirty checking/flush, optimistic/pessimistic locking/@Version, propagation/isolation/rollback, pagination, batching, auditing, projections, pooling, Flyway/Liquibase, SQL generation and performance diagnosis. Include transaction boundary traps and safe pagination strategies.

### 13 — Microservices/REST
Monolith/modular monolith/microservices, decomposition and bounded contexts, gateway/discovery/config, sync/async, REST verbs/status codes/idempotency/versioning, pagination/filtering, timeouts/retries/jitter, circuit breaker/bulkhead/rate limiting, Saga/outbox, Kafka/RabbitMQ, at-least-once delivery/deduplication/DLQ, tracing/correlation/logging, API contracts, backward compatibility, eventual consistency, scaling, database per service, Spring Cloud concepts. Explain when not to use microservices. Include reliability and system design trade-offs.

### 14 — MySQL/SQL
Joins, subqueries, correlated queries, CTE/window functions, grouping/HAVING, normalization, constraints, B-tree/composite/covering indexes and leftmost prefix, EXPLAIN, ACID, isolation, MVCC, locks/deadlocks, pooling, offset/keyset pagination, stored procedures/triggers, replication, schema migrations, injection prevention. Include 25 practical SQL exercises and 10 troubleshooting scenarios, with sample tables/data and expected results. Use MySQL-specific semantics, not generic assumptions.

### 15 — JUnit/Mockito
JUnit 4 vs 5, lifecycle/assertions/parameterized tests/exceptions, Mock/Spy/InjectMocks, stubbing/verification/ArgumentCaptor/matchers, unit/integration/E2E, TDD, SpringBootTest/WebMvcTest/DataJpaTest, MockMvc, TestRestTemplate or compatible alternatives, Testcontainers, WireMock, testing security/transactions/errors, JaCoCo coverage, legacy characterization and regression tests. Include executable controller/service/repository tests.

### 16 — Technology modernization (explicit interview requirement)
Java 8→11→17→21: deprecated/removed APIs, dependency compatibility, reflection, JVM flags, benchmarks. Spring MVC→Boot, Boot 2→3 and later, javax→jakarta, Hibernate and Security upgrades, legacy REST API rewriting, XML→Java config. Gradle wrapper/lifecycle/configurations/plugins/toolchains/dependency locking/conflict resolution; Maven lifecycle/BOM and comparison. CVE analysis, security patches, key rotation. Migration inventory, compatibility matrix, POC, incremental migration/Strangler Fig, API contract/regression tests, backward-compatible database changes, feature flags, canary/blue-green rollout, monitoring, rollback and performance validation. Prepare STAR stories grounded in actual experience, especially Java/Gradle upgrades and REST rewriting; mark unknown versions/results for confirmation.

### 17 — AWS/Docker/CI-CD
EC2/S3/Lambda/API Gateway/ECS/Fargate/RDS/IAM/VPC/load balancing/CloudWatch/SQS/SNS/Secrets Manager/Auto Scaling/Bedrock; containers vs VMs, Dockerfile/layers/cache/multi-stage builds/Compose/network/volumes/env/resources/non-root/health checks, Java container troubleshooting; CI vs delivery/deployment, Jenkins/GitHub Actions, Git PRs, build/test/quality gates/artifacts/images/deployments/rollback/secrets/security scanning. Include a local CI pipeline and hypothetical AWS deployment diagram without actually provisioning resources.

### 18 — SonarQube
Architecture, quality gates/profiles, reliability/maintainability/security issues, hotspots, debt, duplication, cyclomatic/cognitive complexity, JaCoCo coverage, Jenkins/Gradle integration, gate failure investigation, false positives, refactoring and SonarLint (SonarQube for IDE) comparison. Do not claim SonarLint hands-on experience.

### 19 — Claude/AI engineering
Claude Code repository understanding, code generation/review/debugging, Java/Spring/Gradle migrations, tests, context/prompt engineering, CLAUDE.md, MCP, Bedrock, RAG concepts, validation, hallucinations, approved enterprise tools, source/secret protection, human review and measurable outcomes. Explain how to validate generated code with tests, static analysis, security scans, review and small reversible changes. Include practical scenarios and limitations; do not claim unsupported productivity metrics.

### 20 — Resume and project-based interview questions
Use the attached resume as primary evidence. Prepare a 60-second introduction, 2-minute career overview, project architecture, role, technical decisions, challenges, troubleshooting, leadership, trade-offs, and follow-up questions for each project. Cover:
- SambaSafety Data Acquisition: Java/Quarkus/Picocli parsers, Python automation, AWS MWAA/Airflow, S3/Lambda/SES, ETL, large files, monitoring, Kafka downstream workflows and Claude-assisted engineering.
- Cvent Conference Struts Migration: Java/Dropwizard, Maven-related upgrades, Elasticsearch→OpenSearch, logging, API key rotation, RabbitMQ, Oracle/PostgreSQL, code review and leadership.
- CentralBOS ERP: Spring Boot 2.0, Java, PostgreSQL, inventory/warehouse/manufacturing, iDempiere/OSGi.
- FEC file submission: Spring Batch/MVC, Hibernate, Oracle, REST integration, TDD.
- Theater DNA: Spring MVC, Hibernate, MySQL, billing and reporting.
- E-Commerce/eFax: Groovy/Grails, REST, MySQL/Oracle, framework upgrade (eFax Grails 2.2.3→2.4.4), unit/integration tests.
- AI Hackathon: Ops Master Agent, TypeScript, Bedrock/Claude, Terraform, ECS Fargate, RDS, approval gates and audit trail.
- Explain readiness to return to hands-on Spring development after recent Python/AWS/AI work. Prepare a truthful response about technical leadership versus individual contribution.
- For each story use Situation, Task, Action, Result; do not fabricate results. Distinguish my documented experience from hypothetical implementation advice. Ask me to confirm the specifics of REST API rewriting, Java/Gradle upgrade versions, Spring Security work and production outcomes.

## 4. Mandatory answer-quality standard

Every primary question should have a unique ID (e.g., BOOT-001), title, P0/P1/P2 priority, fundamental/intermediate/advanced/architect difficulty, and conceptual/coding/scenario/debugging/project type. Use this structure for each major concept:

1. **Interview question** — realistic wording, including common variations.
2. **Why interviewer asks** — what competency is assessed.
3. **Interview-ready answer (30–60 seconds)** — natural spoken English, direct and confident, without unsupported personal claims.
4. **What** — definition and purpose in simple language.
5. **Why** — problem solved and motivation.
6. **How** — internal mechanism step by step; important classes, methods and lifecycle details.
7. **When to use / when not to use** — trade-offs and alternatives.
8. **Practical example** — real-world hypothetical example and executable code when appropriate. Include imports, dependencies and version assumptions. Do not force code for non-coding questions.
9. **Internal flow** — Mermaid or text sequence diagram where helpful; ensure diagrams match the implementation.
10. **Common mistakes** — misconceptions, pitfalls, edge cases.
11. **Production considerations** — security, performance, reliability, observability, scalability and maintenance as applicable.
12. **Cross-questions and answers** — 3–5 increasingly challenging follow-ups, with answers.
13. **Version differences** — clearly label relevant behavior and compatibility.
14. **Quick revision** — three memorable points.
15. **References** — official documentation links for technical verification.

For simpler questions use a concise version of this format without unnecessary repetition. For comparisons include a table and selection criteria. For debugging use symptoms → hypotheses → evidence/tools → fix → validation → prevention. For coding include problem statement, constraints, sample input/output, brute force and optimized solution where applicable, dry run, complexity, edge cases, tests and runnable implementation. Explain every nontrivial code section. Never equate familiarity with production experience.

Example standard: For “Why does @Transactional fail on self-invocation?”, describe proxy interception, show a minimal incorrect example and corrected service-boundary example, explain default rollback rules and proxy mode limitations, include a transaction integration test and ask follow-ups about propagation and checked exceptions. Do not stop at a definition.

## 5. Hands-on coding and system design

Create at least 50 standalone Java exercises with solutions and tests. Include strings (frequency, duplicates, first non-repeated character, palindrome, anagram), arrays, searching/sorting, maps and custom keys, comparators, employee salary ranking, grouping by department, stream transformations, nested objects, optional, immutable classes, singleton, producer/consumer, deadlock diagnosis, CompletableFuture, thread-safe counters, exception handling, REST API design, JPA associations, SQL optimization and JUnit/Mockito. Keep problems and solutions separately linked so I can practice without seeing answers immediately. Use realistic constraints and avoid flaky timing-dependent tests.

Create at least 30 standalone production scenarios with complete solutions, covering Spring startup/circular dependency, transaction rollback and self-invocation, @Async, slow APIs, N+1, pool exhaustion, concurrent writes, high CPU/memory/GC, thread starvation/deadlocks, JWT 401/403, CORS, duplicate messages, downstream timeout, database deadlocks, broken API contracts, Gradle conflicts, Boot security migration, SonarQube quality failures, Docker crashes, AWS health checks, zero-downtime migration, AI regression, cache inconsistency, serialization failure, tenant data leakage and failed schema migration. Include evidence and verification, not just guesses.

### Hypothetical Vector-inspired practice application

Build **Enterprise Learning and Compliance Management System** as a local, runnable modular monolith. Clearly label it fictional, not actual Vector architecture. Implement users, organizations, employees, courses, assignments/enrollments, progress, assessments, certificates, deadlines, notifications, reporting and audit history. Use verified compatible Java 17/21, Spring Boot, MVC, Security, Data JPA, Hibernate, MySQL, Gradle, JUnit, Mockito, Testcontainers, Docker and CI. Provide schema/migrations, ERD, package structure, architecture diagram, API contracts, request examples, README, sample data and tests. Prioritize tenant isolation, preventing duplicate enrollments, concurrent completion, idempotent notifications, reliable certificates, efficient reports, transaction boundaries, structured errors, secrets, and backward-compatible APIs. Demonstrate monitoring, pagination and security tests. Explain possible service decomposition only after the modular monolith works. No real client data.

### Modernization lab

Create a separate small legacy Java 8 Spring MVC or Boot 2 sample with a REST endpoint and database interaction, using isolated compatible builds. Characterize existing behavior with tests. Demonstrate a migration to Java 17/21 and compatible Boot, including Gradle wrapper/toolchain, dependency inventory, javax→jakarta when needed, security config, API contract preservation, database migration, performance checks and rollback plan. Record before/after code and commands. Avoid an insecure public deployment of the legacy app. Explain incremental versus big-bang migration trade-offs.

## 6. Preparation schedules and high-priority questions

Generate a 24-hour crash course, 3-day intensive schedule and 7-day detailed plan. Do not interpret 24 hours as continuous study; include breaks and sleep. Suggested allocation: Core Java/modern Java/concurrency 25%, Spring Boot 20%, Spring Core/MVC/Security 15%, JPA/Hibernate/MySQL 10%, microservices 10%, modernization 7%, JUnit/SonarQube 5%, AWS/Docker/CI-CD 5%, AI 3%. This is a proposed allocation, not an official scoring pattern.

Three-day baseline: Day 1 Core Java, singleton, collections, concurrency, streams and JVM; Day 2 Spring Core, MVC, Boot, security, JPA, REST implementation; Day 3 migration, SQL/testing, microservices, AWS/Docker/CI, SonarQube, project stories and mock interview. Adjust to time available.

Top 25 mandatory questions (generate answers first and cross-link to full modules):
1. HashMap internals in Java 8+.
2. Thread-safe Singleton and volatile.
3. equals/hashCode contract.
4. ConcurrentHashMap internals.
5. synchronized vs volatile vs atomics vs ReentrantLock.
6. ExecutorService and thread pool sizing.
7. Checked/unchecked exception handling.
8. Stream map/flatMap/reduce/collect.
9. Spring IoC, DI and bean lifecycle.
10. Spring MVC DispatcherServlet request lifecycle.
11. SpringApplication.run startup flow.
12. Spring Boot auto-configuration.
13. @SpringBootApplication component annotations.
14. @Transactional internals and failure cases.
15. Servlet filters vs interceptors vs AOP.
16. Spring Security filter chain and JWT.
17. JPA entity lifecycle and persistence context.
18. N+1 query detection and resolution.
19. Hibernate L1/L2 caches.
20. Microservice failure handling and idempotency.
21. MySQL indexes and slow-query optimization.
22. Spring Boot API testing with JUnit/Mockito.
23. Java 8/Boot 2 to Java 17/Boot 3 migration.
24. Gradle upgrades and safe REST API rewriting.
25. Claude in application engineering and modernization.

Expand this into a top 100 with actual answers and P0 references, not just headings. Include concise last-minute cheat sheets for annotations, Java collections complexity, Spring lifecycle, transaction propagation, security flow, SQL and migration commands. Include architecture diagrams of JVM, HashMap, concurrency, Spring container, Spring Boot startup, MVC request, security filters, persistence/transactions, microservices and CI/CD.

## 7. Mock interviews and readiness tracking

Create six rounds: (1) Core Java/coding, (2) Spring ecosystem, (3) microservices/MySQL/testing, (4) migration/DevOps, (5) resume/AI/leadership, (6) realistic 60-minute combined technical evaluation. Each round should contain interviewer prompts, suggested follow-ups, scoring rubric, expected answer and pitfalls in a separate answer key. In interactive practice ask one question at a time, wait for my response, cross-question, then score and explain improvements. Score technical correctness, depth, practical judgment, clarity and coding separately. Provide evidence-based readiness rating and areas for improvement; do not guarantee selection.

Support commands: CRASH COURSE, LEARN <topic>, DEEP DIVE <topic>, QUESTION BANK <module>, CODING, DEBUG, MOCK INTERVIEW, CROSS QUESTION, REVISION, FLASHCARDS, RESUME REVIEW, MIGRATION LAB, FINAL EVALUATION. Maintain a tracker with question IDs, confidence, last attempt, score, errors and next revision. Begin with 10 diagnostic questions, but do not block file generation waiting for answers.

## 8. Repository structure and deliverables

```text
vector-java-interview/
  README.md
  00-Preparation-Roadmap.md
  01-Core-Java.md
  02-Design-Patterns.md
  03-Collections.md
  04-Multithreading.md
  05-Exception-Handling.md
  06-Modern-Java.md
  07-JVM-Performance.md
  08-Spring-Core.md
  09-Spring-MVC.md
  10-Spring-Boot.md
  11-Spring-Security.md
  12-JPA-Hibernate.md
  13-Microservices-REST.md
  14-MySQL-SQL.md
  15-JUnit-Mockito.md
  16-Technology-Migration.md
  17-AWS-Docker-CICD.md
  18-SonarQube.md
  19-Claude-AI-Engineering.md
  20-Resume-Based-Questions.md
  21-Java-Coding-Challenges/
  22-Production-Scenarios/
  23-Hands-On-Project/
  23b-Modernization-Lab/
  24-Mock-Interviews/
  25-Top-100-Questions.md
  26-Last-Minute-Revision.md
  27-Interview-Readiness-Tracker.md
  28-Flashcards.md
  29-Account-Research.md
  manifest.json
  VALIDATION.md
```

Split files into numbered parts when needed and link them from README. Use the repository's existing conventions if they conflict with this suggested tree. Do not store personal contact details or company confidential material in a public repository. Keep candidate-specific notes local or gitignored if the repository is public.

## 9. Completion and acceptance checks

- Verify actual distinct question counts against the 600-question target and each module minimum. Cross-questions and linked copies in Top 100 do not count twice.
- Verify 50 coding exercises and 30 standalone troubleshooting scenarios, with answers; additional SQL exercises may overlap them if explicitly indexed.
- Verify that P0 questions have both spoken answers and detailed explanations, and that code examples are version-labelled.
- Check all relative links, unique IDs, formatting, diagrams, source references and build/test results. Record missing verification honestly.
- Validate security examples (no secrets, no disabled production authentication, tenant authorization tests), correctness of transaction semantics, and reproducible local setup.
- Record file list, completed versus pending counts, exact test results, assumptions, blockers and recommended next study action in VALIDATION.md and manifest.json.

## 10. Start execution now

First inspect the repository. Then generate README, roadmap, manifest, top 25 answers and the first P0 module batch. Prioritize Core Java (Singleton, Collections, concurrency, exceptions) and Spring Boot/MVC before secondary topics. Continue generating remaining modules in manageable batches while maintaining the manifest. If tool or context limits prevent completion in one session, save all completed work and a precise resume instruction; do not claim completion or promise background execution. The expected output is a usable interview preparation repository containing actual learning content, not another prompt or planning document alone.
