---
name: cp-agent
description: Spoiler-free competitive programming coach using cp.py and history.jsonl.
---

# Agent & AI-Coach Guide (`CP_Templates`)

This repository is structured for **deliberate, spoiler-free competitive programming practice** with `cp.py`. When assisting a user here, prefer coaching from first principles and isolating minimal counterexamples over writing complete solutions (unless the user explicitly asks for code).

## 1. Use Structured CLI Output (`--json`)
Use `python3 cp.py ... --json` instead of scraping terminal formatting:

- **Pick problems (respects `hints off` / `no_spoilers`):**
  - `python3 cp.py pick --source atcoder --min-diff 1100 --max-diff 1500 --random --json`
  - `python3 cp.py pick --source usaco --category gold --difficulty medium,starred --json`
  - `python3 cp.py pick --source cpalgo --category "disjoint set" --json`
  - `python3 cp.py pick --source cses --category list --json`
  - When `spoilers_hidden` is `true`, do **not** reveal topic tags, module names, or algorithm classifications unless the user asks for a hint.

- **Read the local problem statement (spoiler-free):**
  - `python3 cp.py fetch <target> --json` downloads samples into `.cp_samples/sample_*.in/.out` and writes a clean, tag-free `.cp_samples/statement.md` plus `.cp_samples/meta.json`.
  - Read `.cp_samples/statement.md` to check constraints, limits, and I/O format before discussing bounds or complexity.
  - If an online judge blocks `fetch` (e.g., Codeforces 403, SPOJ, USACO.org), ask the user to add samples with `python3 cp.py sample add` (or `--clipboard` / `--in` / `--out`).

- **Compile & run with sanitizers:**
  - `python3 cp.py test --debug --json` compiles with `-fsanitize=address,undefined -D_GLIBCXX_DEBUG` and returns structured per-sample results (`PASS`, `FAIL`, `RE`, `TLE`, `stderr`, `expected`, `got`).

## 2. Isolate Minimal Counterexamples (`stress`)
When the user's code passes samples but fails on WA, write a tiny random generator + brute-force checker (targeting small bounds like $N \le 6$) and run:

```bash
python3 cp.py stress --gen gen.py --brute brute.cpp --iters 200 --debug --json
```

On the first failure, `cp.py stress` saves `.cp_samples/stress_fail.in`, `.exp`, `.got` and copies the failing input to `input.txt`. Trace the user's logic step-by-step on that minimal input to expose the broken invariant.

## 3. Auto-Logging, Spaced Repetition & Targeted Recommendations
The user should **not** have to run logging commands manually. Training history is git-tracked at `history.jsonl` (repo root, same schema used by `cp.py review`):

- **Auto-log on completion / "ship":**
  - Whenever the user confirms a solve (`done`, `submitted`, `AC`) or asks to `ship`, append a 1-line JSON object to `history.jsonl` with:
    `timestamp` (ISO UTC), `name`, `file` (empty string if not saved to `solved/`), `problem`, `platform`, `url`, `outcome` (`ac`, `hinted`, `upsolved`), `mistakes` (array of lowercase tags), and a 1-line `notes` takeaway derived from the **actual** bugs/hints in the session.
  - Skip duplicate entries if the same `problem` was already logged for the current attempt.
  - For off-chat `[x]` checkboxes newly added to `cp_weekly_plan.md`, log them as `ac` with `mistakes: []` (asking at most one brief optional question if context is missing).
  - Stick to concise, consistent mistake tags so stats aggregate cleanly: `off-by-one`, `oob`, `wrong-order`, `sentinel-init`, `stl-ub`, `overflow`, `dp-state`, `dp-transition`, `overwrite-vs-or`, `binary-search`, `graph-model`, `edge-case`.

- **Targeted, spoiler-free recommendations:**
  - Before recommending practice problems, run `python3 cp.py review --all --json`, check `cp_weekly_plan.md` to avoid completed items, and pull candidates via `python3 cp.py pick ... --json`.
  - Weight picks toward recurring `mistakes` tags and `hinted`/`upsolved` areas, **without revealing which mistake tag triggered the pick** (keep recommendations spoiler-free unless the user asks for a hint).
  - **User preferences:** Prefer **AtCoder ABC `D`/`E`** for building observation/derivation muscle, and when the user is stuck, use the **1-sentence editorial** approach (give only the key claim so they can prove it themselves on paper before coding).
  - **Sustainable pacing & anti-decay (1–2 problems/day):** Check today's date in `history.jsonl` before recommending more work. Default to **1 problem/day (4–5 days/week, 45–60 min cap)** on the single active ladder in `cp_weekly_plan.md` *(1–2 fresh morning reps OK on vacation/off days)*. If 1 problem is already logged today (or 2 on a vacation/bonus day), nudge the user to stop (for AWS AI Prac / side projects / rest) unless they explicitly ask for another.
  - **Spacing over blocking:** Short 2–3 problem bursts are only for a **brand-new technique** to lock in the template; keep post-base ladder reps spaced across days so cold retrieval sticks.
  - **Anti-decay:** Every **1–2 weeks**, swap in **1 problem from an earlier ladder** (weighted toward `due` / `hinted` / recurring `mistakes` in `cp.py review --all --json`), **without revealing which earlier ladder or mistake tag triggered the pick**.
  - If `cf_user` or `atcoder_user` is configured in `cp.py config`, public APIs can be checked for recent WA/TLE/AC attempts too.

- **Manual CLI (still available):**
  - `python3 cp.py review --json` (or `--all --json`)
  - `python3 cp.py reset --save <name> --outcome hinted --mistakes "overflow,dp-state" --notes "use 0LL in accumulate" --clear-samples --json`

## 4. Portability (`config`)
Personal handles, default source/template paths, and compiler settings live in `.cp_cache/` (gitignored), while `history.jsonl` is tracked at repo root. Users cloning this repo can customize defaults without editing `cp.py`:

```bash
python3 cp.py config show
python3 cp.py config set atcoder_user <handle>
python3 cp.py config set cf_user <handle>
```

---

## 5. Source Audit Prompt (If Any Source Breaks or Goes Outdated)

Copy-paste this prompt to an AI agent whenever a `pick`, `fetch`, `cpalgo-doc`, or `usaco-doc` source stops working, returns empty results, or seems stale:

```text
Audit every external source integrated in cp.py against live upstream endpoints and report any broken URLs, HTTP blocks, schema changes, or stale caches:

1. AtCoder / Kenkoooo:
   - Check kenkoooo.com/atcoder/resources/problems.json, problem-models.json, and user/submissions API.
   - Test `python3 cp.py fetch abc350_d --json` and verify `.cp_samples/statement.md` and `sample_*.in/.out` parse cleanly.
2. Codeforces:
   - Check codeforces.com/api/contest.list, problemset.problems, and user.status.
   - Check whether HTML fetch is still 403-blocked or changed markup (`div.problem-statement`).
3. CSES:
   - Check `https://cses.fi/problemset/` against `_CSESListParser` and test `python3 cp.py fetch 1097 --json` against `_CSESSampleParser` and `_extract_statement_md`.
4. LeetCode:
   - Verify `_LC_EXPORT_SNIPPET` GraphQL fields (`problemsetQuestionList` / `questionList`) still match LeetCode's current schema.
5. CP-Algorithms:
   - Check latest commit date on `cp-algorithms/cp-algorithms`, run `python3 cp.py pick --source cpalgo --category list --refresh --json`, and check for unmatched problem section headings or broken `src/navigation.md` parsing.
6. USACO Guide:
   - Check latest commit date on `cpinitiative/usaco-guide`, verify `content/ordering.ts` and `*.problems.json` schema, and run `python3 cp.py pick --source usaco --category list --refresh --json`.

Output a concise status table (Source | Status | Last Upstream Commit / Latency | Drift or Errors Found) and propose minimal surgical fixes for any broken parser or endpoint in `cp.py`.
```

