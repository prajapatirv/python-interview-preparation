# Module 01 — Core Java and OOP (P0)

Hypothetical interview exercises. Version labels: Java 8 / 11 / 17 / 21. Documentation: [Java SE 21 API](https://docs.oracle.com/en/java/javase/21/docs/api/index.html) · [Java Language Specification](https://docs.oracle.com/javase/specs/jls/se21/html/index.html).

### Q30 [senior] Is Java pass-by-value or pass-by-reference? Prove it with a method that "changes" a learner.
qid: vector-java-030
tags: vector, core-java
objective: concept

**Start here: the concepts**
Java passes everything by value. For an object, the value copied into the parameter is the reference. The callee gets its own copy of the pointer, aimed at the same object.

**What the interviewer is checking**
Whether you can separate "mutating the shared object" from "re-pointing a local variable", which is the root of many aliasing bugs in service code.

**How I answer it**
- Primitive argument: the callee receives a copy of the number; reassigning it never touches the caller.
- Reference argument: the callee receives a copy of the reference. `learner.setName("X")` follows the copy to the shared object, so the caller sees the change.
- `learner = new Learner("Y")` inside the method rebinds only the local copy; the caller's variable still points to the old object.
- So the swap-two-objects trick fails: you can swap fields inside two objects, never the caller's variables.
- In a service this matters when a method receives a mutable DTO or list: callers and callee share one object unless someone copies it.

**Trade-offs and what can go wrong**
Mutating a parameter is a hidden side effect. Prefer returning a new value or taking an immutable type. Passing a mutable collection into a long-lived object without copying lets the caller change it later (see Q1 and Q26).

**Practical check**
Write `void rename(Learner l) { l.setName("A"); l = new Learner("B"); }`. Call it and print the name. It prints "A": the mutation reached the shared object, the reassignment did not.

**Follow-ups to expect**
- *Does `final` on a parameter stop mutation?* No. It stops re-assignment of the parameter variable only; the object can still change.
- *How do you make the callee safe?* Pass an immutable type, a defensive copy, or an unmodifiable snapshot, and document the ownership rule.

**60-second answer**
Java is always pass-by-value. With objects the value is a reference, so the callee can mutate the shared object but cannot repoint the caller's variable. I make hand-offs safe by passing immutable values or copies.

**Further reading**
- [JLS 8.4.1 — formal parameters](https://docs.oracle.com/javase/specs/jls/se21/html/jls-8.html#jls-8.4.1)

### Q31 [senior] Why must equals and hashCode be overridden together, and what breaks if only one is?
qid: vector-java-031
tags: vector, core-java
objective: concept

**Start here: the concepts**
Hash-based collections use `hashCode` to choose a bucket and `equals` to confirm identity inside it. The contract ties them: equal objects must have equal hash codes.

**What the interviewer is checking**
Do you know the five `equals` properties (reflexive, symmetric, transitive, consistent, non-null) and the one-way hash rule, and can you spot the bug in a real key class?

**How I answer it**
- Override `equals` only: two equal keys can hash differently, land in different buckets, and a `HashSet` stores duplicates.
- Override `hashCode` only: hashes match but `equals` is identity-based, so lookups miss.
- Use the same immutable fields in both. Include tenant when learner IDs are tenant-local.
- Unequal objects may share a hash (collision); that costs speed, not correctness.
- Use `Objects.equals` and `Objects.hash`, or a `record`, which generates both from its components.
- Subclass trap: `equals` using `instanceof` versus `getClass()` changes symmetry when subclasses add fields. For value types make the class `final` or a record.

**Trade-offs and what can go wrong**
Mutable fields in the hash make entries unreachable after mutation. A `hashCode` returning a constant is legal but turns O(1) into O(n) or O(log n) with tree bins. JPA entities need care: using a generated ID that is null before persist changes the hash across `persist`.

**Practical check**
Create `Key(tenant, learner, course)` with only `equals`. Add two equal instances to a `HashSet`; size may be 2. Add `hashCode`; size becomes 1. Mutate a field after insertion and show `contains` fails.

**Follow-ups to expect**
- *What does `Objects.hash` cost?* It allocates a varargs array; fine for business code, avoid in a hot path.
- *Should entities use all fields?* Prefer a stable business key or the ID once assigned; document the choice.

**60-second answer**
Collections hash first, compare second, so equal objects must hash equally. I derive both methods from the same immutable identity fields, usually through a record, and never put mutable fields in a key.

**Further reading**
- [Object.equals and hashCode](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Object.html)

### Q32 [senior] Explain the String pool, immutability and why `new String("a") == "a"` is false.
qid: vector-java-032
tags: vector, core-java
objective: concept

**Start here: the concepts**
String literals are interned in a shared pool. A `String` object is immutable: its characters never change after construction.

**What the interviewer is checking**
Understanding of identity versus equality, and why immutability makes strings safe as keys, cache entries and security parameters.

**How I answer it**
- `"a"` as a literal resolves to one pooled instance, so `"a" == "a"` is true.
- `new String("a")` always creates a new object on the heap, so `==` against the literal is false; `equals` is true.
- `intern()` returns the pooled instance. Since Java 7 the pool lives on the heap, not PermGen.
- Immutability gives: hash code cacheable after the first call, thread safety without locks, safe use as map keys, and safe sharing of pooled instances.
- Concatenating in a loop creates many temporaries. The compiler turns constant expressions into constants and (Java 9+) uses `invokedynamic` for runtime concatenation, but loops still benefit from `StringBuilder`.
- Compare with `equals` or `equalsIgnoreCase`; never `==`.

**Trade-offs and what can go wrong**
Passwords in `String` linger in memory until collected, so security APIs use `char[]`. Aggressive `intern()` of unbounded input can pressure the pool. Java 9+ compact strings store Latin-1 text in a byte array, reducing memory.

**Practical check**
Print `s1 == s2`, `s1.equals(s2)` and `s1 == s2.intern()` for a literal and a `new String`. Then build a 100,000-item string in a loop with `+=` and with `StringBuilder` and compare elapsed time.

**Follow-ups to expect**
- *StringBuilder versus StringBuffer?* Same API; StringBuffer synchronizes each method. Prefer StringBuilder; a shared mutable buffer needs real design, not per-method locks.
- *Is `substring` a copy?* Since Java 7u6 yes; it no longer shares the backing array.

**60-second answer**
Literals share a pooled instance; `new` makes a distinct object, so `==` differs while `equals` agrees. Strings are immutable, which makes them hash-friendly, thread-safe and cacheable. I compare with `equals` and build large text with StringBuilder.

**Further reading**
- [String API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/String.html)

### Q33 [senior] Abstract class or interface for a new `NotificationChannel` abstraction?
qid: vector-java-033
tags: vector, core-java
objective: comparison

**Start here: the concepts**
An interface defines a capability contract a class can adopt alongside others. An abstract class shares state and partial implementation within one inheritance line.

**What the interviewer is checking**
Design judgment, not a memorised table: can you choose by what varies and what is shared?

**How I answer it**
- Start from the contract: `interface NotificationChannel { Receipt send(Message m); }` lets email, SMS and push implement it independently and be injected by type.
- Add an abstract base only when channels share real state or a template method (validation, retry, metrics) that you do not want repeated.
- Since Java 8 interfaces may have `default` and `static` methods; Java 9 added `private` methods. They cannot hold instance state.
- A class may implement many interfaces but extend one class, so interface-first keeps options open.
- Java 17 sealed interfaces let you declare a closed set of implementations when exhaustiveness matters.
- Common combination: interface for the contract plus an abstract skeleton (like `AbstractList`) for convenience.

**Trade-offs and what can go wrong**
Default methods can create diamond conflicts that must be resolved explicitly. Abstract classes tempt deep hierarchies; prefer composition (a retry decorator around any channel).

**Practical check**
Implement the interface twice, then add a `RetryingChannel` that wraps any `NotificationChannel`. Notice the wrapper needs no shared superclass.

**Follow-ups to expect**
- *Can an interface have a constructor?* No; it has no instance state.
- *Which wins when a class and a default method conflict?* The class method wins; two conflicting defaults force the implementer to override.

**60-second answer**
I define the contract as an interface, because capabilities compose and Spring injects by type. I add an abstract base only for genuinely shared state or a template method, and I favour decorators over deep inheritance.

**Further reading**
- [Interfaces (Java Tutorials)](https://docs.oracle.com/javase/tutorial/java/IandI/index.html)

### Q34 [senior] Overloading versus overriding: which is chosen at compile time and which at runtime?
qid: vector-java-034
tags: vector, core-java
objective: concept

**Start here: the concepts**
Overloading picks a method by the compile-time argument types. Overriding picks an implementation by the runtime class of the receiver.

**What the interviewer is checking**
Output-prediction fluency with `Object` versus `String` overloads, `null` arguments and covariant returns.

**How I answer it**
- Overload resolution uses the declared (static) types of arguments: `print(Object o)` versus `print(String s)` with `Object x = "hi"` calls the `Object` version.
- Overriding dispatches virtually on the actual object: `Animal a = new Dog(); a.sound()` calls `Dog.sound()`.
- Fields and `static` methods are not virtual; they are hidden, resolved by the declared type.
- An override cannot narrow access, cannot throw broader checked exceptions, and may return a covariant (subtype) result. Use `@Override` so the compiler checks the signature.
- Resolution order for overloads: exact match, then widening, then boxing, then varargs.
- `print(null)` with `Object` and `String` overloads chooses the most specific, `String`; with unrelated types it is ambiguous.

**Trade-offs and what can go wrong**
Overloads that differ only by boxing or varargs confuse readers and callers. A subtle bug is writing `equals(Learner other)` (an overload) instead of `equals(Object other)` (an override); `@Override` catches it.

**Practical check**
Write `print(Object)` and `print(String)`; call with `"a"`, `(Object) "a"` and `null`. Predict, then run.

**Follow-ups to expect**
- *Can you override a `private` or `static` method?* No; a same-signature method in a subclass is a new or hiding method.
- *What is covariant return?* An override may return a subtype of the parent's return type.

**60-second answer**
Overloads are bound at compile time from static types; overrides are dispatched at runtime from the object's real class. Fields and statics are hidden, not overridden. I always use `@Override` to catch signature mistakes.

**Further reading**
- [JLS 15.12 — method invocation](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.12)

### Q35 [senior] How do you build a truly immutable class that holds a list and a date?
qid: vector-java-035
tags: vector, core-java
objective: coding

**Start here: the concepts**
Immutability means no observable state change after construction. Final fields are necessary but not sufficient when a field refers to a mutable object.

**What the interviewer is checking**
Defensive copying on the way in and the way out, and awareness of records and `java.time`.

**How I answer it**
- Make the class `final` (or a record), fields `private final`, no setters.
- Copy mutable inputs in the constructor: `this.tags = List.copyOf(tags)`; never store the caller's list.
- Never return an internal mutable collection; return the immutable copy, or an unmodifiable view of a private copy.
- Use `java.time` types (`Instant`, `LocalDate`), which are immutable, instead of `java.util.Date`, which is mutable.
- Element types must be immutable too, otherwise the "immutable" list still holds changeable objects.
- Records give shallow immutability: a compact constructor must add the copy.
- Safe publication: final fields are visible to other threads after construction without extra synchronization.

**Trade-offs and what can go wrong**
Copies cost time and memory; fine for small values, consider persistent structures for large ones. `List.copyOf` rejects null elements with `NullPointerException`; know that when data comes from outside. `Collections.unmodifiableList` is only a view, so later changes to the source show through.

**Practical check**
Create a `Course(String id, List<String> tags)` record with a compact constructor copying tags. Mutate the original list and assert the record is unchanged; try `course.tags().add("x")` and expect `UnsupportedOperationException`.

**Follow-ups to expect**
- *Why is `String` a good key?* It is immutable and caches its hash.
- *Is `final` field enough?* No; it freezes the reference, not the referenced object.

**60-second answer**
Final class, final private fields, copy mutable inputs, never leak internals, and prefer immutable types such as `java.time` and `List.copyOf`. A record plus a compact constructor with defensive copies is the shortest correct form.

**Further reading**
- [Immutable objects (Java Tutorials)](https://docs.oracle.com/javase/tutorial/essential/concurrency/immutable.html)

### Q36 [senior] Shallow copy, deep copy and `clone()`: what would you use instead?
qid: vector-java-036
tags: vector, core-java
objective: concept

**Start here: the concepts**
A shallow copy duplicates the object but shares its referenced children. A deep copy recursively duplicates children so the two graphs are independent.

**What the interviewer is checking**
Knowing why `Cloneable` is considered broken and what safer copy mechanisms exist.

**How I answer it**
- `Object.clone()` is `protected`, returns `Object`, requires the marker `Cloneable`, skips constructors and copies fields shallowly.
- A correct deep clone must clone each mutable child in every class of the hierarchy; one miss shares state silently.
- Preferred alternatives: a copy constructor or static factory (`Order.copyOf(o)`), a builder seeded from an existing object, or records with immutable components.
- Arrays: `arr.clone()` is shallow for object arrays; use `Arrays.copyOf` for a clean, typed copy (still shallow for elements).
- Serialization round-trip can deep copy but is slow and fragile.
- JPA entities: copying an entity with collections means creating new child instances; copying managed instances shares persistence state.

**Trade-offs and what can go wrong**
Deep copy of large graphs costs time and can loop on cycles. Copy only what must be independent; immutability avoids the problem altogether.

**Practical check**
Copy an `Order` holding a `List<Line>` using a shallow copy and mutate a line through the copy; observe the original change. Repeat with a copy constructor that copies the list and lines.

**Follow-ups to expect**
- *Why do many teams avoid `Cloneable`?* Effective Java calls out the broken contract, hidden constructor bypass and final-field problems.
- *Is `ArrayList.clone()` deep?* No, shallow.

**60-second answer**
Shallow copy shares children; deep copy duplicates them. I avoid `clone()` and use copy constructors, factories or immutable values, copying only what must be independent.

**Further reading**
- [Object.clone](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Object.html#clone())

### Q37 [senior] Explain generics, wildcards and type erasure. What is PECS?
qid: vector-java-037
tags: vector, core-java
objective: concept

**Start here: the concepts**
Generics give compile-time type safety for containers and methods. The compiler erases type arguments to their bounds, so most generic information does not exist at runtime.

**What the interviewer is checking**
Whether you understand why `List<Object>` is not a supertype of `List<String>` and can pick the right wildcard.

**How I answer it**
- Generics are invariant: `List<String>` is not a `List<Object>`, preventing heap pollution.
- `? extends T` (upper bound) is read-only in practice: you can take `T` out, not put values in. `? super T` (lower bound) is write-friendly: you can add `T`, and reads give `Object`.
- PECS: Producer Extends, Consumer Super. `Collections.copy(List<? super T> dest, List<? extends T> src)` follows it.
- Erasure: `List<String>` and `List<Integer>` share one runtime class; you cannot do `new T()`, `T[]` creation, or `instanceof List<String>`.
- Bridge methods keep overriding working after erasure.
- Reflection can recover declared generic types of fields and superclasses (the basis of `TypeReference` in Jackson).
- Raw types disable checks and cause `ClassCastException` later; avoid them.

**Trade-offs and what can go wrong**
Over-wildcarded signatures hurt readability. Use bounded type parameters (`<T extends Comparable<T>>`) where you need to call methods on T. Generic arrays and varargs need `@SafeVarargs` with care.

**Practical check**
Write `double sum(List<? extends Number> xs)` and try `xs.add(1)`; the compiler rejects it. Write `void fill(List<? super Integer> out)` and add integers.

**Follow-ups to expect**
- *Why can't I create `new T[]`?* Arrays are reified and covariant; erased T has no runtime type.
- *What is heap pollution?* A variable of a parameterized type refers to an object that is not of that type, often through raw types.

**60-second answer**
Generics are checked at compile time and erased at runtime. They are invariant; wildcards recover flexibility: extends for producers, super for consumers. Erasure explains why I cannot instantiate T or test `instanceof List<String>`.

**Further reading**
- [Generics (Java Tutorials)](https://docs.oracle.com/javase/tutorial/java/generics/index.html)

### Q38 [senior] When would you use Comparable versus Comparator, and how do you rank employees by salary then name?
qid: vector-java-038
tags: vector, core-java
objective: coding

**Start here: the concepts**
`Comparable` defines a type's single natural order inside the class. `Comparator` defines an external, replaceable order.

**What the interviewer is checking**
Comparator composition, null handling and the consistent-with-equals trap.

**How I answer it**
- Natural order for IDs or dates: implement `Comparable<T>`.
- Business-specific or multiple orders (by salary, by name): use `Comparator`.
- Compose: `Comparator.comparingInt(Employee::salary).reversed().thenComparing(Employee::name)`.
- Handle nulls explicitly with `Comparator.nullsLast(...)`.
- Do not subtract ints to compare (`a - b` can overflow); use `Integer.compare`.
- `TreeSet` and `TreeMap` use compareTo/compare, not equals, for identity; an order that returns 0 for distinct objects drops elements.
- `List.sort` and `Collections.sort` are stable (merge/TimSort), so equal elements keep their prior order.
- Streams: `sorted(comparator)`; for top N use `limit` after sorting or a bounded `PriorityQueue`.

**Trade-offs and what can go wrong**
An inconsistent comparator (violating transitivity) can throw "Comparison method violates its general contract!" from TimSort. Reversing with `.reversed()` after a chain applies to the whole chain, so place it deliberately.

**Practical check**
Sort five employees with ties on salary. Confirm the secondary key breaks ties. Put the same people in a `TreeSet` with a salary-only comparator and see duplicates disappear.

**Follow-ups to expect**
- *Top three salaries without sorting everything?* A min-heap of size 3 gives O(n log 3).
- *Why does `Comparator.comparing` need boxing sometimes?* Use `comparingInt/Long/Double` to avoid it.

**60-second answer**
Comparable is one natural order in the class; Comparator is a composable external order. I chain `comparingInt(...).reversed().thenComparing(...)`, avoid subtraction overflow, handle nulls, and remember sorted sets use the comparator for identity.

**Further reading**
- [Comparator API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Comparator.html)

### Q39 [senior] What do `static`, `final`, `finally` and `finalize` each mean, and why is `finalize` deprecated?
qid: vector-java-039
tags: vector, core-java
objective: concept

**Start here: the concepts**
Four unrelated words that sound alike: class-level membership, non-reassignable declaration, a guaranteed-cleanup block and a legacy GC hook.

**What the interviewer is checking**
Clarity on the trap question and on resource management without finalizers.

**How I answer it**
- `static`: belongs to the class; initialised once per class loader; static methods are not virtual.
- `final`: a variable assigned once, a method that cannot be overridden, a class that cannot be extended. A final reference can still point to a mutable object.
- `finally`: runs after `try` or `catch` in nearly all cases; skipped for `System.exit`, JVM crash or an infinite loop. A `return` inside `finally` overrides the earlier return and swallows exceptions.
- `finalize()`: called at most once by the GC before reclaiming an object; timing is unpredictable; deprecated for removal since Java 18 (JEP 421), with finalization disabled-by-default options in later releases.
- Replacements: try-with-resources for deterministic cleanup, `Cleaner` / `PhantomReference` for last-resort cleanup.
- Finalizers can resurrect objects, delay GC, hide errors and open security holes.

**Trade-offs and what can go wrong**
Relying on finalizers to close files or sockets leaks resources under load. `Cleaner` is still a safety net, not a primary mechanism.

**Practical check**
Write a method with `try { return 1; } finally { return 2; }` and predict the result (2). Then convert a `Closeable` user to try-with-resources and check close order is reverse of declaration.

**Follow-ups to expect**
- *Does `static` imply thread-safe?* No; static mutable state is shared global state.
- *Why does the JVM run static initialisers only once?* Class initialisation is guarded by a lock; that guarantee underlies the holder idiom.

**60-second answer**
Static is class-level, final is single assignment or no override, finally is cleanup in the normal flow, and finalize is a deprecated GC callback. I use try-with-resources for resources and treat Cleaner as a backstop.

**Further reading**
- [JEP 421: Deprecate Finalization for Removal](https://openjdk.org/jeps/421)

### Q40 [senior] What is the difference between `Error`, checked and unchecked exceptions from a design viewpoint, and how do you choose when writing a service API?
qid: vector-java-040
tags: vector, core-java
objective: design

**Start here: the concepts**
Checked exceptions must be declared or caught and signal recoverable conditions the caller can plausibly handle. Unchecked (`RuntimeException`) and `Error` do not require it.

**What the interviewer is checking**
Pragmatic exception policy, not rote definitions. See Module 05 for the full treatment.

**How I answer it**
- `Error` (OutOfMemoryError, StackOverflowError) is for the JVM; do not catch to continue normally.
- Checked: caller can recover (retry another file, show a different message).
- Unchecked: programming bugs or conditions where nothing sensible is possible locally; handled at a boundary (a controller advice).
- Modern frameworks, including Spring, prefer unchecked exceptions; lambdas in streams cannot throw checked exceptions without wrapping.
- Preserve the cause: `throw new EnrollmentFailedException(id, e)`.
- Do not use exceptions for control flow; they are expensive because of stack trace capture.
- Translate at layer boundaries so persistence exceptions do not leak into the web layer.

**Trade-offs and what can go wrong**
Too many checked exceptions leak implementation details through every signature. Swallowing exceptions or logging and rethrowing at every layer produces duplicate noise.

**Practical check**
Write a service method that wraps an `SQLException` into a domain unchecked exception with the cause. Assert the cause is retained in a test.

**Follow-ups to expect**
- *Does throwing unchecked skip rollback in Spring?* Unchecked exceptions trigger rollback by default; checked ones do not unless configured (see the transactions questions).
- *Why no stack trace sometimes?* The JIT can omit it for hot, preallocated exceptions (`OmitStackTraceInFastThrow`).

**60-second answer**
Errors are the JVM's problem. I use checked exceptions only when callers can act, unchecked ones for bugs, translate at boundaries and always keep the cause. A single advice maps domain exceptions to HTTP errors.

**Further reading**
- [Exceptions (Java Tutorials)](https://docs.oracle.com/javase/tutorial/essential/exceptions/index.html)

### Q41 [senior] Walk through SOLID with a real change you would make to a course-completion service.
qid: vector-java-041
tags: vector, core-java
objective: design

**Start here: the concepts**
SOLID are five design heuristics that keep change local: single responsibility, open/closed, Liskov substitution, interface segregation and dependency inversion.

**What the interviewer is checking**
Whether you can apply principles to code you would write rather than recite letters.

**How I answer it**
- S: a `CompletionService` that validates, saves, emails and renders PDFs has four reasons to change. Split certificate generation and notification into collaborators.
- O: new certificate formats should be added by a new `CertificateRenderer` implementation, not another `if` in the service.
- L: any `CertificateRenderer` must honour the contract (non-null result, no new checked failures); a subclass that throws `UnsupportedOperationException` breaks callers.
- I: do not force a read-only reporting client to depend on a fat interface with write methods; split `CompletionReader` and `CompletionWriter`.
- D: the service depends on abstractions injected through the constructor, so Spring wires implementations and tests pass fakes.
- Say when not to apply: premature interfaces for a single stable implementation add noise.

**Trade-offs and what can go wrong**
Overapplying produces many tiny classes and indirection. Apply a principle in response to a concrete change pressure, not in advance.

**Practical check**
Refactor a method with a `switch` over certificate types into a map of renderers keyed by type and add one new type without editing the service.

**Follow-ups to expect**
- *How does DI relate to DIP?* DI is a technique for supplying dependencies; DIP is the design rule that high-level policy should not depend on low-level detail.
- *Give a Liskov violation in the JDK.* A `Collections.unmodifiableList` passed where a mutable `List` is expected throws on `add`.

**60-second answer**
I split by reason to change, extend through new implementations, honour contracts in substitutes, keep interfaces small and inject abstractions through constructors. I stop where extra abstraction would not reduce a real change cost.

**Further reading**
- [Spring Framework reference — dependency injection](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)

### Q42 [senior] Predict the output: `Integer a = 127, b = 127; Integer c = 128, d = 128;` then `a == b` and `c == d`.
qid: vector-java-042
tags: vector, core-java
objective: concept

**Start here: the concepts**
Autoboxing converts `int` to `Integer` through `Integer.valueOf`, which caches instances for a small range.

**What the interviewer is checking**
Boxed-type pitfalls: identity comparison, null unboxing and performance.

**How I answer it**
- `Integer.valueOf` caches -128 to 127 by default, so `a == b` is true and `c == d` is false (distinct objects).
- The upper bound of the cache can be raised with `-XX:AutoBoxCacheMax`; do not depend on it.
- Always compare wrappers with `equals` or unbox deliberately.
- Unboxing a `null` throws `NullPointerException`; a `Map<String, Integer>` `get` that returns null and is assigned to `int` fails at runtime.
- Mixed expressions: `Integer == int` unboxes and compares values.
- In loops, `Long sum = 0L; sum += i` creates many objects; use primitives for accumulation.
- `Long` and `Integer` equality: `new Long(1).equals(1)` is false because the types differ.

**Trade-offs and what can go wrong**
Boxed values in collections cost memory and allocation; consider primitive streams (`IntStream`) or specialised collections for large numeric data.

**Practical check**
Run the snippet, then change values to 1000 and compare with `equals`. Add a map lookup of a missing key assigned to `int` to see the NPE.

**Follow-ups to expect**
- *Why does `Long.valueOf(1).equals(1)` return false?* The argument is boxed to `Integer`, a different class.
- *Does the cache apply to `new Integer(5)`?* No; the constructor (deprecated) always creates a new object.

**60-second answer**
Boxed integers between -128 and 127 come from a cache, so identity comparison works there and fails outside. I compare with `equals`, avoid boxed accumulators and guard against null unboxing.

**Further reading**
- [Integer.valueOf](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html#valueOf(int))

### Q43 [senior] What are the risks of Java serialization and what would you use instead?
qid: vector-java-043
tags: vector, core-java, security
objective: concept

**Start here: the concepts**
Native serialization turns an object graph into bytes and back, bypassing constructors. Deserializing untrusted bytes can run attacker-chosen code paths.

**What the interviewer is checking**
Security awareness and modern alternatives, since deserialization vulnerabilities are well known in enterprise Java.

**How I answer it**
- `Serializable` is a marker; the default format exposes private fields and class structure, so changing a class can break compatible readers.
- `serialVersionUID` mismatches cause `InvalidClassException`.
- Deserialization gadgets: classpath classes with dangerous `readObject` behaviour can be chained to run code; this is the basis of many CVEs.
- Mitigations: never deserialize untrusted data; use `ObjectInputFilter` allow-lists (JEP 290); avoid Java serialization for APIs and caches.
- Alternatives: JSON (Jackson), Protocol Buffers or Avro with schemas for messages, explicit DTOs for APIs.
- `transient` excludes fields; sensitive data should not be serialized at all.
- Records serialise by their canonical constructor, which restores validation.

**Trade-offs and what can go wrong**
Session replication or legacy caches may still need serialization; constrain them with filters and version carefully. Jackson polymorphic typing (`enableDefaultTyping`) recreates the same gadget risk if enabled loosely.

**Practical check**
Serialize a class, add a field without a `serialVersionUID`, and read the old bytes to see the failure. Then configure an `ObjectInputFilter` rejecting an unexpected class.

**Follow-ups to expect**
- *Why is `readObject` risky?* It runs during deserialization before the application can validate the object.
- *Preferred wire format between services?* A schema-governed format with explicit compatibility rules.

**60-second answer**
Native serialization skips constructors and can execute gadget chains on untrusted input, so I avoid it for external data, use schema-based formats like JSON or Protobuf, and apply allow-list filters where legacy serialization remains.

**Further reading**
- [Serialization filtering (JEP 290)](https://openjdk.org/jeps/290)

### Q44 [senior] Reflection and annotations: how does Spring use them, and what are the costs?
qid: vector-java-044
tags: vector, core-java, spring
objective: concept

**Start here: the concepts**
Reflection lets code inspect and invoke classes at runtime. Annotations are metadata that frameworks read through reflection (or at build time through annotation processors).

**What the interviewer is checking**
Understanding of how declarative frameworks work and why this affects startup, native images and module access.

**How I answer it**
- Spring scans classes for stereotype annotations, reads constructor parameters, and instantiates beans reflectively.
- Annotations have a retention policy: `SOURCE` (compile only), `CLASS`, or `RUNTIME` (visible to reflection). Framework annotations need `RUNTIME`.
- `getDeclaredFields`, `setAccessible(true)` and `Method.invoke` let frameworks inject private fields and call methods.
- Costs: slower than direct calls (mitigated by JIT and caching of `Method` handles), startup time, and breakage when code is shrunk or compiled ahead of time without hints.
- Java modules (JPMS) restrict deep reflection; use `opens` where needed. This is one source of failures when upgrading to Java 17, where strong encapsulation of JDK internals became the default.
- `MethodHandle`s and `LambdaMetafactory` are faster dynamic alternatives.
- Spring Boot 3 / GraalVM native image uses AOT processing to replace some runtime reflection with generated code.

**Trade-offs and what can go wrong**
Reflection hides failures until runtime and bypasses access checks. Keep it inside framework or infrastructure code, not business logic.

**Practical check**
Define a `@RUNTIME` annotation and a method that lists annotated methods on a class. Change retention to `SOURCE` and watch the list become empty.

**Follow-ups to expect**
- *Why did `InaccessibleObjectException` appear after moving to Java 17?* The JDK now enforces strong encapsulation; libraries must be upgraded or `--add-opens` used as a stop-gap.
- *Is `setAccessible` a security risk?* It breaks encapsulation, which is why modules and SecurityManager history matter.

**60-second answer**
Frameworks read runtime annotations and call constructors and methods reflectively. It costs startup time and weakens compile-time checking, and Java 17 tightened access to JDK internals. I confine reflection to infrastructure and prefer constructor wiring.

**Further reading**
- [Annotations (Java Tutorials)](https://docs.oracle.com/javase/tutorial/java/annotations/index.html)

### Q45 [senior] Describe the lifecycle of an object from allocation to garbage collection, and where memory leaks hide in a "garbage-collected" language.
qid: vector-java-045
tags: vector, core-java, jvm
objective: concept

**Start here: the concepts**
An object is allocated on the heap, stays live while reachable from a GC root, and becomes eligible for collection when no path from a root leads to it.

**What the interviewer is checking**
Reachability thinking, which is the foundation of leak diagnosis.

**How I answer it**
- Allocation: memory in the young generation (Eden); constructor runs; the reference is stored somewhere.
- Roots: thread stacks, static fields, JNI references, active threads and classloaders.
- Survivors move through survivor spaces and are promoted to the old generation after surviving several minor collections.
- A leak in Java is an unintentionally reachable object. Typical sources: static maps used as caches without eviction, listeners never unregistered, `ThreadLocal` values in pooled threads, unclosed resources, classloader leaks in redeployed apps, and unbounded queues.
- Weak, soft and phantom references let caches or cleanup observe collection.
- `OutOfMemoryError` types differ: Java heap space, Metaspace, GC overhead limit, unable to create native thread.
- Diagnose with a heap dump and dominator tree, comparing two snapshots over time.

**Trade-offs and what can go wrong**
Calling `System.gc()` is not a fix. Switching GC algorithms does not remove a leak. A bounded cache with eviction and metrics is safer than an ad hoc `static Map`.

**Practical check**
Add entries to a static `Map` in a loop with a small heap (`-Xmx64m`) and capture a heap dump on OOM with `-XX:+HeapDumpOnOutOfMemoryError`; find the retaining path in a heap analyser.

**Follow-ups to expect**
- *Does setting a variable to null free memory?* It can make an object unreachable earlier, but is rarely needed outside long-lived structures.
- *Soft versus weak reference?* Soft survives until memory pressure; weak is cleared at the next GC if only weakly reachable.

**60-second answer**
Objects are collectable when unreachable from roots, so leaks are unintended references, usually static collections, listeners, ThreadLocals or unbounded queues. I confirm with heap dumps, compare snapshots and fix the retention path rather than tuning GC.

**Further reading**
- [HotSpot GC tuning guide](https://docs.oracle.com/en/java/javase/21/gctuning/index.html)

### Q46 [senior] Implement and explain a thread-safe, immutable `Money` value type for fees in different currencies.
qid: vector-java-046
tags: vector, core-java, coding
objective: coding

**Start here: the concepts**
A value object has no identity beyond its content. For money the content is an exact decimal amount plus a currency.

**What the interviewer is checking**
Correct numeric type choice (`BigDecimal`, not `double`), immutability, validation and equality.

**How I answer it**
- Use `BigDecimal` for exact decimal arithmetic; `double` cannot represent 0.1 exactly.
- Hold `BigDecimal amount` and `Currency currency` in a record; validate non-null in the compact constructor.
- Normalise scale to the currency's default fraction digits using an explicit `RoundingMode` (for example `HALF_EVEN`), and document it.
- `add` verifies the same currency, otherwise throws; return a new instance.
- Equality: `BigDecimal.equals` compares scale (2.0 is not equal to 2.00); either normalise scale in the constructor or compare with `compareTo`.
- Immutable, so safe across threads with no locking.
- Serialise as string amount plus ISO code in JSON, not as a floating-point number.

**Trade-offs and what can go wrong**
Allocation per operation is acceptable for business code. For allocation-sensitive bulk maths store minor units in a `long`, guarding against overflow with `Math.addExact`.

**Practical check**
Compare `0.1 + 0.2` in double versus BigDecimal. Check `new BigDecimal("2.0").equals(new BigDecimal("2.00"))` (false) and show that normalising scale fixes the record's equality.

**Follow-ups to expect**
- *Why `new BigDecimal("0.1")` not `new BigDecimal(0.1)`?* The double constructor captures binary error; use the string or `valueOf`.
- *Where do you round?* At defined business boundaries (line total or invoice), not after every intermediate step.

**60-second answer**
A record of BigDecimal and Currency, validated and scale-normalised with an explicit rounding mode, with operations returning new instances. It is immutable so thread-safe, and I avoid double for money entirely.

**Further reading**
- [BigDecimal API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html)

### Q47 [senior] Predict the output and explain the initialization order of static blocks, instance blocks and constructors across parent and child.
qid: vector-java-047
tags: vector, core-java
objective: concept

**Start here: the concepts**
Class initialisation runs once, parent first, running static initialisers. Each instance creation then runs parent constructor chain (with instance initialisers) before the child's.

**What the interviewer is checking**
A classic output-prediction question that exposes the "overridable method called from a constructor" trap.

**How I answer it**
- On first use: parent static blocks, then child static blocks.
- On `new Child()`: parent instance initialisers and field initialisers, parent constructor body, then child instance initialisers, child constructor body.
- Field initialisers and instance blocks run in textual order, after `super()` returns and before the rest of the constructor body.
- Trap: a parent constructor that calls an overridable method runs the child override before child fields are initialised, so the override sees default values (null/0).
- Static initialisation is lazy: triggered by instantiation, static member access or `Class.forName`, not merely by referencing a type.
- Exceptions in a static initialiser surface as `ExceptionInInitializerError`, then `NoClassDefFoundError` on later use.

**Trade-offs and what can go wrong**
Never call overridable methods from constructors; use a factory or an `init` step. Heavy static initialisation slows class loading and complicates tests.

**Practical check**
Write `Parent` with a constructor calling `describe()` and `Child` overriding it to print a field set in its own initialiser. Observe `null`.

**Follow-ups to expect**
- *Is a `static final int` constant loaded without initialising the class?* Compile-time constants are inlined, so accessing them does not trigger initialisation.
- *How does this relate to the holder-class singleton?* The holder's static field initialises on first access, guarded by the JVM.

**60-second answer**
Static blocks run once, parent before child; then per instance, parent initialisers and constructor, then child. Because the parent runs first, overridden methods called from a parent constructor see uninitialised child fields, so I do not call them.

**Further reading**
- [JLS 12.4 — initialization of classes](https://docs.oracle.com/javase/specs/jls/se21/html/jls-12.html#jls-12.4)
