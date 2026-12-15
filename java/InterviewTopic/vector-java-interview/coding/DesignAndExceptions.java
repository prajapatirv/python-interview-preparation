import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.*;

/**
 * Exercises 25-32: patterns, exceptions, money, retries, idempotency. Java 21: java DesignAndExceptions.java
 */
public class DesignAndExceptions {

    // 25. Holder-idiom singleton: lazy, thread-safe, loaded exactly once.
    static final AtomicLoads LOADS = new AtomicLoads();
    static class AtomicLoads { final java.util.concurrent.atomic.AtomicInteger n = new java.util.concurrent.atomic.AtomicInteger(); }
    static class Catalog {
        private Catalog() { LOADS.n.incrementAndGet(); }
        private static class Holder { static final Catalog INSTANCE = new Catalog(); }
        static Catalog get() { return Holder.INSTANCE; }
    }

    // 26. Money: BigDecimal with scale normalised and equals consistent.
    record Money(BigDecimal amount, String currency) {
        Money {
            Objects.requireNonNull(amount); Objects.requireNonNull(currency);
            amount = amount.setScale(2, RoundingMode.HALF_EVEN);
        }
        Money plus(Money o) {
            if (!currency.equals(o.currency)) throw new IllegalArgumentException("currency mismatch");
            return new Money(amount.add(o.amount), currency);
        }
    }

    // 27. try/finally trap and suppressed exception.
    @SuppressWarnings("finally")
    static int finallyOverrides() { try { return 1; } finally { return 2; } }
    static class Res implements AutoCloseable {
        final String name; final boolean failClose;
        Res(String n, boolean f) { name = n; failClose = f; }
        public void close() { if (failClose) throw new IllegalStateException("close " + name); }
    }
    static int suppressedCount() {
        try (Res r = new Res("r", true)) { throw new RuntimeException("body"); }
        catch (RuntimeException e) { return e.getSuppressed().length; }
    }

    // 28. Retry with exponential backoff and an injected sleeper (no real waiting in tests).
    static <T> T retry(Callable<T> task, int attempts, long baseMillis, LongConsumer sleeper) throws Exception {
        Exception last = null;
        for (int i = 0; i < attempts; i++) {
            try { return task.call(); }
            catch (Exception e) {
                last = e;
                if (i < attempts - 1) sleeper.accept(baseMillis << i);
            }
        }
        throw last;
    }

    // 29. Idempotent enrollment: same key twice returns the first result; concurrent duplicates create one record.
    static class Enrollments {
        private final ConcurrentMap<String, Integer> byKey = new ConcurrentHashMap<>();
        private final java.util.concurrent.atomic.AtomicInteger ids = new java.util.concurrent.atomic.AtomicInteger();
        int enroll(String idempotencyKey) { return byKey.computeIfAbsent(idempotencyKey, k -> ids.incrementAndGet()); }
        int created() { return ids.get(); }
    }

    // 30. Strategy via registry: unknown format fails loudly, duplicates are rejected at construction.
    interface Exporter { String format(); String export(String data); }
    static class Registry {
        private final Map<String, Exporter> byFormat = new HashMap<>();
        Registry(List<Exporter> exporters) {
            for (Exporter e : exporters) if (byFormat.put(e.format(), e) != null) throw new IllegalStateException("duplicate " + e.format());
        }
        String export(String format, String data) {
            Exporter e = byFormat.get(format);
            if (e == null) throw new IllegalArgumentException("unsupported format " + format);
            return e.export(data);
        }
    }

    // 31. HashMap key mutation: lookup fails after the key's hash-relevant field changes.
    static class MutableKey {
        String title; MutableKey(String t) { title = t; }
        @Override public boolean equals(Object o) { return o instanceof MutableKey k && k.title.equals(title); }
        @Override public int hashCode() { return title.hashCode(); }
    }

    // 32. Overload resolution is static, overriding is dynamic.
    static String describe(Object o) { return "object"; }
    static String describe(String s) { return "string"; }

    static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError(name);
        System.out.println("ok   " + name);
    }

    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(8);
        List<Future<Catalog>> got = new ArrayList<>();
        for (int i = 0; i < 16; i++) got.add(pool.submit(Catalog::get));
        Set<Catalog> distinct = new HashSet<>();
        for (Future<Catalog> f : got) distinct.add(f.get(5, TimeUnit.SECONDS));
        check(distinct.size() == 1 && LOADS.n.get() == 1, "holder singleton loaded once across 16 callers");

        check(new Money(new BigDecimal("2.0"), "USD").equals(new Money(new BigDecimal("2.00"), "USD")), "money scale normalised");
        boolean mismatch;
        try { new Money(BigDecimal.ONE, "USD").plus(new Money(BigDecimal.ONE, "EUR")); mismatch = false; }
        catch (IllegalArgumentException e) { mismatch = true; }
        check(mismatch, "money rejects mixed currencies");

        check(finallyOverrides() == 2, "return in finally overrides");
        check(suppressedCount() == 1, "close failure attached as suppressed");

        List<Long> sleeps = new ArrayList<>();
        int[] calls = {0};
        String r = retry(() -> { if (++calls[0] < 3) throw new IllegalStateException("flaky"); return "ok"; }, 5, 100, sleeps::add);
        check(r.equals("ok") && calls[0] == 3 && sleeps.equals(List.of(100L, 200L)), "retry succeeds on third try with 100ms, 200ms backoff");

        Enrollments en = new Enrollments();
        List<Future<Integer>> fs = new ArrayList<>();
        for (int i = 0; i < 20; i++) fs.add(pool.submit(() -> en.enroll("key-1")));
        Set<Integer> results = new HashSet<>();
        for (Future<Integer> f : fs) results.add(f.get(5, TimeUnit.SECONDS));
        check(results.size() == 1 && en.created() == 1, "20 concurrent duplicates create one enrollment");
        pool.shutdown();

        Registry reg = new Registry(List.of(new Exporter() {
            public String format() { return "csv"; }
            public String export(String d) { return "csv:" + d; }
        }));
        boolean failed;
        try { reg.export("pdf", "x"); failed = false; } catch (IllegalArgumentException e) { failed = true; }
        check(reg.export("csv", "x").equals("csv:x") && failed, "registry exports known and rejects unknown format");

        MutableKey k = new MutableKey("Intro");
        Map<MutableKey, String> map = new HashMap<>(); map.put(k, "v");
        k.title = "Renamed";
        check(map.get(k) == null && map.size() == 1, "mutated key is lost but still counted");

        Object o = "text";
        check(describe(o).equals("object") && describe("text").equals("string"), "overload chosen by static type");
        System.out.println("All design and exception exercises passed.");
    }
}
