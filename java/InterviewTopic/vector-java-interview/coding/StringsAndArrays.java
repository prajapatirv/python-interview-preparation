import java.util.*;
import java.util.stream.*;

/**
 * Exercises 2-8: strings and arrays. Java 21: java StringsAndArrays.java
 * Problem statements are in the comments above each method; solutions and checks follow.
 */
public class StringsAndArrays {

    // 2. First non-repeated character. Return empty if none. O(n) time, O(k) space.
    static Optional<Character> firstNonRepeated(String s) {
        Map<Character, Integer> counts = new LinkedHashMap<>();
        for (char c : s.toCharArray()) counts.merge(c, 1, Integer::sum);
        return counts.entrySet().stream().filter(e -> e.getValue() == 1).map(Map.Entry::getKey).findFirst();
    }

    // 3. Duplicate characters with counts, ignoring case, in first-seen order.
    static Map<Character, Long> duplicates(String s) {
        return s.toLowerCase().chars().mapToObj(c -> (char) c)
                .collect(Collectors.groupingBy(c -> c, LinkedHashMap::new, Collectors.counting()))
                .entrySet().stream().filter(e -> e.getValue() > 1)
                .collect(Collectors.toMap(Map.Entry::getKey, Map.Entry::getValue, (a, b) -> a, LinkedHashMap::new));
    }

    // 4. Palindrome ignoring case and non-alphanumerics, two pointers, O(n) time, O(1) space.
    static boolean isPalindrome(String s) {
        int i = 0, j = s.length() - 1;
        while (i < j) {
            while (i < j && !Character.isLetterOrDigit(s.charAt(i))) i++;
            while (i < j && !Character.isLetterOrDigit(s.charAt(j))) j--;
            if (Character.toLowerCase(s.charAt(i++)) != Character.toLowerCase(s.charAt(j--))) return false;
        }
        return true;
    }

    // 5. Anagram check by counting letters; unicode-safe for BMP characters.
    static boolean isAnagram(String a, String b) {
        if (a.length() != b.length()) return false;
        Map<Character, Integer> m = new HashMap<>();
        for (char c : a.toCharArray()) m.merge(c, 1, Integer::sum);
        for (char c : b.toCharArray()) {
            Integer left = m.merge(c, -1, Integer::sum);
            if (left < 0) return false;
        }
        return true;
    }

    // 6. Two-sum: indices of two numbers adding to target, one pass with a map, O(n).
    static int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            Integer j = seen.get(target - nums[i]);
            if (j != null) return new int[]{j, i};
            seen.put(nums[i], i);
        }
        return new int[0];
    }

    // 7. Merge two sorted arrays into one sorted array, O(n + m).
    static int[] merge(int[] a, int[] b) {
        int[] out = new int[a.length + b.length];
        int i = 0, j = 0, k = 0;
        while (i < a.length && j < b.length) out[k++] = a[i] <= b[j] ? a[i++] : b[j++];
        while (i < a.length) out[k++] = a[i++];
        while (j < b.length) out[k++] = b[j++];
        return out;
    }

    // 8. Binary search with the overflow-safe midpoint; returns index or -(insertion point) - 1.
    static int binarySearch(int[] sorted, int key) {
        int lo = 0, hi = sorted.length - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            if (sorted[mid] < key) lo = mid + 1;
            else if (sorted[mid] > key) hi = mid - 1;
            else return mid;
        }
        return -(lo + 1);
    }

    static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError(name);
        System.out.println("ok   " + name);
    }

    public static void main(String[] args) {
        check(firstNonRepeated("swiss").equals(Optional.of('w')), "first non-repeated in swiss is w");
        check(firstNonRepeated("aabb").isEmpty(), "no non-repeated character");
        check(duplicates("Programming").toString().equals("{r=2, g=2, m=2}"), "duplicates in Programming");
        check(isPalindrome("A man, a plan, a canal: Panama"), "palindrome with punctuation");
        check(!isPalindrome("course"), "non palindrome");
        check(isAnagram("listen", "silent") && !isAnagram("abc", "abd"), "anagram checks");
        check(Arrays.equals(twoSum(new int[]{2, 7, 11, 15}, 9), new int[]{0, 1}), "two sum");
        check(Arrays.equals(merge(new int[]{1, 4, 9}, new int[]{2, 3, 10}), new int[]{1, 2, 3, 4, 9, 10}), "merge sorted");
        check(binarySearch(new int[]{1, 3, 5, 7}, 5) == 2 && binarySearch(new int[]{1, 3, 5, 7}, 4) == -3,
                "binary search hit and miss");
        System.out.println("All string and array exercises passed.");
    }
}
