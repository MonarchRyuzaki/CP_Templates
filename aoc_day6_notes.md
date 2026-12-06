# AoC Day 6 (Part 2) — Clean Explanation (Zero LaTeX)

This explains the exact geometry and the clean code in `cf.cpp` using plain numbers and diagrams.

---

## 1. The Core Mental Model (Origin + Two Arrows)

Your reconstructed `grid[i][j]` is already a valid layout of the lights—it might just be rotated, flipped, and shifted compared to the real coordinates.

Pick **light `1`** as your anchor / origin in both worlds:
- Local grid position of light `1`: `pos[1] = (r1, c1)`
- Real target coordinate of light `1`: `new_pos[1] = (X1, Y1)`

For any other light `id` at `pos[id] = (r, c)`:
- Moving from light `1` to `id` in your `grid` takes:
  - `dr = r - r1` row steps
  - `dc = c - c1` column steps

Now ask **two simple questions**:
1. When you take `+1` step down a **row** (`dr` increases by `1`), what `(dx, dy)` step happens in real coordinates? Call this arrow `u = (ux, uy)`.
2. When you take `+1` step right along a **column** (`dc` increases by `1`), what `(dx, dy)` step happens in real coordinates? Call this arrow `v = (vx, vy)`.

Once you know those two arrows `u` and `v`, **every single light** lands at:

```text
X = X1 + dr * ux + dc * vx
Y = Y1 + dr * uy + dc * vy
```

No `UDLR` arrays, no `if/else` sign flips—`ux, uy, vx, vy` already carry the `+1 / -1 / 0` signs directly.

---

## 2. Concrete Trace on the `3 x 3` Sample

Your `constructGridLayout` built this grid on the sample:

```text
row 0:  2   5   7
row 1:  9   6   8
row 2:  4   1   3
```

Local `(r, c)` positions and target `(X, Y)` coordinates:
- Light `1`: `pos = (2, 1)`  -->  target `(11, 20)`
- Light `2`: `pos = (0, 0)`  -->  target `(10, 22)`
- Light `3`: `pos = (2, 2)`  -->  target `(12, 20)`
- Light `7`: `pos = (0, 2)`  -->  expected `(12, 22)`

First subtract light `1` everywhere:
- Light `2`: `(dr, dc) = (0 - 2, 0 - 1) = (-2, -1)`
- Light `3`: `(dr, dc) = (2 - 2, 2 - 1) = ( 0, +1)`
- Light `7`: `(dr, dc) = (0 - 2, 2 - 1) = (-2, +1)`

Try the arrows `u = (0, -1)` and `v = (1, 0)`:
- Check light `3` `(dr = 0, dc = 1)`:
  - `X = 11 + 0*(0) + 1*(1)  = 12`  (matches `12`)
  - `Y = 20 + 0*(-1) + 1*(0) = 20`  (matches `20`)
- Check light `2` `(dr = -2, dc = -1)`:
  - `X = 11 + (-2)*(0) + (-1)*(1)  = 10` (matches `10`)
  - `Y = 20 + (-2)*(-1) + (-1)*(0) = 22` (matches `22`)
- Compute light `7` `(dr = -2, dc = 1)`:
  - `X = 11 + (-2)*(0) + 1*(1)  = 12`
  - `Y = 20 + (-2)*(-1) + 1*(0) = 22`  --> **`12,22`**!

---

## 3. Why Do We Need 3 Anchor Points (`1, 2, 3`)?

- **1 point (`1`):** Only pins the starting location `(X1, Y1)`. All 8 rotations/flips are still free.
- **2 points (`1` and `3`, or `1` and `2`):** Fixes the line between those two points, **but you can still mirror-flip across that line** without moving either point:

```text
Same line (y = 20) keeps 1 and 3 fixed, but flips the rest left vs right:

Mirror left (y = 18..20):          Mirror right (y = 20..22):
 2    9    4                        4    9    2
 5    6    1   <-- (11, 20)         1    6    5   <-- (11, 20)
 7    8    3   <-- (12, 20)         3    8    7   <-- (12, 20)
```

- Even if 2 points are diagonal like `(0, 0)` and `(1, 1)`, swapping `row` and `col` (flipping across the 45-degree diagonal `x = y`) leaves both `(0, 0)` and `(1, 1)` untouched.
- **3rd point (`2`):** Sits off that line, so it breaks the mirror flip and locks `u` and `v` uniquely.

---

## 4. Why Checking All 8 `(u, v)` Pairs Works in Code

Instead of solving algebra or writing `if/else` cases for all directions:

1. There are only **4** cardinal unit arrows:
   `dirs = {(1, 0), (-1, 0), (0, 1), (0, -1)}`
2. Because row and column axes in a grid must be **perpendicular**:
   - Pick any `u` from `dirs` (4 choices).
   - Pick any `v` from `dirs` that is perpendicular to `u` (`u.x * v.x + u.y * v.y == 0` — only 2 choices left for each `u`, so **8 pairs total**).
   - Those 8 pairs `(u, v)` are literally the **4 rotations x 2 flips** of the grid!
3. For each pair `(u, v)`:
   - Check if `map_pt(u, v, 2) == new_pos[2]` and `map_pt(u, v, 3) == new_pos[3]`.
   - When both match, plug `2026` into the exact same `map_pt(u, v, 2026)` formula.

On your real puzzle input (`41 x 41`), the unique matching pair is:
- `u = (1, 0)`  (`+1` row moves `+1` in `X`)
- `v = (0, -1)` (`+1` col moves `-1` in `Y`)

Giving:
- **Part 1:** `1500`
- **Part 2:** `27,44`
