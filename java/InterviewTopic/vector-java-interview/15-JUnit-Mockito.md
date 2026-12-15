# Module 15 — JUnit and Mockito (P0/P1)

Hypothetical interview exercises. JUnit 5 (Jupiter) with Mockito 5 assumed; JUnit 4 differences are labelled. Documentation: [JUnit 5 user guide](https://junit.org/junit5/docs/current/user-guide/) · [Mockito javadoc](https://javadoc.io/doc/org.mockito/mockito-core/latest/org/mockito/Mockito.html).

### Q213 [senior] JUnit 4 versus JUnit 5: architecture, lifecycle annotations and what changes in a migration.
qid: vector-java-213
tags: vector, testing
objective: comparison

**Start here: the concepts**
JUnit 5 is three parts: the Platform (test discovery and launching), Jupiter (the new programming model) and Vintage (a bridge to run JUnit 3/4 tests).

**What the interviewer is checking**
Accurate mapping and a safe migration approach.

**How I answer it**
- Imports move from `org.junit` to `org.junit.jupiter.api`; `@Test` has no `expected` or `timeout` attribute; use `assertThrows` and `assertTimeout`.
- Lifecycle: `@Before`/`@After` become `@BeforeEach`/`@AfterEach`; `@BeforeClass`/`@AfterClass` become `@BeforeAll`/`@AfterAll` (static unless `@TestInstance(PER_CLASS)`).
- `@Ignore` becomes `@Disabled`; categories become `@Tag`.
- `@RunWith` and `@Rule` are replaced by the extension model: `@ExtendWith(MockitoExtension.class)`, `@RegisterExtension`.
- New features: `@ParameterizedTest`, `@Nested` classes, `@DisplayName`, dynamic tests (`@TestFactory`), `assertAll`, conditional execution, parallel execution configuration.
- Migration: run both engines side by side with the Vintage engine; convert module by module; Spring Boot 2.4+ test starters use JUnit 5 and drop Vintage by default.
- A common failure is a mixed import: a JUnit 5 engine silently ignoring `org.junit.Test` methods, so tests "disappear"; check the executed test count in the build.

**Trade-offs and what can go wrong**
Mass search-and-replace may change semantics (rule behaviour, expected exceptions). Verify the count of tests executed before and after.

**Practical check**
Convert one class and compare the Gradle test report counts before and after.

**Follow-ups to expect**
- *Why do my tests not run after the upgrade?* Missing `useJUnitPlatform()` in Gradle or the Vintage engine absent.
- *Extensions versus rules?* Extensions compose and support multiple extension points.

**60-second answer**
JUnit 5 splits platform, Jupiter and Vintage, renames lifecycle annotations, replaces runners and rules with extensions and adds parameterised and nested tests. I migrate incrementally and watch the executed test count.

**Further reading**
- [Migrating from JUnit 4](https://junit.org/junit5/docs/current/user-guide/#migrating-from-junit4)

### Q214 [senior] Mock, Spy, `@InjectMocks`, stubbing, verification and `ArgumentCaptor`: use each properly.
qid: vector-java-214
tags: vector, testing
objective: concept

**Start here: the concepts**
A mock is a fake collaborator whose behaviour you script. A spy wraps a real object and lets you stub parts. Verification checks interactions that matter.

**What the interviewer is checking**
Judgement on when mocks help and when they harm.

**How I answer it**
- `@ExtendWith(MockitoExtension.class)`, `@Mock` for collaborators, `@InjectMocks` for the class under test (constructor injection first, then setter or field).
- Stubbing: `when(repo.findById(1L)).thenReturn(Optional.of(x))`; `doThrow(...).when(mock).method()` for void methods; `thenAnswer` for computed results; `thenReturn(a, b)` for consecutive calls.
- Matchers: if one argument uses a matcher (`any()`, `eq()`), all must.
- Verification: `verify(mail).send(any())`, `times(1)`, `never()`, `verifyNoMoreInteractions` (use sparingly), `InOrder` when ordering matters.
- `ArgumentCaptor<Certificate>` captures what was passed to assert on its fields.
- Strict stubs (default with the extension) fail on unused stubs, keeping tests honest.
- Spy: `spy(realObject)`; use `doReturn(...).when(spy).method()` to avoid executing the real method during stubbing; prefer refactoring over spying.
- Mock only your own boundaries; do not mock value objects, collections or the class under test; do not verify private details.
- Static and constructor mocking exist (`mockStatic`, inline mock maker default in Mockito 5) but signal design issues if overused.

**Trade-offs and what can go wrong**
Over-mocked tests pass while the real wiring fails. Verifying every call couples tests to implementation.

**Practical check**
Test a `CertificateService` with a mocked repository and mail sender; capture the certificate saved and assert its fields; add a test that the mail failure does not roll back issuance, if that is the rule.

**Follow-ups to expect**
- *Mock versus stub versus fake?* A fake has working simplified behaviour (an in-memory repository), a stub returns canned data and a mock verifies interactions.
- *Why `doReturn` for spies?* `when(spy.method())` calls the real method first.

**60-second answer**
Mocks for my own collaborators with strict stubbing, captors to assert arguments, verification only for outcomes that matter, spies sparingly and fakes when behaviour is simple enough to implement.

**Further reading**
- [Mockito documentation](https://javadoc.io/doc/org.mockito/mockito-core/latest/org/mockito/Mockito.html)

### Q215 [senior] Write the tests for a controller, a service and a repository: what does each layer's test look like?
qid: vector-java-215
tags: vector, testing, spring-boot, coding
objective: coding

**Start here: the concepts**
Each layer gets the smallest test that proves its own behaviour. Controllers are tested through MockMvc, services with mocks, repositories against a real database.

**What the interviewer is checking**
Executable patterns with correct annotations (see Q22 and Q160).

**How I answer it**
- Service (pure unit): `@ExtendWith(MockitoExtension.class)`; arrange mocks, call the method, assert outcome and key interactions; test business rules and exception paths without Spring.
- Controller: `@WebMvcTest(EnrollmentController.class)` with `@MockBean EnrollmentService`; `mockMvc.perform(post("/api/v1/enrollments").contentType(JSON).content(json))`, assert status, `Location` header, `jsonPath` fields and the error body for invalid input.
- Security in slice tests: `@WithMockUser` or `jwt()` post-processor; include CSRF where applicable (`csrf()` post-processor).
- Repository: `@DataJpaTest` with Testcontainers MySQL (`@AutoConfigureTestDatabase(replace = NONE)` and `@ServiceConnection` in Boot 3.1+); test derived queries, unique constraint behaviour and the generated SQL where it matters.
- Integration: one `@SpringBootTest(webEnvironment = RANDOM_PORT)` flow with `TestRestTemplate`, real database and security.
- Names describe behaviour (`rejectsDuplicateEnrollment`), one reason to fail per test, no logic in tests.
- Use test data builders instead of long constructors.

**Trade-offs and what can go wrong**
`@DataJpaTest` rolls back by default, so it does not reveal commit-time failures; use `@Commit` or a separate integration test when needed. H2 hides MySQL differences.

**Practical check**
Write a repository test that inserts the same enrolment twice and expects `DataIntegrityViolationException`.

**Follow-ups to expect**
- *Why not `@SpringBootTest` for everything?* Slow and imprecise.
- *How do you assert JSON?* `jsonPath`, `JsonContent` or JSONAssert with lenient mode for extra fields.

**60-second answer**
Plain Mockito for services, WebMvcTest with MockMvc for controllers and security, DataJpaTest with a real MySQL container for repositories and one or two full-stack tests for the critical path.

**Further reading**
- [Spring MVC Test (MockMvc)](https://docs.spring.io/spring-framework/reference/testing/mockmvc.html)

### Q216 [senior] Testcontainers and WireMock: how do you test against a real MySQL and a fake partner API without flakiness?
qid: vector-java-216
tags: vector, testing
objective: design

**Start here: the concepts**
Testcontainers starts disposable Docker containers for tests. WireMock stubs HTTP APIs so tests do not call real partners.

**What the interviewer is checking**
Reproducible integration testing with stable, fast runs.

**How I answer it**
- Testcontainers: `@Testcontainers` and `@Container static MySQLContainer<?> mysql = new MySQLContainer<>("mysql:8.0")`; with Boot 3.1+, `@ServiceConnection` wires the datasource automatically; otherwise `@DynamicPropertySource`.
- Reuse the container across test classes (singleton container pattern or `testcontainers.reuse.enable` locally) to avoid slow startup; pin image versions.
- Run Flyway migrations in the test so the schema equals production.
- WireMock: stub `GET /partner/learners/42` returning JSON, simulate faults (`withFixedDelay`, `Fault.CONNECTION_RESET_BY_PEER`), and verify requests received; scenarios model stateful retries (fail twice then succeed).
- Avoid flakiness: no fixed sleeps; use Awaitility for asynchronous assertions with a timeout; inject a `Clock`; random ports; clean data per test.
- CI needs Docker available; Testcontainers Cloud or a Docker-in-Docker setup if not.
- Keep the number of integration tests small and meaningful.

**Trade-offs and what can go wrong**
Containers lengthen CI time and need Docker permissions. Shared mutable database state across tests causes order-dependent failures.

**Practical check**
Test a retry policy against a WireMock scenario that returns 503 twice then 200 and assert three requests.

**Follow-ups to expect**
- *H2 or Testcontainers?* Testcontainers when behaviour must match MySQL.
- *How do you test timeouts?* WireMock delay greater than the client's read timeout.

**60-second answer**
Disposable containers pinned to production versions with Flyway-created schema, WireMock for partner behaviour including faults, Awaitility instead of sleeps and a small number of focused integration tests.

**Further reading**
- [Testcontainers for Java](https://java.testcontainers.org/)

### Q217 [senior] Characterisation and regression tests for legacy code before you change it.
qid: vector-java-217
tags: vector, testing, migration
objective: design

**Start here: the concepts**
A characterisation test records what the code does today, right or wrong, so you can change it without changing behaviour by accident.

**What the interviewer is checking**
Safe modernisation technique (links to REST API rewriting and upgrades).

**How I answer it**
- Identify seams: the public API (HTTP endpoints, service methods) as the contract that must not change.
- Golden master: send a representative set of requests to the old system (or a production-like copy), save responses, status codes and relevant headers; replay against the new implementation and diff.
- Normalise volatile fields (timestamps, IDs, ordering) before comparing.
- For methods without tests, call them with a range of inputs and assert current output; where behaviour looks wrong, note it as a known issue rather than silently fixing.
- Use approval testing tools (ApprovalTests) or JSON snapshots for large payloads.
- Combine with coverage (JaCoCo) to find untested branches and add cases there.
- Run the same suite against both versions during a strangler-style migration and in CI before each release.
- Add performance baselines (latency of key endpoints) to the same harness.

**Trade-offs and what can go wrong**
Golden masters encode bugs; decide explicitly which differences are acceptable. Test data must not contain real personal data.

**Practical check**
Record 20 requests against a sample endpoint, replay against a rewritten version and review the diff list.

**Follow-ups to expect**
- *Characterisation versus unit tests?* Characterisation locks existing behaviour; unit tests specify intended behaviour.
- *What if outputs are non-deterministic?* Control the clock and random sources or normalise.

**60-second answer**
Before changing legacy code I capture its observable behaviour with golden-master replays and characterisation tests, normalise volatile fields, add coverage-guided cases and run the suite against old and new until differences are understood.

**Further reading**
- [Characterization tests (Feathers)](https://michaelfeathers.silvrback.com/characterization-testing)

### Q218 [senior] JUnit 5 parameterised tests and testing exceptions: show the patterns for validation rules.
qid: vector-java-218
tags: vector, testing, coding
objective: coding

**Start here: the concepts**
Parameterised tests run one test with many inputs. `assertThrows` captures an expected exception for further assertions.

**What the interviewer is checking**
Fluency with the common JUnit 5 constructs.

**How I answer it**
- `@ParameterizedTest` with `@ValueSource`, `@CsvSource`, `@MethodSource`, `@EnumSource` or `@NullAndEmptySource` supplying input and expected values.
- Example: `@CsvSource({"0,false", "1,true", "5,true", "6,false"})` for a retry-limit validator testing boundaries.
- `@DisplayName` and `{index}` or `{arguments}` placeholders keep reports readable.
- Exceptions: `var ex = assertThrows(DuplicateEnrollmentException.class, () -> service.enrol(cmd)); assertEquals("learner 7 already enrolled", ex.getMessage());`.
- Group assertions with `assertAll` so all failures are reported together.
- Time: `assertTimeoutPreemptively` has thread implications (runs in another thread, losing thread-locals); prefer designing for determinism.
- `@Nested` classes group scenarios by state ("when the course is closed").
- Test lifecycle default is per-method instances, so instance fields are not shared between tests.

**Trade-offs and what can go wrong**
Large CSV tables can hide intent; keep rows few and meaningful. Asserting on the message text makes tests brittle; prefer type and code.

**Practical check**
Test boundaries 0, 1, 5 and 6 for a permitted range of 1 to 5.

**Follow-ups to expect**
- *`@MethodSource` use?* Complex objects or generated cases.
- *Parameterised test failure display?* Each invocation reports separately.

**60-second answer**
Use ValueSource, CsvSource or MethodSource for boundary tables, assertThrows for failures, assertAll for grouped assertions and Nested classes for scenarios, keeping tests deterministic.

**Further reading**
- [Parameterized tests](https://junit.org/junit5/docs/current/user-guide/#writing-tests-parameterized-tests)

### Q219 [senior] Coverage with JaCoCo and a quality gate: what number is meaningful and what is not?
qid: vector-java-219
tags: vector, testing, quality
objective: concept

**Start here: the concepts**
Coverage measures which code ran during tests, not whether it was verified. It reveals untested areas but cannot prove correctness.

**What the interviewer is checking**
A balanced view and practical tool configuration.

**How I answer it**
- JaCoCo instruments bytecode via a Java agent; the Gradle `jacoco` plugin produces an XML report that SonarQube reads; `jacocoTestCoverageVerification` enforces minimum rules.
- Metrics: line, branch, method, class and complexity coverage; branch coverage is more telling than line coverage.
- A sensible gate: apply to new code (for example 80% on changed lines) rather than a single global number, to avoid gaming and to improve steadily.
- Exclude generated code, configuration classes and trivial DTOs deliberately and visibly.
- Assertion-free tests inflate coverage; use mutation testing (PIT) occasionally to check test strength.
- Combine unit and integration coverage reports for a true picture.
- Review coverage diff in pull requests to find untested branches in changed code.

**Trade-offs and what can go wrong**
A hard 100% rule produces meaningless tests. Low coverage in critical modules (security, money) is a risk even if the overall number looks good.

**Practical check**
Delete the assertions from a test and observe that coverage stays the same, then add a PIT run to see surviving mutants.

**Follow-ups to expect**
- *Why new-code coverage?* It improves legacy projects without demanding an impossible baseline.
- *Does JaCoCo work with Java 21?* Use a recent JaCoCo version; verify the compatibility matrix.

**60-second answer**
JaCoCo shows what ran, so I use branch coverage on new code as a gate, exclude generated code explicitly, and treat mutation testing and review as the check on test quality.

**Further reading**
- [JaCoCo documentation](https://www.jacoco.org/jacoco/trunk/doc/)

### Q220 [senior] How would you test security, transactions and error handling together in one integration test?
qid: vector-java-220
tags: vector, testing, security, transactions
objective: design

**Start here: the concepts**
Cross-cutting behaviours are easiest to break and to forget. Test them at the boundary where they act.

**What the interviewer is checking**
Whether you know the pitfalls of test-managed transactions.

**How I answer it**
- Security: call the endpoint without a token (401), with insufficient scope (403) and with a token for another tenant (404); use `SecurityMockMvcRequestPostProcessors.jwt()`.
- Transactions: a test annotated `@Transactional` wraps everything in one outer transaction that rolls back, which hides commit-time behaviour and can mask `REQUIRES_NEW`; for transaction semantics use a non-transactional test and clean data in `@AfterEach`.
- Rollback proof: call a service method that throws midway and verify via a separate transaction (or repository call outside) that no partial data persisted.
- `REQUIRES_NEW` audit: assert the audit row exists after the outer failure.
- Error contract: assert the error body shape and that it contains a trace ID but no stack trace or SQL (Q101).
- Concurrency: use an `ExecutorService` and a latch to fire simultaneous requests and assert no duplicates thanks to the unique constraint.
- Keep these tests few, using Testcontainers for MySQL.

**Trade-offs and what can go wrong**
Non-transactional tests need explicit cleanup, which slows them down. Test order dependence arises if cleanup is skipped.

**Practical check**
Write a test where the second step fails and assert the first step's row is absent; then change the exception to a checked one and see the row persist.

**Follow-ups to expect**
- *Why can `@Transactional` tests give false confidence?* The test transaction hides flush and commit behaviour.
- *How do you test `@Async`?* Awaitility or a synchronous test executor.

**60-second answer**
Security tests assert 401, 403 and cross-tenant 404, transaction tests run without the test-managed transaction and verify state from outside, error tests assert the contract, and concurrency tests rely on unique constraints.

**Further reading**
- [Spring test transaction management](https://docs.spring.io/spring-framework/reference/testing/testcontext-framework/tx.html)
