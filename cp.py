#!/usr/bin/env python3
"""Lightweight CP workflow CLI for AtCoder, CSES, and Educational Codeforces.

Subcommands:
    pick    Find technique-driven problems via Kenkoooo (AtCoder) or CF API.
    fetch   Download sample test cases into .cp_samples/ and input.txt.
    test    Compile and run C++20 solution against all fetched samples.
    reset   Optionally archive cf.cpp and reset it from Template.cpp.
"""

from __future__ import annotations

import argparse
import gzip
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / ".cp_cache"
SAMPLES_DIR = ROOT / ".cp_samples"
SOLVED_DIR = ROOT / "solved"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) cp-cli/1.0"
DEFAULT_TTL_DAYS = 7
CONFIG_PATH = CACHE_DIR / "config.json"
PLAN_PATH = ROOT / "cp_weekly_plan.md"
PLAN_HINTS_PATH = CACHE_DIR / "plan_hints.json"


def _load_config() -> dict:
    """Load CLI preferences from .cp_cache/config.json."""
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {}


def _save_config(cfg: dict) -> None:
    """Persist CLI preferences to .cp_cache/config.json."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def _hide_spoilers(args: argparse.Namespace) -> bool:
    """Determine whether topic/technique tags should be hidden for pick."""
    if getattr(args, "spoilers", False):
        return False
    if getattr(args, "no_spoilers", False):
        return True
    return bool(_load_config().get("no_spoilers", False))


def _http_get(url: str, timeout: int = 20) -> bytes:
    """Fetch raw bytes from URL with gzip decompression and clear error messages."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Encoding": "gzip",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding", "").lower() == "gzip":
                raw = gzip.decompress(raw)
            return raw
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} fetching {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error fetching {url}: {exc.reason}") from exc


def _get_cached_json(name: str, url: str, ttl_days: int = DEFAULT_TTL_DAYS, refresh: bool = False):
    """Return parsed JSON from local cache if fresh, otherwise download and store."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{name}.json"
    max_age = ttl_days * 86400
    if not refresh and path.exists() and (time.time() - path.stat().st_mtime) < max_age:
        return json.loads(path.read_text(encoding="utf-8"))

    raw = _http_get(url)
    data = json.loads(raw.decode("utf-8"))
    path.write_text(json.dumps(data), encoding="utf-8")
    return data


def _atcoder_solved_ids(handle: str) -> set[str]:
    """Fetch AC problem IDs for an AtCoder handle via Kenkoooo submissions API."""
    solved: set[str] = set()
    from_sec = 0
    while True:
        url = (
            "https://kenkoooo.com/atcoder/atcoder-api/v3/user/submissions"
            f"?user={urllib.parse.quote(handle)}&from_second={from_sec}"
        )
        batch = json.loads(_http_get(url).decode("utf-8"))
        if not batch:
            break
        for sub in batch:
            if sub.get("result") == "AC":
                solved.add(sub["problem_id"])
        if len(batch) < 500:
            break
        last_epoch = batch[-1].get("epoch_second", from_sec)
        from_sec = last_epoch + 1
    return solved


def _cf_solved_ids(handle: str) -> set[str]:
    """Fetch AC problem keys (e.g. '1795C') for a Codeforces handle."""
    url = f"https://codeforces.com/api/user.status?handle={urllib.parse.quote(handle)}"
    payload = json.loads(_http_get(url).decode("utf-8"))
    if payload.get("status") != "OK":
        raise RuntimeError(f"Codeforces API error: {payload.get('comment', 'unknown')}")
    solved: set[str] = set()
    for sub in payload.get("result", []):
        if sub.get("verdict") == "OK":
            prob = sub.get("problem", {})
            cid = prob.get("contestId")
            idx = prob.get("index")
            if cid is not None and idx:
                solved.add(f"{cid}{idx}")
    return solved


def _cmd_pick_atcoder(args: argparse.Namespace) -> int:
    """List AtCoder problems matching contest, task index, and IRT difficulty."""
    problems = _get_cached_json(
        "atcoder_problems",
        "https://kenkoooo.com/atcoder/resources/problems.json",
        refresh=args.refresh,
    )
    models = _get_cached_json(
        "atcoder_models",
        "https://kenkoooo.com/atcoder/resources/problem-models.json",
        refresh=args.refresh,
    )
    solved = _atcoder_solved_ids(args.user) if args.user else set()

    tasks = {t.strip().lower() for t in args.task.split(",") if t.strip()} if args.task != "all" else set()
    contest_filter = args.contest.lower()

    matches = []
    for p in problems:
        pid = p["id"]
        cid = p["contest_id"]
        if pid in solved:
            continue
        if "_" in pid:
            canon_cid, _, canon_idx = pid.rpartition("_")
        else:
            canon_cid, canon_idx = cid, p.get("problem_index", "")
        if contest_filter != "all" and not canon_cid.lower().startswith(contest_filter):
            continue
        idx = canon_idx.lower()
        if tasks and idx not in tasks:
            continue

        model = models.get(pid) or {}
        diff = model.get("difficulty")
        if diff is None:
            if args.contest.lower() != "dp":
                continue
            diff_val = None
        else:
            diff_val = int(round(diff))
            if diff_val < args.min_diff or diff_val > args.max_diff:
                continue

        url = f"https://atcoder.jp/contests/{canon_cid}/tasks/{pid}"
        matches.append((pid, diff_val, p.get("name", pid), url))

    if args.random:
        random.shuffle(matches)
    else:
        matches.sort(key=lambda x: (x[1] if x[1] is not None else 0, x[0]))

    shown = matches[: args.limit]
    if not shown:
        print("No matching AtCoder problems found.")
        return 0

    print(f"Showing {len(shown)} of {len(matches)} AtCoder matches:")
    for pid, diff_val, title, url in shown:
        diff_str = f"{diff_val:4d}" if diff_val is not None else "   -"
        print(f"  {pid:<12} | diff {diff_str} | {title} | {url}")
    return 0


class _CSESListParser(HTMLParser):
    """Parse CSES problemset task list HTML into structured task records."""

    def __init__(self) -> None:
        super().__init__()
        self._in_h2 = False
        self._h2_buf: list[str] = []
        self._current_cat = ""
        self._in_task_list = False
        self._in_li = False
        self._in_a = False
        self._a_buf: list[str] = []
        self._in_detail = False
        self._detail_buf: list[str] = []
        self._cur: dict | None = None
        self.tasks: list[dict] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        classes = set((attr_map.get("class") or "").split())

        if tag == "h2":
            self._in_h2 = True
            self._h2_buf = []
        elif tag == "ul" and "task-list" in classes:
            self._in_task_list = True
        elif self._in_task_list and tag == "li" and "task" in classes:
            self._in_li = True
            self._cur = {
                "id": "",
                "title": "",
                "category": self._current_cat,
                "solved_count": 0,
                "attempt_count": 0,
                "status": "unsolved",
                "url": "",
            }
        elif self._in_li and self._cur is not None:
            if tag == "a":
                href = attr_map.get("href") or ""
                m = re.search(r"/task/(\d+)", href)
                if m:
                    tid = m.group(1)
                    self._cur["id"] = tid
                    self._cur["url"] = f"https://cses.fi/problemset/task/{tid}"
                self._in_a = True
                self._a_buf = []
            elif tag == "span" and "detail" in classes:
                self._in_detail = True
                self._detail_buf = []
            elif tag == "span" and "task-score" in classes:
                if "full" in classes:
                    self._cur["status"] = "solved"
                elif "zero" in classes:
                    self._cur["status"] = "attempted"

    def handle_endtag(self, tag: str) -> None:
        if tag == "h2" and self._in_h2:
            self._in_h2 = False
            self._current_cat = "".join(self._h2_buf).strip()
        elif tag == "ul" and self._in_task_list:
            self._in_task_list = False
        elif tag == "a" and self._in_a and self._cur is not None:
            self._in_a = False
            self._cur["title"] = html.unescape("".join(self._a_buf)).strip()
        elif tag == "span" and self._in_detail and self._cur is not None:
            self._in_detail = False
            detail = "".join(self._detail_buf).strip()
            m = re.search(r"(\d+)\s*/\s*(\d+)", detail)
            if m:
                self._cur["solved_count"] = int(m.group(1))
                self._cur["attempt_count"] = int(m.group(2))
        elif tag == "li" and self._in_li:
            self._in_li = False
            if self._cur and self._cur["id"]:
                self.tasks.append(self._cur)
            self._cur = None

    def handle_data(self, data: str) -> None:
        if self._in_h2:
            self._h2_buf.append(data)
        elif self._in_a:
            self._a_buf.append(data)
        elif self._in_detail:
            self._detail_buf.append(data)


def _parse_cses_html(raw_html: str) -> list[dict]:
    """Parse CSES problemset HTML into a list of task dictionaries."""
    parser = _CSESListParser()
    parser.feed(raw_html)
    return parser.tasks


def _load_cses_tasks(refresh: bool = False) -> list[dict]:
    """Load CSES tasks from local cache, optionally refreshing public counts online."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "cses_problems.json"
    existing_status: dict[str, str] = {}
    if cache_path.exists():
        old = json.loads(cache_path.read_text(encoding="utf-8"))
        existing_status = {t["id"]: t.get("status", "unsolved") for t in old}
        if not refresh:
            return old

    raw = _http_get("https://cses.fi/problemset/").decode("utf-8", errors="replace")
    tasks = _parse_cses_html(raw)
    if not tasks:
        raise RuntimeError("Failed to parse tasks from https://cses.fi/problemset/")
    for t in tasks:
        if t["id"] in existing_status:
            t["status"] = existing_status[t["id"]]
    cache_path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")
    return tasks


def _cmd_import_cses(args: argparse.Namespace) -> int:
    """Import saved CSES task list HTML (preserving solved/attempted status) into cache."""
    src = Path(args.html_file).expanduser().resolve()
    if not src.exists():
        raise RuntimeError(f"HTML file not found: {src}")

    tasks = _parse_cses_html(src.read_text(encoding="utf-8", errors="replace"))
    if not tasks:
        raise RuntimeError(f"No CSES tasks found in {src}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "cses_problems.json"
    cache_path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")

    solved_n = sum(1 for t in tasks if t["status"] == "solved")
    att_n = sum(1 for t in tasks if t["status"] == "attempted")
    print(f"Imported {len(tasks)} CSES tasks -> {cache_path.relative_to(ROOT)}")
    print(f"  Status breakdown: {solved_n} solved, {att_n} attempted, {len(tasks) - solved_n - att_n} unsolved")
    return 0


def _cmd_pick_cses(args: argparse.Namespace) -> int:
    """List CSES tasks filtered by category and personal solved status."""
    tasks = _load_cses_tasks(refresh=args.refresh)

    if args.category.strip().lower() == "list":
        cats: dict[str, list[dict]] = {}
        for t in tasks:
            cats.setdefault(t["category"], []).append(t)
        print(f"CSES Categories ({len(tasks)} total tasks):")
        for cat, items in cats.items():
            ac = sum(1 for i in items if i["status"] == "solved")
            print(f"  {cat:<26} | {ac:2d}/{len(items):2d} solved")
        return 0

    cat_aliases = {"dp": "dynamic programming"}
    cat_filters = [
        cat_aliases.get(c.strip().lower(), c.strip().lower())
        for c in args.category.split(",")
        if c.strip()
    ] if args.category else []
    status_filter = args.status.lower()

    matches = []
    for idx, t in enumerate(tasks):
        if status_filter != "all" and t.get("status", "unsolved") != status_filter:
            continue
        if cat_filters and not any(cf in t["category"].lower() for cf in cat_filters):
            continue
        matches.append((idx, t))

    if args.random:
        random.shuffle(matches)
    elif args.sort == "solves":
        matches.sort(key=lambda pair: (-pair[1].get("solved_count", 0), pair[0]))

    shown = matches[: args.limit]
    if not shown:
        print("No matching CSES tasks found.")
        return 0

    hide = _hide_spoilers(args)
    mark = {"solved": "AC", "attempted": "WA", "unsolved": "--"}
    print(f"Showing {len(shown)} of {len(matches)} CSES matches:")
    for _, t in shown:
        st = mark.get(t.get("status", "unsolved"), "--")
        if hide:
            print(f"  {t['id']:<5} | {st} | {t['solved_count']:>6} AC | {t['title']} | {t['url']}")
        else:
            print(
                f"  {t['id']:<5} | {st} | {t['solved_count']:>6} AC | "
                f"{t['category']:<23} | {t['title']} | {t['url']}"
            )
    return 0


_LC_TAG_ALIASES = {
    "dp": "dynamic-programming",
    "dsu": "union-find",
    "dfs": "depth-first-search",
    "bfs": "breadth-first-search",
    "bit": "binary-indexed-tree",
    "segtree": "segment-tree",
    "graphs": "graph",
    "trees": "tree",
    "bitmask": "bit-manipulation",
}


def _normalize_lc_status(raw: str | None) -> str:
    """Normalize LeetCode status string into solved/attempted/unsolved."""
    if not raw:
        return "unsolved"
    val = str(raw).strip().lower()
    if val in {"ac", "solved"}:
        return "solved"
    if val in {"notac", "attempted", "tr"}:
        return "attempted"
    return "unsolved"


def _parse_lc_export(payload) -> list[dict]:
    """Normalize either GraphQL questionList JSON or /api/problems/all/ JSON."""
    if isinstance(payload, dict) and "stat_status_pairs" in payload:
        diff_map = {1: "Easy", 2: "Medium", 3: "Hard"}
        items = []
        for entry in payload["stat_status_pairs"]:
            st = entry.get("stat", {})
            slug = st.get("question__title_slug") or ""
            if not slug or st.get("question__hide"):
                continue
            total_sub = st.get("total_submitted") or 0
            total_ac = st.get("total_acs") or 0
            ac_rate = (100.0 * total_ac / total_sub) if total_sub else 0.0
            items.append(
                {
                    "id": str(st.get("frontend_question_id") or st.get("question_id") or ""),
                    "title": st.get("question__title") or slug,
                    "slug": slug,
                    "difficulty": diff_map.get(entry.get("difficulty", {}).get("level"), "Unknown"),
                    "ac_rate": round(ac_rate, 2),
                    "paid": bool(entry.get("paid_only")),
                    "status": _normalize_lc_status(entry.get("status")),
                    "tags": [],
                    "url": f"https://leetcode.com/problems/{slug}/",
                }
            )
        return items

    if isinstance(payload, dict) and "data" in payload:
        payload = payload.get("data", {}).get("problemsetQuestionList", {}).get("questions", [])

    if not isinstance(payload, list):
        raise RuntimeError("Unrecognized LeetCode JSON format.")

    items = []
    for q in payload:
        slug = q.get("titleSlug") or q.get("slug") or ""
        if not slug:
            continue
        raw_tags = q.get("topicTags") or q.get("tags") or []
        tags = [t["slug"] if isinstance(t, dict) else str(t) for t in raw_tags]
        items.append(
            {
                "id": str(q.get("frontendQuestionId") or q.get("id") or ""),
                "title": q.get("title") or slug,
                "slug": slug,
                "difficulty": q.get("difficulty") or "Unknown",
                "ac_rate": round(float(q.get("acRate") or q.get("ac_rate") or 0.0), 2),
                "paid": bool(q.get("paidOnly") if "paidOnly" in q else q.get("paid")),
                "status": _normalize_lc_status(q.get("status")),
                "tags": tags,
                "url": q.get("url") or f"https://leetcode.com/problems/{slug}/",
            }
        )
    return items


def _cmd_import_lc(args: argparse.Namespace) -> int:
    """Import exported LeetCode problems JSON into .cp_cache/lc_problems.json."""
    src = Path(args.json_file).expanduser().resolve()
    if not src.exists():
        raise RuntimeError(f"JSON file not found: {src}")

    payload = json.loads(src.read_text(encoding="utf-8"))
    items = _parse_lc_export(payload)
    if not items:
        raise RuntimeError(f"No LeetCode problems parsed from {src}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "lc_problems.json"
    cache_path.write_text(json.dumps(items, indent=2), encoding="utf-8")

    free_n = sum(1 for p in items if not p["paid"])
    solved_n = sum(1 for p in items if p["status"] == "solved")
    print(f"Imported {len(items)} LeetCode problems -> {cache_path.relative_to(ROOT)}")
    print(f"  Breakdown: {free_n} free / {len(items) - free_n} premium | {solved_n} solved")
    return 0


def _resolve_lc_tags(raw: str) -> set[str]:
    """Expand comma-separated LeetCode tag inputs using shorthand aliases."""
    out: set[str] = set()
    for token in raw.split(","):
        t = token.strip().lower().replace(" ", "-")
        if t:
            out.add(_LC_TAG_ALIASES.get(t, t))
    return out


_LC_EXPORT_SNIPPET = r"""(async () => {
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
})();"""


def _cmd_lc_snippet(_args: argparse.Namespace) -> int:
    """Print browser DevTools Console JS snippet for exporting LeetCode problems."""
    print("1. Open https://leetcode.com/problemset/ (log in to include your solved status).")
    print("2. Open DevTools Console (Ctrl+Shift+J) and paste:\n")
    print(_LC_EXPORT_SNIPPET)
    print("\n3. Run: python3 cp.py import-lc <path/to/leetcode_problems.json>")
    return 0


def _cmd_pick_lc(args: argparse.Namespace) -> int:
    """List imported LeetCode problems matching difficulty, tags, and status."""
    cache_path = CACHE_DIR / "lc_problems.json"
    if not cache_path.exists():
        raise RuntimeError(
            "No LeetCode cache found. Run `python3 cp.py lc-snippet` for export instructions, "
            "then `python3 cp.py import-lc <file.json>`."
        )

    items = json.loads(cache_path.read_text(encoding="utf-8"))

    if args.tags.strip().lower() == "list":
        counts: dict[str, int] = {}
        for p in items:
            if not args.include_paid and p["paid"]:
                continue
            for t in p.get("tags", []):
                counts[t] = counts.get(t, 0) + 1
        print(f"LeetCode Topic Tags ({len(counts)} total):")
        for tag, cnt in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:40]:
            print(f"  {tag:<28} | {cnt:4d}")
        return 0

    diffs = (
        {d.strip().lower() for d in args.difficulty.split(",") if d.strip()}
        if args.difficulty and args.difficulty.lower() != "all"
        else set()
    )
    want_tags = _resolve_lc_tags(args.tags) if args.tags else set()
    ban_tags = _resolve_lc_tags(args.exclude_tags) if args.exclude_tags else set()
    status_filter = args.status.lower()

    matches = []
    for p in items:
        if not args.include_paid and p["paid"]:
            continue
        if status_filter != "all" and p.get("status", "unsolved") != status_filter:
            continue
        if diffs and p["difficulty"].lower() not in diffs:
            continue

        ptags = {t.lower() for t in p.get("tags", [])}
        if ban_tags and (ptags & ban_tags):
            continue
        if want_tags:
            if args.all_tags and not want_tags.issubset(ptags):
                continue
            if not args.all_tags and not (ptags & want_tags):
                continue
        matches.append(p)

    def _id_key(p: dict) -> int:
        return int(p["id"]) if str(p["id"]).isdigit() else 10**9

    if args.random:
        random.shuffle(matches)
    elif args.sort == "solves":
        matches.sort(key=lambda p: (-p.get("ac_rate", 0.0), _id_key(p)))
    elif args.sort == "hardest":
        matches.sort(key=lambda p: (p.get("ac_rate", 0.0), _id_key(p)))
    else:
        matches.sort(key=_id_key)

    shown = matches[: args.limit]
    if not shown:
        print("No matching LeetCode problems found.")
        return 0

    hide = _hide_spoilers(args)
    mark = {"solved": "AC", "attempted": "WA", "unsolved": "--"}
    print(f"Showing {len(shown)} of {len(matches)} LeetCode matches:")
    for p in shown:
        st = mark.get(p.get("status", "unsolved"), "--")
        if hide:
            print(
                f"  {p['id']:<5} | {p['difficulty']:<6} | {st} | {p['ac_rate']:5.1f}% | "
                f"{p['title']} | {p['url']}"
            )
        else:
            tags_str = ", ".join(p.get("tags", [])[:4])
            print(
                f"  {p['id']:<5} | {p['difficulty']:<6} | {st} | {p['ac_rate']:5.1f}% | "
                f"{p['title']} [{tags_str}] | {p['url']}"
            )
    return 0


def _cmd_pick_cf(args: argparse.Namespace, edu_only: bool) -> int:
    """List Codeforces (or Educational CF) problems matching rating and tags."""
    contests = _get_cached_json(
        "cf_contests",
        "https://codeforces.com/api/contest.list",
        refresh=args.refresh,
    )
    problemset = _get_cached_json(
        "cf_problemset",
        "https://codeforces.com/api/problemset.problems",
        refresh=args.refresh,
    )
    if contests.get("status") != "OK" or problemset.get("status") != "OK":
        raise RuntimeError("Codeforces API returned non-OK status.")

    edu_ids = {
        c["id"]
        for c in contests.get("result", [])
        if "educational codeforces round" in c.get("name", "").lower()
    }
    solved = _cf_solved_ids(args.user) if args.user else set()

    want_tags = {t.strip().lower() for t in args.tags.split(",") if t.strip()} if args.tags else set()
    ban_tags = {t.strip().lower() for t in args.exclude_tags.split(",") if t.strip()} if args.exclude_tags else set()

    matches = []
    for p in problemset.get("result", {}).get("problems", []):
        cid = p.get("contestId")
        idx = p.get("index", "")
        if cid is None or not idx:
            continue
        if edu_only and cid not in edu_ids:
            continue
        key = f"{cid}{idx}"
        if key in solved:
            continue

        rating = p.get("rating")
        if rating is None or rating < args.min_diff or rating > args.max_diff:
            continue

        ptags = {t.lower() for t in p.get("tags", [])}
        if ban_tags and (ptags & ban_tags):
            continue
        if want_tags:
            if args.all_tags and not want_tags.issubset(ptags):
                continue
            if not args.all_tags and not (ptags & want_tags):
                continue

        url = f"https://codeforces.com/problemset/problem/{cid}/{idx}"
        matches.append((key, rating, ", ".join(sorted(ptags)), p.get("name", key), url))

    if args.random:
        random.shuffle(matches)
    else:
        matches.sort(key=lambda x: (x[1], x[0]))

    shown = matches[: args.limit]
    if not shown:
        print("No matching Codeforces problems found.")
        return 0

    hide = _hide_spoilers(args)
    print(f"Showing {len(shown)} of {len(matches)} Codeforces matches:")
    for key, rating, tags_str, title, url in shown:
        if hide:
            print(f"  {key:<8} | {rating:4d} | {title} | {url}")
        else:
            print(f"  {key:<8} | {rating:4d} | {title} [{tags_str}] | {url}")
    return 0


class _AtCoderSampleParser(HTMLParser):
    """Extract English 'Sample Input N' / 'Sample Output N' <pre> blocks."""

    def __init__(self) -> None:
        super().__init__()
        self._in_h3 = False
        self._h3_buf: list[str] = []
        self._pending_kind: tuple[str, int] | None = None
        self._in_pre = False
        self._pre_buf: list[str] = []
        self.samples: dict[int, dict[str, str]] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "h3":
            self._in_h3 = True
            self._h3_buf = []
        elif tag == "pre" and self._pending_kind is not None:
            self._in_pre = True
            self._pre_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "h3" and self._in_h3:
            self._in_h3 = False
            heading = "".join(self._h3_buf).strip()
            m = re.fullmatch(r"Sample (Input|Output)\s+(\d+)", heading, re.IGNORECASE)
            self._pending_kind = (m.group(1).lower(), int(m.group(2))) if m else None
        elif tag == "pre" and self._in_pre:
            self._in_pre = False
            if self._pending_kind is not None:
                kind, num = self._pending_kind
                text = html.unescape("".join(self._pre_buf)).replace("\r\n", "\n")
                self.samples.setdefault(num, {})[kind] = text
                self._pending_kind = None

    def handle_data(self, data: str) -> None:
        if self._in_h3:
            self._h3_buf.append(data)
        elif self._in_pre:
            self._pre_buf.append(data)


class _CSESSampleParser(HTMLParser):
    """Extract Input/Output <pre> blocks under CSES Example section."""

    def __init__(self) -> None:
        super().__init__()
        self._after_example = False
        self._in_p = False
        self._p_buf: list[str] = []
        self._pending_kind: str | None = None
        self._in_pre = False
        self._pre_buf: list[str] = []
        self.inputs: list[str] = []
        self.outputs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "h1" and attr_map.get("id") == "example":
            self._after_example = True
        elif self._after_example and tag == "p":
            self._in_p = True
            self._p_buf = []
        elif self._after_example and tag == "pre" and self._pending_kind is not None:
            self._in_pre = True
            self._pre_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "p" and self._in_p:
            self._in_p = False
            label = "".join(self._p_buf).strip().lower()
            if label.startswith("input"):
                self._pending_kind = "input"
            elif label.startswith("output"):
                self._pending_kind = "output"
        elif tag == "pre" and self._in_pre:
            self._in_pre = False
            text = html.unescape("".join(self._pre_buf)).replace("\r\n", "\n")
            if self._pending_kind == "input":
                self.inputs.append(text)
            elif self._pending_kind == "output":
                self.outputs.append(text)
            self._pending_kind = None

    def handle_data(self, data: str) -> None:
        if self._in_p:
            self._p_buf.append(data)
        elif self._in_pre:
            self._pre_buf.append(data)


def _resolve_fetch_target(target: str) -> tuple[str, str]:
    """Normalize a problem ID or URL into (platform, url)."""
    t = target.strip()
    if t.startswith("http://") or t.startswith("https://"):
        if "atcoder.jp" in t:
            return "atcoder", t
        if "cses.fi" in t:
            return "cses", t
        if "codeforces.com" in t:
            return "cf", t
        raise RuntimeError(f"Unsupported URL host: {t}")

    if re.fullmatch(r"\d+", t):
        return "cses", f"https://cses.fi/problemset/task/{t}"

    m_ac = re.fullmatch(r"([a-z0-9]+)_([a-z0-9]+)", t, re.IGNORECASE)
    if m_ac:
        cid = m_ac.group(1).lower()
        pid = t.lower()
        return "atcoder", f"https://atcoder.jp/contests/{cid}/tasks/{pid}"

    m_cf = re.fullmatch(r"(\d+)/?([a-zA-Z]\d*)", t)
    if m_cf:
        return "cf", f"https://codeforces.com/problemset/problem/{m_cf.group(1)}/{m_cf.group(2).upper()}"

    raise RuntimeError(
        f"Could not recognize problem '{target}'. "
        "Use AtCoder ID (abc350_d), CSES ID (1643), CF ID (1795C), or full URL."
    )


def _write_samples(pairs: list[tuple[str, str]]) -> None:
    """Clear old .cp_samples files, write new pairs, and populate input.txt."""
    if SAMPLES_DIR.exists():
        shutil.rmtree(SAMPLES_DIR)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    for idx, (inp, out) in enumerate(pairs, start=1):
        (SAMPLES_DIR / f"sample_{idx}.in").write_text(inp.lstrip("\n"), encoding="utf-8")
        (SAMPLES_DIR / f"sample_{idx}.out").write_text(out.lstrip("\n"), encoding="utf-8")

    (ROOT / "input.txt").write_text(pairs[0][0].lstrip("\n"), encoding="utf-8")


def _cmd_fetch(args: argparse.Namespace) -> int:
    """Fetch sample tests from AtCoder or CSES into .cp_samples/ and input.txt."""
    platform, url = _resolve_fetch_target(args.target)
    if platform == "cf":
        try:
            raw = _http_get(url).decode("utf-8", errors="replace")
        except RuntimeError as exc:
            print(
                f"{exc}\nCodeforces frequently blocks automated HTML fetches (anti-bot/403). "
                "Paste samples directly into .cp_samples/sample_1.in & sample_1.out (or input.txt)."
            )
            return 1
        # Fallback if CF serves plain HTML without blocking
        inputs = re.findall(r'<div class="input">.*?<pre[^>]*>(.*?)</pre>', raw, re.S)
        outputs = re.findall(r'<div class="output">.*?<pre[^>]*>(.*?)</pre>', raw, re.S)
        clean = lambda s: html.unescape(re.sub(r"<[^>]+>", "\n", s)).replace("\r\n", "\n").strip() + "\n"
        pairs = [(clean(i), clean(o)) for i, o in zip(inputs, outputs)]
    elif platform == "atcoder":
        raw = _http_get(url).decode("utf-8", errors="replace")
        parser = _AtCoderSampleParser()
        parser.feed(raw)
        pairs = [
            (parser.samples[k]["input"], parser.samples[k]["output"])
            for k in sorted(parser.samples)
            if "input" in parser.samples[k] and "output" in parser.samples[k]
        ]
    else:  # cses
        raw = _http_get(url).decode("utf-8", errors="replace")
        parser = _CSESSampleParser()
        parser.feed(raw)
        pairs = list(zip(parser.inputs, parser.outputs))

    if not pairs:
        print(f"No sample input/output pairs parsed from {url}")
        return 1

    _write_samples(pairs)
    print(f"Fetched {len(pairs)} sample(s) from {url}")
    print(f"  -> Saved in {SAMPLES_DIR.relative_to(ROOT)}/ and copied sample 1 to input.txt")
    return 0


def _normalize_output(text: str) -> list[str]:
    """Strip trailing spaces per line and trailing empty lines for judge comparison."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").splitlines()]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def _cmd_test(args: argparse.Namespace) -> int:
    """Compile C++ file and run against every sample in .cp_samples/."""
    src = (ROOT / args.source).resolve()
    if not src.exists():
        raise RuntimeError(f"Source file not found: {src}")

    sample_ins = sorted(
        SAMPLES_DIR.glob("sample_*.in"),
        key=lambda p: int(p.stem.split("_")[1]) if p.stem.split("_")[1].isdigit() else 0,
    )
    if not sample_ins:
        print("No samples in .cp_samples/. Run `python3 cp.py fetch <target>` first.")
        return 1

    bin_path = src.with_suffix("")
    cmd = ["g++", "-std=c++20"]
    if args.debug:
        cmd += ["-g", "-fsanitize=address,undefined", "-D_GLIBCXX_DEBUG", "-fno-omit-frame-pointer"]
    else:
        cmd += ["-O2"]
    cmd += ["-Wno-unused-result", "-DONLINEJUDGE", str(src), "-o", str(bin_path)]

    print(f"Compiling {src.name}...")
    comp = subprocess.run(cmd, cwd=ROOT)
    if comp.returncode != 0:
        return comp.returncode

    passed = 0
    for sin in sample_ins:
        sout = sin.with_suffix(".out")
        expected_raw = sout.read_text(encoding="utf-8") if sout.exists() else ""
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                [str(bin_path)],
                stdin=sin.open("r", encoding="utf-8"),
                capture_output=True,
                text=True,
                timeout=args.timeout,
                cwd=ROOT,
            )
            elapsed_ms = (time.monotonic() - t0) * 1000
        except subprocess.TimeoutExpired:
            print(f"[{sin.stem}] TLE (> {args.timeout}s)")
            continue

        if proc.returncode != 0:
            print(f"[{sin.stem}] RE (exit {proc.returncode}) in {elapsed_ms:.1f}ms")
            if proc.stderr:
                print(proc.stderr.rstrip())
            continue

        got = _normalize_output(proc.stdout)
        exp = _normalize_output(expected_raw)
        if not sout.exists():
            print(f"[{sin.stem}] RAN ({elapsed_ms:.1f}ms, no .out file):\n{proc.stdout.rstrip()}")
            passed += 1
        elif got == exp:
            print(f"[{sin.stem}] PASS ({elapsed_ms:.1f}ms)")
            passed += 1
        else:
            print(f"[{sin.stem}] FAIL ({elapsed_ms:.1f}ms)")
            print("  Expected:")
            for line in exp:
                print(f"    {line}")
            print("  Got:")
            for line in got:
                print(f"    {line}")

    print(f"\nSummary: {passed}/{len(sample_ins)} passed.")
    return 0 if passed == len(sample_ins) else 1


def _cmd_reset(args: argparse.Namespace) -> int:
    """Optionally save cf.cpp into solved/, then restore cf.cpp from Template.cpp."""
    cf_path = ROOT / "cf.cpp"
    tpl_path = ROOT / "Template.cpp"
    if not tpl_path.exists():
        raise RuntimeError("Template.cpp not found in workspace.")

    if args.save:
        if not cf_path.exists():
            raise RuntimeError("cf.cpp not found to save.")
        SOLVED_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", args.save.strip())
        if not safe_name.endswith(".cpp"):
            safe_name += ".cpp"
        dest = SOLVED_DIR / safe_name
        shutil.copyfile(cf_path, dest)
        print(f"Saved {cf_path.name} -> {dest.relative_to(ROOT)}")

    shutil.copyfile(tpl_path, cf_path)
    print(f"Reset {cf_path.name} from {tpl_path.name}")

    if args.clear_samples and SAMPLES_DIR.exists():
        shutil.rmtree(SAMPLES_DIR)
        print("Cleared .cp_samples/")
    return 0


_HINT_LINK_RE = re.compile(r"(\[[^\]]+\]\((https?://[^)]+)\)\s*\*\()([^)*]+?)(\)\*)")


def _cmd_hints(args: argparse.Namespace) -> int:
    """Toggle technique/tag spoilers in CLI pick output and cp_weekly_plan.md."""
    cfg = _load_config()
    saved: dict[str, str] = {}
    if PLAN_HINTS_PATH.exists():
        saved = json.loads(PLAN_HINTS_PATH.read_text(encoding="utf-8"))

    if args.mode == "status":
        state = "OFF (spoilers hidden)" if cfg.get("no_spoilers") else "ON (spoilers shown)"
        print(f"Hints: {state} | {len(saved)} checklist hints archived")
        return 0

    if not PLAN_PATH.exists():
        raise RuntimeError(f"Plan file not found: {PLAN_PATH}")
    text = PLAN_PATH.read_text(encoding="utf-8")

    if args.mode == "off":
        cfg["no_spoilers"] = True
        _save_config(cfg)

        changed = 0
        out_lines = []
        for line in text.splitlines(keepends=True):
            if re.match(r"^\s*-\s+", line):
                def _strip(m: re.Match[str]) -> str:
                    nonlocal changed
                    prefix, url, inner, suffix = m.group(1), m.group(2), m.group(3), m.group(4)
                    if " — " not in inner:
                        return m.group(0)
                    label, hint = inner.split(" — ", 1)
                    saved[f"{url}||{label}"] = hint
                    changed += 1
                    return f"{prefix}{label}{suffix}"

                line = _HINT_LINK_RE.sub(_strip, line)
            out_lines.append(line)

        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        PLAN_HINTS_PATH.write_text(json.dumps(saved, indent=2), encoding="utf-8")
        PLAN_PATH.write_text("".join(out_lines), encoding="utf-8")
        print(f"Spoilers OFF: hid {changed} hint(s) in {PLAN_PATH.name} and disabled [tags] in `pick`.")
        return 0

    # args.mode == "on"
    cfg["no_spoilers"] = False
    _save_config(cfg)

    restored = 0
    out_lines = []
    for line in text.splitlines(keepends=True):
        if re.match(r"^\s*-\s+", line):
            def _restore(m: re.Match[str]) -> str:
                nonlocal restored
                prefix, url, inner, suffix = m.group(1), m.group(2), m.group(3), m.group(4)
                if " — " in inner:
                    return m.group(0)
                hint = saved.get(f"{url}||{inner}")
                if not hint:
                    return m.group(0)
                restored += 1
                return f"{prefix}{inner} — {hint}{suffix}"

            line = _HINT_LINK_RE.sub(_restore, line)
        out_lines.append(line)

    PLAN_PATH.write_text("".join(out_lines), encoding="utf-8")
    print(f"Spoilers ON: restored {restored} hint(s) in {PLAN_PATH.name} and enabled [tags] in `pick`.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="cp.py",
        description="Minimal CP workflow CLI (AtCoder + CF Educational + CSES).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pick = sub.add_parser("pick", help="Find non-ad-hoc problems by difficulty, category, or tags.")
    p_pick.add_argument(
        "--source",
        choices=["atcoder", "cf-edu", "cf", "cses", "lc"],
        default="atcoder",
        help="Problem source (default: atcoder).",
    )
    p_pick.add_argument("--contest", default="abc", help="AtCoder contest prefix: abc, dp, or all (default: abc).")
    p_pick.add_argument("--task", default="d,e,f", help="AtCoder task letters (default: d,e,f; use 'all' for any).")
    p_pick.add_argument("--min-diff", type=int, default=1000, help="Minimum difficulty/rating (default: 1000).")
    p_pick.add_argument("--max-diff", type=int, default=1600, help="Maximum difficulty/rating (default: 1600).")
    p_pick.add_argument(
        "--difficulty",
        default="all",
        help="LeetCode difficulty filter: easy, medium, hard, comma-separated, or all (default: all).",
    )
    p_pick.add_argument("--include-paid", action="store_true", help="Include LeetCode Premium problems.")
    p_pick.add_argument("--tags", default="", help="CF/LC comma-separated tags (e.g. dp,graphs,trees; 'list' for LC).")
    p_pick.add_argument("--all-tags", action="store_true", help="Require ALL listed CF/LC tags instead of ANY.")
    p_pick.add_argument(
        "--exclude-tags",
        default="",
        help="CF/LC comma-separated tags to exclude (e.g. 'constructive algorithms,games').",
    )
    p_pick.add_argument(
        "--category",
        default="",
        help="CSES category substring(s), comma-separated (e.g. 'dp,tree'), or 'list' for stats.",
    )
    p_pick.add_argument(
        "--status",
        choices=["unsolved", "attempted", "solved", "all"],
        default="unsolved",
        help="CSES/LC personal status filter (default: unsolved).",
    )
    p_pick.add_argument(
        "--sort",
        choices=["order", "solves", "hardest"],
        default="order",
        help="CSES/LC sort mode: order, solves (highest AC/rate), or hardest (lowest AC rate).",
    )
    p_pick.add_argument("--user", default="", help="AtCoder/CF handle to exclude already-AC problems.")
    p_pick.add_argument("--limit", type=int, default=12, help="Number of results to print (default: 12).")
    p_pick.add_argument("--random", action="store_true", help="Shuffle matches instead of sorting.")
    p_pick.add_argument("--refresh", action="store_true", help="Force refresh cached API/CSES data.")
    p_pick.add_argument(
        "--no-spoilers",
        "--hide-tags",
        dest="no_spoilers",
        action="store_true",
        help="Hide [tags] and CSES categories in output.",
    )
    p_pick.add_argument(
        "--spoilers",
        action="store_true",
        help="Show [tags] even when `hints off` is active.",
    )

    p_import_cses = sub.add_parser(
        "import-cses",
        help="Parse saved CSES problemset HTML (with AC/WA status) into .cp_cache/cses_problems.json.",
    )
    p_import_cses.add_argument("html_file", help="Path to saved CSES Tasks HTML file.")

    p_import_lc = sub.add_parser(
        "import-lc",
        help="Import exported LeetCode problems JSON into .cp_cache/lc_problems.json.",
    )
    p_import_lc.add_argument("json_file", help="Path to exported leetcode_problems.json.")

    sub.add_parser(
        "lc-snippet",
        help="Print the browser console JS snippet to export LeetCode problems JSON.",
    )

    p_fetch = sub.add_parser("fetch", help="Fetch sample inputs/outputs into .cp_samples/ and input.txt.")
    p_fetch.add_argument("target", help="AtCoder ID (abc350_d), CSES ID (1643), or full URL.")

    p_test = sub.add_parser("test", help="Compile and run solution against .cp_samples/.")
    p_test.add_argument("source", nargs="?", default="cf.cpp", help="C++ file to test (default: cf.cpp).")
    p_test.add_argument("--debug", action="store_true", help="Compile with ASan + UBSan + _GLIBCXX_DEBUG.")
    p_test.add_argument("--timeout", type=float, default=4.0, help="Per-sample timeout in seconds (default: 4.0).")

    p_reset = sub.add_parser("reset", help="Optionally save cf.cpp and reset from Template.cpp.")
    p_reset.add_argument("--save", default="", help="Save current cf.cpp into solved/<name>.cpp before resetting.")
    p_reset.add_argument("--clear-samples", action="store_true", help="Also clear .cp_samples/.")

    p_hints = sub.add_parser("hints", help="Toggle technique spoilers in `pick` output and cp_weekly_plan.md.")
    p_hints.add_argument("mode", choices=["on", "off", "status"], help="Turn spoilers on, off, or check status.")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.cmd == "pick":
            if args.source == "atcoder":
                return _cmd_pick_atcoder(args)
            if args.source == "cses":
                return _cmd_pick_cses(args)
            if args.source == "lc":
                return _cmd_pick_lc(args)
            return _cmd_pick_cf(args, edu_only=(args.source == "cf-edu"))
        if args.cmd == "import-cses":
            return _cmd_import_cses(args)
        if args.cmd == "import-lc":
            return _cmd_import_lc(args)
        if args.cmd == "lc-snippet":
            return _cmd_lc_snippet(args)
        if args.cmd == "fetch":
            return _cmd_fetch(args)
        if args.cmd == "test":
            return _cmd_test(args)
        if args.cmd == "reset":
            return _cmd_reset(args)
        if args.cmd == "hints":
            return _cmd_hints(args)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
