# Last-minute revision cheat sheets

One page of facts per topic. Everything here is explained in the cards; use this only to refresh. Version-sensitive items carry their version.

## Collections complexity

| Structure | get / contains | add | remove | Notes |
|---|---|---|---|---|
| ArrayList | O(1) index | O(1) amortised end, O(n) middle | O(n) | growth about 1.5x; default choice |
| LinkedList | O(n) | O(1) at ends | O(1) with iterator at position | usually slower than ArrayDeque |
| ArrayDeque | O(1) ends | O(1) | O(1) | no nulls; use for queue and stack |
| HashMap / HashSet | O(1) avg | O(1) avg | O(1) avg | tree bin at 8 entries and table at least 64; load 0.75; resize doubles |
| LinkedHashMap | O(1) | O(1) | O(1) | access order gives LRU |
| TreeMap / TreeSet | O(log n) | O(log n) | O(log n) | compare decides identity |
| PriorityQueue | peek O(1) | O(log n) | O(n) arbitrary | iteration not sorted |
| ConcurrentHashMap | O(1) | O(1) | O(1) | CAS plus bin lock; no nulls |
| CopyOnWriteArrayList | O(1) | O(n) | O(n) | snapshot iterators |

## Annotations at a glance

| Annotation | Meaning | Trap |
|---|---|---|
| `@SpringBootApplication` | configuration + auto-configuration + component scan | scans only its own package tree |
| `@Component/@Service/@Repository/@Controller` | stereotypes | `@Repository` adds exception translation |
| `@Configuration` / `@Bean` | explicit beans | lite mode loses singleton calls |
| `@Autowired/@Qualifier/@Primary` | resolve by type, then name | ambiguity fails at startup |
| `@Value` / `@ConfigurationProperties` | config binding | prefer typed, validated properties |
| `@Transactional` | proxy-driven transaction | self-invocation, checked exceptions, non-public methods |
| `@Async` / `@Scheduled` / `@Cacheable` | proxy-driven features | same proxy limits |
| `@RestController/@RequestMapping` | web endpoints | bind DTOs, not entities |
| `@Valid` / `@Validated` | Bean Validation | nested objects need `@Valid` |
| `@ControllerAdvice` | central exception handling | filters bypass it |
| `@PreAuthorize` | method security | proxy limits |
| `@Entity/@Id/@OneToMany(mappedBy)` | JPA mapping | owning side writes the FK |
| `@Version` | optimistic lock | bulk updates bypass it |
| `@DataJpaTest/@WebMvcTest/@SpringBootTest` | test slices | `@SpringBootTest` everywhere is slow |

## Spring lifecycle

Definitions load, then BeanFactoryPostProcessors, then BeanPostProcessors are registered, then each bean: construct, inject, Aware callbacks, before-init processors, `@PostConstruct`, `afterPropertiesSet`, init method, after-init processors (proxy created here), in use, then `@PreDestroy`, `destroy`, destroy method. Boot adds: environment, context creation, refresh (auto-configuration, embedded server), runners, ReadyEvent.

## Transaction propagation and isolation

REQUIRED joins or starts; REQUIRES_NEW suspends and starts a separate one; NESTED uses a savepoint; SUPPORTS, MANDATORY, NOT_SUPPORTED, NEVER vary support. Rollback on unchecked and Error by default; checked commit unless `rollbackFor`. Isolation: READ_UNCOMMITTED, READ_COMMITTED, REPEATABLE_READ (InnoDB default), SERIALIZABLE. Swallowed exceptions commit; inner failure can mark rollback-only (`UnexpectedRollbackException`).

## Security flow

Request, servlet filters, `DelegatingFilterProxy`, `FilterChainProxy`, one `SecurityFilterChain`, authentication filter (bearer token), `SecurityContextHolder`, `ExceptionTranslationFilter`, `AuthorizationFilter`, then MVC. 401 = identity, 403 = permission. Stateless bearer API: CSRF off deliberately; validate signature, issuer, audience, expiry, scope. BCrypt via delegating encoder. Tenant from the token, never from the request.

## Concurrency one-liners

`volatile` = visibility and ordering, not atomicity. `synchronized` = mutual exclusion plus visibility. Atomics = single-variable CAS. Pool: core, then queue, then max, then reject. Size CPU pools near the core count; I/O pools by wait ratio, capped by the downstream. Deadlock: lock ordering. Always bounded waits, interruption restored, ThreadLocal removed in finally.

## SQL and MySQL

Composite index: equality columns, then range or sort column; leftmost prefix; covering index avoids lookups. EXPLAIN: avoid `ALL`, `Using filesort`, `Using temporary`. Window functions for ranking; `NOT EXISTS` for anti-joins. InnoDB: MVCC snapshot at REPEATABLE READ, next-key locks for locking reads, deadlock victim error 1213. Keyset pagination beats offset. Unique constraint is the duplicate guard.

## Migration commands

```text
./gradlew wrapper --gradle-version <x> --distribution-type bin
./gradlew build --warning-mode all
./gradlew dependencies --configuration runtimeClasspath
./gradlew dependencyInsight --dependency <name> --configuration runtimeClasspath
jdeps --jdk-internals --multi-release 17 build/libs/app.jar
mvn dependency:tree -Dverbose
java -version && ./gradlew --version
```

Order: matrix, tests, run on the new JDK, upgrade Boot 2.7.x, set toolchain, javax to jakarta, Security 6, Hibernate 6, canary, rollback ready.

## Diagnostics commands

```text
jcmd <pid> Thread.print           jcmd <pid> GC.heap_dump file.hprof
jcmd <pid> JFR.start duration=60s filename=rec.jfr
jstat -gcutil <pid> 1000          top -H -p <pid>
docker logs --tail 200 <c>        kubectl logs --previous <pod>
SHOW ENGINE INNODB STATUS;        EXPLAIN ANALYZE <query>;
```

## The Boot startup and request diagrams in words

Startup: run, environment, context, refresh (scan, auto-config, conditions, beans, web server), runners, ready. Request: filters, security chain, DispatcherServlet, handler mapping, interceptors, argument resolution and validation, controller, service proxy (transaction), repository, MySQL, return handler and converters, interceptors, filters.

## Version map

Java 8 lambdas, streams; 11 HttpClient, Java EE modules removed; 17 records, sealed, strong encapsulation; 21 virtual threads, pattern switch, sequenced collections. Boot 2.7 needs Java 8+, Boot 3 needs 17+ and Jakarta; Security 6 removes the adapter; Hibernate 6 with Boot 3; `RestClient` 6.1 / Boot 3.2; virtual-thread property Boot 3.2. Verify against release notes before quoting a version you are unsure of.
