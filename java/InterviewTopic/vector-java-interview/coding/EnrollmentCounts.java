import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

class EnrollmentCounts {
    record Completion(String tenant, String learner, String course) {}

    static Map<String, Integer> count(List<Completion> events) {
        Set<Completion> seen = new HashSet<>();
        Map<String, Integer> totals = new HashMap<>();
        for (Completion event : events) {
            if (seen.add(event)) {
                totals.merge(event.tenant(), 1, Integer::sum);
            }
        }
        return totals;
    }

    static void check(List<Completion> events, Map<String, Integer> expected) {
        var actual = count(events);
        if (!actual.equals(expected)) {
            throw new AssertionError("Expected " + expected + ", got " + actual);
        }
    }

    public static void main(String[] args) {
        var first = new Completion("north", "amy", "java");
        check(List.of(), Map.of());
        check(List.of(first, new Completion("north", "amy", "java")), Map.of("north", 1));
        check(List.of(first, new Completion("north", "amy", "sql")), Map.of("north", 2));
        check(List.of(first, first, new Completion("north", "ben", "java"),
                      new Completion("south", "amy", "java")), Map.of("north", 2, "south", 1));
        System.out.println("Four completion-count checks passed.");
    }
}
