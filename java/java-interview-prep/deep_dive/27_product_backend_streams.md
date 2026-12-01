# Java Streams, collections and generics

Questions 52–85 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Work through a tied salary

Assume a Java 17 record Employee(String id, String department, String name, long salary), with salary in one currency's minor units. Stream expressions below use java.util.stream.Collectors and Comparator static methods.

```java
Map<String, Optional<Employee>> bestByDepartment = employees.stream()
    .collect(groupingBy(Employee::department,
        maxBy(comparingLong(Employee::salary).thenComparing(Employee::id))));
```

Given engineering employees A and B at 9000 and C at 7000, the winner is B because maxBy uses the larger ID on a tie. The second distinct salary is 7000. Top two employee rows are A and B under a descending-salary, ascending-ID sort. Before coding, ask which of those three outputs the interviewer wants.

## Java Streams & Collections — Coding + concepts / Stream coding problems

### Q52 [mid] Given Employee list, find highest, second-highest and Nth-highest salary.
qid: c8e2ca95f465
objective: coding

**60-second answer**

For distinct salary ranks use employees.stream().map(Employee::salary).distinct().sorted(reverseOrder()).skip(n-1L).findFirst(). Validate n≥1 and return Optional for a missing rank. For salaries 90,90,70 the second distinct salary is 70. Ranking employees individually requires a tie-breaker. For maximum alone use max in O(n), avoiding the full sort.

**The concepts in practice**

Say the salaries in descending order are 120,120,100,80. The second row is 120, the second distinct salary is 100, and the employees sharing first place are two different people. Decide which contract the caller means before using skip. With long minor units, use a primitive LongStream for max; ranking distinct salaries can sort ascending and index from the end or box for a descending comparator.

**Java example**

```java
// salary() returns long minor units; rank starts at 1.
if (rank < 1) throw new IllegalArgumentException("rank must be positive");
Optional<Long> salary = employees.stream()
    .map(Employee::salary)
    .distinct()
    .sorted(Comparator.reverseOrder())
    .skip(rank - 1L)
    .findFirst();
```

**Interview follow-up**

How would you do this on a database-backed directory? Push filtering and distinct ranking into a query or window function, returning only the required ranks. Loading every employee to sort in the JVM adds network, memory and O(n log n) work.

### Q53 [mid] Find highest-paid employee in each department.
qid: 3cf20a09a139
objective: coding

**60-second answer**

Use groupingBy(Employee::department, maxBy(comparing(Employee::salary))). Each downstream accumulator retains the best employee seen for that department. Add an employee-ID tie-breaker for a deterministic single winner. To return everyone tied for first, compute department maxima then filter the original employees against their group's maximum.

**The concepts in practice**

For engineering employees Eva(100) and Ali(100), maxBy comparing salary alone can choose either. A comparator comparing salary then ID and taking max selects the larger ID. If the smaller ID should win, reverse only the ID comparison. A department represented by a row has a nonempty group, but maxBy's collector result still has type Optional.

**Java example**

```java
Comparator<Employee> bySalaryThenId = Comparator.comparingLong(Employee::salary)
    .thenComparing(Employee::id);
Map<String, Optional<Employee>> winner = employees.stream()
    .collect(Collectors.groupingBy(Employee::department,
        Collectors.maxBy(bySalaryThenId)));
```

**Interview follow-up**

What about departments with no employees? They are absent from a grouping of employees. Start from the list of departments and join or preinitialize results if the caller expects every department, including a vacant one.

Runnable evidence: [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts the tie-break in both directions, the Optional result, a department absent from the grouping, and returning everyone tied for first.

### Q54 [fresher] Group employees by department; count employees in each department.
qid: c106b4c9ba6a
objective: coding

**60-second answer**

groupingBy(Employee::department) builds a map of lists for later per-employee inspection. groupingBy(Employee::department, counting()) stores only a Long count per department, so retained space is proportional to the number of departments. Define how missing department values are represented before grouping.

**The concepts in practice**

For [Ana/IT, Bo/Sales, Cy/IT], grouping produces IT→[Ana,Cy] and Sales→[Bo]. Using counting downstream produces IT→2L and Sales→1L. The downstream collector updates only the current group's accumulator, so a counts-only report can avoid retaining a list of every employee. Agree on canonical spelling and handling of department IDs.

**Java example**

```java
Map<String, List<Employee>> teams = employees.stream()
    .collect(Collectors.groupingBy(Employee::department));
Map<String, Long> headcount = employees.stream()
    .collect(Collectors.groupingBy(Employee::department, Collectors.counting()));
```

**Interview follow-up**

How do you display groups in a fixed order? Supply a map factory such as TreeMap::new or explicitly sort entries for presentation. A stable employee list does not automatically imply a stable iteration order for the default grouping map.

### Q55 [mid] Calculate average salary department-wise; sum salaries by department.
qid: 5549178089bd
objective: coding

**60-second answer**

For whole minor currency units, groupingBy(Employee::department, summingLong(Employee::salary)) totals by department. averagingLong produces a double suitable for approximate reporting. For financial calculations accumulate BigDecimal amounts and counts, then divide using an explicit scale and rounding rule. Group by currency as well if currencies differ.

**The concepts in practice**

For a department paying 10001 and 10002 paise, total is 20003 paise and exact mean is 10001.5 paise. The caller must specify how a displayed amount rounds. If merging partial results across shards, carry sum and count, then divide once. Averaging shard means would weight a one-person team as heavily as a hundred-person team.

**Java example**

```java
Map<String, LongSummaryStatistics> pay = employees.stream()
    .collect(Collectors.groupingBy(Employee::department,
        Collectors.summarizingLong(Employee::salary)));
// For an existing department, getSum(), getCount() and getAverage() share one traversal.
```

**Interview follow-up**

How would you handle mixed currencies or unknown salaries? Group by currency or convert using an explicit rate and timestamp. Track excluded-value count separately. Silently turning missing salary into zero biases the average. [Collectors reference](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Collectors.html)

### Q56 [fresher] Partition employees by salary / age threshold.
qid: e4ba1972b865
objective: coding

**60-second answer**

partitioningBy(e -> e.salary() >= cutoff) creates true and false buckets, even if one is empty. Substitute an age predicate for an age threshold. For a report needing counts only, pass counting() downstream. Test the employee exactly at the cutoff to demonstrate the inclusive rule.

**The concepts in practice**

For ages 17,18,25 with cutoff 18 inclusive, true contains 18 and 25 and false contains 17. If every employee qualifies, partitioning still supplies a false bucket. For counts use partitioningBy(predicate, counting()); this makes a dashboard read both counts directly without a second pass.

**Java example**

```java
Map<Boolean, List<Employee>> buckets = employees.stream()
    .collect(Collectors.partitioningBy(e -> e.salary() >= threshold));
List<Employee> qualifying = buckets.get(true);
```

**Interview follow-up**

What if the requirement changes to junior, mid and senior bands? Use groupingBy with a classifier returning an enum, and explicitly include absent bands if the API requires zero counts. Boolean partitioning no longer models the output.

### Q57 [mid] Sort employees by salary descending and name ascending.
qid: d2b4d8162352
objective: coding

**60-second answer**

Use comparing(Employee::salary).reversed().thenComparing(Employee::name). Reversing before adding the name comparator keeps tied names ascending. Add an immutable ID as the final comparator for reproducible page boundaries. State null ordering if names are optional.

**The concepts in practice**

Given (Bo,90), (Ana,100), (Cy,100), the expected order is Ana,Cy,Bo. Calling reversed() after thenComparing reverses both salary and name, putting Cy before Ana. To reason about a comparator, evaluate its result on a tie in its first field and on a pair with different salaries.

**Java example**

```java
Comparator<Employee> reportOrder = Comparator.comparingLong(Employee::salary)
    .reversed()
    .thenComparing(Employee::name)
    .thenComparing(Employee::id);
List<Employee> report = employees.stream().sorted(reportOrder).toList();
```

**Interview follow-up**

Why add employee ID? Two employees can share a name and salary. A final unique field makes the sort deterministic across queries and deployments, which matters when moving a cursor through pages.

### Q58 [mid] Find duplicate numbers / strings and their frequency using Streams.
qid: 28d2836cd041
objective: coding

**60-second answer**

Collect groupingBy(identity(), counting()), then filter the resulting entries to counts greater than one. The same pipeline works for numbers and strings whose equality implements the intended identity. Normalize case first if business rules demand it. Frequency storage costs O(distinct keys), and the source is traversed once.

**The concepts in practice**

For “api”, “db”, “api”, “API”, an exact grouping yields api=2, db=1, API=1. If the domain folds case before counting, api=3. Filter the entry set after counting so the answer retains frequencies. A set of seen values alone flags repeats but cannot answer how often each occurred.

**Java example**

```java
Map<String, Long> counts = words.stream().collect(
    Collectors.groupingBy(Function.identity(), Collectors.counting()));
List<String> repeated = counts.entrySet().stream()
    .filter(entry -> entry.getValue() > 1)
    .map(Map.Entry::getKey)
    .sorted()
    .toList();
```

**Interview follow-up**

What if only the first duplicate is needed? Stop at the first failed set insertion. A full grouping performs unnecessary work in that case. With arbitrary keys, memory grows with the number of distinct elements in the prefix processed.

### Q59 [mid] Find first non-repeating character and first repeated character.
qid: 1f60f483a09b
objective: coding

**60-second answer**

Count code points and scan the original order for the first count of one. Clarify “first repeated”: in “abba” the first second-occurrence is b, found by scanning with a set, while the earliest-position character that repeats is a, found by rescanning counts. Keep set mutation in an ordinary loop for deterministic encounter behavior.

**The concepts in practice**

For “swiss”, counts are s=3,w=1,i=1, so a second ordered scan finds w. On “abba” the earliest element that eventually repeats is a; the first repeat detected while reading is the second b. State both results aloud before deciding which algorithm to code. An ordered stream can be scanned twice by creating it anew each time.

**Java example**

```java
int[] points = text.codePoints().toArray();
Map<Integer, Long> counts = Arrays.stream(points).boxed().collect(
    Collectors.groupingBy(Function.identity(), Collectors.counting()));
OptionalInt unique = Arrays.stream(points)
    .filter(cp -> counts.get(cp) == 1L)
    .findFirst();
```

**Interview follow-up**

Why avoid using a shared mutable seen set inside parallel filter? Worker scheduling can change which occurrence appears to be the first, and an ordinary HashSet is unsafe under concurrent mutations. A sequential loop states the encounter-order requirement directly.

Runnable evidence: [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts "swiss" (w) and "abba" (no unique character, first repeat read is b, earliest repeating position is a).

### Q60 [fresher] Find frequency of each character / word in a string.
qid: a5036ec41db4
objective: coding

**60-second answer**

Use s.codePoints().boxed() with groupingBy(identity(), counting()) for Unicode code-point counts. For words, agree on tokenization, punctuation and case folding, then stream the tokens into the same collector. Splitting on whitespace alone treats “order” and “order,” as distinct keys.

**The concepts in practice**

For “Red red, BLUE”, a case-insensitive word report that discards punctuation gives red=2 and blue=1. A raw character report instead includes comma and spaces. Define tokenization and normalization at the boundary. For supplementary characters, codePoints emits one int for each code point where chars can emit two surrogate units.

**Java example**

```java
Map<Integer, Long> characters = text.codePoints().boxed().collect(
    Collectors.groupingBy(Function.identity(), Collectors.counting()));
Map<String, Long> wordCounts = tokens.stream()
    .map(token -> token.toLowerCase(Locale.ROOT))
    .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));
```

**Interview follow-up**

Can a code point always represent what a user sees as one character? Combining accents and emoji sequences can span several code points. If that distinction affects product behavior, specify a grapheme segmentation policy and test actual user text.

### Q61 [fresher] Flatten List<List<Integer>> and transform nested objects using flatMap.
qid: a6c75bb161a8
objective: coding

**60-second answer**

nested.stream().flatMap(List::stream) turns each inner list into zero or more elements. For order lines use orders.stream().flatMap(o -> o.lines().stream().map(line -> toDto(o,line))). Capturing the outer order retains parent context. Define whether missing child lists should be rejected or treated as empty.

**The concepts in practice**

On [[2,3],[],[5]], map(List::stream) yields three stream objects. flatMap(List::stream) consumes those inner streams into one sequence 2,3,5. For orders, map each line into an output carrying orderId before flattening, otherwise downstream totals may lose their parent association. An empty order contributes zero line rows.

**Java example**

```java
List<Integer> flattened = nested.stream()
    .flatMap(List::stream)
    .toList();
// A nested empty list emits no values.
```

**Interview follow-up**

What if an empty order must appear in the report? Emit an explicit order summary row or aggregate orders directly. Flattening implements one output per child, which is the wrong cardinality for a report promising one row per order.

### Q62 [mid] Find common elements between two lists; remove duplicates while preserving order.
qid: ae30fe01dcf9
objective: coding

**60-second answer**

Build a HashSet from the second list, then stream the first through filter(allowed::contains).distinct() to retain first encounter order. Expected time O(m+n). For multiset intersection store counts from the second list and decrement on matches in a loop. For simple ordered deduplication, ordered-stream distinct() suffices.

**The concepts in practice**

Given left=[b,a,b,c] and right=[a,b], membership filtering preserves [b,a,b]; ordered distinct returns [b,a]. A naive nested contains on a second list may cost O(mn), while constructing a membership set typically changes this to O(m+n). For multiset intersection, consuming the one available b prevents a second b in the output.

**Java example**

```java
Set<String> allowed = new HashSet<>(right);
List<String> common = left.stream()
    .filter(allowed::contains)
    .distinct()
    .toList();
```

**Interview follow-up**

What if the source has no encounter order? “Keep the first” then has no stable meaning. Sort by a documented business key before deduplicating, or use an ordered source that represents the intended priority.

### Q63 [mid] Convert List to Map; handle duplicate keys with a merge function.
qid: 6ae2556b8fcc
objective: coding

**60-second answer**

Use toMap(Employee::id, identity(), mergeFn). Design the collision rule from the domain, for example retaining the record with the greatest revision and resolving equal revisions explicitly. Use LinkedHashMap::new as the fourth argument if iteration order is part of the contract. Silent first-wins can conceal bad upstream IDs.

**The concepts in practice**

Two rows with id=7 at revisions 3 and 5 collide even if the objects differ. Resolve the merge by comparing revisions and taking the newer record. If both have revision 5 and different payloads, treat that as a data error or use a documented tie rule. Keep identity and conflict resolution as separate decisions.

**Java example**

```java
// Repeated IDs represent revisions of the same item.
Map<String, Item> latest = items.stream().collect(Collectors.toMap(
    Item::id,
    Function.identity(),
    BinaryOperator.maxBy(Comparator.comparingLong(Item::revision))
)); // Define a tie rule if equal revisions can carry different content.
```

**Interview follow-up**

Why must the merge rule be associative in parallel? Subtasks can combine partial maps in different groupings. A “subtract values” rule gives different answers for (a−b)−c and a−(b−c). Max under a total comparator is independent of grouping.

Runnable evidence: [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts the revision-based merge, the LinkedHashMap fourth argument, and that a subtract merge is not associative while max is.

### Q64 [mid] Find top 3 highest-paid employees; top N elements using sorted and limit.
qid: 3925ebc26161
objective: coding

**60-second answer**

Sort by decreasing salary, then ascending ID and limit(3), collecting the employees. Generalize to limit(n) for nonnegative n. This selects exactly up to n rows, so it may exclude employees tied at the cutoff. A bounded heap gives O(m log n) for m employees when n is small, followed by sorting the winners.

**The concepts in practice**

For salaries [100,100,90,80] and N=2, top employees means both 100 rows, while top two distinct salary levels also includes 90. For a large stream, keep a heap whose root is the least desirable retained employee; replace the root only when the next candidate wins. Sort the survivors for final presentation.

**Java example**

```java
List<Employee> leaders = employees.stream()
    .sorted(Comparator.comparingLong(Employee::salary).reversed()
        .thenComparing(Employee::id))
    .limit(3)
    .toList();
```

**Interview follow-up**

How does the heap comparator handle ties? Its root must be the employee you would evict first. If equal salaries favor lower IDs, a higher ID is worse at the same salary. Check with two equal-paid employees before claiming deterministic output.

### Q65 [fresher] Join names with delimiter; convert list of strings to uppercase.
qid: 19b5bf26d480
objective: coding

**60-second answer**

Map employees to names then collect(joining(", ")) to insert separators only between names. For uppercase labels use map(s -> s.toUpperCase(Locale.ROOT)) and collect to a list. Choose a user locale for natural-language presentation and define how blank names should appear.

**The concepts in practice**

For names [Ana,Bo], joining with comma-space yields “Ana, Bo”. Empty input yields an empty string with the simple joining overload, so the caller can decide whether to display a placeholder. For uppercase machine identifiers, locale-neutral conversion makes results independent of the server's default locale.

**Java example**

```java
String display = employees.stream()
    .map(Employee::name)
    .collect(Collectors.joining(", "));
List<String> labels = words.stream()
    .map(word -> word.toUpperCase(Locale.ROOT))
    .toList();
```

**Interview follow-up**

Can uppercase conversion change string length? Yes, some case mappings expand into multiple characters. Avoid using indices from the original string to slice the transformed one, and use a business locale explicitly for user-facing text.

### Q66 [fresher] Separate even and odd numbers; find sum, average, min and max.
qid: e72755ee3ce1
objective: coding

**60-second answer**

partitioningBy(x -> x % 2 == 0) separates both signs correctly. For summary values use mapToInt(Integer::intValue).summaryStatistics() in one pass. Inspect count before reporting min, max or average for empty input because summary statistics expose sentinel extrema. Sum uses a long accumulator.

**The concepts in practice**

On [−3,−2,0,5], even values are [−2,0], odd are [−3,5], sum is 0, average is 0, minimum is −3 and maximum is 5. Testing x%2==1 for odd values drops negative odd integers under Java's remainder semantics. Check getCount before publishing averages for an empty sample.

**Java example**

```java
Map<Boolean, IntSummaryStatistics> stats = numbers.stream().collect(
    Collectors.partitioningBy(n -> n % 2 == 0,
        Collectors.summarizingInt(Integer::intValue)));
IntSummaryStatistics even = stats.get(true);
// Only interpret extrema when even.getCount() > 0.
```

**Interview follow-up**

What if the numbers come from a one-shot stream and both reports are needed? Accumulate both summaries together, for example partitioningBy with summarizingInt downstream. Calling two terminal operations on the same stream fails.

### Q67 [fresher] Find the longest string; strings beginning with a given prefix.
qid: 89870495a90b
objective: coding

**60-second answer**

Use max(comparingInt(String::length)) for an Optional longest string and filter(s -> s.startsWith(prefix)) for prefix matches. Length counts UTF-16 code units. If equal-length ties need a stable business ordering, include it in the comparator. An empty prefix matches every non-null string.

**The concepts in practice**

For [api,apply,apple,bat], prefix “ap” retains the first three, while longest has a tie between apply and apple. Choose a comparator with a secondary rule if a single stable winner matters. If the prefix is case-insensitive, specify normalization before filtering and retain the original string for display.

**Java example**

```java
Optional<String> longest = words.stream().max(
    Comparator.comparingInt(String::length).thenComparing(Comparator.naturalOrder()));
List<String> prefixed = words.stream()
    .filter(word -> word.startsWith(prefix))
    .toList();
```

**Interview follow-up**

When are streams the wrong performance choice for repeated prefix searches? Filtering scans every element each time. A sorted index with a prefix range or trie can amortize preprocessing across many queries.

## Java Streams & Collections — Coding + concepts / Stream API concepts

### Q68 [fresher] map() vs flatMap(); filter() vs map(); findFirst() vs findAny().
qid: 76a4db2283a3
objective: comparison

**60-second answer**

map produces one result per input, flatMap concatenates nested streams, and filter preserves elements passing a predicate. findFirst respects encounter order, while findAny allows any match, useful for parallel searches without a ranking requirement. All find operations return Optional for an empty result.

**The concepts in practice**

Start with two orders containing two and three items. map(Order::items) yields two lists, flatMap yields five items, and filter(expensive) might keep just two of those five. findFirst then constrains which survivor is acceptable under encounter order. findAny lets the implementation select whichever match becomes available.

**Interview follow-up**

Can findAny be used for “the cheapest”? Only after a contract that actually guarantees selection of the minimum; in general use min(priceComparator). Even a sorted parallel source does not make findAny mean the first item. [Java Stream API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/package-summary.html)

### Q69 [fresher] Intermediate vs terminal operations; lazy evaluation; short-circuiting.
qid: fc745378f601
objective: comparison

**60-second answer**

Intermediate operations build a lazy pipeline. A terminal operation triggers traversal, so filter and map may execute element by element until anyMatch succeeds. Stateful sorted generally must buffer the input first. Side effects in peek are unreliable for business updates because stages may short-circuit or be optimized away.

**The concepts in practice**

Trace stream(2,3,4).filter(even).map(square).findFirst(). For a normal sequential evaluation, 2 passes, becomes 4, and completes the search. The remaining elements need no mapping. Put sorted() before findFirst on unsorted input and the sort generally needs all inputs before emitting the minimum.

**Interview follow-up**

Why can logging in peek seem to disappear with count()? If the source size already determines the result and intermediate stages preserve size, traversal can be elided. Put required persistence or accounting in an explicit operation with defined execution. [Java Stream API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/package-summary.html)

### Q70 [mid] How does a Stream pipeline execute? Can a stream be reused?
qid: f3704572ba2c

**60-second answer**

A source spliterator feeds elements through intermediate stages into a terminal sink. Stateless stages can fuse into one pass, while distinct or sorted may store state. A consumed stream cannot be traversed again. For two independent computations obtain fresh streams from the collection or combine the summaries in one collector.

**The concepts in practice**

Think of filter and map as a recipe until the terminal operation asks for values. In a sequential sum, an element can flow from predicate to mapper to accumulator in one traversal. In parallel the source is split and partial results are combined. Collecting, then calling count() on the same Stream instance, attempts to reuse consumed state.

**Interview follow-up**

If the data came from Files.lines, can you simply create a new stream later? Reopening rereads the resource and can observe a changed file. Use try-with-resources and choose whether you need a snapshot or a single combined pass.

### Q71 [mid] Collectors.toMap(): what happens when duplicate keys exist?
qid: 75d2c2cc472f

**60-second answer**

The two-argument toMap collector throws IllegalStateException on duplicate keys. If multiple rows really belong to one key, groupingBy preserves them. If the domain specifies one winner, pass an associative merge such as maxBy(revisionComparator) and define ties. Test with two different objects sharing an ID.

**The concepts in practice**

For two employees whose external email is identical, toMap(email, identity()) fails even if names differ. Grouping by email models a one-to-many relationship. If the API guarantees email uniqueness, a loud duplicate error is valuable: overwriting would silently corrupt which account is returned.

**Interview follow-up**

What if values can be missing? Decide on filtering, rejecting or representing unknown values before the collector. The fact that a particular Map implementation accepts null is insufficient to establish that a particular collector accepts a null-mapped value.

Concretely: toMap's value must be non-null, because it merges through Map.merge, so a null-mapped value throws NullPointerException even though HashMap.put accepts null. [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts the IllegalStateException on a duplicate, the null failure, and groupingBy keeping both rows.

### Q72 [mid] groupingBy() vs partitioningBy(); reducing() vs summingInt().
qid: adc350de35c9
objective: comparison

**60-second answer**

groupingBy supports many classifier keys. partitioningBy always represents both Boolean partitions. reducing expresses a general associative combination, such as maximum by comparator. summingInt specializes integer addition and returns an Integer, so widen to summingLong for potentially large totals.

**The concepts in practice**

Classify [1,2,3] by remainder mod 3 and obtain three keys. Partition by evenness and obtain exactly two possible keys. Within each group reducing(identity, mapper, combiner) can express a custom aggregation, while summingInt(employeeCount) is concise for an integer sum. Zero is a valid identity for addition.

**Interview follow-up**

What makes an identity safe for parallel reduction? It must leave any partial result unchanged. Starting a sum at 10 can add that 10 once per partition. For an aggregation with no natural empty result, use an Optional-producing reduction.

### Q73 [mid] How do you preserve encounter order? ordered vs unordered streams.
qid: 26572dbbc2a0
objective: comparison

**60-second answer**

A list supplies encounter order and an ordered pipeline can preserve it into a list. Use forEachOrdered when terminal action order matters, including in parallel. unordered() relaxes the order constraint and does not shuffle. To define order on an unordered source, sort explicitly using a total comparator.

**The concepts in practice**

For a list [c,a,b], collecting an ordered map transformation back to a list preserves that encounter order unless you reorder or relax it. forEach on a parallel stream may observe a different order. forEachOrdered constrains the terminal action, potentially reducing throughput because emission must coordinate across workers.

**Interview follow-up**

Does unordered() randomize data for tests? No. It grants permission to ignore encounter order; an implementation may still return the same sequence. Use an explicit seeded shuffle when reproducible random ordering is required.

Runnable evidence: [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts that an ordered parallel collect and forEachOrdered keep encounter order and that unordered() on a list returns the same sequence rather than shuffling.

### Q74 [senior] Stream vs parallelStream; common ForkJoinPool and thread-safety risks.
qid: e78d35f6821d
objective: comparison

**60-second answer**

Parallel streams split input and combine partial reductions, typically using the common ForkJoinPool. They can help large CPU-bound associative workloads. Blocking calls compete for workers and shared mutable lists can lose updates. Prefer collectors with isolated accumulators, and measure representative input sizes against a sequential baseline.

**The concepts in practice**

Summing independent numeric batches can split cleanly if each worker owns its partial sum. Appending into one ArrayList from parallel forEach introduces shared mutable state and possible lost entries. A proper collector allocates separate containers, combines them, and can preserve encounter order. Include splitting, merging and contention in any benchmark.

**Interview follow-up**

Would you parallelize ten remote calls this way? Use an explicit concurrency budget and deadlines for remote I/O. Uncontrolled blocking competes with unrelated users of shared workers. Verify both throughput and service tail latency under representative load.

Runnable evidence: [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) asserts a parallel collector keeps all 10,000 results in order and that an associative sum is exact. The lost-update failure of a shared ArrayList is timing dependent, so it is explained here and deliberately not asserted.

### Q75 [mid] How do you handle checked exceptions inside lambda expressions?
qid: f6605a1c67a9

**60-second answer**

Standard Function cannot declare arbitrary checked exceptions. Extract a helper that catches the specific checked exception and either wraps it with context or returns an explicit per-record result. For an import needing all error rows, collect those results. For fail-fast file processing, propagate UncheckedIOException and preserve the original cause.

**The concepts in practice**

Suppose each row contains a path that may be unreadable. For an all-or-nothing import, catch IOException and throw UncheckedIOException with the path and cause. For a best-effort import, return a result per row carrying success or a specific error. Then aggregate successes and report the precise failed paths.

**Interview follow-up**

Why avoid returning null from a broad catch? Downstream filters can silently drop failed work and hide the distinction between a legitimate empty result and a broken import. Decide what recovery means before adapting the exception to Function.

### Q76 [fresher] Primitive streams: IntStream, LongStream, DoubleStream and boxing overhead.
qid: a088d1dbbd55

**60-second answer**

mapToInt, mapToLong and mapToDouble feed primitive pipelines with sum, average and specialized optionals. This avoids boxing every arithmetic intermediate. boxed() returns to a reference stream when collectors require objects. Widen to long before summation if integer totals can overflow.

**The concepts in practice**

For one million primitive measurements, mapToLong followed by sum can avoid a boxed Long per transformed value. For max or average, primitive specializations return optional results when no values exist. If the original data already uses boxed Integer, unboxing can still fail on a null. Validate before conversion.

**Interview follow-up**

Does widening after sum fix overflow? No. An overflowing IntStream.sum has already lost information. Widen each element or use asLongStream before summing. Analyze whether even a long is large enough for the maximum possible input.

### Q77 [mid] When should you prefer a loop over Streams?
qid: 1b4b3b47796a

**60-second answer**

Prefer a loop when a parser maintains several dependent pieces of state, must break on an error with its index, or needs checked-exception handling. For example a two-pointer scan updating both ends is clearer as a while loop. For measured hot paths compare allocations and throughput before rewriting a readable pipeline.

**The concepts in practice**

A parser tracking quote state, escape state and the exact first failing byte benefits from a loop with clear early return. A payroll report filtering active employees then summing amounts has a clear stream pipeline. Explain in terms of how a reviewer verifies correctness and how much intermediate state is required.

**Interview follow-up**

How would you make a performance claim? Benchmark warmed implementations on representative data, consume outputs to avoid dead-code elimination, and check allocation as well as elapsed time. Keep readability as a decision factor when throughput differences are negligible.

## Java Streams & Collections — Coding + concepts / Collections & Generics

### Q78 [fresher] ArrayList vs LinkedList; HashSet vs TreeSet vs LinkedHashSet.
qid: f229211f9f6d
objective: comparison

**60-second answer**

ArrayList gives constant-time indexing and amortized append. LinkedList has node overhead and O(n) indexed access, with cheap insertion at a known iterator position. HashSet offers expected constant-time membership, LinkedHashSet adds encounter order, and TreeSet provides ordered iteration and range operations in O(log n) per update. Its comparator defines which keys count as equal.

**The concepts in practice**

A request handler that appends results then repeatedly indexes them usually benefits from an ArrayList's contiguous references. A LinkedList insertion is cheap only once you already hold the position; searching for index i still traverses links. For deduplication in input order choose LinkedHashSet, while a range query such as all IDs above a threshold suggests TreeSet.

**Interview follow-up**

What if TreeSet's comparator compares last names only? Two different people sharing a last name can collapse to one set entry. Compare a stable secondary ID if the domain regards them as distinct.

### Q79 [mid] HashMap vs Hashtable vs ConcurrentHashMap.
qid: ac0e204fcaf2
objective: comparison

**60-second answer**

HashMap suits single-threaded or externally guarded access and accepts null. Hashtable synchronizes individual calls and rejects null keys and values. ConcurrentHashMap permits concurrent access and atomic per-key operations such as compute. With any concurrent map, a sequence of separate calls can still race.

**The concepts in practice**

Consider two workers computing get(k)+1 then put(k,value). Even a map that synchronizes each call lets both read 4 and write 5, losing one increment. ConcurrentHashMap.merge performs the per-key read-modify-write atomically. Iterating a HashMap safely during mutation still requires a consistent coordination policy.

**Interview follow-up**

Why reject null in a concurrent map? A null read gives an unambiguous absent mapping, useful when other threads can remove keys between calls. If absence is a cached business result, model it explicitly with a sentinel or Optional.

### Q80 [senior] How does HashMap work internally? Collision handling, resizing and treeification.
qid: 1ad76630e315

**60-second answer**

HashMap spreads the hash and indexes a power-of-two bucket array. It compares hashes and equality within a bucket, chains collisions and may treeify a long bin at sufficient table capacity. Resizing redistributes bins and costs O(n) for that operation. Good hash distribution yields expected constant-time lookup. Pre-size for known bulk loads.

**The concepts in practice**

Imagine a capacity-16 table and two keys landing in bin 3. Lookup scans candidate nodes checking hash and equals, so collisions preserve correctness but increase work. Doubling capacity exposes one additional index bit, splitting an old bin into two possible locations. A resize may make one insertion expensive even when average inserts are fast.

**Interview follow-up**

Will every ninth colliding key immediately become a tree? Treeification is an OpenJDK implementation choice with conditions including table capacity. On small tables growth may be preferred. Distinguish the Map contract from release-specific implementation thresholds.

In OpenJDK a bin converts to a tree when it holds more than 8 nodes (TREEIFY_THRESHOLD) and the table has at least 64 buckets (MIN_TREEIFY_CAPACITY); with fewer buckets the table resizes instead. These are implementation constants, not part of the Map contract, so quote them as OpenJDK behaviour. The guarantee that matters is that unequal keys with the same hash coexist because equals is consulted, which the runnable check for Q81 asserts with 20 colliding keys.

### Q81 [mid] equals() and hashCode() contract; mutable keys in HashMap.
qid: ec0659c2d1f6

**60-second answer**

Equality must be reflexive, symmetric, transitive and consistent. Equal objects must have equal hash codes, while collisions among unequal objects are allowed. If a field used by hashCode changes after insertion, lookup searches the new bucket and may miss the entry. Use immutable value keys such as an immutable order identifier.

**The concepts in practice**

A key Customer(email) is inserted with email A; later its email changes to B. The node stays at the location computed for A, while lookup may now search the location for B, even using the very same object. A final reference to the Customer would not stop changes to the field used for hashing.

**Interview follow-up**

How do you test a key implementation? Insert one instance, look up using a distinct but logically equal instance, then check unequal values with intentionally identical hashes. The latter must coexist, proving equals is also consulted.

Runnable evidence: [the runnable check](../examples/21_coding_interview/13_product_deck_pilot_streams_and_hashmap.java) mutates a key's hashed field after insertion (lookup with the same object misses, the entry still counts toward size, and restoring the field makes it reachable) and shows 20 unequal keys with one hash coexisting.

### Q82 [mid] Comparable vs Comparator; fail-fast vs fail-safe iterators.
qid: cc42ecfc1205
objective: comparison

**60-second answer**

Comparable supplies one natural ordering. Comparator supplies external or composed alternatives. A fail-fast ArrayList iterator may detect structural changes and throw ConcurrentModificationException on a best-effort basis. “Fail-safe” is informal: CopyOnWriteArrayList iterates a snapshot, whereas ConcurrentHashMap offers weak consistency as updates proceed.

**The concepts in practice**

Let natural ordering of Ticket use its ID while a display comparator orders by urgency then creation time. Sorting with the display comparator changes presentation without redefining identity. Removing directly from an ArrayList inside a for-each can invalidate its iterator even on one thread; use Iterator.remove when supported.

**Interview follow-up**

Why doesn't a concurrent iterator necessarily show a snapshot? Weakly consistent views can reflect some later updates. If a report requires a consistent point-in-time view, obtain a snapshot under an appropriate synchronization or versioning scheme.

### Q83 [senior] How does ConcurrentHashMap provide thread safety?
qid: d7c2919f3ca0

**60-second answer**

ConcurrentHashMap in modern JDK implementations combines volatile reads, CAS for some uncontended writes, and coordination on affected bins for competing updates. Reads generally avoid locking. Use merge(key,1,Integer::sum) for atomic increments per key. Aggregate views during writes can reflect different instants.

**The concepts in practice**

Two threads updating unrelated keys often proceed concurrently. If they update the same key with compute, their remapping functions for that key must be serialized. A slow remapping function can therefore delay competing work in an affected bin. Keep it short and avoid remote calls or side effects that require a multi-key transaction.

**Interview follow-up**

Can checking size()==0 safely decide that no work will arrive? The value is already historical when writers continue. Use explicit completion signaling, a latch, or a queue shutdown protocol for lifecycle decisions. [ConcurrentHashMap API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html)

### Q84 [fresher] Collection vs Collections; List vs Set vs Map.
qid: 36554faa0bc9
objective: comparison

**60-second answer**

Collection is the root interface for element containers such as List and Set. Collections is a utility class with algorithms and wrappers. A List preserves positional order and permits duplicates. A Set enforces uniqueness. Map is a separate key-to-value interface, exposing entries, keys and values through collection views.

**The concepts in practice**

Model shopping-cart lines as a List if ordering and repeated product entries are meaningful. Model granted roles as a Set when duplicates have no meaning. Model inventory lookup as Map<Sku,Quantity>. Collections.unmodifiableList wraps a backing list; mutations through the original reference remain visible through the wrapper.

**Interview follow-up**

When would a snapshot be preferable? At an API boundary where callers expect a stable response. Copy the collection and decide whether mutable elements themselves also require copies.

### Q85 [mid] Generics, wildcards, extends vs super, type erasure.
qid: 735885f36d26
objective: comparison

**60-second answer**

Generic types are invariant, so List<Integer> cannot be passed as List<Number>. A producer declared ? extends Number safely supplies Numbers, while ? super Integer accepts Integer values but reads generally as Object. Erasure removes most type arguments at runtime, explaining why instanceof List<String> and new T() are unavailable.

**The concepts in practice**

A function copying numeric readings can accept a source List<? extends Number> and read each as Number. A destination List<? super Integer> can receive every Integer even when its actual type is List<Object>. If List<Integer> were a subtype of List<Number>, a caller could insert a Double into an integer-only list.

**Interview follow-up**

What runtime information remains? The concrete raw class and some declaration metadata remain, but a plain list instance cannot establish that every element is a String through instanceof. Validate incoming elements or carry explicit type metadata at deserialization boundaries.
