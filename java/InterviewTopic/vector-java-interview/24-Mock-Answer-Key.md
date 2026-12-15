# Mock interview answer key

Open only after answering. For each prompt: the expected answer in one line, the pitfall that costs points and the card that holds the full treatment.

## Round 1 — Core Java and coding

| Prompt | Expected | Pitfall | Card |
|---|---|---|---|
| HashMap put and mutable key | spread hash, mask to bucket, equals within bucket, treeify at 8 and table of at least 64, resize at 0.75; mutated key hashes to another bucket | saying "linked list of entries" only; omitting the 64-table condition | [Q64](03-Collections.md), [Q72](03-Collections.md) |
| Thread-safe lazy singleton | holder class or enum; DCL needs volatile and a second check inside the lock | non-volatile DCL; claiming one instance per JVM across class loaders | [Q48](02-Design-Patterns.md), [Q56](02-Design-Patterns.md) |
| equals and hashCode | same immutable identity fields, tenant included; equal objects equal hashes | hashing a mutable field; generated ID null before persist | [Q31](01-Core-Java.md) |
| Top earner per department | `toMap` with a merge function or `groupingBy` plus `maxBy`; tie rule in the comparator; TreeMap for order | `Optional` values left unwrapped; undefined ties | [Q74](03-Collections.md) |
| Distinct completions per tenant | immutable composite key in a set, per tenant; O(n) time, O(u) space; database unique constraint after restart | counting rows instead of distinct triples | [Q8](25-Rapid-Revision.md) |
| Integer cache and `remove(1)` | -128..127 cached, so `==` differs above; primitive int removes by index | using `==` on wrappers | [Q42](01-Core-Java.md), [Q76](03-Collections.md) |
| Concurrency primitives | volatile flag, atomic or LongAdder counter, lock for multi-field invariants, ReentrantLock for timeouts | saying volatile makes `++` safe | [Q81](04-Multithreading.md) |
| Pool sizing | cores for CPU, wait ratio for I/O capped by the database; core then queue then max then reject | unbounded queue | [Q83](04-Multithreading.md) |

## Round 2 — Spring ecosystem

| Prompt | Expected | Pitfall | Card |
|---|---|---|---|
| DispatcherServlet | filters, handler mapping, interceptors, argument resolvers and converters, controller, return handler, exception resolvers | forgetting filters and failure points before the controller | [Q136](09-Spring-MVC.md) |
| Bean lifecycle | construct, inject, aware, before-init, PostConstruct, afterPropertiesSet, init, after-init (proxy), destroy | claiming proxies are created per call | [Q124](08-Spring-Core.md) |
| Boot startup and auto-configuration | environment, context, refresh, conditions with back-off, embedded server, runners; use `--debug` | thinking auto-configuration is component scanning | [Q148](10-Spring-Boot.md), [Q150](10-Spring-Boot.md) |
| Transactional internals | proxy and interceptor, thread-bound resources, rollback on unchecked, self-invocation bypass | saying checked exceptions roll back | [Q130](08-Spring-Core.md), [Q99](05-Exception-Handling.md) |
| Security chain and JWT | FilterChainProxy picks a chain; resource server validates signature, issuer, expiry; 401 identity, 403 permission | disabling CSRF without saying why it is safe | [Q168](11-Spring-Security.md), [Q169](11-Spring-Security.md) |
| N+1 and open-in-view | measure queries; entity graph, fetch join, batch fetch, projection; page IDs first for collections | making everything EAGER | [Q181](12-JPA-Hibernate.md), [Q185](12-JPA-Hibernate.md) |
| Injection and cycles | constructor injection, extract a third bean, Boot 2.6 prohibits cycles by default | enabling circular references as the fix | [Q57](02-Design-Patterns.md), [Q126](08-Spring-Core.md) |

## Round 3 — Microservices, MySQL and testing

| Prompt | Expected | Pitfall | Card |
|---|---|---|---|
| Monolith versus microservices | modular monolith first; split for scaling, teams or isolation; costs listed | recommending microservices by default | [Q191](13-Microservices-REST.md) |
| POST timeout after commit | idempotency key stored with a unique constraint in the same transaction; replay returns the original result | blind retries | [Q200](13-Microservices-REST.md) |
| Outbox | business row and outbox row in one transaction, relay publishes, consumers idempotent | claiming exactly-once delivery | [Q194](13-Microservices-REST.md) |
| Index and EXPLAIN | equality columns then range or sort, leftmost prefix, check `type`, `key`, `rows`, `Extra` | indexing every column | [Q203](14-MySQL-SQL.md), [Q204](14-MySQL-SQL.md) |
| MySQL deadlock | read the latest detected deadlock, consistent ordering, shorter transactions, bounded retry | restarting the database | [Q206](14-MySQL-SQL.md) |
| Authorisation change tests | access matrix, 401/403/404 tests, contract replay, tenant tests | only happy-path tests | [Q215](15-JUnit-Mockito.md), [Q22](25-Rapid-Revision.md) |
| Second highest per department | DENSE_RANK over a partition, filter outside; test ties | ROW_NUMBER hiding ties | [Q202](14-MySQL-SQL.md) |

## Round 4 — Migration and DevOps

| Prompt | Expected | Pitfall | Card |
|---|---|---|---|
| Java 8 to 17 | inventory, matrix, tests, run on 17 first, then change source level; jdeps; add-opens only temporarily | combining Java, framework and build upgrades | [Q221](16-Technology-Migration.md) |
| Boot 2.7 to 3 | latest 2.7 first, Java 17, jakarta, Security 6, Hibernate 6, properties; verify silently ignored annotations | leaving `javax.validation` imports | [Q163](10-Spring-Boot.md), [Q222](16-Technology-Migration.md) |
| Gradle upgrade | clear deprecations, one major at a time, diff dependencies and test counts | trusting a green build with fewer tests | [Q224](16-Technology-Migration.md) |
| REST rewrite | freeze contract, golden master, strangler routing, shadow run, flags, rollback | big-bang cutover | [Q226](16-Technology-Migration.md) |
| Zero-downtime schema | expand, dual write, backfill, switch, contract later | rename in place | [Q188](12-JPA-Hibernate.md), [Q228](16-Technology-Migration.md) |
| Exit code 137 | OOMKilled by the container limit; heap plus native memory exceeds it | calling it a Java OOM | [Q233](17-AWS-Docker-CICD.md) |
| Pipeline and gate | build once, promote the same image, quality gate, scans, canary, rollback | rebuilding per environment | [Q236](17-AWS-Docker-CICD.md), [Q245](18-SonarQube.md) |

## Round 5 — Resume, AI and leadership

Only truthful, specific answers score. Use the [confirmation checklist](16-Technology-Migration.md) and the [resume module](20-Resume-Based-Questions.md). Marking guide:

- **Introduction (Q256):** under 60 seconds, includes recent work, the return to hands-on Spring and no unverified claim.
- **Upgrade and rewrite stories (Q226, Q230):** real versions and tools, how behaviour was proved unchanged, how rollout and rollback worked, an honest result.
- **Hands-on readiness (Q264):** acknowledges recent non-Spring work, shows a concrete refresh and a ramp plan.
- **Leadership versus IC (Q265):** states the split plainly and gives one example of each.
- **AI (Q248, Q249):** a reviewed, tested workflow, approved tools, no secrets in prompts, no invented productivity numbers.
- **SonarQube (Q246):** pipeline experience stated; SonarLint described as conceptual only.

## Round 6 — Combined

Score with the same rubric. Average the dimensions across all prompts, list the three lowest cards and re-attempt them the next day. If correctness is high and clarity low, rehearse the 60-second answers aloud; if clarity is high and depth low, drill the failure case and verification step for each card.
