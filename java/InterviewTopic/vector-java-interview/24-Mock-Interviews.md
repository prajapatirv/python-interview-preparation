# Mock interviews

Six rounds. **Do not open the [answer key](24-Mock-Answer-Key.md) until you have answered.** In a live practice ask one prompt at a time, answer aloud for the stated time, then take the follow-up. Score each of the five dimensions from 0 to 4 after each prompt (descriptions below), record it in the [tracker](27-Interview-Readiness-Tracker.md) and repeat missed prompts after a day.

## Scoring rubric (per prompt)

| Dimension | 0 | 2 | 4 |
|---|---|---|---|
| Technical correctness | wrong or no answer | correct core, one error | correct, precise, version-aware |
| Depth | definition only | mechanism explained | mechanism, failure case, verification step |
| Practical judgement | none | one trade-off | trade-offs, alternatives and when not to use |
| Clarity | rambling | understandable | structured spoken answer in under a minute |
| Coding (when asked) | does not compile or fails samples | works, untested | works, edge cases, complexity, tests |

Readiness is evidence, not a promise. A rating is the average of the last two attempts per round: below 2.0 revisit the module, 2.0 to 3.0 keep drilling follow-ups, above 3.0 move on to the next round. No score guarantees selection.

## Round 1 — Core Java and coding (45 minutes)

| # | Prompt | Time | Follow-up |
|---|---|---|---|
| 1 | Explain HashMap put in Java 8 and what breaks with a mutable key ([Q64](03-Collections.md), [Q72](03-Collections.md)) | 3 min | Why a power-of-two table? |
| 2 | Implement a thread-safe lazy singleton and test it ([Q48](02-Design-Patterns.md), [Q56](02-Design-Patterns.md)) | 4 min | Why does DCL need volatile? |
| 3 | equals and hashCode for a composite enrollment key ([Q31](01-Core-Java.md)) | 3 min | What if the key is a JPA entity? |
| 4 | Code: top earner per department, ties by lowest id ([Q74](03-Collections.md)) | 10 min | Complexity? Empty input? |
| 5 | Code: count distinct completions per tenant ([Q8](25-Rapid-Revision.md), `coding/EnrollmentCounts.java`) | 8 min | What changes after a restart? |
| 6 | Predict: `Integer` cache and `List.remove(1)` ([Q42](01-Core-Java.md), [Q76](03-Collections.md)) | 3 min | Why? |
| 7 | synchronized, volatile, atomics, ReentrantLock ([Q81](04-Multithreading.md)) | 4 min | Which for a shutdown flag? |
| 8 | Size a thread pool for CPU and I/O work ([Q83](04-Multithreading.md)) | 4 min | What does the pool do when the queue is full? |

## Round 2 — Spring ecosystem (45 minutes)

| # | Prompt | Time | Follow-up |
|---|---|---|---|
| 1 | Trace a request through DispatcherServlet ([Q136](09-Spring-MVC.md)) | 5 min | Where does a 415 come from? |
| 2 | Bean lifecycle and where proxies are created ([Q124](08-Spring-Core.md)) | 4 min | Why does `@PostConstruct` not get a transaction? |
| 3 | SpringApplication.run and auto-configuration ([Q148](10-Spring-Boot.md), [Q150](10-Spring-Boot.md)) | 5 min | How do you see why a bean was chosen? |
| 4 | `@Transactional` internals and failure cases ([Q130](08-Spring-Core.md), [Q99](05-Exception-Handling.md)) | 5 min | Checked exception? REQUIRES_NEW from the same class? |
| 5 | Security filter chain and a JWT resource server ([Q168](11-Spring-Security.md), [Q169](11-Spring-Security.md)) | 5 min | 401 versus 403? |
| 6 | N+1 and open-in-view ([Q181](12-JPA-Hibernate.md), [Q185](12-JPA-Hibernate.md)) | 5 min | How do you page with a collection fetch? |
| 7 | Constructor versus field injection; circular dependency ([Q57](02-Design-Patterns.md), [Q126](08-Spring-Core.md)) | 4 min | What changed in Boot 2.6? |

## Round 3 — Microservices, MySQL and testing (45 minutes)

| # | Prompt | Time | Follow-up |
|---|---|---|---|
| 1 | Monolith or microservices? ([Q191](13-Microservices-REST.md)) | 4 min | When would you refuse? |
| 2 | Enrolment POST timed out after commit ([Q200](13-Microservices-REST.md)) | 5 min | Concurrent duplicates? |
| 3 | Outbox and idempotent consumers ([Q194](13-Microservices-REST.md)) | 5 min | Exactly-once? |
| 4 | Index for overdue assignments; read an EXPLAIN ([Q203](14-MySQL-SQL.md), [Q204](14-MySQL-SQL.md)) | 6 min | Leftmost prefix? |
| 5 | Deadlock in MySQL ([Q206](14-MySQL-SQL.md)) | 4 min | Prevention? |
| 6 | Which tests prove an authorisation change keeps the contract? ([Q22](25-Rapid-Revision.md), [Q215](15-JUnit-Mockito.md)) | 5 min | Why not only `@SpringBootTest`? |
| 7 | SQL: second highest salary per department ([Q202](14-MySQL-SQL.md)) | 6 min | RANK versus DENSE_RANK? |

## Round 4 — Migration and DevOps (45 minutes)

| # | Prompt | Time | Follow-up |
|---|---|---|---|
| 1 | Java 8 to 17 plan ([Q221](16-Technology-Migration.md)) | 5 min | What do you run first on 17? |
| 2 | Boot 2.7 to 3.x ([Q163](10-Spring-Boot.md), [Q222](16-Technology-Migration.md)) | 5 min | What fails silently? |
| 3 | Gradle upgrade and CI difference ([Q224](16-Technology-Migration.md)) | 5 min | How do you diff dependencies? |
| 4 | Rewrite a legacy REST API safely ([Q226](16-Technology-Migration.md)) | 6 min | How do you roll back? |
| 5 | Schema change with zero downtime ([Q188](12-JPA-Hibernate.md), [Q228](16-Technology-Migration.md)) | 5 min | Rename a column? |
| 6 | Container restarts with exit 137 ([Q233](17-AWS-Docker-CICD.md)) | 4 min | How is it different from a Java OOM? |
| 7 | Pipeline with a quality gate ([Q236](17-AWS-Docker-CICD.md), [Q245](18-SonarQube.md)) | 5 min | Build once and promote? |

## Round 5 — Resume, AI and leadership (45 minutes)

| # | Prompt | Time | Follow-up |
|---|---|---|---|
| 1 | 60-second introduction ([Q256](20-Resume-Based-Questions.md)) | 1 min | Your strongest area? |
| 2 | The Gradle/Java upgrade story ([Q230](16-Technology-Migration.md)) | 4 min | What versions and what broke? |
| 3 | The REST rewrite story ([Q226](16-Technology-Migration.md)) | 4 min | How did you prove behaviour was kept? |
| 4 | Readiness for hands-on Spring ([Q264](20-Resume-Based-Questions.md)) | 3 min | Show me one thing you refreshed |
| 5 | Leadership versus individual contribution ([Q265](20-Resume-Based-Questions.md)) | 3 min | Last code you wrote? |
| 6 | How you used Claude, and how you validate it ([Q248](19-Claude-AI-Engineering.md), [Q249](19-Claude-AI-Engineering.md)) | 5 min | What would you not delegate? |
| 7 | Your SonarQube experience and SonarLint honesty ([Q246](18-SonarQube.md)) | 2 min | Which gate conditions did you use? |

## Round 6 — Combined 60-minute technical evaluation

Ask in this order, 5 to 6 minutes each, with one follow-up per prompt: Q1 (HashMap), Q5 (concurrency primitives), Q7 (exceptions and rollback), Q10 (MVC lifecycle), Q12 (auto-configuration), Q14 (transactions), Q16 (JWT and 401/403), Q18 (N+1), Q21 (index), Q23 (migration), Q24 (Gradle and REST rewrite), then close with [Q264](20-Resume-Based-Questions.md) and [Q248](19-Claude-AI-Engineering.md). Stop at 60 minutes and score immediately.

## Cross-question drill

After any answer, ask three more in increasing difficulty: a *what if* (change a precondition), a *why not* (reject an alternative) and a *how would you prove it* (evidence or test). If you cannot answer the third, you know the fact but not the mechanism.
