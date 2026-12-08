# Python Interview — Question Index

A single reference mapping interview questions to where they're demonstrated in this repo.
**Click any `→ file.py:LX` link** to jump straight to that line in the editor.

- **Part 1 — Hands-On Topics**: every question here has a runnable example in one of the 13
  numbered folders. Read the Q&A, then click through and run the file yourself.
- **Part 2 — Reference Topics**: covered in the source interview-prep material but with no
  runnable example in this repo (Apache Camel, Couchbase, Airflow, Terraform/Databricks, Java
  migration, and more). No links — concept-only.

Use your editor's outline/symbol view (VS Code: `Ctrl+Shift+O`) to jump between the sections
below, or `Ctrl+F` for a specific keyword.

> **The answers here are deliberately short** — one or two lines, enough to jog your memory.
> For the full treatment of any topic below (multi-paragraph answers, trade-offs, failure modes,
> Java contrasts, hands-on drills and a "60-second spoken answer"), go to the matching document
> in **[`deep_dive/`](deep_dive/)**. The map:

| This index's section | Deep dive |
|---|---|
| 01 Python Core — data structures | [01 — Data structures + `collections`](deep_dive/01_data_structures_collections.md) |
| 01 Python Core — comprehensions, map/filter/reduce | [02 — Comprehensions, `map`/`filter`/`reduce`](deep_dive/02_comprehensions_map_filter_reduce.md) |
| 01 Python Core — decorators | [03 — Custom decorators](deep_dive/03_decorators.md) |
| 01 Python Core — generators/iterators | [04 — Generators, iterators, iterables](deep_dive/04_generators_iterators.md) |
| 01 Python Core — context managers, descriptors, metaclasses | [05 — Context managers, descriptors, metaclasses](deep_dive/05_context_managers_descriptors_metaclasses.md) |
| 01 Python Core — OOP / MRO | [06 — OOP in depth: inheritance and MRO](deep_dive/06_oop_inheritance_mro.md) |
| 01 Python Core — exceptions | [08 — Error handling](deep_dive/08_error_handling.md) |
| 01 Python Core — variable scope / namespaces | [22 — Variable scope, declaration and namespaces](deep_dive/22_variable_scope_namespaces.md) |
| 01 Python Core — abstract classes / `Protocol` | [23 — Abstract base classes, interfaces and `Protocol`](deep_dive/23_abstract_classes_interfaces.md) |
| 01 Python Core — language basics | [24 — Python basics that still get asked at senior level](deep_dive/24_python_basics_essentials.md) |
| 01 Python Core — multi-level `except`, `with` | [25 — Multi-level exception handling and `with`](deep_dive/25_nested_exception_handling.md) |
| 01 Python Core — `@classmethod`/`@staticmethod`/`@property` | [33 — Methods and the built-in decorators](deep_dive/33_methods_and_builtin_decorators.md) |
| 02 Concurrency | [07 — Concurrency](deep_dive/07_concurrency.md) |
| 03 Pandas | [09 — Pandas for data handling](deep_dive/09_pandas.md) |
| 05 FastAPI / REST | [10 — Django / Flask / FastAPI](deep_dive/10_web_frameworks.md) |
| 06 Kafka — core concepts | [13 — Kafka core](deep_dive/13_kafka_core.md) |
| 06 Kafka — delivery semantics | [14 — Pipelines & delivery semantics](deep_dive/14_kafka_pipelines_delivery_semantics.md) |
| 06 Kafka — retry/DLQ | [15 — Failure handling](deep_dive/15_kafka_failure_handling.md) |
| 06 Kafka — schema registry | [16 — Schema management](deep_dive/16_kafka_schema_management.md) |
| 06 Kafka — client config & Aurora sink | [31 — Kafka config & integration from Python](deep_dive/31_kafka_python_integration.md) |
| 07 Caching | [17 — Caching mechanisms](deep_dive/17_caching.md) |
| 07 Queues | [18 — Queue-based architectures](deep_dive/18_queue_architectures.md) |
| 08 Scaling & resilience | [12 — Scaling applications](deep_dive/12_scaling_applications.md) |
| Part 2 — monitoring/alerting | [19 — Production stability, alerting & monitoring](deep_dive/19_production_stability_monitoring.md) |
| 10 GenAI / LLM | [20 — AI-first technologies](deep_dive/20_ai_first_technologies.md) |
| 09 Large files / streaming | [30 — Handling a 100GB file](deep_dive/30_large_file_processing.md) |
| 14 Airflow & orchestration | [34 — Airflow and workflow orchestration](deep_dive/34_airflow_orchestration.md) |
| 11 Coding challenges | [26 — Three design-coding problems](deep_dive/26_coding_design_problems.md) |
| 12 Framework internals | [11 — Python framework development](deep_dive/11_python_framework_development.md) |
| 13 Zero-downtime changes | [27 — Zero-downtime production changes](deep_dive/27_zero_downtime_production_changes.md) |
| 13 Observability | [28 — Observability in a distributed system](deep_dive/28_observability_distributed_systems.md) |
| 13 Capacity planning / scaling TPS | [29 — Scaling 100 to 600 TPS](deep_dive/29_capacity_scaling_tps.md) |
| 13 AI leverage & impact stories | [32 — Leveraging AI, and the customer-impact story](deep_dive/32_ai_leverage_and_impact_stories.md) |
| Part 2 — Java migration | [21 — Java → Python bridge](deep_dive/21_java_to_python_bridge.md) |

---

## Part 1 — Hands-On Topics (click through to the example)

### 01 — Python Core

**`01_data_structures.py`**

- **Q:** Why choose a tuple over a list, and when can a tuple NOT be used as a dict key?
  **A:** Tuples are immutable and (if every element is hashable) hashable — safe as dict keys or
  set members. A tuple containing a mutable object like a list is still not hashable.
  → [01_data_structures.py:15](01_python_core/01_data_structures.py#L15)
  **Start here: the concepts**
  A dictionary needs a stable way to locate each key. A tuple fixes which objects occupy its slots. Try storing a fare under (`'DEL'`, `'BOM'`), then try a tuple containing a list of stops. The second insertion raises `TypeError` because hashing that tuple also requires hashing the list.
- **Q:** What's the classic "mutable default argument" bug?
  **A:** Default values are evaluated once at function-definition time, so a mutable default
  (list/dict) is silently shared and accumulates state across calls. Use `None` as a sentinel.
  → [01_data_structures.py:36](01_python_core/01_data_structures.py#L36)
  **Start here: the concepts**
  Python creates the default list when it executes the function definition. If two calls omit that argument, both receive the same list object. Predict the output of two consecutive calls that each append one item. To give each caller its own list, create it inside the function when the argument is omitted.
- **Q:** Does a dict preserve insertion order when you overwrite an existing key's value?
  **A:** Yes — the key keeps its original position; only a brand-new key is appended at the end.
  → [01_data_structures.py:57](01_python_core/01_data_structures.py#L57)
  **Start here: the concepts**
  Picture a queue of order IDs beside a lookup table of statuses. Updating an existing order changes its status in place. Deleting its key and inserting it again gives it a new position at the end. Check the difference by printing `list(orders)` after each operation. Insertion order is a language guarantee from Python 3.7.
- **Q:** How do you find the top-k most frequent items, or check if two words are anagrams, cheaply?
  **A:** `collections.Counter` — `most_common(k)`, and two Counters compare equal iff the words
  are anagrams of each other.
  → [01_data_structures.py:66](01_python_core/01_data_structures.py#L66)
  **Start here: the concepts**
  A frequency table stores one integer per distinct item. Counting the letters in `listen` and `silent` gives the same keys and counts. Checking sets alone would also accept `aab` and `abb`, which have different counts. For case-insensitive matching, agree on normalization before counting.
- **Q:** What's the cleanest way to group items into a dict of lists without `if key not in d` checks?
  **A:** `collections.defaultdict(list)`.
  → [01_data_structures.py:74](01_python_core/01_data_structures.py#L74)
  **Start here: the concepts**
  When a new department appears in a feed, its group needs a fresh list. With `groups = defaultdict(list)`, evaluating `groups[dept]` creates and stores that list on the first lookup. Later rows append to it. Use `groups.get(dept)` if a read should leave an absent department absent.
- **Q:** Why is `deque` preferred over `list` for a queue or a sliding window?
  **A:** `list.pop(0)`/`insert(0, x)` are O(n) — every element shifts; `deque` gives O(1) at both
  ends, and `maxlen` gives a free fixed-size ring buffer.
  → [01_data_structures.py:83](01_python_core/01_data_structures.py#L83)
  **Start here: the concepts**
  A queue processes the oldest pending item first. Removing index zero from a list shifts the remaining references. A deque can remove the leftmost item without shifting the queue. Try appending a fourth item to `deque([1, 2, 3], maxlen=3)`: the oldest item drops out. That policy fits a recent-history window but could silently discard an unprocessed job.
- **Q:** How do you build an O(1) get/put LRU cache using only stdlib?
  **A:** `collections.OrderedDict` + `move_to_end()` on every access + `popitem(last=False)` to
  evict the least-recently-used entry.
  → [01_data_structures.py:104](01_python_core/01_data_structures.py#L104)
  **Start here: the concepts**
  An LRU cache remembers both a value and the order in which keys were last used. With capacity two, store A and B, read A, then store C. B should be evicted because the read made A recent again. Check that overwriting a key also refreshes its position. The usual constant-time estimate assumes ordinary hash-table behavior.
- **Q:** What's `ChainMap` for?
  **A:** Layering multiple dicts into one read view without copying — e.g. CLI args override env
  vars override defaults.
  → [01_data_structures.py:134](01_python_core/01_data_structures.py#L134)
  **Start here: the concepts**
  A settings lookup may need command-line options, environment settings and defaults in that order. A ChainMap searches the first mapping, then proceeds until it finds the key. Changes to an underlying mapping remain visible. Writing through the ChainMap affects the first mapping, even when the old value came from a later one.
- **Q:** How do you remove duplicates from a list while preserving order?
  **A:** `list(dict.fromkeys(items))` — O(n); `list(set(items))` is also O(n) but loses order.
  → [01_data_structures.py:142](01_python_core/01_data_structures.py#L142)
  **Start here: the concepts**
  Suppose a job receives IDs B, A, B. The result should be B, A because the first appearance sets the position. Dictionary keys are unique and preserve insertion order on Python 3.7+. This approach needs hashable IDs. For records stored as dictionaries, track a hashable field such as the order ID instead.

**`02_comprehensions.py`**

- **Q:** List comprehension vs. generator expression — when does the memory difference matter?
  **A:** A list comprehension materializes everything (O(n) memory); a generator expression
  yields lazily (constant extra storage for a simple transform over a streamed input) — use it when you only iterate once or feed `sum`/`any`/`max`.
  → [02_comprehensions.py:22](01_python_core/02_comprehensions.py#L22)
  **Start here: the concepts**
  For a single pass over a large file, a generator expression can hand each transformed line directly to its consumer. A list keeps every result available for indexing and a second pass. Try summing the same generator twice: the second sum is zero because the iterator is exhausted. A generator can still retain its input or other state.
- **Q:** Does the loop variable in a comprehension leak into the enclosing scope?
  **A:** No, in Python 3 each comprehension has its own scope — except the walrus operator `:=`,
  which deliberately binds in the enclosing scope.
  → [02_comprehensions.py:49](01_python_core/02_comprehensions.py#L49)
  **Start here: the concepts**
  Set x to 99, then evaluate `[x * 2 for x in range(3)]`. The result is [0, 2, 4] and the outer x still holds 99. The loop target belongs to the comprehension. In `[(last := n) for n in range(3)]`, the assignment expression deliberately updates last in the surrounding scope.
- **Q:** Why do lambdas created inside a loop all return the same (final) value?
  **A:** Closures capture variables, not values — fix by binding the current value as a default
  argument: `lambda i=i: i`.
  → [02_comprehensions.py:61](01_python_core/02_comprehensions.py#L61)
  **Start here: the concepts**
  Imagine registering three callbacks now and invoking them after the loop. They all look up the same loop variable when called, by which time it holds the final value. A default parameter is evaluated when each lambda is created, giving that callback its own binding. Predict the difference for a loop over 0, 1 and 2.
- **Q:** Can a comprehension handle per-item exceptions?
  **A:** No — wrap the risky call in a small helper that returns a sentinel on failure, then
  filter the sentinel out.
  → [02_comprehensions.py:70](01_python_core/02_comprehensions.py#L70)
  **Start here: the concepts**
  Parsing the strings '3', 'bad' and '0' should keep both integers. A comprehension cannot contain a try statement. Use a loop with try/except ValueError around the conversion, or call a helper that returns a distinct failure sentinel. Filtering on truthiness would drop the valid zero.

**`03_decorators.py`**

- **Q:** What does `@functools.wraps` actually fix?
  **A:** Without it, the wrapper replaces the original function's `__name__`/`__doc__`, breaking
  introspection, logging, and any framework routing that depends on them.
  → [03_decorators.py:15](01_python_core/03_decorators.py#L15)
  **Start here: the concepts**
  After decoration the function name refers to the wrapper. An introspection tool needs a route back to the original function to find its signature. Applying wraps to the wrapper copies selected metadata and sets __wrapped__. Check the public name and inspect.signature before and after decorating.
- **Q:** How do you write a decorator that itself takes arguments, like `@retry(times=3)`?
  **A:** Add a third nesting level — an outer factory function that receives the arguments and
  returns the actual decorator.
  → [03_decorators.py:38](01_python_core/03_decorators.py#L38)
  **Start here: the concepts**
  Separate three moments: evaluating retry(times=3) creates a decorator that remembers the limit; applying it receives the function once; calling the resulting wrapper runs the attempt loop. Count attempts per invocation inside the wrapper so one caller cannot consume another caller's retry allowance.
- **Q:** In what order do stacked decorators run?
  **A:** Applied bottom-up at definition time (`@a @b def f` → `f = a(b(f))`), but the outermost
  one runs first at call time.
  → [03_decorators.py:72](01_python_core/03_decorators.py#L72)
  **Start here: the concepts**
  Read the example as bold(italic(text)). Calling the result enters bold first. It calls italic, which calls the original function and wraps its return value. Bold then wraps that string, producing `<b><i>hi</i></b>`. This distinguishes wrapper entry order from the order in which return values are transformed.
- **Q:** When do you need a class-based decorator instead of a function-based one?
  **A:** A callable class is one way to expose state across calls (a call counter, a cache) —
  implement `__init__`/`__call__` and use `functools.update_wrapper`.
  → [03_decorators.py:99](01_python_core/03_decorators.py#L99)
  **Start here: the concepts**
  A counter can live in a closure using nonlocal or on a callable instance as self.calls. Choose the instance when callers should inspect or reset the counter through a named attribute. In the example, decorating ping creates one counter instance; two calls to ping leave ping.calls equal to 2.
- **Q:** How would you implement a thread-safe rate limiter as a decorator?
  **A:** A token-bucket counter protected by a `threading.Lock`, replenished based on elapsed
  time on each call.
  → [03_decorators.py:147](01_python_core/03_decorators.py#L147)
  **Start here: the concepts**
  A token bucket tracks available capacity and the last refill time. Two threads reading the last token simultaneously can both admit a call. Under one lock, refill from a monotonic clock and claim the token. Release the lock before running the wrapped function.

**`04_generators_iterators.py`**

- **Q:** What's the difference between an iterable and an iterator?
  **A:** An iterable implements `__iter__` and can be iterated many times; an iterator implements
  `__next__`, is single-pass, and returns itself from `__iter__`.
  → [04_generators_iterators.py:13](01_python_core/04_generators_iterators.py#L13)
  **Start here: the concepts**
  A list is a reusable source. Calling iter on it twice creates independent cursors. A file iterator is itself a cursor: read one line through either reference and both now point past that line. Test a function that loops twice with both inputs.
- **Q:** What does `yield` actually do to a function's execution?
  **A:** Calling a generator function doesn't run its body — it returns a generator object; each
  `next()` runs until the next `yield`, returns that value, and freezes the frame's local state.
  → [04_generators_iterators.py:46](01_python_core/04_generators_iterators.py#L46)
  **Start here: the concepts**
  At yield, the caller receives a value while the generator keeps its local variables and its position. A second next resumes after the yield. Creating the generator alone does not execute the body, so even an error on its first line is deferred until iteration.
- **Q:** What does `yield from` do?
  **A:** Delegates to a sub-iterator, yielding every item it produces and forwarding
  `send()`/`throw()` — the clean way to write a recursive generator (e.g. flattening nested lists).
  → [04_generators_iterators.py:83](01_python_core/04_generators_iterators.py#L83)
  **Start here: the concepts**
  Imagine a parser yielding records from several files. Delegating to a subgenerator with yield from passes its yielded records to the outer caller. It also forwards operations such as send and lets the outer generator capture the subgenerator's return value when it finishes.
- **Q:** How does `generator.send()` work, and what must happen before you call it?
  **A:** It resumes the generator and makes the paused `yield` expression evaluate to the sent
  value — the generator must first be primed with a `next()` (or `send(None)`).
  → [04_generators_iterators.py:98](01_python_core/04_generators_iterators.py#L98)
  **Start here: the concepts**
  In a running-average coroutine, the expression containing yield receives the next submitted measurement. First use next or send(None) to reach that suspension point. Sending a measurement before the first yield fails because no suspended expression can receive it.
- **Q:** Which `itertools` functions come up constantly in interviews?
  **A:** `islice` (lazy slicing), `groupby` (groups only *consecutive* equal keys — sort first),
  `accumulate` (running totals), and hand-building a `batched()` helper for chunked processing.
  → [04_generators_iterators.py:118](01_python_core/04_generators_iterators.py#L118)
  **Start here: the concepts**
  Use islice to preview three rows of a stream and chain to join consecutive streams. For groupby, try keys A, B, A: it produces three adjacent groups. Sort first if the requirement is one group per distinct key and the input fits memory.

**`05_context_managers.py`**

- **Q:** What's the contract between `with` and `__enter__`/`__exit__`?
  **A:** `__enter__`'s return value is bound by `as`; `__exit__(exc_type, exc, tb)` always runs,
  even on exception, and returning `True` from it suppresses the exception.
  → [05_context_managers.py:15](01_python_core/05_context_managers.py#L15)
  **Start here: the concepts**
  The value bound after as comes from enter. Once entry succeeds, exit runs even if the body raises. For a file this means the descriptor closes during unwinding. If entry itself fails, that manager must clean up anything it already acquired.
- **Q:** How do you turn a generator function into a context manager?
  **A:** `@contextlib.contextmanager` — code before `yield` is `__enter__`; code in a `finally`
  after `yield` is `__exit__`.
  → [05_context_managers.py:45](01_python_core/05_context_managers.py#L45)
  **Start here: the concepts**
  Acquire before yield, yield the resource once, and release it in finally. With contextmanager, a failure in the with block is raised back at the yield. Catching and swallowing it there makes the caller believe the operation succeeded.
- **Q:** How do you manage an unknown-at-write-time number of context managers?
  **A:** `contextlib.ExitStack` — `stack.enter_context(...)` for each one; all close in reverse
  order automatically, even on error.
  → [05_context_managers.py:71](01_python_core/05_context_managers.py#L71)
  **Start here: the concepts**
  ExitStack records successful acquisitions. If opening the third of five files fails, leaving the stack closes the first two in reverse order. Register a cleanup as soon as the corresponding resource exists so a partial setup is recoverable.
- **Q:** What does an async context manager look like, and where does this project use one?
  **A:** `@contextlib.asynccontextmanager` — same enter/exit shape with `await`; this is exactly
  the pattern used for a Kafka producer's lifecycle and a FastAPI DB session.
  → [05_context_managers.py:91](01_python_core/05_context_managers.py#L91)
  **Start here: the concepts**
  A network client may need to await its connection pool closing. Async with awaits both entry and exit, including on exceptions in the body. Share a client over the intended application lifetime and close it after outstanding requests finish.

**`06_descriptors_metaclasses.py`**

- **Q:** What is a descriptor, and how is `@property` "just" one?
  **A:** Any object defining `__get__`/`__set__`/`__delete__` and stored as a class attribute;
  `property` is a built-in *data* descriptor, which is why it beats instance `__dict__`.
  → [06_descriptors_metaclasses.py:12](01_python_core/06_descriptors_metaclasses.py#L12) (`@property` desugaring: [line 50](01_python_core/06_descriptors_metaclasses.py#L50))
  **Start here: the concepts**
  Attribute lookup can invoke an object stored on the class. A property uses that hook so reading order.total calls a getter with the order instance. A validating setter can reject an invalid change before the underlying value changes.
- **Q:** What is a metaclass, and when would you actually reach for one?
  **A:** The class of a class (`type` is the default) — controls how the class OBJECT itself is
  created; useful for enforcing a rule on every subclass at class-definition time.
  → [06_descriptors_metaclasses.py:87](01_python_core/06_descriptors_metaclasses.py#L87)
  **Start here: the concepts**
  An instance is built by its class; a class is built by its metaclass. To see the distinction, register class declarations by name when the class is created, then instantiate two objects. Registration should happen once per declaration.
- **Q:** What's usually a better alternative to a custom metaclass?
  **A:** `__init_subclass__` — a hook on the parent that fires whenever a subclass is defined
  (e.g. building a plugin registry), with none of the metaclass machinery.
  → [06_descriptors_metaclasses.py:115](01_python_core/06_descriptors_metaclasses.py#L115)
  **Start here: the concepts**
  If every subclass should declare a format name, check it in __init_subclass__. A class decorator works when only explicitly marked classes need processing. Both keep the rule close to the classes that use it.

**`07_oop_inheritance_mro.py`**

- **Q:** What's the difference between multilevel and multiple inheritance?
  **A:** Multilevel is a chain (`C(B)`, `B(A)`); multiple is several bases at once
  (`class C(A, B)`), which introduces the diamond problem.
  → [07_oop_inheritance_mro.py:13](01_python_core/07_oop_inheritance_mro.py#L13)
  **Start here: the concepts**
  A Manager inheriting from Employee inheriting from Person is a chain. A Report inheriting both serialization and validation behavior has two direct bases. Trace the method search order before deciding which implementation handles a call.
- **Q:** How does Python resolve the diamond problem, and what does `super()` actually call?
  **A:** C3 linearization (the MRO) lists each class exactly once; `super()` calls the NEXT class
  in the *instance's* MRO — not necessarily the literal parent — which is what makes cooperative
  multiple inheritance work.
  → [07_oop_inheritance_mro.py:48](01_python_core/07_oop_inheritance_mro.py#L48)
  **Start here: the concepts**
  When two base classes inherit a shared ancestor, Python constructs a single consistent method resolution order. In a cooperative method, super continues from the current class in the actual instance's order. Inspect type(obj).__mro__ to predict the next call.
- **Q:** How do you write cooperative `__init__` methods across multiple inheritance?
  **A:** Every class accepts `**kwargs`, pops what it needs, and calls
  `super().__init__(**kwargs)` — the chain terminates at `object`.
  → [07_oop_inheritance_mro.py:80](01_python_core/07_oop_inheritance_mro.py#L80)
  **Start here: the concepts**
  Give each initializer a named argument it owns and forward remaining arguments with super. An omitted super call cuts off later initializers; a leftover keyword reaching object signals that no class claimed it.
- **Q:** What's a mixin, and where should it sit in the base-class list?
  **A:** A small, focused class adding one capability, not meant to stand alone — place it to
  the LEFT of the main base so its methods win in the MRO.
  → [07_oop_inheritance_mro.py:109](01_python_core/07_oop_inheritance_mro.py#L109)
  **Start here: the concepts**
  A logging mixin can record a request and delegate with super. Put it before the implementation it wraps in the resolution order. Check the actual MRO and test that the underlying operation still runs exactly once.
- **Q:** How do you enforce that a class can't be instantiated until it implements certain methods?
  **A:** `abc.ABC` + `@abstractmethod`.
  → [07_oop_inheritance_mro.py:127](01_python_core/07_oop_inheritance_mro.py#L127)
  **Start here: the concepts**
  Mark required operations abstract on an ABC. Instantiating an unfinished subclass raises TypeError, so a plugin registration test can catch a missing operation at startup. A method with the wrong signature still needs a separate check.

**`08_exception_handling.py`**

- **Q:** What's the exact role of `try`/`except`/`else`/`finally`?
  **A:** `else` runs ONLY if no exception occurred (keep the success path out of `try` so its own
  errors aren't accidentally caught); `finally` always runs, even after `return`.
  → [08_exception_handling.py:16](01_python_core/08_exception_handling.py#L16)
  **Start here: the concepts**
  Put the operation that might fail in try, recovery for the expected failure in except, success-only work in else and cleanup in finally. This keeps errors from success-only work from being mistaken for the original failure.
- **Q:** How do you design a custom exception hierarchy?
  **A:** One `AppError(Exception)` base per application so callers can catch the whole family,
  then specific subclasses carrying structured context (e.g. a `field` attribute).
  → [08_exception_handling.py:38](01_python_core/08_exception_handling.py#L38)
  **Start here: the concepts**
  Give callers a common application exception for broadly handling failures, with specific subclasses where recovery differs. A missing order might become a 404; an unavailable store might warrant a retry. Preserve enough context to distinguish them.
- **Q:** What does `raise NewError(...) from original_error` actually do?
  **A:** Chains the exceptions — the original is stored on `__cause__` and both tracebacks print,
  instead of losing the root cause.
  → [08_exception_handling.py:72](01_python_core/08_exception_handling.py#L72)
  **Start here: the concepts**
  When parsing an order fails, raise the domain error from the parsing error. The caller can handle the domain type and the traceback still identifies the failing conversion. Test the outer exception's __cause__ to verify the link.
- **Q:** EAFP vs. LBYL — which is idiomatic Python, and why?
  **A:** EAFP (try it, catch the exception) is preferred — it avoids the race condition and
  double-lookup that LBYL (`if x in d: d[x]`) is prone to.
  → [08_exception_handling.py:95](01_python_core/08_exception_handling.py#L95)
  **Start here: the concepts**
  Checking that a file exists and then opening it leaves a race if it disappears between operations. Open it directly and catch FileNotFoundError around that call. Handle permission failures separately because recovery differs.
- **Q:** What's the "return in finally" footgun?
  **A:** A `return` inside `finally` silently overrides and discards both the `try`'s return
  value AND any in-flight exception — never do it.
  → [08_exception_handling.py:112](01_python_core/08_exception_handling.py#L112)
  **Start here: the concepts**
  A return from finally replaces the pending return value or suppresses the exception being propagated. For example, a cleanup block returning success can turn a failed write into an apparent success. Keep cleanup in finally and return outside it.

**`10_map_filter_reduce.py`**

- **Q:** Are `map` and `filter` lists in Python 3?
  **A:** No — they are lazy, single-pass iterators. Calling `list()` on the same `map` object
  twice gives you the results and then an empty list, with no error.
  → [10_map_filter_reduce.py:1](01_python_core/10_map_filter_reduce.py#L1)
  **Start here: the concepts**
  In Python 3 both operations return iterators. They consume input when the caller asks for another result. Convert to a list only when you need indexing or repeated traversal; a second loop over the exhausted iterator produces no values.
- **Q:** `map` or a comprehension?
  **A:** `map` when you pass an existing named function (`map(int, xs)`) — it is cleaner and
  faster. A comprehension when you would otherwise need a lambda, which `map` makes slower.
  **Start here: the concepts**
  Mapping an existing conversion such as int over strings is compact. A comprehension often reads better when filtering and transforming each item together. Compare equivalent lazy expressions if measuring performance; list construction changes the work.
- **Q:** Why was `reduce` moved out of builtins in Python 3?
  **A:** Almost every real use is already `sum`, `max`, `min`, `any`, `all`, `math.prod` or
  `join`; the rest are hard to read. Note `reduce(operator.add, list_of_lists)` is **O(n²)**.
  **Start here: the concepts**
  A reduction carries an accumulator from one element to the next. Sum already expresses numeric addition, including empty input. When using reduce for a custom operation, decide what the initial value means if the sequence is empty.
- **Q:** How do Java Streams map onto Python?
  **A:** `.map(f).filter(p).collect(toList())` → `[f(x) for x in xs if p(x)]`;
  `groupingBy` → `defaultdict(list)`; `.parallelStream()` has **no** equivalent (the GIL).
  **Start here: the concepts**
  Translate a stream filter and map into a generator expression with a condition, then feed it to a consumer such as sum. Both pipelines can be lazy. Timing only their construction omits the work performed during consumption.

**`11_java_to_python_bridge.py`**

- **Q:** Coming from Java, what actually differs rather than just looking different?
  **A:** The GIL (threads give concurrency, not parallelism); real multiple inheritance, so
  `super()` means "next in the MRO", not "the parent"; and nothing is enforced — no `private`,
  no checked exceptions, and type hints are not checked at runtime.
  → [11_java_to_python_bridge.py:1](01_python_core/11_java_to_python_bridge.py#L1)
  **Start here: the concepts**
  Consider porting a list of orders. Assigning it to another variable aliases the same list, and a Python type annotation alone does not validate its contents. Check the behavior expected at the boundary before translating syntax.
- **Q:** Why no pre-emptive getters and setters in Python?
  **A:** A public attribute can become a `@property` later **without breaking any caller**, so
  defensive accessors buy nothing. `get_name()` is the loudest Java accent there is.
  **Start here: the concepts**
  Start with an ordinary attribute when reading it is cheap and uncomplicated. A property can add validation later while callers retain assignment syntax. If callers need to await remote work, give that action an explicit method.
- **Q:** What is `typing.Protocol` and why has Java no equivalent?
  **A:** A structural contract — the implementing class never imports it, so you can retrofit a
  type contract onto a third-party class you do not control.
  **Start here: the concepts**
  A writer protocol can require write(bytes) without requiring inheritance. A test double with a compatible method can pass a static check without importing the protocol. In Java an unrelated class usually needs an adapter to satisfy a named interface.

**`09_memory_management.py`**

- **Q:** How does CPython actually free memory, and what does the GC add on top of refcounting?
  **A:** Reference counting frees an object the instant its count hits zero; a generational
  cyclic GC (`gc.collect()`) is needed on top for reference cycles, which refcounting alone can
  never resolve.
  → [09_memory_management.py:16](01_python_core/09_memory_management.py#L16) (cycle demo: [line 26](01_python_core/09_memory_management.py#L26))
  **Start here: the concepts**
  When the last strong reference disappears, ordinary CPython commonly reclaims an acyclic object promptly. Two objects referencing each other can keep their reference counts positive after the application loses them. Cyclic GC can reclaim that unreachable group.
- **Q:** How do you cache objects without keeping them alive forever?
  **A:** `weakref.WeakValueDictionary` — entries vanish automatically once no other strong
  reference to the value exists, avoiding a classic cache-based memory leak.
  → [09_memory_management.py:47](01_python_core/09_memory_management.py#L47)
  **Start here: the concepts**
  A weak value dictionary lets another owner determine the lifetime of a cached object. Drop its last strong reference and the entry may disappear, so the lookup path must tolerate a miss and rebuild when needed.
- **Q:** What does `__slots__` actually trade off?
  **A:** Removes the per-instance `__dict__`, cutting memory (~40%+ for small objects), at the
  cost of losing the ability to add arbitrary new attributes.
  → [09_memory_management.py:75](01_python_core/09_memory_management.py#L75)
  **Start here: the concepts**
  Slots reserve named storage on each instance and can reduce per-instance overhead in large populations. Check the whole inheritance chain: a base with an instance dictionary can keep that flexibility and change the expected saving.
- **Q:** How do you find exactly which line is allocating the most memory?
  **A:** `tracemalloc.start()` → `take_snapshot()` → `.statistics("lineno")`.
  → [09_memory_management.py:102](01_python_core/09_memory_management.py#L102)
  **Start here: the concepts**
  Start tracemalloc before the workload, take snapshots around repeated operations, and group their difference by line. A growing allocation site tells you where memory was obtained. Inspect the owning references separately to discover why it remains live.

**`12_variable_scope_namespaces.py`**

- **Q:** Explain the LEGB rule.
  **A:** A bare name is resolved Local -> Enclosing *function* -> Global (= module-level) -> Built-in,
  and the classification is decided at **compile time** (`LOAD_FAST` vs `LOAD_GLOBAL`), not when the
  line runs.
  → [12_variable_scope_namespaces.py:21](01_python_core/12_variable_scope_namespaces.py#L21)
  **Start here: the concepts**
  For a normal function, resolve a name first in local variables, then enclosing function scopes, then its module, then builtins. A parameter named list shadows the builtin inside that call. Rename it before investigating a surprising call failure.
- **Q:** Why does reading a module-level `counter` inside a function that also assigns to it raise
  `UnboundLocalError`?
  **A:** Because the assignment anywhere in the body makes the name local for the **whole** function —
  including the line above it. Fix by passing it in and returning it out; `global` is the last resort.
  → [12_variable_scope_namespaces.py:63](01_python_core/12_variable_scope_namespaces.py#L63)
  **Start here: the concepts**
  Assignment makes the name local throughout the function unless declared otherwise. Reading counter on the right of an increment therefore accesses an uninitialized local. Prefer passing and returning the value if no shared state is required.
- **Q:** Does mutating a module-level dict need `global`?
  **A:** No. `global`/`nonlocal` are about **rebinding a name**; `config["k"] = v` mutates the object the
  name already points at. Only `config = {}` needs `global`.
  → [12_variable_scope_namespaces.py:101](01_python_core/12_variable_scope_namespaces.py#L101)
  **Start here: the concepts**
  Updating settings['mode'] mutates the dictionary reached by the name. Assigning settings = {} instead creates a local binding unless declared global. Print the original dictionary after each operation to see the difference.
- **Q:** What does `nonlocal` do and when do you use it?
  **A:** Rebinds a name in the nearest **enclosing function** scope (it must already exist). Its real use
  is closure state — a tiny object with one method, which is how a stateful decorator keeps a counter.
  → [12_variable_scope_namespaces.py:119](01_python_core/12_variable_scope_namespaces.py#L119)
  **Start here: the concepts**
  A nested counter can keep a value alive after its factory returns. Declare nonlocal to rebind that enclosing function variable. Creating a second counter from the factory gives it a separate enclosing binding.
- **Q:** Why can a method not see a class attribute as a bare name?
  **A:** A class body executes in its own namespace and is **not** an enclosing scope for anything nested
  in it — so methods need `self.x`, and a comprehension in a class body cannot see the class's own
  attributes (it *can* see globals).
  → [12_variable_scope_namespaces.py:179](01_python_core/12_variable_scope_namespaces.py#L179)
  **Start here: the concepts**
  The class namespace stores attributes, but an ordinary method body does not search it for bare names. Use self.limit for an instance lookup or the class explicitly when the class value is intended.
- **Q:** Why do all the lambdas created in a loop return the same value?
  **A:** Closures capture the **variable**, not the value (late binding). Bind eagerly with a default
  argument (`lambda i=i: i`) or `functools.partial`.
  → [12_variable_scope_namespaces.py:204](01_python_core/12_variable_scope_namespaces.py#L204)
  **Start here: the concepts**
  Register one callback per filename and invoke them after registration. If they all close over the loop name they see its final binding. A factory taking the filename gives each callback a distinct enclosing variable.
- **Q:** What is wrong with module-level mutable state in a service?
  **A:** It leaks between tests, `+= 1` is not thread-safe, and it does not survive scaling out — an
  in-process rate limiter becomes 4 limiters on 4 pods. Module level is for immutable constants; use a
  `ContextVar` for per-request state.
  → [12_variable_scope_namespaces.py:90](01_python_core/12_variable_scope_namespaces.py#L90)
  **Start here: the concepts**
  Two requests can accidentally share an in-memory shopping cart stored at module level; two server processes can also disagree because their modules occupy different memory. Select request-scoped or durable shared storage according to the required lifetime.

**`13_abstract_base_classes.py`**

- **Q:** What does an ABC actually enforce, and when?
  **A:** A subclass missing an `@abstractmethod` raises `TypeError` **at instantiation**, naming what is
  missing (`__abstractmethods__` lists it). The value is *when* you find out — at construction, not on
  the first production call.
  → [13_abstract_base_classes.py:21](01_python_core/13_abstract_base_classes.py#L21)
  **Start here: the concepts**
  An ABC checks for remaining abstract methods at instantiation. Defining an incomplete subclass is allowed, which lets intermediate classes stay abstract. Test the concrete adapter by constructing it and exercising the actual contract.
- **Q:** Is an ABC the same as a Java interface?
  **A:** No — it can carry concrete code, which is the main reason to choose it: the **template-method**
  pattern (the algorithm once in the base, abstract steps, optional hooks with defaults).
  → [13_abstract_base_classes.py:60](01_python_core/13_abstract_base_classes.py#L60)
  **Start here: the concepts**
  An ABC can supply state, working methods and required methods in one base class. For a mix of shared implementation and validation, choose an ABC; for static compatibility with unrelated existing classes, consider a protocol.
- **Q:** How do you make a property abstract, and what is the trap?
  **A:** `@property` above `@abstractmethod` — `@abstractmethod` must be **innermost**. Reverse them and
  the abstractness is silently lost, with no warning.
  → [13_abstract_base_classes.py:99](01_python_core/13_abstract_base_classes.py#L99)
  **Start here: the concepts**
  Apply property outside abstractmethod on the getter. A concrete subclass must replace the abstract attribute. Test both whether construction succeeds and whether reading the property returns the promised type.
- **Q:** What does an ABC *not* check?
  **A:** Signatures and types. A subclass with the wrong signature instantiates happily and fails at call
  time — so you need three layers: the ABC for names, mypy for signatures, and a shared contract test
  suite for the semantics.
  → [13_abstract_base_classes.py:138](01_python_core/13_abstract_base_classes.py#L138)
  **Start here: the concepts**
  Replacing an abstract method with a method taking incompatible arguments can make a class instantiable while ordinary callers still fail. Use a type checker and a shared behavioral test against every adapter.
- **Q:** ABC vs `typing.Protocol` — when each?
  **A:** ABC (nominal) when you own the hierarchy and want shared code; `Protocol` (structural) to
  describe what a function needs, especially for third-party classes that cannot import your base.
  `@runtime_checkable` `isinstance` checks **member names only**.
  → [13_abstract_base_classes.py:159](01_python_core/13_abstract_base_classes.py#L159)
  **Start here: the concepts**
  Use an ABC when the framework owns subclasses and needs to prevent incomplete implementations from being instantiated. A protocol suits existing types you cannot change. A file and a test writer can both support the same write operation.
- **Q:** What does `ABC.register()` give you, and what does it not?
  **A:** `isinstance`/`issubclass` pass — but no inherited code, **no abstract-method check**, and it is
  not in the MRO. It is a label, not a verification. (It is how `isinstance([], Sequence)` works.)
  → [13_abstract_base_classes.py:189](01_python_core/13_abstract_base_classes.py#L189)
  **Start here: the concepts**
  Registering a virtual subclass changes isinstance and issubclass checks for that ABC. It does not install its methods or validate its behavior. Check operations you depend on before trusting a registered third-party adapter.
- **Q:** What do you get from `collections.abc`?
  **A:** Implement `__getitem__`/`__iter__`/`__len__` and `Mapping` gives you `get`, `keys`, `items`,
  `values`, `__contains__` and `__eq__` — plus immutability by construction, since `Mapping` has no
  `__setitem__`.
  → [13_abstract_base_classes.py:211](01_python_core/13_abstract_base_classes.py#L211)
  **Start here: the concepts**
  Collections ABCs describe operations: a Mapping has keys and lookup, whereas an Iterable only promises traversal. Accept the weakest contract your algorithm needs so streaming inputs are usable without an unnecessary copy.
- **Q:** When would you use `__init_subclass__` instead of an ABC?
  **A:** When the check should fire at **class definition** (import time) rather than instantiation, or
  when it is something an ABC cannot express — "every plugin must declare a name". Lighter and far more
  readable than a metaclass.
  → [13_abstract_base_classes.py:246](01_python_core/13_abstract_base_classes.py#L246)
  **Start here: the concepts**
  When every concrete plugin must declare a unique name at class definition, __init_subclass__ can validate and register it before any instance exists. An ABC separately handles required instance operations.

**`14_python_basics_essentials.py`**

- **Q:** `is` vs `==`, and why does `is` sometimes appear to work?
  **A:** `is` is identity, `==` is value. CPython caches small ints (-5..256) and interns some strings —
  an implementation detail. Use `is` only for `None`/`True`/`False`/sentinels.
  → [14_python_basics_essentials.py:21](01_python_core/14_python_basics_essentials.py#L21)
  **Start here: the concepts**
  Two independently created lists with the same contents compare equal but have separate identities. Use is for a singleton sentinel such as None. Small integer caching and string interning make poor tests of identity semantics.
- **Q:** Is Python pass-by-value or pass-by-reference?
  **A:** Neither — pass-by-**object-reference**. You can always *mutate* the caller's object; you can
  never *rebind* the caller's name.
  → [14_python_basics_essentials.py:49](01_python_core/14_python_basics_essentials.py#L49)
  **Start here: the concepts**
  A function receives a new local binding to the same object. Appending through the binding changes the caller's list. Rebinding the parameter to another list leaves the caller's original binding intact.
- **Q:** What is the mutable-default-argument bug?
  **A:** Defaults are evaluated once at `def` time, so the same list is shared across every call (visible
  in `fn.__defaults__`). Use `None` as a sentinel, or `field(default_factory=list)` in a dataclass.
  → [14_python_basics_essentials.py:72](01_python_core/14_python_basics_essentials.py#L72)
  **Start here: the concepts**
  Call a function with a default dictionary twice without supplying an argument. A mutation in the first call remains visible in the second. Use a fresh dictionary per call when callers expect isolated results.
- **Q:** What bug does truthiness cause?
  **A:** `if not discount:` silently ignores a deliberate `0`; `if not items:` cannot tell "no filter
  supplied" from "filter matched nothing". `if x is None` asks a different question — use the one you
  mean.
  → [14_python_basics_essentials.py:94](01_python_core/14_python_basics_essentials.py#L94)
  **Start here: the concepts**
  A limit of zero and an omitted limit can have different meanings. Testing if limit treats both as false. Compare with None explicitly when zero is a valid input and use separate validation for negative limits.
- **Q:** Shallow vs deep copy — when does it matter?
  **A:** `.copy()`/`{**d}` copy the container, not what is inside, so a nested config default mutated by
  one request changes every later request in that process. Prefer immutability or a factory function over
  `deepcopy`.
  → [14_python_basics_essentials.py:119](01_python_core/14_python_basics_essentials.py#L119)
  **Start here: the concepts**
  Copying a list creates another outer container while its nested objects remain shared. Change a nested address and observe both copies. Copy just the branch you intend to mutate when duplicating the entire object graph is expensive.
- **Q:** What are `/` and `*` in a signature for?
  **A:** `/` ends positional-only parameters; `*` starts keyword-only ones. Keyword-only is how you keep
  a public API changeable and call sites readable — every boolean flag should be keyword-only.
  → [14_python_basics_essentials.py:156](01_python_core/14_python_basics_essentials.py#L156)
  **Start here: the concepts**
  A slash marks earlier parameters positional-only. A star makes later parameters keyword-only. Requiring timeout as a keyword makes its meaning visible and stops a swapped positional flag from silently changing behavior.
- **Q:** Why is `+=` on strings in a loop a performance bug?
  **A:** Repeated concatenation can copy growing prefixes. When collecting many fragments, join once or write to a stream. CPython can optimize some local concatenations.
  → [14_python_basics_essentials.py:195](01_python_core/14_python_basics_essentials.py#L195)
  **Start here: the concepts**
  Repeatedly building longer immutable strings can copy growing prefixes. Some CPython cases optimize concatenation, so a single microbenchmark can mislead. Join a collection of pieces once or stream directly to the destination.
- **Q:** `sorted()` vs `list.sort()`, and what does stability buy you?
  **A:** `sorted()` returns a new list; `.sort()` returns `None` and mutates. Sort is stable, so equal keys
  keep their order — which is what makes multi-pass sorting (and sortable table columns) work. A tuple
  key sorts by each element in turn.
  → [14_python_basics_essentials.py:218](01_python_core/14_python_basics_essentials.py#L218)
  **Start here: the concepts**
  Stable sorting preserves input order among equal keys. Sort records by timestamp, then stably by customer to retain timestamp order per customer. list.sort mutates the input and returns None; sorted builds a new list.
- **Q:** Are type hints enforced?
  **A:** Not at runtime. mypy/pyright enforce them in CI; Pydantic enforces them at the **boundary**
  (request bodies, config, events). Validate at the edges, trust inside.
  → [14_python_basics_essentials.py:256](01_python_core/14_python_basics_essentials.py#L256)
  **Start here: the concepts**
  Annotations tell readers and static checkers about expected types. An unvalidated JSON payload can still contain a string where an integer was expected. Parse and validate at the input boundary before doing arithmetic.
- **Q:** What does `-7 // 2` give, and why does it matter?
  **A:** `-4` — Python floors toward negative infinity (Java truncates to `-3`), and `%` takes the
  **divisor's** sign. It matters the moment you port a hash-based sharding or partitioning function.
  → [14_python_basics_essentials.py:286](01_python_core/14_python_basics_essentials.py#L286)
  **Start here: the concepts**
  Floor division rounds toward negative infinity, so -7 // 2 is -4 and the remainder is 1. Check the invariant dividend = divisor times quotient plus remainder when porting code that groups negative coordinates into buckets.

**`15_nested_exception_handling.py`**

- **Q:** How are multiple `except` clauses evaluated, and what is the classic bug?
  **A:** Top-down, first `isinstance` match wins — so a parent class above a child makes the child's
  handler **dead code**, with no warning from Python. Order specific to general, or by decision
  (retryable -> permanent -> unknown).
  → [15_nested_exception_handling.py:25](01_python_core/15_nested_exception_handling.py#L25)
  **Start here: the concepts**
  Exception handlers are tried from top to bottom. A broad Exception handler placed first will catch a ValueError before the more specific recovery branch gets a chance. Test both an expected input error and an unexpected failure.
- **Q:** When do you nest `try` blocks?
  **A:** When different parts of the body have different recovery strategies. Handle each error at the
  layer that can actually do something; let the rest propagate.
  → [15_nested_exception_handling.py:72](01_python_core/15_nested_exception_handling.py#L72)
  **Start here: the concepts**
  Give each recovery policy the smallest region of code that can trigger it. A missing input file may warrant a default; a missing output directory during persistence should follow a different path.
- **Q:** How do errors cross layer boundaries?
  **A:** Each layer catches the layer below's type and raises its own with `raise ... from e`, so the
  storage type never leaks upward and the root cause survives. HTTP status codes are decided in one
  place, at the boundary.
  → [15_nested_exception_handling.py:108](01_python_core/15_nested_exception_handling.py#L108)
  **Start here: the concepts**
  Translate an implementation-specific failure only where an outer layer needs a different contract. A storage timeout can become a service-unavailable error with the original cause attached, while the HTTP layer chooses the status code.
- **Q:** What is the exact order of `try`/`except`/`else`/`finally`?
  **A:** `try` -> (`except` | `else`) -> `finally`, always. On `return`, the value is computed, then
  `finally` runs, then the caller gets it. `else` exists to keep your `except` narrow.
  → [15_nested_exception_handling.py:166](01_python_core/15_nested_exception_handling.py#L166)
  **Start here: the concepts**
  Follow one successful call and one failing call. On success else runs before finally. When try raises a matching exception, the handler runs and finally still executes; else is skipped. Errors in else do not enter that try's handlers.
- **Q:** What are the three ways nested handling silently loses an error?
  **A:** Raising inside `except` without `from` (the cause only lands in `__context__`); raising **or
  returning** in `finally` (it destroys the in-flight exception); and an over-broad inner handler with a
  `continue` (rows vanish with no log and no metric).
  → [15_nested_exception_handling.py:232](01_python_core/15_nested_exception_handling.py#L232)
  **Start here: the concepts**
  A blanket except that continues, a finally that returns, and an exit method that suppresses every exception can all hide a failed operation. Exercise an actual failure in tests and check what the caller observes.
- **Q:** What does `__exit__` returning `True` do?
  **A:** It **swallows** the exception. Right for a best-effort audit write, catastrophic for a payment —
  so return `issubclass(exc_type, TheOneExpectedError)`, never a bare `True`. In `@contextmanager` form
  the exception surfaces at the `yield`.
  → [15_nested_exception_handling.py:290](01_python_core/15_nested_exception_handling.py#L290)
  **Start here: the concepts**
  If the body raises, a truthy exit result tells Python the manager handled the error. A transaction manager that intends callers to see a failed commit or validation error should release resources and allow propagation.
- **Q:** What is `ExceptionGroup`/`except*` for?
  **A:** Several independent failures at once (concurrency). **Multiple `except*` branches can all run**
  for one group — which is how you split a failed batch into "retry these" and "DLQ those".
  `asyncio.TaskGroup` raises these natively.
  → [15_nested_exception_handling.py:373](01_python_core/15_nested_exception_handling.py#L373)
  **Start here: the concepts**
  Several concurrent tasks can fail for different reasons. In Python 3.11+ an exception group preserves those failures. An except-star handler matches a subgroup by type, and unmatched failures continue propagating.
- **Q:** What is `add_note()` for?
  **A:** Attaching context (a Kafka offset, an attempt number) **without** changing the exception's type
  or message — so handlers above still match and the traceback still carries the coordinates.
  → [15_nested_exception_handling.py:408](01_python_core/15_nested_exception_handling.py#L408)
  **Start here: the concepts**
  Add a note with the batch or filename while preserving the same exception type and traceback. This helps the operator identify the failing input without changing which except clauses catch the error.

**`16_methods_and_builtin_decorators.py`**

- **Q:** What is the difference between an instance method, a `@classmethod` and a `@staticmethod`?
  **A:** Only what gets prepended as the first argument — the instance, the class, or nothing. Ask what
  the method needs: instance data -> instance method, the class -> `@classmethod`, neither ->
  `@staticmethod`. All three are callable on an instance.
  → [16_methods_and_builtin_decorators.py:29](01_python_core/16_methods_and_builtin_decorators.py#L29)
  **Start here: the concepts**
  An instance method receives the object and can read per-order state. A classmethod receives the actual class selected by lookup. A staticmethod receives only its explicit arguments and is convenient for related pure calculations.
- **Q:** Why use `@classmethod` rather than `@staticmethod` for a factory / alternative constructor?
  **A:** `cls` is the **actual** class, so a subclass gets a subclass back. A `@staticmethod` factory has
  to hardcode the class name, so every subclass silently receives the wrong type — the same `cls` trick
  is why `dict.fromkeys()` works on a dict subclass.
  → [16_methods_and_builtin_decorators.py:71](01_python_core/16_methods_and_builtin_decorators.py#L71)
  **Start here: the concepts**
  If PremiumOrder inherits from Order, inherited from_json should construct PremiumOrder when called on that class. Calling cls with the parsed fields preserves this behavior without hard-coding each subclass.
- **Q:** How do they actually work?
  **A:** All three are **descriptors**: `function.__get__` returns a method bound to the instance,
  `classmethod.__get__` binds the class, `staticmethod.__get__` returns the plain function. That is the
  entire difference — and it explains `obj.m.__self__`, `obj.m.__func__`, and `Cls.m(obj)`.
  → [16_methods_and_builtin_decorators.py:126](01_python_core/16_methods_and_builtin_decorators.py#L126)
  **Start here: the concepts**
  Functions stored on a class participate in attribute lookup. Access through an instance normally binds it as the first argument. The classmethod and staticmethod descriptors replace that binding rule with class binding or no implicit argument.
- **Q:** `@staticmethod` or a module-level function?
  **A:** A module function is the default. `@staticmethod` earns its place when the name belongs to the
  class, or when a subclass may **override** it — which it can, unlike a module function, and the
  override is picked up when called through `self`.
  → [16_methods_and_builtin_decorators.py:165](01_python_core/16_methods_and_builtin_decorators.py#L165)
  **Start here: the concepts**
  A stateless operation used across several modules is often easier to discover as a module function. Put it on a class when users naturally look for it there and it is part of that class's public API.
- **Q:** What is `@property` for, and when is it the wrong tool?
  **A:** Validation on assignment, a computed value that cannot drift, and promoting a plain attribute
  to logic without changing any caller — which is why you never write `get_x()`/`set_x()` in Python.
  Wrong when it is expensive, can raise, or has side effects: `obj.x` looks free, so a property that
  queries a DB turns a loop into N queries and fires on `repr()` too.
  → [16_methods_and_builtin_decorators.py:199](01_python_core/16_methods_and_builtin_decorators.py#L199)
  **Start here: the concepts**
  A property turns reading a computed value into ordinary attribute access. Use it for a cheap derived total, and expose an explicit method for an expensive network refresh so callers can see the cost and failure boundary.
- **Q:** `@property` vs `@cached_property` vs `@lru_cache`?
  **A:** `property` recomputes every access; `cached_property` computes once per instance and then *is*
  an instance attribute (invalidate with `del obj.attr`); `lru_cache` caches by argument tuple on the
  function itself. `cached_property` needs a `__dict__` (so no `__slots__`) and has had no lock since
  3.12.
  → [16_methods_and_builtin_decorators.py:258](01_python_core/16_methods_and_builtin_decorators.py#L258)
  **Start here: the concepts**
  A property recomputes on access. A cached_property stores its result on the instance until removed. A cached method keyed by self uses a shared function cache and can extend the lifetime of the instance.
- **Q:** Why is `@lru_cache` on a method a memory leak?
  **A:** The cache lives on the **class** and the key includes `self`, so it holds a strong reference to
  every instance it has seen — provably: the object survives `del` + `gc.collect()`. Fix with
  `@cached_property`, a per-instance dict, or by hoisting the pure part into a static function.
  → [16_methods_and_builtin_decorators.py:315](01_python_core/16_methods_and_builtin_decorators.py#L315)
  **Start here: the concepts**
  The method cache key includes self. If many short-lived instances call a cached method, cache entries can hold them alive. Inspect cache size and object lifetimes; a bounded cache limits entries but can still retain large objects.
- **Q:** What are the decorator-stacking traps?
  **A:** `@abstractmethod` must be **innermost** or the abstractness is silently lost; and
  `@classmethod` on top of `@property` worked on 3.9-3.12 but was removed in 3.13 — on 3.13+ it does
  not raise, it just returns a bound method instead of the value.
  → [16_methods_and_builtin_decorators.py:363](01_python_core/16_methods_and_builtin_decorators.py#L363)
  **Start here: the concepts**
  Decorators compose from the bottom up. Put the descriptor that binds the method where the outer lookup expects it, and verify access through both class and instance. Reversing decorators can hand a wrapper a descriptor instead of a callable.
- **Q:** How do you overload a method in Python?
  **A:** You cannot — a second `def` replaces the first. Use default/keyword arguments,
  `@functools.singledispatchmethod` to dispatch on the first argument's runtime type (and it lets
  third-party code register its own types), or `typing.overload` for the type checker only.
  → [16_methods_and_builtin_decorators.py:398](01_python_core/16_methods_and_builtin_decorators.py#L398)
  **Start here: the concepts**
  Defining a second method of the same name replaces the first. Use defaults or explicit dispatch for runtime differences. typing.overload can describe several call signatures to a checker, backed by one runtime implementation.
- **Q:** Which decorators write methods for you?
  **A:** `@functools.total_ordering` (the other three comparisons from `__eq__` + one) and `@dataclass`
  (`__init__`/`__repr__`/`__eq__` from annotations). Note `frozen=True` adds `__hash__` but a **mutable
  field still makes instances unhashable**, and defining `__eq__` sets `__hash__ = None`.
  → [16_methods_and_builtin_decorators.py:430](01_python_core/16_methods_and_builtin_decorators.py#L430)
  **Start here: the concepts**
  Dataclass generation can derive init, repr and equality from declared fields. Check the resulting equality and hashing policy before using instances as dictionary keys, especially if fields are mutable.
- **Q:** `__new__` vs `__init__`?
  **A:** `__new__` creates and returns the object (an implicit `staticmethod`); `__init__` initialises
  it. You need `__new__` only for subclassing an immutable type or controlling instance creation — and
  note `__init__` still runs even when `__new__` returns an existing object, which breaks naive
  singletons.
  → [16_methods_and_builtin_decorators.py:494](01_python_core/16_methods_and_builtin_decorators.py#L494)
  **Start here: the concepts**
  Allocation happens in __new__; initialization normally follows in __init__ when the returned object is an instance of the requested class. Immutable subclasses such as a normalized string choose their actual value in __new__.

**`17_java_to_python_advanced.py`**  (the Java features you look for and cannot find)

- **Q:** What does Java's `final` map to in Python?
  **A:** Four different things, and only ONE is enforced at runtime. `final int x` -> `UPPER_CASE` or
  `x: Final[int]` (a type checker only -- rebinding works fine at runtime). `private final` field ->
  `@dataclass(frozen=True)`, which IS a real `__setattr__` guard. `final` method and `final` class ->
  `@typing.final`, checker-only; for runtime enforcement raise in `__init_subclass__`.
  → [17_java_to_python_advanced.py:272](01_python_core/17_java_to_python_advanced.py#L272)
  **Start here: the concepts**
  Final annotations can tell a checker that a binding should remain unchanged. They do not freeze the bound object. A Final list can still be mutated unless the program uses an immutable representation.
- **Q:** Is `__private` really private?
  **A:** No. `_name` is a convention; `__name` only NAME-MANGLES to `_Class__name` (to avoid
  accidental collisions in subclasses) and stays fully reachable. Python has no access control --
  the answer is a leading underscore and code review, not the compiler.
  → [17_java_to_python_advanced.py:102](01_python_core/17_java_to_python_advanced.py#L102)
  **Start here: the concepts**
  A double-leading-underscore name is transformed to reduce accidental collisions with subclass attributes. It is still accessible by its mangled name. Use explicit authorization for access decisions.
- **Q:** What is the equivalent of a `sealed interface` plus an exhaustive `switch`?
  **A:** A union type alias (`Shape = Circle | Square`) plus `match`/`case`. `match` is real
  structural pattern matching (it destructures and binds), but there is no RUNTIME exhaustiveness
  check -- mypy/pyright flag a missing case on a closed union, so keep a `case _` that raises.
  → [17_java_to_python_advanced.py:331](01_python_core/17_java_to_python_advanced.py#L331)
  **Start here: the concepts**
  Model variants with a union and handle each case in match. A type checker can flag a remaining variant passed to assert_never. Add a new variant during testing to verify the exhaustiveness check actually runs.
- **Q:** Abstract class vs interface in Python?
  **A:** Python collapses them: ONE `ABC` can hold state, concrete code and abstract methods, because
  multiple inheritance removes Java's reason to separate them. Plus `typing.Protocol` -- structural,
  no inheritance -- which Java has no analogue for. The catch: Python's check fires at
  INSTANTIATION, so a test that constructs every implementation buys back the compile-time check.
  → [17_java_to_python_advanced.py:344](01_python_core/17_java_to_python_advanced.py#L344)
  **Start here: the concepts**
  For a parser family that shares initialization and requires a parse method, an ABC can provide both. For a library that only needs something readable, a protocol lets already-existing types satisfy the contract structurally.
- **Q:** Where is `public static void main(String[] args)`?
  **A:** There isn't one -- a Python file is a script, so importing it runs every top-level
  statement. `if __name__ == "__main__": sys.exit(main())` distinguishes being RUN from being
  IMPORTED. `String[] args` -> `sys.argv`, but use `argparse`. Entry points come from
  `[project.scripts]` in pyproject.toml, or `python -m pkg` running `__main__.py`.
  → [17_java_to_python_advanced.py:364](01_python_core/17_java_to_python_advanced.py#L364)
  **Start here: the concepts**
  Keep reusable definitions at module scope. Put argument parsing and side effects in a main function and call it under the name guard so another program can import the definitions without running the CLI.
- **Q:** Why does the `__main__` guard actually matter?
  **A:** Without it, top-level code runs on import -- breaking tests and `--help`, double-starting
  servers, and under multiprocessing on Windows/macOS (which RE-IMPORTS the module per child) either
  printing once per child or raising "an attempt has been made to start a new process before the
  current process has finished its bootstrapping phase". This very file hit both.
  → [17_java_to_python_advanced.py:364](01_python_core/17_java_to_python_advanced.py#L364)
  **Start here: the concepts**
  A spawned child imports the main module. Top-level code that launches workers would run again in that child. Guard process startup and keep worker functions importable so the child can resolve them.
- **Q:** How does the Stream API translate, and what is the same vs different?
  **A:** SAME: laziness (a generator expression is the Stream; a LIST comprehension is
  `.collect(toList())` already applied), single-use exhaustion, and short-circuiting via
  `any`/`all`/`next`. DIFFERENT: `.parallelStream()` has no equivalent -- threads do not
  parallelise CPU-bound Python. Collectors map to `Counter`/`defaultdict`/dict comprehensions, and
  `Optional` maps to `None` plus `d.get(k, default)`.
  → [17_java_to_python_advanced.py:399](01_python_core/17_java_to_python_advanced.py#L399)
  **Start here: the concepts**
  Translate a filter-map-reduce stream into a generator expression consumed by sum. Both do useful work only upon consumption. Check ordering, exceptions and whether a second traversal requires building a new iterator.
- **Q:** What is the Python equivalent of Java 21 virtual threads?
  **A:** There isn't one -- it depends what you wanted them FOR. Many concurrent I/O waits ->
  `asyncio` (closest by purpose, but COOPERATIVE: a coroutine yields only at `await`, so one sync
  call freezes the whole event loop -- a failure mode virtual threads don't have). Parallel CPU ->
  `ProcessPoolExecutor`, `InterpreterPoolExecutor` (3.14, one GIL per interpreter) or a
  free-threaded build (PEP 703; supported from 3.14). Blocking calls you can't make async ->
  `ThreadPoolExecutor`, because the GIL IS released during I/O.
  → [17_java_to_python_advanced.py:470](01_python_core/17_java_to_python_advanced.py#L470)
  **Start here: the concepts**
  Virtual threads and Python coroutines both help overlap waits, but their programming interfaces differ. A blocking call inside an asyncio coroutine can stall unrelated tasks on that loop. Use an async client or move blocking I/O to a worker.
- **Q:** Prove threads don't help CPU-bound Python.
  **A:** Benchmark a fixed amount of pure-Python work on the specified interpreter build. Threads share interpreter execution time with the GIL enabled. Independent processes or interpreters can run in parallel when the workload justifies their overhead.
  → [17_java_to_python_advanced.py:470](01_python_core/17_java_to_python_advanced.py#L470)
  **Start here: the concepts**
  Compare sequential and threaded execution of the same pure-Python CPU loop on a GIL-enabled interpreter. Keep total work constant and include scheduling overhead. Repeat separately for native code or a free-threaded build; the first result does not predict either.
- **Q:** How do generics compare?
  **A:** Both erase them. Java erases at compile time (hence `Class<T>` tokens); Python never had
  them at runtime -- annotations are data. `def first[T](xs: list[T]) -> T` (PEP 695, 3.12+) or the
  older `TypeVar` + `Generic[T]`. `Box[int]("not an int")` runs happily.
  → [17_java_to_python_advanced.py:516](01_python_core/17_java_to_python_advanced.py#L516)
  **Start here: the concepts**
  A Python generic can preserve relationships between type parameters for static analysis, for example that first returns the element type of its input. Runtime input validation still needs executable checks.
- **Q:** Where did `static { }` initialiser blocks go?
  **A:** A Python class body IS executable code that runs once at import, and its namespace becomes
  the class `__dict__` -- so plain statements there are the static block, and an expensive call
  there is an expensive call at import time. `__init_subclass__` covers class-level validation and
  auto-registration.
  → [17_java_to_python_advanced.py:532](01_python_core/17_java_to_python_advanced.py#L532)
  **Start here: the concepts**
  A module's top-level code runs on initial import in an interpreter. Heavy setup there can delay every new worker and make isolated tests difficult. Defer optional initialization and give long-lived resources explicit shutdown.
- **Q:** equals/hashCode/toString/Comparable?
  **A:** `__eq__` (return `NotImplemented`, not `False`, for an unknown type), `__hash__`,
  `__repr__` (developers) / `__str__` (users), and `__lt__` + `@functools.total_ordering`. The
  gotcha Java never inflicts: **defining `__eq__` sets `__hash__ = None`**, so the object silently
  stops working as a dict key unless you define `__hash__` or use `frozen=True`.
  → [17_java_to_python_advanced.py:549](01_python_core/17_java_to_python_advanced.py#L549)
  **Start here: the concepts**
  If two value objects compare equal, their hashes must agree when they are hashable. Check set membership after constructing a second equivalent object. Provide ordering only when the domain really has a meaningful order.
- **Q:** How close is Python's `enum` to Java's?
  **A:** Close -- methods, properties and `__init__` on members all work; `values()` -> iteration,
  `valueOf` -> `Status["A"]` by name or `Status(value)` by value. Two Python extras: `StrEnum` and
  `IntEnum`, whose members ARE `str`/`int` (so they serialise and compare to a raw literal), plus
  `Flag` for bit flags.
  → [17_java_to_python_advanced.py:580](01_python_core/17_java_to_python_advanced.py#L580)
  **Start here: the concepts**
  An enum groups named members under one type. Parsing external input by member value and selecting a member by name are different operations. Test an unknown input and decide how callers should recover.
- **Q:** There are no checked exceptions. What replaces them?
  **A:** One documented app base exception with specific subclasses (the TYPE is the contract),
  `Raises:` docstrings, splitting exceptions by the DECISION the caller must make (transient vs
  permanent, so a consumer picks retry vs DLQ without an isinstance ladder), and a boundary handler
  that logs and converts. In Java the compiler is the contract; in Python the hierarchy is.
  → [17_java_to_python_advanced.py:603](01_python_core/17_java_to_python_advanced.py#L603)
  **Start here: the concepts**
  Document the exceptions clients can recover from and test those boundaries. Python will not force a caller to catch an exception, so an accidental swallow can be especially costly. Preserve the cause when translating errors.

### 02 — Concurrency

**`01_threading_demo.py`**

- **Q:** Why isn't `counter += 1` safe across threads, and how do you fix it?
  objective: debugging
  roles: backend
  **A:** It's a read-modify-write, not atomic — another thread can interleave between the read
  and the write. Fix with `threading.Lock`.
  → [01_threading_demo.py:15](02_concurrency/01_threading_demo.py#L15) (fixed: [line 68](02_concurrency/01_threading_demo.py#L68))
  **Start here: the concepts**
  If two threads read a balance of ten and both write eleven, one increment disappears. Protect the entire read-modify-write operation with the same lock or transfer ownership to one worker. A stress run without a failure is not a proof of safety.
- **Q:** How much does a `ThreadPoolExecutor` actually help with 10 blocking I/O calls?
  objective: comparison
  roles: backend
  **A:** Ten independent waits of 0.3 s take about 3 s sequentially. With ten workers and enough
  downstream capacity they can overlap and finish in roughly one wait plus overhead. A two-connection
  limit adds queueing and makes that estimate unrealistic. Measure wall-clock time and downstream saturation together.
  → [01_threading_demo.py:101](02_concurrency/01_threading_demo.py#L101)
  **Start here: the concepts**
  Ten independent waits can overlap when the executor and downstream system have spare capacity. With two available connections the remaining callers queue. Measure end-to-end latency and connection wait under representative load.

**`02_multiprocessing_demo.py`**

- **Q:** Why doesn't threading speed up CPU-bound work, and what does?
  objective: comparison
  roles: backend
  **A:** For pure Python on a GIL-enabled CPython interpreter, runnable threads compete to execute
  bytecode. A process pool can parallelize independent chunks when the work justifies serialization
  and process overhead. Native code that releases the GIL and free-threaded builds change the trade-off.
  [CPython free-threading guide](https://docs.python.org/3.13/howto/free-threading-python.html)
  → [02_multiprocessing_demo.py:13](02_concurrency/02_multiprocessing_demo.py#L13)
  **Start here: the concepts**
  For pure Python in one GIL-enabled interpreter, increasing runnable threads adds contention for interpreter execution. Processes can execute independent chunks on separate cores. Include transfer costs and worker startup when comparing throughput.
- **Q:** Why is the `if __name__ == "__main__":` guard mandatory with multiprocessing?
  objective: concept
  roles: backend
  **A:** The "spawn" start method (default on Windows/macOS) re-imports the module in each child
  process; without the guard, importing the file would recursively spawn more pools.
  → [02_multiprocessing_demo.py:37](02_concurrency/02_multiprocessing_demo.py#L37)
  **Start here: the concepts**
  A spawn worker needs a fresh interpreter and imports the main module. If pool creation runs during import, it can recursively try to start workers. Keep the pool startup in the guarded entry point.

**`03_asyncio_demo.py`**

- **Q:** What actually lets `asyncio.gather` run 20 "requests" concurrently on ONE thread?
  objective: concept
  roles: backend
  **A:** `gather` schedules the supplied coroutines. When one suspends waiting for I/O, the loop
  can run another. Awaiting an already-completed operation can continue immediately, so an
  `await` inside a CPU-heavy loop does not by itself guarantee fairness.
  → [03_asyncio_demo.py:20](02_concurrency/03_asyncio_demo.py#L20)
  **Start here: the concepts**
  Gather schedules multiple coroutines. While a socket operation is pending, the event loop can advance another coroutine. A coroutine that computes continuously without suspending prevents that overlap.
- **Q:** How do you cap concurrency in asyncio (e.g. max 5 in-flight calls)?
  objective: coding
  roles: backend
  **A:** `asyncio.Semaphore(5)`, acquired via `async with` around the call.
  → [03_asyncio_demo.py:28](02_concurrency/03_asyncio_demo.py#L28)
  **Start here: the concepts**
  Put the semaphore around the actual constrained operation, including the await. Acquiring it only while creating a task releases it before the I/O completes. Count concurrent active operations to check the limit.
- **Q:** What happens if you call a blocking function (`time.sleep`, `requests.get`) inside `async def`?
  objective: debugging
  roles: backend
  **A:** It freezes the ENTIRE event loop — every other coroutine stalls. Offload it with
  `await asyncio.to_thread(fn)`.
  → [03_asyncio_demo.py:46](02_concurrency/03_asyncio_demo.py#L46)
  **Start here: the concepts**
  Time spent inside a blocking synchronous call is time the event loop cannot schedule other tasks. Measure a periodic heartbeat alongside a slow endpoint. Use an asynchronous dependency or offload bounded blocking work.
- **Q:** How do you time out and cancel a coroutine that's taking too long?
  objective: coding
  roles: backend
  **A:** In Python 3.11+, wrap the awaited operation in `async with asyncio.timeout(seconds)`.
  On expiry the context cancels the current task and translates its own cancellation to
  `TimeoutError` as the context exits. Catch it outside the block and release resources in
  `finally`. A detached worker needs a separate ownership and shutdown policy.
  [Python task timeout reference](https://docs.python.org/3.13/library/asyncio-task.html#timeouts)
  → [03_asyncio_demo.py:61](02_concurrency/03_asyncio_demo.py#L61)
  **Start here: the concepts**
  A deadline requests cancellation. Give the task a finally block to release its resource and catch the timeout outside the timeout context. Cancelling the await does not necessarily stop underlying work already running in a thread.
- **Q:** What's the producer/consumer shape with `asyncio.Queue`?
  objective: design
  roles: backend
  **A:** A bounded queue with a sentinel (`None`) signaling "no more work" — mirrors how a Kafka
  consumer might feed a worker pool.
  → [03_asyncio_demo.py:75](02_concurrency/03_asyncio_demo.py#L75)
  **Start here: the concepts**
  A bounded async queue lets producers wait for capacity and consumers await items without polling. Match each completed item with task_done when using join. Provide a shutdown signal for every worker that must exit.

**`04_sync_primitives.py`**

- **Q:** How do you make one thread wait for a signal from another?
  objective: coding
  roles: backend
  **A:** `threading.Event` — `.wait()` blocks until another thread calls `.set()`.
  → [04_sync_primitives.py:14](02_concurrency/04_sync_primitives.py#L14)
  **Start here: the concepts**
  An Event holds a signal state. A worker can wait before the coordinator calls set or arrive after it and continue immediately. Clear it deliberately before reusing it for another phase.
- **Q:** How do you cap concurrent access to a limited resource (e.g. max 3 DB connections)?
  objective: coding
  roles: backend
  **A:** `threading.Semaphore(3)`.
  → [04_sync_primitives.py:37](02_concurrency/04_sync_primitives.py#L37)
  **Start here: the concepts**
  A semaphore with three permits limits calls that enter the protected block. Release via a context manager even on exceptions. A permit limits concurrency; it does not by itself impose a per-second quota.
- **Q:** How does a deadlock actually happen, and what's the simplest fix?
  objective: debugging
  roles: backend
  **A:** Two threads acquire the same two locks in OPPOSITE order and each waits on what the
  other holds. Fix: always acquire locks in the SAME global order everywhere.
  → [04_sync_primitives.py:60](02_concurrency/04_sync_primitives.py#L60) (fixed: [line 98](02_concurrency/04_sync_primitives.py#L98))
  **Start here: the concepts**
  If both transfers acquire their first account and wait for the other's account, neither can proceed. Sort account IDs before acquiring locks and have all transfer paths use that same order.

**`05_deadlock_detection_and_fix.py`**

- **Q:** A Python service has hung. How do you find out whether it is a deadlock?
  objective: debugging
  roles: backend
  **A:** Capture repeated thread dumps with `faulthandler` or `py-spy`. Persistent waits on
  `acquire()` identify likely participants. To confirm a deadlock, establish which thread owns
  each requested lock and trace the cycle. A slow owner doing I/O can produce similar stacks.
  → [05_deadlock_detection_and_fix.py:66](02_concurrency/05_deadlock_detection_and_fix.py#L66)
  **Start here: the concepts**
  Capture stacks for all threads more than once. A stable pair of stacks waiting on locks suggests a cycle; a slow network read can look just as quiet. Correlate held locks and requested locks before calling it a deadlock.
- **Q:** How would you detect a deadlock programmatically?
  objective: design
  roles: backend
  **A:** Build a wait-for graph: an edge from each waiting thread to the thread that owns the lock it
  wants. A cycle is a deadlock. Java's `ThreadMXBean.findDeadlockedThreads()` does this for you;
  in Python you track lock owners and waiters yourself.
  → [05_deadlock_detection_and_fix.py:53](02_concurrency/05_deadlock_detection_and_fix.py#L53)
  **Start here: the concepts**
  Track which worker owns each lock and which lock each blocked worker wants. A cycle in the resulting wait-for graph is evidence when the waits are exclusive and cannot otherwise complete. A watchdog timeout alone only proves slow progress.
- **Q:** What are the four conditions for a deadlock?
  objective: concept
  roles: backend
  **A:** The four conditions are mutual exclusion, hold and wait, no preemption, and circular wait.
  Enforcing one global acquisition order prevents circular wait. A timed-out acquisition only
  helps recovery if the failure path releases the locks already held and retries or aborts.
  → [05_deadlock_detection_and_fix.py:183](02_concurrency/05_deadlock_detection_and_fix.py#L183)
  **Start here: the concepts**
  For deadlock, resources must be exclusive, workers must hold resources while waiting, resources cannot be forcibly reclaimed safely, and the waits form a cycle. Preventing a cycle by ordering locks is often simpler than removing exclusivity.
- **Q:** What is the standard fix for two transfers that lock two accounts in opposite order?
  objective: design
  roles: backend
  **A:** One global lock order, such as by account id, used by every code path. No cycle can form.
  → [05_deadlock_detection_and_fix.py:101](02_concurrency/05_deadlock_detection_and_fix.py#L101)
  **Start here: the concepts**
  Compute the same sorted pair of IDs for transfers A-to-B and B-to-A before either lock is acquired. Handle a self-transfer explicitly so a non-reentrant lock is not acquired twice.
- **Q:** What if you cannot impose a lock order?
  objective: design
  roles: backend
  **A:** Acquire the second lock with a timeout (`lock.acquire(timeout=...)`, Java's `tryLock`),
  release the first on failure, and retry after a random delay. Without the jitter both threads can
  retry in step forever, which is a livelock.
  → [05_deadlock_detection_and_fix.py:114](02_concurrency/05_deadlock_detection_and_fix.py#L114)
  **Start here: the concepts**
  Try acquiring the next lock with a bounded wait. On failure release previously acquired locks, then retry with jitter or report failure. Carrying the first lock into the retry recreates the original blockage.
- **Q:** Can a single thread deadlock itself in Python?
  objective: debugging
  roles: backend
  **A:** Yes: `threading.Lock` is not reentrant, so acquiring it twice in the same thread blocks
  forever. Use `threading.RLock` when a method holding the lock calls another that takes it. Java's
  `synchronized` and `ReentrantLock` are reentrant, so this one surprises Java developers.
  → [05_deadlock_detection_and_fix.py:206](02_concurrency/05_deadlock_detection_and_fix.py#L206)
  **Start here: the concepts**
  A thread can acquire a normal Lock and then call a helper that tries to acquire it again. It will wait on itself. An RLock supports intentional reentry but does not fix a cycle involving separate locks.
- **Q:** Can asyncio code deadlock if it has only one thread?
  objective: debugging
  roles: backend
  **A:** Yes. Two tasks taking two `asyncio.Lock`s in opposite order wait on each other forever while
  the loop keeps running. `asyncio.wait_for` exposes it as a timeout, and lock ordering fixes it.
  → [05_deadlock_detection_and_fix.py:154](02_concurrency/05_deadlock_detection_and_fix.py#L154)
  **Start here: the concepts**
  Task A can await a result that only task B can produce while B awaits A. The event loop is still free to run other tasks, but neither dependency can resolve. Trace awaited futures as well as locks.
- **Q:** What are livelock and starvation?
  objective: comparison
  roles: backend
  **A:** Livelock: threads keep reacting to each other and make no progress (fix: random back-off).
  Starvation: a thread never gets the lock; `threading.Lock` makes no FIFO promise. Keep critical
  sections short and never hold a lock across I/O.
  → [05_deadlock_detection_and_fix.py:216](02_concurrency/05_deadlock_detection_and_fix.py#L216)
  **Start here: the concepts**
  In livelock workers keep reacting and retrying without finishing. In starvation other workers finish while one repeatedly misses its chance. Track successful completions per worker alongside overall throughput.

**`benchmark_concurrency_models.py`**

- **Q:** For pure I/O-bound work, how do sequential, threaded, and asyncio approaches actually compare?
  objective: comparison
  roles: backend
  **A:** Compare at the same in-flight limit. With independent waits and enough downstream capacity,
  threads and asyncio can both overlap I/O. Asyncio uses cooperatively scheduled tasks and needs
  nonblocking clients. Measure throughput, tail latency and memory at the target concurrency before
  choosing a model. Per-task memory also includes buffers and application state.
  → [benchmark_concurrency_models.py:10](02_concurrency/benchmark_concurrency_models.py#L10)
  **Start here: the concepts**
  Vary the number of simultaneous I/O operations with the same workload and server limits. Measure elapsed time, memory and downstream queueing. Sequential execution is a useful baseline even when its throughput is lower.

### 03 — Pandas for Data Handling

**`01_series_dataframe_basics.py`**

- **Q:** `loc` vs. `iloc` — what's the actual difference, and where does it bite people?
  **A:** `loc` is label-based and slice-INCLUSIVE; `iloc` is position-based and slice-EXCLUSIVE
  (like a normal Python list) — the inclusivity difference is the classic gotcha.
  → [01_series_dataframe_basics.py:23](03_pandas_data_handling/01_series_dataframe_basics.py#L23)
  **Start here: the concepts**
  Think of a Series indexed by invoice IDs 100 and 200. loc[100] selects the label 100; iloc[0] selects the first position. After filtering, the first surviving label may no longer be zero. Test with a non-default index.

**`02_missing_data_groupby_merge.py`**

- **Q:** How do you decide between `dropna` and `fillna`, and what should you fill with?
  **A:** Base it on what the missingness MEANS in context — never blindly fill with 0; e.g. a
  missing amount on a FAILED order plausibly means "no charge happened."
  → [02_missing_data_groupby_merge.py:15](03_pandas_data_handling/02_missing_data_groupby_merge.py#L15)
  **Start here: the concepts**
  A missing delivery date may mean the order is still open. Filling it with today's date invents a delivery; dropping it erases open orders. Decide what absence means in the domain and quantify how each policy changes the population.
- **Q:** `groupby().agg()` vs. `.transform()` — when do you need each?
  **A:** `agg` reduces each group to one row; `transform` returns a result the SAME shape as the
  input — use it for per-row features like "% of this row's group total."
  → [02_missing_data_groupby_merge.py:33](03_pandas_data_handling/02_missing_data_groupby_merge.py#L33)
  **Start here: the concepts**
  Aggregation collapses a group to fewer rows; transformation returns a value aligned with each original row. To compare each purchase with its customer's average, use transform so the average stays aligned with that purchase.
- **Q:** How do you catch a silently-broken join before it drops data?
  **A:** `merge(..., indicator=True)` adds a `_merge` column showing exactly which rows matched
  from which side (`left_only`/`right_only`/`both`).
  → [02_missing_data_groupby_merge.py:51](03_pandas_data_handling/02_missing_data_groupby_merge.py#L51)
  **Start here: the concepts**
  Join orders to customers and expect one customer per order. Check key uniqueness on the customer side, count unmatched orders, and compare row counts before and after. Duplicate matches can inflate revenue even when no row goes missing.

**`03_performance_large_data.py`**

- **Q:** How much faster is a vectorized operation than `.apply()`, concretely?
  **A:** There is no fixed speedup. Native array operations can avoid one Python call per row. Measure runtime and peak memory for equivalent results on representative values, including missing data.
  → [03_performance_large_data.py:16](03_pandas_data_handling/03_performance_large_data.py#L16)
  **Start here: the concepts**
  Time both implementations on representative data and check their outputs agree, including missing values. Vectorized numeric work often avoids Python calls per row. String operations and intermediate copies can change both speed and peak memory.
- **Q:** How do you aggregate a CSV that's bigger than RAM?
  **A:** `pd.read_csv(..., chunksize=N)` and accumulate into a running dict/aggregate per chunk.
  → [03_performance_large_data.py:38](03_pandas_data_handling/03_performance_large_data.py#L38)
  **Start here: the concepts**
  Read chunks, aggregate each into partial sums and counts per key, then merge those partials. For an average combine sums and counts; averaging chunk averages weights a nearly empty chunk like a full one.
- **Q:** What are the two biggest levers for reducing a DataFrame's memory footprint?
  **A:** Downcasting numeric dtypes (`pd.to_numeric(..., downcast=...)`) and converting
  low-cardinality string columns to `category` — this repo's demo measures an 87% reduction.
  → [03_performance_large_data.py:51](03_pandas_data_handling/03_performance_large_data.py#L51)
  **Start here: the concepts**
  Measure deep memory usage per column. Load only needed columns and choose a representation appropriate to their values. A category column can save memory for repeated labels but may add overhead when nearly every value is unique.

### 04 — TDD, Unit & Integration Testing

- **Q:** What's the Red-Green-Refactor loop, concretely, on a real class?
  **A:** Write a failing test → minimum code to pass it → refactor without breaking it — see the
  fixture/mock/parametrize pattern applied end to end to `OrderService`.
  → [test_order_service.py:13](04_testing_tdd/tests/test_order_service.py#L13)
  **Start here: the concepts**
  Write a failing test for rejecting an order with negative quantity, implement the smallest useful validation, then simplify duplication while the test stays green. Assert the business result so internal refactoring remains possible.
- **Q:** How do you unit-test business logic without a real database or payment gateway?
  **A:** Inject `MagicMock()` for every dependency via a `@pytest.fixture`, and assert on how they
  were CALLED (`assert_called_once_with`), not just on the return value.
  → [test_order_service.py:13](04_testing_tdd/tests/test_order_service.py#L13)
  **Start here: the concepts**
  Pass a fake gateway and an in-memory repository to the service. Configure the gateway to decline and assert the order state. A separate integration test exercises the database constraint that a fake cannot reproduce.
- **Q:** How do you test "N inputs, same assertion shape" without copy-pasting test functions?
  **A:** `@pytest.mark.parametrize("qty,price,expected", [...])`.
  → [test_order_service.py:45](04_testing_tdd/tests/test_order_service.py#L45)
  **Start here: the concepts**
  Describe each case as inputs and expected output, then parametrize one test. Named cases such as empty, boundary and duplicate make a failure readable while keeping setup and assertion logic in one place.
- **Q:** How do you assert that a specific exception type (and message) is raised?
  **A:** `with pytest.raises(ValueError, match="items"): ...`.
  → [test_order_service.py:30](04_testing_tdd/tests/test_order_service.py#L30)
  **Start here: the concepts**
  Wrap just the operation expected to fail in pytest.raises. Match the exception class and a stable part of the message. Putting setup inside that block can let an unrelated setup failure satisfy the test.
- **Q:** How do you prove a failure path did NOT have a side effect (e.g. never touched the DB)?
  **A:** Assert on the mock after the exception: `mock_repo.save.assert_not_called()`.
  → [test_order_service.py:35](04_testing_tdd/tests/test_order_service.py#L35)
  **Start here: the concepts**
  After rejecting an invalid order, assert the fake repository is still empty or the persistence collaborator was never called. Also test a valid order so an implementation that never writes cannot pass both tests.

### 05 — Web APIs: FastAPI + REST

- **Q:** How does FastAPI's dependency injection work, and how do you override it in tests?
  **A:** `Depends(callable)` is resolved once per request; a `yield`-based dependency does setup
  before `yield`/teardown after (the context-manager shape). Tests swap a dependency via
  `app.dependency_overrides[dep] = fake`.
  → [dependencies.py:19](05_web_apis_fastapi/app/dependencies.py#L19) (override usage: [tests/test_orders_api.py](05_web_apis_fastapi/tests/test_orders_api.py))
  **Start here: the concepts**
  Declare the dependency callable on the parameter. In a test map that callable to a deterministic replacement in the app's dependency overrides. Restore overrides after the test so one test cannot change later requests.
- **Q:** Where should a domain exception (like "order not found") get turned into an HTTP status code?
  **A:** Centrally, via `@app.exception_handler(NotFoundError)` — NOT with an inline
  `try/except HTTPException` scattered across every route.
  → [main.py:16](05_web_apis_fastapi/app/main.py#L16)
  **Start here: the concepts**
  Let the domain signal that the order is absent. The HTTP boundary maps it to a 404, while a batch caller may record and skip it. Exercise both callers without coupling business logic to FastAPI.
- **Q:** Why does chaining `require_admin` on top of `get_current_user` matter?
  **A:** Authorization is always the SECOND question, checked only once identity is already
  known — two separate `Depends()` makes that order explicit and each half independently testable.
  → [dependencies.py:31](05_web_apis_fastapi/app/dependencies.py#L31)
  **Start here: the concepts**
  Authentication identifies the caller; authorization decides whether that caller can perform the action. Reusing the identity dependency makes both checks operate on the same authenticated principal. Test missing identity and insufficient privilege separately.
- **Q:** A required `Header(...)` with no default is missing from the request — what status code comes back, and from where?
  **A:** 422, from FastAPI's OWN request validation, before your function body ever runs — only a
  present-but-WRONG value reaches your code to raise your own 401.
  → [test_orders_api.py:88](05_web_apis_fastapi/tests/test_orders_api.py#L88)
  **Start here: the concepts**
  Distinguish schema validation from authentication policy. A required header parameter that FastAPI validates normally produces a validation response when absent. An authentication dependency may instead raise its own HTTP error before endpoint execution.
- **Q:** What does `response_model` on a route actually enforce?
  **A:** Filters AND validates the outbound shape independent of the internal object — a real
  security boundary against leaking a field you forgot to hide.
  → [routers/orders.py:16](05_web_apis_fastapi/app/routers/orders.py#L16)
  **Start here: the concepts**
  Treat the response model as the public data contract. Return an internal user object with a private attribute in a test and check the serialized fields. Filtering that response still requires the route to enforce access to the user.
- **Q:** Offset vs. keyset pagination — what's the actual complexity difference?
  **A:** An indexed keyset query can seek to a cursor and scan the next page. OFFSET may scan and discard earlier rows. Changes to ordering keys can affect pagination in either approach.
  → [rest_api_notes.md:57](05_web_apis_fastapi/rest_api_notes.md#L57)
  **Start here: the concepts**
  Offset pagination can force the database to walk past earlier results. A cursor on an indexed ordering key can seek near the next row. Include a unique tie-breaker and inspect the query plan with realistic data.

### 06 — Kafka

- **Q:** How does Kafka decide which partition a keyed message goes to, and why does that matter for ordering?
  **A:** The key is hashed to a partition — Kafka only guarantees ordering WITHIN a partition, so
  same-key messages (e.g. one customer's orders) always land on the same partition and stay
  ordered relative to each other.
  → [01_producer_basics.py:51](06_kafka/01_producer_basics.py#L51)
  **Start here: the concepts**
  A producer commonly hashes a key to choose among partitions. Keeping one order's events on one partition preserves their log order. Increasing the partition count or changing partitioners can change where later events for the same key land.
- **Q:** Why must you disable `enable.auto.commit` for a reliable consumer?
  **A:** Advance committed offsets only for durable work. Manual commits are one way to control this. Verify when the specific client stores offsets and makes them eligible for commit.
  → [02_consumer_basics.py:21](06_kafka/02_consumer_basics.py#L21)
  **Start here: the concepts**
  If offsets advance before durable processing, a restart may skip unfinished work. Choose when processed offsets become eligible to commit; disabling one config alone is insufficient if the application advances them prematurely.
- **Q:** At-most-once vs. at-least-once — where exactly does the commit go, and what fails each way?
  **A:** Commit BEFORE processing = at-most-once (a crash mid-processing LOSES the message
  forever); commit AFTER processing = at-least-once (a crash before commit causes a
  harmless-if-idempotent DUPLICATE).
  → [03_delivery_semantics.py:70](06_kafka/03_delivery_semantics.py#L70) (loss) / [line 75](06_kafka/03_delivery_semantics.py#L75) (duplicate)
  **Start here: the concepts**
  Crash after recording the offset but before handling the record and it can be lost to that group. Reverse the order and crash after handling but before recording the offset: the record can be processed twice.
- **Q:** What does Kafka's exactly-once actually require, and what does it NOT cover?
  **A:** An idempotent producer (dedupes retried batches) + a transactional producer wrapping
  both the output `produce()` and the input offset commit + `read_committed` on downstream
  consumers. It only covers Kafka-to-Kafka; an external DB sink still needs its own idempotent
  writes.
  → [03_delivery_semantics.py:82](06_kafka/03_delivery_semantics.py#L82)
  **Start here: the concepts**
  For a Kafka-to-Kafka transformation, include output records and consumed offsets in the same producer transaction and configure downstream readers appropriately. A separate email send is outside that transaction and needs its own deduplication strategy.
- **Q:** How do you handle a poison-pill message without blocking the whole partition?
  **A:** Classify the error first — permanent (bad schema/validation) goes straight to a DLQ;
  transient gets a few short inline retries, then routes to a delayed retry-tier TOPIC instead of
  sleeping in the consumer loop (which risks exceeding `max.poll.interval.ms` and triggering a
  rebalance).
  → [04_retry_topic_dlq.py:54](06_kafka/04_retry_topic_dlq.py#L54)
  **Start here: the concepts**
  Preserve the original payload or reference, source offset and error classification for investigation. Advance past the bad record only after the chosen handoff is durable. Exercise failure of the dead-letter write itself.
- **Q:** What's the trade-off of using retry-tier topics?
  **A:** You lose strict per-key ordering — a later event for the same key on the main topic can
  be processed before the retried one catches up.
  → [04_retry_topic_dlq.py:104](06_kafka/04_retry_topic_dlq.py#L104)
  **Start here: the concepts**
  Moving a failed event aside lets later events advance, which helps throughput but can reorder updates for the same entity. Decide whether an order's later shipment can proceed while its payment update is delayed.
- **Q:** What's the Confluent wire format, and how much overhead does Schema Registry add per message?
  **A:** The traditional Confluent Avro payload prefix adds five bytes: one format byte and four bytes for the schema ID. The record follows the prefix.
  → [05_schema_registry_avro_notes.md:7](06_kafka/05_schema_registry_avro_notes.md#L7)
  **Start here: the concepts**
  In the traditional Confluent Avro payload format, the leading magic byte and four-byte schema ID precede the encoded record. The schema itself is fetched or cached by ID. Tiny records feel this fixed overhead most strongly.
- **Q:** Under `BACKWARD` compatibility, which Avro schema changes are safe vs. unsafe?
  **A:** Safe: add a field WITH a default, or remove a field. Unsafe: add a field without a
  default, or change/remove a type incompatibly.
  → [05_schema_registry_avro_notes.md:39](06_kafka/05_schema_registry_avro_notes.md#L39)
  **Start here: the concepts**
  A new reader can supply a default for a newly added field when reading an older record that omitted it. Test old writer data against the exact new reader schema, including defaults and unions.

**`06_schema_registry_simulation.py`**

- **Q:** Describe the Confluent wire format.
  **A:** For traditional Confluent Avro encoding, a zero marker and a four-byte big-endian schema ID precede the record. Check the configured serializer before interpreting an unfamiliar payload.
  → [06_schema_registry_simulation.py:1](06_kafka/06_schema_registry_simulation.py#L1)
  **Start here: the concepts**
  Trace deserialization: read the format marker, decode the schema ID, look up the writer schema, and decode the bytes. The same ID can serve many messages; a registry lookup on every record would add avoidable latency.
- **Q:** BACKWARD vs FORWARD — which side do you upgrade first?
  **A:** BACKWARD (the default) means a new consumer can read old data, so upgrade **consumers**
  first. FORWARD means old consumers can read new data, so upgrade **producers** first.
  **Start here: the concepts**
  Backward compatibility lets a newer reader consume older writer data, enabling a reader-first rollout. Forward compatibility permits older readers to consume newer data. Include lagging and replay consumers in the rollout decision.
- **Q:** Why does `BACKWARD_TRANSITIVE` matter?
  **A:** Plain BACKWARD only checks against the *latest* version, so v1→v2→v3 can each pass while
  v3 cannot read v1 data — which a consumer replaying a 30-day topic will hit.
  **Start here: the concepts**
  Suppose three schema versions were deployed and an archive still holds version one. Comparing a candidate only with its immediate predecessor can miss replay failures. Transitive checks compare with the earlier accepted versions too.
- **Q:** Should a production service auto-register schemas?
  **A:** No. `auto.register.schemas=false`; CI registers after a compatibility check that fails
  the build. Otherwise any deployment can silently change a shared contract.
  **Start here: the concepts**
  Register reviewed schemas during delivery so an accidentally changed local model cannot create a production contract on first publish. Verify the producer can resolve the intended schema and monitor serialization failures at deployment.

**`07_kafka_python_config.py`**

- **Q:** Which Python Kafka client, and why?
  **A:** Compare required broker features, async integration, deployment support and measured throughput. Keep blocking poll and flush calls off the application's event loop.
  → [07_kafka_python_config.py:16](06_kafka/07_kafka_python_config.py#L16)
  **Start here: the concepts**
  Select the client together with the broker version, security configuration, required transactions and operational support. Benchmark representative payloads. A faster produce call alone can just mean more data sitting in a local buffer.
- **Q:** What is the minimum producer config for "do not lose messages"?
  **A:** For broker-side durability use appropriate replication, minimum ISR and producer acknowledgments. Configure compatible producer idempotence and retries. Handle delivery callbacks, bound the delivery deadline and account for outstanding sends at shutdown.
  → [07_kafka_python_config.py:105](06_kafka/07_kafka_python_config.py#L105)
  **Start here: the concepts**
  Define which failure the system must survive. Combine producer acknowledgments with replication, a suitable minimum ISR and delivery error handling. A callback reporting final failure needs an application action even with idempotence enabled.
- **Q:** Which consumer default loses data?
  **A:** The risky combination makes records committable on delivery to the application and then commits them before durable handling. Control offset storage and commits, and test a crash during processing.
  → [07_kafka_python_config.py:145](06_kafka/07_kafka_python_config.py#L145)
  **Start here: the concepts**
  Inspect the client's offset storage and commit policy. If a record becomes committable when handed to application code, a slow handler can lose work across restart. Verify the crash window using the chosen client settings.
- **Q:** What does `enable.idempotence=True` imply, and what does it NOT cover?
  **A:** Idempotence suppresses duplicate appends from a producer retrying the same batch. Use compatible acknowledgment, retry and in-flight settings for the client. Two business submissions require their own deduplication.
  → [07_kafka_python_config.py:182](06_kafka/07_kafka_python_config.py#L182)
  **Start here: the concepts**
  The broker can recognize a producer retry and avoid appending that retried batch twice. Two independent submissions of the same business order can still be accepted. Track the order's own idempotency key separately.
- **Q:** How do you catch a contradictory Kafka config before it ships?
  **A:** Validate at startup and fail the boot: idempotence with `acks=1`, `max.in.flight>5` with
  idempotence, `retries>0` with in-flight>1 and idempotence off (silent reordering), auto-commit with
  `read_committed`.
  → [07_kafka_python_config.py:182](06_kafka/07_kafka_python_config.py#L182)
  **Start here: the concepts**
  Add a configuration test for the exact client used in deployment. Start with a known working config, change one setting that conflicts with required delivery guarantees and assert startup validation fails visibly.
- **Q:** Where should the config live?
  **A:** Environment variables mapped to librdkafka keys (strip prefix, lowercase, `_` -> `.`), secrets
  from a secret manager, one profile per environment. MSK uses SASL_SSL + OAUTHBEARER with an IAM token
  callback; Confluent Cloud uses SASL_SSL + PLAIN.
  → [07_kafka_python_config.py:239](06_kafka/07_kafka_python_config.py#L239)
  **Start here: the concepts**
  Keep shared defaults versioned, apply environment-specific overrides at startup, and obtain secrets through your deployment secret mechanism. Log effective non-secret settings so a production behavior change can be traced to configuration.
- **Q:** My consumer keeps rebalancing. Why?
  **A:** Processing takes longer than `max.poll.interval.ms` between `poll()` calls. Fix the handler, or
  lower `max.poll.records` — never `sleep()` in the loop. Note `session.timeout.ms` (heartbeat) and
  `max.poll.interval.ms` (progress) are different clocks.
  → [07_kafka_python_config.py:64](06_kafka/07_kafka_python_config.py#L64)
  **Start here: the concepts**
  Compare poll intervals and processing duration with group settings. A worker taking too long between polls can lose a partition while healthy peers finish quickly. Bound batches and track assignment changes alongside processing latency.

**`08_kafka_to_aurora_sink.py`**

- **Q:** How do you consume from Kafka and write to Aurora without losing or duplicating rows?
  **A:** Poll a batch -> validate (poison straight to the DLQ) -> **one** transaction with **one**
  idempotent upsert -> **DB commit** -> *then* commit the Kafka offset. A crash in between means a
  redelivery that the upsert turns into a no-op.
  → [08_kafka_to_aurora_sink.py:208](06_kafka/08_kafka_to_aurora_sink.py#L208)
  **Start here: the concepts**
  Write the business change and its deduplication record in one database transaction. Commit the offset only after that succeeds. A replay then finds durable evidence of the earlier write.
- **Q:** What happens if you commit the Kafka offset first?
  **A:** A crash between the commit and the write loses the row **forever, silently** — which is also
  exactly what `enable.auto.commit=True` does to you on a 5-second timer.
  → [08_kafka_to_aurora_sink.py:156](06_kafka/08_kafka_to_aurora_sink.py#L156)
  **Start here: the concepts**
  Once an offset is committed the group may resume past that record. If the database write subsequently fails, restarting the consumer cannot recover it by ordinary group resumption. Reconciliation or a deliberate replay is required.
- **Q:** Why is a plain `INSERT` wrong?
  **A:** At-least-once delivery means redelivery is normal (every rebalance). A plain INSERT either
  raises `IntegrityError` and kills the batch, or — with no unique index — **double-counts revenue**,
  which nothing errors on. `ON CONFLICT (event_id) DO NOTHING` is the fix.
  → [08_kafka_to_aurora_sink.py:174](06_kafka/08_kafka_to_aurora_sink.py#L174)
  **Start here: the concepts**
  A plain insert on replay may create a second business row or fail forever on a unique constraint. Choose a stable event identifier, enforce uniqueness and define what an already-applied event means for the transaction.
- **Q:** Why batch the writes?
  **A:** Batching can reduce statement and commit round trips. Choose batch size using measured throughput, transaction time and replay cost. One client helper invocation can still issue several statements.
  → [08_kafka_to_aurora_sink.py:193](06_kafka/08_kafka_to_aurora_sink.py#L193)
  **Start here: the concepts**
  Batching amortizes round trips, but delays offset progress and increases replay size. Track the highest contiguous durable offset independently per partition; a later successful record must not hide an earlier failure.
- **Q:** Do Kafka transactions give you exactly-once into a database?
  **A:** No — they cover Kafka-to-Kafka only. There is no two-phase commit between Kafka and Aurora, so
  the **idempotent write** is what makes the replay harmless: at-least-once delivery, effectively-once
  effect.
  → [08_kafka_to_aurora_sink.py:208](06_kafka/08_kafka_to_aurora_sink.py#L208)
  **Start here: the concepts**
  Kafka cannot atomically commit an unrelated SQL write through its producer transaction. Exercise a crash immediately after the SQL commit. A unique event record should prevent a second application of that change after restart.
- **Q:** What is Aurora-specific about this?
  **A:** Writes go to the **writer** endpoint; a failover takes 30-60s and invalidates pooled sockets
  (`pool_pre_ping`, bounded lifetime, treat `OperationalError` as retryable); `pods x pool_size` must
  stay under `max_connections`; IAM auth tokens expire in 15 minutes.
  → [08_kafka_to_aurora_sink.py:299](06_kafka/08_kafka_to_aurora_sink.py#L299)
  **Start here: the concepts**
  Aurora still presents the transaction semantics of the selected PostgreSQL- or MySQL-compatible engine. A failover can interrupt connections and obscure the commit result. Reconnect and use the persisted event identity to determine what happened.
- **Q:** How do you update the database and publish an event atomically?
  **A:** You cannot — there is no transaction spanning both. Use the **transactional outbox**: write the
  event row in the same transaction as the business data, then relay it (or let Debezium tail it). Every
  clever ordering of two separate writes leaves a window.
  → [08_kafka_to_aurora_sink.py:380](06_kafka/08_kafka_to_aurora_sink.py#L380)
  **Start here: the concepts**
  Insert the business update and an outbox row in one local transaction. A relay publishes committed outbox rows and can publish twice if it crashes before recording success. Consumers therefore need stable event IDs.

### 07 — Caching & Queues

- **Q:** What's the cache-aside pattern, and how do you keep it correct across writes?
  **A:** On a miss, read the source and cache the result with an expiry. After a successful source update, invalidate the key. Concurrent misses can still repopulate it with an older value.
  → [01_cache_aside_pattern.py:79](07_caching_queues/01_cache_aside_pattern.py#L79)
  **Start here: the concepts**
  Trace a reader that loads price 10 and pauses. A writer commits price 12 and deletes the cache key. The reader resumes and stores 10. Deletion alone leaves a stale price until expiry or another invalidation. For a checkout that promises the current price, validate it against the authoritative store when accepting the order.
- **Q:** What is a cache stampede, and how do you stop 20 concurrent misses from all hitting the DB?
  **A:** Allow one loader per missing key and let other requests briefly wait for its result. Bound both the wait and the loader lifetime.
  → [02_cache_stampede_lock.py:63](07_caching_queues/02_cache_stampede_lock.py#L63) (broken) / [line 100](07_caching_queues/02_cache_stampede_lock.py#L100) (fixed)
  **Start here: the concepts**
  When a popular key expires, many workers can miss together. Count database reads while running the example with twenty callers. Shorten the waiting deadline below the time needed to rebuild the value. Waiting callers can now fall back to their own reads, so the single-read result depends on timing.
- **Q:** How does a bounded queue give you backpressure for free?
  **A:** A bounded queue makes a producer wait when all slots are occupied and it uses blocking put(). A timeout or a nonblocking put lets the producer handle overload explicitly.
  → [03_queue_patterns.py:19](07_caching_queues/03_queue_patterns.py#L19)
  **Start here: the concepts**
  With two queue slots and a paused consumer, the first two puts succeed. The third waits until a consumer takes an item. Watch producer wait time as well as queue depth: the queue can stay at capacity while callers upstream wait longer. Decide whether the caller can wait, retry later, or needs an immediate overload response.
- **Q:** How does an SQS-style visibility timeout + DLQ actually work end to end?
  **A:** Receiving a message temporarily hides it. Delete it after durable processing. If it remains undeleted, it can be delivered again; a configured redrive policy can move repeatedly received messages to a dead-letter queue.
  → [03_queue_patterns.py:46](07_caching_queues/03_queue_patterns.py#L46)
  **Start here: the concepts**
  A worker commits an order and crashes before deleting its message. After the visibility window, a second worker can receive the same order. Record the message or order ID with the business update so a retry cannot create another order. For an unusually slow job, extend visibility while it is making progress. [Amazon SQS visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

### 08 — Scaling & Production Resilience

- **Q:** Why does exponential backoff need jitter, specifically?
  **A:** Exponential backoff spaces out attempts. Jitter randomizes the delay across clients so their retries are less likely to arrive together.
  → [01_retry_backoff.py:77](08_scaling_production_resilience/01_retry_backoff.py#L77)
  **Start here: the concepts**
  Imagine ten workers all time out at noon and retry exactly one second later. The dependency gets a second burst. With full jitter, each worker samples a delay between zero and its capped backoff for that attempt. Limit total attempts and elapsed time; a timed-out write also needs a way to recognize a previous success.
- **Q:** What are the exact state transitions of a circuit breaker?
  **A:** A closed breaker allows calls. Crossing its configured failure threshold opens it. After a cooldown, a half-open breaker admits a limited probe; its outcome determines whether normal calls resume or the breaker opens again.
  → [02_circuit_breaker.py:18](08_scaling_production_resilience/02_circuit_breaker.py#L18)
  **Start here: the concepts**
  Suppose a payment gateway repeatedly times out. Track outbound attempts as well as failed requests. When the breaker opens, callers may still get errors while outbound attempts drop. A successful probe supplies evidence of recovery. This example uses one probe; other policies may require several successes.
- **Q:** Circuit breaker vs. rate limiter — what is each one actually protecting?
  **A:** A rate limiter admits work at a configured rate. A circuit breaker uses observed failures to decide whether to attempt a call. Either can protect downstream capacity, but they react to different signals.
  → [03_rate_limiter.py:23](08_scaling_production_resilience/03_rate_limiter.py#L23)
  **Start here: the concepts**
  If a healthy search API receives a burst above its quota, a limiter can reject excess requests even while every admitted request succeeds. If a slow upstream times out at just one call per second, traffic can stay below quota while the breaker opens. Check admission rejections and dependency failures separately.
- **Q:** Liveness vs. readiness — why does conflating them cause outages?
  **A:** Readiness controls eligibility for new Service traffic. Repeated liveness failures trigger a container restart. Routing changes take time to propagate and existing connections can still carry requests.
  → [04_health_checks_graceful_shutdown.py:22](08_scaling_production_resilience/04_health_checks_graceful_shutdown.py#L22)
  **Start here: the concepts**
  Consider a temporary database outage. Restarting all API containers can add reconnect traffic while the database is recovering. Use a liveness check for a local failure that restarting can remedy. Decide whether database availability belongs in readiness by asking which requests the instance can still serve. [Kubernetes probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- **Q:** What does a graceful shutdown sequence actually have to do, in order?
  **A:** During termination, stop admitting new work, finish or safely hand off work already accepted, flush buffered results, and exit within the shutdown deadline.
  → [04_health_checks_graceful_shutdown.py:62](08_scaling_production_resilience/04_health_checks_graceful_shutdown.py#L62)
  **Start here: the concepts**
  A worker may have written an order while its queue acknowledgment is still buffered. If it exits now, another worker may process the message again. Verify the durable write before acknowledging, bound the drain time, and exercise the timeout path with one deliberately slow job.

**`05_metrics_alerting_simulation.py`**

- **Q:** What is the cardinality trap?
  **A:** Labelling a metric with a raw path or a user/order ID creates one time series per value.
  Millions of series OOM your Prometheus — during the incident you needed it for. Use the route
  *template*; per-entity detail belongs in logs and traces.
  → [05_metrics_alerting_simulation.py:1](08_scaling_production_resilience/05_metrics_alerting_simulation.py#L1)
  **Start here: the concepts**
  A time series exists for every distinct label combination. Putting order IDs on a request counter can create a new series for every request. Use a bounded route label and put the order ID in a trace or structured log.
- **Q:** Histogram or Summary?
  **A:** Histogram. A Summary computes quantiles per instance, and quantiles **cannot** be
  averaged across instances — a Histogram exports bucket counts, which are additive.
  **Start here: the concepts**
  For a fleet-wide latency percentile, combine compatible histogram bucket counts before computing the percentile. Instance-level summary quantiles cannot be averaged into a fleet percentile; the busiest instance might serve most of the requests.
- **Q:** What is an error budget and what is it *for*?
  **A:** `1 − SLO`. It is a deployment risk budget: budget left means ship freely, budget spent
  means freeze features and work on reliability.
  **Start here: the concepts**
  For a request-based 99.9% success objective, a million eligible requests allow a thousand bad ones over that window. Agree how the team reacts to budget burn and which requests count before treating the metric as a release signal.
- **Q:** Why multi-window burn-rate alerts instead of "error rate > 1%"?
  **A:** A flat threshold is both too noisy (keeps firing on a 1h average after a blip ended) and
  too blind (misses a slow 4x burn that sits under the threshold). Requiring a long **and** a
  short window to breach fixes both.
  **Start here: the concepts**
  A long window identifies meaningful budget loss, while a short window checks whether it is still happening. Test with a short recovered spike and a sustained slow failure so both alert delay and noise are visible.

**`06_saga_orchestration.py`**

- **Q:** How do you keep data consistent across services without a distributed transaction (2PC)?
  **A:** A saga: a sequence of local transactions, each with a compensating action. When a step fails,
  the steps that already ran are compensated in reverse order.
  → [06_saga_orchestration.py:87](08_scaling_production_resilience/06_saga_orchestration.py#L87)
  **Start here: the concepts**
  An order may reserve stock and then fail payment. Each service records its own committed change. A compensation releases the reservation and the coordinator records progress so a restart can resume the unfinished recovery.
- **Q:** Why compensate in reverse order?
  **A:** Later steps may depend on earlier ones (a shipment needs a payment); undoing newest-first keeps
  every intermediate state valid, like unwinding a stack.
  → [06_saga_orchestration.py:96](08_scaling_production_resilience/06_saga_orchestration.py#L96)
  **Start here: the concepts**
  If a shipment depends on a reservation, cancel the shipment before releasing stock for another buyer. Use actual dependencies to select compensation order; independent actions can sometimes be undone concurrently.
- **Q:** What if a compensation itself fails?
  **A:** Retry it with backoff until it succeeds, and make it idempotent so a retry or a redelivered
  message cannot refund twice. After the retries run out, park it for a human with an alert.
  → [06_saga_orchestration.py:102](08_scaling_production_resilience/06_saga_orchestration.py#L102)
  **Start here: the concepts**
  Persist compensation status and retry with a stable operation ID. A lost refund acknowledgment must not trigger a second refund. Route unresolved cases to an owner with enough history to reconcile the external result.
- **Q:** Orchestration or choreography?
  **A:** Orchestration: one coordinator calls each step and owns the state (Temporal, Step Functions);
  easy to follow and monitor. Choreography: services react to each other's events; looser, but
  the overall flow is hard to see. A saga also gives NO isolation: others see half-done state.
  → [06_saga_orchestration.py:151](08_scaling_production_resilience/06_saga_orchestration.py#L151)
  **Start here: the concepts**
  In orchestration, look at one workflow's state to find the next action. In choreography, reconstruct it from events and handlers. More participants make tracing and safely changing implicit dependencies increasingly important.

### 09 — AWS Lambda & Streaming Large Files

- **Q:** Why initialize clients OUTSIDE the Lambda handler function?
  **A:** Code outside the handler is reused across warm invocations — initializing inside pays
  connection-setup cost on every single call.
  → [01_lambda_handler_patterns.py:62](09_aws_lambda_streaming/01_lambda_handler_patterns.py#L62)
  **Start here: the concepts**
  A reused execution environment can retain an initialized client and its connection pool between invocations. It may also disappear at any time. Store durable state externally and keep request-specific data out of the reusable client.
- **Q:** What must a Lambda handler do on failure for retries/DLQ to work at all?
  **A:** Signal failure according to the invocation type. A normal handler return counts as success for asynchronous invocation. A configured batch event source may accept partial failure responses.
  → [01_lambda_handler_patterns.py:71](09_aws_lambda_streaming/01_lambda_handler_patterns.py#L71)
  **Start here: the concepts**
  For asynchronous invocation, returning an error-looking dictionary still counts as a normal function return. Signal failure according to the event source. An SQS batch can report individual failed items if partial batch response is enabled.
- **Q:** How do you process a file bigger than the function's memory without crashing?
  **A:** Stream it (row-by-row via the response body's streaming interface) with a bounded batch
  buffer, instead of `.read()`-ing the whole thing — this repo measures a 98.7% memory reduction
  doing exactly that.
  → [02_stream_large_file_s3_simulation.py:44](09_aws_lambda_streaming/02_stream_large_file_s3_simulation.py#L44)
  **Start here: the concepts**
  Read bounded chunks and keep only the state needed by the transform. An arbitrary byte boundary can split a line or a multibyte character. Use a streaming parser and test a record spanning two chunks.

**`03_large_file_processing.py`**

- **Q:** How would you process a 100GB file?
  **A:** Stream it — iterating a file object yields one line at a time, so peak memory is the longest
  *line*, identical at 10MB and 100GB (measured: 39MB vs 170KB on the same input). The S3 version wraps
  the `StreamingBody` instead of calling `.read()` on it.
  → [03_large_file_processing.py:80](09_aws_lambda_streaming/03_large_file_processing.py#L80)
  **Start here: the concepts**
  Plan around peak memory and restart cost. Stream records, write bounded partitions, and checkpoint only after output is durable. A single unusually large record can still exceed the limit, so check maximum record size.
- **Q:** What is a generator pipeline and why does it matter?
  **A:** Compose parse -> filter -> transform as generators; each record flows all the way through before
  the next is read, so peak memory is one record regardless of stage count. It reads like a query and
  each stage is unit-testable with three dicts.
  → [03_large_file_processing.py:121](09_aws_lambda_streaming/03_large_file_processing.py#L121)
  **Start here: the concepts**
  Each generator hands one record to the next stage on demand. Counting can consume the stream without retaining every row. Inserting a sort or list in the middle can materialize the entire input again.
- **Q:** Which operations can you do in one pass, and which cannot?
  **A:** One pass: sum/count/filter/map, and GROUP BY with few distinct keys. **Not** one pass: sort,
  exact dedupe, joins, exact percentiles. High-cardinality GROUP BY needs hash-partitioning into N files
  first — which is literally a shuffle.
  → [03_large_file_processing.py:155](09_aws_lambda_streaming/03_large_file_processing.py#L155)
  **Start here: the concepts**
  A running count or maximum needs fixed state. An exact median generally needs more information about the value distribution; exact grouping can require one entry per distinct key. Decide which accuracy and memory constraints apply.
- **Q:** How do you sort a file larger than RAM?
  **A:** External merge sort: read a chunk, sort it in memory, write a sorted run to disk; then
  `heapq.merge` across the runs, which holds one record per run. The same two phases as `sort -S`,
  Postgres and Spark.
  → [03_large_file_processing.py:182](09_aws_lambda_streaming/03_large_file_processing.py#L182)
  **Start here: the concepts**
  Sort chunks that fit in RAM, write sorted runs, then merge by keeping only the next record from each run available. Limit the merge fan-in to fit open-file and memory limits; intermediate disk use matters.
- **Q:** How do you deduplicate 2 billion IDs?
  **A:** Exact: hash-partition so all copies of a key land in the same file, then a `set` per file.
  Approximate: a Bloom filter — fixed memory, **no false negatives**, but it can drop a genuinely new
  record, so use it as a pre-filter in front of a DB check.
  → [03_large_file_processing.py:239](09_aws_lambda_streaming/03_large_file_processing.py#L239)
  **Start here: the concepts**
  Partition by a stable hash so equal IDs land in the same partition, then deduplicate each partition exactly. A Bloom filter alone can mistake a new ID for an old one and discard valid data.
- **Q:** How do you parallelise it, and what is the trap?
  **A:** Split into byte ranges that **start on record boundaries** — seek to the nominal offset, then
  advance to the next newline; `size // n` splits a row in half. Then processes, not threads (the GIL
  blocks CPU-bound parsing). The chunk descriptor is two integers, so it also works as a ranged S3 GET
  per Lambda.
  → [03_large_file_processing.py:299](09_aws_lambda_streaming/03_large_file_processing.py#L299)
  **Start here: the concepts**
  Split work at valid record boundaries, give workers independent output partitions, and merge deterministically. Passing huge Python objects through a process pool can cost more than the work saved.
- **Q:** How do you survive a crash 80GB in?
  **A:** Chunk the work and checkpoint after each chunk, writing to a temp file and `os.replace`-ing it
  so a crash mid-write leaves the previous checkpoint intact. The write must be idempotent, and the
  checkpoint goes *after* the side effect commits.
  → [03_large_file_processing.py:362](09_aws_lambda_streaming/03_large_file_processing.py#L362)
  **Start here: the concepts**
  Tie the checkpoint to both input identity and completed output. On restart check that the input version is unchanged, replay the last incomplete unit, and use deterministic output keys to avoid duplicate records.
- **Q:** Why is a single `.gz` a problem?
  **A:** It is **not splittable** — it must be decompressed from byte 0, so byte-range parallelism is
  impossible. Use many smaller `.gz` objects, or Parquet (columnar + row groups + predicate pushdown).
  → [03_large_file_processing.py:402](09_aws_lambda_streaming/03_large_file_processing.py#L402)
  **Start here: the concepts**
  A normal gzip stream depends on earlier compression state. Jumping to an arbitrary compressed offset generally cannot resume decoding there. Use independently compressed partitions or an indexed format if parallel recovery matters.
- **Q:** Should this be Python at all?
  **A:** Often not. If it is in S3 and the work is SQL-shaped, convert to Parquet once and use Athena, or
  run DuckDB on one box. Write the Python streaming version when the per-record transform is genuinely
  custom or must run inside an existing service.
  → [03_large_file_processing.py:440](09_aws_lambda_streaming/03_large_file_processing.py#L440)
  **Start here: the concepts**
  Compare moving 100 GB to the application with running a filtered aggregation beside the data. A columnar query engine can skip irrelevant columns and partitions. Keep Python for control flow or transforms the engine cannot express well.

### 10 — GenAI / LLM Patterns

- **Q:** What's the actual pipeline shape of RAG, end to end?
  **A:** `embed(query)` → similarity search a vector DB for top-k chunks → inject them into the
  prompt → LLM generates grounded in that context, with citations back to the source chunks.
  → [02_rag_pipeline_concept.py:66](10_genai_llm_patterns/02_rag_pipeline_concept.py#L66)
  **Start here: the concepts**
  During ingestion, split documents and store text, source location, access scope and searchable representations. At query time retrieve permitted passages, assemble context, generate an answer and check whether each citation actually supports its claim.
- **Q:** What's the single most effective anti-hallucination prompt instruction?
  **A:** Ask for answers supported by the supplied evidence and require abstention when evidence is insufficient. Evaluate on both answerable and unanswerable questions.
  → [01_prompt_engineering_examples.py:43](10_genai_llm_patterns/01_prompt_engineering_examples.py#L43)
  **Start here: the concepts**
  Tell the model to identify missing evidence and abstain when needed. Then include an unanswerable question in evaluation. A well-worded prompt cannot recover information the retriever never found or guarantee a faithful answer.
- **Q:** RAG vs. fine-tuning — how do you decide?
  **A:** RAG for knowledge that changes often and needs citations; fine-tune only when the model
  needs to think/respond DIFFERENTLY (style, behavior), not just know new facts.
  → [10_genai_llm_patterns/README.md](10_genai_llm_patterns/README.md)
  **Start here: the concepts**
  Use retrieval when the answer changes as documents change or citations are required. Tune a model when repeated examples teach a stable behavior such as output style. Evaluate these goals separately before combining them.
- **Q:** What's semantic caching, and why is a naive similarity threshold risky?
  **A:** Cache LLM responses by MEANING (embedding similarity), not exact string match, so
  paraphrased questions hit the cache too — but too low a threshold starts serving a wrong cached
  answer to unrelated questions.
  → [03_semantic_caching_concept.py:52](10_genai_llm_patterns/03_semantic_caching_concept.py#L52)
  **Start here: the concepts**
  Two questions with similar wording can differ by tenant, currency, date or permission. Include that context and data version in cache eligibility before comparing embeddings. Evaluate incorrect hits as well as the hit rate.

### 11 — Coding Challenges

- **Q:** Group anagrams — what's the key insight, and the complexity trade-off between approaches?
  **A:** Two words are anagrams iff sorting their characters gives the same key. A sort-based key
  is O(n·k log k); a character-frequency-array key is O(n·k) — faster for long words, at the cost
  of a fixed 26-slot allocation per word.
  → [01_anagram_grouping.py:17](11_coding_challenges/01_anagram_grouping.py#L17) (sort) / [line 27](11_coding_challenges/01_anagram_grouping.py#L27) (freq)
  **Start here: the concepts**
  Anagrams share letter frequencies. Sorting letters gives a straightforward key; a fixed-size count tuple works for a fixed alphabet. Define normalization and permitted characters before claiming constant key size.
- **Q:** Max of every sliding window of size k — how do you get from O(n·k) to O(n)?
  **A:** A monotonic decreasing deque of INDICES — the front is always the current window's max;
  each index is pushed and popped at most once across the whole array.
  → [02_sliding_window_max.py:21](11_coding_challenges/02_sliding_window_max.py#L21)
  **Start here: the concepts**
  Keep candidate indices in decreasing value order. Discard expired indices at the front and dominated values at the back. Each index enters and leaves at most once, giving linear total work over the array.
- **Q:** How do you implement an O(1) get/put LRU cache from scratch, without `OrderedDict`?
  **A:** A dict for O(1) key lookup + a hand-rolled doubly linked list (with head/tail sentinels)
  for O(1) reordering on access — this is literally what `OrderedDict` does internally.
  → [03_lru_cache.py:47](11_coding_challenges/03_lru_cache.py#L47)
  **Start here: the concepts**
  Use a dictionary for key-to-node lookup and a doubly linked list for recency. On a hit move the node; on eviction remove the same node from both structures. Test updates and capacity one for stale dictionary entries.
- **Q:** Why can't you reverse a string truly "in place" in Python?
  **A:** Strings are immutable — convert to a list of characters first, two-pointer swap in place
  on the list, then `"".join()`.
  → [04_reverse_string.py:14](11_coding_challenges/04_reverse_string.py#L14)
  **Start here: the concepts**
  A Python string cannot have individual characters overwritten. Slicing produces another string. If the interviewer supplies a mutable character buffer instead, swap from the two ends toward the center.
- **Q:** Design a retry decorator with a retry limit and exponential backoff. What makes it production
  code rather than a loop with a `sleep`?
  **A:** Three nesting levels (it takes arguments), `functools.wraps`, `delay = base * factor^(n-1)`
  capped by `max_delay`, **jitter** so N failing clients do not retry in the same instant, retry only
  transient errors, a bare `raise` on the last attempt so the traceback survives — and an **injectable
  `sleep`** so the tests assert the exact delay sequence in microseconds instead of waiting.
  → [05_retry_decorator.py:59](11_coding_challenges/05_retry_decorator.py#L59) (decorator) / [line 36](11_coding_challenges/05_retry_decorator.py#L36) (the delay maths)
  **Start here: the concepts**
  Define which exceptions are transient, bound both attempts and elapsed time, and preserve the final failure. Test the wrapper with an injected clock or sleeper so delay progression can be checked deterministically.
- **Q:** Why is jitter not optional?
  **A:** Without it, 100 clients that failed together retry at exactly 0.1s, 0.2s, 0.4s... — a
  synchronised spike precisely while the service is recovering. Full jitter is `uniform(0, delay)`.
  → [05_retry_decorator.py:36](11_coding_challenges/05_retry_decorator.py#L36)
  **Start here: the concepts**
  Clients that fail together can retry together even with exponential delays. Jitter randomizes when each client tries again. It is most useful for shared failures with many callers; one isolated retry has no herd to disperse.
- **Q:** Why does a retry decorator need a *time* budget as well as an attempt limit?
  **A:** The decorator's limit is attempts; the caller's limit is time. A caller with a 2s SLA does not
  care that you had 5 attempts left — so check the budget **before** sleeping.
  → [05_retry_decorator.py:59](11_coding_challenges/05_retry_decorator.py#L59)
  **Start here: the concepts**
  Five attempts can exceed a caller's deadline if each waits on a slow dependency. Compute the remaining budget before sleeping or starting a call, and cap the call timeout as well as the backoff.
- **Q:** What is the trap in an async retry decorator?
  **A:** A blocking `time.sleep()` stalls the whole event loop — every other coroutine waits. Use
  `await asyncio.sleep()`. (And `CancelledError` is a `BaseException`, so `except Exception` correctly
  does not retry a cancelled task.)
  → [05_retry_decorator.py:101](11_coding_challenges/05_retry_decorator.py#L101)
  **Start here: the concepts**
  An async wrapper must await the wrapped operation inside the exception handler and use an asynchronous sleep. Sleeping synchronously blocks unrelated requests on the event loop. Allow cancellation to propagate.
- **Q:** What can retries alone not fix?
  **A:** A dependency that is already saturated — retrying triples your offered load at the worst moment.
  You need a **circuit breaker** alongside, and the operation must be **idempotent**, or a retry
  double-charges the customer.
  → [05_retry_decorator.py:59](11_coding_challenges/05_retry_decorator.py#L59)
  **Start here: the concepts**
  A retry can outlast a transient fault. It cannot fix invalid input, restore missing capacity, or establish whether a timed-out payment already succeeded. Classify the error and reconcile ambiguous side effects.
- **Q:** Search for a keyword in a nested dictionary and return the matching key. What do you ask first?
  **A:** Four things: does it nest through lists too, first match or all matches, exact or substring, and
  do you want the key or the **path** — because "city" appearing twice is useless without
  `customer.address.city`.
  → [06_nested_dict_search.py:47](11_coding_challenges/06_nested_dict_search.py#L47)
  **Start here: the concepts**
  Ask whether the keyword matches a key or a value, what to return for duplicates, and whether to descend into lists. A small example with the same key in two branches exposes ambiguous requirements immediately.
- **Q:** What is the subtle bug in the obvious recursive solution?
  **A:** Guarding with `if found:` instead of `if found is not None:` — a falsy *key* like `0` or `""` is
  then skipped, and the search silently continues past a correct answer.
  → [06_nested_dict_search.py:47](11_coding_challenges/06_nested_dict_search.py#L47)
  **Start here: the concepts**
  A valid match can be located under an empty-string or zero key. A truthiness test drops it. Use a sentinel distinct from all valid return values and test a match inside a nested branch.
- **Q:** Why return a generator for the all-matches version?
  **A:** The caller chooses the cost: `next(gen, None)` stops at the first match, `list(gen)` walks
  everything, `islice(gen, 10)` takes ten. One function, three cost profiles.
  → [06_nested_dict_search.py:70](11_coding_challenges/06_nested_dict_search.py#L70)
  **Start here: the concepts**
  Yielding matches allows the caller to stop after the first few hits. It also avoids collecting every path up front. If paths are assembled in a mutable list, yield a snapshot before backtracking.
- **Q:** When must the search be iterative rather than recursive?
  **A:** When the data is deep or **untrusted** — Python's ~1000-frame recursion limit makes the recursive
  version a DoS vector on adversarially nested JSON. An explicit stack is bounded only by heap, and
  `popleft` instead of `pop` gives breadth-first (the shallowest match, usually the one a human meant).
  → [06_nested_dict_search.py:121](11_coding_challenges/06_nested_dict_search.py#L121)
  **Start here: the concepts**
  A deeply nested input can exhaust Python's call stack. Hold pending nodes and paths in an explicit stack. If the input can contain references back to ancestors, define how to detect cycles.
- **Q:** "Now do this 10,000 times a second."
  **A:** Flatten once into a `value -> [paths]` index: O(n) to build, O(1) per lookup. And if the data
  lives in Postgres, it is a `jsonb` containment query with a GIN index — do not walk JSON in Python when
  the database can index it.
  → [06_nested_dict_search.py:175](11_coding_challenges/06_nested_dict_search.py#L175)
  **Start here: the concepts**
  Repeated exact-value lookup can justify building an index once. Include the cost of keeping it consistent after updates, and keep multiple matching paths per value. Substring matching needs a different indexing strategy.

---

**`07_linked_list_tree_graph.py`**

- **Q:** How do you reverse a linked list, and what is the invariant?
  **A:** Iteratively: `prev` is the reversed part, `head` the rest; move one node across per step. O(n)
  time, O(1) space. The recursive version uses O(n) stack and hits Python's recursion limit.
  → [07_linked_list_tree_graph.py:39](11_coding_challenges/07_linked_list_tree_graph.py#L39)
  **Start here: the concepts**
  Before changing the next link, save the rest of the original chain. At each step the previous pointer heads the reversed prefix and the current pointer heads the untouched suffix. Check empty and single-node inputs.
- **Q:** How do you detect a cycle in a linked list?
  **A:** Floyd's two pointers: fast moves two steps, slow one; inside a cycle fast must meet slow. O(1) space.
  → [07_linked_list_tree_graph.py:56](11_coding_challenges/07_linked_list_tree_graph.py#L56)
  **Start here: the concepts**
  Advance one pointer one link and another two links at a time. Reaching the end proves there is no cycle; meeting after advancing indicates a loop. Compare node identities because distinct nodes can hold equal values.
- **Q:** Why is checking each node against its parent the wrong way to validate a BST?
  **A:** A node deep in the left subtree can be larger than an ancestor. Pass the allowed (low, high)
  range down instead.
  → [07_linked_list_tree_graph.py:128](11_coding_challenges/07_linked_list_tree_graph.py#L128)
  **Start here: the concepts**
  A right child's left descendant can be smaller than the root while satisfying every immediate parent comparison. Carry the permitted lower and upper bounds down the tree, with an explicit policy for duplicate keys.
- **Q:** How do you find the kth smallest value in a BST?
  **A:** An in-order traversal visits values in sorted order; stop at the kth. Use an explicit stack so
  deep trees do not hit the recursion limit.
  → [07_linked_list_tree_graph.py:149](11_coding_challenges/07_linked_list_tree_graph.py#L149)
  **Start here: the concepts**
  In-order traversal visits a valid BST in sorted order. Stop on the kth visited node. For many queries on a changing tree, subtree sizes can reduce lookup cost but must be updated on every mutation.
- **Q:** How do you count islands in a grid?
  **A:** Scan every cell; each unvisited land cell starts a BFS flood fill that marks its island. O(rows x cols).
  → [07_linked_list_tree_graph.py:191](11_coding_challenges/07_linked_list_tree_graph.py#L191)
  **Start here: the concepts**
  When a land cell is first seen, flood-fill all connected land and count that component once. Mark cells when enqueuing to avoid duplicate work. Agree whether diagonal neighbors count.
- **Q:** How do you order tasks with dependencies, and detect a cycle?
  **A:** Kahn's algorithm: repeatedly take nodes with no incoming edges. If some nodes never come out,
  they sit on a cycle.
  → [07_linked_list_tree_graph.py:209](11_coding_challenges/07_linked_list_tree_graph.py#L209)
  **Start here: the concepts**
  Track how many prerequisites each task still has. Schedule zero-count tasks and decrement their dependents. If tasks remain after the queue empties, some are in or blocked by a cycle; not every remaining task lies on the cycle.
- **Q:** Shortest path in a grid: BFS or Dijkstra?
  **A:** BFS when every step costs the same; Dijkstra (a heap) when edges have weights. Use a deque for BFS:
  `list.pop(0)` is O(n) and turns BFS into O(n^2).
  → [07_linked_list_tree_graph.py:231](11_coding_challenges/07_linked_list_tree_graph.py#L231)
  **Start here: the concepts**
  When every step costs one, BFS explores by distance. For nonnegative unequal costs use a priority queue and track the best known cost. A shorter geometric route can cost more if its terrain is expensive.

### 12 — Framework Internals

**`01_repository_pattern.py`**

- **Q:** What is the single highest-value structural decision when laying out a service?
  **A:** The repository pattern — it lets you swap PostgreSQL for Couchbase, or add a cache
  layer, without touching business logic, and lets you unit-test services with no database.
  → [01_repository_pattern.py:1](12_framework_internals/01_repository_pattern.py#L1)
  **Start here: the concepts**
  Keep business decisions in a module callable with ordinary Python values. The API translates requests into those values and persistence implements the storage contract. A CLI can then reuse the same checkout rules.
- **Q:** Should a repository call `commit()`?
  **A:** No — `flush()` only. The *service* owns the transaction boundary, because one business
  operation may span several repositories and must commit atomically.
  **Start here: the concepts**
  The caller that knows the complete business operation should own its transaction boundary. If one repository commits inventory before another writes the order, the service can no longer roll both changes back together.
- **Q:** Why must the service layer never import the web framework?
  **A:** So the same service is callable from a Kafka consumer, a CLI command or a Lambda. It
  raises *domain* exceptions; a central handler maps those to HTTP status codes in one place.
  **Start here: the concepts**
  A payment policy needs amounts, balances and outcomes. Passing an HTTP request into that policy forces scheduled jobs and tests to imitate a web server. Map transport-specific errors at the boundary.

**`02_dependency_injection.py`**

- **Q:** What does FastAPI's `Depends()` actually do?
  **A:** Resolves a dependency graph per request, caches each dependency once per request, and
  supports `yield` for setup/teardown that runs after the response.
  → [02_dependency_injection.py:1](12_framework_internals/02_dependency_injection.py#L1)
  **Start here: the concepts**
  A dependency is a callable FastAPI resolves for a route or another dependency. Describe its prerequisites through parameters, then test the route with an override that supplies a known value.
- **Q:** Why does per-request caching matter?
  **A:** A `get_db` depended on by three other dependencies opens **one** connection, so all
  your queries run in one transaction. Without it you'd get three connections.
  **Start here: the concepts**
  If authentication and audit both depend on the same per-request identity loader, reuse can avoid a second lookup and produce a consistent identity. Distinguish this from sharing cached results across requests or users.
- **Q:** Why is DI better than a module-level `settings` global?
  **A:** `app.dependency_overrides` swaps any node of the graph in tests with no patching and no
  source changes — which is why the unit suite runs in milliseconds.
  **Start here: the concepts**
  Injecting settings lets a test build two independent app configurations in one process. A module-level singleton evaluated at import can preserve yesterday's environment and make test order affect results.

**`03_plugin_architecture.py`**

- **Q:** Three ways to build a plugin system, and their trade-offs?
  **A:** A decorator registry (simple, but the module must be *imported* to register);
  `__init_subclass__` (registers at class definition, subclasses only); setuptools entry points
  (a separate pip package can extend you, at packaging cost).
  → [03_plugin_architecture.py:1](12_framework_internals/03_plugin_architecture.py#L1)
  **Start here: the concepts**
  A hard-coded registry is explicit and easy to test. Decorator registration depends on importing plugin modules. Package entry points let separately installed distributions advertise plugins; validate their interface and handle load failures.
- **Q:** When should you *not* build a plugin system?
  **A:** For two or three implementations you control — an `if`/`else` and a config value is the
  right amount of engineering until a third party actually needs to extend you.
  **Start here: the concepts**
  If two known handlers ship with the application and change together, a simple mapping may suffice. A plugin API adds compatibility and lifecycle obligations. Introduce it when independent installation or extension is a real requirement.

**`04_middleware_and_config.py`**

- **Q:** In what order does middleware run?
  **A:** The middleware added **last** is the **outermost** and runs **first**. Get it wrong and
  a cache hit short-circuits before your auth check.
  → [04_middleware_and_config.py:1](12_framework_internals/04_middleware_and_config.py#L1)
  **Start here: the concepts**
  Middleware wraps the application like nested calls. The outer layer sees a request first and its response last. Log entry and exit for two layers in a test to verify the registration order in your framework.
- **Q:** What's the cardinality trap in metrics middleware?
  **A:** Labelling by `request.url.path` creates one time series per order ID. Use the route
  *template* (`/orders/{id}`), or you'll OOM Prometheus during the incident you needed it for.
  **Start here: the concepts**
  Use a route template as the label, such as an orders route with a placeholder. Individual order IDs create a new series for almost every request, exhausting monitoring capacity as traffic grows.
- **Q:** Why should config validation happen at startup?
  **A:** A missing `DB_URL` or a typo'd `WORKER=8` should crash the process at boot, in staging,
  with a message naming the problem — not silently use a default and surface at 3am.
  **Start here: the concepts**
  A missing database URL discovered on the first checkout turns a deployment error into a user failure. Parse required fields, types and incompatible combinations during application startup and report the field without logging credentials.

**`05_jwt_and_password_hashing.py`**

- **Q:** Is a JWT encrypted? What does the signature actually protect?
  **A:** No: header and payload are only Base64URL-encoded, so anyone can read them. The HMAC (or
  RSA/EC) signature proves the token was not edited and was issued by a key holder. Never put
  secrets or personal data in the payload.
  → [05_jwt_and_password_hashing.py:47](12_framework_internals/05_jwt_and_password_hashing.py#L47)
  **Start here: the concepts**
  A signed token can expose readable claims to its holder. A verified signature binds protected header and payload bytes to the configured key. Check expiry, issuer, audience and authorization independently.
- **Q:** What is the `alg: none` attack, and how do you stop it?
  **A:** Reject unsigned tokens wherever authentication requires a signature. Configure the verifier's permitted algorithms and trusted keys independently of the token, then validate issuer, audience and expiry.
  → [05_jwt_and_password_hashing.py:61](12_framework_internals/05_jwt_and_password_hashing.py#L61)
  **Start here: the concepts**
  Configure accepted algorithms and trusted keys on the verifier. Require a valid signature for authenticated requests and reject tokens incompatible with that policy. Use a maintained library and tests for rejected unsigned inputs.
- **Q:** Why compare signatures with `hmac.compare_digest` instead of `==`?
  **A:** `==` stops at the first differing byte, so response timing leaks how much of a forged
  signature was right. `compare_digest` takes the same time either way (Java: `MessageDigest.isEqual`).
  → [05_jwt_and_password_hashing.py:64](12_framework_internals/05_jwt_and_password_hashing.py#L64)
  **Start here: the concepts**
  A verifier comparing a secret-derived authenticator should avoid comparisons that return earlier for mismatching prefixes. Use a vetted comparison function for equal-format values, or delegate the whole verification operation to a maintained library.
- **Q:** Beyond the signature, what must you verify?
  **A:** `exp` (and `nbf`), plus `iss` and `aud`, so a valid token for another API or from another
  issuer is rejected. Check the signature first and trust nothing in the payload until it passes.
  → [05_jwt_and_password_hashing.py:67](12_framework_internals/05_jwt_and_password_hashing.py#L67)
  **Start here: the concepts**
  A correctly signed token for service A should still be rejected by service B when its audience does not match. Check time bounds, issuer and intended use before applying scopes to the requested resource.
- **Q:** HS256 or RS256 between services?
  **A:** HS256 shares one secret, so every verifier can also mint tokens. RS256/ES256 sign with a
  private key at the auth server and verify with a public key from its JWKS endpoint; prefer that
  across teams or services.
  → [05_jwt_and_password_hashing.py:111](12_framework_internals/05_jwt_and_password_hashing.py#L111)
  **Start here: the concepts**
  With a shared HMAC key, each verifier can also produce signatures. With asymmetric signing, services can verify using public keys while the issuer retains the private key. Plan key rotation and overlap for outstanding tokens.
- **Q:** How do you log a user out before a stateless JWT expires?
  **A:** You cannot without state: keep access tokens short (5-15 min), rotate server-side refresh
  tokens, and keep a deny-list of revoked `jti` values (e.g. in Redis), or use opaque tokens with
  introspection and pay a lookup per request.
  → [05_jwt_and_password_hashing.py:117](12_framework_internals/05_jwt_and_password_hashing.py#L117)
  **Start here: the concepts**
  Short-lived access tokens bound exposure, but an already issued token remains usable until expiry unless requests consult revocation or session state. Revoking a refresh token prevents new access tokens from being minted.
- **Q:** How should passwords be stored?
  **A:** A slow, salted, memory- or iteration-hard hash: argon2, bcrypt, scrypt or PBKDF2 (OWASP:
  600,000 iterations for PBKDF2-HMAC-SHA256). Never plain SHA-256: it is built to be fast, so a
  leaked table is brute-forced. Store algorithm, cost and salt with the hash.
  → [05_jwt_and_password_hashing.py:165](12_framework_internals/05_jwt_and_password_hashing.py#L165)
  **Start here: the concepts**
  Store a salted, adaptive password hash using a maintained password-hashing library. Verification uses its stored algorithm and parameters. Benchmark cost under expected login load and keep raw passwords out of logs and storage.
- **Q:** How do you raise the hashing cost later without forcing password resets?
  **A:** Keep the cost in the stored string, check it on each successful login, and re-hash with
  the new cost then (`needs_rehash`). Django and Spring's `DelegatingPasswordEncoder` work this way.
  → [05_jwt_and_password_hashing.py:177](12_framework_internals/05_jwt_and_password_hashing.py#L177)
  **Start here: the concepts**
  After a successful login, the plaintext is briefly available to the verifier. If the stored hash uses an older policy, rehash and replace it safely. Accounts that never log in need a separate migration or reset plan.
- **Q:** 401 or 403?
  **A:** 401 when the caller is not authenticated or the token is bad (send `WWW-Authenticate`);
  403 when they are authenticated but not allowed. In FastAPI that is one dependency for each.
  → [05_jwt_and_password_hashing.py:151](12_framework_internals/05_jwt_and_password_hashing.py#L151)
  **Start here: the concepts**
  A missing or invalid credential generally calls for an authentication challenge. A known user who lacks permission for an operation should be denied even though login succeeded. Test both paths independently.

**`06_orm_n_plus_one_and_isolation.py`**

- **Q:** What is the N+1 query problem?
  **A:** Loading N parents, then touching a lazy relationship on each, runs 1 + N queries (51 for 50
  authors here). Latency grows with the data, and it is invisible in the code.
  → [06_orm_n_plus_one_and_isolation.py:66](12_framework_internals/06_orm_n_plus_one_and_isolation.py#L66)
  **Start here: the concepts**
  Fetch ten orders and then access each order's lazy collection. One query for the orders plus ten collection queries is an N+1 pattern. Count emitted SQL while traversing the same fields the response serializes.
- **Q:** How do you fix N+1 in SQLAlchemy?
  **A:** `joinedload` (one JOIN), `selectinload` (one extra `IN (...)` query, no row explosion), or query
  only the aggregate or columns you need. JPA: `JOIN FETCH`, `@BatchSize`, DTO projections.
  → [06_orm_n_plus_one_and_isolation.py:70](12_framework_internals/06_orm_n_plus_one_and_isolation.py#L70)
  **Start here: the concepts**
  Use a loader suited to the relationship and result shape. A separate batched select for collections avoids joining every child into the parent result. Compare row count, SQL count and payload size on realistic data.
- **Q:** How do you catch N+1 before production?
  **A:** Count queries in tests (an event listener on the engine, or a fixture asserting a maximum), and
  set `lazy="raise"` on relationships so an accidental lazy load fails loudly.
  → [06_orm_n_plus_one_and_isolation.py:25](12_framework_internals/06_orm_n_plus_one_and_isolation.py#L25)
  **Start here: the concepts**
  Populate several parents with different numbers of children, call the endpoint and count SQL executions. Repeat with more parents. A query count growing roughly one-for-one is a stronger signal than timing a tiny fixture.
- **Q:** What is a lost update and how does optimistic locking prevent it?
  **A:** Two users read the same row and both write: one change silently disappears. Add a version
  column and update `WHERE version = <the version I read>`; zero rows changed means a conflict to
  retry. SQLAlchemy: `version_id_col`; JPA: `@Version`.
  → [06_orm_n_plus_one_and_isolation.py:129](12_framework_internals/06_orm_n_plus_one_and_isolation.py#L129)
  **Start here: the concepts**
  Two clients read version four and compute independent updates. Require version four in the update predicate and increment it on success. A zero-row update signals stale or absent data; reread before deciding to retry.
- **Q:** Optimistic or pessimistic locking?
  **A:** Optimistic when conflicts are rare (forms, carts): no blocking, retry on conflict. Pessimistic
  (`SELECT ... FOR UPDATE`) for hot rows with frequent conflicts; hold it briefly.
  → [06_orm_n_plus_one_and_isolation.py:187](12_framework_internals/06_orm_n_plus_one_and_isolation.py#L187)
  **Start here: the concepts**
  Optimistic checks work well when conflicts are rare and recomputation is cheap. A short exclusive lock can be cheaper for a heavily contended row. Measure wait time and retries while keeping remote calls outside the lock.
- **Q:** What do the isolation levels prevent?
  **A:** READ COMMITTED (Postgres default) stops dirty reads; REPEATABLE READ (MySQL default) gives one
  snapshot; SERIALIZABLE behaves as if serial and aborts conflicts you must retry. A
  read-modify-write still loses an update on MySQL REPEATABLE READ; Postgres aborts it instead.
  → [06_orm_n_plus_one_and_isolation.py:204](12_framework_internals/06_orm_n_plus_one_and_isolation.py#L204)
  **Start here: the concepts**
  Identify the anomaly your business rule cannot tolerate, then test two concurrent transactions on the actual database. Identically named isolation levels can behave differently, particularly for range reads and write skew.

### 13 — System Design & Scenario Questions

**`01_zero_downtime_change.py`**

- **Q:** How would you fix an issue in a distributed production system with zero downtime?
  **A:** Mitigate before you fix. Declare the incident, then flip the feature flag off / shift traffic /
  shed load / scale out — seconds to minutes, no deploy. Stabilise and say so in metrics; the clock stops
  there. *Then* diagnose calmly and ship the fix behind a canary.
  → [01_zero_downtime_change.py:98](13_system_design_scenarios/01_zero_downtime_change.py#L98)
  **Start here: the concepts**
  First identify the failing release, dependency or resource using traces and error rates. Shift traffic only to capacity that can serve it. Verify compatibility with old and new schemas before rolling back a deployment.
- **Q:** What is the difference between liveness and readiness?
  **A:** Liveness failing means **restart me**; readiness failing means **remove me from the load
  balancer**. Liveness must never check a dependency, or one DB blip restarts the whole fleet. No
  readiness gate is why "deploys always cause a brief error spike".
  → [01_zero_downtime_change.py:29](13_system_design_scenarios/01_zero_downtime_change.py#L29)
  **Start here: the concepts**
  A ready instance can accept new requests. A live instance can still be making progress even when a dependency is unavailable. Restarting every replica for a database outage can prolong recovery.
- **Q:** When is a rolling deploy actually zero-downtime?
  **A:** Only if you **drain** (fail readiness, let the LB deregister, wait for in-flight requests) and
  **gate** the new instance on its readiness probe. The simulation shows 0 failed requests with both, and
  ~22% without — while every pod reports "Running" in both cases.
  → [01_zero_downtime_change.py:131](13_system_design_scenarios/01_zero_downtime_change.py#L131)
  **Start here: the concepts**
  Run old and new instances together while both can read and write compatible data. Keep spare capacity for draining, handle in-flight requests and verify readiness before routing to a new instance.
- **Q:** Blue/green vs canary?
  **A:** Blue/green verifies with zero customer traffic and rolls back with an instant pointer flip, at 2x
  infrastructure. A canary bounds the blast radius with real traffic — and you must measure the canary's
  **own** error rate, because averaging it over the fleet hides a 20% failure under a 1% SLO.
  → [01_zero_downtime_change.py:174](13_system_design_scenarios/01_zero_downtime_change.py#L174) (blue/green) / [line 206](13_system_design_scenarios/01_zero_downtime_change.py#L206) (canary)
  **Start here: the concepts**
  Blue/green switches between complete environments and supports a fast traffic reversal. A canary exposes a subset first and compares outcomes. Neither reverses an incompatible database write automatically.
- **Q:** How do you change a database schema with zero downtime?
  **A:** **Expand -> migrate -> contract**, as three separate deploys: add nullable columns and
  dual-write; backfill in throttled resumable batches and switch reads; drop the old column *days* later
  (that gap is the rollback window). Plus `lock_timeout` so an `ALTER TABLE` fails fast instead of
  queueing behind a long read and blocking everything.
  → [01_zero_downtime_change.py:233](13_system_design_scenarios/01_zero_downtime_change.py#L233)
  **Start here: the concepts**
  Add compatible structures, deploy code that can operate during the transition, backfill in bounded chunks, verify and switch reads. Remove obsolete structures only after earlier code versions can no longer run.
- **Q:** What does graceful shutdown involve?
  **A:** SIGTERM -> fail readiness (and sleep a few seconds so the LB notices) -> finish in-flight work ->
  flush the producer, commit offsets, close the pool -> exit 0, all inside
  `terminationGracePeriodSeconds`. Skip it and every deploy costs 502s and **lost** unflushed events.
  → [01_zero_downtime_change.py:316](13_system_design_scenarios/01_zero_downtime_change.py#L316)
  **Start here: the concepts**
  Stop admitting jobs, define what to do with work already accepted, and finish or checkpoint it before the deadline. Verify that forced termination during a slow operation does not silently lose its durable result.

**`02_observability_pillars.py`**

- **Q:** What is the difference between monitoring and observability?
  **A:** Monitoring checks known signals against known thresholds — it answers questions you wrote in
  advance. Observability lets you answer **new** questions from the data you already emit, without
  shipping code.
  → [02_observability_pillars.py:520](13_system_design_scenarios/02_observability_pillars.py#L520)
  **Start here: the concepts**
  Monitoring checks known indicators. Observability lets you investigate an unexpected question using the available signals. For a slow checkout, relate latency to the affected route, release and dependency.
- **Q:** What are the three pillars, and why do you need all three?
  **A:** Metrics say *that* it is broken, logs say *what happened to this request*, traces say *where the
  time went*. And cardinality forces the split: a user ID cannot be a metric label, so high-cardinality
  data has to live in logs and span attributes.
  → [02_observability_pillars.py:63](13_system_design_scenarios/02_observability_pillars.py#L63)
  **Start here: the concepts**
  Metrics identify a population-level change, traces locate the slow hop, and logs describe the specific event. Connect them with timestamps and trace IDs; collecting all three without common context can leave the incident unexplained.
- **Q:** Why does latency go in a histogram and never an average?
  **A:** An average hides tail latency. A histogram can estimate percentiles and the fraction within an SLO. A bucket at the exact SLO threshold lets you count qualifying observations directly.
  → [02_observability_pillars.py:63](13_system_design_scenarios/02_observability_pillars.py#L63)
  **Start here: the concepts**
  An average can stay low while a small fraction of requests take seconds. A histogram estimates the latency distribution, including a percentile or threshold tied to an SLO. The average still helps with capacity calculations.
- **Q:** What is the cardinality rule?
  **A:** Series count is the product of all label cardinalities. `route`/`status`/`region` are fine;
  `user_id`/`order_id` create one series per value and take your monitoring system down during the
  incident you needed it for.
  → [02_observability_pillars.py:63](13_system_design_scenarios/02_observability_pillars.py#L63)
  **Start here: the concepts**
  Estimate series count by multiplying possible label values. Method, route and response class may be manageable; adding a user ID can dominate the total. Put individual identifiers in traces with appropriate access controls.
- **Q:** How does a trace survive a network hop?
  **A:** The W3C `traceparent` header on every outbound HTTP call **and in every Kafka message header**.
  Drop it on one hop and the trace splits into two unconnected halves — the usual reason a distributed
  trace looks broken.
  → [02_observability_pillars.py:174](13_system_design_scenarios/02_observability_pillars.py#L174)
  **Start here: the concepts**
  Inject trace context into the outgoing request and extract it on the receiver before starting the child span. For asynchronous work pass context with the message and decide whether a link or parent span represents the relationship.
- **Q:** Why a `ContextVar` for the correlation ID rather than a global or `threading.local`?
  **A:** A global is shared by every concurrent request; `threading.local` is wrong for asyncio because
  thousands of tasks share one thread. A `ContextVar` is isolated per task *and* per thread — and you must
  `reset(token)` in a `finally`, or the value leaks into the next request.
  → [02_observability_pillars.py:48](13_system_design_scenarios/02_observability_pillars.py#L48)
  **Start here: the concepts**
  Two coroutines can interleave on the same thread, so thread-local storage may return the other request's ID. Set a ContextVar at request entry and reset its token on exit. Explicitly propagate context across external processes.
- **Q:** Explain SLI, SLO and error budget, and how you alert on them.
  **A:** SLI = the measurement, SLO = the target, error budget = `1 - SLO` (99.9% is ~40 min per 28 days).
  Alert on multi-window **burn rate** — 14.4x over an hour pages, ~1.5x over six hours tickets — and on
  **symptoms** the customer feels, never on causes like CPU.
  → [02_observability_pillars.py:259](13_system_design_scenarios/02_observability_pillars.py#L259)
  **Start here: the concepts**
  Measure the proportion of eligible requests that meet the promise, choose a target and define its window. Divide the observed bad fraction by the allowed fraction to compute burn rate, then alert on sustained budget risk.
- **Q:** RED vs USE, and which signal predicts an outage?
  **A:** RED measures rate, errors and duration for services; USE measures utilization, saturation and errors for resources. Sustained queue growth can indicate overload before many requests fail.
  **Saturation** is the leading indicator: a pool at 100% utilization with 0 waiters is fine, with 50
  waiters you are already failing and the latency graph has not caught up.
  → [02_observability_pillars.py:477](13_system_design_scenarios/02_observability_pillars.py#L477)
  **Start here: the concepts**
  Rate, errors and duration describe service behavior. Utilization, saturation and errors describe resource pressure. A growing queue with steady throughput can warn of trouble before request errors rise, but there is no universal leading metric.

**`03_capacity_scaling_tps.py`**

- **Q:** Traffic is going from 100 TPS to 600 TPS. How do you scale?
  **A:** Measure first (per-request cost from a trace, and the **peak-to-mean ratio** — 600 average with a
  2.4x peak is really 1440). Then Little's Law for the numbers, remove work before buying capacity, scale
  what is left, protect it with backpressure, and load-test to 2x.
  → [03_capacity_scaling_tps.py:109](13_system_design_scenarios/03_capacity_scaling_tps.py#L109)
  **Start here: the concepts**
  Benchmark the actual request mix at increasing rates. Locate the saturated component before adding replicas; six times the requests may hit one database even if the API tier scales horizontally.
- **Q:** What is Little's Law and why is it the whole answer?
  **A:** Average work in flight equals arrival rate times average time in the system. At 600 requests/s and 120 ms this is 72 concurrent requests. Replica sizing also depends on service demand and headroom.
  **halving latency halves the fleet you must provision** — latency reduction and capacity are the same
  lever, and the cheap one.
  → [03_capacity_scaling_tps.py:38](13_system_design_scenarios/03_capacity_scaling_tps.py#L38)
  **Start here: the concepts**
  In a stable system, average work in flight equals arrival rate times average time in system. At 600 requests per second and 0.2 seconds per request that is about 120 concurrent requests. This estimates concurrency, not required CPU cores.
- **Q:** Why never plan past ~70% utilization?
  **A:** Allow headroom for bursts and failover. A simple single-server queue illustrates why mean latency rises near saturation. That model cannot predict a production p99 from CPU utilization alone.
  → [03_capacity_scaling_tps.py:66](13_system_design_scenarios/03_capacity_scaling_tps.py#L66)
  **Start here: the concepts**
  Headroom accommodates bursts, failover and uneven load. An illustrative 70 percent target may be inappropriate for a latency-sensitive queue or predictable batch job. Choose the utilization limit from load tests and the latency objective.
- **Q:** What caps horizontal scaling?
  **A:** Amdahl's Law. With 10% of the request behind one shared lock, 50 pods buy 8.5x, not 50x. So "what
  is the serial component?" comes before "add instances".
  → [03_capacity_scaling_tps.py:83](13_system_design_scenarios/03_capacity_scaling_tps.py#L83)
  **Start here: the concepts**
  A shared lock, hot partition or fixed-size database pool can cap total throughput. Add one API replica in the load test and inspect which downstream queue grows before assuming linear scaling.
- **Q:** What do you do before buying capacity?
  **A:** Remove work, in payoff order: fix the N+1, cache the hot reads, move anything the user does not
  wait for onto a queue, batch the writes. On a typical profile that is 282ms -> 120ms for zero extra
  infrastructure — and it makes the product faster, not just survivable.
  → [03_capacity_scaling_tps.py:133](13_system_design_scenarios/03_capacity_scaling_tps.py#L133)
  **Start here: the concepts**
  Profile slow paths, remove unnecessary calls and address expensive queries. Validate with the same workload and tail-latency target. A cache can improve repeated reads while making cold-start load worse.
- **Q:** How do you size a connection pool, and what is the classic outage?
  **A:** Little's Law again: 600 TPS x 8ms of DB time = ~5 concurrent queries -> a pool of 7-12 per pod.
  Then multiply by **max** pod count and compare with `max_connections` — autoscaling the app tier into
  the database's connection limit is a real and common outage.
  → [03_capacity_scaling_tps.py:180](13_system_design_scenarios/03_capacity_scaling_tps.py#L180)
  **Start here: the concepts**
  Count connections across every process and replica, including rollout overlap and background workers. More connections can increase database contention. Compare pool acquisition delay with database execution time to find the actual bottleneck.
- **Q:** Why does a bounded queue beat an unbounded one under overload?
  **A:** With shedding, throughput stays at capacity and p99 stays ~110ms whatever you offer. Unbounded,
  110% load gives a 2.6s p99 and a queue of 1800 — you did the work for requests whose clients had already
  timed out. A fast 429 for 20% beats a slow failure for 100%.
  → [03_capacity_scaling_tps.py:215](13_system_design_scenarios/03_capacity_scaling_tps.py#L215)
  **Start here: the concepts**
  An unbounded backlog can turn temporary overload into large memory use and requests that expire before processing. Bound queue size and choose a visible rejection or deferral policy. Track oldest-item age as well as depth.
- **Q:** What do you autoscale on?
  **A:** Scale on demand that extra workers can actually relieve, such as CPU for computation or backlog per worker for queues. Check how quickly capacity arrives and what the downstream can sustain.
  → [03_capacity_scaling_tps.py:52](13_system_design_scenarios/03_capacity_scaling_tps.py#L52)
  **Start here: the concepts**
  Choose a signal that reflects unmet demand and that more replicas can actually reduce. CPU can suit computation; outstanding work per worker may suit queues. Test scale-up lag and the downstream capacity limit.

**`04_ai_leverage_and_impact.py`**

- **Q:** You have an AI licence. How would you use it to improve and manage a project?
  **A:** Start from where the team loses hours (PR cycle time, escaped defects, MTTR), score candidates on
  **value x feasibility discounted by blast radius**, pilot ONE for a sprint with the baseline measured
  first, and keep it only if the number moved.
  → [04_ai_leverage_and_impact.py:31](13_system_design_scenarios/04_ai_leverage_and_impact.py#L31)
  **Start here: the concepts**
  Treat AI assistance as an engineering experiment. Pick a repeatable task, define a baseline and require human review before deployment. Measure rework and escaped defects alongside completion time.
- **Q:** Which use cases do you start with, and which do you explicitly not?
  **A:** Internal and advisory first — a PR first-pass reviewer, test generation for the untested modules
  that cause the most incidents, an incident-triage copilot that cites its evidence. **Not** a
  customer-facing chatbot: highest value, worst risk, because a confidently wrong answer reaches a
  customer unreviewed.
  → [04_ai_leverage_and_impact.py:68](13_system_design_scenarios/04_ai_leverage_and_impact.py#L68)
  **Start here: the concepts**
  Start with a small, reversible task such as explaining an existing module or proposing additional test cases. Avoid handing an assistant deployment authority or private inputs without an established permission boundary.
- **Q:** What are the guardrails?
  **A:** Five categories: data boundary (tested PII redaction, a no-training contract, and check whether
  source code may leave at all), human in the loop (advisory, not authoritative), **verifiability** (an
  offline eval suite gating prompt changes in CI — a prompt is code), cost/latency (cache, smallest model
  that passes, timeout + fallback), and operations (kill switch, versioned prompts, traced calls).
  → [04_ai_leverage_and_impact.py:147](13_system_design_scenarios/04_ai_leverage_and_impact.py#L147)
  **Start here: the concepts**
  Classify input data before sending it to a model. Limit tool permissions, keep secrets out of requests, review outputs, and record cost and errors. Test what happens when the provider is unavailable or its suggestion is wrong.
- **Q:** How do you prove the pilot worked?
  **A:** Before/after with the measurement method and window, **including the cost row**. And if you did
  not measure a baseline, say so — that answer scores higher than an invented 40%.
  → [04_ai_leverage_and_impact.py:183](13_system_design_scenarios/04_ai_leverage_and_impact.py#L183)
  **Start here: the concepts**
  Compare similar work with and without the assistant. Use a defined acceptance rubric, track time through review and include failed attempts. A faster first draft can still cost more total engineering time.
- **Q:** What functionality have you built that significantly improved the customer experience?
  **A:** STAR, and the **Result is the only part being graded**: a number, the measurement window, and how
  you measured it ("p95 4.2s -> 0.9s, abandonment 23% -> 14% over 30 days against a control cohort"). Use
  "I" for what you decided, name a decision you deliberately did **not** make, and name what got worse.
  → [04_ai_leverage_and_impact.py:220](13_system_design_scenarios/04_ai_leverage_and_impact.py#L220)
  **Start here: the concepts**
  Select a change you actually owned. Describe the customer symptom, your decision and how the user experience changed. If you lack a before-and-after measurement, use a verifiable observation and state what remains uncertain.
- **Q:** Which metrics make such a story land?
  **A:** Latency of the flow the customer waits on, reliability, funnel abandonment (closest to money),
  support tickets on that complaint, and time-to-value. Two or three, each with how it was measured.
  → [04_ai_leverage_and_impact.py:183](13_system_design_scenarios/04_ai_leverage_and_impact.py#L183)
  **Start here: the concepts**
  Choose a metric close to the user's task, such as successful bookings per attempt. Explain the denominator, measurement window and other changes during rollout. Avoid attributing an unrelated traffic increase to your feature.

---

**`05_nosql_modeling_and_quorum.py`**

- **Q:** Why is a document-store query slow, and what does an index change?
  **A:** Without an index the store scans every document (100,000 examined here); with one it reads only
  the matches (20). Index the queries you run; put the selective field first in a compound index.
  → [05_nosql_modeling_and_quorum.py:38](13_system_design_scenarios/05_nosql_modeling_and_quorum.py#L38)
  **Start here: the concepts**
  A query without a suitable index may inspect many documents to return a handful. Compare examined documents with returned documents in the plan. An index improves selective reads at the cost of storage and write work.
- **Q:** Embed or reference in a document model?
  **A:** Embed bounded children always read with the parent (an order's lines); reference shared or
  unbounded data (the customer). Model for how the data is read.
  → [05_nosql_modeling_and_quorum.py:122](13_system_design_scenarios/05_nosql_modeling_and_quorum.py#L122)
  **Start here: the concepts**
  Embed data read together when size and update frequency are bounded. Reference a shared entity if frequent updates would need rewriting many parent documents. Check growth and consistency requirements before choosing.
- **Q:** How does Cassandra decide which nodes store a row?
  **A:** The partition key is hashed onto a consistent-hash ring; the next RF distinct nodes own it.
  Virtual nodes spread the load, and adding a node moves only nearby keys.
  → [05_nosql_modeling_and_quorum.py:68](13_system_design_scenarios/05_nosql_modeling_and_quorum.py#L68)
  **Start here: the concepts**
  The partition key maps to a token and the replication strategy places replicas for that token range. Rows sharing a partition key are colocated, so a single popular key can overload a small subset of nodes.
- **Q:** What does R + W > N mean?
  **A:** For the same key and replica set, read and write quorums satisfying R + W > N intersect. Freshness also depends on reconciliation and concurrency semantics; intersection alone gives no general transaction isolation.
  → [05_nosql_modeling_and_quorum.py:143](13_system_design_scenarios/05_nosql_modeling_and_quorum.py#L143)
  **Start here: the concepts**
  If reads and writes use overlapping replica sets for the same key, at least one responding replica can carry the acknowledged write. Quorum intersection alone does not serialize concurrent writers or provide multi-row transactions.
- **Q:** What is read repair?
  **A:** A read that sees replicas disagree returns the newest value (by timestamp) and writes it back
  to the stale replicas, so inconsistency heals as data is read.
  → [05_nosql_modeling_and_quorum.py:95](13_system_design_scenarios/05_nosql_modeling_and_quorum.py#L95)
  **Start here: the concepts**
  When replicas return different versions, reconciliation can repair stale data according to the database's consistency rules and repair configuration. Pair this with periodic repair; infrequently read partitions cannot rely on read traffic alone.
- **Q:** What are the Cassandra modelling anti-patterns?
  **A:** Designing for joins instead of one table per query, hot partitions, unbounded partitions, ALLOW
  FILTERING scans, and mass deletes that leave tombstones.
  → [05_nosql_modeling_and_quorum.py:177](13_system_design_scenarios/05_nosql_modeling_and_quorum.py#L177)
  **Start here: the concepts**
  Design partitions around the queries and bound their size. A timestamp-only hot partition or a query requiring broad filtering can overload the cluster. Test with a popular tenant as well as the average tenant.

### 14 — Airflow & Orchestration

**`01_dag_anatomy_and_operators.py`**

- **Q:** Walk me through a DAG file -- which `DAG(...)` keywords matter?
  **A:** `dag_id` (the primary key -- renaming it orphans all history), `schedule`, a FIXED
  `start_date`, `catchup` (explicitly!), `default_args` (retries/owner/callbacks, written once),
  `max_active_runs`, `max_active_tasks`, `dagrun_timeout`, `tags`, `params`, `doc_md`. Resolution
  order: explicit task kwarg > `default_args` > the hard default.
  → [01_dag_anatomy_and_operators.py:32](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L32)
  **Start here: the concepts**
  At parse time a DAG file declares a workflow and its scheduling policy. Decide which interval it processes, how far back to create runs, and how many may overlap. Test the timetable and time zone around a calendar boundary.
- **Q:** Operator vs Task vs Task Instance?
  **A:** The operator is the CLASS, the task is a node in the DAG, the task instance is a
  `(task, dag_run)` pair -- the only one of the three with a state, a try_number and logs. You clear
  a task INSTANCE to re-run it.
  → [01_dag_anatomy_and_operators.py:69](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L69)
  **Start here: the concepts**
  An operator describes a kind of work. A task is its configured node in a DAG. A task instance ties that node to one run and, for mapped tasks, one map index. Investigate the failing instance before changing every run.
- **Q:** Which operators have you used?
  **A:** Answer by FAMILY: action (`PythonOperator`, `BashOperator`, `SQLExecuteQueryOperator`,
  `KubernetesPodOperator`), transfer (`S3ToRedshiftOperator`), sensor (`S3KeySensor`,
  `ExternalTaskSensor`), plus control flow (`EmptyOperator`, `BranchPythonOperator`,
  `ShortCircuitOperator`, `TriggerDagRunOperator`). HOOKS are not operators -- they wrap connections.
  → [01_dag_anatomy_and_operators.py:90](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L90)
  **Start here: the concepts**
  Select an operator by the work it delegates. A SQL task executes against its connection; a sensor waits for a condition. In an interview name one you actually used and how an operator or connection failure appeared.
- **Q:** How do you express dependencies?
  **A:** `a >> b`; `a >> [b, c] >> d` for fan-out-then-in (it works via `__rrshift__`);
  `chain(a, [b, c], [d, e], f)` which is PAIRWISE for equal-length lists; `cross_downstream` for a
  full mesh.
  → [01_dag_anatomy_and_operators.py:212](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L212)
  **Start here: the concepts**
  Declare dependencies when constructing the DAG. Linking extract to transform orders execution; it does not pass a dataset between them. Give the downstream task a durable location or a small explicit result.
- **Q:** What happens if your DAG has a cycle?
  **A:** Airflow raises when the FILE IS PARSED, so the DAG never appears in the UI -- a deploy-time
  error, not a runtime one. (The topological sort is what detects it.)
  → [01_dag_anatomy_and_operators.py:237](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L237)
  **Start here: the concepts**
  A cycle leaves tasks waiting on their own future completion. Validate DAG import and cycle checks in CI. Repeated business processing belongs in bounded task logic or separate scheduled runs.
- **Q:** Why is your Airflow slow?
  **A:** Expensive TOP-LEVEL code. The scheduler re-parses every DAG file every ~30s
  (`min_file_process_interval`), so a module-level query, API call or `Variable.get()` runs forever
  on the scheduler. Move it inside a task; use dynamic mapping for a variable task count.
  → [01_dag_anatomy_and_operators.py:299](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L299)
  **Start here: the concepts**
  Separate scheduler delay, queue delay and task execution time. A task that starts late needs a different fix from one that starts promptly and spends an hour querying a warehouse.

**`02_scheduling_backfill_and_data_intervals.py`**

- **Q:** A DAG is `@daily` with `start_date=1 Jan`. When is the first run, and what is its
  `logical_date`?
  **A:** Under a daily data-interval timetable starting January 1 at midnight, the first full interval ends January 2. It can be scheduled after it closes. Check the timetable, catchup policy and time zone.
  → [02_scheduling_backfill_and_data_intervals.py:33](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L33)
  **Start here: the concepts**
  With a daily data-interval timetable starting at midnight on January 1, the first interval ends on January 2. Its run can be scheduled after that boundary. Catchup, timezone and the timetable influence which run is actually created.
- **Q:** `execution_date` vs `logical_date` vs `data_interval_start`?
  **A:** `execution_date` is the old, misleading name (it is not when the task ran); renamed
  `logical_date` in 2.2 and REMOVED in Airflow 3. In queries use `data_interval_start`/`_end` --
  they are unambiguous.
  → [02_scheduling_backfill_and_data_intervals.py:33](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L33)
  **Start here: the concepts**
  Use the interval boundaries when selecting a partition of business data. A logical date identifies the run in context and may differ from wall-clock start. Manual and event-triggered schedules require examining their actual interval semantics.
- **Q:** You deployed and 500 runs started. What happened?
  **A:** `catchup=True` with a `start_date` in the past -- Airflow created a run for every missed
  interval. `start_date` a year ago + `@hourly` = 8,760 runs queued at once. Set `catchup`
  explicitly, and cap a deliberate backfill with `max_active_runs` + a pool.
  → [02_scheduling_backfill_and_data_intervals.py:75](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L75)
  **Start here: the concepts**
  A historical start plus catchup can create missing scheduled intervals. Inspect the timetable and run history before clearing tasks or changing dates. Bound concurrency so a legitimate backfill cannot swamp current work.
- **Q:** Why has my DAG never run?
  **A:** Usually `start_date=datetime.now()`: the file is re-parsed every ~30s so the first interval
  never completes. (Or it is paused, or `schedule=None`.) Hardcode a fixed date.
  → [02_scheduling_backfill_and_data_intervals.py:116](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L116)
  **Start here: the concepts**
  Check import errors, whether the DAG is paused, the next eligible interval, and scheduler health. For a daily data interval whose end is still in the future, no scheduled run may be due yet.
- **Q:** What can you pass to `schedule=`?
  **A:** A cron string, a preset (`@daily`), a `timedelta` (relative, not clock-pinned), `None`
  (manual/triggered only), `"@continuous"`, a custom Timetable, or a list of Assets/Datasets for
  data-aware scheduling. Everything is UTC internally.
  → [02_scheduling_backfill_and_data_intervals.py:137](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L137)
  **Start here: the concepts**
  A cron expression describes calendar boundaries, while a time delta describes elapsed duration. A custom timetable can encode a business calendar. Verify the first few intervals, especially around time-zone transitions.
- **Q:** Why is `datetime.now()` inside a task a correctness bug?
  **A:** It breaks idempotency: a backfill then writes TODAY's data for every historical date,
  silently. Scope the read to the interval (`data_interval_start/_end`) and make the write
  delete-then-insert / upsert / partition-overwrite so a retry cannot double the data.
  → [02_scheduling_backfill_and_data_intervals.py:171](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L171)
  **Start here: the concepts**
  A replay using today's date can overwrite the wrong partition. Derive the data selection from the requested interval. Wall-clock time is still appropriate for measuring execution duration or recording when an attempt ran.
- **Q:** What are the four concurrency knobs?
  **A:** Check DAG active-run limits, DAG and task concurrency limits, shared pools, and executor capacity. Use a common pool for work from multiple DAGs that competes for the same scarce resource.
  → [02_scheduling_backfill_and_data_intervals.py:224](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L224)
  **Start here: the concepts**
  A run may be blocked by a DAG's active-run limit, a task concurrency limit, a pool, or available executor capacity. Inspect the task state and free slots at each boundary before increasing worker count.
- **Q:** What does `depends_on_past` do, and what does it cost?
  **A:** The task waits for ITS OWN previous run to have succeeded -- correct for a cumulative load,
  but it SERIALISES the DAG, so a catchup becomes sequential and one failed historical run blocks
  every later one.
  → [02_scheduling_backfill_and_data_intervals.py:246](14_airflow_orchestration/02_scheduling_backfill_and_data_intervals.py#L246)
  **Start here: the concepts**
  A task with depends_on_past waits for the corresponding prior instance to meet its success conditions. That can enforce ordered updates, but one unresolved daily failure can hold up subsequent intervals.

**`03_taskflow_xcom_and_dynamic_mapping.py`**

- **Q:** How do tasks share data, and what should you NOT put in an XCom?
  **A:** An XCom is a ROW IN THE METADATA DATABASE keyed by
  (dag_id, run_id, task_id, map_index, key); a task's return value is pushed automatically. So pass
  small scalars -- a row count, an S3 KEY -- and never a DataFrame. Write the data to S3 and pass the
  key; a custom XCom backend automates that.
  → [03_taskflow_xcom_and_dynamic_mapping.py:72](14_airflow_orchestration/03_taskflow_xcom_and_dynamic_mapping.py#L72)
  **Start here: the concepts**
  Put large artifacts in object storage or a table and pass an immutable reference, partition or checksum. A retry should resolve the same data. Serializing entire dataframes into the workflow metadata store burdens scheduling and recovery.
- **Q:** Classic operators vs the TaskFlow API?
  **A:** Classic declares the data flow AND the dependency graph separately (`>>` plus
  `xcom_pull`), so they can drift. TaskFlow's `@task` makes ordinary function calls declare both:
  `load(transform(extract()))` creates three tasks and two edges. Use TaskFlow for Python-native
  ETL, classic for provider operators, and mix them -- which is the normal reality.
  → [03_taskflow_xcom_and_dynamic_mapping.py:102](14_airflow_orchestration/03_taskflow_xcom_and_dynamic_mapping.py#L102)
  **Start here: the concepts**
  A classical operator declares work via its parameters. A TaskFlow function can use its return value as an XCom dependency. In both styles, calling code while parsing the DAG is distinct from running business logic inside a task.
- **Q:** TaskGroup vs SubDAG?
  **A:** A TaskGroup is purely visual grouping -- no extra scheduling, ids become `group.task`.
  `SubDagOperator` is GONE (removed in Airflow 3): it was a real DAG with its own scheduler record,
  ran sequentially by default, and deadlocked pools.
  → [03_taskflow_xcom_and_dynamic_mapping.py:142](14_airflow_orchestration/03_taskflow_xcom_and_dynamic_mapping.py#L142)
  **Start here: the concepts**
  A TaskGroup organizes tasks inside one DAG; its members still use the DAG scheduler. Historical SubDAGs introduced a separate scheduling boundary. For new DAGs use task grouping or a separate workflow when independent execution is required.
- **Q:** You don't know how many files will arrive. How many tasks?
  **A:** Dynamic task mapping (2.3+): `process.expand(name=list_files())` creates one task INSTANCE
  per element at RUN time, each with its own log, retry and state. `.partial()` pins constant args.
  The wrong answer is a parse-time `for` loop over a query -- that runs on the scheduler every 30s
  and makes the DAG's history unreadable.
  → [03_taskflow_xcom_and_dynamic_mapping.py:173](14_airflow_orchestration/03_taskflow_xcom_and_dynamic_mapping.py#L173)
  **Start here: the concepts**
  Have a discovery task produce a bounded list of file references, then map the processing task over that list at runtime. Consider batching small files so the overhead of thousands of task instances does not dominate processing.
- **Q:** What exactly gets Jinja-templated?
  **A:** Only the fields an operator lists in `template_fields`. `BashOperator.bash_command` is
  templated; a `PythonOperator`'s callable BODY never is -- take the value from the context instead.
  Know `{{ ds }}`, `{{ data_interval_start }}`, `{{ params.x }}`, `{{ var.value.x }}`,
  `{{ conn.x.host }}`, `{{ macros.ds_add(ds, -7) }}`.
  → [03_taskflow_xcom_and_dynamic_mapping.py:235](14_airflow_orchestration/03_taskflow_xcom_and_dynamic_mapping.py#L235)
  **Start here: the concepts**
  Rendering applies to fields declared templatable by the operator. Inspect the rendered task for a specific run to verify the actual SQL or path. A templated string in an ordinary Python variable may remain literal.
- **Q:** params vs Variables vs Connections vs conf?
  **A:** `params` are declared on the DAG and overridable per run; `dag_run.conf` is what you passed
  when triggering; Variables are a cross-DAG key/value store (read them via `{{ var.value.x }}` at
  run time, never `Variable.get()` at parse time); Connections are credentials behind a `conn_id`,
  ideally backed by a secrets manager.
  → [03_taskflow_xcom_and_dynamic_mapping.py:278](14_airflow_orchestration/03_taskflow_xcom_and_dynamic_mapping.py#L278)
  **Start here: the concepts**
  Use params for run inputs, connections for remote-service access and a secret backend for sensitive credentials. Establish which values a caller may override and validate those before constructing a query or choosing an output path.

**`04_failures_retries_and_trigger_rules.py`**

- **Q:** What do retries fix, and what do they not?
  **A:** They fix TRANSIENT failures (a blip, a failover, a 503, a reclaimed spot instance). They do
  not fix bad data (set `retries=0` on validation -- retrying just delays the alert), a bug, or a
  non-idempotent task, where retries make it worse. `execution_timeout` is what turns "hung" into
  "failed" so the retry can happen at all.
  → [04_failures_retries_and_trigger_rules.py:29](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L29)
  **Start here: the concepts**
  Retries help if a temporary failure clears. Retrying malformed input usually repeats the same error. Use deterministic output keys or transactions so a crash after writing but before task success cannot double-apply the work.
- **Q:** Explain trigger rules.
  **A:** They decide when a task may run given its upstream states. Default `all_success` -- note a
  SKIP cascades too. The four that matter: `all_success`, `all_done` (cleanup), `one_failed`
  (alerting), `none_failed_min_one_success` (the join after a branch). The file prints the full
  matrix.
  → [04_failures_retries_and_trigger_rules.py:80](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L80)
  **Start here: the concepts**
  A downstream task examines the states of its upstream tasks according to its trigger rule. After branching, the default all-success rule can skip a join even when the intended branch completed normally.
- **Q:** Why did the task after my branch get skipped?
  **A:** A branch skips everything downstream that is NOT reachable from the chosen branch
  (`skip_all_except`), and with the default `all_success` that skip CASCADES into the join. Give the
  join `trigger_rule="none_failed_min_one_success"`: tolerate the skip, still refuse on a failure.
  → [01_dag_anatomy_and_operators.py:175](14_airflow_orchestration/01_dag_anatomy_and_operators.py#L175)
  **Start here: the concepts**
  Inspect the upstream task states: one skipped branch can prevent an all-success join. For a join that tolerates skipped branches, choose a rule requiring at least one success and rejecting failure. Test both branches and a real failure.
- **Q:** How do you alert, and how does an SLA actually behave?
  **A:** Use callbacks or a notifier for task failures. Use the deployed release's lateness mechanism for missed deadlines and execution timeouts for runtime limits. Legacy task SLAs and newer deadline alerts have different semantics.
  → [04_failures_retries_and_trigger_rules.py:159](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L159)
  **Start here: the concepts**
  Distinguish task failure notifications from late-work alerts. A legacy Airflow 2 SLA miss alerts on lateness and does not kill the task. In Airflow 3 check the installed release's deadline-alert support and use execution timeouts for runtime limits.
- **Q:** A sensor is blocking all your workers. Why?
  **A:** `mode="poke"` (the default) holds a worker slot for the ENTIRE wait. Use `mode="reschedule"`
  (releases the slot between pokes) or `deferrable=True` (the triggerer; no slot at all), and ALWAYS
  set `timeout`. `soft_fail=True` makes a timeout a skip rather than a page. If the thing you await
  is another DAG, use Assets instead of polling.
  → [04_failures_retries_and_trigger_rules.py:208](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L208)
  **Start here: the concepts**
  A polling sensor can hold a worker while waiting. Reschedule mode releases it between checks; supported deferrable sensors yield to a triggerer for the wait. Verify the triggerer exists and the timeout matches the business deadline.
- **Q:** How do you stop Airflow overwhelming a shared database?
  **A:** A POOL, because every other concurrency control is scoped to one DAG -- twelve DAGs each
  limited to 4 tasks still open 48 connections. Size the pool from the resource's connection budget.
  Beware the pool deadlock: `poke`-mode sensors holding slots while waiting for something that needs
  a slot in the same pool.
  → [04_failures_retries_and_trigger_rules.py:269](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L269)
  **Start here: the concepts**
  Place tasks competing for the same database in a shared Airflow pool and limit expensive operations at the database too. Separate queues alone do not cap concurrent requests from multiple DAGs.
- **Q:** How do you test a DAG?
  **A:** A `DagBag` import test in CI (catches syntax errors and cycles), structural assertions on
  the graph, unit tests of the CALLABLE as a plain function (if the logic only runs inside an
  operator, that is a design problem), and `airflow tasks test dag task date` / `dag.test()` locally.
  → [04_failures_retries_and_trigger_rules.py:296](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L296)
  **Start here: the concepts**
  First load the DAG and assert the expected tasks and dependencies. Unit-test the transform as an ordinary function. Use an isolated run with a known interval to verify templating, connections and durable output together.
- **Q:** A task failed at 3am. Walk me through it.
  **A:** UI grid (which instance, which run) → its log for the right ATTEMPT → the RENDERED
  TEMPLATE view (nine times out of ten the template resolved to something empty) → one run or all
  runs, i.e. data vs code → fix, then CLEAR the task instance to re-run -- which is only safe
  because the task is idempotent.
  → [04_failures_retries_and_trigger_rules.py:296](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L296)
  **Start here: the concepts**
  Find the exact run, task instance, attempt and input interval. Read the first causal error, then inspect upstream output and whether this attempt already wrote anything. Replay only after establishing how duplicate side effects will be prevented.

---

## Part 2 — Reference Topics (no runnable example in this repo)

These are covered in the source interview-prep material but have no corresponding hands-on
folder — either the tooling doesn't fit a lightweight local demo (Camel, Couchbase, Airflow,
Terraform/Databricks) or they're more about judgment/process than code (migration approach, team
leadership).

### Apache Camel

- **Q:** What is Apache Camel and what problem does it solve?
  **A:** An integration framework implementing Enterprise Integration Patterns (EIPs) — a routing
  and mediation engine connecting heterogeneous systems (REST, Kafka, FTP, DB, S3) through a
  consistent DSL, instead of bespoke glue code per system pair.
  **Start here: the concepts**
  A Camel route connects endpoints and applies processing steps such as validation and routing. For a file-to-queue bridge, the key decisions are how records are transformed, acknowledged and retried when the destination fails.
- **Q:** What are the core Camel concepts?
  **A:** Route (message flow definition, `from(...).to(...)`), Exchange (the message container),
  Processor (a transform step), Component (a connector like `kafka`/`http`/`jdbc`), Endpoint (a
  specific address on a component).
  **Start here: the concepts**
  An endpoint is the source or destination, an exchange carries the message and metadata, and a processor operates on that exchange. Trace one order from its inbound endpoint through the route to the outbound endpoint.
- **Q:** Which Enterprise Integration Patterns does Camel implement out of the box?
  **A:** Splitter (one message → many), Aggregator (many → one), Content-Based Router,
  Dead Letter Channel, Idempotent Consumer, Filter, Enrich.
  **Start here: the concepts**
  A content-based router chooses a destination from the message; a splitter breaks a batch into items; an aggregator gathers results. Define correlation keys and completion criteria so unrelated items cannot be combined.
- **Q:** Where does Camel fit relative to Kafka?
  **A:** Kafka is an event streaming platform (durable pub/sub); Camel is an integration
  framework (routing/transformation/protocol bridging). They complement each other — a Camel
  route often consumes from Kafka, transforms, and produces to another system.
  **Start here: the concepts**
  Kafka retains ordered partition logs for independent consumers. Camel can connect a file, API or queue to a Kafka topic and transform the records. Inspect acknowledgment boundaries on both sides of the integration.

### Couchbase — modelling, indexes and quorum NOW COVERED HANDS-ON by `13_system_design_scenarios/05_nosql_modeling_and_quorum.py`

- **Q:** What is Couchbase, and when would you reach for it over Redis or a relational DB?
  **A:** A distributed multi-model NoSQL database combining key-value storage with a JSON
  document store, full SQL++ (N1QL), and full-text search. Choose it over Redis when you need
  JSON documents + SQL-like queries at scale, not just a pure cache; choose a relational DB when
  you need complex joins/ACID/reporting.
  **Start here: the concepts**
  For a session fetched by ID, a document key gives a direct access path. A relational database may suit cross-entity constraints; a cache can suit disposable accelerated reads. Choose based on durability, queries and access patterns.
- **Q:** What does a basic CRUD flow look like?
  **A:** `collection.insert/get/upsert/remove(doc_id, ...)`, plus `mutate_in()` for an efficient
  partial (sub-document) update instead of rewriting the whole document.
  **Start here: the concepts**
  Choose a stable document key and distinguish insert, replace and upsert. Two editors replacing the same document can overwrite each other; use the returned CAS value to detect a concurrent change and reread before retrying.
- **Q:** How do you run a SQL-like query against JSON documents?
  **A:** N1QL — `SELECT ... FROM bucket WHERE ... GROUP BY ...`, executed via
  `cluster.query(...)`.
  **Start here: the concepts**
  Query a named collection with parameterized predicates and inspect the index plan. A primary-key lookup is usually simpler when you already have the document key. Account for index visibility when a query immediately follows a write.
- **Q:** Why is Couchbase a good fit for session storage specifically?
  **A:** Native per-document TTL/expiry (`InsertOptions(expiry=timedelta(minutes=30))`) plus
  sub-millisecond key-value reads.
  **Start here: the concepts**
  A session document naturally groups a user's short-lived state and can expire under a TTL. Verify renewal and logout behavior explicitly, including whether writes preserve or reset expiry and what happens during failover.

### Airflow DAGs & Tasks — NOW COVERED HANDS-ON by `14_airflow_orchestration/`

*(These four were the original crib-sheet entries. The full treatment -- DAG keywords, operators,*
*data intervals, catchup, trigger rules, XCom, dynamic mapping, sensors, pools -- is now runnable in*
*[`14_airflow_orchestration/`](14_airflow_orchestration/) with*
*[deep dive 34](deep_dive/34_airflow_orchestration.md). They are kept here as the short version.)*

- **Q:** What is a DAG, and what does Airflow actually manage for you?
  **A:** A Directed Acyclic Graph of tasks and dependencies; Airflow schedules runs, tracks state,
  handles retries, and provides a UI for monitoring — it does not execute your business logic
  itself, just orchestrates when/in-what-order it runs.
  **Start here: the concepts**
  A workflow graph describes dependencies, while the scheduler creates runs and schedules eligible task instances. Business data stays in its own storage. The orchestrator tracks execution state and retry history.
- **Q:** Classic DAG definition (operators) vs. the TaskFlow API — what's the actual difference?
  **A:** Classic style wires `PythonOperator` tasks together with `>>` and passes data via
  explicit `xcom_pull`/`xcom_push`; the TaskFlow API (`@task` decorators) lets plain Python
  function calls define both the logic AND the dependency graph, with XComs handled
  automatically.
  **Start here: the concepts**
  Compare a two-step export in both styles. TaskFlow can infer a dependency when one task consumes another's output handle. A conventional operator expresses equivalent dependencies with explicit links and templated arguments.
- **Q:** What are XComs for, and what should you NOT put in one?
  **A:** Passing small values between tasks via Airflow's metadata DB — never large datasets;
  write large data to S3 and pass just the S3 key through XCom instead.
  **Start here: the concepts**
  Passing a small URI plus a checksum lets a downstream task fetch a large artifact without burdening orchestration storage. Choose immutable names so retrying yesterday's run does not read today's file.
- **Q:** How do S3 sensors avoid wasting a worker slot while waiting?
  **A:** `S3KeySensor(mode="reschedule")` frees the worker slot between checks instead of
  blocking it for the entire wait. Better still, `deferrable=True` hands the wait to the
  triggerer and holds no worker slot at all. Always set `timeout` as well.
  → [04_failures_retries_and_trigger_rules.py:208](14_airflow_orchestration/04_failures_retries_and_trigger_rules.py#L208)
  **Start here: the concepts**
  A deferrable S3 sensor delegates waiting to the triggerer when the provider supports it. Otherwise a rescheduling sensor can release its worker between polls. Check event arrival latency, polling costs and timeout handling.

### AWS Lambda & Orchestration (Airflow integration)

*(Note: streaming a large file inside a single Lambda invocation IS covered hands-on — see*
*[09 — AWS Lambda & Streaming Large Files](#09--aws-lambda--streaming-large-files)*
*above. This section is specifically about Lambda↔Airflow orchestration, which isn't.)*

- **Q:** What are the two patterns for combining Airflow and Lambda?
  **A:** (a) Airflow triggers Lambda via `LambdaInvokeFunctionOperator` — Airflow owns the
  schedule/dependencies, Lambda executes a lightweight task. (b) Lambda triggers an Airflow DAG
  run via the Airflow REST API (e.g. an S3 event fires a Lambda that POSTs to MWAA's `/aws_mwaa/cli`
  endpoint) — useful for event-driven pipelines Airflow itself isn't watching for.
  **Start here: the concepts**
  One pattern invokes Lambda from a scheduled task; another starts a workflow from an event handler. Trace which component owns retries and timeouts in each case so the same event cannot launch duplicate business processing.
- **Q:** What's the Lambda handler best-practice checklist?
  **A:** Initialize clients (boto3, DB connections) at module scope, not inside the handler;
  log the `context.aws_request_id` for traceability; re-raise on failure so Lambda's retry/DLQ
  mechanism engages instead of swallowing the error.
  **Start here: the concepts**
  Create reusable clients outside the handler and keep per-event data inside it. Validate the event and make durable changes replay-safe. Test a duplicate event and an exception after the durable write, then inspect the event-source retry policy.

### Java/Scala → Python Migration

*(The language-level comparison is covered hands-on in*
*[`01_python_core/11_java_to_python_bridge.py`](01_python_core/11_java_to_python_bridge.py) (the traps) and*
*[`01_python_core/17_java_to_python_advanced.py`](01_python_core/17_java_to_python_advanced.py)*
*(`final`, `sealed`, `main`, Streams, virtual threads, generics, enums), with*
*[deep dive 21](deep_dive/21_java_to_python_bridge.md). The entries below are about MIGRATING A SERVICE.)*

- **Q:** What's the recommended phased approach to migrating a Java/Scala application to Python?
  **A:** (1) Discovery — inventory modules/dependencies/SLAs, classify each as easy-to-port pure
  logic vs. framework-heavy vs. Spark/Scala vs. C-extension-dependent. (2) Architecture mapping —
  pick Python equivalents per component. (3) Incremental migration via the Strangler Fig pattern
  — replace one service/module at a time behind the same API contract, running both versions in
  parallel behind a proxy and shifting traffic gradually. Never a big-bang rewrite. (4) Watch-outs
  — add mypy since Python loses compile-time type checking; redesign the concurrency model since
  Java threads map 1:1 to OS threads while Python needs asyncio/multiprocessing; benchmark before
  and after each migrated component.
  **Start here: the concepts**
  Start with representative inputs and record the legacy output contract. Port one bounded component, compare both implementations on the same data, then shift traffic with a rollback path. Include timestamps, decimals and nulls in parity tests.
- **Q:** What are the typical component-by-component replacements?
  **A:** Spring Boot REST → FastAPI; Hibernate → SQLAlchemy (async); Spring Security JWT →
  `python-jose` + FastAPI dependencies; Spring Kafka → `confluent-kafka-python`; Scala Spark jobs
  → PySpark (often a near 1:1 translation); JUnit/Mockito → pytest + `unittest.mock`; Maven/Gradle
  → `pip` + `pyproject.toml` (Poetry).
  **Start here: the concepts**
  Map requirements before swapping libraries: streaming a file, committing a Kafka offset, and validating an HTTP request each have observable contracts. Build one parity fixture per contract and measure latency and memory after the port.

### Terraform & Databricks

- **Q:** What does Terraform actually manage, and what are the non-negotiable state-management practices?
  **A:** Use declarative configuration and tracked state to plan and apply infrastructure changes. Protect shared state, enable locking, and control permissions. The S3 backend supports native lockfiles. [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
  **Start here: the concepts**
  Terraform state links a configuration address to a remote resource. Concurrent writers can corrupt that mapping. Protect remote state with access controls, versioning and backend-supported locking; the S3 backend supports lockfiles and documents DynamoDB locking as deprecated.
- **Q:** What is Databricks, and what does it add on top of raw Spark?
  **A:** A managed analytics platform built on Spark, adding managed clusters, multi-language
  notebooks, Delta Lake (ACID transactions on a data lake), MLflow, Delta Live Tables for
  streaming ETL, and Unity Catalog for governance.
  **Start here: the concepts**
  A managed data platform supplies execution, governance and job operations around a compute engine. For a production table, ask who can modify it, which version a reader sees and how a failed transformation can be replayed.
- **Q:** How is a Databricks job commonly triggered from an orchestrator?
  **A:** `DatabricksRunNowOperator` from an Airflow DAG, passing `notebook_params` (e.g. a date
  partition) into the job.
  **Start here: the concepts**
  Submit the job with an explicit partition or input URI and track its run ID until completion. A submission timeout may leave a running job, so reconcile that possibility before starting a second costly run.

### Microservices & Team Leadership

- **Q:** How would you design a Python microservices system end to end?
  **A:** Each service owns its own FastAPI app and its own datastore, communicating via REST
  (sync) and Kafka (async events); an API gateway handles auth/routing/rate limiting at the edge;
  services are discoverable via Kubernetes DNS; observability is Prometheus+Grafana metrics, ELK
  logs, and Jaeger tracing tied together with a shared trace-ID header.
  **Start here: the concepts**
  Follow one order across the API, service-owned transaction and published event. Use stable IDs for retry and tracing, choose synchronous calls only where a caller needs an immediate result, and test failure after each durable step.
- **Q:** How would you lead and guide a Python team, concretely?
  **A:** Coding standards enforced in CI (PEP 8, type hints, mypy); TDD with a coverage floor;
  structured code review checklist (error handling, tests, types, security, performance);
  Architecture Decision Records for key decisions; pair programming for mentoring; a clear
  branching strategy; feature flags for safe releases; blameless post-mortems.
  **Start here: the concepts**
  Pick a real delivery decision you owned, explain the trade-off and show the evidence you used. Examples include a review convention or a regression test that caught a repeat defect. Keep hypothetical improvement separate from measured team results.
- **Q:** How do you introduce TDD into an existing codebase that has none?
  **A:** Require tests-first only for NEW code; add tests for existing code opportunistically when
  you touch it (Boy Scout Rule); set a coverage floor and raise it incrementally each sprint; use
  characterization tests to document legacy behavior before refactoring it.
  **Start here: the concepts**
  Choose a change with observable behavior. Add a characterization test for what the code does today, write a failing test for the desired change, then implement it. Expand coverage around risky boundaries rather than retrofitting every private method.

### Production monitoring & release-safety — mostly NOW COVERED by `13_system_design_scenarios/`

*(08 covers retry/backoff, circuit breakers, rate limiting and liveness/readiness hands-on;*
*`13_system_design_scenarios/01_zero_downtime_change.py` and `02_observability_pillars.py` now cover*
*canaries, blue/green, expand-migrate-contract, the three pillars and SLO burn-rate alerting as*
*runnable code — see also deep dives [27](deep_dive/27_zero_downtime_production_changes.md) and*
*[28](deep_dive/28_observability_distributed_systems.md). The entries below remain as the*
*crib-sheet summary.)*

- **Q:** What is an SLO, and what's an error budget used for in practice?
  **A:** An SLO is a target value for a measured SLI (e.g. "99.5% of requests < 200ms"); the
  error budget (`1 - SLO`) is a deployment-risk budget — a depleted budget means freeze feature
  work and focus on reliability, a healthy one means ship freely.
  **Start here: the concepts**
  If the promise is 99.9 percent success over thirty days, define eligible requests and successful responses first. Track how fast failures consume the allowance. An agreed policy can prioritize reliability work when burn remains high.
- **Q:** What's the difference between a canary deployment and a feature flag, and when do you use each?
  **A:** A canary routes a small % of ALL traffic to a new deployed version and auto-rolls-back on
  metric regressions (infrastructure-level control); a feature flag toggles a specific behavior
  per-user/percentage within one running version (application-level control) — they're often
  combined.
  **Start here: the concepts**
  A canary controls which instances or traffic receive a deployment; a feature flag controls which behavior runs within deployed code. You can canary the binary with the feature disabled and then enable it for a smaller cohort.
- **Q:** What's the safe sequence for a schema migration that adds a NOT NULL column to a huge table?
  **A:** Add the column nullable with a default → backfill existing rows → only then alter it to
  NOT NULL; create any new index `CONCURRENTLY` so it doesn't lock the table; never drop an old
  column in the same deploy as the code that stops using it.
  **Start here: the concepts**
  Deploy a compatible nullable column, ensure new writes populate it, backfill in batches, and verify existing rows before enforcing the constraint. Inspect locking and validation behavior for the actual database version.

### AI-first / LLM production concerns (beyond `10_genai_llm_patterns`)

*(10 covers prompt engineering, a RAG pipeline, and semantic caching hands-on — these are the*
*adjacent production-maturity topics with no runnable example.)*

- **Q:** What is AWS Bedrock, and what does it provide beyond raw model access?
  **A:** Amazon Bedrock offers managed access to supported models and services for retrieval, agents and guardrails. Availability, pricing and inference options depend on the region and model.
  **Start here: the concepts**
  Bedrock provides managed model access and integration with AWS identity and infrastructure. Compare model availability, region, inference pricing mode, data handling and latency for the specific workload before choosing a deployment.
- **Q:** LangChain vs. LangGraph — when do you reach for each?
  **A:** LangChain for linear chains — RAG pipelines, document Q&A, single-pass tool use.
  LangGraph for stateful, graph-based multi-step agent workflows with conditional branching and
  memory across steps.
  **Start here: the concepts**
  A simple retrieval-and-answer chain can be a small function composition. Use explicit graph state when steps need branching, resumption or human review. Test interrupted execution so a resumed action cannot repeat a durable write.
- **Q:** How do you build an LLM agent that calls real functions/tools?
  **A:** Define a tool schema (name, description, JSON input schema), send it alongside the
  conversation; when the model responds with a tool-use request, execute the real function and
  feed the result back as a `toolResult` message, looping until the model returns a final answer.
  **Start here: the concepts**
  Treat model output as a proposed tool request. Validate its arguments, authorize it as the current user, enforce time and call limits, then return a bounded result to the model. Require approval for consequential actions.
- **Q:** How do you evaluate an LLM-powered feature before shipping, instead of eyeballing outputs?
  **A:** Build a golden test set of (question, ground truth, retrieved context, generated answer)
  and score it automatically on faithfulness, answer relevance, and context recall (e.g. via
  `ragas`) — run this in CI and fail the build below a threshold.
  **Start here: the concepts**
  Create held-out cases for answerable, unanswerable and access-restricted questions. Score retrieval coverage separately from whether the answer is supported. Track latency and cost, and have humans inspect disagreements before promoting a change.
