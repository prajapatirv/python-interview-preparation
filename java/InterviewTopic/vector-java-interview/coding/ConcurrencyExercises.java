import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.*;

/**
 * Exercises 17-24: concurrency without timing-dependent assertions. Java 21: java ConcurrencyExercises.java
 * Every wait is bounded, and every assertion is an invariant that holds for any interleaving.
 */
public class ConcurrencyExercises {

    // 17. Thread-safe counter: LongAdder under contention versus a lost-update bug demonstrated by invariant.
    static long countWithAdder(int threads, int perThread) throws Exception {
        LongAdder adder = new LongAdder();
        runAll(threads, () -> { for (int i = 0; i < perThread; i++) adder.increment(); });
        return adder.sum();
    }

    // 18. Check-then-act fixed by one atomic compare-and-set loop: never oversell seats.
    static int sellSeats(int seats, int buyers) throws Exception {
        AtomicInteger remaining = new AtomicInteger(seats);
        AtomicInteger sold = new AtomicInteger();
        runAll(buyers, () -> {
            int cur;
            do {
                cur = remaining.get();
                if (cur == 0) return;
            } while (!remaining.compareAndSet(cur, cur - 1));
            sold.incrementAndGet();
        });
        return sold.get();
    }

    // 19. Deadlock-free transfer: lock accounts in id order.
    static class Account {
        final int id; long balance; final ReentrantLock lock = new ReentrantLock();
        Account(int id, long balance) { this.id = id; this.balance = balance; }
    }
    static void transfer(Account from, Account to, long amount) {
        Account first = from.id < to.id ? from : to, second = first == from ? to : from;
        first.lock.lock();
        try {
            second.lock.lock();
            try {
                if (from.balance >= amount) { from.balance -= amount; to.balance += amount; }
            } finally { second.lock.unlock(); }
        } finally { first.lock.unlock(); }
    }

    // 20. Producer-consumer with a bounded queue and poison pills; every item consumed exactly once.
    static int produceConsume(int producers, int consumers, int itemsEach) throws Exception {
        BlockingQueue<Integer> q = new ArrayBlockingQueue<>(8);
        final int POISON = -1;
        ConcurrentMap<Integer, Boolean> seen = new ConcurrentHashMap<>();
        ExecutorService pool = Executors.newFixedThreadPool(producers + consumers);
        List<Future<?>> producing = new ArrayList<>(), consuming = new ArrayList<>();
        for (int p = 0; p < producers; p++) {
            int base = p * itemsEach;
            producing.add(pool.submit(() -> { for (int i = 0; i < itemsEach; i++) q.put(base + i); return null; }));
        }
        for (int c = 0; c < consumers; c++) {
            consuming.add(pool.submit(() -> {
                for (int v; (v = q.take()) != POISON; ) {
                    if (seen.putIfAbsent(v, true) != null) throw new IllegalStateException("duplicate " + v);
                }
                return null;
            }));
        }
        for (Future<?> f : producing) f.get(10, TimeUnit.SECONDS);
        for (int c = 0; c < consumers; c++) q.put(POISON);
        for (Future<?> f : consuming) f.get(10, TimeUnit.SECONDS);
        pool.shutdown();
        return seen.size();
    }

    // 21. CompletableFuture: two independent calls combined, one failing call recovered with a fallback.
    static String combine() {
        ExecutorService io = Executors.newFixedThreadPool(2);
        try {
            CompletableFuture<String> profile = CompletableFuture.supplyAsync(() -> "ravi", io);
            CompletableFuture<Integer> courses = CompletableFuture.<Integer>supplyAsync(() -> { throw new IllegalStateException("down"); }, io)
                    .exceptionally(ex -> 0);
            return profile.thenCombine(courses, (p, c) -> p + ":" + c).orTimeout(5, TimeUnit.SECONDS).join();
        } finally { io.shutdown(); }
    }

    // 22. Failure visibility: a failed task is only seen through its Future.
    static int failuresSeen() throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(2);
        try {
            List<Future<Integer>> fs = List.of(pool.submit(() -> 1), pool.submit(() -> { throw new IllegalStateException("boom"); }));
            int failures = 0;
            for (Future<Integer> f : fs) {
                try { f.get(5, TimeUnit.SECONDS); } catch (ExecutionException e) { failures++; }
            }
            return failures;
        } finally { pool.shutdown(); }
    }

    // 23. ThreadLocal hygiene: clear in finally so pooled threads do not leak a tenant.
    static final ThreadLocal<String> TENANT = new ThreadLocal<>();
    static String leakCheck() throws Exception {
        ExecutorService single = Executors.newSingleThreadExecutor();
        try {
            single.submit(() -> { TENANT.set("A"); try { /* work */ } finally { TENANT.remove(); } }).get();
            return single.submit(TENANT::get).get() == null ? "clean" : "leaked";
        } finally { single.shutdown(); }
    }

    // 24. Pool growth order: core, then queue, then max, then reject (deterministic with blocked tasks).
    static String poolBehaviour() throws Exception {
        CountDownLatch release = new CountDownLatch(1);
        ThreadPoolExecutor pool = new ThreadPoolExecutor(1, 2, 1, TimeUnit.SECONDS, new ArrayBlockingQueue<>(1));
        StringBuilder sb = new StringBuilder();
        try {
            Runnable blocker = () -> { try { release.await(10, TimeUnit.SECONDS); } catch (InterruptedException ignored) { } };
            for (int i = 1; i <= 4; i++) {
                try { pool.execute(blocker); sb.append("accepted(").append(pool.getPoolSize()).append(",q").append(pool.getQueue().size()).append(") "); }
                catch (RejectedExecutionException ex) { sb.append("rejected "); }
            }
        } finally { release.countDown(); pool.shutdown(); }
        return sb.toString().trim();
    }

    static void runAll(int threads, Runnable task) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(threads);
        CountDownLatch start = new CountDownLatch(1);
        List<Future<?>> fs = new ArrayList<>();
        for (int i = 0; i < threads; i++) fs.add(pool.submit(() -> { start.await(); task.run(); return null; }));
        start.countDown();
        for (Future<?> f : fs) f.get(20, TimeUnit.SECONDS);
        pool.shutdown();
    }

    static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError(name);
        System.out.println("ok   " + name);
    }

    public static void main(String[] args) throws Exception {
        check(countWithAdder(8, 50_000) == 400_000, "LongAdder total is exact");
        check(sellSeats(100, 300) == 100, "never oversells 100 seats to 300 buyers");
        Account a = new Account(1, 1000), b = new Account(2, 1000);
        runAll(8, () -> { for (int i = 0; i < 2000; i++) { transfer(a, b, 1); transfer(b, a, 1); } });
        check(a.balance + b.balance == 2000, "ordered locking: no deadlock, money conserved");
        check(produceConsume(3, 4, 500) == 1500, "producer-consumer consumes every item exactly once");
        check(combine().equals("ravi:0"), "CompletableFuture combine with recovered failure");
        check(failuresSeen() == 1, "failed task visible through its future");
        check(leakCheck().equals("clean"), "ThreadLocal cleared in finally");
        check(poolBehaviour().equals("accepted(1,q0) accepted(1,q1) accepted(2,q1) rejected"),
                "pool: core thread, then queue, then extra thread, then reject");
        System.out.println("All concurrency exercises passed.");
    }
}
