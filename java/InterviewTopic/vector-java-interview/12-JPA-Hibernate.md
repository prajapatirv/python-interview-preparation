# Module 12 — JPA and Hibernate (P0)

Hypothetical interview exercises. Hibernate 5.x (Boot 2) and 6.x (Boot 3) labelled where they differ; `javax.persistence` becomes `jakarta.persistence` in Boot 3. Documentation: [Spring Data JPA](https://docs.spring.io/spring-data/jpa/reference/) · [Hibernate ORM user guide](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html).

### Q178 [senior] JDBC, JPA, Hibernate and Spring Data JPA: how do they relate?
qid: vector-java-178
tags: vector, jpa
objective: concept

**Start here: the concepts**
JDBC is the low-level SQL API. JPA is a specification for object-relational mapping. Hibernate is the most common JPA implementation. Spring Data JPA is a repository abstraction on top.

**What the interviewer is checking**
Layering clarity, which prevents confusion when debugging.

**How I answer it**
- JDBC: `Connection`, `PreparedStatement`, `ResultSet`; you write SQL and map rows.
- JPA (`jakarta.persistence`): annotations (`@Entity`, `@Id`, `@OneToMany`), `EntityManager`, JPQL, Criteria API, persistence context.
- Hibernate: implements JPA plus extras (filters, `@BatchSize`, natural IDs, caching, `Session`/`SessionFactory`).
- Spring Data JPA: repository interfaces (`JpaRepository`), derived queries, `@Query`, `Specification`, paging, auditing, projections; generated implementations delegate to the `EntityManager`.
- Spring ORM and `JpaTransactionManager` integrate transactions with the shared `EntityManager` proxy.
- Know when to drop to `JdbcTemplate` or native SQL: bulk updates, reports, complex joins.

**Trade-offs and what can go wrong**
ORM hides SQL; unseen queries cause N+1 and over-fetching. Reporting through entities is usually slower than a projection or SQL.

**Practical check**
Enable `spring.jpa.show-sql=true` or better the `org.hibernate.SQL` logger and count queries for a simple `findAll` with associations.

**Follow-ups to expect**
- *`EntityManager` versus `Session`?* `Session` is Hibernate's native API; an `EntityManager` can be unwrapped to it.
- *Is `JpaRepository` thread-safe?* The proxy is; the underlying `EntityManager` is bound to the transaction thread.

**60-second answer**
JDBC is SQL access, JPA is the mapping standard, Hibernate implements it and Spring Data JPA generates repositories on top. I still read the SQL it produces and use native queries for reports.

**Further reading**
- [Spring Data JPA reference](https://docs.spring.io/spring-data/jpa/reference/)

### Q179 [senior] Entity states and the persistence context: transient, managed, detached, removed, and what flush and dirty checking do (extends Q17).
qid: vector-java-179
tags: vector, jpa
objective: concept

**Start here: the concepts**
The persistence context is a first-level cache and unit of work. Managed entities are tracked; changes are written at flush.

**What the interviewer is checking**
Confident explanation of why `save()` is often unnecessary and why detached objects surprise people.

**How I answer it**
- Transient: new object not associated with a context. `persist` makes it managed (INSERT at flush). Managed: tracked; changes are detected by snapshot comparison (dirty checking) and written at flush or commit.
- Detached: was managed but the context closed (transaction ended) or `detach`/`clear` was called; changes are not tracked. `merge` copies state onto a managed instance and returns that instance, leaving the argument detached.
- Removed: scheduled for DELETE.
- Flush triggers: commit, before a query that may be affected (AUTO flush mode), explicit `flush()`.
- First-level cache: `find` by ID twice in one transaction issues one SELECT; the identity guarantee means the same instance returns.
- Spring Data `save` calls `persist` for new entities (null ID or `isNew`) and `merge` otherwise.
- Within a transaction, modifying a managed entity updates the row without calling `save`.

**Trade-offs and what can go wrong**
A very large persistence context slows dirty checking; clear or flush in batches. Open-in-view keeps the context open through the view and can hide lazy loading issues.

**Practical check**
Load an entity in a transaction, change a field, never call `save`, and verify the UPDATE in SQL logs; repeat outside a transaction and see no update.

**Follow-ups to expect**
- *Why does `merge` return a new object?* It copies state to the managed instance; the passed object stays detached.
- *`saveAndFlush` versus `save`?* The former flushes immediately to the database within the transaction.

**60-second answer**
Entities move between transient, managed, detached and removed. Managed entities are dirty-checked and flushed at commit or before queries, so save is often redundant, and merge returns the managed copy.

**Further reading**
- [Persistence context](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#pc)

### Q180 [senior] Relationships: owning side, `mappedBy`, cascades, `orphanRemoval` and the helper-method pattern.
qid: vector-java-180
tags: vector, jpa
objective: concept

**Start here: the concepts**
In a bidirectional association, the side with the foreign key is the owning side; the inverse side uses `mappedBy`. Only the owning side writes the foreign key.

**What the interviewer is checking**
Common mapping bugs and their SQL consequences.

**How I answer it**
- `@ManyToOne` on `Enrollment.course` owns the foreign key; `Course.enrollments` is `@OneToMany(mappedBy = "course")`. Setting only the inverse side does not persist the link.
- Keep both sides in sync with helper methods (`addEnrollment` sets both).
- A unidirectional `@OneToMany` without `mappedBy` creates a join table or extra UPDATEs; prefer `@ManyToOne` or `@JoinColumn`.
- `cascade` propagates operations (`PERSIST`, `MERGE`, `REMOVE`); avoid `CascadeType.ALL` on associations to shared entities; never cascade REMOVE from child to a shared parent.
- `orphanRemoval = true` deletes children removed from the collection; use only for true ownership.
- Defaults: `@ManyToOne` and `@OneToOne` are EAGER; `@OneToMany` and `@ManyToMany` are LAZY. Set `@ManyToOne(fetch = LAZY)` explicitly.
- Use `Set` or a list with a clear `equals/hashCode` strategy; for `@ManyToMany`, prefer an explicit join entity when the link has attributes.

**Trade-offs and what can go wrong**
Bidirectional JSON serialisation of entities loops infinitely; use DTOs. Large collections mapped directly are rarely sensible; query them with paging.

**Practical check**
Map a course and enrolments, add an enrolment only to the course's list without setting `course` and observe a null foreign key.

**Follow-ups to expect**
- *Which side is the owner?* The side without `mappedBy`.
- *`orphanRemoval` versus `CascadeType.REMOVE`?* Removal from the collection versus deletion of the parent.

**60-second answer**
The foreign key side owns the association, mappedBy marks the inverse, helper methods keep both sides in sync, cascades are narrow, orphan removal is for true ownership and I set ManyToOne lazy explicitly.

**Further reading**
- [Associations](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#associations)

### Q181 [senior] N+1 select problem and `LazyInitializationException`: detect and fix (extends Q18).
qid: vector-java-181
tags: vector, jpa, performance, debugging
objective: debugging

**Start here: the concepts**
N+1 means one query for the parents and N queries for each parent's lazy association. `LazyInitializationException` occurs when a lazy association is touched after the session closed.

**What the interviewer is checking**
Evidence-based detection and a choice of fix that keeps paging safe.

**How I answer it**
- Detect: log SQL (`org.hibernate.SQL` at DEBUG), count queries per request with Hibernate statistics (`hibernate.generate_statistics`) or a datasource proxy; tests can assert query counts.
- Fixes: `JOIN FETCH` in JPQL; `@EntityGraph` on the repository method; batch fetching (`@BatchSize` or `hibernate.default_batch_fetch_size`) which turns N queries into N/size; projections or DTO queries that select only needed columns.
- Collections and paging: fetch-joining a collection with `Pageable` makes Hibernate page in memory; first page the parent IDs, then fetch with `WHERE id IN (...)`.
- Multiple bag fetches (`MultipleBagFetchException`): fetch one collection per query or use `Set`s.
- `LazyInitializationException`: do not "fix" with EAGER everywhere or `open-in-view`; load what the use case needs inside the service transaction and return a DTO.
- Cartesian product risk when joining two collections: row count multiplies.

**Trade-offs and what can go wrong**
EAGER fetching globally causes unbounded loads. Batch size is a good safety net but not a design.

**Practical check**
Load 50 courses with their instructors lazily, count 51 queries, then fix with an entity graph and assert one or two queries.

**Follow-ups to expect**
- *Why is `findAll()` plus a loop in a controller a trap?* The loop triggers N+1 or lazy exceptions after the transaction closed.
- *DTO projection versus fetch join?* Projection for read models, fetch join when you need managed entities.

**60-second answer**
Measure queries, then use fetch joins or entity graphs, batch fetching or DTO projections, page IDs first when a collection is fetched, and shape the response in the service transaction rather than making everything eager.

**Further reading**
- [Fetching](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#fetching)

### Q182 [senior] First-level, second-level and query caches in Hibernate: what each does and when it bites.
qid: vector-java-182
tags: vector, jpa, caching
objective: concept

**Start here: the concepts**
L1 is the per-session persistence context cache. L2 is an optional shared cache across sessions. The query cache stores result ID lists.

**What the interviewer is checking**
Why a second transaction issues SQL again (Q19) and when L2 is safe.

**How I answer it**
- L1: always on, scoped to the `EntityManager`/transaction, ensures identity and avoids repeat loads; gone when the session ends, so a second transaction re-queries.
- L2: enabled with a provider (Ehcache, Infinispan, Hazelcast, Redis-based) and `@Cache` / `@Cacheable` on entities and collections; stores dehydrated state keyed by ID; reduces reads for rarely changing reference data.
- Query cache: caches the IDs for a query plus parameters; invalidated whenever the underlying tables change; rarely worth it on write-heavy tables.
- Concurrency strategies: `READ_ONLY`, `NONSTRICT_READ_WRITE`, `READ_WRITE`, `TRANSACTIONAL`; pick based on update frequency and consistency needs.
- Cluster concerns: each node caches independently unless using a distributed provider; invalidation messages lag.
- Bulk JPQL or native updates bypass the persistence context and may leave L1/L2 stale; clear or refresh afterwards.

**Trade-offs and what can go wrong**
L2 adds consistency risk and memory usage. Tenant data in a shared cache requires tenant-aware keys.

**Practical check**
Enable statistics, load an entity in two transactions with and without L2, and compare second-level hit counts.

**Follow-ups to expect**
- *What should go into L2?* Read-mostly reference data such as course categories.
- *Why does a bulk update confuse the context?* It skips managed entity state.

**60-second answer**
L1 is the transaction-scoped context, L2 an opt-in shared cache for read-mostly data with explicit concurrency strategy, and the query cache is seldom worth it. Bulk updates bypass them, so I clear or refresh.

**Further reading**
- [Caching](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#caching)

### Q183 [senior] Optimistic versus pessimistic locking with `@Version`: choose, implement and handle conflicts.
qid: vector-java-183
tags: vector, jpa, concurrency
objective: design

**Start here: the concepts**
Optimistic locking detects conflicts at write time using a version column. Pessimistic locking blocks others by locking rows up front.

**What the interviewer is checking**
Correct implementation and the retry or user-feedback decision.

**How I answer it**
- Add `@Version long version` to the entity; every UPDATE includes `WHERE id = ? AND version = ?` and increments it; zero rows updated raises `OptimisticLockException` (Spring: `ObjectOptimisticLockingFailureException`).
- Handle: retry the whole unit of work for idempotent internal updates, or return 409 to the client with the current state.
- Pessimistic: `@Lock(PESSIMISTIC_WRITE)` on a repository method issues `SELECT ... FOR UPDATE`; set a lock timeout hint; use for hot rows with frequent conflicts, such as seat counters.
- Alternatives for counters: atomic SQL `UPDATE seats SET remaining = remaining - 1 WHERE id = ? AND remaining > 0`.
- Concurrent completion of a course (Q20 area): a unique constraint plus an upsert style insert avoids duplicates; the version protects state transitions.
- Expose the version to clients as an ETag and require `If-Match` on updates to prevent lost updates over REST.
- Deadlocks are possible with pessimistic locks; acquire in consistent order and keep transactions short.

**Trade-offs and what can go wrong**
Optimistic locking under high contention causes retry storms. Pessimistic locking ties up connections and can deadlock.

**Practical check**
Load the same entity in two transactions, update both, and assert the second commit throws the optimistic lock exception.

**Follow-ups to expect**
- *Does `@Version` protect bulk updates?* Not unless you increment it yourself.
- *What type for version?* An integer, long or timestamp; prefer a numeric counter.

**60-second answer**
@Version gives cheap optimistic conflict detection with retry or 409; pessimistic locks fit hot rows with high contention; atomic conditional updates fit counters. REST can surface versions as ETags.

**Further reading**
- [Locking](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#locking)

### Q184 [senior] `save`, `saveAndFlush`, `persist`, `merge`, `getReferenceById` and `findById`: choose precisely.
qid: vector-java-184
tags: vector, jpa
objective: comparison

**Start here: the concepts**
Each method differs in whether it hits the database now, returns a managed instance and what it assumes about the entity's state.

**What the interviewer is checking**
Precision about SQL and side effects.

**How I answer it**
- `persist(entity)`: for new entities; returns void; the entity becomes managed; throws on detached entities with an ID.
- `merge(entity)`: copies state onto a managed instance (loading it by ID with a SELECT if needed) and returns it; used for detached or unknown state.
- `save` (Spring Data): `persist` if `isNew`, else `merge`; entities with assigned IDs and no `@Version` look "not new", so `save` issues an extra SELECT; implement `Persistable` or add a version.
- `saveAndFlush`: save, then flush now; use when you must see constraint violations immediately inside the method.
- `findById`: returns `Optional`, hitting the database (or L1) now.
- `getReferenceById` (formerly `getOne`): returns a lazy proxy without a SELECT; handy for setting a foreign key association without loading the whole entity; accessing fields later triggers the load or `EntityNotFoundException`.
- Batch inserts: identity IDs disable JDBC batching in Hibernate; use sequence generators with `hibernate.jdbc.batch_size`.

**Trade-offs and what can go wrong**
Calling `merge` on a partially populated DTO-mapped entity overwrites columns with null. Flushing too often defeats batching.

**Practical check**
Call `save` on an entity with a pre-assigned ID and watch SQL logs show a SELECT before the INSERT.

**Follow-ups to expect**
- *Why use `getReferenceById` when creating enrolments?* It avoids loading the course just to set the foreign key.
- *When are constraint violations raised?* At flush, not at `persist`, unless flushed explicitly.

**60-second answer**
persist for new, merge for detached with a returned copy, save chooses by isNew, saveAndFlush forces SQL now, findById loads, getReferenceById returns a lazy proxy for associations. I check the SQL for surprise SELECTs.

**Further reading**
- [CrudRepository.save](https://docs.spring.io/spring-data/commons/reference/repositories/core-concepts.html)

### Q185 [senior] Transaction boundary traps in JPA services (self-invocation, readOnly, open-in-view, LazyInit in controllers).
qid: vector-java-185
tags: vector, jpa, transactions
objective: debugging

**Start here: the concepts**
Where the transaction starts and ends decides what the persistence context contains and when SQL is flushed.

**What the interviewer is checking**
A list of concrete traps and fixes (see Q14, Q130).

**How I answer it**
- Self-invocation: a `@Transactional` method called from the same class runs in no new transaction.
- `readOnly = true` with Hibernate skips dirty-check flushes and may route to a replica; writing inside it silently does nothing in some setups.
- `@Transactional` on a controller or repository interface is rarely right; services own boundaries.
- Open-in-view (`spring.jpa.open-in-view=true` by default in Boot): keeps the `EntityManager` open for the request; allows lazy loading in controllers but holds connections longer and hides N+1; set to `false` and fetch what you need in the service.
- Catching exceptions inside the transactional method prevents rollback; rethrow or mark rollback-only.
- Checked exceptions do not roll back by default.
- External calls (HTTP, messaging) inside a transaction extend lock time; publish after commit.
- Saving in a loop with an unbounded persistence context: flush and clear periodically.

**Trade-offs and what can go wrong**
Disabling open-in-view reveals `LazyInitializationException` in code that previously worked; fix by loading properly rather than re-enabling.

**Practical check**
Set `open-in-view=false` on a sample app and fix every failing endpoint by fetching in the service and returning DTOs.

**Follow-ups to expect**
- *Does `@Transactional(readOnly = true)` stop writes?* Not by itself everywhere; it is a hint.
- *Where do you put `REQUIRES_NEW` audit writes?* In a separate bean.

**60-second answer**
Own the boundary in the service, avoid self-invocation, set open-in-view false and return DTOs, rethrow or mark rollback, remember checked exceptions commit and keep remote calls outside the transaction.

**Further reading**
- [Open EntityManager in View](https://docs.spring.io/spring-boot/reference/data/sql.html#data.sql.jpa-and-spring-data.open-entity-manager-in-view)

### Q186 [senior] JPQL, native queries, Criteria and Specifications: when do you use each, and how do you avoid injection?
qid: vector-java-186
tags: vector, jpa
objective: comparison

**Start here: the concepts**
JPQL queries the entity model, native SQL queries the schema, Criteria and Specifications build queries programmatically for dynamic filters.

**What the interviewer is checking**
Choice by need and secure parameter handling.

**How I answer it**
- Derived queries (`findByTenantIdAndStatus`) for simple lookups; `@Query` JPQL for readable fixed queries; native queries for window functions, hints and reporting, mapped to projections.
- Dynamic search with optional filters: `Specification<Enrollment>` composed with `and`/`or`, or Querydsl; avoid building JPQL by string concatenation.
- Always bind parameters (`:status` or positional); never concatenate values; whitelist sort properties and direction.
- Projections: interface or record DTO projections avoid loading entire entities; `@Query("select new ...")` constructor expressions.
- Bulk operations: `@Modifying @Query("update ...")` bypass the persistence context; clear it afterwards (`clearAutomatically = true`).
- Native queries are database-specific; test against the real MySQL with Testcontainers.
- Pagination with native queries needs a count query.

**Trade-offs and what can go wrong**
Overlong derived method names hurt readability. Criteria code is verbose and hard to review; keep Specifications small and tested.

**Practical check**
Write a `Specification` search with three optional filters and assert generated SQL (log) uses bind parameters only.

**Follow-ups to expect**
- *Why is concatenated JPQL unsafe?* Same injection risk as SQL.
- *How do you map a native result?* To an interface projection or `@SqlResultSetMapping`.

**60-second answer**
Derived queries for simple cases, JPQL for fixed readable queries, Specifications for dynamic filters, native SQL for reports, always with bound parameters and whitelisted sorting.

**Further reading**
- [Specifications](https://docs.spring.io/spring-data/jpa/reference/jpa/specifications.html)

### Q187 [senior] Batch inserts and bulk updates with JPA: what makes them slow, and how do you speed them up safely?
qid: vector-java-187
tags: vector, jpa, performance
objective: design

**Start here: the concepts**
By default Hibernate issues one INSERT per entity and keeps all entities in the persistence context. Batching groups statements; periodic flush and clear controls memory.

**What the interviewer is checking**
Concrete settings and the identity-generation trap.

**How I answer it**
- Set `spring.jpa.properties.hibernate.jdbc.batch_size=50`, `order_inserts=true`, `order_updates=true`.
- ID generation: `GenerationType.IDENTITY` (MySQL auto-increment) disables JDBC insert batching in Hibernate because the ID is needed immediately; consider a sequence-like table generator, `JdbcTemplate.batchUpdate`, or use the MySQL driver option `rewriteBatchedStatements=true` for JDBC batching.
- Flush and clear every N entities in the loop to cap persistence context size.
- Very large loads: use `JdbcTemplate`/`INSERT ... VALUES (...),(...)` batches or `LOAD DATA`, within controlled transaction sizes and with an idempotent key to resume.
- Bulk updates: single set-based `UPDATE ... WHERE` statement rather than loading entities.
- Watch the transaction log, lock duration and replication lag on big batches.
- Verify with SQL logs or statistics that batches actually occur.

**Trade-offs and what can go wrong**
One huge transaction can fail near the end and roll back everything; chunk the work with checkpoints. Batch failure reporting is less granular.

**Practical check**
Insert 10,000 rows with default settings and with batching plus `rewriteBatchedStatements`, compare time and statement counts.

**Follow-ups to expect**
- *Why doesn't Hibernate batch with IDENTITY?* It must execute each INSERT to obtain the generated key.
- *When use Spring Batch?* For restartable, chunked, auditable jobs.

**60-second answer**
Enable batch sizes and ordering, avoid IDENTITY for batched inserts or use JDBC batching with rewriteBatchedStatements, flush and clear periodically, prefer set-based SQL for bulk updates and chunk work for restartability.

**Further reading**
- [Hibernate batching](https://docs.jboss.org/hibernate/orm/6.4/userguide/html_single/Hibernate_User_Guide.html#batch)

### Q188 [senior] Schema migrations with Flyway or Liquibase: how do you evolve a schema without downtime?
qid: vector-java-188
tags: vector, jpa, migration, database
objective: design

**Start here: the concepts**
Migration tools apply versioned scripts in order and record them. Zero-downtime changes require backward-compatible steps across multiple releases.

**What the interviewer is checking**
The expand and contract pattern and safe handling of failed migrations.

**How I answer it**
- Flyway: `V1__init.sql`, `V2__add_certificate.sql`, run at startup (`spring.flyway.enabled`) or as a separate job; checksum validation prevents editing applied scripts; repeatable migrations (`R__`) for views.
- Never use `hibernate.ddl-auto=update` in production; use `validate` to detect mapping drift.
- Expand and contract: (1) add a new nullable column or table (expand); (2) deploy code that writes both old and new; (3) backfill in batches; (4) switch reads; (5) later drop the old column (contract).
- Renames are two-step: add and copy, never rename in place while old code runs.
- MySQL specifics: some `ALTER TABLE` operations rebuild the table and lock it; use online DDL (`ALGORITHM=INPLACE`/`INSTANT` where supported) or tools such as gh-ost or pt-online-schema-change for huge tables; test the migration on production-sized data.
- Failed migration: MySQL DDL is not transactional, so a half-applied script needs manual repair (`flyway repair`) and a rollback plan; keep scripts small and idempotent where possible.
- Run migrations from a single place (not N pods racing; Flyway uses a lock table).

**Trade-offs and what can go wrong**
Long-running backfills hold locks; run them in small batches with throttling. A rollback of code after a destructive migration is impossible, so contract steps come last.

**Practical check**
Write a three-release plan for renaming `enrolled_at` to `enrollment_time` with dual writes and a backfill, and list the verification query for each step.

**Follow-ups to expect**
- *Why can't I roll back a MySQL DDL?* DDL implicitly commits.
- *Where should migrations run in Kubernetes?* A pre-deploy job or init step with a single runner.

**60-second answer**
Versioned Flyway scripts, validate not update in production, and expand-and-contract across releases with dual writes and batched backfills. On MySQL I test large ALTERs on real-size data and keep a rollback plan because DDL is not transactional.

**Further reading**
- [Flyway documentation](https://documentation.red-gate.com/flyway)

### Q189 [senior] Auditing and projections: implement `createdAt`, `createdBy` and a lightweight read model.
qid: vector-java-189
tags: vector, jpa, coding
objective: coding

**Start here: the concepts**
Spring Data auditing fills creation and modification metadata automatically. Projections return only the fields a use case needs.

**What the interviewer is checking**
Useful practical features and attention to security of audit data.

**How I answer it**
- Enable with `@EnableJpaAuditing`; add `@EntityListeners(AuditingEntityListener.class)` and fields `@CreatedDate`, `@LastModifiedDate`, `@CreatedBy`, `@LastModifiedBy`; implement `AuditorAware<String>` reading the authenticated principal (or system for jobs).
- Use `Instant` for timestamps; store UTC.
- Hibernate Envers offers full history tables (`@Audited`) for compliance trails: who changed what and when; plan storage and query patterns.
- Business audit events (certificate issued) should be explicit records, not only column changes.
- Projections: interface-based (`interface EnrollmentSummary { String getCourseTitle(); }`), class-based DTO records, or dynamic projections (`<T> List<T> findByTenantId(Long id, Class<T> type)`).
- Closed projections select only the declared columns; open (SpEL) projections load the entity.
- Protect audit tables from modification and include tenant and correlation ID.

**Trade-offs and what can go wrong**
Auditing relies on the entity listener, so native or bulk updates bypass it. Envers doubles write volume.

**Practical check**
Create and update an entity as two different users and assert the created and modified fields; run a bulk update and show it skips the auditor.

**Follow-ups to expect**
- *Who is the auditor for a scheduled job?* A fixed system identity from the `AuditorAware` implementation.
- *Envers versus event table?* Envers captures all row changes; an event table captures meaningful business facts.

**60-second answer**
Enable JPA auditing with an AuditorAware, use Instant timestamps, add Envers or explicit audit events for compliance and use closed projections for lightweight reads. Bulk updates bypass listeners, so I audit them separately.

**Further reading**
- [Auditing](https://docs.spring.io/spring-data/jpa/reference/auditing.html)

### Q190 [senior] Diagnose a slow JPA query end to end: from the symptom to the SQL, the plan and the fix.
qid: vector-java-190
tags: vector, jpa, performance, debugging
objective: debugging

**Start here: the concepts**
Measure at each layer: application timing, the SQL actually sent, the database plan and the data volume.

**What the interviewer is checking**
Method over guesses; ability to connect ORM mappings to indexes.

**How I answer it**
- Symptom: slow endpoint; find the query via the trace, slow query log (`long_query_time`), or Hibernate statistics.
- Capture the exact SQL and bind values (`org.hibernate.SQL`, `org.hibernate.orm.jdbc.bind` in Hibernate 6.2+ at TRACE).
- Run `EXPLAIN ANALYZE` (MySQL 8.0.18+) for the real plan: access type (`ALL` is a full scan), rows examined, key used, filesort or temporary.
- Typical fixes: add or adjust a composite index to match filter and sort order (Q21), avoid functions on indexed columns, select needed columns, replace offset with keyset pagination, remove unnecessary joins, fix N+1.
- Check the mapping: eager joins, `@OneToOne` lazy limitations, huge `@Lob` columns loaded by default (use lazy or separate table).
- Verify after the change: compare p95 latency, rows examined, plan and write overhead of the index.
- Add a performance test or alert so regressions are visible.

**Trade-offs and what can go wrong**
More indexes slow writes and use space. Optimising a query that returns too much data hides a design flaw.

**Practical check**
Create a 1 million row table, run a filtered, sorted query without an index, read `EXPLAIN`, add the index and compare.

**Follow-ups to expect**
- *What does `type=ALL` mean?* A full table scan.
- *Why might an index not be used?* Low selectivity, type mismatch, leading-column mismatch or functions on the column.

**60-second answer**
Find the query, capture the real SQL and binds, read EXPLAIN ANALYZE, fix the index, fetch shape or pagination, verify with metrics and add a guard so it cannot regress.

**Further reading**
- [MySQL EXPLAIN](https://dev.mysql.com/doc/refman/8.0/en/explain.html)
