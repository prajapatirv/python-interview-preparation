/*
 * 13 - Product deck pilot evidence: stream collectors, ordering, parallel safety and HashMap keys
 *
 * Run:  java 13_product_deck_pilot_streams_and_hashmap.java
 *
 * Interview angle: deep_dive/27 Q53, Q59, Q63, Q71, Q73, Q74 and Q81. Each answer states a behaviour
 * that is easy to get wrong: ties under maxBy, the first repeated versus the first non-repeating
 * character, duplicate keys and null values in toMap, forEachOrdered, a collector versus a shared
 * list under a parallel stream, and a HashMap key that changes after insertion. All of them are
 * asserted deterministically; nothing here depends on thread timing.
 */
import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class StreamsAndHashMap {

    static int checks = 0;
    static void section(String t) { System.out.println("\n=== " + t + " ==="); }
    static void check(String label, Object expected, Object actual) {
        checks++;
        if (!Objects.equals(expected, actual))
            throw new AssertionError(label + ": expected " + expected + " but got " + actual);
        System.out.println("  ok  " + label + " -> " + actual);
    }
    static String thrown(Runnable r) {
        try { r.run(); return "no exception"; } catch (RuntimeException e) { return e.getClass().getSimpleName(); }
    }

    record Employee(int id, String dept, long salary) {}
    record Item(String id, long revision, String payload) {}

    public static void main(String[] args) {
        section("1. Q53 highest paid per department: ties and Optional");
        List<Employee> staff = List.of(new Employee(1, "Eng", 100), new Employee(2, "Eng", 100),
                new Employee(3, "Eng", 90), new Employee(4, "Ops", 70));
        Comparator<Employee> bySalaryThenId = Comparator.comparingLong(Employee::salary).thenComparing(Employee::id);
        Map<String, Optional<Employee>> winner = staff.stream().collect(
                Collectors.groupingBy(Employee::dept, TreeMap::new, Collectors.maxBy(bySalaryThenId)));
        check("tie broken by the larger id", 2, winner.get("Eng").orElseThrow().id());
        check("reversing only the id comparison picks the smaller id", 1,
                staff.stream().filter(e -> e.dept().equals("Eng"))
                        .max(Comparator.comparingLong(Employee::salary).thenComparing(Comparator.comparingInt(Employee::id).reversed()))
                        .orElseThrow().id());
        check("a department with no employees is absent from the grouping", false, winner.containsKey("HR"));
        long top = staff.stream().filter(e -> e.dept().equals("Eng")).mapToLong(Employee::salary).max().orElseThrow();
        check("everyone tied for first: filter against the group maximum", List.of(1, 2),
                staff.stream().filter(e -> e.dept().equals("Eng") && e.salary() == top).map(Employee::id).toList());

        section("2. Q59 first non-repeating versus first repeated");
        check("swiss: first non-repeating is w", 'w', firstUnique("swiss"));
        check("abba: no non-repeating character", null, firstUnique("abba"));
        check("abba: first repeat detected while reading is b", 'b', firstRepeatWhileReading("abba"));
        check("abba: earliest position that eventually repeats is a", 'a', earliestThatRepeats("abba"));

        section("3. Q63 and Q71 toMap: duplicates, merge function, nulls");
        List<Item> items = List.of(new Item("7", 3, "old"), new Item("7", 5, "new"), new Item("8", 1, "x"));
        check("two-argument toMap throws on a duplicate key", "IllegalStateException",
                thrown(() -> items.stream().collect(Collectors.toMap(Item::id, Function.identity()))));
        Map<String, Item> latest = items.stream().collect(Collectors.toMap(Item::id, Function.identity(),
                BinaryOperator.maxBy(Comparator.comparingLong(Item::revision)), LinkedHashMap::new));
        check("merge keeps the newest revision", "new", latest.get("7").payload());
        check("fourth argument fixes iteration order", List.of("7", "8"), List.copyOf(latest.keySet()));
        check("groupingBy keeps every row for a key", 2, items.stream().collect(Collectors.groupingBy(Item::id)).get("7").size());
        check("a null value makes toMap fail", "NullPointerException",
                thrown(() -> Stream.of("a", "b").collect(Collectors.toMap(Function.identity(), s -> (String) null))));
        check("a plain HashMap accepts the same null", null, new HashMap<String, String>(Map.of("k", "v")) {{ put("n", null); }}.get("n"));
        BinaryOperator<Integer> subtract = (a, b) -> a - b;
        check("a subtract merge is not associative", false, subtract.apply(subtract.apply(10, 3), 2).equals(subtract.apply(10, subtract.apply(3, 2))));
        BinaryOperator<Integer> max = BinaryOperator.maxBy(Comparator.naturalOrder());
        check("max is associative", true, max.apply(max.apply(10, 3), 2).equals(max.apply(10, max.apply(3, 2))));

        section("4. Q73 encounter order");
        List<String> source = List.of("c", "a", "b", "d", "e", "f", "g", "h");
        check("ordered parallel collect to a list keeps encounter order", source,
                source.parallelStream().map(String::toString).collect(Collectors.toList()));
        List<String> seen = Collections.synchronizedList(new ArrayList<>());
        source.parallelStream().forEachOrdered(seen::add);
        check("forEachOrdered keeps encounter order in parallel", source, List.copyOf(seen));
        check("unordered() on a sequential list still returns the same sequence", source,
                source.stream().unordered().collect(Collectors.toList()));
        check("sorted with a total comparator is explicit order", List.of("a", "b", "c"),
                Stream.of("c", "a", "b").unordered().sorted().toList());

        section("5. Q74 parallel: a collector with isolated containers versus a shared list");
        List<Integer> numbers = IntStream.range(0, 10_000).boxed().toList();
        List<Integer> collected = numbers.parallelStream().map(n -> n * 2).collect(Collectors.toList());
        check("collector keeps all 10,000 results", 10_000, collected.size());
        check("collector keeps their order", numbers.stream().map(n -> n * 2).toList(), collected);
        check("an associative sum is the same in parallel", numbers.stream().mapToLong(n -> n).sum(),
                numbers.parallelStream().mapToLong(n -> n).sum());
        check("an isolated partial sum per worker is exact", 49_995_000L,
                numbers.parallelStream().collect(Collectors.summingLong(n -> n)));
        // A shared ArrayList under parallel forEach can lose or corrupt entries. That outcome is timing
        // dependent, so it is explained in the answer and deliberately not asserted here.

        section("6. Q81 mutable HashMap keys and the equals contract");
        class Customer {
            int email;
            Customer(int email) { this.email = email; }
            @Override public boolean equals(Object o) { return o instanceof Customer c && c.email == email; }
            @Override public int hashCode() { return email; }
        }
        Map<Customer, String> accounts = new HashMap<>();
        Customer key = new Customer(1);
        accounts.put(key, "gold");
        key.email = 2;                                          // the field that hashCode uses changes
        check("lookup with the very same object now misses", null, accounts.get(key));
        check("containsKey misses as well", false, accounts.containsKey(key));
        check("the entry is still counted", 1, accounts.size());
        key.email = 1;
        check("restoring the field makes it reachable again", "gold", accounts.get(key));
        check("a distinct but equal instance finds the entry", "gold", accounts.get(new Customer(1)));

        class SameHash {
            final String name;
            SameHash(String name) { this.name = name; }
            @Override public boolean equals(Object o) { return o instanceof SameHash s && s.name.equals(name); }
            @Override public int hashCode() { return 42; }      // legal, deliberately terrible
        }
        Map<SameHash, Integer> collide = new HashMap<>();
        for (int i = 0; i < 20; i++) collide.put(new SameHash("k" + i), i);
        check("20 unequal keys with one hash all coexist (equals is consulted)", 20, collide.size());
        check("each is still found", 13, collide.get(new SameHash("k13")));

        System.out.println("\nall " + checks + " checks passed");
    }

    static Character firstUnique(String text) {
        Map<Integer, Long> counts = text.codePoints().boxed().collect(
                Collectors.groupingBy(Function.identity(), LinkedHashMap::new, Collectors.counting()));
        return text.codePoints().filter(cp -> counts.get(cp) == 1L).mapToObj(cp -> (char) cp).findFirst().orElse(null);
    }

    static Character firstRepeatWhileReading(String text) {
        Set<Integer> seen = new HashSet<>();
        for (int cp : text.codePoints().toArray()) if (!seen.add(cp)) return (char) cp;
        return null;
    }

    static Character earliestThatRepeats(String text) {
        Map<Integer, Long> counts = text.codePoints().boxed().collect(
                Collectors.groupingBy(Function.identity(), Collectors.counting()));
        return text.codePoints().filter(cp -> counts.get(cp) > 1L).mapToObj(cp -> (char) cp).findFirst().orElse(null);
    }
}
