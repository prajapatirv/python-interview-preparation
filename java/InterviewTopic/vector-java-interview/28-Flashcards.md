# Flashcards

Cover the right column, answer aloud, then check. Each card is a single fact; the linked module explains the mechanism.

| # | Prompt | Answer | Module |
|---|---|---|---|
| 1 | HashMap default capacity and load factor | 16 and 0.75 | [03](03-Collections.md) |
| 2 | When does a HashMap bin become a tree? | 8 entries and table at least 64, otherwise resize; back to a list at 6 | [03](03-Collections.md) |
| 3 | Can ConcurrentHashMap hold null? | No keys or values | [03](03-Collections.md) |
| 4 | Fail-fast iterator mechanism | `modCount` comparison; best effort | [03](03-Collections.md) |
| 5 | `List.of(...)` with a null element | `NullPointerException` | [03](03-Collections.md) |
| 6 | `Integer` cache range | -128 to 127 | [01](01-Core-Java.md) |
| 7 | Which methods does the equals/hashCode contract link? | equal objects must have equal hash codes | [01](01-Core-Java.md) |
| 8 | Java passes by | value; the value of an object variable is a reference | [01](01-Core-Java.md) |
| 9 | Why `volatile` on DCL? | publish a fully constructed object | [02](02-Design-Patterns.md) |
| 10 | Safest simple lazy singleton | holder class or enum | [02](02-Design-Patterns.md) |
| 11 | ThreadPoolExecutor growth order | core, queue, max, reject | [04](04-Multithreading.md) |
| 12 | `volatile` guarantees | visibility and ordering, not atomic increment | [04](04-Multithreading.md) |
| 13 | Four deadlock conditions | mutual exclusion, hold and wait, no pre-emption, circular wait | [04](04-Multithreading.md) |
| 14 | Virtual threads final in | Java 21 | [04](04-Multithreading.md) |
| 15 | Default rollback in Spring | unchecked and Error roll back; checked do not | [05](05-Exception-Handling.md) |
| 16 | try-with-resources close order | reverse of declaration; close failures suppressed | [05](05-Exception-Handling.md) |
| 17 | Records final in | Java 16; sealed in 17; pattern switch in 21 | [06](06-Modern-Java.md) |
| 18 | `reduce` versus `collect` | immutable fold versus mutable reduction | [06](06-Modern-Java.md) |
| 19 | PermGen replaced by | Metaspace (Java 8), native memory | [07](07-JVM-Performance.md) |
| 20 | Default GC since Java 9 | G1 | [07](07-JVM-Performance.md) |
| 21 | Where are Spring proxies created? | after-init `BeanPostProcessor` | [08](08-Spring-Core.md) |
| 22 | Spring singleton scope means | one instance per container per definition | [08](08-Spring-Core.md) |
| 23 | `@Configuration` full versus lite mode | full proxies `@Bean` calls to return singletons | [08](08-Spring-Core.md) |
| 24 | REQUIRES_NEW does what? | suspends and starts an independent transaction | [08](08-Spring-Core.md) |
| 25 | First step in MVC after filters | `DispatcherServlet` handler mapping | [09](09-Spring-MVC.md) |
| 26 | 415 versus 406 | unsupported request body type versus no acceptable response type | [09](09-Spring-MVC.md) |
| 27 | `@Valid` versus `@Validated` | body validation versus class-level method validation | [09](09-Spring-MVC.md) |
| 28 | `@SpringBootApplication` includes | `@SpringBootConfiguration`, `@EnableAutoConfiguration`, `@ComponentScan` | [10](10-Spring-Boot.md) |
| 29 | Auto-configuration back-off annotation | `@ConditionalOnMissingBean` | [10](10-Spring-Boot.md) |
| 30 | Boot 3 minimum Java | 17 | [10](10-Spring-Boot.md) |
| 31 | Config precedence top | command-line arguments override environment and files | [10](10-Spring-Boot.md) |
| 32 | Liveness probe must not include | external dependencies such as the database | [10](10-Spring-Boot.md) |
| 33 | 401 versus 403 | identity not established versus permission denied | [11](11-Spring-Security.md) |
| 34 | `WebSecurityConfigurerAdapter` replaced by | `SecurityFilterChain` bean | [11](11-Spring-Security.md) |
| 35 | When is CSRF disabled safely? | stateless bearer-token API without cookie authentication | [11](11-Spring-Security.md) |
| 36 | Owning side of a JPA association | the side with the foreign key; the other has `mappedBy` | [12](12-JPA-Hibernate.md) |
| 37 | Default fetch of `@ManyToOne` | EAGER; set LAZY explicitly | [12](12-JPA-Hibernate.md) |
| 38 | N+1 fixes | entity graph, fetch join, batch fetching, DTO projection | [12](12-JPA-Hibernate.md) |
| 39 | `@Version` conflict exception | optimistic locking failure; retry or 409 | [12](12-JPA-Hibernate.md) |
| 40 | Exactly-once in practice | at-least-once delivery plus idempotent handling | [13](13-Microservices-REST.md) |
| 41 | Safe retry of a POST | idempotency key | [13](13-Microservices-REST.md) |
| 42 | InnoDB default isolation | REPEATABLE READ with MVCC | [14](14-MySQL-SQL.md) |
| 43 | EXPLAIN worst access type | `ALL` (full table scan) | [14](14-MySQL-SQL.md) |
| 44 | Composite index order | equality columns first, then range or sort | [14](14-MySQL-SQL.md) |
| 45 | `@Mock` versus `@MockBean` | plain Mockito mock versus a Spring context bean replacement | [15](15-JUnit-Mockito.md) |
| 46 | JUnit 5 engine parts | Platform, Jupiter, Vintage | [15](15-JUnit-Mockito.md) |
| 47 | javax to jakarta applies to | servlet, persistence, validation, annotation, mail; not `javax.sql` or `javax.crypto` | [16](16-Technology-Migration.md) |
| 48 | Gradle `implementation` versus `api` | consumers see `api` at compile time | [16](16-Technology-Migration.md) |
| 49 | Maven conflict rule | nearest definition wins | [16](16-Technology-Migration.md) |
| 50 | Expand and contract | add, dual-write, backfill, switch, drop later | [16](16-Technology-Migration.md) |
| 51 | Exit code 137 | SIGKILL, often OOMKilled | [17](17-AWS-Docker-CICD.md) |
| 52 | Build once, then | promote the same image through environments | [17](17-AWS-Docker-CICD.md) |
| 53 | Sonar profile versus gate | which rules run versus pass conditions | [18](18-SonarQube.md) |
| 54 | Sonar hotspot | security-sensitive code needing human review | [18](18-SonarQube.md) |
| 55 | Approval gate for agents belongs | before any state-changing or irreversible action | [19](19-Claude-AI-Engineering.md) |
| 56 | Where does a RAG tenant filter belong? | in the vector store query, not after retrieval | [19](19-Claude-AI-Engineering.md) |
