# Math, GCD & Combinatorics Cheatsheet

> Earned formulas only — each with the 2-line **why** so it sticks without memorizing blindly.
> Templates: [nCr.cpp](nCr.cpp) (`Comb`), [Template.cpp](Template.cpp) (`expo`, `mod_*`).

---

## 1. GCD & Congruences
- **Two numbers:** $\gcd(x, y) = \gcd(x - y, y)$
  - *Why:* If $d \mid x$ and $d \mid y$, then $d \mid (x - y)$. Conversely, if $d \mid y$ and $d \mid (x - y)$, adding $y$ back gives $d \mid x$. Same common divisors $\implies$ same GCD.
- **$n$ numbers** *(CF `1458A`)*:
  $$\gcd(A_1, A_2, \dots, A_n) = \gcd(A_1,\; A_2 - A_1,\; \dots,\; A_n - A_1)$$
  - *Why:* Same proof — $d$ divides every $A_i \iff d$ divides $A_1$ and every $A_i - A_1$ (adding $A_1$ back recovers each $A_i$). When you shift every $A_i \to A_i + x$, the constant $x$ cancels out of every difference $(A_i + x) - (A_1 + x) = A_i - A_1$.
- **Equal remainders** *(CF `1920C`)*:
  $$a \equiv b \pmod m \iff m \mid (a - b)$$
  - *Why:* Write $a = q_1 m + r$ and $b = q_2 m + r$. Subtracting kills $r$: $a - b = (q_1 - q_2)m$.
  - `gcd` of **values** forces remainder **`0`** *(counterexample: `[1, 3, 5]` has $\gcd = 1$, yet all $\equiv 1 \pmod 2$)*.
  - `gcd` of **differences** allows **any** equal remainder $r$ (check `g != 1` when you need *some* $m \ge 2$; `g == 0` means all differences are `0` $\implies$ every $m \ge 2$ works).
  - *Can you add $a_i$ back into `gcd`?* Only if $a_i$ itself is already inside the `gcd(...)`.
- **C++20 `std::gcd`:** handles `0` and negatives automatically (`gcd(x, 0) = |x|`). *(Custom `gcd` was removed from `Template.cpp` because negative diffs looped forever.)*

## 2. Divisors & Prime Factorization
- **Enumerate all divisors** of $n$ in $O(\sqrt{n})$: loop `k * k <= n`, add `k` and (if `k != n / k`) `n / k`.
  - *Why:* Divisors come in pairs $(k, n / k)$. The smaller member of every pair is $\le \sqrt{n}$; guard `k != n / k` so perfect squares aren't counted twice.
- **Prime factorization (trial division)** in $O(\sqrt{n})$ *(ABC `142D`)*: loop `i = 2` while `i * i <= n` (use `long long` so `i * i` doesn't overflow; avoids `sqrt(n)` floating-point rounding), divide out all copies of `i` (`while (n % i == 0) n /= i`), then **after the loop, if `n > 1`, count the leftover `n` as a prime factor**.
  - *Why `i * i <= n`:* Any composite number has at least one factor $\le \sqrt{n}$ (if both factors were $> \sqrt{n}$, their product would exceed $n$).
  - *Why leftover `n > 1`:* Because every smaller prime factor has already been divided out, at most **one** prime factor can be $> \sqrt{\text{original } n}$, and it must have **exponent `1`** (if $p > \sqrt{N}$ appeared twice, $p^2 > N$). If anything $> 1$ remains after checking all $i \le \sqrt{n}$, it can't be composite — any composite $r = a \cdot b$ would have $a \le \sqrt{r}$, already caught before the loop stopped (e.g. $n = 2 \cdot 1000000007$ leaves `1000000007^1`, while $n = 2 \cdot 7^2 = 98$ shrinks to `49` and catches `7 * 7 <= 49` inside the loop).
- **Harmonic floor-division grouping** in $O(\sqrt{n})$ *(CSES `1082`)*: to sum $f(i) \cdot \lfloor n / i \rfloor$ for $i = 1..n$, jump constant-quotient blocks `[l, r]` starting at `l = 1`: `q = n / l`, `r = n / q`, add `q * sum_f(l..r)`, then `l = r + 1`.
  - *Why `r = n / q`:* As $r \ge l$ increases, $\lfloor n / r \rfloor$ only decreases, so staying at quotient $q$ means $\lfloor n / r \rfloor \ge q \iff r \le n / q$. The largest integer $r$ is `n / q`.
  - *Why $O(2\sqrt{n})$ blocks:* For `l <= sqrt(n)` there are at most $\sqrt{n}$ values of `l`; for `l > sqrt(n)` the quotient `q = n / l < sqrt(n)` takes at most $\sqrt{n}$ distinct values. *(Note: `n / i == 1` only holds for `i > n / 2`, NOT `i > sqrt(n)` — e.g. `6 / 3 = 2`.)*
  - *CSES `1082`:* $\sum_{i=1}^n \sigma(i) = \sum_{i=1}^n i \cdot \lfloor n / i \rfloor$ (counts divisor `i` once for each multiple `i, 2i, ...`, **not** summing the multiples). Precompute `inv2 = mulinv(2, MOD)` once for $\sum_{i=l}^r i = \frac{r(r+1) - l(l-1)}{2} \bmod p$.

## 3. Modular Arithmetic & Fermat's Little Theorem
- **Fermat's Little Theorem** *(prime $p$, $p \nmid a$)*:
  $$a^{p - 1} \equiv 1 \pmod p$$
  - *Why ($p = 5, a = 2$):* Multiply $\{1, 2, 3, 4\}$ by $2 \pmod 5 \implies \{2, 4, 1, 3\}$ (the exact same set, just shuffled — no duplicates because if $ax \equiv ay \pmod p$ then $p \mid a(x - y)$, forcing $x = y$). Multiplying all 4 equations gives $2^4 \cdot 4! \equiv 4! \pmod 5$. Cancel $4!$ (safe since prime $p$ divides none of $1 \dots p - 1$) $\implies 2^4 \equiv 1 \pmod 5$.
- **Power tower** *(CSES `1712`)*: reduce the **exponent** mod **`MOD - 1`**, not `MOD`:
  $$a^{b^c} \equiv a^{b^c \bmod (p - 1)} \pmod p$$
  - *Why:* Write $b^c = q(p - 1) + r$. Then $a^{b^c} = (a^{p - 1})^q \cdot a^r \equiv 1^q \cdot a^r = a^r \pmod p$.
  - *Edge case in general:* If $a \equiv 0 \pmod p$ and $b^c > 0$, answer is `0` even if $b^c \bmod (p - 1) == 0$. *(On CSES `1712`, $b \le 10^9 < p - 1 = 2 \cdot 500000003$, so a nonzero multiple of $p - 1$ is impossible.)*
- **Modular inverse** *(prime $p$)*:
  $$a^{-1} \equiv a^{p - 2} \pmod p$$
  - *Why:* Split $a^{p - 1} = a \cdot a^{p - 2} \equiv 1 \pmod p$.

## 4. Combinatorics & Counting
- **Arranging identical objects (multinomial):**
  $$\frac{(n_1 + n_2 + \dots + n_k)!}{n_1!\, n_2!\, \cdots\, n_k!}$$
  - *Why:* Treat all items as distinct ($(n_1 + \dots + n_k)!$ orders), then divide out the $n_i!$ indistinguishable swaps within each identical group.
- **Stars & Bars** *(CSES `1716` — $m$ identical items into $n$ distinct bins, each $\ge 0$)*:
  $$\frac{(n + m - 1)!}{(n - 1)!\, m!} = \binom{n + m - 1}{m}$$
  - *Why:* Walk from bin `1` to bin `n` with two moves: `*` = drop 1 apple (`m` identical moves), `|` = step to next bin (`n - 1` identical moves). Every distribution maps 1-to-1 to an arrangement of those `n + m - 1` moves (e.g. `* | | *` $\to$ `[1, 0, 1]`).
  - *Variant (each bin $\ge 1$):* Give `1` item to every bin first so $m$ becomes $m - n$, then distribute freely $\implies \binom{m - 1}{n - 1}$.
- **Fast $\binom{n}{r} \bmod p$** *(see [nCr.cpp](nCr.cpp))*:
  1. Forward: `fact[i] = fact[i - 1] * i % mod`
  2. One inverse: `ifact[N] = modPow(fact[N], mod - 2)`
  3. Backward: `ifact[i] = ifact[i + 1] * (i + 1) % mod`
  - *Why:* $\frac{1}{i!} = \frac{i + 1}{(i + 1)!}$, so you only pay $O(\log \text{mod})$ for **one** inverse instead of $N$.
- **Complementary counting** *(CF `1139C`)*: `at least one` = `all` $-$ `none` *(often far easier to count configurations that completely avoid the condition)*.
- **First bad event DP** *(AtCoder `dp_y`)*: When naive complement counting subtracts a bad path multiple times (once per wall it hits), define `dp[i]` = ways to reach bad point `i` hitting **no earlier bad point** (`total(1→i) - sum_{j<i} dp[j] * ways(j→i)`), and append the target as point `N + 1`.
  - *Why no double counting:* Every bad path is charged **exactly once** — at the **first** bad point it visits (`P` through `A → B` is in `dp[A]`, already excluded from `dp[B]`). Sort row-major so any reachable `j` satisfies `j < i`, and still guard `dc < 0` (`(1, 4)` comes before `(2, 2)`).

## 5. Handy Bounds & Observations
- **Factorials vs powers of $2$** *(CF `1646C`)*: $14! \approx 8.7 \times 10^{10}$, $15! > 10^{12}$, $2^{40} > 10^{12}$.
  - *Why no duplicates with `popcount(n - sum)`:* $0!, 1!, 2!$ are already powers of $2$ (skip them). Every $k!$ for $k \ge 3$ is divisible by `3`, so it can never be a power of `2`.
- **Per-bit prefix counts** *(CF `1878E`)*: `cnt > 0` tests **OR** *(at least one element in `[l, r]` has bit `i`)*; `cnt == r - l + 1` tests **AND** *(every element has bit `i`)*.
- **Convexity of $\sum |x - y_j|$** *(CF `1528A`)*: On `[1, 5, 10]`, moving right has slope `-3` ($x < 1$), `-1` ($1 \le x \le 5$), `+1` ($5 \le x \le 10$), `+3` ($x > 10$).
  - *Why endpoints win:* Slope only ever increases $\implies$ bowl-shaped (`\__/`). From any interior point $x \in (l, r)$, sliding toward the rising side never hurts, so max on `[l, r]` is always at $l$ or $r$.
