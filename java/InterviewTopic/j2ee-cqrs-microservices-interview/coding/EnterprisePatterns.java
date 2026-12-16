/*
 * Enterprise patterns exercises for the J2EE / CQRS / microservices deck.
 * Run:  java coding/EnterprisePatterns.java      (JDK 21+, single-file source launch, no dependencies)
 *
 * Each exercise simulates the infrastructure in memory (no database, no broker) so the failure mode is
 * observable. Every check throws AssertionError on failure and the program exits 0 only if all pass.
 * Output is ASCII only on purpose (stdout may be redirected on Windows).
 *
 * 1. Idempotency store        (Module 03, Q29)
 * 2. Outbox + idempotent consumer (Module 06 Q69, Module 07 Q77)
 * 3. Circuit breaker states   (Module 08, Q87)
 * 4. Retry with backoff+jitter (Module 08, Q88)
 * 5. Keyset pagination        (Module 03, Q28)
 * 6. Double-entry ledger      (Module 11, Q116)
 * 7. Saga with compensation   (Module 05, Q52)
 * 8. Sealed events, exhaustive switch (Module 01, Q6)
 */
import java.math.BigDecimal;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

class EnterprisePatterns {
    static void section(String t) { System.out.println("\n=== " + t + " ==="); }
    static void check(boolean ok, String what) {
        if (!ok) throw new AssertionError("FAILED: " + what);
        System.out.println("  ok: " + what);
    }

    public static void main(String[] args) throws Exception {
        idempotency();
        outbox();
        circuitBreaker();
        retry();
        keyset();
        ledger();
        saga();
        sealedEvents();
        System.out.println("\nAll exercises passed.");
    }

    // ---------------------------------------------------------------- 1. idempotency
    record Stored(String requestHash, String response) {}

    static class IdempotencyStore {
        private final ConcurrentHashMap<String, Stored> done = new ConcurrentHashMap<>();
        private final ConcurrentHashMap<String, Boolean> inFlight = new ConcurrentHashMap<>();

        /** Returns the stored response on a retry; rejects a reused key with a different request. */
        String execute(String key, String request, Supplier<String> action) {
            Stored existing = done.get(key);
            if (existing != null) return replay(existing, request);
            if (inFlight.putIfAbsent(key, true) != null) throw new IllegalStateException("409 in progress");
            try {
                String response = action.get();
                done.put(key, new Stored(Integer.toHexString(request.hashCode()), response));
                return response;
            } finally {
                inFlight.remove(key);
            }
        }
        private String replay(Stored s, String request) {
            if (!s.requestHash().equals(Integer.toHexString(request.hashCode())))
                throw new IllegalArgumentException("422 key reused with a different request");
            return s.response();
        }
    }

    static void idempotency() throws Exception {
        section("1. Idempotency store");
        IdempotencyStore store = new IdempotencyStore();
        AtomicInteger charges = new AtomicInteger();
        String r1 = store.execute("k1", "pay 10", () -> "charge-" + charges.incrementAndGet());
        String r2 = store.execute("k1", "pay 10", () -> "charge-" + charges.incrementAndGet());
        check(r1.equals(r2) && charges.get() == 1, "a retry returns the stored response, one charge");
        boolean rejected = false;
        try { store.execute("k1", "pay 99", () -> "x"); } catch (IllegalArgumentException e) { rejected = true; }
        check(rejected, "same key with a different body is rejected (422)");

        CountDownLatch release = new CountDownLatch(1);
        ExecutorService pool = Executors.newFixedThreadPool(2);
        Future<String> slow = pool.submit(() -> store.execute("k2", "pay 5", () -> {
            try { release.await(); } catch (InterruptedException ignored) { }
            return "charge-slow";
        }));
        Thread.sleep(100);
        boolean conflict = false;
        try { store.execute("k2", "pay 5", () -> "second"); } catch (IllegalStateException e) { conflict = true; }
        release.countDown();
        check(slow.get().equals("charge-slow") && conflict, "a concurrent duplicate gets 409 while the first runs");
        pool.shutdown();
    }

    // ---------------------------------------------------------------- 2. outbox
    record OutboxRow(long id, String eventId, String payload, boolean published) {}

    static class Db {
        final List<String> payments = new ArrayList<>();
        final List<OutboxRow> outbox = new ArrayList<>();
        long seq = 0;
        /** One atomic unit: both writes happen or neither does. */
        void saveWithOutbox(String payment, boolean failBeforeCommit) {
            List<String> p = new ArrayList<>(payments);
            List<OutboxRow> o = new ArrayList<>(outbox);
            p.add(payment);
            o.add(new OutboxRow(++seq, "evt-" + seq, "PaymentCreated:" + payment, false));
            if (failBeforeCommit) { seq--; throw new IllegalStateException("rolled back"); }
            payments.clear(); payments.addAll(p);
            outbox.clear(); outbox.addAll(o);
        }
    }

    static void outbox() {
        section("2. Outbox and idempotent consumer");
        Db db = new Db();
        db.saveWithOutbox("p1", false);
        try { db.saveWithOutbox("p2", true); } catch (IllegalStateException ignored) { }
        check(db.payments.size() == 1 && db.outbox.size() == 1, "a failed transaction leaves no payment and no outbox row");

        List<String> broker = new ArrayList<>();
        // relay publishes, then crashes before marking the row as published
        for (OutboxRow r : db.outbox) if (!r.published()) broker.add(r.eventId());
        // restarted relay publishes the same unmarked row again
        for (OutboxRow r : db.outbox) if (!r.published()) broker.add(r.eventId());
        check(broker.size() == 2, "relay crash between publish and mark causes a duplicate (at-least-once)");

        Set<String> processed = new HashSet<>();
        int effects = 0;
        for (String eventId : broker) if (processed.add(eventId)) effects++;
        check(effects == 1, "the idempotent consumer applies the effect exactly once");
    }

    // ---------------------------------------------------------------- 3. circuit breaker
    static class Breaker {
        enum State { CLOSED, OPEN, HALF_OPEN }
        State state = State.CLOSED;
        final int window, minCalls;
        final double failureRate;
        final long waitMillis;
        final Deque<Boolean> results = new ArrayDeque<>();
        long openedAt;
        long now;

        Breaker(int window, int minCalls, double failureRate, long waitMillis) {
            this.window = window; this.minCalls = minCalls; this.failureRate = failureRate; this.waitMillis = waitMillis;
        }
        boolean allow() {
            if (state == State.OPEN && now - openedAt >= waitMillis) state = State.HALF_OPEN;
            return state != State.OPEN;
        }
        void record(boolean success) {
            if (state == State.HALF_OPEN) {
                if (success) { state = State.CLOSED; results.clear(); } else { open(); }
                return;
            }
            results.addLast(success);
            if (results.size() > window) results.removeFirst();
            long failures = results.stream().filter(r -> !r).count();
            if (results.size() >= minCalls && (double) failures / results.size() >= failureRate) open();
        }
        private void open() { state = State.OPEN; openedAt = now; }
    }

    static void circuitBreaker() {
        section("3. Circuit breaker");
        Breaker b = new Breaker(10, 5, 0.5, 30_000);
        for (int i = 0; i < 5; i++) { check(b.allow(), "closed breaker lets call " + i + " through"); b.record(false); }
        check(b.state == Breaker.State.OPEN, "5 failures of 5 calls open the breaker");
        check(!b.allow(), "an open breaker rejects calls without touching the dependency");
        b.now += 30_000;
        check(b.allow() && b.state == Breaker.State.HALF_OPEN, "after the wait it becomes half-open");
        b.record(true);
        check(b.state == Breaker.State.CLOSED, "a successful trial closes it");
        for (int i = 0; i < 5; i++) { b.allow(); b.record(false); }
        b.now += 30_000;
        b.allow();
        b.record(false);
        check(b.state == Breaker.State.OPEN, "a failed trial re-opens it");
    }

    // ---------------------------------------------------------------- 4. retry with backoff and jitter
    static <T> T retry(Supplier<T> call, int maxAttempts, long baseMillis, long capMillis,
                       Random rnd, List<Long> sleeps) {
        RuntimeException last = null;
        for (int attempt = 1; attempt <= maxAttempts; attempt++) {
            try { return call.get(); }
            catch (RuntimeException e) {
                last = e;
                if (attempt == maxAttempts) break;
                long ceiling = Math.min(capMillis, baseMillis * (1L << (attempt - 1)));
                sleeps.add((long) (rnd.nextDouble() * ceiling));   // full jitter
            }
        }
        throw last;
    }

    static void retry() {
        section("4. Retry with exponential backoff and jitter");
        AtomicInteger calls = new AtomicInteger();
        List<Long> sleeps = new ArrayList<>();
        String result = retry(() -> {
            if (calls.incrementAndGet() < 3) throw new IllegalStateException("503");
            return "ok";
        }, 4, 200, 2_000, new Random(42), sleeps);
        check(result.equals("ok") && calls.get() == 3, "succeeds on the third attempt");
        check(sleeps.size() == 2 && sleeps.get(0) <= 200 && sleeps.get(1) <= 400, "delays stay under the exponential ceiling");
        boolean gaveUp = false;
        try { retry(() -> { throw new IllegalStateException("down"); }, 3, 100, 1_000, new Random(1), new ArrayList<>()); }
        catch (IllegalStateException e) { gaveUp = true; }
        check(gaveUp, "gives up after the attempt budget and rethrows");
    }

    // ---------------------------------------------------------------- 5. keyset pagination
    record Tx(long id, long bookedAt) {}
    record Page(List<Tx> items, String nextCursor) {}

    static Page page(List<Tx> sortedDesc, String cursor, int limit) {
        long lastAt = Long.MAX_VALUE, lastId = Long.MAX_VALUE;
        if (cursor != null) {
            String[] p = new String(Base64.getUrlDecoder().decode(cursor)).split(":");
            lastAt = Long.parseLong(p[0]); lastId = Long.parseLong(p[1]);
        }
        final long at = lastAt, id = lastId;
        List<Tx> rows = sortedDesc.stream()
                .filter(t -> t.bookedAt() < at || (t.bookedAt() == at && t.id() < id))
                .limit(limit + 1).toList();
        boolean more = rows.size() > limit;
        List<Tx> items = more ? rows.subList(0, limit) : rows;
        String next = null;
        if (more) {
            Tx last = items.get(items.size() - 1);
            next = Base64.getUrlEncoder().encodeToString((last.bookedAt() + ":" + last.id()).getBytes());
        }
        return new Page(items, next);
    }

    static void keyset() {
        section("5. Keyset pagination");
        List<Tx> all = new ArrayList<>();
        for (long i = 1; i <= 25; i++) all.add(new Tx(i, 1000 + i / 3));   // ties on bookedAt on purpose
        all.sort(Comparator.comparingLong(Tx::bookedAt).thenComparingLong(Tx::id).reversed());
        Set<Long> seen = new HashSet<>();
        String cursor = null;
        int pages = 0;
        do {
            Page p = page(all, cursor, 10);
            for (Tx t : p.items()) check(seen.add(t.id()), "tx " + t.id() + " appears once") ;
            cursor = p.nextCursor();
            pages++;
        } while (cursor != null);
        check(seen.size() == 25 && pages == 3, "25 rows in 3 pages, none lost or repeated despite ties");
    }

    // ---------------------------------------------------------------- 6. double-entry ledger
    enum Dir { DEBIT, CREDIT }
    record Entry(String txId, String account, Dir dir, BigDecimal amount) {}

    static class Ledger {
        final List<Entry> entries = new ArrayList<>();
        final Set<String> txIds = new HashSet<>();
        void post(String txId, List<Entry> es) {
            if (!txIds.add(txId)) return;                       // idempotent posting
            BigDecimal debits = sum(es, Dir.DEBIT), credits = sum(es, Dir.CREDIT);
            if (debits.compareTo(credits) != 0) { txIds.remove(txId); throw new IllegalArgumentException("unbalanced"); }
            entries.addAll(es);
        }
        static BigDecimal sum(List<Entry> es, Dir d) {
            return es.stream().filter(e -> e.dir() == d).map(Entry::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
        }
        BigDecimal balance(String account) {
            BigDecimal credit = BigDecimal.ZERO;
            for (Entry e : entries) if (e.account().equals(account))
                credit = e.dir() == Dir.CREDIT ? credit.add(e.amount()) : credit.subtract(e.amount());
            return credit;
        }
    }

    static void ledger() {
        section("6. Double-entry ledger");
        Ledger l = new Ledger();
        l.post("seed", List.of(new Entry("seed", "bank", Dir.DEBIT, new BigDecimal("500.00")),
                new Entry("seed", "A", Dir.CREDIT, new BigDecimal("500.00"))));
        List<Entry> transfer = List.of(
                new Entry("t1", "A", Dir.DEBIT, new BigDecimal("101.00")),
                new Entry("t1", "B", Dir.CREDIT, new BigDecimal("100.00")),
                new Entry("t1", "fees", Dir.CREDIT, new BigDecimal("1.00")));
        l.post("t1", transfer);
        l.post("t1", transfer);                                  // retry: no double posting
        check(l.balance("A").compareTo(new BigDecimal("399.00")) == 0, "A = 399.00 after a transfer and a retry");
        check(l.balance("B").compareTo(new BigDecimal("100.00")) == 0, "B = 100.00");
        boolean rejected = false;
        try { l.post("bad", List.of(new Entry("bad", "A", Dir.DEBIT, new BigDecimal("5.00")),
                new Entry("bad", "B", Dir.CREDIT, new BigDecimal("4.99")))); }
        catch (IllegalArgumentException e) { rejected = true; }
        check(rejected, "an unbalanced transaction is rejected");
        BigDecimal debits = Ledger.sum(l.entries, Dir.DEBIT), credits = Ledger.sum(l.entries, Dir.CREDIT);
        check(debits.compareTo(credits) == 0, "trial balance: total debits equal total credits");
        check(new BigDecimal("2.0").compareTo(new BigDecimal("2.00")) == 0 && !new BigDecimal("2.0").equals(new BigDecimal("2.00")),
                "compareTo ignores scale, equals does not");
    }

    // ---------------------------------------------------------------- 7. saga
    interface Step { String name(); void run(); void compensate(); }

    static boolean runSaga(List<Step> steps, List<String> log) {
        Deque<Step> done = new ArrayDeque<>();
        for (Step s : steps) {
            try { s.run(); done.push(s); log.add("do " + s.name()); }
            catch (RuntimeException e) {
                log.add("fail " + s.name());
                while (!done.isEmpty()) { Step c = done.pop(); c.compensate(); log.add("undo " + c.name()); }
                return false;
            }
        }
        return true;
    }

    static Step step(String name, boolean fails) {
        return new Step() {
            public String name() { return name; }
            public void run() { if (fails) throw new IllegalStateException(name); }
            public void compensate() { }
        };
    }

    static void saga() {
        section("7. Saga with compensation");
        List<String> log = new ArrayList<>();
        boolean ok = runSaga(List.of(step("reserve", false), step("fraud", false), step("settle", true)), log);
        check(!ok, "the saga reports failure");
        check(log.equals(List.of("do reserve", "do fraud", "fail settle", "undo fraud", "undo reserve")),
                "compensations run in reverse order: " + log);
        List<String> log2 = new ArrayList<>();
        check(runSaga(List.of(step("reserve", false), step("settle", false)), log2) && log2.size() == 2, "the happy path completes");
    }

    // ---------------------------------------------------------------- 8. sealed events
    sealed interface PaymentEvent permits Credit, Debit, Refund {}
    record Credit(String account, BigDecimal amount) implements PaymentEvent {}
    record Debit(String account, BigDecimal amount) implements PaymentEvent {}
    record Refund(String account, BigDecimal amount) implements PaymentEvent {}

    static BigDecimal effect(PaymentEvent e) {
        return switch (e) {                                     // no default: adding a permitted type breaks compilation
            case Credit c -> c.amount();
            case Debit d -> d.amount().negate();
            case Refund(String acct, BigDecimal amt) when amt.signum() > 0 -> amt;
            case Refund r -> BigDecimal.ZERO;
        };
    }

    static void sealedEvents() {
        section("8. Sealed events with an exhaustive switch");
        BigDecimal total = BigDecimal.ZERO;
        for (PaymentEvent e : List.of(new Credit("A", new BigDecimal("10")), new Debit("A", new BigDecimal("4")),
                new Refund("A", new BigDecimal("2")), new Refund("A", BigDecimal.ZERO)))
            total = total.add(effect(e));
        check(total.compareTo(new BigDecimal("8")) == 0, "folded balance effect is 8");
        System.out.println("  (add a fourth permitted record and the switch stops compiling)");
    }
}
