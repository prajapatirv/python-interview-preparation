import java.math.BigDecimal;
import java.time.*;
import java.util.*;
import java.util.function.Function;
import java.util.stream.*;

/**
 * Exercises 9-16: collections, comparators, streams, immutability and Optional. Java 21: java CollectionsAndStreams.java
 */
public class CollectionsAndStreams {

    record Employee(int id, String name, String dept, int salary) {}
    record Order(String customer, BigDecimal amount, Instant placedAt) {}

    // 9. Rank employees by salary descending, then name ascending (deterministic ties).
    static List<Employee> ranked(List<Employee> list) {
        return list.stream()
                .sorted(Comparator.comparingInt(Employee::salary).reversed().thenComparing(Employee::name))
                .toList();
    }

    // 10. Top earner per department, deterministic on ties (lowest id wins).
    static Map<String, Employee> topPerDept(List<Employee> list) {
        return list.stream().collect(Collectors.toMap(Employee::dept, Function.identity(),
                BinaryOperator_.best(), TreeMap::new));
    }

    static class BinaryOperator_ {
        static java.util.function.BinaryOperator<Employee> best() {
            Comparator<Employee> c = Comparator.comparingInt(Employee::salary).thenComparing(Comparator.comparingInt(Employee::id).reversed());
            return (a, b) -> c.compare(a, b) >= 0 ? a : b;
        }
    }

    // 11. Second highest distinct salary overall.
    static OptionalInt secondHighest(List<Employee> list) {
        return list.stream().mapToInt(Employee::salary).distinct().boxed()
                .sorted(Comparator.reverseOrder()).skip(1).mapToInt(Integer::intValue).findFirst();
    }

    // 12. Group names by department, sorted names, departments sorted.
    static Map<String, List<String>> namesByDept(List<Employee> list) {
        return list.stream().collect(Collectors.groupingBy(Employee::dept, TreeMap::new,
                Collectors.collectingAndThen(Collectors.mapping(Employee::name, Collectors.toList()),
                        l -> l.stream().sorted().toList())));
    }

    // 13. Top three customers by total spend in the last 30 days, ties broken by customer name.
    static List<String> topCustomers(List<Order> orders, Clock clock) {
        Instant cutoff = clock.instant().minus(Duration.ofDays(30));
        Map<String, BigDecimal> totals = orders.stream().filter(o -> !o.placedAt().isBefore(cutoff))
                .collect(Collectors.groupingBy(Order::customer,
                        Collectors.reducing(BigDecimal.ZERO, Order::amount, BigDecimal::add)));
        return totals.entrySet().stream()
                .sorted(Map.Entry.<String, BigDecimal>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey()))
                .limit(3).map(Map.Entry::getKey).toList();
    }

    // 14. LRU cache with an access-ordered LinkedHashMap.
    static class Lru<K, V> extends LinkedHashMap<K, V> {
        private final int capacity;
        Lru(int capacity) { super(16, 0.75f, true); this.capacity = capacity; }
        @Override protected boolean removeEldestEntry(Map.Entry<K, V> eldest) { return size() > capacity; }
    }

    // 15. Immutable value with a defensive copy: mutating the source list must not change the record.
    record Course(String id, List<String> tags) {
        Course { tags = List.copyOf(tags); }
    }

    // 16. Optional chain: manager's city or "unknown", no null checks.
    record Address(String city) {}
    record Manager(Address address) {}
    record Staff(Manager manager) {}
    static String managerCity(Staff s) {
        return Optional.ofNullable(s).map(Staff::manager).map(Manager::address).map(Address::city).orElse("unknown");
    }

    static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError(name);
        System.out.println("ok   " + name);
    }

    public static void main(String[] args) {
        List<Employee> e = List.of(new Employee(1, "Zed", "ENG", 100), new Employee(2, "Amy", "ENG", 100),
                new Employee(3, "Bob", "OPS", 80), new Employee(4, "Cy", "OPS", 90));
        check(ranked(e).stream().map(Employee::name).toList().equals(List.of("Amy", "Zed", "Cy", "Bob")),
                "salary desc then name asc");
        Map<String, Employee> top = topPerDept(e);
        check(top.get("ENG").id() == 1 && top.get("OPS").id() == 4, "top per department, lowest id wins ties");
        check(secondHighest(e).getAsInt() == 90, "second highest distinct salary");
        check(secondHighest(List.of(new Employee(9, "Solo", "X", 5))).isEmpty(), "no second highest with one salary");
        check(namesByDept(e).toString().equals("{ENG=[Amy, Zed], OPS=[Bob, Cy]}"), "names grouped and sorted");

        Clock clock = Clock.fixed(Instant.parse("2026-12-15T00:00:00Z"), ZoneOffset.UTC);
        Instant recent = Instant.parse("2026-12-01T00:00:00Z");
        Instant old = Instant.parse("2026-10-01T00:00:00Z");
        List<Order> orders = List.of(new Order("b", new BigDecimal("50.00"), recent), new Order("a", new BigDecimal("50.00"), recent),
                new Order("c", new BigDecimal("10.00"), recent), new Order("d", new BigDecimal("5.00"), recent),
                new Order("z", new BigDecimal("999.00"), old));
        check(topCustomers(orders, clock).equals(List.of("a", "b", "c")), "top customers, ties by name, old orders ignored");

        Lru<String, Integer> lru = new Lru<>(2);
        lru.put("A", 1); lru.put("B", 2); lru.get("A"); lru.put("C", 3);
        check(new ArrayList<>(lru.keySet()).equals(List.of("A", "C")), "LRU evicts the least recently used key");

        List<String> source = new ArrayList<>(List.of("java", "spring"));
        Course c = new Course("c1", source);
        source.add("sql");
        boolean blocked;
        try { c.tags().add("x"); blocked = false; } catch (UnsupportedOperationException ex) { blocked = true; }
        check(c.tags().size() == 2 && blocked, "record copies and exposes an immutable list");

        check(managerCity(null).equals("unknown") && managerCity(new Staff(null)).equals("unknown")
                && managerCity(new Staff(new Manager(new Address("Pune")))).equals("Pune"), "Optional chain");
        System.out.println("All collection and stream exercises passed.");
    }
}
