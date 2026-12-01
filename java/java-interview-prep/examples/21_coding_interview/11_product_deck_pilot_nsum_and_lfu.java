/*
 * 11 - Product deck pilot evidence: Two Sum, 3Sum, 4Sum and an O(1) LFU cache
 *
 * Run:  java 11_product_deck_pilot_nsum_and_lfu.java
 *
 * Interview angle: deep_dive/26 Q1 ("Two Sum; 3Sum; 4Sum") and Q20 ("LRU; LFU"). Each card promises
 * several variants, so each variant is asserted on the inputs that break naive answers: duplicate
 * values, the same index used twice, int overflow, capacity zero and frequency ties.
 */
import java.util.*;

class NSumAndLfu {

    static int checks = 0;
    static void section(String t) { System.out.println("\n=== " + t + " ==="); }
    static void check(String label, Object expected, Object actual) {
        checks++;
        if (!Objects.equals(expected, actual))
            throw new AssertionError(label + ": expected " + expected + " but got " + actual);
        System.out.println("  ok  " + label + " -> " + actual);
    }

    // ---- 1. Two Sum (unsorted, indices) -------------------------------------------------------
    static int[] twoSum(int[] values, long target) {
        Map<Long, Integer> earlier = new HashMap<>();
        for (int i = 0; i < values.length; i++) {
            Integer partner = earlier.get(target - values[i]);   // look up BEFORE storing: no self-pairing
            if (partner != null) return new int[]{partner, i};
            earlier.put((long) values[i], i);
        }
        return new int[0];
    }

    // ---- 2. 3Sum and 4Sum: sort, fix leading values, move two ends, skip equal values ---------
    static List<List<Integer>> threeSum(int[] input, long target) {
        return kSum(input, target, 3);
    }

    static List<List<Integer>> fourSum(int[] input, long target) {
        return kSum(input, target, 4);
    }

    static List<List<Integer>> kSum(int[] input, long target, int k) {
        int[] a = input.clone();
        Arrays.sort(a);
        List<List<Integer>> out = new ArrayList<>();
        collect(a, 0, k, target, new ArrayDeque<>(), out);
        return out;
    }

    private static void collect(int[] a, int start, int k, long target, Deque<Integer> chosen, List<List<Integer>> out) {
        if (k == 2) {
            int lo = start, hi = a.length - 1;
            while (lo < hi) {
                long sum = (long) a[lo] + a[hi];                 // long: two ints can overflow
                if (sum < target) lo++;
                else if (sum > target) hi--;
                else {
                    List<Integer> tuple = new ArrayList<>(chosen);
                    tuple.add(a[lo]); tuple.add(a[hi]);
                    out.add(tuple);
                    int left = a[lo], right = a[hi];
                    while (lo < hi && a[lo] == left) lo++;       // skip duplicates on both ends
                    while (lo < hi && a[hi] == right) hi--;
                }
            }
            return;
        }
        for (int i = start; i < a.length - k + 1; i++) {
            if (i > start && a[i] == a[i - 1]) continue;         // skip a repeated leading value
            chosen.addLast(a[i]);
            collect(a, i + 1, k - 1, target - a[i], chosen, out);
            chosen.removeLast();
        }
    }

    // ---- 3. LFU cache: key -> node, frequency -> LRU-ordered bucket, tracked minimum -----------
    static class LfuCache<K, V> {
        private static final class Entry<V> { V value; int freq = 1; Entry(V v) { value = v; } }
        private final int capacity;
        private final Map<K, Entry<V>> entries = new HashMap<>();
        private final Map<Integer, LinkedHashSet<K>> buckets = new HashMap<>();
        private int minFreq = 0;

        LfuCache(int capacity) { this.capacity = capacity; }

        V get(K key) {
            Entry<V> e = entries.get(key);
            if (e == null) return null;
            touch(key, e);
            return e.value;
        }

        void put(K key, V value) {
            if (capacity <= 0) return;
            Entry<V> e = entries.get(key);
            if (e != null) { e.value = value; touch(key, e); return; }
            if (entries.size() == capacity) {
                LinkedHashSet<K> lowest = buckets.get(minFreq);
                K victim = lowest.iterator().next();              // oldest within the lowest frequency
                lowest.remove(victim);
                if (lowest.isEmpty()) buckets.remove(minFreq);
                entries.remove(victim);
            }
            entries.put(key, new Entry<>(value));
            buckets.computeIfAbsent(1, f -> new LinkedHashSet<>()).add(key);
            minFreq = 1;                                          // a new key always resets the minimum
        }

        private void touch(K key, Entry<V> e) {
            LinkedHashSet<K> old = buckets.get(e.freq);
            old.remove(key);
            if (old.isEmpty()) {
                buckets.remove(e.freq);
                if (minFreq == e.freq) minFreq++;                 // the minimum bucket emptied: it moves up
            }
            e.freq++;
            buckets.computeIfAbsent(e.freq, f -> new LinkedHashSet<>()).add(key);
        }
    }

    public static void main(String[] args) {
        section("1. Two Sum: distinct indices, duplicates, overflow");
        check("[2,7,11] target 9", List.of(0, 1), Arrays.stream(twoSum(new int[]{2, 7, 11}, 9)).boxed().toList());
        check("[3,3] target 6 uses two positions", List.of(0, 1), Arrays.stream(twoSum(new int[]{3, 3}, 6)).boxed().toList());
        check("[3] target 6 must not pair 3 with itself", 0, twoSum(new int[]{3}, 6).length);
        check("MAX+MAX does not overflow", List.of(0, 1),
                Arrays.stream(twoSum(new int[]{Integer.MAX_VALUE, Integer.MAX_VALUE}, 2L * Integer.MAX_VALUE)).boxed().toList());

        section("2. 3Sum: unique value triples");
        check("classic", List.of(List.of(-1, -1, 2), List.of(-1, 0, 1)), threeSum(new int[]{-1, 0, 1, 2, -1, -4}, 0));
        check("sorted [-2,0,0,2,2]", List.of(List.of(-2, 0, 2)), threeSum(new int[]{-2, 0, 0, 2, 2}, 0));
        check("four zeros: one value triple, not four", List.of(List.of(0, 0, 0)), threeSum(new int[]{0, 0, 0, 0}, 0));
        check("fewer than three values", List.of(), threeSum(new int[]{0, 0}, 0));
        check("overflow-prone ints", List.of(), threeSum(new int[]{Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE}, 0));

        section("3. 4Sum: unique value quadruples");
        check("classic", List.of(List.of(-2, -1, 1, 2), List.of(-2, 0, 0, 2), List.of(-1, 0, 0, 1)),
                fourSum(new int[]{1, 0, -1, 0, -2, 2}, 0));
        check("five 2s target 8", List.of(List.of(2, 2, 2, 2)), fourSum(new int[]{2, 2, 2, 2, 2}, 8));
        check("four MAX values need long arithmetic", List.of(List.of(Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE)),
                fourSum(new int[]{Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE}, 4L * Integer.MAX_VALUE));

        section("4. LFU cache: frequency, ties, capacity zero");
        LfuCache<String, Integer> lfu = new LfuCache<>(2);
        lfu.put("A", 1); lfu.put("B", 2);
        check("get A raises its frequency", 1, lfu.get("A"));
        lfu.put("C", 3);                                          // B (freq 1) is evicted, not A (freq 2)
        check("B evicted, not the more-used A", null, lfu.get("B"));
        check("C is readable", 3, lfu.get("C"));                  // now A and C both have frequency 2; A is older
        lfu.put("D", 4);
        check("tie on frequency evicts the least recent (A)", null, lfu.get("A"));
        check("C survives the tie", 3, lfu.get("C"));
        check("D present", 4, lfu.get("D"));

        LfuCache<String, Integer> overwrite = new LfuCache<>(2);
        overwrite.put("X", 1); overwrite.put("Y", 2);
        overwrite.put("X", 10);                                   // update counts as a use
        overwrite.put("Z", 3);                                    // evicts Y
        check("overwrite counts as use", null, overwrite.get("Y"));
        check("overwritten value", 10, overwrite.get("X"));

        LfuCache<String, Integer> zero = new LfuCache<>(0);
        zero.put("A", 1);
        check("capacity zero stores nothing", null, zero.get("A"));

        System.out.println("\nall " + checks + " checks passed");
    }
}
