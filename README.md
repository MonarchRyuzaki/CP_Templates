# `cp.py` — Lightweight CP Workflow CLI

A zero-dependency Python 3 CLI for [CP_Templates](.) focused on **technique-driven practice** (**AtCoder**, **Codeforces**, **CSES**, **LeetCode**, **CP-Algorithms**, and **USACO Guide**) without browser tab clutter—built for both human workflows and AI coding coaches ([AGENTS.md](AGENTS.md)).

---

## Requirements
- Python 3.10+ (stdlib only — no `pip install` needed)
- `g++` supporting `-std=c++20` (for `test`)

---

## Quick Start (Typical Session)

```bash
# 1. Find an unattempted AtCoder ABC D/E problem in difficulty 1100–1500
python3 cp.py pick --source atcoder --min-diff 1100 --max-diff 1500 --random

# 2. Fetch all sample inputs/outputs (writes .cp_samples/ and copies sample 1 -> input.txt)
python3 cp.py fetch abc350_d

# 3. Code in cf.cpp, then run all samples locally
python3 cp.py test
python3 cp.py test --debug   # ASan + UBSan + _GLIBCXX_DEBUG

# 4. Archive your AC solution and reset cf.cpp from Template.cpp
python3 cp.py reset --save abc350_d --clear-samples
```

---

## Subcommands Reference

### 1. `pick` — Find Technique-Focused Problems

Uses local JSON caches in `.cp_cache/` (7-day TTL for Kenkoooo & Codeforces; local HTML/JSON imports for CSES & LeetCode).

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--source` | `atcoder` | `atcoder`, `cf-edu` (Educational Rounds only), `cf`, `cses`, `lc`, `cpalgo`, or `usaco` |
| `--contest` | `abc` | AtCoder contest prefix (`abc`, `dp` for EDPC, `all`, or e.g. `abc3`) |
| `--task` | `d,e,f` | AtCoder task indices (comma-separated, or `all`) |
| `--min-diff` | `1000` | Minimum IRT difficulty (AtCoder) or rating (CF) |
| `--max-diff` | `1600` | Maximum IRT difficulty (AtCoder) or rating (CF) |
| `--difficulty` | `all` | LC/USACO difficulty (`easy`, `medium`, `hard`, `very easy`, `very hard`, `starred`, or `all`) |
| `--include-paid` | `false` | Include LeetCode Premium problems |
| `--tags` | `""` | CF/LC/USACO tags or `cpalgo`/`usaco` platforms (`'list'` for breakdown) |
| `--all-tags` | `false` | Require **all** tags in `--tags` instead of **any** |
| `--exclude-tags` | `""` | Tags or platforms to exclude (e.g., `"constructive algorithms,games"`) |
| `--category` | `""` | CSES/`cpalgo`/USACO category, division, or topic substring(s), or `'list'` for stats |
| `--status` | `unsolved` | Solved status filter (`unsolved`, `attempted`, `solved`, `all`) |
| `--sort` | `order` | CSES/LC sort: `order`, `solves` (AC/rate desc), or `hardest` (AC rate asc) |
| `--user` | `""` | AtCoder/CF handle (overrides configured default) |
| `--limit` | `12` | Max problems to display |
| `--random` | `false` | Shuffle matches instead of sorting |
| `--refresh` | `false` | Force re-download of cached API / guide data (preserves imported CSES statuses) |
| `--no-spoilers` | `false` | Hide `[tags]` and category/module info in `pick` output |
| `--spoilers` | `false` | Temporarily show `[tags]` even when `hints off` is active |
| `--json` | `false` | Output structured JSON (supported on `pick`, `fetch`, `sample`, `test`, `stress`, `review`, `config`) |

**Useful Presets:**

```bash
# Educational DP Contest (EDPC) full list
python3 cp.py pick --source atcoder --contest dp --task all --limit 26

# AtCoder ABC D/E/F in 1100–1500, excluding problems already solved by <handle>
python3 cp.py pick --source atcoder --task d,e,f --min-diff 1100 --max-diff 1500 --user <handle>

# Educational Codeforces DP / Graph / Tree problems (1400–1600) without ad-hoc games/constructives
python3 cp.py pick --source cf-edu --tags dp,graphs,trees --exclude-tags "constructive algorithms,games" --min-diff 1400 --max-diff 1600

# CSES category progress summary, or unsolved DP/Tree tasks
python3 cp.py pick --source cses --category list
python3 cp.py pick --source cses --category dp,tree --status unsolved

# LeetCode free Medium/Hard DP or Graph problems (supports shorthands: dp, dsu, bfs, dfs, bit, segtree)
python3 cp.py pick --source lc --tags list
python3 cp.py pick --source lc --difficulty hard --tags dp,graph,union-find --random

# CP-Algorithms categories, platforms, or practice problems (CF, CSES, SPOJ, UVa, etc.)
python3 cp.py pick --source cpalgo --category list
python3 cp.py pick --source cpalgo --category "disjoint set"
python3 cp.py pick --source cpalgo --category segment --tags cf,spoj --random

# USACO Guide divisions, starred Gold problems, or specific modules
python3 cp.py pick --source usaco --category list
python3 cp.py pick --source usaco --category gold --difficulty easy,medium,starred --random
```

---

### 1b. First-Time Setup for New Users (`CSES` & `LeetCode`)

**AtCoder & Codeforces** work automatically on first run (no login or export required).

#### CSES Setup
- **Public list (no solved tracking):** Works out of the box on first run:
  ```bash
  python3 cp.py pick --source cses --refresh --category list
  ```
- **With your personal solved/attempted badges:**
  1. Log into `https://cses.fi/problemset/` in your browser.
  2. Save the page (**`Ctrl+S`** → *Webpage, HTML Only*).
  3. Import it (and delete any companion `*_files/` folder if your browser saved one):
     ```bash
     python3 cp.py import-cses <path/to/cses_tasks.html>
     ```

#### LeetCode Setup
Because LeetCode sits behind Cloudflare, export the problem list once from your own browser:

- **With topic tags (`dp`, `graph`, `union-find`, etc.):**
  1. Open `https://leetcode.com/problemset/` in your browser (log in if you want your `ac`/`notac` status included).
  2. Print the export script in your terminal:
     ```bash
     python3 cp.py lc-snippet
     ```
     Or copy-paste directly into your browser DevTools Console (**`Ctrl+Shift+J`**, type `allow pasting` first if prompted):
     ```js
     (async () => {
       const query = `
         query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
           problemsetQuestionList: questionList(
             categorySlug: $categorySlug, limit: $limit, skip: $skip, filters: $filters
           ) {
             total: totalNum
             questions: data {
               frontendQuestionId: questionFrontendId
               title
               titleSlug
               difficulty
               acRate
               paidOnly: isPaidOnly
               status
               topicTags { name slug }
             }
           }
         }`;
       const all = [];
       let skip = 0, total = Infinity;
       while (skip < total) {
         const res = await fetch('/graphql/', {
           method: 'POST',
           headers: { 'Content-Type': 'application/json' },
           body: JSON.stringify({ query, variables: { categorySlug: '', skip, limit: 200, filters: {} } })
         });
         const json = await res.json();
         const list = json.data.problemsetQuestionList;
         total = list.total;
         all.push(...list.questions);
         skip += list.questions.length;
         console.log(`Fetched ${all.length} / ${total}`);
         if (!list.questions.length) break;
       }
       const a = document.createElement('a');
       a.href = URL.createObjectURL(new Blob([JSON.stringify(all, null, 2)], { type: 'application/json' }));
       a.download = 'leetcode_problems.json';
       a.click();
     })();
     ```
  3. Import the downloaded file:
     ```bash
     python3 cp.py import-lc <path/to/leetcode_problems.json>
     ```
- **Zero-code alternative (no topic tags):** Open `https://leetcode.com/api/problems/all/` in your logged-in browser, press **`Ctrl+S`**, and run `python3 cp.py import-lc <path/to/saved.json>`.

---

### 2. `fetch <target>` — Download Sample Cases

Accepts:
- **AtCoder ID or URL:** `abc350_d`, `dp_d`, or `https://atcoder.jp/contests/abc350/tasks/abc350_d`
- **CSES ID or URL:** `1643`, or `https://cses.fi/problemset/task/1643`
- **Codeforces ID or URL:** `1795C` or `https://codeforces.com/problemset/problem/1795/C`

Saves `sample_1.in`, `sample_1.out`, ... plus a spoiler-free `statement.md` and `meta.json` inside `.cp_samples/`, and copies `sample_1.in` into `input.txt` so VS Code's `Run C++` task also works immediately.

> **Note on blocked sites (CF / USACO.org / SPOJ):** If automated HTML fetch returns 403, add samples manually without leaving the terminal:
> ```bash
> python3 cp.py sample add                # interactive paste (end blocks with === or Ctrl+D)
> python3 cp.py sample add --clipboard    # read input from clipboard
> python3 cp.py sample list               # inspect .cp_samples/
> ```

---

### 3. `test [source]` — Compile & Check All Samples

```bash
python3 cp.py test              # compiles cf.cpp with -O2 and runs all .cp_samples/sample_*.in
python3 cp.py test --debug      # compiles with -g -fsanitize=address,undefined -D_GLIBCXX_DEBUG
python3 cp.py test foo.cpp      # test a different file
python3 cp.py test --timeout 2  # custom per-sample timeout (seconds)
```

Matches [.vscode/tasks.json](.vscode/tasks.json) compiler flags, compares stdout line-by-line (ignoring trailing spaces/newlines), and prints expected vs. actual output on failure.

---

### 4. `stress` — Find Minimal Counterexamples Automatically

```bash
python3 cp.py stress --gen gen.py --brute brute.cpp --iters 200 --debug
```

Runs `gen <iter>` + `brute` against your solution (`cf.cpp` or configured `source_file`). On the first mismatch, RE, or TLE, it stops and saves `.cp_samples/stress_fail.in`, `.exp`, and `.got` (plus copies the failing input to `input.txt`). Supports `.py` or `.cpp` for `--gen`, `--brute`, and optional `--checker`.

---

### 5. `reset` & `review` — Archive, Log History & Spaced Repetition

```bash
python3 cp.py reset --save abc350_d --clear-samples
python3 cp.py reset --save cses_1097 --outcome hinted --mistakes "dp-state,overflow" --notes "0LL in accumulate" --clear-samples
python3 cp.py review               # show due upsolves / hinted items & top mistake tags
python3 cp.py review --all         # inspect full training log
```

- `--save <name>`: Copies `cf.cpp` into `solved/<name>.cpp`, logs metadata to `history.jsonl`, and resets from [Template.cpp](Template.cpp).

---

### 6. `config` — Portable User Preferences

```bash
python3 cp.py config show
python3 cp.py config set atcoder_user <handle>
python3 cp.py config set cf_user <handle>
python3 cp.py config set source_file cf.cpp
```

Stored in `.cp_cache/config.json` (gitignored) so anyone cloning the repo can set handles, compiler flags, or file names without modifying `cp.py`.

---

### 7. `hints` — Disable/Enable Spoilers Everywhere

Want zero tag or technique hints while practicing?

```bash
python3 cp.py hints off      # hides [tags] in `pick` AND strips `— <hint>` from cp_weekly_plan.md
python3 cp.py hints on       # restores all checklist hints and [tags]
python3 cp.py hints status   # check current spoiler state
```

Or pass `--no-spoilers` / `--spoilers` per command on `pick` without changing the saved setting.

---

### 8. `cpalgo-doc` & `usaco-doc` — Sync Reference Pages

```bash
python3 cp.py cpalgo-doc --refresh   # writes cp_algorithms.md
python3 cp.py usaco-doc --refresh    # writes usaco_guide.md
```

Generates [cp_algorithms.md](cp_algorithms.md) and [usaco_guide.md](usaco_guide.md) (preserving any `[x]` checkboxes you've already ticked).

> **Maintenance:** If any upstream API/HTML source changes or breaks, copy-paste the **Source Audit Prompt** in [AGENTS.md](AGENTS.md#5-source-audit-prompt-if-any-source-breaks-or-goes-outdated) to an AI agent to check all endpoints at once.

---

## Generated Directories
- `.cp_cache/` — Cached API/guide JSON and `config.json` (gitignored).
- `history.jsonl` — Git-tracked training log powering `cp.py review` and targeted recommendations.
- `.cp_samples/` — Active problem's `sample_*.in`/`.out`, `statement.md`, `meta.json`, and `stress_fail.*` (gitignored).
- `solved/` — Optional archived solutions created by `cp.py reset --save <name>` (gitignored).
