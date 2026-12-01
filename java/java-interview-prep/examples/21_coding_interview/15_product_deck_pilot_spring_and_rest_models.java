/*
 * 15 - Product deck pilot evidence: transaction rules, pagination, rate limiting and HTTP semantics
 *
 * Run:  java 15_product_deck_pilot_spring_and_rest_models.java
 *
 * Interview angle: deep_dive/29 Q128, Q129, Q131, Q134, Q135, Q136, Q138, Q139 and Q141.
 *
 * Two kinds of evidence live here, and the difference matters:
 *   - sections 3 and 4 (keyset pagination, token bucket) implement the algorithm the answer describes,
 *     so the assertions test the algorithm itself;
 *   - sections 1, 2, 5, 6 and 7 are plain-Java MODELS of documented framework rules (Spring's
 *     transaction propagation and rollback rules, Bean Validation plus a unique constraint, JPA @Version,
 *     lazy loading). They show the rule is internally consistent and give you something to run, but they
 *     do not prove what Spring or Hibernate do; the cited documentation is the source for that.
 */
import java.lang.annotation.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.function.LongSupplier;
import java.util.regex.Pattern;

class SpringAndRestModels {

    static int checks = 0;
    static void section(String t) { System.out.println("\n=== " + t + " ==="); }
    static void check(String label, Object expected, Object actual) {
        checks++;
        if (!Objects.equals(expected, actual))
            throw new AssertionError(label + ": expected " + expected + " but got " + actual);
        System.out.println("  ok  " + label + " -> " + actual);
    }
    interface Thrower { void run() throws Throwable; }
    static String thrown(Thrower r) {
        try { r.run(); return "no exception"; } catch (Throwable e) { return e.getClass().getSimpleName(); }
    }

    // ================================================================ transaction model (MODEL)
    enum Prop { REQUIRED, REQUIRES_NEW, SUPPORTS, MANDATORY, NOT_SUPPORTED }
    @Retention(RetentionPolicy.RUNTIME) @interface Transactional {
        Prop propagation() default Prop.REQUIRED;
        Class<? extends Throwable>[] rollbackFor() default {};
    }
    static class BusinessException extends Exception { BusinessException(String m) { super(m); } }
    static class UnexpectedRollbackException extends RuntimeException { UnexpectedRollbackException(String m) { super(m); } }
    interface Body { void run() throws Throwable; }

    static class Tx { final int id; boolean rollbackOnly; final List<String> pending = new ArrayList<>(); Tx(int id) { this.id = id; } }

    static class TxManager {
        final List<String> committed = new ArrayList<>();
        Tx current;
        int next = 1;

        void write(String what) { if (current == null) committed.add(what); else current.pending.add(what); }   // no tx = auto-commit

        void execute(Transactional tx, Body body) throws Throwable {
            Prop p = tx.propagation();
            Tx outer = current;
            boolean owner;
            if (p == Prop.MANDATORY && outer == null) throw new IllegalStateException("no existing transaction");
            if (p == Prop.REQUIRED) { owner = outer == null; if (owner) current = new Tx(next++); }
            else if (p == Prop.REQUIRES_NEW) { owner = true; current = new Tx(next++); }
            else if (p == Prop.NOT_SUPPORTED) { owner = false; current = null; }
            else { owner = false; }                                           // SUPPORTS, MANDATORY: join if present
            Tx mine = current;
            try {
                body.run();
            } catch (Throwable t) {
                boolean rollbackRule = t instanceof RuntimeException || t instanceof Error
                        || Arrays.stream(tx.rollbackFor()).anyMatch(c -> c.isInstance(t));
                if (mine != null && rollbackRule) { if (owner) { /* rolled back below */ mine.pending.clear(); } else mine.rollbackOnly = true; }
                else if (mine != null && owner) committed.addAll(mine.pending);          // checked exception: commit
                current = outer;
                throw t;
            }
            if (mine != null && owner) {
                if (mine.rollbackOnly) { current = outer; throw new UnexpectedRollbackException("rollback-only"); }
                committed.addAll(mine.pending);
            }
            current = outer;
        }
    }

    interface Shop {
        void checkoutSelfAudit(boolean fail);
        void checkoutExternalAudit(boolean fail);
        void audit(String msg);
        void debitThenCheckedFailure() throws BusinessException;
        void debitThenCheckedFailureRollbackFor() throws BusinessException;
        void outerCatchesInner(boolean innerIsNew);
        void needsTx();
        void maybeTx();
        void outerWithNotSupported();
    }
    interface Audit { void audit(String msg); }
    interface Inner { void fail(); void failNew(); void nonTransactionalWrite(); }

    static class ShopImpl implements Shop {
        final TxManager tm; Audit auditBean; Inner inner; Shop selfProxy;
        ShopImpl(TxManager tm) { this.tm = tm; }
        @Transactional public void checkoutSelfAudit(boolean fail) { tm.write("order"); this.audit("self"); if (fail) throw new IllegalStateException("fail"); }
        @Transactional public void checkoutExternalAudit(boolean fail) { tm.write("order"); auditBean.audit("external"); if (fail) throw new IllegalStateException("fail"); }
        @Transactional(propagation = Prop.REQUIRES_NEW) public void audit(String msg) { tm.write("audit:" + msg); }
        @Transactional public void debitThenCheckedFailure() throws BusinessException { tm.write("debit"); throw new BusinessException("declined"); }
        @Transactional(rollbackFor = BusinessException.class) public void debitThenCheckedFailureRollbackFor() throws BusinessException { tm.write("debit"); throw new BusinessException("declined"); }
        @Transactional public void outerCatchesInner(boolean innerIsNew) {
            try { if (innerIsNew) inner.failNew(); else inner.fail(); } catch (RuntimeException swallowed) { /* outer carries on */ }
            tm.write("after");
        }
        @Transactional(propagation = Prop.MANDATORY) public void needsTx() { tm.write("mandatory"); }
        @Transactional(propagation = Prop.SUPPORTS) public void maybeTx() { tm.write("supports"); }
        @Transactional public void outerWithNotSupported() { tm.write("a"); inner.nonTransactionalWrite(); throw new IllegalStateException("outer fails"); }
    }
    static class AuditImpl implements Audit {
        final TxManager tm; AuditImpl(TxManager tm) { this.tm = tm; }
        @Transactional(propagation = Prop.REQUIRES_NEW) public void audit(String msg) { tm.write("audit:" + msg); }
    }
    static class InnerImpl implements Inner {
        final TxManager tm; InnerImpl(TxManager tm) { this.tm = tm; }
        @Transactional public void fail() { tm.write("inner"); throw new IllegalStateException("inner failed"); }
        @Transactional(propagation = Prop.REQUIRES_NEW) public void failNew() { tm.write("inner"); throw new IllegalStateException("inner failed"); }
        @Transactional(propagation = Prop.NOT_SUPPORTED) public void nonTransactionalWrite() { tm.write("b"); }
    }

    @SuppressWarnings("unchecked")
    static <T> T proxy(Class<T> api, Object target, TxManager tm) {       // what Spring's proxy does: advice around calls that CROSS it
        return (T) Proxy.newProxyInstance(api.getClassLoader(), new Class<?>[]{api}, (p, m, args) -> {
            Method impl = target.getClass().getMethod(m.getName(), m.getParameterTypes());
            Transactional tx = impl.getAnnotation(Transactional.class);
            Object[] box = new Object[1];
            Body body = () -> { try { box[0] = impl.invoke(target, args); } catch (InvocationTargetException e) { throw e.getCause(); } };
            if (tx == null) body.run(); else tm.execute(tx, body);
            return box[0];
        });
    }

    // ================================================================ pagination (REAL ALGORITHM)
    record Row(long id, long createdAt) {}
    static final Comparator<Row> ORDER = Comparator.comparingLong(Row::createdAt).thenComparingLong(Row::id);
    static List<Row> keyset(List<Row> all, Row after, int size) {
        return all.stream().sorted(ORDER)
                .filter(r -> after == null || r.createdAt() > after.createdAt() || (r.createdAt() == after.createdAt() && r.id() > after.id()))
                .limit(clamp(size)).toList();
    }
    static List<Row> naiveCursor(List<Row> all, long afterCreatedAt, int size) {   // the buggy version: timestamp only
        return all.stream().sorted(ORDER).filter(r -> r.createdAt() > afterCreatedAt).limit(size).toList();
    }
    static List<Row> offset(List<Row> all, int page, int size) {
        return all.stream().sorted(ORDER).skip((long) page * size).limit(size).toList();
    }
    static int clamp(int size) { return Math.max(1, Math.min(size, 100)); }
    static final Set<String> SORTABLE = Set.of("createdAt", "id");

    // ================================================================ token bucket (REAL ALGORITHM)
    static class TokenBucket {
        final double capacity, perSecond; final LongSupplier nanos; double tokens; long last;
        TokenBucket(double capacity, double perSecond, LongSupplier nanos) { this.capacity = capacity; this.perSecond = perSecond; this.nanos = nanos; tokens = capacity; last = nanos.getAsLong(); }
        boolean tryAcquire() {
            long now = nanos.getAsLong();
            tokens = Math.min(capacity, tokens + (now - last) / 1e9 * perSecond);
            last = now;
            if (tokens >= 1) { tokens -= 1; return true; }
            return false;
        }
        long retryAfterSeconds() { return (long) Math.ceil((1 - tokens) / perSecond); }
    }
    static final Pattern SAFE_ID = Pattern.compile("[A-Za-z0-9._-]{8,64}");
    static String correlationId(String incoming) { return incoming != null && SAFE_ID.matcher(incoming).matches() ? incoming : "gen-" + UUID.nameUUIDFromBytes(String.valueOf(incoming).getBytes()); }

    // ================================================================ HTTP semantics, validation, locking, N+1 (MODELS)
    record Response(int status, Object body) {}
    static class Api {
        final Map<String, String> prefs = new HashMap<>();
        final Map<Integer, Integer> counters = new HashMap<>(Map.of(1, 1));
        final List<String> orders = new ArrayList<>();
        final Map<String, Integer> idempotency = new HashMap<>();
        Response put(String key, String value) { boolean existed = prefs.containsKey(key); prefs.put(key, value); return new Response(existed ? 204 : 201, prefs.get(key)); }
        Response patchSet(int id, int v) { counters.put(id, v); return new Response(200, v); }
        Response patchAdd(int id, int delta) { counters.merge(id, delta, Integer::sum); return new Response(200, counters.get(id)); }
        Response post(String item) { orders.add(item); return new Response(201, orders.size()); }
        Response postWithKey(String key, String item) {
            Integer seen = idempotency.get(key);
            if (seen != null) return new Response(200, seen);
            Response r = post(item); idempotency.put(key, (Integer) r.body()); return r;
        }
        Response delete(String key) { return prefs.remove(key) != null ? new Response(204, null) : new Response(404, null); }
    }
    static class DuplicateKey extends RuntimeException {}
    static class Users {
        final Set<String> emails = new HashSet<>();
        boolean emailTaken(String e) { return emails.contains(e); }                        // the validator's check
        void insert(String e) { if (!emails.add(e)) throw new DuplicateKey(); }            // the unique constraint
    }
    static class OptimisticLockException extends RuntimeException {}
    static class Versioned {
        String value = "v0"; int version = 1;
        void updateIfVersion(int expected, String v) { if (version != expected) throw new OptimisticLockException(); value = v; version++; }
        void updateBlind(String v) { value = v; }
    }
    static int queries;
    record Author(int id) {}
    static List<Author> allAuthors(int n) { queries++; return java.util.stream.IntStream.range(0, n).mapToObj(Author::new).toList(); }
    static int booksOf(Author a) { queries++; return 3; }
    static int booksOfBatch(List<Author> as, int batch) { int total = 0; for (int i = 0; i < as.size(); i += batch) { queries++; total += Math.min(batch, as.size() - i) * 3; } return total; }

    public static void main(String[] args) throws Throwable {
        section("1. Q135 proxy and self-invocation (model)");
        TxManager tm = new TxManager();
        ShopImpl shopImpl = new ShopImpl(tm);
        Shop shop = proxy(Shop.class, shopImpl, tm);
        shopImpl.auditBean = proxy(Audit.class, new AuditImpl(tm), tm);
        shopImpl.inner = proxy(Inner.class, new InnerImpl(tm), tm);
        check("self-invocation: the outer rollback also discards the 'REQUIRES_NEW' audit", "IllegalStateException", thrown(() -> shop.checkoutSelfAudit(true)));
        check("... nothing was committed", List.of(), tm.committed);
        check("a second bean crosses the proxy, so its REQUIRES_NEW audit survives the outer rollback", "IllegalStateException", thrown(() -> shop.checkoutExternalAudit(true)));
        check("... only the audit committed", List.of("audit:external"), tm.committed);
        tm.committed.clear();
        shop.checkoutExternalAudit(false);
        check("success commits both, the audit first because it commits independently", List.of("audit:external", "order"), tm.committed);
        tm.committed.clear();
        shop.audit("direct");
        check("calling the method through the proxy gives it its own transaction", List.of("audit:direct"), tm.committed);

        section("2. Q136 propagation and Q138 rollback rules (model)");
        tm.committed.clear();
        check("MANDATORY with no transaction fails at once", "IllegalStateException", thrown(shop::needsTx));
        shop.maybeTx();
        check("SUPPORTS with no transaction runs non-transactionally (the write auto-commits)", List.of("supports"), List.copyOf(tm.committed));
        tm.committed.clear();
        check("NOT_SUPPORTED suspends the caller: its write commits even though the outer fails", "IllegalStateException", thrown(shop::outerWithNotSupported));
        check("... only the suspended write persisted", List.of("b"), tm.committed);
        tm.committed.clear();
        check("a checked exception does not roll back by default", "BusinessException", thrown(shop::debitThenCheckedFailure));
        check("... so the debit committed", List.of("debit"), tm.committed);
        tm.committed.clear();
        check("rollbackFor makes the checked exception roll back", "BusinessException", thrown(shop::debitThenCheckedFailureRollbackFor));
        check("... so nothing committed", List.of(), tm.committed);
        check("inner REQUIRED fails, outer catches it, outer commit fails", "UnexpectedRollbackException", thrown(() -> shop.outerCatchesInner(false)));
        check("... and nothing persisted", List.of(), tm.committed);
        shop.outerCatchesInner(true);
        check("inner REQUIRES_NEW rolls back alone, so the outer can carry on", List.of("after"), tm.committed);

        section("3. Q129 pagination (algorithm)");
        List<Row> rows = new ArrayList<>(List.of(new Row(1, 10), new Row(2, 10), new Row(3, 10), new Row(4, 20), new Row(5, 20), new Row(6, 30), new Row(7, 30)));
        check("timestamp-only cursor skips a row that shares the timestamp", List.of(4L, 5L), naiveCursor(rows, 10, 2).stream().map(Row::id).toList());
        List<Long> walked = new ArrayList<>();
        Row cursor = null;
        for (List<Row> page = keyset(rows, cursor, 2); !page.isEmpty(); page = keyset(rows, cursor, 2)) {
            page.forEach(r -> walked.add(r.id())); cursor = page.get(page.size() - 1);
        }
        check("a (createdAt,id) cursor visits every row exactly once", List.of(1L, 2L, 3L, 4L, 5L, 6L, 7L), walked);
        List<Row> firstPage = offset(rows, 0, 2);
        rows.add(new Row(0, 5));                                        // a new row sorts to the front between page loads
        check("offset paging after an insert repeats a row", List.of(2L, 3L), offset(rows, 1, 2).stream().map(Row::id).toList());
        check("keyset paging after the same insert does not", List.of(3L, 4L), keyset(rows, firstPage.get(1), 2).stream().map(Row::id).toList());
        check("page size is bounded", 100, clamp(10_000));
        check("page size has a floor", 1, clamp(0));
        check("only allowlisted sort fields are accepted", false, SORTABLE.contains("password; drop table"));

        section("4. Q134 rate limiting and correlation ids (algorithm)");
        long[] clock = {0};
        TokenBucket bucket = new TokenBucket(20, 5, () -> clock[0]);
        int burst = 0; while (bucket.tryAcquire()) burst++;
        check("an idle tenant can burst the full capacity", 20, burst);
        check("the 21st call is rejected", false, bucket.tryAcquire());
        check("Retry-After rounds up to whole seconds", 1L, bucket.retryAfterSeconds());
        clock[0] += 1_000_000_000L;
        int refilled = 0; while (bucket.tryAcquire()) refilled++;
        check("one second refills five tokens", 5, refilled);
        clock[0] += 60_000_000_000L;
        int afterIdle = 0; while (bucket.tryAcquire()) afterIdle++;
        check("a long idle period is capped at capacity, not 300 tokens", 20, afterIdle);
        int independent = 0;
        for (int replica = 0; replica < 10; replica++) { TokenBucket b = new TokenBucket(20, 5, () -> 0L); while (b.tryAcquire()) independent++; }
        check("ten replicas with independent buckets grant ten times the budget", 200, independent);
        check("a well-formed incoming id is kept", "req-12345678", correlationId("req-12345678"));
        check("an id with control characters is replaced", true, correlationId("abc\ndef\r\nINJECT").startsWith("gen-"));
        check("an oversized id is replaced", true, correlationId("x".repeat(5_000)).startsWith("gen-"));
        check("a missing id is generated", true, correlationId(null).startsWith("gen-"));

        section("5. Q128 HTTP method semantics (model)");
        Api api = new Api();
        api.put("locale", "en"); Response second = api.put("locale", "en");
        check("PUT twice leaves the same state", "en", api.prefs.get("locale"));
        check("... but the status can differ", 204, second.status());
        api.patchSet(1, 3); api.patchSet(1, 3);
        check("PATCH that sets a value is idempotent", 3, api.counters.get(1));
        api.patchAdd(1, 1); api.patchAdd(1, 1);
        check("PATCH that increments is not", 5, api.counters.get(1));
        api.post("book"); api.post("book");
        check("POST twice creates two orders", 2, api.orders.size());
        Api keyed = new Api();
        Response r1 = keyed.postWithKey("k-1", "book"), r2 = keyed.postWithKey("k-1", "book");
        check("an Idempotency-Key makes the retry create one order", 1, keyed.orders.size());
        check("... and return the original id", r1.body(), r2.body());
        check("DELETE first returns 204", 204, api.delete("locale").status());
        check("DELETE again returns 404 with the same end state", 404, api.delete("locale").status());

        section("6. Q131 validation and the unique constraint (model)");
        Users users = new Users();
        boolean aSeesFree = !users.emailTaken("a@x.io"), bSeesFree = !users.emailTaken("a@x.io");   // two requests validate before either inserts
        users.insert("a@x.io");
        check("both requests passed the validator's uniqueness check", true, aSeesFree && bSeesFree);
        check("only the database constraint rejects the second insert", "DuplicateKey", thrown(() -> users.insert("a@x.io")));

        section("7. Q139 optimistic locking and Q141 N+1 (model)");
        Versioned blind = new Versioned();
        blind.updateBlind("A"); blind.updateBlind("B");
        check("without a version the last writer silently wins", "B", blind.value);
        Versioned guarded = new Versioned();
        int readByA = guarded.version, readByB = guarded.version;
        guarded.updateIfVersion(readByA, "A");
        check("with a version the second writer is rejected", "OptimisticLockException", thrown(() -> guarded.updateIfVersion(readByB, "B")));
        check("... and the first write survives", "A", guarded.value);
        queries = 0; List<Author> authors = allAuthors(5); for (Author a : authors) booksOf(a);
        check("lazy loop issues 1 + N queries", 6, queries);
        queries = 0; booksOfBatch(allAuthors(5), 5);
        check("a fetch join or one batch issues 1 + 1", 2, queries);
        queries = 0; booksOfBatch(allAuthors(60), 25);
        check("a batch size of 25 for 60 authors issues 1 + 3", 4, queries);

        System.out.println("\nall " + checks + " checks passed");
    }
}
