# Module 16 — Technology migration, Gradle and Maven (P0, explicit interview requirement)

Hypothetical interview exercises. This module gives the technique and the vocabulary. **Your own experience (REST API rewriting, Gradle and Java upgrades, security updates) must be stated only with details you can confirm**; see the verification list at the end. Documentation: [Gradle user guide](https://docs.gradle.org/current/userguide/userguide.html) · [Gradle Java compatibility matrix](https://docs.gradle.org/current/userguide/compatibility.html) · [Maven guide](https://maven.apache.org/guides/index.html) · [OpenRewrite](https://docs.openrewrite.org/).

### Q221 [senior] Plan a Java 8 to 17 (or 21) upgrade of a Spring Boot 2 service: inventory, order of work and verification.
qid: vector-java-221
tags: vector, migration
objective: design

**Start here: the concepts**
Upgrade in small, individually shippable steps. Each step has a baseline of passing tests and a rollback.

**What the interviewer is checking**
A staged, risk-aware plan instead of "change the version and fix errors" (compare Q23).

**How I answer it**
- Inventory: JDK in use, build tool and plugin versions, framework and library versions, internal-API usage (`jdeps --jdk-internals`), reflection-heavy libraries, JVM flags, container base images, CI images.
- Compatibility matrix: library X supports Java 17 from version Y; Gradle version supports JDK 17 (Gradle 7.3+ for running on 17; check the matrix for 21); Boot 2.7 supports Java 17.
- Step 1: raise test and characterisation coverage on the critical paths.
- Step 2: build and run on JDK 11 then 17 while still targeting 8 bytecode (`--release 8`), to find runtime issues independently of language changes.
- Step 3: upgrade Boot to the latest 2.7.x and fix deprecations.
- Step 4: set `sourceCompatibility`/`toolchain` to 17; fix removed APIs and illegal reflective access (upgrade libraries first, `--add-opens` only as a documented temporary measure).
- Step 5: performance and GC validation under load (flags changed: removed CMS, default G1, removed `-XX:+UseConcMarkSweepGC`).
- Step 6: deploy to a canary environment and then incrementally; roll back by redeploying the previous image.
- Record each issue and fix in a migration log.

**Trade-offs and what can go wrong**
Combining Java, framework and build upgrades hides the cause of failures. Skipping load tests misses GC and throughput changes.

**Practical check**
Run `jdeps --jdk-internals --multi-release 17` on your JARs and list every hit with its owning library.

**Follow-ups to expect**
- *Why run on 17 before changing the target?* To separate runtime compatibility from source changes.
- *How do you handle a library without Java 17 support?* Upgrade, replace or isolate it.

**60-second answer**
Inventory and matrix first, strengthen tests, run on the new JDK before changing source level, upgrade framework and libraries in steps, validate performance and deploy canary with rollback. I keep a migration log.

**Further reading**
- [Oracle JDK migration guide](https://docs.oracle.com/en/java/javase/17/migrate/getting-started.html)

### Q222 [senior] javax to jakarta: what changes, which tools help and what can silently break?
qid: vector-java-222
tags: vector, migration
objective: concept

**Start here: the concepts**
Jakarta EE 9 renamed packages from `javax.*` to `jakarta.*`. Spring Framework 6 and Boot 3 require the new names for servlet, persistence, validation, mail and related APIs.

**What the interviewer is checking**
Specific knowledge of scope and tooling.

**How I answer it**
- Renamed: `javax.servlet`, `javax.persistence`, `javax.validation`, `javax.annotation` (`@PostConstruct`), `javax.mail`, `javax.transaction`, `javax.ws.rs`, JAXB. Not renamed: `javax.sql`, `javax.crypto`, `javax.net` (part of the JDK).
- Tools: OpenRewrite `org.openrewrite.java.migrate.jakarta.JavaxMigrationToJakarta`, IntelliJ refactoring, simple sed with review, Eclipse Transformer for third-party binaries.
- Dependencies: every library that touches these APIs needs a Jakarta-compatible release (Hibernate 6, Hibernate Validator 8, Tomcat 10+, Jackson modules, Swagger/springdoc 2).
- Silent risks: XML or `persistence.xml` namespaces, `web.xml`, string class names in configuration, reflection by name, shaded libraries, and generated sources (JAXB, OpenAPI generators) using old packages.
- Verify with compile errors first, then runtime tests; search for `javax\.(servlet|persistence|validation|annotation|mail|ws)` strings across all file types.
- A mixed classpath produces `ClassNotFoundException` or beans not being found because annotations are from the wrong namespace and are silently ignored.

**Trade-offs and what can go wrong**
Ignored annotations (for example `javax.validation.constraints.NotNull` on Boot 3) compile fine but do nothing, so validation silently stops. Tests must assert validation failures.

**Practical check**
Leave one `javax.validation` import on a Boot 3 DTO and observe that an invalid request gets through; then fix it.

**Follow-ups to expect**
- *Why did the rename happen?* Oracle transferred Java EE to the Eclipse Foundation without the `javax` trademark rights.
- *What about Boot 2.7 to 3 with Jakarta in between?* Not supported; it is a single step for the namespace.

**60-second answer**
Packages for servlet, persistence, validation, annotation and mail move to jakarta, with OpenRewrite doing most of the change. I update libraries to Jakarta versions, search all file types for leftovers and write tests proving validation and security still work, because ignored annotations fail silently.

**Further reading**
- [Jakarta EE 9 release notes](https://jakarta.ee/release/9/)

### Q223 [senior] Gradle fundamentals: wrapper, lifecycle, configurations, plugins and how to read a dependency conflict.
qid: vector-java-223
tags: vector, migration, gradle
objective: concept

**Start here: the concepts**
Gradle builds a task graph from build scripts. The wrapper pins the Gradle version for everyone. Dependencies are declared in configurations such as `implementation`.

**What the interviewer is checking**
Practical Gradle fluency relevant to upgrades.

**How I answer it**
- Wrapper: `gradlew` and `gradle/wrapper/gradle-wrapper.properties` pin the version; upgrade with `./gradlew wrapper --gradle-version <x> --distribution-type bin` then run it twice to update scripts; commit the wrapper files.
- Lifecycle phases: initialisation (settings), configuration (build scripts create the task graph), execution (selected tasks run). Heavy logic in the configuration phase slows every build.
- Configurations: `implementation` (compile and runtime, hidden from consumers' compile classpath), `api` (java-library, exposed), `compileOnly`, `runtimeOnly`, `testImplementation`, `annotationProcessor`. Older `compile` and `runtime` were removed in Gradle 7.
- Toolchains: `java { toolchain { languageVersion = JavaLanguageVersion.of(17) } }` makes the build use that JDK regardless of the JVM running Gradle.
- Plugins: Spring Boot plugin and `io.spring.dependency-management` (or Gradle's platform BOM import) manage versions.
- Conflicts: `./gradlew dependencies --configuration runtimeClasspath` and `dependencyInsight --dependency jackson-databind`; Gradle picks the highest version by default; enforce with constraints, `strictly`, `resolutionStrategy.force` (use sparingly) or a BOM.
- Reproducibility: dependency locking (`dependencyLocking { lockAllConfigurations() }`) and `--write-locks`; build cache and configuration cache for speed.
- Use the Kotlin or Groovy DSL consistently; the version catalog (`libs.versions.toml`) centralises versions.

**Trade-offs and what can go wrong**
`force` hides conflicts. Dynamic versions (`1.+`) make builds non-reproducible. Upgrading Gradle across major versions can remove APIs used by old plugins.

**Practical check**
Run `dependencyInsight` for a library with two versions in the tree and explain the selection reason line.

**Follow-ups to expect**
- *`implementation` versus `api`?* Whether consumers see the dependency at compile time.
- *Why does the build work locally but not in CI?* Different JDK, cached artifacts, repository credentials or non-pinned versions.

**60-second answer**
The wrapper pins the Gradle version, configurations control visibility, toolchains pin the JDK and dependencyInsight explains version selection. I use BOMs, constraints and locking to keep builds reproducible.

**Further reading**
- [Dependency management](https://docs.gradle.org/current/userguide/dependency_management.html)

### Q224 [senior] Upgrade Gradle safely: what breaks between major versions and how do you stage it? (extends Q24)
qid: vector-java-224
tags: vector, migration, gradle
objective: debugging

**Start here: the concepts**
Gradle deprecates features across one major version and removes them in the next. Warnings in the current version predict failures in the next.

**What the interviewer is checking**
Methodical upgrade handling and diagnosis of "works locally, fails in CI".

**How I answer it**
- Step 1: run the current build with `--warning-mode all` and fix deprecation warnings before upgrading; upgrade to the latest minor of the current major first.
- Step 2: bump the wrapper one major at a time; run `./gradlew help --scan` or `build --stacktrace`.
- Typical breakages: removed `compile`/`runtime` configurations, `mavenCentral` repository declarations, removed plugin APIs in third-party plugins (update plugins), Java toolchain requirements (Gradle needs a compatible JVM to run), changes to `Test` task defaults (JUnit platform must be declared with `useJUnitPlatform()`).
- Compare the resolved dependency lists before and after (`dependencies > before.txt`) to see version drift.
- CI differences: different Gradle or JDK versions, caches, environment variables, offline repositories or credentials; print `java -version` and `gradle --version` at the top of the CI job.
- Use `--no-build-cache` and `--refresh-dependencies` to rule out stale artifacts.
- Keep the old build runnable in a branch for A/B comparisons.

**Trade-offs and what can go wrong**
A plugin that works on the old Gradle may silently skip tasks on the new one; confirm that the artifact content (jar listing, tests executed) is the same.

**Practical check**
Diff `./gradlew dependencies --configuration runtimeClasspath` before and after an upgrade and explain every change.

**Follow-ups to expect**
- *How do you prove the artifact is equivalent?* Compare the JAR contents and test counts, and run the same smoke suite.
- *Why upgrade the minor first?* To get deprecation warnings that guide the major step.

**60-second answer**
Clear deprecation warnings, upgrade the wrapper one major at a time, compare dependency trees and test counts before and after, and align JDK and Gradle versions between local and CI.

**Further reading**
- [Gradle upgrade guide](https://docs.gradle.org/current/userguide/upgrading_version_8.html)

### Q225 [senior] Maven versus Gradle: lifecycle, dependency management, BOMs and when to choose which.
qid: vector-java-225
tags: vector, migration, maven
objective: comparison

**Start here: the concepts**
Maven is convention-driven with a fixed lifecycle and declarative XML. Gradle is task-graph-driven with a flexible DSL and incremental builds.

**What the interviewer is checking**
Balanced knowledge since the candidate's projects used both (Maven-related upgrades at one project, Gradle at another; confirm which).

**How I answer it**
- Maven lifecycle: `validate`, `compile`, `test`, `package`, `verify`, `install`, `deploy`; plugins bind goals to phases; `clean` is a separate lifecycle.
- Dependency management: `<dependencyManagement>` and imported BOMs (`<scope>import</scope>`); scopes `compile`, `provided`, `runtime`, `test`; conflicts resolved by "nearest definition wins", not highest version; inspect with `mvn dependency:tree -Dverbose` and `dependency:analyze`.
- Gradle conflict resolution picks the highest version; both support BOMs and constraints.
- Performance: Gradle's incremental build, build cache and daemon are usually faster on large multi-module builds.
- Ecosystem: Maven is simple, uniform and widely understood; Gradle is more flexible and tends to be used for complex builds and Android.
- Migration: `gradle init` converts a Maven project as a starting point; verify dependency scopes and plugin equivalents manually.
- Choose by team familiarity and need; consistency within the organisation matters more than raw features.

**Trade-offs and what can go wrong**
Gradle scripts can become complex "programs"; Maven can be rigid for non-standard builds. Mixed tooling in one organisation increases maintenance.

**Practical check**
Build the same small Boot project with both tools and compare the dependency trees and artifact contents.

**Follow-ups to expect**
- *What does "nearest wins" cause?* A transitive dependency may resolve to an older version than expected; pin in `dependencyManagement`.
- *Which phase runs tests?* `test` (Surefire), with integration tests typically in `verify` (Failsafe).

**60-second answer**
Maven has a fixed lifecycle and nearest-wins resolution; Gradle has a flexible task graph and highest-version resolution. Both use BOMs; I choose by team standard and build complexity and compare dependency trees when migrating.

**Further reading**
- [Maven build lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html)

### Q226 [senior] Rewriting a legacy REST API safely: describe your approach end to end (compare Q24).
qid: vector-java-226
tags: vector, migration, rest
objective: design

**Start here: the concepts**
A rewrite is safe when the external contract is frozen, proven by tests and rolled out incrementally behind the same URLs.

**What the interviewer is checking**
Engineering discipline and what you personally did. The method below is generic; replace with confirmed facts.

**How I answer it**
- Freeze the contract: list endpoints, request and response schemas, status codes, error bodies, headers, auth, pagination and ordering; capture real traffic samples (sanitised).
- Build a characterisation suite and golden-master diffs (Q217).
- Strangler fig: put a router (gateway, load balancer rule or in-app feature flag) in front; route one endpoint or percentage of traffic to the new implementation.
- Shadow or dual-run: send the same read requests to both, compare responses asynchronously and log differences without affecting users.
- Database: both implementations use the same schema initially; schema changes follow expand and contract (Q188).
- Rollout: feature flag per endpoint, canary 1%, 10%, 50%, 100% with monitoring of error rate, latency and business metrics; rollback by flipping the flag.
- Decommission the old endpoint only after a stable period and no remaining callers (check access logs).
- Document differences found and decisions taken.

**Trade-offs and what can go wrong**
Dual writes risk divergence; use a single writer during transition. Subtle behaviour such as default sort order, null handling and date formats often differ; the diff catches them.

**Practical check**
Pick one endpoint, record 50 responses, rewrite it and list every difference in the replay report with a decision for each.

**Follow-ups to expect**
- *What do you do when the old API has a bug clients rely on?* Preserve it behind the same version and plan a deprecation.
- *How do you decide the rollout steps?* Based on blast radius and the quality of monitoring.

**60-second answer**
Freeze and capture the contract, build a golden-master suite, route traffic gradually to the new implementation with flags, compare responses in shadow mode, change the schema only with expand-and-contract and keep an instant rollback.

**Further reading**
- [Strangler fig application](https://martinfowler.com/bliki/StranglerFigApplication.html)

### Q227 [senior] Compatibility matrix and proof-of-concept: how do you de-risk a migration before committing?
qid: vector-java-227
tags: vector, migration, planning
objective: design

**Start here: the concepts**
A compatibility matrix lists each component, its current version, the version required for the target and whether a path exists. A proof-of-concept (POC) tests the riskiest assumption cheaply.

**What the interviewer is checking**
Risk management and communication, not only technique.

**How I answer it**
- Matrix columns: component, current version, target version, official support statement (link), known breaking changes, owner, status.
- Include JDK, Gradle or Maven, Spring Boot and Framework, Spring Security, Hibernate, JDBC driver, Jackson, logging, test libraries, container base image, CI agents, monitoring agents and the database engine.
- Identify blockers first: libraries without a supported version, unsupported APIs, custom plugins.
- POC: choose the smallest slice that touches the riskiest parts (build, startup, one DB query, one secured endpoint), run it on the target stack and record results.
- Time-box the POC; deliver a go or no-go with an estimate and a rollback plan.
- Plan work in increments that each deliver value and can be released: build upgrade, Java upgrade, framework upgrade, namespace migration.
- Communicate to stakeholders: scope, risk, testing plan, freeze windows and success criteria.

**Trade-offs and what can go wrong**
A POC on a trivial module can give false confidence. A matrix not kept current becomes folklore.

**Practical check**
Draft the matrix for a Boot 2.7 to 3.x upgrade of your last project, marking each cell verified or unverified.

**Follow-ups to expect**
- *What makes a good success criterion?* Test pass rate, p95 latency within tolerance, zero critical vulnerabilities, deployable pipeline.
- *Who signs off?* The owning team plus security and operations as relevant.

**60-second answer**
I build a compatibility matrix with sources, find blockers early, run a time-boxed POC on the riskiest slice, then plan reversible increments with clear success criteria and communicate risk and rollback upfront.

**Further reading**
- [Spring Boot 3 system requirements](https://docs.spring.io/spring-boot/system-requirements.html)

### Q228 [senior] Database changes in a migration: backward-compatible schema steps, feature flags, canary and blue-green rollouts.
qid: vector-java-228
tags: vector, migration, devops
objective: design

**Start here: the concepts**
During a rollout two versions of the application run against one database. Every schema change must be compatible with both.

**What the interviewer is checking**
Whether you can sequence changes so rollback stays possible.

**How I answer it**
- Expand: add nullable columns or new tables only; deploy code that tolerates both shapes; backfill in batches; switch reads; contract in a later release.
- Never drop or rename in the same release that stops using the old shape.
- Feature flags decouple deploy from release; use a flag service or configuration, with default off and a kill switch; remove stale flags after rollout.
- Canary: route a small percentage of traffic to the new version and compare error rate, latency and business metrics against the baseline with automated rollback thresholds.
- Blue-green: two full environments; switch traffic at the load balancer; keep the old environment for fast rollback; database must be compatible with both, so schema changes remain expand-only until cutover is safe.
- Rolling deployments need readiness probes and graceful shutdown to avoid dropped requests.
- Data migrations that cannot be reversed require a backup and a tested restore.
- Validation: smoke tests post-deploy, synthetic monitors and dashboards.

**Trade-offs and what can go wrong**
Blue-green doubles infrastructure cost temporarily. Flags left in code create untested combinations.

**Practical check**
Describe the exact release sequence for adding a NOT NULL column to a large table with zero downtime.

**Follow-ups to expect**
- *Canary versus blue-green?* Gradual exposure versus an instant switch with fast rollback.
- *How do you roll back after a destructive migration?* You cannot, hence contract steps come last.

**60-second answer**
Expand and contract across releases, flags for decoupled release, canary with automated thresholds or blue-green for instant switchback, and no destructive change until the old version is gone.

**Further reading**
- [Parallel change / expand and contract](https://martinfowler.com/bliki/ParallelChange.html)

### Q229 [senior] Spring Boot upgrade verification: what do you diff and measure before declaring it done?
qid: vector-java-229
tags: vector, migration, verification
objective: scenario

**Start here: the concepts**
"The tests pass" is necessary, not sufficient. Verify behaviour, configuration, performance and operations.

**What the interviewer is checking**
A broad, evidence-based verification list.

**How I answer it**
- Behaviour: functional and contract tests; golden-master API diffs; security access matrix; scheduled jobs and message flows executed in a staging environment.
- Configuration: compare effective configuration (`/actuator/configprops`, `/actuator/env`) and the auto-configuration conditions report between versions; check removed or renamed properties (`spring-boot-properties-migrator`).
- Dependencies: diff `dependencies` output; scan for new vulnerabilities; verify no `javax` leftovers.
- Data: Hibernate SQL differences (Hibernate 6 can generate different SQL or ID strategies); run slow-query comparison; confirm schema `validate` passes.
- Performance: load test at expected peak, compare latency percentiles, throughput, CPU, memory and GC against the baseline; startup time.
- Operations: health probes, metrics names (Micrometer renames), log format, tracing, graceful shutdown, container image size and user.
- Rollback: rehearse redeploying the previous version.
- Document findings and unresolved risks.

**Trade-offs and what can go wrong**
Metric renames can silently break dashboards and alerts; verify them. Different default JSON serialisation changes payloads unnoticed without contract tests.

**Practical check**
Compare `/actuator/metrics` names between versions and list any renamed ones that dashboards use.

**Follow-ups to expect**
- *Who needs to know about metric renames?* Operations and on-call, since alerts may stop firing.
- *What is the minimum before production?* Passing suites, a staged canary and a tested rollback.

**60-second answer**
I verify behaviour with contract and golden-master tests, configuration and dependency diffs, SQL and performance comparisons, operational signals such as probes, metrics and logs, and a rehearsed rollback.

**Further reading**
- [Spring Boot release notes](https://github.com/spring-projects/spring-boot/wiki)

### Q230 [senior] Confirmation checklist for your STAR stories on Java/Gradle upgrades and REST rewriting (what to verify before the interview).
qid: vector-java-230
tags: vector, migration, behavioral
objective: behavioral

**Start here: the concepts**
Interviewers probe specifics. A vague story sounds invented; an invented detail ends the interview. Fill each blank below with a fact you can defend, or say you do not remember.

**What the interviewer is checking**
Honesty, ownership and depth, and the ability to distinguish your contribution from the team's.

**How I answer it**
- Situation: which project and year; why the upgrade or rewrite was needed (security end-of-life, performance, maintainability); what the system did and its scale. **Confirm:** project, dates, drivers.
- Task: your role and responsibility, and what success meant. **Confirm:** your actual scope versus the team's.
- Action: from which Java version to which; Gradle version change; Spring or Boot version change; which libraries blocked you and how you resolved them; how you tested; how you rolled out. **Confirm:** exact versions and tools. Do not state a version you did not use.
- Result: measurable outcomes only if known (build time, vulnerability count, defects, latency); otherwise state qualitative results honestly. **Confirm:** metrics and who verified them.
- Challenges and learning: one real failure or surprise and how you handled it.
- Security updates: which CVEs or scanner findings, how prioritised, how verified. **Confirm:** tool names and outcomes.
- Prepare a 60-second and a 3-minute version, and a list of three tough follow-ups with your honest answers.
- If you led others, say what you delegated and what you personally coded.

**Trade-offs and what can go wrong**
Overstating leadership or results is easily exposed with one follow-up. Understating your contribution wastes the story.

**Practical check**
Fill the five blanks in writing with facts, mark anything you cannot confirm and either verify it from old tickets and commits or leave it out.

**Follow-ups to expect**
- *What would you do differently?* Name a real improvement, such as earlier load testing.
- *How did you know it worked?* State the evidence you actually had.

**60-second answer**
I describe the situation, my specific actions with real versions and tools, how I proved behaviour was preserved, how I rolled out and what I measured, and I say plainly what I do not remember rather than guess.

**Further reading**
- [STAR method overview](https://www.themuse.com/advice/star-interview-method)
