/*
 * 12 - Product deck pilot evidence: Kadane, prefix sums, sliding window, two pointers
 *
 * Run:  java 12_product_deck_pilot_windows_and_prefix.java
 *
 * Interview angle: deep_dive/26 Q2, Q3, Q6, Q10 and Q21. The answers quote worked traces ([-2,3,-4],
 * [1,-1,1], "abba", [3,0,2,0,4]); each trace is asserted here, together with the inputs that break
 * the usual first attempt: all-negative arrays, negatives in a prefix-sum problem, a window that must
 * not move left, an empty array and zeros.
 */
import java.util.*;

class WindowsAndPrefix {

    static int checks = 0;
    static void section(String t) { System.out.println("\n=== " + t + " ==="); }
    static void check(String label, Object expected, Object actual) {
        checks++;
        if (!Objects.equals(expected, actual))
            throw new AssertionError(label + ": expected " + expected + " but got " + actual);
        System.out.println("  ok  " + label + " -> " + actual);
    }

    // ---- Q2: Kadane, max product, one stock trade ------------------------------------------------
    static long maxSubarraySum(int[] a) {
        long best = a[0], endingHere = a[0];                   // seeded from a[0]: all-negative input works
        for (int i = 1; i < a.length; i++) {
            endingHere = Math.max(a[i], endingHere + a[i]);
            best = Math.max(best, endingHere);
        }
        return best;
    }

    static long maxProductSubarray(int[] a) {
        long max = a[0], min = a[0], best = a[0];
        for (int i = 1; i < a.length; i++) {
            long x = a[i];
            long hi = Math.max(x, Math.max(max * x, min * x)); // a negative x swaps the roles of max and min
            long lo = Math.min(x, Math.min(max * x, min * x));
            max = hi; min = lo;
            best = Math.max(best, max);
        }
        return best;
    }

    static int bestTrade(int[] prices) {
        int cheapest = Integer.MAX_VALUE, profit = 0;          // 0 = abstaining is allowed
        for (int p : prices) {
            cheapest = Math.min(cheapest, p);
            profit = Math.max(profit, p - cheapest);
        }
        return profit;
    }

    // ---- Q3: stable zero compaction, product except self -----------------------------------------
    static int[] moveZeroes(int[] a) {
        int[] out = a.clone();
        int write = 0;
        for (int x : out) if (x != 0) out[write++] = x;
        while (write < out.length) out[write++] = 0;
        return out;
    }

    static int[] productExceptSelf(int[] a) {
        int[] out = new int[a.length];
        int prefix = 1;
        for (int i = 0; i < a.length; i++) { out[i] = prefix; prefix *= a[i]; }
        int suffix = 1;
        for (int i = a.length - 1; i >= 0; i--) { out[i] *= suffix; suffix *= a[i]; }
        return out;
    }

    // ---- Q6: prefix-sum count, longest, fixed window ---------------------------------------------
    static long countTarget(int[] values, long target) {
        Map<Long, Long> counts = new HashMap<>();
        counts.put(0L, 1L);
        long prefix = 0, matches = 0;
        for (int x : values) {
            prefix += x;
            matches += counts.getOrDefault(prefix - target, 0L);
            counts.merge(prefix, 1L, Long::sum);
        }
        return matches;
    }

    static int longestTarget(int[] values, long target) {
        Map<Long, Integer> earliest = new HashMap<>();
        earliest.put(0L, -1);                                  // empty prefix sits before index 0
        long prefix = 0;
        int best = 0;
        for (int i = 0; i < values.length; i++) {
            prefix += values[i];
            Integer start = earliest.get(prefix - target);
            if (start != null) best = Math.max(best, i - start);
            earliest.putIfAbsent(prefix, i);                   // keep the EARLIEST index, never overwrite
        }
        return best;
    }

    static long maxFixedWindow(int[] a, int width) {
        if (width < 1 || width > a.length) throw new IllegalArgumentException("width must be in 1..n");
        long sum = 0;
        for (int i = 0; i < width; i++) sum += a[i];
        long best = sum;
        for (int i = width; i < a.length; i++) { sum += a[i] - a[i - width]; best = Math.max(best, sum); }
        return best;
    }

    // ---- Q10: longest substring without repeats --------------------------------------------------
    static int longestUnique(String text) {
        int[] chars = text.codePoints().toArray();
        Map<Integer, Integer> last = new HashMap<>();
        int left = 0, best = 0;
        for (int right = 0; right < chars.length; right++) {
            Integer previous = last.put(chars[right], right);
            if (previous != null) left = Math.max(left, previous + 1);   // never move left backwards
            best = Math.max(best, right - left + 1);
        }
        return best;
    }

    // ---- Q21: container and trapped water --------------------------------------------------------
    static long maxArea(int[] h) {
        int l = 0, r = h.length - 1;
        long best = 0;
        while (l < r) {
            best = Math.max(best, (long) (r - l) * Math.min(h[l], h[r]));
            if (h[l] < h[r]) l++; else r--;                    // move the shorter wall
        }
        return best;
    }

    static long trapped(int[] h) {
        int l = 0, r = h.length - 1, leftMax = 0, rightMax = 0;
        long water = 0;
        while (l < r) {
            if (h[l] < h[r]) { leftMax = Math.max(leftMax, h[l]); water += leftMax - h[l]; l++; }
            else { rightMax = Math.max(rightMax, h[r]); water += rightMax - h[r]; r--; }
        }
        return water;
    }

    public static void main(String[] args) {
        section("1. Q2 maximum sum, maximum product, one stock trade");
        check("sum [-2,1,-3,4,-1,2,1,-5,4]", 6L, maxSubarraySum(new int[]{-2, 1, -3, 4, -1, 2, 1, -5, 4}));
        check("sum all negative [-3,-1,-2] is -1, not 0", -1L, maxSubarraySum(new int[]{-3, -1, -2}));
        check("product [-2,3,-4] is 24 (two negatives)", 24L, maxProductSubarray(new int[]{-2, 3, -4}));
        check("product [2,3,-2,4] is 6", 6L, maxProductSubarray(new int[]{2, 3, -2, 4}));
        check("product [-2,0,-1] is 0 (a zero resets)", 0L, maxProductSubarray(new int[]{-2, 0, -1}));
        check("product single [-5]", -5L, maxProductSubarray(new int[]{-5}));
        check("trade [7,1,5,3,6] is 5", 5, bestTrade(new int[]{7, 1, 5, 3, 6}));
        check("trade falling market is 0", 0, bestTrade(new int[]{5, 4, 3}));

        section("2. Q3 compaction and product except self");
        check("move zeroes [0,4,0,2]", List.of(4, 2, 0, 0), Arrays.stream(moveZeroes(new int[]{0, 4, 0, 2})).boxed().toList());
        check("product except self [2,0,3] is [0,6,0]", List.of(0, 6, 0), Arrays.stream(productExceptSelf(new int[]{2, 0, 3})).boxed().toList());
        check("product except self [1,2,3,4]", List.of(24, 12, 8, 6), Arrays.stream(productExceptSelf(new int[]{1, 2, 3, 4})).boxed().toList());
        check("product except self two zeros", List.of(0, 0, 0), Arrays.stream(productExceptSelf(new int[]{0, 0, 3})).boxed().toList());

        section("3. Q6 prefix sums with negatives");
        check("count [1,-1,1] target 1 is 3", 3L, countTarget(new int[]{1, -1, 1}, 1));
        check("count counts overlapping zero-sum runs [0,0,0] target 0 is 6", 6L, countTarget(new int[]{0, 0, 0}, 0));
        check("longest [1,-1,1] target 1 is 3", 3, longestTarget(new int[]{1, -1, 1}, 1));
        check("longest with negatives [1,-1,5,-2,3] target 3 is 4", 4, longestTarget(new int[]{1, -1, 5, -2, 3}, 3));
        check("longest none is 0", 0, longestTarget(new int[]{1, 2}, 10));
        check("fixed window width 2 on [1,-1,1]", 0L, maxFixedWindow(new int[]{1, -1, 1}, 2));
        check("fixed window [1,4,2,10,2,3,1,0,20] width 4", 24L, maxFixedWindow(new int[]{1, 4, 2, 10, 2, 3, 1, 0, 20}, 4));
        try { maxFixedWindow(new int[]{1, 2}, 3); check("width beyond n is rejected", true, false); }
        catch (IllegalArgumentException e) { check("width beyond n is rejected", "width must be in 1..n", e.getMessage()); }

        section("4. Q10 longest unique substring");
        check("abba is 2, not 3", 2, longestUnique("abba"));
        check("abcabcbb is 3", 3, longestUnique("abcabcbb"));
        check("empty string is 0", 0, longestUnique(""));
        check("all same is 1", 1, longestUnique("bbbb"));
        check("supplementary code points count once each", 2, longestUnique("😀😁😀"));

        section("5. Q21 container and trapped rainwater");
        check("container [1,8,6,2,5,4,8,3,7] is 49", 49L, maxArea(new int[]{1, 8, 6, 2, 5, 4, 8, 3, 7}));
        check("container [1,1] is 1", 1L, maxArea(new int[]{1, 1}));
        check("rain [3,0,2,0,4] is 7", 7L, trapped(new int[]{3, 0, 2, 0, 4}));
        check("rain [0,1,0,2,1,0,1,3,2,1,2,1] is 6", 6L, trapped(new int[]{0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1}));
        check("rain on a ramp is 0", 0L, trapped(new int[]{1, 2, 3}));

        System.out.println("\nall " + checks + " checks passed");
    }
}
