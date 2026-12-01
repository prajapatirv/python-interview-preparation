# Coding problems and algorithm reasoning

Questions 1–51 from the [Product Java Backend Expanded Question Bank](../../InterviewTopic/Product_Java_Backend_Expanded_Question_Bank.pdf), documented by @lowkey.unhandled. Question numbers follow the source PDF.

### Trace a prefix-sum count

For [1, −1, 1] and target 1 the running sums are 1, 0 and 1. The matching earlier-prefix counts are 1, 0 and 2. The third step counts both the final element and the entire array.

```java
static long countSubarrays(int[] values, long target) {
    Map<Long, Long> frequencies = new HashMap<>();
    frequencies.put(0L, 1L);
    long sum = 0;
    long count = 0;
    for (int value : values) {
        sum += value;
        count += frequencies.getOrDefault(sum - target, 0L);
        frequencies.merge(sum, 1L, Long::sum);
    }
    return count;
}
```

Practice by replacing frequency with earliest index for Q6. Explain why overwriting the earliest index can shorten the answer.

## DSA — Topic-wise coding questions / Arrays & Matrices

### Q1 [mid] Two Sum; 3Sum; 4Sum; pair with target sum.
qid: 0c1f6b84e87a
objective: coding

**60-second answer**

For unsorted Two Sum, scan left to right. Look up target minus the current value before storing its index, so [3,3] can use two different positions. Expected time and space are O(n). For unique triples or quadruples, sort, fix one or two leading positions, then move the ends of the remaining range according to the sum. Skip equal values at each choice and use long arithmetic. Time is O(n²) or O(n³), respectively.

**The concepts in practice**

With target 9 and input [2,7,11], visiting 2 records index 0. At 7 the missing value is 2, so return indices (0,1). For 3Sum on sorted [-2,0,0,2,2], fix −2 and compare the endpoints 0 and 2. Emit one triple, skip equal endpoints, and move on. Sorting makes the direction of the next pointer movement provable.

**Java example**

```java
static int[] twoSum(int[] values, int target) {
    Map<Long, Integer> earlier = new HashMap<>();
    for (int i = 0; i < values.length; i++) {
        Integer partner = earlier.get((long) target - values[i]);
        if (partner != null) {
            return new int[]{partner, i};
        }
        earlier.put((long) values[i], i);
    }
    return new int[0];
}
```

**Interview follow-up**

What if the caller requires original indices? Sorting values alone loses them. Sort (value,index) pairs or use the original hash scan for Two Sum. Clarify whether all index combinations or only unique value tuples count; four zeros have four index triples but only one distinct value triple.

Runnable evidence:

[examples/21_coding_interview/11_product_deck_pilot_nsum_and_lfu.java](../examples/21_coding_interview/11_product_deck_pilot_nsum_and_lfu.java) asserts Two Sum (a single 3 must not pair with itself, [3,3] uses two positions, MAX+MAX does not overflow), 3Sum (four zeros give one value triple) and 4Sum (five 2s give one quadruple, four MAX values need long arithmetic). Generalise 3Sum and 4Sum with one recursive k-sum: sort, fix a leading value, skip repeats, and finish with the two-pointer scan.

### Q2 [mid] Maximum subarray sum; maximum product subarray; best time to buy and sell stock.
qid: 2bc10c03d811
objective: coding

**60-second answer**

For maximum sum, keep the best sum ending here by choosing between x and previous+x. Initialize from the first element so an all-negative input works. For maximum product, carry both previous extremes because a negative multiplier swaps their roles. For one stock transaction, record the cheapest earlier price and maximize today's price minus that minimum. Each scan takes O(n) time and constant space.

**The concepts in practice**

Trace [-2,3,-4]. The best sum ending at each position is −2, 3, −1. The best product ending at 3 is 3 and the worst is −6. Multiplying the worst by −4 creates 24, explaining why a single product accumulator fails. For prices [7,1,5,3,6], the cheapest earlier price is 1 when the price reaches 6, so profit is 5.

**Interview follow-up**

Can you return the chosen interval? Record a candidate start whenever restarting at the current element and copy both endpoints when the global best improves. Clarify whether a stock trade is optional; a strictly falling market yields zero if abstaining is allowed.

Runnable evidence: [the runnable check](../examples/21_coding_interview/12_product_deck_pilot_windows_and_prefix.java) asserts the traces above plus an all-negative array (the answer is -1, not 0), a zero that resets the product, and a falling market.

### Q3 [mid] Move zeroes; rotate array; product of array except self.
qid: 9a910cbb7716
objective: coding

**60-second answer**

Compact nonzero values to a write index, then fill the remaining slots with zeros. This preserves relative order. Rotate right by reversing the whole array and then the first k and remaining n−k elements, reducing k modulo n after checking for an empty array. For products, write prefix products into the output and multiply by a running suffix on the reverse pass. This handles zeros without division. Each takes O(n) time.

**The concepts in practice**

On [0,4,0,2], the write index advances only at 4 and 2; writing zeros from index 2 yields [4,2,0,0]. Rotating [1,2,3,4,5] right twice gives [4,5,1,2,3]. For [2,0,3], prefix products before each element are [1,2,0]; multiplying by suffix products [0,3,1] gives [0,6,0].

**Interview follow-up**

Why are the first prefix and last suffix one? They represent empty products. With two zeros every output is zero. Ask whether inputs can be mutated and whether intermediate products fit the required type even if the final output does.

Runnable evidence: [the runnable check](../examples/21_coding_interview/12_product_deck_pilot_windows_and_prefix.java) asserts compaction and product-except-self with one and two zeros.

### Q4 [mid] Merge sorted arrays; remove duplicates in-place; sort 0s, 1s and 2s.
qid: 2bbc6b1bc9e4
objective: coding

**60-second answer**

With spare capacity at the end of the first sorted array, merge backward from the two largest unread values so writes cannot overwrite unread input. Deduplicate sorted data by writing only values different from the last accepted value. For three colors maintain low, current and high boundaries. After swapping a 2 to high, examine the incoming value before advancing. All three run in linear time.

**The concepts in practice**

Merge [1,4,_,_] and [2,3] by writing 4 into the last slot, then 3 and 2. Writing forward would overwrite 4 before consuming it. To deduplicate [1,1,3], the invariant is that the prefix before write contains exactly the distinct processed values. For colors [2,0,1], swapping the first 2 with the final 1 brings an unclassified 1 into the current slot.

**Interview follow-up**

If data is unsorted, adjacent comparison cannot establish uniqueness. Either sort and sacrifice order or spend space on a seen set. Ask whether entries are plain color values or records requiring stable order; the three-way swap can reorder equal records.

### Q5 [mid] Find missing number; find duplicate number; find all disappeared numbers.
qid: da1f2ebad078
objective: coding

**60-second answer**

For distinct values drawn from 0..n, XOR all indices, n, and values to cancel matched pairs. For n+1 entries in 1..n with one repeated value, treat values as next indices and use Floyd's cycle entrance algorithm. For all missing values in 1..n, negate the slot at abs(value)−1 and return positive slots plus one. The last method mutates input. All take O(n) time.

**The concepts in practice**

For [3,0,1], XOR against 0..3 cancels everything except 2. For [1,3,4,2,2], following values as pointers reaches the cycle 2→4→2. Its entrance has multiple incoming paths and identifies the duplicate under the stated constraints. In [4,3,2,7,8,2,3,1], slots 5 and 6 in one-based numbering never get marked.

**Interview follow-up**

Why clarify the range first? A zero in the marking variant produces index −1, and values exceeding n break pointer traversal. If the array is read-only and duplicates are unrestricted, use a frequency map and state the O(n) space trade-off.

### Q6 [mid] Subarray sum equals K; longest subarray with given sum; maximum sum of fixed-size window.
qid: b4644cb4606f
objective: coding

**60-second answer**

Seed prefix sum zero with frequency one. At running sum s, add freq[s−k] to the count before recording s. To maximize length, store only the earliest index for each sum, seeded with index −1. Negative values work because the argument uses prefix differences. For a fixed width, roll the sum by subtracting the outgoing value and adding the incoming one. Reject widths outside 1..n.

**The concepts in practice**

For [1,−1,1] and target 1, prefix sums including the empty prefix are [0,1,0,1]. At the last index there are two earlier zeros, hence two new matching intervals and three overall. For longest length, keep the initial zero at index −1 so the last prefix yields length three. For a fixed width of two, both windows sum to zero.

**Java example**

```java
static long countTarget(int[] values, long target) {
    Map<Long, Long> counts = new HashMap<>();
    counts.put(0L, 1L);
    long prefix = 0;
    long matches = 0;
    for (int x : values) {
        prefix += x;
        matches += counts.getOrDefault(prefix - target, 0L);
        counts.merge(prefix, 1L, Long::sum);
    }
    return matches;
}
```

**Interview follow-up**

Why does a conventional shrinking window fail? With negative values the sum can fall when you extend it, so shrinking as soon as it exceeds the target can discard a future solution. Test an all-negative fixed-width input to catch an incorrectly zero-initialized maximum.

Runnable evidence: [the runnable check](../examples/21_coding_interview/12_product_deck_pilot_windows_and_prefix.java) asserts the count, the longest length with negatives, overlapping zero-sum runs ([0,0,0] target 0 gives 6), and rejection of a width outside 1..n.

### Q7 [mid] Set matrix zeroes; rotate matrix by 90 degrees; spiral matrix traversal.
qid: 54623c52e50f
objective: coding

**60-second answer**

Record whether the first row and column originally contain zeros, then use those borders as markers for interior cells. Apply the markers before clearing the borders. Rotate a square matrix clockwise by transposing across its diagonal and reversing each row. Traverse a rectangle in spirals by shrinking top, right, bottom and left boundaries, checking for an exhausted dimension before each return sweep. Each visits O(rows × columns) cells.

**The concepts in practice**

For [[1,0,3],[4,5,6]], remember that the first row contains a zero. Its marker in column one clears 5 and the remembered flag clears the whole first row. For clockwise rotation, entry (r,c) goes to (c,n−1−r), exactly the composition of transpose and row reversal. Spiral traversal of a single row should emit that row once.

**Interview follow-up**

Can you rotate a rectangular matrix this way? A rectangle changes shape under a quarter turn, so the square transpose-and-reverse implementation cannot be reused as written. Allocate a cols-by-rows result and apply the coordinate mapping.

### Q8 [mid] Merge intervals; insert interval; non-overlapping intervals.
qid: 2725bd3f5f12
objective: coding

**60-second answer**

Sort intervals by start and extend the current end while intervals overlap. For insertion into an already sorted disjoint list, copy intervals before the new one, absorb overlaps, then append the suffix, in O(n). To minimize removals, sort by finish time and keep each compatible interval. Finishing earliest leaves maximal room for future choices. Agree whether touching endpoints overlap before choosing the comparison.

**The concepts in practice**

Insert [3,7] into [[1,2],[4,5],[6,9],[12,13]]. Emit [1,2], expand the candidate twice to [3,9], then emit the suffix. For removals, [1,10] blocks both [2,3] and [4,5]. Choosing the earliest finish keeps two and removes one. Replacing any first choice with an earlier finish cannot reduce future options.

**Interview follow-up**

Which endpoint convention applies? Rooms booked [9,10) and [10,11) are compatible. Closed geometric intervals intersect at 10. Changing this single assumption changes the comparisons even if the sort order stays the same.

## DSA — Topic-wise coding questions / Strings & Sliding Window

### Q9 [fresher] Reverse words in a string; reverse vowels; valid palindrome.
qid: 228230f2e9de
objective: coding

**60-second answer**

Split on whitespace and emit words in reverse order if whitespace normalization is allowed. To reverse vowels, move two indices inward to the next vowels and swap them. For a normalized palindrome, skip non-alphanumeric characters and compare case-normalized ends. All take linear time under a stated character model. Java char indexes UTF-16 units, so clarify Unicode requirements.

**The concepts in practice**

For “  red   blue ”, normalized reverse words gives “blue red”. If exact spaces must survive, the output contract is different. In “hello”, the vowel pointers stop at e and o, swap once, and cross. For “A man, a plan, a canal: Panama”, skip separators before each endpoint comparison so punctuation consumes no comparison slot.

**Interview follow-up**

How would you handle emoji or accented text? Define whether equality means code points, grapheme clusters or normalized letters. Converting to code points fixes surrogate splitting, while canonically equivalent spellings may still need Unicode normalization.

### Q10 [mid] Longest substring without repeating characters.
qid: d4d0c0f237db
objective: coding

**60-second answer**

Maintain a window of unique characters and a map of last-seen positions. For each character at right, set left=max(left,lastSeen+1), record right, and maximize right−left+1. The max prevents moving backward on “abba”. Each index advances once for O(n) time with space bounded by alphabet size.

**The concepts in practice**

On “abba”, after reading the second b at index 2 the valid window begins at 2. At the final a its previous position is 0, so left must stay at 2. Moving it back to 1 would incorrectly accept “bba”. Each update maintains the longest duplicate-free suffix ending at right; taking the maximum covers every possible ending.

**Java example**

```java
static int longestUnique(String text) {
    int[] chars = text.codePoints().toArray();
    Map<Integer, Integer> last = new HashMap<>();
    int left = 0;
    int best = 0;
    for (int right = 0; right < chars.length; right++) {
        Integer previous = last.put(chars[right], right);
        if (previous != null) {
            left = Math.max(left, previous + 1);
        }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

**Interview follow-up**

Can you return the substring without increasing asymptotic work? Store the best start and length, then slice once after scanning. Creating every candidate substring can turn a linear number of pointer moves into quadratic copying.

Runnable evidence: [the runnable check](../examples/21_coding_interview/12_product_deck_pilot_windows_and_prefix.java) asserts "abba" (2, not 3), the empty string, all-equal input and supplementary code points.

### Q11 [senior] Longest repeating character replacement; minimum window substring.
qid: 9c119b7ff40c
objective: coding

**60-second answer**

For replacement, a window is feasible when length minus its largest character frequency is at most k. Grow right and shrink left if over budget. A historical maximum frequency suffices for computing the best length. For minimum cover, track required multiplicities and a missing-character count. Once all are covered, shrink while recording the shortest valid window. Repeated characters in the target must each be satisfied.

**The concepts in practice**

For “AABABBA” with one replacement, “AABA” is feasible because four slots minus three As leaves one replacement. In minimum-cover search, target “AAB” requires two As. A window containing one A and one B must continue growing. When removing the left character would drop a required count below quota, record the current feasible window first.

**Interview follow-up**

Why can a historical maximum be used in replacement but not to return an arbitrary window as evidence? It preserves the best achievable length; the current endpoints can be temporarily infeasible. Revalidate or track exact frequencies if the caller wants the substring to transform.

### Q12 [mid] Group anagrams; valid anagram; find all anagram indices.
qid: c86f86dab9e0
objective: coding

**60-second answer**

Anagrams share a canonical key. For lowercase letters use a fixed frequency vector with unambiguous separators as a map key, or sort each word for a general alphabet. To validate two words subtract their counts and check all zeros. To find matching starts slide a pattern-length frequency window, removing the outgoing character. A fixed alphabet makes the scan linear.

**The concepts in practice**

“eat”, “tea” and “ate” all map to the same counts, so one map lookup identifies the destination group. For text “cbaebabacd” and pattern “abc”, matching windows start at 0 and 6. After each move exactly two counts change. Tracking how many counts differ avoids comparing a whole large alphabet at each step.

**Interview follow-up**

When is sorting preferable? If words are short and the alphabet is broad, a sorted canonical representation is simple and exact. Java arrays use identity equality as map keys, so wrap an immutable value representation or encode the counts unambiguously.

### Q13 [mid] Longest palindromic substring; palindromic substrings count.
qid: dc8086914402
objective: coding

**60-second answer**

Expand from each character and each gap for odd and even palindromes. Every successful expansion represents one distinct occurrence by position. Count all expansions for the count problem or remember the widest endpoints for the longest substring. On “aaa” the count is six and the longest has length three. Worst case O(n²) time and O(1) auxiliary space.

**The concepts in practice**

In “abba”, the gap between the two bs expands first to “bb” and then to “abba”. Checking only character centers would miss both. On “aaa”, the three one-character occurrences, two two-character occurrences and one three-character occurrence total six. Each occurrence has exactly one center and radius, proving there is no double counting.

**Interview follow-up**

If asked for distinct palindrome strings, these six occurrences collapse to three values. Clarify that contract before proposing a set, because materializing all substrings changes both allocation cost and runtime.

### Q14 [mid] String compression; implement atoi; longest common prefix.
qid: 93392b8d1186
objective: coding

**60-second answer**

Compress runs with separate read and write indices, emitting the character and decimal count when the count exceeds one. For atoi, skip leading whitespace, accept one sign, consume digits and check the bound before multiplying by ten. For longest common prefix compare each column until any string ends or differs. Empty input needs an explicit return convention.

**The concepts in practice**

For “aaabbc”, encode runs as a3b2c; the single c has no count. For the input `"  -42x"`, parse the sign and digits and stop at x. Before appending digit d compare the magnitude with (limit−d)/10, using a wider type for the negative limit. For flower, flow, flight the first mismatch is at column 2, giving “fl”.

**Interview follow-up**

What should happen on empty or invalid input? State the specified behavior for no digits, overflow and runs longer than nine. A run of twelve needs two output digits. Test these independently from ordinary runs.

### Q15 [mid] Minimum characters to add to make a string palindrome; check string rotation.
qid: 1a8834cc5d4f
objective: coding

**60-second answer**

If additions are allowed only at the front, find the longest palindromic prefix via the KMP prefix table on s + unique separator + reverse(s). Subtract the final match length from n. For insertion anywhere, interval DP uses dp[i+1][j−1] for equal ends and one plus the cheaper trimmed interval otherwise. A rotation has equal length and occurs in s+s. Define empty strings as rotations of each other.

**The concepts in practice**

For “abcd”, the longest palindromic prefix is “a”, so prepend “dcb” to obtain “dcbabcd”. For “abca”, allowing insertion anywhere needs only one character, yielding “abcba”. Those are different optimization problems. For rotation, “deabc” occurs in “abcdeabcde” starting at 3, establishing the split point.

**Interview follow-up**

Why must the separator in the prefix-function construction be unique? A match crossing the separator could masquerade as a prefix match. Use an out-of-alphabet sentinel or an integer sequence with its own sentinel. For a strict linear rotation bound use KMP on the doubled sequence.

## DSA — Topic-wise coding questions / HashMap, HashSet & Prefix Sum

### Q16 [fresher] Two Sum using HashMap; first unique character; frequency of elements.
qid: b4279ca31344
objective: coding

**60-second answer**

Hash each previously visited number to its index for Two Sum, testing its complement first. For frequencies increment a counter per key. For the first unique character, scan the original sequence a second time and return the first with count one. Iterating an ordinary HashMap cannot recover encounter order. Expected O(n) time.

**The concepts in practice**

Trace the frequency pass on “swiss”: s occurs three times, w and i once. Scanning the original order returns w. For Two Sum on [4,4] with target 8, the first 4 is recorded and only the second can pair with it. Lookup-before-insert is what guarantees two different indices.

**Interview follow-up**

What changes for streaming input? Frequency totals are easy to maintain, but reporting the current first unique item after each arrival needs ordering too. Queue first-seen candidates and remove repeated entries from its head before answering.

### Q17 [mid] Find duplicates; intersection of two arrays; longest consecutive sequence.
qid: ccdfeb5cd89e
objective: coding

**60-second answer**

A failed insertion into a set identifies a duplicate. For a distinct intersection, build a set of the smaller input and remove matches as you scan the larger. For longest consecutive sequence, start walking only at values without a predecessor, so each run is traversed once. Guard predecessor/successor arithmetic at integer bounds. Expected O(n) time overall.

**The concepts in practice**

For [100,4,200,1,3,2], only 1, 100 and 200 lack a predecessor. Starting at 1 visits 2,3,4 exactly once and yields length four. Starting at every value would repeatedly scan the same run. For intersection [1,1,2] with [1,1], set intersection yields [1], while a multiplicity-aware answer contains two ones.

**Interview follow-up**

What if input contains many duplicate starting values? Iterate the distinct set when launching consecutive walks. Repeatedly walking from each duplicate start in the original list can invalidate the claimed linear expected time.

### Q18 [mid] Subarray sum equals K; count zero-sum subarrays; prefix sum range queries.
qid: 5275e18c9cd2
objective: coding

**60-second answer**

Let prefix[0]=0 and prefix[i+1]=prefix[i]+a[i]. Inclusive range [l,r] sums to prefix[r+1]−prefix[l] in O(1) after O(n) preprocessing. Counting target sums needs frequencies of earlier prefixes. For k=0 equal prefixes form a zero-sum interval. With [0,0], counts grow by one then two, yielding three. Use long for totals and counts.

**The concepts in practice**

For [3,−2,5], prefix sums [0,3,1,6] make query [1,2] equal to 6−3=3. For zero-sum counting, each group of f equal prefixes defines f(f−1)/2 intervals by choosing its two endpoints. The online frequency algorithm counts exactly those pairs as each later endpoint arrives.

**Interview follow-up**

What if the array is updated between range queries? A point edit invalidates every later prefix. A Fenwick tree supports point updates and prefix queries in O(log n), making it a better choice when reads and updates interleave. [MIT algorithm lectures](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/)

### Q19 [mid] Find majority element; elements appearing more than n/3 times.
qid: 5c92d51a1cdc
objective: coding

**60-second answer**

Boyer–Moore cancels mismatched pairs and retains a possible majority. Verify its count if existence is unspecified. For the n/3 threshold, keep two candidates and counters, decrementing both when a third distinct value arrives. At most two values can exceed that threshold. Verify both with a second pass. Time O(n), extra space O(1).

**The concepts in practice**

In [2,2,1,1,1,2,2], each mismatch cancels one vote for the candidate against a different value. A true majority survives arbitrary pair cancellations. For a one-third threshold, cancel triples of distinct values. At most two values can survive because three values each occurring more than n/3 would exceed n.

**Interview follow-up**

Does a surviving candidate prove it qualifies? Try [1,2,3,4]. Candidates can survive without crossing the threshold. In the verification pass compare actual counts against floor(n/3), and deduplicate candidates before returning.

### Q20 [senior] Design LRU cache; design LFU cache; explain HashMap-based implementation.
qid: a09c44b0ae05
objective: coding

**60-second answer**

LRU maps keys to doubly linked nodes. Move each hit to the most-recent end and evict from the other end. An access-ordered LinkedHashMap supplies this behavior. LFU also maps each frequency to an ordered bucket and tracks the minimum frequency. Promotion moves a node between buckets, with LRU breaking frequency ties. Handle capacity zero and coordinate list and map mutations under concurrent access.

**The concepts in practice**

With capacity two, put A,B, get A, put C. LRU evicts B because get A moved A to the recent end. For LFU, after get A its frequency becomes two; B remains in the frequency-one bucket. Inserting C evicts B and resets the minimum frequency to one. Within a frequency bucket, recency determines ties.

**Interview follow-up**

Why use a doubly linked list? A hash lookup gives the node but a singly linked list still needs its predecessor to unlink it. A doubly linked node can move in constant time. Updating the map and lists separately under concurrent access can leave dangling or duplicate entries.

LFU in O(1):

Keep three structures: key to entry (value and frequency), frequency to an insertion-ordered set of keys, and the minimum frequency. A hit removes the key from its bucket and adds it to bucket frequency+1; if the old bucket was the minimum and is now empty, the minimum moves up by one. A new key always resets the minimum to one, after evicting the oldest key in the lowest bucket when the cache is full. Overwriting an existing key counts as a use. Capacity zero stores nothing. [The runnable LFU](../examples/21_coding_interview/11_product_deck_pilot_nsum_and_lfu.java) asserts the eviction order, a frequency tie, overwrite-as-use and capacity zero. LRU alone is covered by [collections Q13](02_collections.md) and [coding Q14](21_coding_interview.md).

## DSA — Topic-wise coding questions / Two Pointers & Binary Search

### Q21 [mid] Container with most water; trapping rain water; 3Sum.
qid: 925a4ec8191e
objective: coding

**60-second answer**

For the container, compute width × shorter height and move the shorter end inward since retaining it cannot improve the area at a narrower width. For trapped water maintain maxima from both sides and settle the side with the smaller maximum, adding its deficit. Both run in O(n). For 3Sum sort, fix a value and scan the remaining pair from opposite ends, skipping repeats in O(n²).

**The concepts in practice**

For heights [1,8,6,2,5,4,8,3,7], the initial container has area 8. Move the left endpoint; the next pair has width 7 and height 7, area 49. For rain on [3,0,2,0,4], the bounded deficits are 3,1,3 for a total of 7. One problem measures a single rectangle and the other sums per-column deficits.

**Interview follow-up**

Can a pointer move discard an optimal container? Every narrower pair retaining the shorter wall is limited by that same height. For 3Sum use a different monotonic argument: on sorted values an undershoot rules out the current left with every smaller right endpoint.

Runnable evidence: [the runnable check](../examples/21_coding_interview/12_product_deck_pilot_windows_and_prefix.java) asserts the container and rainwater traces above, the standard 12-bar rainwater case (6) and a rising ramp (0). The 3Sum part is asserted in the Q1 program.

### Q22 [fresher] Remove duplicates from sorted array; pair with target in sorted array.
qid: 020d4f5cf0de
objective: coding

**60-second answer**

On sorted input, keep a write pointer after the unique prefix and overwrite it when the next distinct value arrives. Return the prefix length. For a target pair start at opposite ends, increment left when the sum is too small and decrement right when too large. Sorted order rules out the discarded index. Each uses O(n) time and O(1) extra space.

**The concepts in practice**

Deduplicating [1,1,1,2,2,3] writes [1,2,3] to the first three slots. Values beyond that prefix are unspecified. For target 8 in [1,2,4,6], 1+6 is too small, eliminating 1 because every remaining partner is smaller. Next 2+6 succeeds. The pointers must stop before they can select the same element twice.

**Interview follow-up**

If at most two copies may remain, accept the next value whenever write<2 or it differs from output[write−2]. This generalizes the prefix invariant and still runs in place with a single scan.

### Q23 [mid] Binary search; first and last position; search in rotated sorted array.
qid: 31d96db92580
objective: coding

**60-second answer**

Use a half-open interval [lo,hi) and midpoint lo+(hi−lo)/2. Lower bound returns the first element ≥ target, upper bound the first > target. Check equality before returning first and last indices. In a rotated distinct array at least one half is sorted, so test whether the target belongs there. Ambiguous duplicate boundaries can force linear time.

**The concepts in practice**

For [1,2,2,2,5], lower bound 2 is index 1 and upper bound is 4, so report [1,3]. For rotated [4,5,6,7,0,1,2] and target 0, the sorted left half excludes 0, leaving the right range. Each discard must follow either the ordering or the target range rule.

**Java example**

```java
static int lowerBound(int[] sorted, int target) {
    int lo = 0;
    int hi = sorted.length;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (sorted[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    return lo; // May equal sorted.length.
}
```

**Interview follow-up**

What breaks with [1,1,1,0,1]? Equal boundary values can hide which half crosses the rotation. Removing an equal boundary safely can cost one position per iteration, so the worst case becomes O(n).

### Q24 [mid] Find minimum in rotated sorted array; find peak element.
qid: 529a039de0cd
objective: coding

**60-second answer**

For a rotated distinct array, compare mid with right. If mid is larger, the minimum lies strictly to its right, otherwise retain mid in the left search interval. For a local peak compare mid with mid+1 and move uphill. A peak exists with virtual negative-infinity boundaries and unequal neighbors. Both halve the search range.

**The concepts in practice**

On [4,5,1,2,3], mid=1 by value at index 2 is below the right value, so keep indices 0..2. The next midpoint exceeds the right endpoint, so advance left to 2. For a peak in [1,3,2,4,1], an uphill comparison proves a peak exists on the uphill side, even if another peak exists elsewhere.

**Interview follow-up**

Do you need the global maximum? Peak search returns any local peak under its neighbor assumptions. The global maximum of an arbitrary unsorted array needs inspection of all elements in the worst case.

### Q25 [senior] Search a 2D matrix; median of two sorted arrays.
qid: a3a575044330
objective: coding

**60-second answer**

If rows form one globally sorted sequence, binary-search flattened indices using quotient and remainder by column count. If only rows and columns are independently sorted, walk from top right in O(rows+cols). For the median, binary-search a partition of the shorter array, deriving the other cut to balance lengths. Require both left maxima ≤ opposite right minima. For odd length return the larger left value, for even average the two middle values safely. O(log min(m,n)).

**The concepts in practice**

For arrays [1,3] and [2], search cuts in [2]. Choose one element from each left prefix, obtaining left values 2 and 1 and right minimum 3. Two items belong on the left for total length three, and the maximum left value 2 is the median. Empty partitions use conceptual infinities.

**Interview follow-up**

In a 2D matrix where rows overlap in range, flattened binary search is invalid. At top right, a value above the target eliminates its column; a smaller value eliminates its row. For the median, reject two empty arrays and widen operands before averaging.

### Q26 [senior] Allocate books / ship packages within D days; square root using binary search.
qid: a0dcbce99df1
objective: coding

**60-second answer**

For contiguous book allocations or shipping, search capacities from the largest item to the total sum. Greedily fill each day or student up to the candidate limit. Feasibility is monotonic, so keep the smallest feasible limit. Exact nonempty book allocations require at least as many books as students. For floor square root of nonnegative x, binary-search the largest positive m with m ≤ x/m, handling zero separately.

**The concepts in practice**

For weights [3,2,2,4,1,4] over three days, capacity 5 gives [3,2],[2],[4,1],[4], so it fails. Capacity 6 gives [3,2],[2,4],[1,4], so it succeeds. A larger capacity cannot increase the minimum days. This transition justifies searching for the first feasible value.

**Interview follow-up**

Why can the greedy check fill each day as far as possible? Any valid schedule with the same capacity ends its first day no later than the greedy schedule, and the same argument applies to the suffix. For square root, 15 returns 3 because 3²≤15<4².

## DSA — Topic-wise coding questions / Linked List

### Q27 [mid] Reverse linked list iteratively and recursively; reverse in groups of K.
qid: 45b50a8d9192
objective: coding

**60-second answer**

Reverse iteratively with previous, current and saved next pointers, or recursively reverse the tail and link the old second node back to the head, clearing the old forward link. Recursion uses O(n) stack. For k-groups check k nodes exist before rewiring, reverse to the saved next-group boundary and reconnect through a dummy predecessor. Leave a short final group intact.

**The concepts in practice**

For 1→2→3, save 2, point 1 at null and advance. After two iterations the reversed prefix is 2→1 and the unread suffix starts at 3. For k=2 on 1→2→3→4→5, locate the second node, remember 3 as the boundary and reverse only that segment. The new tail 1 connects to the next reversed group.

**Java example**

```java
// Node has a mutable next field. Save it before reversing the edge.
static Node reverse(Node head) {
    Node reversed = null;
    while (head != null) {
        Node next = head.next;
        head.next = reversed;
        reversed = head;
        head = next;
    }
    return reversed;
}
```

**Interview follow-up**

Why look ahead before reversing? The specification leaves an incomplete group unchanged. Discovering the short group after reversal requires undoing work. A dummy predecessor also makes the first group behave exactly like every later one.

### Q28 [mid] Detect cycle; find cycle starting node; find middle node.
qid: f4c2e034cab7
objective: coding

**60-second answer**

Advance slow by one and fast by two, guarding fast and fast.next. A meeting implies a cycle. Reset one pointer to head and advance both one step until they meet at the entrance, since the distance difference at the first meeting is a multiple of cycle length. On an acyclic list the same speed ratio locates the middle. State which middle you return for even length.

**The concepts in practice**

In A→B→C→D→B, slow and fast eventually meet inside the three-node cycle. At a meeting the difference in distance is a multiple of the loop length. If slow has traveled t steps, 2t−t is a multiple of that length. Moving one pointer from head and one from the meeting point therefore aligns them at the entrance.

**Interview follow-up**

How do you distinguish a two-node list from a cycle safely? Check fast and its next reference before advancing two steps. Test an empty list, a self-loop and an even-length acyclic list, stating whether the chosen middle is the first or second.

### Q29 [fresher] Merge two sorted lists; remove Nth node from end.
qid: 437a9c43d035
objective: coding

**60-second answer**

Merge sorted lists behind a dummy tail by detaching the smaller head, then attach the remaining suffix. This reuses nodes in O(m+n) time. To delete the nth from the end, start two pointers at a dummy, advance fast n steps and slide both until fast reaches the last node. Slow then precedes the target, including when deleting the head. Validate n.

**The concepts in practice**

Merge 1→4 and 2→3 by appending 1,2,3 and linking the remaining 4. A tie rule that takes from the first list preserves stable origin ordering. To remove the third node from the end of a three-node list, the n-node gap from a dummy leaves the trailing pointer on the dummy when the leader reaches the tail.

**Interview follow-up**

What if n is larger than the length or zero? Detect it before changing links. For merge, establish whether the caller permits reusing nodes; if it needs both original lists unchanged, allocate new nodes and account for O(m+n) result space.

### Q30 [mid] Add two numbers represented by linked lists; check palindrome linked list.
qid: 12574b4c8f28
objective: coding

**60-second answer**

For reverse-order digits sum the current digits and carry, emit sum modulo ten, and propagate integer division by ten. Continue while either list or carry remains. Forward-order digits need stacks or reversed inputs. For palindrome checking, find the midpoint, reverse the second half, compare corresponding nodes and restore the links. Both approaches are linear.

**The concepts in practice**

For reverse-order 9→9 plus 1, the digits emitted are 0 with carry 1, then 0 with carry 1, then the new high digit 1. Stopping as soon as both inputs end would lose the carry. For 1→2→3→2→1 skip the middle 3 and compare the reversed right half, 1→2, to the left prefix.

**Interview follow-up**

Why restore the list even on mismatch? A predicate is usually expected to preserve its input. Store the comparison result, restore the reversed half, then return. In recursive alternatives the call stack counts toward auxiliary memory.

### Q31 [mid] Intersection of two linked lists; sort a linked list; flatten a multilevel list.
qid: ce519b5ebd43
objective: coding

**60-second answer**

For intersection by node identity, switch each pointer to the other head at its list end. They traverse equal combined lengths and meet at the shared node or null. Sort by linked-list merge sort in O(n log n). For a doubly linked child list flatten depth-first with a stack of deferred next nodes, repairing prev and clearing child. For sorted bottom-linked chains, merge ordered heads with a heap instead.

**The concepts in practice**

Suppose the prefixes before a shared tail have lengths two and five. Switching heads makes each pointer cover both unequal prefixes before reaching the shared node together. For sorting, split the list with slow/fast pointers and merge sorted halves, comparing heads without random access. A breadth-first flattening produces a different order from depth-first flattening.

**Interview follow-up**

How would you meet constant auxiliary space for sorting? Use bottom-up merge sort, doubling the run width each pass. For intersection, two distinct nodes both holding 7 do not count. Clarify that the usual switch-head proof assumes acyclic lists.

## DSA — Topic-wise coding questions / Stack, Queue & Monotonic Stack

### Q32 [fresher] Valid parentheses; implement min stack; implement queue using stacks.
qid: 470847a58bb9
objective: coding

**60-second answer**

Validate nested brackets by matching each closer to the most recent opener and requiring an empty final stack. A min stack stores the minimum so far alongside each value, preserving duplicate minima. For a FIFO queue push onto an input stack and transfer to an output stack only when output empties. Each item transfers once, giving amortized O(1) operations.

**The concepts in practice**

“([)]” fails when ')' sees '[' at the top, even though opener and closer counts balance overall. For min stack pushes 3,1,1, popping one 1 must leave the minimum at 1. For the two-stack queue, enqueue 1 and 2, dequeue 1, enqueue 3. The next dequeue must consume 2 from the existing output stack.

**Interview follow-up**

Why is queue removal amortized constant time? A single dequeue can transfer n elements, but each element can be charged for one push, one transfer and one removal over its entire lifetime. Do not claim worst-case constant delay for every call.

### Q33 [mid] Next greater element; next smaller element; daily temperatures.
qid: d82f16a355f7
objective: coding

**60-second answer**

Keep indices of unresolved elements on a monotonic stack. On a strictly larger current value, pop smaller entries and record the current value as their next greater. Reverse the inequality for next smaller. Daily temperatures records the index distance and leaves zero for unresolved days. Equal temperatures do not resolve each other. Each index enters and leaves at most once.

**The concepts in practice**

For [73,74,75,71,69,72], 72 resolves days at indices 4 and 3 with waits of one and two days. Index 2 remains unresolved because 75 is warmer. Storing temperatures alone loses the distances; storing indices supplies both the temperature and its position. The strict comparison preserves equal temperatures until something warmer arrives.

**Java example**

```java
static int[] warmerDays(int[] temperatures) {
    int[] waits = new int[temperatures.length];
    Deque<Integer> pending = new ArrayDeque<>();
    for (int day = 0; day < temperatures.length; day++) {
        while (!pending.isEmpty() && temperatures[pending.peek()] < temperatures[day]) {
            int earlier = pending.pop();
            waits[earlier] = day - earlier;
        }
        pending.push(day);
    }
    return waits;
}
```

**Interview follow-up**

What if the problem is circular? Traverse up to two passes using modulo indexing, but push each original index only once. Values remaining unresolved after the second pass have no qualifying successor.

### Q34 [senior] Largest rectangle in histogram; maximal rectangle in binary matrix.
qid: 0476b8e56b8a
objective: coding

**60-second answer**

Maintain increasing bar indices and append a virtual zero height to flush pending bars. When popping a taller bar, its width runs from one after the new top through the preceding index, using −1 for an empty stack. For a binary matrix maintain consecutive-one heights by column, resetting at zeros, and solve one histogram per row. O(rows × cols) time and O(cols) space.

**The concepts in practice**

For [2,1,5,6,2,3], processing the second 2 pops 6 for area 6, then 5 with width two for area 10. The new stack top after each pop gives the closest shorter left boundary. At each matrix row, histogram height counts consecutive ones ending exactly on that row, so every all-ones rectangle has one bottom row where it can be found.

**Interview follow-up**

Why add a virtual final zero? For increasing bars no shorter bar arrives naturally. The sentinel forces evaluation of all unfinished rectangles. Specify how equal-height bars are handled consistently so the wider equal-height candidate survives.

### Q35 [mid] Sliding window maximum; stock span problem.
qid: 1fab219ffe9f
objective: coding

**60-second answer**

Sliding maximum uses a deque of candidate indices with decreasing values. Expire indices outside the window and remove smaller trailing candidates before appending. The front is the maximum. For stock span, pop earlier prices ≤ today's price and take the distance to the nearest remaining greater price, or the entire prefix. Both are amortized linear.

**The concepts in practice**

For width three in [1,3,−1,−3,5], 3 dominates the earlier 1 because it is larger and expires later. The maxima of the first three windows are 3,3,5. In stock prices [100,80,60,70,60,75], the span at 75 reaches four days, stopping at 80. Here the boundary is the nearest strictly greater prior price.

**Interview follow-up**

Why remove dominated entries permanently? Any future window containing an older smaller index while the newer larger one remains cannot use the smaller as its maximum. Expiring by value alone is ambiguous when equal values occur at different positions.

### Q36 [fresher] Evaluate Reverse Polish Notation; simplify Unix path.
qid: 15d4ff4081fc
objective: coding

**60-second answer**

For RPN push operands, then for each binary operator pop the right operand before the left. Check division and require exactly one final result. For a canonical absolute Unix path split on slashes, ignore empty segments and dots, pop on double dot when possible and join remaining segments with a leading slash. This is lexical normalization and does not resolve symlinks.

**The concepts in practice**

Evaluate tokens [5,2,−,3,*]. Pop 2 then 5 to compute 5−2, push 3, then multiply by 3 for 9. Check that every operator finds two operands. For /a//b/.././c, the stack evolves from a,b back to a and finally a,c, giving /a/c.

**Interview follow-up**

What about relative paths? Leading double dots can be meaningful in a relative path, while /.. at the absolute root stays at root. Clarify the input contract. For integer division in Java, truncation is toward zero, which affects negative RPN inputs.

## DSA — Topic-wise coding questions / Trees, BST & Heap

### Q37 [fresher] Inorder, preorder and postorder traversal; level-order traversal.
qid: 8f825d2c056e
objective: coding

**60-second answer**

A depth-first traversal visits the root before, between or after its subtrees for preorder, inorder and postorder respectively. Use recursion or a stack with explicit visit state. Level order uses a queue, taking the queue size before each level. All visit n nodes, with depth-first space O(height) and breadth-first space O(maximum width).

**The concepts in practice**

For root 2 with children 1 and 3, preorder is 2,1,3, inorder is 1,2,3, postorder is 1,3,2 and levels are [[2],[1,3]]. The recursive call frame represents suspended work at a node. Iterative inorder models this by pushing the entire left spine before visiting a root and exploring its right side.

**Interview follow-up**

Which traversal suits which task? Postorder lets a parent combine already-computed child results; level order exposes shortest unweighted depth. A degenerate tree can exhaust Java's call stack, even when the algorithm's time is still linear.

### Q38 [mid] Maximum depth; diameter; balanced binary tree; invert binary tree.
qid: 2991bd96dc7b
objective: coding

**60-second answer**

Compute height bottom-up as one plus the larger child height, with null height zero. The longest path through a node spans leftHeight+rightHeight edges, so accumulate the maximum for diameter. Return a sentinel on imbalance to detect a height difference above one in the same pass. Invert by swapping children at every node. All run in O(n).

**The concepts in practice**

For root 1 with two leaf children, each leaf returns height one and the root measures a diameter of two edges. A maximum path can lie wholly below the root, so retain a global best while returning just one branch height. For balance, propagate failure upward immediately once a local difference exceeds one.

**Java example**

```java
// Tree has left and right child references. Diameter is measured in edges.
static int height(Tree node, int[] diameter) {
    if (node == null) return 0;
    int left = height(node.left, diameter);
    int right = height(node.right, diameter);
    diameter[0] = Math.max(diameter[0], left + right);
    return 1 + Math.max(left, right);
}
// Initialize int[] diameter = {0}, call height(root, diameter), read diameter[0].
```

**Interview follow-up**

Why avoid calling a separate height function at every node? On a long chain that recomputes overlapping suffix heights and can take quadratic time. Inversion changes every left/right reference pair and preserves each node exactly once.

### Q39 [mid] Lowest common ancestor; validate BST; kth smallest in BST.
qid: 0925145c62a4
objective: coding

**60-second answer**

In a general tree propagate each target upward. A node receiving matches from both subtrees is their LCA. Verify presence separately if targets may be absent. Validate a strict BST by passing exclusive lower and upper bounds to each subtree. Inorder traversal yields sorted keys, so stop at the kth visit. For frequent queries, maintain subtree sizes to select in O(height).

**The concepts in practice**

On a BST with root 5 and left subtree containing 3 and 6, comparing each node only to its parent misses the violation. The left subtree must carry the upper bound 5 all the way down. In a strict BST, the kth inorder visit yields rank k. For two general-tree targets in different child subtrees, the first node joining their results is the lowest shared ancestor.

**Interview follow-up**

What if the node is itself a target and ancestor of the other? It must be returned as a valid LCA. If presence is uncertain, track how many distinct targets were found. Define a convention for duplicates before using strict bounds.

### Q40 [senior] Path sum; maximum path sum; serialize and deserialize a binary tree.
qid: 4f29971e43d7
objective: coding

**60-second answer**

For root-to-leaf sum subtract each value on descent and test the remainder at leaves. For maximum path sum return the best single positive branch upward and score each node with both positive branches. Initialize the best to a real node for negative trees. Serialize preorder values with explicit null markers. Deserialization consumes one token per slot, preserving shape even with duplicate values.

**The concepts in practice**

In a tree with root −10, children 9 and 20, and 20's children 15 and 7, the best path is 15→20→7 with sum 42. Only one branch may be returned upward because the parent path cannot fork. By contrast, root-to-leaf path sum must reach a leaf and cannot stop at a favorable internal node.

**Interview follow-up**

Why encode null children in preorder serialization? Root A with only a left B and root A with only a right B emit identical values without null markers. Reject truncated input and surplus tokens if the format is used as a real wire protocol.

### Q41 [mid] Top K frequent elements; Kth largest element; merge K sorted lists.
qid: c7107c91d5c4
objective: coding

**60-second answer**

Count frequencies then keep a size-k min-heap of the most frequent keys, costing O(n+u log k) for u distinct values. For kth largest retain the k largest inputs, including duplicates if ranks count occurrences. Merge k sorted lists by polling the smallest current head and inserting its successor. Total O(N log k) time and O(k) heap space.

**The concepts in practice**

For kth largest with k=2 in [5,1,4,6], retain [1,5], then [4,5], then [5,6]. The root 5 is the boundary between retained winners and discarded values. For merging lists, only each unread head can be the next global minimum, so heap size depends on list count rather than total node count.

**Interview follow-up**

If frequency ties occur at kth place, agree on a deterministic secondary ordering or whether all ties should appear. The frequency variant ranks distinct keys; the kth-largest variant may rank repeated observations. These choices can change output length.

### Q42 [senior] Find median from data stream; connect nodes at the same level.
qid: 7109b278d34f
objective: coding

**60-second answer**

Maintain a max-heap for the lower half and min-heap for the upper half. Restore ordered boundaries and size difference at most one after insertion. Median is the larger heap's root or the average of roots. Insert O(log n), query O(1). To connect level neighbors, process a queue level at a time, wiring successive nodes and terminating each level with null.

**The concepts in practice**

Stream 5,1,9,2. After four insertions a valid lower heap holds {1,2} and upper {5,9}; the median is 3.5. Two invariants matter: sizes are balanced and every lower value is ≤ every upper value. For tree level links, take a snapshot of level size so children enqueued now are processed in the next level.

**Interview follow-up**

What if the stream is too large to keep every value? Two heaps store O(n) elements for an exact general median. A bounded integer range permits counts per value; approximate quantile summaries require an explicit rank-error tolerance.

## DSA — Topic-wise coding questions / Recursion, Backtracking & Greedy

### Q43 [mid] Generate subsets; permutations; combination sum.
qid: 756cb81df450
objective: coding

**60-second answer**

Subsets branch on inclusion or exclusion, yielding 2ⁿ outputs. Permutations select each unused position for the next slot, yielding n! leaves for distinct values. Combination sum on positive reusable candidates keeps a nondecreasing start index and reduces the remaining target until zero. Sort and skip equal sibling choices where duplicate results are disallowed. Copy the path at each output.

**The concepts in practice**

For candidates [2,3,6,7] and target 7, reusable choices yield [2,2,3] and [7]. Passing the same start index after choosing 2 allows reuse, while never going backward excludes rearrangements. For permutations of [1,2], the paths [1,2] and [2,1] are distinct; the subset {1,2} should appear only once.

**Interview follow-up**

Why restrict reusable candidates to positive values? A zero can recurse forever without decreasing the remaining target. When counting output complexity, include copying: materializing all n! permutations of length n takes at least O(n·n!) time.

### Q44 [mid] Generate balanced parentheses; letter combinations of phone number.
qid: 344c9c166ad2
objective: coding

**60-second answer**

For n pairs, append an opener while opens<n and a closer only while closes<opens. This prefix invariant prevents invalid strings before they are built. For phone digits expand each prefix by the letters mapped to the next digit. Output count is the product of mapping sizes. Define behavior for empty input and digits without letter mappings.

**The concepts in practice**

For two pairs, the prefix '(' allows either another '(' or a matching ')'. The only complete outputs are (()) and ()(). For keypad digits 23, choosing a,b,c for the first position and d,e,f for the second gives nine leaves. Backtrack by deleting exactly the character appended at that recursion level.

**Java example**

```java
static void brackets(int pairs, int open, int closed, String prefix, List<String> out) {
    if (closed == pairs) {
        out.add(prefix);
        return;
    }
    if (open < pairs) {
        brackets(pairs, open + 1, closed, prefix + "(", out);
    }
    if (closed < open) {
        brackets(pairs, open, closed + 1, prefix + ")", out);
    }
}
// Start with open=0, closed=0, prefix="". Immutable prefixes simplify backtracking.
```

**Interview follow-up**

Why avoid generating all bracket strings then filtering? The prefix condition prunes every branch with more closes than opens at the first invalid step. Keypad enumeration cannot beat the cost of emitting every requested combination; streaming outputs reduces retained memory.

### Q45 [senior] Word search; N-Queens; palindrome partitioning.
qid: beb16a6212bd
objective: coding

**60-second answer**

Word search explores adjacent cells matching the next character, temporarily marking and restoring visited cells on each path. N-Queens places one queen per row and tracks occupied columns and both diagonal indices. Palindrome partitioning chooses each palindromic next segment and recurses on the suffix. Precomputing palindrome intervals in O(n²) avoids repeated checks. All can have exponential search or output.

**The concepts in practice**

For word search, a path spelling ABA cannot reuse the same A cell twice; restore that cell after the branch so another start can use it. For queens, positions (r,c) share a diagonal when r−c or r+c agrees. For “aab” the palindrome partitions are [a,a,b] and [aa,b]; only palindromic prefixes launch recursion.

**Interview follow-up**

When can search be pruned safely? A word longer than the cell count is impossible. A palindrome table permits an O(1) segment check. Memoizing word search by cell and character index alone is unsafe because the visited-set history changes future choices.

### Q46 [mid] Activity selection; jump game; gas station; minimum number of platforms.
qid: 6ead53b1921c
objective: coding

**60-second answer**

Select compatible activities by earliest end time. For jump reachability track the farthest reachable position and fail if the next index exceeds it. For a circular gas route require nonnegative total surplus, resetting the candidate start after any negative running balance. For platforms sort arrivals and departures separately and sweep simultaneous occupancy. Decide whether equal-time arrival needs another platform.

**The concepts in practice**

For jumps [3,2,1,0,4], farthest reach stalls at index 3; when scanning would reach 4, return false. For gas−cost differences [−2,1,2], deficit at station zero rules it out, and restarting at one succeeds. For platforms, arrival and departure are separate sorted events so a platform becomes reusable exactly at the agreed time boundary.

**Interview follow-up**

Explain why the gas candidate reset can skip several starts. Every partial prefix since the candidate was nonnegative before the first overall deficit. Starting later discards some available surplus, so it cannot rescue that failing segment.

### Q47 [senior] Meeting rooms; job sequencing; fractional knapsack.
qid: b1f282f7c664
objective: coding

**60-second answer**

Meeting-room feasibility follows from checking adjacent start-sorted intervals. To count rooms sweep starts and ends or reuse the earliest free end in a heap. For unit-duration profitable jobs with deadlines, process jobs by decreasing profit and place each in its latest free feasible slot. Fractional knapsack takes highest value/weight first, including a partial final item. The ratio argument depends on divisibility.

**The concepts in practice**

For meetings [0,30),[5,10),[15,20), the last meeting reuses the second room and peak occupancy is two. For unit jobs A(deadline 2,profit 100), B(1,19), C(2,27), put A in slot 2 and C in slot 1 for 127. For fractional items of weight/value (10,60),(20,100),(30,120) and capacity 50, take two whole and two-thirds of the third for 240.

**Interview follow-up**

Why does the ratio rule fail for indivisible items? On those same items 0/1 knapsack prefers the last two for 220 over the first two for 160. The ability to take a fraction is the assumption that makes the exchange argument work.

## DSA — Topic-wise coding questions / Graphs & Dynamic Programming — selective senior-round coverage

### Q48 [senior] BFS and DFS; number of islands; clone graph; course schedule / cycle detection.
qid: 67a34546b115
objective: coding

**60-second answer**

BFS queues discovered vertices while DFS uses recursion or a stack. Mark on discovery to avoid rework. Count islands by starting a flood fill at each unseen land cell. Clone a graph using an original-to-copy map populated before following neighbors, which handles cycles. For course prerequisites use indegrees and remove zero-indegree nodes. Fewer than V removals indicates a directed cycle. Graph traversals cost O(V+E) with adjacency lists.

**The concepts in practice**

To clone A↔B, create A's clone before traversing B, then reuse that clone when B points back to A. For prerequisites A→C and B→C, C starts at indegree two. It becomes available only after both A and B are removed. For islands, agree whether diagonal cells connect; a diagonal pair is two islands under four-neighbor adjacency.

**Interview follow-up**

How would you avoid stack overflow on a dense island? Mark cells when enqueuing into an explicit queue and process iteratively. Marking only when removing them permits the same cell to be added many times.

### Q49 [senior] Shortest path in an unweighted graph; Dijkstra basics; topological sorting.
qid: f387c393626c
objective: coding

**60-second answer**

BFS gives minimum hop count because each frontier is one edge farther from the source. Save a parent to reconstruct the route. For nonnegative weighted edges run Dijkstra, relaxing neighbors from the smallest tentative distance and skipping obsolete heap entries. Negative edges invalidate finalization. For topological order repeatedly remove zero-indegree vertices of a DAG, decrementing their neighbors.

**The concepts in practice**

Suppose A→B costs 8, A→C costs 1 and C→B costs 2. BFS sees a one-hop route to B but Dijkstra improves its cost to 3 through C. A stale heap entry for cost 8 may remain; skip it when the stored distance for B is already 3. In a DAG, a topological order can also support relaxation even with negative edges.

**Java example**

```java
// Adjacency lists use vertex IDs 0..n-1. A distance of -1 means unreachable.
static int[] hops(List<List<Integer>> edges, int source) {
    int[] distance = new int[edges.size()];
    Arrays.fill(distance, -1);
    Deque<Integer> queue = new ArrayDeque<>();
    queue.add(source);
    distance[source] = 0;
    while (!queue.isEmpty()) {
        int vertex = queue.remove();
        for (int neighbor : edges.get(vertex)) {
            if (distance[neighbor] == -1) {
                distance[neighbor] = distance[vertex] + 1;
                queue.add(neighbor);
            }
        }
    }
    return distance;
}
```

**Interview follow-up**

What proof justifies Dijkstra? When the smallest unsettled distance is extracted, any alternate path through another unsettled vertex costs at least that much with nonnegative edges. A negative edge breaks this lower bound. [MIT algorithm lectures](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/)

### Q50 [mid] Climbing stairs; house robber; coin change; longest increasing subsequence.
qid: d06706ba33b0
objective: coding

**60-second answer**

Stairs with 1- or 2-step moves uses ways[i]=ways[i−1]+ways[i−2], seeded with one empty path. House robber chooses max(skip, previousNonAdjacent+value). Minimum coin change uses dp[0]=0 and one plus the best reachable predecessor over valid coins, with unreachable amounts marked. For strict LIS replace the first tail ≥ the current value or append. Tail count is the LIS length in O(n log n).

**The concepts in practice**

For houses [2,7,9,3,1], best prefix totals are [2,7,11,11,12]. For coins [1,3,4] and amount 6, greedy uses 4+1+1, while DP finds 3+3. For LIS on [3,5,2,4], tails progresses [3], [3,5], [2,5], [2,4]. Each slot is the smallest possible tail for that length. Stairs for n=3 gives three ordered paths.

**Interview follow-up**

Can tails itself be returned as an actual subsequence? Its entries may come from incompatible positions. Keep predecessor indices and the source index for each tail to reconstruct one valid LIS. Coin reconstruction similarly records the chosen predecessor coin.

### Q51 [senior] Longest common subsequence; edit distance; 0/1 knapsack basics.
qid: 318c15e17ee0
objective: coding

**60-second answer**

LCS takes one plus diagonal for equal characters, otherwise max of dropping one character from either side. Edit distance takes the cheapest insert, delete or replace, initializing empty-prefix distances to prefix lengths. Both cost O(mn). For 0/1 knapsack update capacities downward per item using max(old,value+dp[c−weight]) so each item is used once. O(items × capacity) is pseudo-polynomial.

**The concepts in practice**

For LCS of “abc” and “ac”, aligning equal ends retains c then a, length two. For edit distance from “cat” to “cut”, one substitution costs one; an LCS score alone cannot price that substitution. For a single knapsack item of weight two and value three with capacity four, an ascending update reuses the same item and incorrectly reports six.

**Java example**

```java
// Nonnegative capacity and weights. Each item can be selected at most once.
static long knapsack(int[] weights, int[] values, int capacity) {
    long[] best = new long[capacity + 1];
    for (int i = 0; i < weights.length; i++) {
        for (int c = capacity; c >= weights[i]; c--) {
            best[c] = Math.max(best[c], values[i] + best[c - weights[i]]);
        }
    }
    return best[capacity];
}
```

**Interview follow-up**

When can you compress a DP table? If each recurrence only refers to the prior row and a few current-row values, one or two rows suffice for the objective value. Recovering an edit script or chosen items may need stored decisions or extra reconstruction work.
