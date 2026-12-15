# Module 03 — Collections (P0)

Hypothetical interview exercises. Java 8 introduced tree bins in HashMap; Java 21 added sequenced collections. Documentation: [Collections Framework overview](https://docs.oracle.com/en/java/javase/21/core/java-collections-framework.html) · [java.util API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/package-summary.html).

### Q64 [senior] Walk through HashMap.put in Java 8+: hashing, bucket index, collision, treeify and resize.
qid: vector-java-064
tags: vector, collections
objective: concept

**Start here: the concepts**
A HashMap is an array of buckets. A key's hash picks a bucket; entries within a bucket are chained or, when crowded, held in a red-black tree.

**What the interviewer is checking**
Accurate internals with the real thresholds, not a vague "linked list of entries".

**How I answer it**
- Hash spreading: `h ^ (h >>> 16)` mixes high bits into low bits because the index is `(n - 1) & hash` and `n` is a power of two.
- Empty bucket: store the node. Non-empty: compare hash then `equals`; an equal key replaces the value, otherwise append to the chain.
- Treeify: when a chain reaches 8 nodes and the table has at least 64 buckets, the bin becomes a tree. If the table is smaller, the map resizes instead. A tree reverts to a list at 6 nodes on resize or removal.
- Resize: default capacity 16, load factor 0.75; when size exceeds capacity × load factor, capacity doubles. Entries move to the same index or index plus old capacity, preserving chain order.
- Null key is allowed and goes to bucket 0; `HashMap` is not thread-safe.
- Tree bins order by hash, then `Comparable` if available, then identity tie-breaking, which is why keys that are `Comparable` perform better under heavy collisions.

**Trade-offs and what can go wrong**
Poor `hashCode` implementations degrade to O(log n) per bin in Java 8+ (O(n) before). Presize with `new HashMap<>(expected / 0.75 + 1)` or `HashMap.newHashMap(n)` (Java 19+) to avoid repeated resizing. Concurrent resize in old versions could loop; do not share an unsynchronised map.

**Practical check**
Create a key class with a constant `hashCode` and insert 20 keys. Debug or reflect to see tree bins appear once the table reaches 64 buckets, and compare the lookup time against good hashing.

**Follow-ups to expect**
- *Why a power-of-two capacity?* The index becomes a mask rather than a modulus, and resize splits cheaply.
- *Does iteration order stay fixed?* No guarantee; use `LinkedHashMap` for insertion order.

**60-second answer**
Hash is spread, masked to a bucket, compared by hash and equals, chained and treeified at 8 entries when the table is at least 64 wide, and resized at 75 percent load by doubling. It is unsynchronised and unordered.

**Further reading**
- [HashMap API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html)

### Q65 [senior] ConcurrentHashMap: how does it stay thread-safe without a global lock, and what does it not guarantee?
qid: vector-java-065
tags: vector, collections, concurrency
objective: concept

**Start here: the concepts**
Since Java 8, `ConcurrentHashMap` uses CAS to insert into empty bins and synchronises on the first node of a bin for updates. Reads are generally lock-free.

**What the interviewer is checking**
The Java 8 design (not the old segments) and the difference between per-operation atomicity and compound atomicity.

**How I answer it**
- Empty bucket: compare-and-set the new node. Occupied bucket: `synchronized` on the head node while traversing or modifying that bin only.
- Reads use `volatile` reads of table and node values, so they do not block and see a recent state.
- Size is tracked with striped counters (`LongAdder`-like); `size()` is an estimate under concurrency, `mappingCount()` returns a long.
- No null keys or values, because null signals absence and would make `get` ambiguous.
- Atomic compound methods: `putIfAbsent`, `computeIfAbsent`, `compute`, `merge`. The mapping function runs while the bin is locked, so keep it short, side-effect-free, and never modify the same map inside it.
- A check-then-act written by hand (`if (!map.containsKey(k)) map.put(k, v)`) is not atomic even though each call is.
- Iterators are weakly consistent: they never throw `ConcurrentModificationException` and may or may not reflect concurrent updates.

**Trade-offs and what can go wrong**
Bulk operations such as `forEach`, `reduce` and `search` take a parallelism threshold. A long-running `computeIfAbsent` can block other writers to the bin; a recursive update of the same map can deadlock or throw.

**Practical check**
Count completions per department from 8 threads using `merge(dept, 1, Integer::sum)` and compare the total against a `put(get()+1)` implementation, which loses updates.

**Follow-ups to expect**
- *HashMap versus Hashtable versus ConcurrentHashMap?* Hashtable locks the whole map per method; ConcurrentHashMap locks per bin and uses CAS; HashMap is unsynchronised.
- *Why no nulls?* `get` returning null must mean absent, and `containsKey` then `get` is not atomic.

**60-second answer**
CAS for empty bins, synchronisation on the bin head for updates, lock-free reads, striped size counters, no nulls and weakly consistent iterators. Single methods are atomic; my own check-then-act sequences are not, so I use merge or computeIfAbsent.

**Further reading**
- [ConcurrentHashMap API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html)

### Q66 [senior] ArrayList versus LinkedList versus Vector: which would you pick, with complexity?
qid: vector-java-066
tags: vector, collections
objective: comparison

**Start here: the concepts**
`ArrayList` is a resizable array, `LinkedList` is a doubly linked list (and a `Deque`), and `Vector` is a legacy synchronised array list.

**What the interviewer is checking**
Realistic judgment: array locality usually beats linked nodes even when textbook complexity suggests otherwise.

**How I answer it**
- ArrayList: O(1) indexed read, amortised O(1) append, O(n) insert or remove in the middle; growth is about 1.5×.
- LinkedList: O(1) at either end and O(1) removal through an iterator already positioned, but O(n) to reach an index, plus per-node memory and poor cache locality.
- Vector: every method synchronised, doubles on growth; legacy, and per-call locking does not make compound actions atomic.
- Default to `ArrayList`. For a queue or stack use `ArrayDeque`, which is usually faster than `LinkedList`.
- Thread-safe lists: `CopyOnWriteArrayList` for read-heavy small lists; `Collections.synchronizedList` needs manual locking when iterating.
- Preallocate with `new ArrayList<>(n)` when the size is known.

**Trade-offs and what can go wrong**
`remove(int)` versus `remove(Object)` on a `List<Integer>` is a classic bug. `subList` is a view; structural changes to the parent invalidate it.

**Practical check**
Benchmark 100,000 inserts at the front of an ArrayList versus an ArrayDeque and 100,000 random reads from each list type; expect the array structure to win on reads and the deque on front operations.

**Follow-ups to expect**
- *Why is LinkedList rarely faster?* Node allocation and pointer chasing dominate unless you hold an iterator at the position.
- *How does ArrayList grow?* A new array about 1.5× larger and a copy.

**60-second answer**
ArrayList by default, ArrayDeque for queues and stacks, LinkedList almost never, and Vector is legacy. I choose by access pattern and keep thread safety explicit.

**Further reading**
- [ArrayList API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/ArrayList.html)

### Q67 [senior] HashSet, LinkedHashSet and TreeSet: how do they differ and what do they use for identity?
qid: vector-java-067
tags: vector, collections
objective: comparison

**Start here: the concepts**
`HashSet` is backed by a `HashMap`, `LinkedHashSet` adds insertion ordering, and `TreeSet` keeps sorted order using a comparator or natural ordering.

**What the interviewer is checking**
Which equality each uses, and the sorted-set pitfall.

**How I answer it**
- HashSet: average O(1) add, remove and contains; no ordering; identity from `hashCode` and `equals`.
- LinkedHashSet: same but predictable iteration (insertion order), slightly more memory.
- TreeSet: O(log n); sorted; identity is whatever `compare` returns 0 for, not `equals`. A comparator on salary alone would drop distinct employees with the same salary.
- `TreeSet` offers navigation (`floor`, `ceiling`, `headSet`, `tailSet`, `descendingSet`).
- Elements in a sorted set must be mutually comparable or a comparator supplied; otherwise `ClassCastException`.
- Do not mutate elements' ordering fields after insertion.
- `EnumSet` is the compact, fast choice for enum values.

**Trade-offs and what can go wrong**
`TreeSet` is not thread-safe; use `ConcurrentSkipListSet` for a concurrent sorted set. `TreeSet` allows no null with natural ordering.

**Practical check**
Add three employees with equal salary to a salary-comparator `TreeSet` and see size 1. Then add a tie-breaker on ID and see size 3.

**Follow-ups to expect**
- *Which preserves duplicates?* None; use a `List` or a multiset-style `Map<K,Integer>`.
- *Why would I choose LinkedHashSet?* A de-duplicated list that keeps first-seen order.

**60-second answer**
HashSet is fast and unordered, LinkedHashSet keeps insertion order, and TreeSet sorts and uses the comparator for identity, which can hide distinct elements. I match the choice to ordering needs.

**Further reading**
- [TreeSet API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeSet.html)

### Q68 [senior] Fail-fast, weakly consistent and snapshot iterators: explain `ConcurrentModificationException` and how to avoid it.
qid: vector-java-068
tags: vector, collections, concurrency
objective: debugging

**Start here: the concepts**
Fail-fast iterators of `ArrayList` and `HashMap` compare a structural modification counter and throw if it changed unexpectedly during iteration.

**What the interviewer is checking**
You can diagnose the typical for-each-with-remove bug and pick the right replacement.

**How I answer it**
- `modCount` increments on structural changes (add, remove, resize). The iterator remembers the expected value and checks it on `next()`.
- Removing inside a for-each loop trips the check, even in a single thread.
- Safe single-thread removal: `Iterator.remove()`, `removeIf(predicate)`, or collecting into a new list.
- Multi-threaded: `ConcurrentHashMap` iterators are weakly consistent (no exception, may miss updates); `CopyOnWriteArrayList` iterators are snapshots (never see later changes, no exception).
- Fail-fast is best effort, not a guarantee, so never write correctness around the exception.
- Streams over a collection being modified are also unsafe.

**Trade-offs and what can go wrong**
`CopyOnWriteArrayList` copies the array for every write, which is fine for rarely changing listener lists and poor for frequent updates. A synchronised list still needs external locking while iterating.

**Practical check**
Remove even numbers inside a for-each loop and observe the exception (note an odd-position removal can skip the exception, a famous trap). Fix with `removeIf`.

**Follow-ups to expect**
- *Why might removing the second-last element not throw?* `hasNext()` returns false because the cursor equals the new size.
- *Can an iterator be fail-safe?* Concurrent collections are weakly consistent or snapshot, which is what people call fail-safe.

**60-second answer**
Fail-fast iterators detect structural modification through a counter and throw on a best-effort basis. I use removeIf or Iterator.remove, and for concurrency choose weakly consistent or snapshot collections deliberately.

**Further reading**
- [ConcurrentModificationException](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/ConcurrentModificationException.html)

### Q69 [senior] Immutable versus unmodifiable collections: what do `List.of`, `List.copyOf` and `Collections.unmodifiableList` actually guarantee?
qid: vector-java-069
tags: vector, collections
objective: comparison

**Start here: the concepts**
An unmodifiable wrapper blocks writes through that reference only. An immutable collection created by `List.of` or `List.copyOf` can never change, and holds its own data.

**What the interviewer is checking**
Aliasing awareness and the null-handling differences.

**How I answer it**
- `Collections.unmodifiableList(list)` is a read-only view: changes to the underlying list show through.
- `List.copyOf(list)` makes an independent immutable snapshot (Java 10+); `List.of(...)` creates one from elements (Java 9+).
- Immutable collections reject null elements with `NullPointerException`; `Arrays.asList` allows nulls but is fixed-size and backed by the array.
- `Stream.toList()` (Java 16+) returns an unmodifiable list that permits nulls; `Collectors.toList()` makes no guarantee of mutability.
- Immutable means shallow: elements can be mutable and still change.
- Use immutable collections in public APIs, records and constants; they are safe to share across threads.

**Trade-offs and what can go wrong**
`copyOf` on an already immutable collection returns the same instance (cheap). A view returned from a getter lets callers observe later internal changes, which can be a feature (live view) or a leak.

**Practical check**
Build a list, wrap it, copy it, mutate the original and print all three; then try `add` on each.

**Follow-ups to expect**
- *Does `Map.of` preserve order?* No; iteration order is unspecified and can vary between runs.
- *Is `Arrays.asList` immutable?* No; `set` works, `add` and `remove` do not.

**60-second answer**
Unmodifiable is a read-only view of something that may still change; List.of and copyOf are genuinely immutable and null-hostile. Neither makes the elements immutable.

**Further reading**
- [Immutable collection factories](https://docs.oracle.com/en/java/javase/21/core/creating-immutable-lists-sets-and-maps.html)

### Q70 [senior] LinkedHashMap as an LRU cache: show the code and discuss thread safety.
qid: vector-java-070
tags: vector, collections, coding
objective: coding

**Start here: the concepts**
`LinkedHashMap` can keep entries in access order and offers a hook, `removeEldestEntry`, called after each insertion.

**What the interviewer is checking**
Whether you know the constructor flag, the override and the limits (no concurrency, no TTL).

**How I answer it**
- Subclass `LinkedHashMap<K,V>` with `super(16, 0.75f, true)`; the `true` selects access order, so `get` moves the entry to the end.
- Override `removeEldestEntry(Map.Entry<K,V> eldest)` to return `size() > capacity`.
- Operations are O(1): a hash lookup plus relinking the doubly linked list.
- Not thread-safe: `get` mutates the order, so even reads need exclusive access. Wrap with `Collections.synchronizedMap` or guard with a lock; for contention use a library cache such as Caffeine, which adds TTL, size and statistics.
- Manual alternative: `HashMap` plus a doubly linked list of nodes, the usual whiteboard version.
- Define eviction semantics clearly: size-based only, no time expiry.

**Trade-offs and what can go wrong**
A synchronised LRU serialises all callers. Caching mutable values lets callers corrupt shared entries; cache immutable values or copies.

**Practical check**
Capacity 2: put A, B, get A, put C. B (least recently used) should be evicted. Assert keys are [A, C].

**Follow-ups to expect**
- *Complexity of get/put?* O(1) average.
- *Why not `TreeMap`?* It orders by key, not recency, and costs O(log n).

**60-second answer**
Access-ordered LinkedHashMap plus removeEldestEntry gives an O(1) LRU in a few lines. It is not thread-safe, so under contention I use Caffeine or a lock, and I cache immutable values.

**Further reading**
- [LinkedHashMap.removeEldestEntry](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/LinkedHashMap.html#removeEldestEntry(java.util.Map.Entry))

### Q71 [senior] PriorityQueue, Deque and BlockingQueue: choose the right queue for a retry scheduler and a work queue.
qid: vector-java-071
tags: vector, collections, concurrency
objective: comparison

**Start here: the concepts**
`PriorityQueue` orders by priority, `ArrayDeque` is a fast double-ended queue, and `BlockingQueue` implementations hand work between threads with waiting semantics.

**What the interviewer is checking**
Matching structure to workload and spotting the iteration-order trap.

**How I answer it**
- Retry scheduler needing "earliest due first": `DelayQueue` (blocking, elements implement `Delayed`) or `ScheduledExecutorService`; a plain `PriorityQueue` is not thread-safe.
- `PriorityQueue`: binary heap, O(log n) offer and poll, O(1) peek; iteration is not sorted; no nulls; use a comparator.
- `ArrayDeque`: stack or queue, no capacity bound, no nulls, not thread-safe.
- Work queue between producers and consumers: `ArrayBlockingQueue` (bounded array), `LinkedBlockingQueue` (optionally bounded), `SynchronousQueue` (direct hand-off), `PriorityBlockingQueue` (unbounded).
- Bounded queues give back-pressure through `put` blocking or `offer` returning false; unbounded queues hide overload until memory runs out.
- `ThreadPoolExecutor` queue choice drives behaviour (see Module 04).

**Trade-offs and what can go wrong**
An unbounded `LinkedBlockingQueue` in a pool means the pool never grows past core size and memory is the real limit. `PriorityQueue.remove(Object)` is O(n).

**Practical check**
Insert 5, 1, 3 into a `PriorityQueue` and print it, then poll repeatedly. The printed iteration is not sorted, the polling order is.

**Follow-ups to expect**
- *Top K elements?* A min-heap of size K gives O(n log K).
- *Producer faster than consumer?* Use a bounded queue and decide between blocking, dropping or rejecting.

**60-second answer**
DelayQueue or a scheduler for time-ordered retries, ArrayDeque for single-thread queues, bounded BlockingQueue for hand-off with back-pressure. PriorityQueue is a heap: poll order is sorted, iteration is not.

**Further reading**
- [BlockingQueue API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/BlockingQueue.html)

### Q72 [senior] You have a mutable key in a HashMap and lookups fail. Diagnose, then fix.
qid: vector-java-072
tags: vector, collections, debugging
objective: debugging

**Start here: the concepts**
The entry sits in the bucket chosen from the hash at insertion time. If the key's hash later changes, lookups go to a different bucket and never find it.

**What the interviewer is checking**
A systematic debugging flow: symptoms, hypothesis, evidence, fix, validation, prevention.

**How I answer it**
- Symptoms: `containsKey` false though iteration shows the entry; `remove` fails; `size` is unchanged.
- Hypothesis: the key's `hashCode` or `equals` depends on a field that changed.
- Evidence: print `key.hashCode()` before insertion and at failure time; iterate entries and compare `entry.getKey().hashCode()` with the stored bucket (a debugger or reflection can show the node's cached hash).
- Fix: use an immutable key (ID, record with final fields) or copy the key on insertion; remove the entry before changing identity fields and reinsert.
- Validation: a regression test that mutates after insertion and asserts lookups, using the corrected key type.
- Prevention: code review rule that map and set keys are immutable; wrapper types for composite keys; static analysis for mutable `hashCode` fields.

**Trade-offs and what can go wrong**
Rebuilding the map ("rehash by new HashMap(old)") works but hides the design flaw. Keys in `TreeMap` fail similarly when ordering fields change.

**Practical check**
Reproduce with a `Course` keyed by title, rename it, show the miss, then re-key by ID.

**Follow-ups to expect**
- *Can you recover without removing?* Not reliably; rebuild the map from entries using the stable identity.
- *Does a record key prevent this?* Only if its components are immutable.

**60-second answer**
Symptom is a visible entry that lookups miss; cause is a key whose hash changed. I prove it by comparing hashes before and after, switch to an immutable identity such as an ID, rebuild, add a regression test and make immutable keys a review rule.

**Further reading**
- [Map API contract note on mutable keys](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Map.html)

### Q73 [senior] Java 21 added sequenced collections. What problem did that solve?
qid: vector-java-073
tags: vector, collections, modern-java
objective: concept

**Start here: the concepts**
Before Java 21, getting the first or last element, or iterating in reverse, differed across `List`, `Deque`, `LinkedHashSet` and `SortedSet`. JEP 431 adds common interfaces: `SequencedCollection`, `SequencedSet` and `SequencedMap`.

**What the interviewer is checking**
Awareness of current Java without over-claiming usage.

**How I answer it**
- New methods: `getFirst`, `getLast`, `addFirst`, `addLast`, `removeFirst`, `removeLast` and `reversed()`, a live reversed view.
- `List.getLast()` replaces `list.get(list.size() - 1)`; `LinkedHashSet` finally supports `getFirst`.
- `SequencedMap` adds `firstEntry`, `lastEntry`, `pollFirstEntry`, `putFirst` and `sequencedKeySet`.
- Immutable collections throw `UnsupportedOperationException` for mutators.
- Backward compatibility note: library code that defined its own `getFirst` or `reversed` methods can conflict; a source-level concern when upgrading to 21.
- Migration implication: code compiled for Java 17 does not use these; mention only if the project targets 21.

**Trade-offs and what can go wrong**
`reversed()` is a view, so mutations show through. On an empty collection `getFirst` throws `NoSuchElementException`.

**Practical check**
Create an `ArrayList`, use `getLast()` and `reversed()`; run the same code on Java 17 and see the compilation error, which demonstrates the version boundary.

**Follow-ups to expect**
- *Which collections are sequenced?* `List`, `Deque`, `LinkedHashSet`, `SortedSet` (and their navigable types), `LinkedHashMap` and `SortedMap`.
- *Is `HashSet` sequenced?* No.

**60-second answer**
Java 21 unifies first, last and reverse operations across ordered collections through SequencedCollection, SequencedSet and SequencedMap. It is useful but version-specific, so I only use it when the target is 21 or higher.

**Further reading**
- [JEP 431: Sequenced Collections](https://openjdk.org/jeps/431)

### Q74 [senior] How would you sort and group a list of employees by department and show the top earner in each?
qid: vector-java-074
tags: vector, collections, streams, coding
objective: coding

**Start here: the concepts**
Group first by department, then reduce each group to its maximum by salary. Streams express this with a downstream collector.

**What the interviewer is checking**
Collector fluency and null/empty edge cases. Also see Q8 for distinct counts.

**How I answer it**
- `Map<String, Optional<Employee>> top = emps.stream().collect(groupingBy(Employee::dept, maxBy(comparingInt(Employee::salary))));`
- To avoid Optional values use `toMap(Employee::dept, Function.identity(), BinaryOperator.maxBy(comparingInt(Employee::salary)))`.
- For deterministic ordering use `TreeMap::new` in `groupingBy` or sort entries afterwards.
- Ties: decide the rule (first seen, lowest ID) and encode it in the comparator via `thenComparing`.
- Empty input returns an empty map; an employee with null department fails in `groupingBy`; reject or classify it explicitly.
- Complexity: O(n) grouping plus O(1) per element for max.

**Trade-offs and what can go wrong**
`groupingBy` produces a `HashMap` with unspecified order. A parallel stream with a non-associative reducer is wrong. For large data do the aggregation in SQL.

**Practical check**
Test with ties and an empty list; assert deterministic output with `TreeMap`.

**Follow-ups to expect**
- *Second highest salary overall?* Sort descending, skip the first distinct value, or use two passes.
- *Average per department?* `averagingInt` as the downstream collector.

**60-second answer**
groupingBy department with maxBy downstream, or toMap with BinaryOperator.maxBy to avoid Optionals. I define tie-breaks in the comparator, use TreeMap for stable order, and push big aggregations to SQL.

**Further reading**
- [Collectors API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Collectors.html)

### Q75 [senior] Pick the collection for each: de-duplicate preserving order, count frequency, LRU, sorted leaderboard, thread-safe listener list.
qid: vector-java-075
tags: vector, collections
objective: comparison

**Start here: the concepts**
Choose by operations, ordering, concurrency and memory, then state complexity for each.

**What the interviewer is checking**
Fast, justified selection under time pressure.

**How I answer it**
- De-duplicate, keep first-seen order: `LinkedHashSet` (O(1) add).
- Frequency count: `HashMap<K,Integer>` with `merge(k, 1, Integer::sum)`; `ConcurrentHashMap` or `LongAdder` values under concurrency.
- LRU: access-ordered `LinkedHashMap` with `removeEldestEntry`, or Caffeine.
- Leaderboard sorted by score with ties: `TreeSet` with a comparator including an ID tie-breaker, or a heap for top K; `ConcurrentSkipListSet` if concurrent.
- Listener list read often, changed rarely: `CopyOnWriteArrayList`.
- Stack: `ArrayDeque`; set of enum flags: `EnumSet`; fixed immutable constants: `List.of` / `Map.of`.
- Always state the capacity or ordering assumptions you rely on.

**Trade-offs and what can go wrong**
Picking `LinkedList` for a queue, `Hashtable` for a thread-safe map or `Vector` out of habit are common reviewer flags.

**Practical check**
Pick three of the five and write a short test showing the ordering or concurrency property you chose it for.

**Follow-ups to expect**
- *What if the leaderboard has millions of rows?* Keep it in the database or a sorted structure in a cache and page with keyset pagination.
- *Why not a plain `HashMap` for concurrent counts?* Lost updates and potential corruption.

**60-second answer**
LinkedHashSet, merge-based HashMap, access-ordered LinkedHashMap, TreeSet with a tie-breaker, CopyOnWriteArrayList. I name complexity and the property that decides each choice.

**Further reading**
- [Collections Framework overview](https://docs.oracle.com/en/java/javase/21/core/java-collections-framework.html)

### Q76 [senior] Predict the result: `List<Integer> list = new ArrayList<>(List.of(1,2,3)); list.remove(1);` then `list.remove(Integer.valueOf(1));`.
qid: vector-java-076
tags: vector, collections
objective: concept

**Start here: the concepts**
`List` has two overloads: `remove(int index)` and `remove(Object o)`. A primitive int argument selects the index form; a boxed `Integer` selects the object form.

**What the interviewer is checking**
Overload resolution applied to collections (see Q34).

**How I answer it**
- `list.remove(1)` removes the element at index 1, leaving [1, 3].
- `list.remove(Integer.valueOf(1))` removes the first element equal to 1, leaving [3].
- Overload resolution prefers an exact primitive match before boxing, so the primitive wins.
- The same trap exists for `Set<Integer>`: its `remove` takes an `Object`, so `remove(1)` boxes and removes the value, not an index.
- `List.of(...)` is immutable, hence copying into an `ArrayList` first; calling `remove` on it throws.
- Safer style: `removeIf(x -> x == 1)` when you mean a value.

**Trade-offs and what can go wrong**
Mixed primitives and wrappers in service code cause this silently; static analysis rules and code review catch it.

**Practical check**
Run both calls on a fresh list each time and print the results; then try on `Set<Integer>`.

**Follow-ups to expect**
- *What does `List.of(1,2,3).remove(0)` do?* Throws `UnsupportedOperationException`.
- *Why is the compile-time type decisive?* Overloads are selected at compile time.

**60-second answer**
remove(1) with an int removes by index, remove(Integer.valueOf(1)) removes by value. Compile-time overload resolution prefers the primitive; I use removeIf when I mean a value.

**Further reading**
- [List API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html)

### Q77 [senior] When does `Collections.sort` or `List.sort` become a bottleneck, and what does stability buy you?
qid: vector-java-077
tags: vector, collections, performance
objective: concept

**Start here: the concepts**
Object sorting uses TimSort, a stable merge/insertion hybrid with O(n log n) worst case and O(n) on nearly sorted input. Primitive arrays use dual-pivot quicksort and are not stable (stability is irrelevant for primitives).

**What the interviewer is checking**
Understanding of what stable means in practice and of the comparator contract.

**How I answer it**
- Stable: equal elements keep their prior relative order, which allows multi-key sorting by sorting on the secondary key first, or chaining comparators.
- Comparator must be consistent and transitive; violations can raise `IllegalArgumentException` ("Comparison method violates its general contract").
- Sorting many objects by an expensive computed key repeatedly is slow; precompute the key or use a Schwartzian-style decorate-sort.
- `parallelSort` helps on large arrays across cores, not on small ones.
- Sorting in memory is bound by RAM; for huge data sort in the database with an index or use external sort.
- Sorting just to get top K wastes work: use a heap (O(n log K)) or `Collectors` with limit on a sorted stream only when n is small.

**Trade-offs and what can go wrong**
Sorting a shared list while another thread reads it is a data race. Floating-point NaN in comparators needs `Double.compare`.

**Practical check**
Sort employees by department, then stable-sort by salary and confirm department order is preserved among equal salaries.

**Follow-ups to expect**
- *Why is `a - b` a bad comparator?* Integer overflow can flip the sign.
- *When to use `parallelSort`?* Large arrays on a multi-core machine after measuring.

**60-second answer**
List sorting is a stable TimSort, O(n log n), good on partially sorted data; comparators must be consistent. For top K I use a heap, for huge data I push sorting to the database.

**Further reading**
- [Arrays.sort notes](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html)

### Q78 [senior] 25 tricky collections questions: a rapid-fire list with the answer to each.
qid: vector-java-078
tags: vector, collections
objective: concept

**Start here: the concepts**
Short, precise facts are what interviewers use to probe whether your knowledge is real. Each line below is a prompt and the answer to say.

**What the interviewer is checking**
Speed and precision.

**How I answer it**
1. Can a HashMap hold a null key? Yes, one, in bucket 0; Hashtable and ConcurrentHashMap reject nulls.
2. Default HashMap capacity and load factor? 16 and 0.75.
3. When does a bucket treeify? 8 entries and table at least 64; otherwise resize.
4. When does a tree untreeify? At 6 or fewer on resize or removal.
5. Does TreeMap allow a null key? Not with natural ordering (NPE); a custom comparator may allow it.
6. Is `HashSet` backed by a map? Yes, a `HashMap` with a dummy value.
7. ArrayList growth factor? About 1.5×.
8. Can you modify a `HashMap` while iterating its `keySet`? Not structurally, except via the iterator.
9. `Arrays.asList(1,2).add(3)`? `UnsupportedOperationException`; fixed size.
10. `List.of(null)`? `NullPointerException`.
11. `Map.of` with duplicate keys? `IllegalArgumentException`.
12. `Collections.emptyList()` mutable? No.
13. `PriorityQueue` iteration sorted? No.
14. `ArrayDeque` allow null? No.
15. `LinkedList` allow null? Yes.
16. `CopyOnWriteArrayList` iterator sees updates? No, a snapshot.
17. `ConcurrentHashMap.size()` exact? An estimate during updates.
18. `IdentityHashMap` compares by? Reference equality.
19. `WeakHashMap` entries removed when? The key is only weakly reachable and GC clears it.
20. `EnumMap` iteration order? The enum's declaration order.
21. `TreeMap.firstKey()` on empty? `NoSuchElementException`; `firstEntry()` returns null.
22. `HashMap.keySet().remove(k)`? Removes the mapping; the view is live.
23. `Collections.synchronizedList` iteration needs? Manual synchronisation on the list.
24. `Iterator.remove()` called twice? `IllegalStateException`.
25. `subList(0, 2).clear()`? Removes those elements from the parent list.

**Trade-offs and what can go wrong**
Memorising without understanding fails the follow-up "why". Pick five and be able to explain the mechanism behind each.

**Practical check**
Write one-line tests for items 9, 10, 11, 21 and 25 and run them.

**Follow-ups to expect**
- *Why does `HashSet` use a dummy value?* It reuses the HashMap implementation, trading a small memory cost for simplicity.
- *Which of these changed in Java 21?* Sequenced collections added methods; none of the behaviours above changed.

**60-second answer**
I keep a mental table of null policies, ordering guarantees, thresholds and exceptions, and for any answer I can explain the mechanism that causes it.

**Further reading**
- [Collections Framework annotated outline](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/doc-files/coll-index.html)
