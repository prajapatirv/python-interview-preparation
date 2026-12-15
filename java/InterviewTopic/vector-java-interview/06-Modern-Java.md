# Module 06 — Java 8/11/17/21 modern Java (P0)

Hypothetical interview exercises with version labels. Documentation: [Java SE 21 language updates](https://docs.oracle.com/en/java/javase/21/language/index.html) · [OpenJDK JEP index](https://openjdk.org/jeps/0).

### Q106 [senior] Map, flatMap, reduce and collect: explain each with a nested employee example.
qid: vector-java-106
tags: vector, streams, modern-java
objective: concept

**Start here: the concepts**
`map` transforms each element one-to-one, `flatMap` transforms each element to a stream and concatenates them, `reduce` folds to one value and `collect` accumulates into a mutable container.

**What the interviewer is checking**
Whether you understand laziness, terminal operations and when each shape is right.

**How I answer it**
- Streams are lazy: intermediate operations (`filter`, `map`, `sorted`) build a pipeline; nothing runs until a terminal operation (`collect`, `count`, `forEach`).
- Departments each hold a list of employees: `departments.stream().flatMap(d -> d.employees().stream())` yields one stream of employees; `map` would yield a stream of lists.
- `reduce(0, Integer::sum)` for immutable folding; the accumulator must be associative and the identity neutral.
- `collect(Collectors.groupingBy(...))` is a mutable reduction and is the right tool for building maps and lists.
- Primitive streams (`mapToInt`, `IntStream.sum`) avoid boxing.
- Short-circuiting (`findFirst`, `anyMatch`, `limit`) stops early.
- A stream can be consumed once; reuse throws `IllegalStateException`.

**Trade-offs and what can go wrong**
Side effects inside `map` or `peek` are a smell. Streams do not improve performance by themselves and can be harder to debug than a simple loop.

**Practical check**
Count distinct learners across departments with `flatMap` plus `map(Employee::id)` plus `distinct().count()`; compare with `Q8`'s nested-key approach.

**Follow-ups to expect**
- *`reduce` versus `collect` for a StringBuilder?* `collect` because the container is mutable.
- *Is `forEach` the same as a for loop?* In parallel streams ordering and thread are not guaranteed.

**60-second answer**
map is one-to-one, flatMap flattens nested collections, reduce folds with an associative operator and collect does mutable reduction. Streams are lazy until a terminal operation, and single-use.

**Further reading**
- [java.util.stream package](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/package-summary.html)

### Q107 [senior] Collectors: groupingBy, partitioningBy, toMap and the duplicate-key trap.
qid: vector-java-107
tags: vector, streams, modern-java
objective: coding

**Start here: the concepts**
Collectors describe how to accumulate stream elements. The downstream collector shapes what each group holds.

**What the interviewer is checking**
Fluency with the employee, course and order exercises that interviewers commonly use.

**How I answer it**
- `groupingBy(Employee::dept)` gives `Map<String, List<Employee>>`; add a downstream: `counting()`, `summingInt`, `averagingDouble`, `mapping(Employee::name, toList())`, `maxBy`.
- `partitioningBy(e -> e.salary() > 100_000)` always yields both `true` and `false` keys.
- `toMap(keyFn, valueFn)` throws `IllegalStateException` on duplicate keys; supply a merge function (`(a, b) -> a`) and a map supplier for ordering.
- `Collectors.toUnmodifiableList()` or `Stream.toList()` (Java 16+) for read-only results.
- `joining(", ", "[", "]")` for strings; `teeing` (Java 12+) to compute two results in one pass.
- `flatMapping` and `filtering` are downstream-specific variants (Java 9+).
- `groupingByConcurrent` for parallel streams over a concurrent map.

**Trade-offs and what can go wrong**
`groupingBy` on a null key throws `NullPointerException`. Very large groupings consume memory; do heavy aggregation in the database.

**Practical check**
Total order amount per customer, with customers ordered by name using `TreeMap::new`, and a test with a duplicate customer key in `toMap`.

**Follow-ups to expect**
- *Order of keys in groupingBy?* A HashMap by default, so unspecified.
- *Average of empty group?* Groups exist only when elements exist.

**60-second answer**
groupingBy with a downstream collector for per-group aggregates, partitioningBy for a true/false split, toMap with a merge function to avoid duplicate-key failures, and TreeMap or LinkedHashMap when order matters.

**Further reading**
- [Collectors](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Collectors.html)

### Q108 [senior] Optional: correct use, misuse and what you would flag in review.
qid: vector-java-108
tags: vector, modern-java
objective: concept

**Start here: the concepts**
`Optional<T>` models a return value that may be absent. It is not a general-purpose null replacement for fields or parameters.

**What the interviewer is checking**
Taste and API-design judgement.

**How I answer it**
- Good: return type for lookups (`Optional<Learner> findById`).
- Avoid as a field, a method parameter or in collections (return an empty collection instead of an `Optional<List<T>>`).
- Use `map`, `flatMap`, `filter`, `orElse`, `orElseGet`, `orElseThrow`, `ifPresentOrElse`; avoid `isPresent()` followed by `get()`.
- `orElse(expensive())` evaluates the argument always; use `orElseGet(() -> expensive())`.
- `Optional.of(null)` throws; `ofNullable` handles null.
- Not serializable; Jackson needs a module for it; JPA entities should not have Optional fields.
- `Optional.stream()` (Java 9+) helps flatten in streams.

**Trade-offs and what can go wrong**
Calling `get()` without checking reintroduces `NoSuchElementException`; `orElseThrow` states intent. Optional adds an allocation, rarely relevant outside hot loops.

**Practical check**
Refactor a nested null-check chain `a.getB().getC()` into `Optional.ofNullable(a).map(A::b).map(B::c).orElse(default)` and test each null position.

**Follow-ups to expect**
- *Why shouldn't parameters be Optional?* Callers must wrap values, and null can still be passed.
- *Is `Optional` a monad?* Close enough in practice for map and flatMap; don't over-explain.

**60-second answer**
Use Optional as a return type for might-be-absent results, chain with map and orElseThrow, prefer orElseGet for costly defaults, and avoid it for fields, parameters and collections.

**Further reading**
- [Optional API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Optional.html)

### Q109 [senior] Records, sealed classes and pattern matching (Java 17/21): what are they and how would you use them in a domain model?
qid: vector-java-109
tags: vector, modern-java
objective: concept

**Start here: the concepts**
Records are transparent immutable data carriers. Sealed types restrict which classes may implement them. Pattern matching tests and destructures types concisely.

**What the interviewer is checking**
Version precision (final in 16, 17 and 21) and sensible application.

**How I answer it**
- Records (final in Java 16): `record Money(BigDecimal amount, String currency)` generates constructor, accessors, `equals`, `hashCode`, `toString`; compact constructors validate.
- Sealed (final in 17): `sealed interface Result permits Success, Failure` lets the compiler know all subtypes.
- `instanceof` patterns (final in 16): `if (o instanceof Learner l && l.active())`.
- Switch pattern matching (final in 21) with record patterns (final in 21) and exhaustiveness: `switch (result) { case Success s -> ...; case Failure f -> ...; }` no default needed for sealed hierarchies.
- Use for DTOs, events, value objects and result types; records can implement interfaces but cannot extend classes.
- Jackson 2.12+ supports records; JPA entities cannot be records (they need a no-arg constructor and mutability), but projections and embeddables can use them with care.

**Trade-offs and what can go wrong**
Records' arrays and lists are shallow; add defensive copies. Adding a new subtype to a sealed hierarchy breaks exhaustive switches at compile time, which is the intended safety.

**Practical check**
Model `PaymentResult` as sealed with two records and write a switch that fails to compile when a third subtype is added without handling.

**Follow-ups to expect**
- *Do records replace Lombok?* For simple data carriers largely yes, not for mutable classes or builders.
- *What is a guarded pattern?* `case Success s when s.amount() > 0 ->` in Java 21.

**60-second answer**
Records for immutable data, sealed interfaces for closed hierarchies and pattern-matching switches that the compiler checks for exhaustiveness. I mention the versions in which each became final.

**Further reading**
- [JEP 440 record patterns and JEP 441 switch patterns](https://openjdk.org/jeps/441)

### Q110 [senior] Java 8 to 21 feature timeline: which features would you cite for 11, 17 and 21?
qid: vector-java-110
tags: vector, modern-java, migration
objective: concept

**Start here: the concepts**
Long-term support releases (8, 11, 17, 21) are the usual enterprise targets. Each non-LTS release in between previews features that stabilise later.

**What the interviewer is checking**
Accurate recall and the ability to connect features to migration benefits.

**How I answer it**
- Java 8: lambdas, streams, `Optional`, `java.time`, default methods, `CompletableFuture`.
- Java 9: modules (JPMS), `List.of`, private interface methods, `Flow`.
- Java 10/11: `var` (10), `String` helpers (`isBlank`, `lines`, `strip`, `repeat`), `java.net.http.HttpClient` (standardised), single-file source launch; removal of Java EE and CORBA modules from the JDK.
- Java 12-16: switch expressions (14), text blocks (15), records and `instanceof` patterns (16), `Stream.toList()`.
- Java 17 (LTS): sealed classes, strong encapsulation of JDK internals by default, `RandomGenerator`, removal of the experimental AOT and JIT compiler, deprecation of the SecurityManager.
- Java 21 (LTS): virtual threads, record patterns, pattern-matching switch, sequenced collections, generational ZGC.
- Spring Boot 3 requires Java 17+; Spring Framework 6 likewise.

**Trade-offs and what can go wrong**
Newer syntax is only useful if teammates and tools (Sonar, IDEs, formatters) support it. Preview features are not for production.

**Practical check**
Write a one-page table of "feature, version, interview line" and check every row against the OpenJDK release notes.

**Follow-ups to expect**
- *Which release removed Java EE modules?* Java 11 (JAXB, JAX-WS and others), a common Java 8 to 11 break.
- *Is Java 22+ relevant?* Treat later releases as optional awareness, with verified compatibility.

**60-second answer**
Eight gave lambdas and streams, eleven the HTTP client and modular JDK without Java EE, seventeen records, sealed types and strong encapsulation, twenty-one virtual threads and pattern switches. Boot 3 needs 17 or later.

**Further reading**
- [JDK release notes](https://www.oracle.com/java/technologies/javase/jdk-relnotes-index.html)

### Q111 [senior] `java.time` versus `Date` and `Calendar`: how do you store and compare deadlines safely across time zones?
qid: vector-java-111
tags: vector, modern-java, dates
objective: design

**Start here: the concepts**
`java.time` types are immutable and distinguish an instant on the timeline from a local date or a zoned date-time.

**What the interviewer is checking**
Domain correctness for deadlines and compliance dates, a plausible area in training and compliance products.

**How I answer it**
- Store moments as `Instant` (UTC) in the database (`TIMESTAMP` or `DATETIME` interpreted as UTC) and convert at the edges using `ZoneId`.
- A "due on March 31" deadline is a calendar rule: store `LocalDate` plus the organisation's time zone, then derive the end-of-day instant with `ZonedDateTime` so DST changes are handled.
- Use `Duration` for time-based amounts and `Period` for date-based amounts.
- `DateTimeFormatter` is thread-safe and immutable, unlike `SimpleDateFormat`.
- Inject a `Clock` into services so tests control "now".
- MySQL: `DATETIME` has no zone; `TIMESTAMP` converts to UTC based on session zone; be explicit about driver and server time-zone settings.
- Jackson: register `JavaTimeModule` and write ISO-8601 strings, not epoch numbers, unless the contract says otherwise.

**Trade-offs and what can go wrong**
Using `LocalDateTime` for events loses the zone and creates off-by-hours bugs. DST gaps and overlaps make some local times invalid or ambiguous.

**Practical check**
Compute "end of 31 March in Europe/London" and in `America/New_York` as instants and confirm they differ; test a DST-transition day with a fixed `Clock`.

**Follow-ups to expect**
- *Why inject a Clock?* Deterministic tests and no `Instant.now()` scattered through code.
- *Which type for a birthday?* `LocalDate`, since it has no time or zone.

**60-second answer**
Instants for moments, LocalDate plus ZoneId for calendar deadlines, Duration and Period for amounts, formatter objects that are thread-safe and a Clock injected for testing. I avoid Date, Calendar and LocalDateTime for events.

**Further reading**
- [Date Time (Java Tutorials)](https://docs.oracle.com/javase/tutorial/datetime/index.html)

### Q112 [senior] `var`, switch expressions and text blocks: show where each helps and where it hurts.
qid: vector-java-112
tags: vector, modern-java
objective: concept

**Start here: the concepts**
Three small language features reduce boilerplate: local type inference (Java 10), switch expressions (14) and text blocks (15).

**What the interviewer is checking**
Taste and exact semantics rather than a list.

**How I answer it**
- `var` infers a local variable's static type from its initialiser; it is not dynamic typing. Allowed for locals and loop variables, not for fields, parameters or return types.
- Helps with long generic types; hurts when the type is not obvious from the right side (`var result = service.process();`).
- Switch expression: `String label = switch (status) { case ACTIVE -> "A"; case SUSPENDED -> "S"; };` returns a value, has no fall-through with `->`, and must be exhaustive (the compiler checks enums).
- `yield` returns a value from a block branch.
- Text blocks (`"""`) preserve multi-line SQL or JSON, strip incidental indentation and support escapes such as `\` at line end.
- For SQL, text blocks help readability but not safety; still use bind parameters.

**Trade-offs and what can go wrong**
Overusing `var` hurts readability in reviews. A switch over an enum without a default compiles today but throws `MatchException` at runtime after a library adds a constant only if compiled separately; recompile with exhaustiveness checks.

**Practical check**
Convert a nine-case if/else chain over an enum into a switch expression and confirm that deleting a case produces a compile error.

**Follow-ups to expect**
- *Can `var` hold a lambda?* No; there is no target type.
- *Are text blocks interpolated?* No; use `formatted()` or `String.format`.

**60-second answer**
var is compile-time inference for locals, switch expressions are exhaustive value-returning replacements for old switches and text blocks make multi-line literals readable. I use each where it removes noise, not where it hides types.

**Further reading**
- [Switch expressions](https://docs.oracle.com/en/java/javase/21/language/switch-expressions-and-statements.html)

### Q113 [senior] Functional interfaces and method references: write a reusable validator pipeline.
qid: vector-java-113
tags: vector, modern-java, coding
objective: coding

**Start here: the concepts**
A functional interface has one abstract method, which lets a lambda or method reference implement it. `java.util.function` provides `Predicate`, `Function`, `Supplier`, `Consumer`, `BiFunction` and primitive variants.

**What the interviewer is checking**
Composition skills and knowing the four method-reference kinds.

**How I answer it**
- Define `Predicate<Enrollment>` rules: `notClosed`, `hasSeat`, `notDuplicate`, composed with `and`, `or`, `negate`.
- A more informative design: `interface Rule { Optional<String> check(Enrollment e); }` collecting all failures into a list for a single validation response.
- Method references: static (`Integer::parseInt`), bound instance (`logger::info`), unbound instance (`String::length`) and constructor (`ArrayList::new`).
- Custom functional interface with `@FunctionalInterface` documents intent and the compiler enforces it.
- `Function.andThen` and `compose` for pipelines; `Supplier` for lazy values; `UnaryOperator` and `BinaryOperator` for same-type functions.
- Capturing variables must be effectively final; mutate through an `AtomicInteger` or restructure.

**Trade-offs and what can go wrong**
Long lambdas hurt stack traces and readability; extract named methods. Checked exceptions need adapters.

**Practical check**
Create three rules, run them against an invalid enrollment and assert all three messages are returned, not just the first.

**Follow-ups to expect**
- *Why must captured locals be effectively final?* Lambdas capture values, not variables, avoiding visibility problems.
- *Difference between `Function` and `UnaryOperator`?* The latter fixes input and output to the same type.

**60-second answer**
I model rules as functional interfaces, compose them with and/or or collect messages for a full report, and use method references where they read better. Captured variables stay effectively final.

**Further reading**
- [java.util.function](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/function/package-summary.html)

### Q114 [senior] What changed for the HTTP client and modules between Java 8 and 11, and how does it affect a migration?
qid: vector-java-114
tags: vector, modern-java, migration
objective: concept

**Start here: the concepts**
Java 9 introduced the module system and Java 11 standardised `java.net.http.HttpClient` while removing Java EE-related modules from the JDK.

**What the interviewer is checking**
Concrete migration breakages rather than a generic "upgrade".

**How I answer it**
- `HttpClient` (Java 11): immutable, supports HTTP/2, synchronous `send` and asynchronous `sendAsync`; builder-configured timeouts; replaces `HttpURLConnection` for new code.
- Removed in 11: JAXB (`javax.xml.bind`), JAX-WS, `javax.activation`, CORBA, and `javax.annotation`. Add explicit Maven or Gradle dependencies (Jakarta equivalents) when you still need them.
- Java 9+: illegal reflective access warnings; Java 16 and 17 denied it by default, causing `InaccessibleObjectException` in older libraries (fix by upgrading, or `--add-opens` temporarily).
- `sun.misc.Unsafe` and other internals are encapsulated; check libraries for use.
- Class loader changes: the system class loader is no longer a `URLClassLoader`; casts in legacy code break.
- Build tooling: Gradle and Maven plugin versions must support the target JDK.

**Trade-offs and what can go wrong**
Using `--add-opens` leaves hidden debt; track each flag to its owning library and remove it after upgrading. Module-info is optional for applications.

**Practical check**
Compile a small class that imports `javax.xml.bind` with JDK 8 and JDK 17 and see the failure; add the dependency to repair it.

**Follow-ups to expect**
- *How do you find internal API usage?* The `jdeps --jdk-internals` tool.
- *Is JPMS needed for Spring apps?* No; most Spring apps stay on the classpath.

**60-second answer**
Java 11 gives a standard HTTP client but drops Java EE modules, so JAXB and annotations need explicit dependencies. Java 17 enforces encapsulation, so old libraries break until upgraded. I run jdeps early.

**Further reading**
- [jdeps tool](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jdeps.html)

### Q115 [senior] Exercise: from orders, find the top three customers by total spend in the last 30 days, in one stream pipeline.
qid: vector-java-115
tags: vector, streams, coding
objective: coding

**Start here: the concepts**
Filter by time, group by customer, sum amounts with an exact numeric type, then sort and limit.

**What the interviewer is checking**
Correct numeric types, determinism and testability (clock injection).

**How I answer it**
- Inject a `Clock` and compute `cutoff = clock.instant().minus(30, ChronoUnit.DAYS)`.
- `orders.stream().filter(o -> !o.placedAt().isBefore(cutoff))` (decide whether the boundary is inclusive and document it).
- `collect(groupingBy(Order::customerId, reducing(BigDecimal.ZERO, Order::amount, BigDecimal::add)))`.
- Then `entrySet().stream().sorted(Map.Entry.<String, BigDecimal>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey())).limit(3)`.
- The key tie-breaker makes output deterministic.
- Edge cases: no orders, fewer than three customers, cancelled orders, currency mismatch (reject or group by currency).
- Complexity O(n + m log m) for m customers; for large n do this in SQL with `GROUP BY` and `ORDER BY ... LIMIT 3` and an index on the date.

**Trade-offs and what can go wrong**
`double` totals create rounding discrepancies. Parallelising a small stream is slower.

**Practical check**
Test with a fixed clock, a tie in totals and an order exactly on the cutoff.

**Follow-ups to expect**
- *Which is better, stream or SQL?* SQL when the data lives in the database and is large; streams for in-memory results.
- *How would you page the full ranking?* Keyset pagination on (total, id).

**60-second answer**
Filter on an injected-clock cutoff, group and sum with BigDecimal, sort by total descending with a name tie-breaker and limit three. For large data I'd use GROUP BY with an index.

**Further reading**
- [Collectors.reducing](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Collectors.html#reducing(U,java.util.function.Function,java.util.function.BinaryOperator))
