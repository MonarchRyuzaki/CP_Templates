# 4-Week CP Refresh & Excellence Plan

> Realistic cadence (~45–60 min/day, 1–2 problems/day) alongside work & other studies.
>
> **Rules & Loop:**
> - **Zero ad-hoc riddles:** Every problem here teaches a **reusable technique, DP state, or data structure**—no one-off greedy/parity tricks.
> - **Local loop:** `python3 cp.py fetch <id>` (or `sample add` if 403) $\to$ solve in `cf.cpp` $\to$ `cp.py test --debug` $\to$ on WA, isolate a minimal counterexample with `cp.py stress` $\to$ `cp.py reset --save <name> --outcome <ac|hinted|upsolved> --mistakes "..." --clear-samples`.
> - Cap stuck time at **30 minutes** before checking a hint/editorial (or asking your AI coach via [AGENTS.md](AGENTS.md)).
> - After an AC, spend **5 minutes** checking if any manual loop can be replaced with C++20 STL.
> - Keep **Sunday** for `cp.py review` (spaced repetition on `hinted`/`upsolved` items) + rest/buffer.

---

## Week 1: STL, Greedy & Binary Search *(Warm-up & Speed)*
- **Mon:**
  - [x] [Apartments](https://cses.fi/problemset/task/1084) *(CSES)*
  - [x] [Concert Tickets](https://cses.fi/problemset/task/1091) *(CSES)*
- **Tue:**
  - [x] [Traffic Lights](https://cses.fi/problemset/task/1163) *(CSES)*
  - [x] [Room Allocation](https://cses.fi/problemset/task/1164) *(CSES)*
- **Wed:**
  - [x] [Factory Machines](https://cses.fi/problemset/task/1620) *(CSES)*
  - [x] [Array Division](https://cses.fi/problemset/task/1085) *(CSES)*
- **Thu:**
  - [x] [Subarray Sums II](https://cses.fi/problemset/task/1661) *(CSES)*
  - [x] [Movie Festival II](https://cses.fi/problemset/task/1632) *(CSES)*
- **Fri:**
  - [x] [Jumping Through Segments](https://codeforces.com/problemset/problem/1907/D) *(CF 1400)*
  - [x] [Schedule Management](https://codeforces.com/problemset/problem/1701/C) *(CF 1400)*
- **Sat:**
  - [x] [Maximum Subarray Sum II](https://cses.fi/problemset/task/1644) *(CSES)*
  - [x] [Tea Tasting](https://codeforces.com/problemset/problem/1795/C) *(CF 1500)*
- **Sun:** Off / finish any pending upsolve

---

## Week 2: Dynamic Programming *(State & Transition Clarity)*
- **Mon:**
  - [x] [Minimizing Coins](https://cses.fi/problemset/task/1634) *(CSES)*
  - [x] [Coin Combinations II](https://cses.fi/problemset/task/1636) *(CSES)*
- **Tue:**
  - [x] [Book Shop](https://cses.fi/problemset/task/1158) *(CSES)*
  - [x] [Edit Distance](https://cses.fi/problemset/task/1639) *(CSES)*
- **Wed:**
  - [x] [Removal Game](https://cses.fi/problemset/task/1097) *(CSES)*
  - [x] [Projects](https://cses.fi/problemset/task/1140) *(CSES)*
- **Thu:**
  - [x] [Increasing Subsequence](https://cses.fi/problemset/task/1145) *(CSES — $O(N \log N)$ LIS)*
  - [x] [Basketball Exercise](https://codeforces.com/problemset/problem/1195/C) *(CF 1400)*
- **Fri:**
  - [x] [Block Sequence](https://codeforces.com/problemset/problem/1881/E) *(CF 1500)*
  - [x] [Mortal Kombat Tower](https://codeforces.com/problemset/problem/1418/C) *(CF 1500)*
- **Sat:**
  - [x] [Sending a Sequence Over the Network](https://codeforces.com/problemset/problem/1741/E) *(CF 1600)*
  - [x] [Good Subarrays](https://codeforces.com/problemset/problem/1398/C) *(CF 1600)*
- **Sun:** Run `cp.py review` on `hinted`/`upsolved` Week 2 DP problems; optional extra DP drill via `cp.py pick --source usaco --category dp --difficulty easy,medium,starred` or `cp.py pick --source cpalgo --category dynamic`.

---

## Week 3: Graphs & Trees *(Clean Implementations)*
> **Repo Templates:** [Dijkstra.cpp](Dijkstra.cpp), [DisjointSet.cpp](DisjointSet.cpp), [BinaryLifting.cpp](BinaryLifting.cpp), [Prims.cpp](Prims.cpp), [BellmanFord.cpp](BellmanFord.cpp)

- **Mon:**
  - [x] [Monsters](https://cses.fi/problemset/task/1194) *(CSES)*
  - [x] [Round Trip](https://cses.fi/problemset/task/1669) *(CSES)*
- **Tue:**
  - [x] [Flight Discount](https://cses.fi/problemset/task/1195) *(CSES)*
  - [x] [Longest Flight Route](https://cses.fi/problemset/task/1680) *(CSES)*
- **Wed:**
  - [x] [Road Construction](https://cses.fi/problemset/task/1676) *(CSES)*
  - [x] [Company Queries II](https://cses.fi/problemset/task/1688) *(CSES)*
- **Thu:**
  - [x] [Tree Diameter](https://cses.fi/problemset/task/1131) *(CSES)*
  - [x] [Tree Distances II](https://cses.fi/problemset/task/1133) *(CSES)*
- **Fri:**
  - [x] [Copil Copac Draws Trees](https://codeforces.com/problemset/problem/1830/A) *(CF 1400)*
  - [x] [Edgy Trees](https://codeforces.com/problemset/problem/1139/C) *(CF 1500)*
- **Sat:**
  - [x] [Round Dance](https://codeforces.com/problemset/problem/1833/E) *(CF 1600)*
  - [x] [Distinct Colors](https://cses.fi/problemset/task/1139) *(CSES)*
- **Sun:** Run `cp.py review`; if any graph/tree transition felt shaky, drill 1–2 starred problems via `cp.py pick --source usaco --category gold,dsu,tree --difficulty starred` or [cp_algorithms.md](cp_algorithms.md).

---

## Week 4: Bitmasks, Math & Range Queries *(Pushing Beyond 1500)*
> **Repo Templates:** [BinaryTrie.cpp](BinaryTrie.cpp), [SegmentTree.cpp](SegmentTree.cpp), [nCr.cpp](nCr.cpp), [SCC.cpp](SCC.cpp), [RollingHash.cpp](RollingHash.cpp)
>
> **Office Queue (2026-12-23 — AtCoder/CSES, no spoilers):**
> 1. [Independent Set](https://atcoder.jp/contests/dp/tasks/dp_p) *(AtCoder EDPC — Ladder 4)*
> 2. [Increasing Subsequence II](https://cses.fi/problemset/task/1748) *(CSES — Ladder 2)*
> 3. [Planets and Kingdoms](https://cses.fi/problemset/task/1683) *(CSES — Week 4 Sat; use `SCC.cpp` as a black box if preferred)*
> *(Do a CSES one last and drop the `CP-LOG` block in its submission comment for syncing.)*

- **Mon:**
  - [x] [Iva & Pav](https://codeforces.com/problemset/problem/1878/E) *(CF 1400)*
  - [x] [Maximum Xor Subarray](https://cses.fi/problemset/task/1655) *(CSES)*
- **Tue:**
  - [x] [Factorials and Powers of Two](https://codeforces.com/problemset/problem/1646/C) *(CF 1500)*
  - [x] [Elevator Rides](https://cses.fi/problemset/task/1653) *(CSES)*
- **Wed:**
  - [x] [Dynamic Range Minimum Queries](https://cses.fi/problemset/task/1649) *(CSES)*
  - [x] [Salary Queries](https://cses.fi/problemset/task/1144) *(CSES)*
- **Thu:**
  - [x] [Row GCD](https://codeforces.com/problemset/problem/1458/A) *(CF 1600)*
  - [x] [Partitioning the Array](https://codeforces.com/problemset/problem/1920/C) *(CF 1600)*
- **Fri:**
  - [x] [Tracking Segments](https://codeforces.com/problemset/problem/1843/E) *(CF 1600)*
  - [x] [Parsa's Humongous Tree](https://codeforces.com/problemset/problem/1528/A) *(CF 1600)*
- **Sat:**
  - [x] [Counting Numbers](https://cses.fi/problemset/task/2220) *(CSES)*
  - [x] [Planets and Kingdoms](https://cses.fi/problemset/task/1683) *(CSES)*
- **Sun:**
  - [x] [Giant Pizza](https://cses.fi/problemset/task/1684) *(CSES)*
  - [x] Weekly retrospective via `cp.py review --all` + refined Concept Ladder order below.

---

## Concept Ladders *(Base Pattern → Variations That Build On It)*

> Use these alongside [usaco_guide.md](usaco_guide.md) (`--source usaco`) and [cp_algorithms.md](cp_algorithms.md) (`--source cpalgo`). Re-refine this order after each ladder using `python3 cp.py review --all --json`.
> **Current preferences:** Prioritize **AtCoder ABC `D`/`E`** for observation/derivation muscle and use the **1-sentence editorial** habit when stuck.

### Recommended Ladder Order *(Refined 2027-01-01 from 58 logged solves + CSES 117/400 audit — **strict 1 problem/day**)*
1. ~~**Ladder 10** — Modular Math, GCD & Combinatorial DP~~ *(✅ Done 2026-12-29 — all 14 problems complete!)*
2. ~~**Ladder 8** — Segment Tree, Fenwick Tree & Coordinate Compression~~ *(✅ Done 2027-01-01 — all 11 problems complete!)*
3. **Ladder 2** — Range-Accelerated, Interval & Bitmask DP *(**active — 6 left**, starts Sun/Mon Jan 3–4; keeps `SegmentTree.cpp` + DP warm)*
4. **Ladder 4** — Tree DP, Rerooting & Binary Lifting *(**6 left** — added `1130`, `1137`, `1138`; carries `SegmentTree.cpp` straight into trees)*
5. **Ladder 6** — Binary Search + Prefix / Difference / Contribution *(**5 left** — crisp ABC `D`/`E` derivation palate cleanser targeting `edge-case`/`off-by-one`)*
6. **Ladder 11** — Functional Graphs, SCC, 2-SAT & Bridges *(**7 left** — added `1678`, `1686`, `1750`; builds directly on `1683`/`1684`)*
7. **Ladder 13** — Digit DP & Probability / Expected-Value DP *(**7 left** — added `1725` as a clean warm-up before `dp_i`/`dp_j`)*
8. **Ladder 7** — Two Pointers, Sliding Window & Monotonic Stack / Deque *(**10 left** — keeping `1645`/`1076` unchecked to redo + added `3221`, `3222`; great interview + CP double-dip)*
9. **Ladder 1** — Knapsack & State-Space DP *(**6 left** — lighter ABC `D` reps; pull forward anytime for a lower-energy 30–40 min day)*
10. **Ladder 3** — State-Space BFS & Layered Dijkstra *(**11 left** — added `1673`, `1202`)*
11. **Ladder 5** — DSU, DAGs & Topological Ordering *(**5 left** — quick ABC `D`/`E` + LC hits)*
12. **Ladder 12** — String Hashing, KMP & Prefix-Trie Matching *(**9 left** — keeping `1753`/`1732` unchecked to redo + added `1731`; `1733` already included)*
13. **Ladder 9** — Bitmasks, Prefix XOR & Binary Trie *(**5 left**)*
14. **Ladder 14** — CSES Fundamentals Top-Up *(**11 left** — anti-decay / variety pool, not a blocking grind; pick 1 every 1–2 weeks)*

### 1. Knapsack & State-Space DP
- **Base:**
  - [x] [Book Shop](https://cses.fi/problemset/task/1158) *(CSES)*
  - [x] [Minimizing Coins](https://cses.fi/problemset/task/1634) *(CSES)*
- **Builds on it:**
  - [ ] [Knapsack 2](https://atcoder.jp/contests/dp/tasks/dp_e) *(AtCoder EDPC)*
  - [ ] [Flip and Adjust](https://atcoder.jp/contests/abc271/tasks/abc271_d) *(AtCoder ABC271 D, diff 886)*
  - [ ] [President](https://atcoder.jp/contests/abc317/tasks/abc317_d) *(AtCoder ABC317 D, diff 929)*
  - [ ] [Gomamayo Sequence](https://atcoder.jp/contests/abc346/tasks/abc346_d) *(AtCoder ABC346 D, diff 845)*
  - [ ] [Make Them Equal](https://codeforces.com/problemset/problem/1633/D) *(CF Edu 1600)*
  - [ ] [Coin Change II](https://leetcode.com/problems/coin-change-ii/) *(LeetCode 518, Medium)*

### 2. Range-Accelerated, Interval & Bitmask DP
- **Learning Bitmask DP *(extra)*:**
  - [x] [Hamiltonian Flights](https://cses.fi/problemset/task/1690) *(CSES — `dp[mask][last]` path counting)*
  - [x] [Traveling Salesman among Aerial Cities](https://atcoder.jp/contests/abc180/tasks/abc180_e) *(AtCoder ABC180 E — `dp[mask][last]` min-cost TSP)*
- **Base:**
  - [x] [Increasing Subsequence](https://cses.fi/problemset/task/1145) *(CSES)*
  - [x] [Removal Game](https://cses.fi/problemset/task/1097) *(CSES)*
  - [x] [Elevator Rides](https://cses.fi/problemset/task/1653) *(CSES)*
- **Builds on it:**
  - [x] [Increasing Subsequence II](https://cses.fi/problemset/task/1748) *(CSES)*
  - [ ] [Smooth Subsequence](https://atcoder.jp/contests/abc339/tasks/abc339_e) *(AtCoder ABC339 E, diff 1109)*
  - [ ] [Longest Increasing Subsequence II](https://leetcode.com/problems/longest-increasing-subsequence-ii/) *(LeetCode 2407, Hard)*
  - [ ] [Flowers](https://atcoder.jp/contests/dp/tasks/dp_q) *(AtCoder EDPC)*
  - [ ] [Slimes](https://atcoder.jp/contests/dp/tasks/dp_n) *(AtCoder EDPC)*
  - [ ] [Maximum Sum of Products](https://codeforces.com/problemset/problem/1519/D) *(CF Edu 1600)*
  - [x] [Matching](https://atcoder.jp/contests/dp/tasks/dp_o) *(AtCoder EDPC — $O(N \cdot 2^N)$ bitmask DP)*
  - [ ] [Counting Tilings](https://cses.fi/problemset/task/2181) *(CSES)*

### 3. State-Space BFS & Layered Dijkstra
- **Base:**
  - [x] [Flight Discount](https://cses.fi/problemset/task/1195) *(CSES)*
  - [x] [Multiply and Rotate](https://atcoder.jp/contests/abc235/tasks/abc235_d) *(ABC235 D)*
- **Builds on it:**
  - [ ] [Crystal Switches](https://atcoder.jp/contests/abc277/tasks/abc277_e) *(AtCoder ABC277 E, diff 1183)*
  - [ ] [Shortest Path 3](https://atcoder.jp/contests/abc362/tasks/abc362_d) *(AtCoder ABC362 D, diff 634)*
  - [ ] [Medicines on Grid](https://atcoder.jp/contests/abc348/tasks/abc348_d) *(AtCoder ABC348 D, diff 1108)*
  - [ ] [Art Gallery on Graph](https://atcoder.jp/contests/abc305/tasks/abc305_e) *(AtCoder ABC305 E, diff 1158)*
  - [ ] [Souvenir](https://atcoder.jp/contests/abc286/tasks/abc286_e) *(AtCoder ABC286 E, diff 1128)*
  - [ ] [Required Length](https://codeforces.com/problemset/problem/1681/D) *(CF Edu 1700)*
  - [ ] [Minimum Cost to Make at Least One Valid Path in a Grid](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/) *(LeetCode 1368, Hard)*
  - [ ] [Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) *(LeetCode 787, Medium)*
  - [ ] [Shortest Path Visiting All Nodes](https://leetcode.com/problems/shortest-path-visiting-all-nodes/) *(LeetCode 847, Hard — `(node, mask)` BFS)*
  - [ ] [High Score](https://cses.fi/problemset/task/1673) *(CSES)*
  - [ ] [Investigation](https://cses.fi/problemset/task/1202) *(CSES)*

### 4. Tree DP, Rerooting & Binary Lifting
- **Base:**
  - [x] [Tree Distances II](https://cses.fi/problemset/task/1133) *(CSES)*
  - [x] [Company Queries II](https://cses.fi/problemset/task/1688) *(CSES)*
- **Builds on it:**
  - [x] [Independent Set](https://atcoder.jp/contests/dp/tasks/dp_p) *(AtCoder EDPC)*
  - [ ] [Subtree](https://atcoder.jp/contests/dp/tasks/dp_v) *(AtCoder EDPC)*
  - [ ] [Maximize the Root](https://codeforces.com/problemset/problem/1997/D) *(CF Edu 1500)*
  - [ ] [Tree Jumps](https://codeforces.com/problemset/problem/2070/D) *(CF Edu 1600)*
  - [ ] [Tree Matching](https://cses.fi/problemset/task/1130) *(CSES)*
  - [ ] [Subtree Queries](https://cses.fi/problemset/task/1137) *(CSES)*
  - [ ] [Path Queries](https://cses.fi/problemset/task/1138) *(CSES)*

### 5. DSU, DAGs & Topological Ordering
- **Base:**
  - [x] [Road Construction](https://cses.fi/problemset/task/1676) *(CSES)*
  - [x] [Longest Flight Route](https://cses.fi/problemset/task/1680) *(CSES)*
- **Builds on it:**
  - [ ] [New Friends](https://atcoder.jp/contests/abc350/tasks/abc350_d) *(AtCoder ABC350 D, diff 773)*
  - [ ] [K-th Largest Connected Components](https://atcoder.jp/contests/abc372/tasks/abc372_e) *(AtCoder ABC372 E, diff 1042)*
  - [ ] [Process Restricted Friend Requests](https://leetcode.com/problems/process-restricted-friend-requests/) *(LeetCode 2076, Hard)*
  - [ ] [Build a Matrix With Conditions](https://leetcode.com/problems/build-a-matrix-with-conditions/) *(LeetCode 2392, Hard)*
  - [ ] [Number of Ways to Arrive at Destination](https://leetcode.com/problems/number-of-ways-to-arrive-at-destination/) *(LeetCode 1976, Medium)*

### 6. Binary Search + Prefix / Difference / Contribution Tricks
- **Base:**
  - [x] [Factory Machines](https://cses.fi/problemset/task/1620) *(CSES)*
  - [x] [Subarray Sums II](https://cses.fi/problemset/task/1661) *(CSES)*
- **Builds on it:**
  - [ ] [Limited Repainting](https://codeforces.com/problemset/problem/2070/C) *(CF Edu 1500)*
  - [ ] [Increase Subarray Sums](https://codeforces.com/problemset/problem/1644/C) *(CF Edu 1400)*
  - [ ] [I Hate Sigma Problems](https://atcoder.jp/contests/abc371/tasks/abc371_e) *(AtCoder ABC371 E, diff 981)*
  - [ ] [Another Sigma Problem](https://atcoder.jp/contests/abc353/tasks/abc353_d) *(AtCoder ABC353 D, diff 844)*
  - [ ] [Sum of XOR Functions](https://codeforces.com/problemset/problem/1879/D) *(CF Edu 1700)*

### 7. Two Pointers, Sliding Window & Monotonic Stack / Deque
- **Base:**
  - [ ] [Nearest Smaller Values](https://cses.fi/problemset/task/1645) *(CSES)*
  - [ ] [Sliding Window Median](https://cses.fi/problemset/task/1076) *(CSES)*
- **Builds on it:**
  - [ ] [Sliding Window Minimum](https://cses.fi/problemset/task/3221) *(CSES)*
  - [ ] [Sliding Window Distinct Values](https://cses.fi/problemset/task/3222) *(CSES)*
  - [ ] [Max Min](https://atcoder.jp/contests/abc247/tasks/abc247_e) *(AtCoder ABC247 E, diff 1256)*
  - [ ] [Unstable String](https://codeforces.com/problemset/problem/1535/C) *(CF Edu 1400)*
  - [ ] [Binary String](https://codeforces.com/problemset/problem/1680/C) *(CF Edu 1600)*
  - [ ] [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) *(LeetCode 84, Hard)*
  - [ ] [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) *(LeetCode 239, Hard)*
  - [ ] [Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit](https://leetcode.com/problems/longest-continuous-subarray-with-absolute-diff-less-than-or-equal-to-limit/) *(LeetCode 1438, Medium)*

### 8. Segment Tree, Fenwick Tree (BIT) & Coordinate Compression
- **Learning ST *(extra)*:**
  - [x] [Static Range Sum Queries](https://cses.fi/problemset/task/1646) *(CSES — prefix sums warm-up)*
  - [x] [Dynamic Range Sum Queries](https://cses.fi/problemset/task/1648) *(CSES — first Segment Tree)*
- **Base:**
  - [x] [Dynamic Range Minimum Queries](https://cses.fi/problemset/task/1649) *(CSES)*
  - [x] [Salary Queries](https://cses.fi/problemset/task/1144) *(CSES)*
- **Builds on it:**
  - [x] [Hotel Queries](https://cses.fi/problemset/task/1143) *(CSES)*
  - [x] [Covered Points Count](https://codeforces.com/problemset/problem/1000/C) *(CF — USACO Guide)*
  - [x] [Static Range Queries](https://codeforces.com/gym/102951/problem/D) *(CF — USACO Guide)*
  - [x] [Subarray Sum Queries](https://cses.fi/problemset/task/1190) *(CSES)*
  - [x] [Range Updates and Sums](https://cses.fi/problemset/task/1735) *(CSES)*
  - [x] [Count of Smaller Numbers After Self](https://leetcode.com/problems/count-of-smaller-numbers-after-self/) *(LeetCode 315, Hard)*
  - [x] [Reverse Pairs](https://leetcode.com/problems/reverse-pairs/) *(LeetCode 493, Hard)*

### 9. Bitmasks, Prefix XOR & Binary Trie
- **Base:**
  - [x] [Maximum Xor Subarray](https://cses.fi/problemset/task/1655) *(CSES)*
- **Builds on it:**
  - [ ] [Xor Sum 4](https://atcoder.jp/contests/abc147/tasks/abc147_d) *(AtCoder ABC147 D, diff 1205)*
  - [ ] [Vasiliy's Multiset](https://codeforces.com/problemset/problem/706/D) *(CF 1800)*
  - [ ] [Lisa and the Martians](https://codeforces.com/problemset/problem/1851/F) *(CF 1800)*
  - [ ] [Maximum XOR of Two Numbers in an Array](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/) *(LeetCode 421, Medium)*
  - [ ] [Maximum XOR With an Element From Array](https://leetcode.com/problems/maximum-xor-with-an-element-from-array/) *(LeetCode 1707, Hard)*

### 10. Modular Math, GCD & Combinatorial DP
- **Learning GCD & Divisors *(extra tracking)*:**
  - [x] [Row GCD](https://codeforces.com/problemset/problem/1458/A) *(CF 1600)*
  - [x] [Partitioning the Array](https://codeforces.com/problemset/problem/1920/C) *(CF 1600)*
  - [x] [Binomial Coefficients](https://cses.fi/problemset/task/1079) *(CSES — direct `Comb::nCr` reuse)*
- **Base:**
  - [x] [Exponentiation II](https://cses.fi/problemset/task/1712) *(CSES)*
  - [x] [Distributing Apples](https://cses.fi/problemset/task/1716) *(CSES)*
- **Builds on it:**
  - [x] [GCD on Blackboard](https://atcoder.jp/contests/abc125/tasks/abc125_c) *(AtCoder ABC125 C — USACO Guide)*
  - [x] [Disjoint Set of Common Divisors](https://atcoder.jp/contests/abc142/tasks/abc142_d) *(AtCoder ABC142 D, diff 827)*
  - [x] [Div Game](https://atcoder.jp/contests/abc169/tasks/abc169_d) *(AtCoder ABC169 D — USACO Guide)*
  - [x] [Orac and LCM](https://codeforces.com/contest/1349/problem/A) *(CF — USACO Guide)*
  - [x] [Sum of Divisors](https://cses.fi/problemset/task/1082) *(CSES — $O(\sqrt{N})$ harmonic floor-division grouping)*
  - [x] [Candies](https://atcoder.jp/contests/dp/tasks/dp_m) *(AtCoder EDPC)*
  - [x] [Grid 2](https://atcoder.jp/contests/dp/tasks/dp_y) *(AtCoder EDPC)*
  - [x] [Two Colors](https://codeforces.com/problemset/problem/2075/C) *(CF Edu 1500)*
  - [x] [Christmas Tree Decoration](https://codeforces.com/problemset/problem/2182/D) *(CF Edu 1600)*

### 11. Functional Graphs, SCC, 2-SAT & Bridges
- **Base:**
  - [x] [Planets and Kingdoms](https://cses.fi/problemset/task/1683) *(CSES)*
  - [x] [Giant Pizza](https://cses.fi/problemset/task/1684) *(CSES)*
- **Builds on it:**
  - [ ] [Teleporter](https://atcoder.jp/contests/abc167/tasks/abc167_d) *(AtCoder ABC167 D, diff 754)*
  - [ ] [Reachability in Functional Graph](https://atcoder.jp/contests/abc357/tasks/abc357_e) *(AtCoder ABC357 E, diff 1295)*
  - [ ] [Longest Cycle in a Graph](https://leetcode.com/problems/longest-cycle-in-a-graph/) *(LeetCode 2360, Hard)*
  - [ ] [Critical Connections in a Network](https://leetcode.com/problems/critical-connections-in-a-network/) *(LeetCode 1192, Hard)*
  - [ ] [Round Trip II](https://cses.fi/problemset/task/1678) *(CSES)*
  - [ ] [Coin Collector](https://cses.fi/problemset/task/1686) *(CSES)*
  - [ ] [Planets Queries I](https://cses.fi/problemset/task/1750) *(CSES)*

### 12. String Hashing, KMP & Prefix-Trie Matching
- **Base:**
  - [ ] [String Matching](https://cses.fi/problemset/task/1753) *(CSES)*
  - [ ] [Finding Borders](https://cses.fi/problemset/task/1732) *(CSES)*
- **Builds on it:**
  - [ ] [Finding Periods](https://cses.fi/problemset/task/1733) *(CSES)*
  - [ ] [Word Combinations](https://cses.fi/problemset/task/1731) *(CSES)*
  - [ ] [Fixed Prefix Permutations](https://codeforces.com/problemset/problem/1792/D) *(CF Edu 1700)*
  - [ ] [Binary String Copying](https://codeforces.com/problemset/problem/1849/C) *(CF Edu 1600)*
  - [ ] [Torn Lucky Ticket](https://codeforces.com/problemset/problem/1895/C) *(CF Edu 1400)*
  - [ ] [Longest Happy Prefix](https://leetcode.com/problems/longest-happy-prefix/) *(LeetCode 1392, Hard)*
  - [ ] [Shortest Palindrome](https://leetcode.com/problems/shortest-palindrome/) *(LeetCode 214, Hard — KMP over `s + '#' + rev(s)`)*

### 13. Digit DP & Probability / Expected-Value DP
- **Learning Digit DP *(extra)*:**
  - [x] [Digit Sum](https://www.spoj.com/problems/PR003004/) *(SPOJ — first Digit DP)*
- **Base:**
  - [x] [Counting Numbers](https://cses.fi/problemset/task/2220) *(CSES)*
- **Builds on it:**
  - [ ] [Digit Sum](https://atcoder.jp/contests/dp/tasks/dp_s) *(AtCoder EDPC)*
  - [ ] [Number of Digit One](https://leetcode.com/problems/number-of-digit-one/) *(LeetCode 233, Hard)*
  - [ ] [Numbers With Repeated Digits](https://leetcode.com/problems/numbers-with-repeated-digits/) *(LeetCode 1012, Hard)*
  - [ ] [Dice Probability](https://cses.fi/problemset/task/1725) *(CSES)*
  - [ ] [Coins](https://atcoder.jp/contests/dp/tasks/dp_i) *(AtCoder EDPC)*
  - [ ] [Sushi](https://atcoder.jp/contests/dp/tasks/dp_j) *(AtCoder EDPC)*
  - [ ] [Segments Covering](https://codeforces.com/problemset/problem/2125/D) *(CF Edu 1600)*

### 14. CSES Fundamentals Top-Up *(Anti-Decay & Variety Pool)*
> **Standalone basics from the CSES 117/400 audit.** Don't grind this as a single block — pull 1 occasionally as an anti-decay / weekend-variety rep (and do the 3 Geometry tasks together whenever you want basic 2D coverage).
- **Math & Games:**
  - [ ] [Prime Multiples](https://cses.fi/problemset/task/2185) *(CSES)*
  - [ ] [Fibonacci Numbers](https://cses.fi/problemset/task/1722) *(CSES)*
  - [ ] [Stick Game](https://cses.fi/problemset/task/1729) *(CSES)*
  - [ ] [Nim Game I](https://cses.fi/problemset/task/1730) *(CSES)*
- **Range / Query Classics:**
  - [ ] [Static Range Minimum Queries](https://cses.fi/problemset/task/1647) *(CSES)*
  - [ ] [Distinct Values Queries](https://cses.fi/problemset/task/1734) *(CSES)*
- **General Classics & I/O:**
  - [ ] [Meet in the Middle](https://cses.fi/problemset/task/1628) *(CSES)*
  - [ ] [Hidden Integer](https://cses.fi/problemset/task/3112) *(CSES)*
- **Geometry Basics:**
  - [ ] [Point Location Test](https://cses.fi/problemset/task/2189) *(CSES)*
  - [ ] [Line Segment Intersection](https://cses.fi/problemset/task/2190) *(CSES)*
  - [ ] [Polygon Area](https://cses.fi/problemset/task/2191) *(CSES)*

---

## Quick C++20 STL & Trap Cheat Sheet

| Need | STL Tool | Complexity | Classic Trap |
| :--- | :--- | :--- | :--- |
| Sort / Reverse / Min-Max | `ranges::sort(v)`, `ranges::reverse(v)`, `*ranges::min_element(v)` | $O(N \log N)$ / $O(N)$ | — |
| Deduplicate / Compress | `ranges::sort(v); v.erase(unique(all(v)), v.end());` | $O(N \log N)$ | Must sort before `unique` |
| Binary search on sorted vector | `lower_bound(all(v), x)` ($\ge x$), `upper_bound(all(v), x)` ($> x$) | $O(\log N)$ | `lower_bound(all(st), x)` on a `set` is $O(N)$; use `st.lower_bound(x)` |
| Maintain sorted multiset | `multiset<int>` + `.erase(ms.find(x))` | $O(\log N)$ | `ms.erase(x)` deletes **all** copies of `x` |
| Min-heap | `priority_queue<int, vector<int>, greater<int>>` | $O(\log N)$ | Default `priority_queue` is max-heap |
| Check membership (C++20) | `st.contains(x)`, `mp.contains(k)` | $O(\log N)$ / $O(1)$ | `mp[k]` inserts a default `0` if missing |
| Order statistics ($k$-th, count $< x$) | `oset` (`pb_ds`): `*s.find_by_order(k)`, `s.order_of_key(x)` | $O(\log N)$ | Use `pair<int,int>` if duplicates needed |
| Prefix sums / total sum | `partial_sum(all(v), p.begin())`, `accumulate(all(v), 0LL)` | $O(N)$ | `0` instead of `0LL` overflows 32-bit `int` |
| Fast boolean DP / reachability | `bitset<N>` (`bs \|= (bs << w)`) | $O(N / 64)$ | `N` must be a compile-time constant |
| Safe signed size (C++20) | `std::ssize(v)` | $O(1)$ | `v.size() - 1` underflows when `v` is empty |
