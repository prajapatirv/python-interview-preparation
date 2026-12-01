/*
 * 14 - Product deck pilot evidence: Java 10-21 language features, copies, exceptions and concurrency tools
 *
 * Run:  java 14_product_deck_pilot_core_java_and_concurrency.java        (JDK 21 or newer)
 *
 * Interview angle: deep_dive/28 Q88, Q90, Q91, Q93, Q98, Q99, Q100, Q101, Q108, Q110, Q112 and Q113.
 * Each answer states a behaviour that candidates often get wrong; every one is asserted here. The
 * concurrency checks are written so the OUTCOME is deterministic (joins, latches and a single-thread
 * pool, never "sleep and hope"). Data races themselves are not asserted: they depend on timing.
 */
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

class CoreJavaAndConcurrency {

    static int checks = 0;
    static void section(String t) { System.out.println("\n=== " + t + " ==="); }
    static void check(String label, Object expected, Object actual) {
        checks++;
        if (!Objects.equals(expected, actual))
            throw new AssertionError(label + ": expected " + expected + " but got " + actual);
        System.out.println("  ok  " + label + " -> " + actual);
    }
    static String thrown(Runnable r) {
        try { r.run(); return "no exception"; } catch (Throwable e) { return e.getClass().getSimpleName(); }
    }

    // ---- Q90 / Q93 shapes -----------------------------------------------------------------------
    sealed interface Payment permits Approved, Declined, Pending {}
    record Approved(String id, long cents) implements Payment {}
    record Declined(String id, String reason) implements Payment {}
    record Pending(String id) implements Payment {}

    static String describe(Payment p) {                       // exhaustive: no default needed
        return switch (p) {
            case Approved(String id, long cents) when cents > 100_000 -> "large " + id;
            case Approved(String id, long cents) -> "ok " + id + " " + cents;
            case Declined(String id, String reason) -> "declined " + id + ": " + reason;
            case Pending(String id) -> "pending " + id;
        };
    }

    static String label(String state) {
        return switch (state) {
            case "NEW", "QUEUED" -> "pending";
            case "PAID" -> {
                String checked = state.toLowerCase();         // a block must yield its value
                yield "done:" + checked;
            }
            default -> "unknown";
        };
    }

    // ---- Q91 / Q98 / Q101 shapes ----------------------------------------------------------------
    record Basket(List<String> skus) {}
    record SafeBasket(List<String> skus) {
        SafeBasket { skus = List.copyOf(skus); }              // compact constructor: defensive copy
    }
    static class Endpoint { String host; Endpoint(String h) { host = h; } }
    record Config(List<Endpoint> endpoints) { Config { endpoints = List.copyOf(endpoints); } }

    static class Node {
        final String name; Node parent; final List<Node> children = new ArrayList<>();
        Node(String name) { this.name = name; }
        Node add(Node child) { child.parent = this; children.add(child); return this; }
    }
    static Node deepCopy(Node n, Map<Node, Node> seen) {      // identity map handles the back reference
        Node existing = seen.get(n);
        if (existing != null) return existing;
        Node copy = new Node(n.name);
        seen.put(n, copy);
        for (Node c : n.children) copy.add(deepCopy(c, seen));
        return copy;
    }

    // ---- Q100 shape -----------------------------------------------------------------------------
    static class Res implements AutoCloseable {
        final String name; final List<String> log; final boolean failOnClose;
        Res(String name, List<String> log, boolean failOnClose) { this.name = name; this.log = log; this.failOnClose = failOnClose; }
        @Override public void close() { log.add("close " + name); if (failOnClose) throw new IllegalStateException("close " + name); }
    }
    @SuppressWarnings("finally")
    static int returnFromFinally() { try { throw new RuntimeException("lost"); } finally { return 7; } }

    public static void main(String[] args) throws Exception {
        section("1. Q88 var");
        var mixed = new ArrayList<>();                         // no type context: ArrayList<Object>
        mixed.add(1); mixed.add("x");
        check("var with the diamond and no target accepts any element type", 2, mixed.size());
        var ids = new ArrayList<Long>();
        ids.add(7L);
        check("var with an explicit argument keeps the element type", Long.class, ids.get(0).getClass());

        section("2. Q90 switch expressions and text blocks");
        check("arrow case groups labels", "pending", label("QUEUED"));
        check("a block arm yields its value", "done:paid", label("PAID"));
        check("default arm", "unknown", label("???"));
        String sql = """
            SELECT id
              FROM orders
             WHERE id = ?
            """;
        check("text block strips common indentation and keeps the final newline", "SELECT id\n  FROM orders\n WHERE id = ?\n", sql);
        String noNewline = """
            a
            b""";
        check("closing delimiter on the last line drops the final newline", "a\nb", noNewline);

        section("3. Q91 records and Q93 sealed patterns");
        List<String> skus = new ArrayList<>(List.of("A"));
        Basket leaky = new Basket(skus);
        int before = leaky.hashCode();
        skus.add("B");
        check("a record stores the list reference: contents change", List.of("A", "B"), leaky.skus());
        check("... and so does its hash code", false, before == leaky.hashCode());
        List<String> source = new ArrayList<>(List.of("A"));
        SafeBasket safe = new SafeBasket(source);
        source.add("B");
        check("compact constructor with List.copyOf isolates the record", List.of("A"), safe.skus());
        check("List.copyOf rejects null elements", "NullPointerException", thrown(() -> new SafeBasket(Arrays.asList("A", null))));
        check("records derive equals and toString", "Pending[id=p1]", new Pending("p1").toString());
        check("records with equal components are equal", true, new Pending("p1").equals(new Pending("p1")));
        Object o = new Pending("p2");
        check("instanceof pattern binds in the true branch", "p2", o instanceof Pending p ? p.id() : null);
        check("record pattern with a guard", "large a", describe(new Approved("a", 200_000)));
        check("record pattern, second arm", "ok b 500", describe(new Approved("b", 500)));
        check("record pattern, declined", "declined c: fraud", describe(new Declined("c", "fraud")));
        List<Integer> seq = new ArrayList<>(List.of(1, 2, 3));
        List<Integer> reversed = seq.reversed();               // Java 21 sequenced collection: a view, not a copy
        seq.add(4);
        check("reversed() is a live view of the backing list", 4, reversed.getFirst());
        check("copy it when you need a snapshot", 3, new ArrayList<>(reversed.subList(1, 4)).getFirst());

        section("4. Q98 immutability and the string pool, Q99 equals and finally");
        String a = "paid", b = new String("paid");
        check("separately constructed strings are equal", true, a.equals(b));
        check("... but not the same object", false, a == b);
        check("intern() returns the pooled instance", true, a == b.intern());
        List<Endpoint> eps = new ArrayList<>(List.of(new Endpoint("h1")));
        Config cfg = new Config(eps);
        eps.add(new Endpoint("h2"));
        check("copying the list stops later insertion", 1, cfg.endpoints().size());
        eps.get(0).host = "changed";
        check("... but a mutable element is still shared", "changed", cfg.endpoints().get(0).host);
        final List<String> fixed = new ArrayList<>();
        fixed.add("still appendable");
        check("final stops reassignment, not mutation", 1, fixed.size());
        check("return inside finally replaces a thrown exception", 7, returnFromFinally());

        section("5. Q100 try-with-resources");
        List<String> log = new ArrayList<>();
        Throwable primary = null;
        try (Res first = new Res("first", log, true); Res second = new Res("second", log, true)) {
            throw new IllegalArgumentException("read failed");
        } catch (IllegalArgumentException e) { primary = e; }
        check("the body's exception stays primary", "read failed", primary.getMessage());
        check("resources close in reverse order", List.of("close second", "close first"), log);
        check("close failures are suppressed, not lost", List.of("close second", "close first"),
                Arrays.stream(primary.getSuppressed()).map(Throwable::getMessage).toList());

        section("6. Q101 shallow versus deep copy");
        List<StringBuilder> lines = new ArrayList<>(List.of(new StringBuilder("line")));
        List<StringBuilder> shallow = new ArrayList<>(lines);
        shallow.get(0).append("!");
        check("a shallow copy shares nested mutable objects", "line!", lines.get(0).toString());
        List<StringBuilder> deep = new ArrayList<>();
        for (StringBuilder sb : lines) deep.add(new StringBuilder(sb));
        deep.get(0).append("?");
        check("a deep copy does not", "line!", lines.get(0).toString());
        Node root = new Node("root").add(new Node("child"));
        Node copy = deepCopy(root, new IdentityHashMap<>());
        check("deep copy of a parent/child cycle terminates", "root", copy.children.get(0).parent.name);
        check("... and the back reference points into the copy", true, copy.children.get(0).parent == copy);
        check("... not at the original", false, copy.children.get(0).parent == root);

        section("7. Q108 wait and notify");
        Object lock = new Object();
        check("wait without owning the monitor throws", "IllegalMonitorStateException", thrown(() -> {
            try { lock.wait(1); } catch (InterruptedException e) { throw new RuntimeException(e); }
        }));
        Deque<Integer> queue = new ArrayDeque<>();
        List<Integer> consumed = Collections.synchronizedList(new ArrayList<>());
        Thread consumer = new Thread(() -> {
            for (int i = 0; i < 5; i++) {
                synchronized (queue) {
                    while (queue.isEmpty()) {                  // the while loop, not an if
                        try { queue.wait(); } catch (InterruptedException e) { return; }
                    }
                    consumed.add(queue.poll());
                }
            }
        });
        consumer.start();
        for (int i = 1; i <= 5; i++) { synchronized (queue) { queue.add(i); queue.notifyAll(); } }
        consumer.join(5_000);
        check("consumer saw every item in order", List.of(1, 2, 3, 4, 5), List.copyOf(consumed));

        section("8. Q110 CompletableFuture");
        CompletableFuture<Integer> user = CompletableFuture.completedFuture(7);
        var nested = user.thenApply(id -> CompletableFuture.completedFuture("orders-" + id));
        check("thenApply with an async function nests the future", true, nested.join() instanceof CompletableFuture);
        check("thenCompose flattens it", "orders-7", user.thenCompose(id -> CompletableFuture.completedFuture("orders-" + id)).join());
        CompletableFuture<String> f1 = CompletableFuture.supplyAsync(() -> "A");
        CompletableFuture<String> f2 = CompletableFuture.supplyAsync(() -> "B");
        CompletableFuture<Void> all = CompletableFuture.allOf(f1, f2);
        check("allOf completes with null: keep the originals", null, all.join());
        check("results come from the retained futures", "AB", f1.join() + f2.join());
        check("thenCombine joins two independent results", "A+B", f1.thenCombine(f2, (x, y) -> x + "+" + y).join());
        CompletableFuture<String> failed = CompletableFuture.failedFuture(new IllegalStateException("boom"));
        CompletableFuture<String> never = new CompletableFuture<>();
        check("anyOf reports the first completion, even an exceptional one", "CompletionException",
                thrown(() -> CompletableFuture.anyOf(failed, never).join()));
        AtomicBoolean workFinished = new AtomicBoolean();
        CompletableFuture<String> slow = CompletableFuture.supplyAsync(() -> {
            try { Thread.sleep(150); } catch (InterruptedException e) { return "interrupted"; }
            workFinished.set(true);
            return "late";
        });
        check("orTimeout fails the returned future", "TimeoutException",
                ((Supplier) () -> { try { slow.orTimeout(20, TimeUnit.MILLISECONDS).join(); return "none"; }
                    catch (CompletionException e) { return e.getCause().getClass().getSimpleName(); } }).get());
        long deadline = System.nanoTime() + 5_000_000_000L;
        while (!workFinished.get() && System.nanoTime() < deadline) Thread.sleep(10);
        check("... but the underlying work still ran to completion", true, workFinished.get());

        section("9. Q112 latch, barrier, semaphore");
        CountDownLatch latch = new CountDownLatch(3);
        AtomicInteger initialised = new AtomicInteger();
        ExecutorService pool = Executors.newFixedThreadPool(3);
        for (int i = 0; i < 3; i++) {
            int n = i;
            pool.submit(() -> {
                try { if (n == 1) throw new IllegalStateException("cache 1 failed"); initialised.incrementAndGet(); }
                finally { latch.countDown(); }                 // signal in finally so the waiter never hangs
            });
        }
        check("the latch opens even though one worker failed", true, latch.await(5, TimeUnit.SECONDS));
        check("so the coordinator must also check success", 2, initialised.get());
        AtomicInteger phaseActions = new AtomicInteger();
        CyclicBarrier barrier = new CyclicBarrier(3, phaseActions::incrementAndGet);
        AtomicIntegerArray stepsDone = new AtomicIntegerArray(2);
        List<Future<Boolean>> workers = new ArrayList<>();
        for (int w = 0; w < 3; w++) {
            workers.add(pool.submit(() -> {
                boolean ordered = true;
                for (int step = 0; step < 2; step++) {
                    stepsDone.incrementAndGet(step);
                    barrier.await(5, TimeUnit.SECONDS);
                    ordered &= stepsDone.get(step) == 3;       // nobody leaves step k until all finished k
                }
                return ordered;
            }));
        }
        boolean allOrdered = true;
        for (Future<Boolean> f : workers) allOrdered &= f.get(10, TimeUnit.SECONDS);
        check("barrier: no worker started step k+1 before all finished step k", true, allOrdered);
        check("barrier is reusable: its action ran once per phase", 2, phaseActions.get());
        Semaphore permits = new Semaphore(2);
        check("first permit", true, permits.tryAcquire());
        check("second permit", true, permits.tryAcquire());
        check("no third permit within the deadline", false, permits.tryAcquire(20, TimeUnit.MILLISECONDS));
        permits.release();
        check("a released permit can be taken again", true, permits.tryAcquire());
        pool.shutdown();

        section("10. Q113 ThreadLocal on a pooled thread");
        ThreadLocal<String> tenant = new ThreadLocal<>();
        ExecutorService single = Executors.newSingleThreadExecutor();
        single.submit(() -> tenant.set("tenant-A")).get();     // request A never cleans up
        check("the next request on the same pooled thread inherits A", "tenant-A", single.submit(tenant::get).get());
        single.submit(() -> { try { tenant.set("tenant-B"); } finally { tenant.remove(); } }).get();
        check("set in try, remove in finally: nothing leaks to the next request", null, single.submit(tenant::get).get());
        check("another thread never sees the value", null, CompletableFuture.supplyAsync(tenant::get).join());
        single.shutdown();

        System.out.println("\nall " + checks + " checks passed");
    }

    interface Supplier { Object get(); }
}
