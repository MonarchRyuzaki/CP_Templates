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
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import gzip
import html
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tarfile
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
HISTORY_PATH = ROOT / "history.jsonl"
PLAN_PATH = ROOT / "cp_weekly_plan.md"
PLAN_HINTS_PATH = CACHE_DIR / "plan_hints.json"
CPALGO_TARBALL_URL = "https://codeload.github.com/cp-algorithms/cp-algorithms/tar.gz/refs/heads/main"
CPALGO_DOC_PATH = ROOT / "cp_algorithms.md"
USACO_DOC_PATH = ROOT / "usaco_guide.md"
USACO_TREE_URL = "https://api.github.com/repos/cpinitiative/usaco-guide/git/trees/master?recursive=1"
USACO_RAW_BASE = "https://raw.githubusercontent.com/cpinitiative/usaco-guide/master/"

_CONFIG_DEFAULTS: dict[str, object] = {
    "atcoder_user": "",
    "cf_user": "",
    "source_file": "cf.cpp",
    "template_file": "Template.cpp",
    "plan_file": "cp_weekly_plan.md",
    "cxx": "g++",
    "cxx_std": "c++20",
    "timeout": 4.0,
    "no_spoilers": False,
}

_CPALGO_TEMPLATE_MAP: dict[str, list[str]] = {
    "data_structures/disjoint_set_union.md": ["DisjointSet.cpp"],
    "string/string-hashing.md": ["RollingHash.cpp"],
    "combinatorics/binomial-coefficients.md": ["nCr.cpp"],
    "graph/strongly-connected-components.md": ["SCC.cpp"],
    "graph/dijkstra.md": ["Dijkstra.cpp"],
    "graph/dijkstra_sparse.md": ["Dijkstra.cpp"],
    "graph/bellman_ford.md": ["BellmanFord.cpp"],
    "graph/all-pair-shortest-path-floyd-warshall.md": ["FloydWarshall.cpp"],
    "graph/mst_prim.md": ["Prims.cpp"],
    "graph/lca_binary_lifting.md": ["BinaryLifting.cpp"],
}


def _load_config() -> dict:
    """Load CLI preferences from .cp_cache/config.json."""
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {}


def _save_config(cfg: dict) -> None:
    """Persist CLI preferences to .cp_cache/config.json."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def _effective_config() -> dict[str, object]:
    """Return merged defaults + persisted user overrides."""
    merged = dict(_CONFIG_DEFAULTS)
    merged.update(_load_config())
    return merged


def _get_setting(key: str):
    """Fetch a configuration setting with fallback to defaults."""
    cfg = _load_config()
    if key in cfg and cfg[key] not in (None, ""):
        return cfg[key]
    return _CONFIG_DEFAULTS.get(key)


def _coerce_config_value(key: str, raw: str):
    """Coerce string CLI value to the expected type for a config key."""
    if key not in _CONFIG_DEFAULTS:
        valid = ", ".join(sorted(_CONFIG_DEFAULTS))
        raise RuntimeError(f"Unknown config key '{key}'. Valid keys: {valid}")
    default = _CONFIG_DEFAULTS[key]
    if isinstance(default, bool):
        low = raw.strip().lower()
        if low in {"1", "true", "yes", "on"}:
            return True
        if low in {"0", "false", "no", "off"}:
            return False
        raise RuntimeError(f"Invalid boolean for '{key}': {raw}")
    if isinstance(default, float):
        try:
            return float(raw)
        except ValueError as exc:
            raise RuntimeError(f"Invalid number for '{key}': {raw}") from exc
    return raw


def _emit_json(payload: object) -> None:
    """Print structured JSON output cleanly to stdout."""
    print(json.dumps(payload, indent=2))


def _resolve_user_handle(args: argparse.Namespace, key: str) -> str:
    """Return explicit --user or configured default handle for key."""
    explicit = (getattr(args, "user", "") or "").strip()
    if explicit:
        return explicit
    return str(_get_setting(key) or "").strip()


def _cmd_config(args: argparse.Namespace) -> int:
    """Inspect or modify CLI preferences in .cp_cache/config.json."""
    cfg = _load_config()
    if args.action == "show":
        effective = _effective_config()
        if getattr(args, "json", False):
            _emit_json({"config_path": str(CONFIG_PATH), "settings": effective})
            return 0
        print(f"Configuration ({CONFIG_PATH.relative_to(ROOT)}):")
        for k in sorted(_CONFIG_DEFAULTS):
            src = "override" if k in cfg else "default"
            print(f"  {k:<15} = {effective[k]!r} ({src})")
        return 0

    if args.action == "set":
        if not args.key or args.value is None:
            raise RuntimeError("Usage: cp.py config set <key> <value>")
        val = _coerce_config_value(args.key, args.value)
        cfg[args.key] = val
        _save_config(cfg)
        if getattr(args, "json", False):
            _emit_json({"key": args.key, "value": val, "settings": _effective_config()})
        else:
            print(f"Set {args.key} = {val!r}")
        return 0

    if args.action == "unset":
        if not args.key:
            raise RuntimeError("Usage: cp.py config unset <key>")
        if args.key not in _CONFIG_DEFAULTS:
            valid = ", ".join(sorted(_CONFIG_DEFAULTS))
            raise RuntimeError(f"Unknown config key '{args.key}'. Valid keys: {valid}")
        cfg.pop(args.key, None)
        _save_config(cfg)
        if getattr(args, "json", False):
            _emit_json({"unset": args.key, "settings": _effective_config()})
        else:
            print(f"Reset {args.key} to default ({_CONFIG_DEFAULTS[args.key]!r})")
        return 0

    return 0


def _hide_spoilers(args: argparse.Namespace) -> bool:
    """Determine whether topic/technique tags should be hidden for pick."""
    if getattr(args, "spoilers", False):
        return False
    if getattr(args, "no_spoilers", False):
        return True
    return bool(_get_setting("no_spoilers"))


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
    handle = _resolve_user_handle(args, "atcoder_user")
    solved = _atcoder_solved_ids(handle) if handle else set()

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
    if getattr(args, "json", False):
        _emit_json(
            {
                "source": "atcoder",
                "total": len(matches),
                "shown": len(shown),
                "problems": [
                    {"id": pid, "difficulty": diff_val, "title": title, "url": url}
                    for pid, diff_val, title, url in shown
                ],
            }
        )
        return 0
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
        if getattr(args, "json", False):
            _emit_json(
                {
                    "source": "cses",
                    "total_tasks": len(tasks),
                    "categories": [
                        {
                            "category": cat,
                            "solved": sum(1 for i in items if i["status"] == "solved"),
                            "total": len(items),
                        }
                        for cat, items in cats.items()
                    ],
                }
            )
            return 0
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
    hide = _hide_spoilers(args)
    if getattr(args, "json", False):
        _emit_json(
            {
                "source": "cses",
                "total": len(matches),
                "shown": len(shown),
                "spoilers_hidden": hide,
                "problems": [
                    {
                        "id": t["id"],
                        "status": t.get("status", "unsolved"),
                        "solved_count": t.get("solved_count", 0),
                        "title": t["title"],
                        "url": t["url"],
                        **({} if hide else {"category": t["category"]}),
                    }
                    for _, t in shown
                ],
            }
        )
        return 0
    if not shown:
        print("No matching CSES tasks found.")
        return 0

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
    hide = _hide_spoilers(args)
    if getattr(args, "json", False):
        _emit_json(
            {
                "source": "lc",
                "total": len(matches),
                "shown": len(shown),
                "spoilers_hidden": hide,
                "problems": [
                    {
                        "id": p["id"],
                        "difficulty": p["difficulty"],
                        "status": p.get("status", "unsolved"),
                        "ac_rate": p.get("ac_rate", 0.0),
                        "title": p["title"],
                        "url": p["url"],
                        **({} if hide else {"tags": p.get("tags", [])}),
                    }
                    for p in shown
                ],
            }
        )
        return 0
    if not shown:
        print("No matching LeetCode problems found.")
        return 0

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
    handle = _resolve_user_handle(args, "cf_user")
    solved = _cf_solved_ids(handle) if handle else set()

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
    hide = _hide_spoilers(args)
    if getattr(args, "json", False):
        _emit_json(
            {
                "source": "cf-edu" if edu_only else "cf",
                "total": len(matches),
                "shown": len(shown),
                "spoilers_hidden": hide,
                "problems": [
                    {
                        "id": key,
                        "rating": rating,
                        "title": title,
                        "url": url,
                        **({} if hide else {"tags": sorted(tags_str.split(", ")) if tags_str else []}),
                    }
                    for key, rating, tags_str, title, url in shown
                ],
            }
        )
        return 0
    if not shown:
        print("No matching Codeforces problems found.")
        return 0

    print(f"Showing {len(shown)} of {len(matches)} Codeforces matches:")
    for key, rating, tags_str, title, url in shown:
        if hide:
            print(f"  {key:<8} | {rating:4d} | {title} | {url}")
        else:
            print(f"  {key:<8} | {rating:4d} | {title} [{tags_str}] | {url}")
    return 0


_CPALGO_HOST_PLATFORMS: tuple[tuple[str, str], ...] = (
    ("codeforces.com", "CF"),
    ("spoj.com", "SPOJ"),
    ("onlinejudge.org", "UVA"),
    ("cses.fi", "CSES"),
    ("atcoder.jp", "AC"),
    ("leetcode.com", "LC"),
    ("codechef.com", "CC"),
    ("acm.timus.ru", "TIMUS"),
    ("topcoder.com", "TC"),
    ("hackerrank.com", "HR"),
    ("open.kattis.com", "KATTIS"),
    ("poj.org", "POJ"),
    ("lightoj.com", "LIGHTOJ"),
    ("vjudge.net", "VJ"),
    ("dmoj.ca", "DMOJ"),
    ("e-olymp.com", "EOLYMP"),
    ("eolymp.com", "EOLYMP"),
    ("hackerearth.com", "HE"),
    ("toph.co", "TOPH"),
    ("acmicpc.net", "BOJ"),
    ("usaco.org", "USACO"),
    ("judge.yosupo.jp", "YOSUPO"),
    ("oj.uz", "OJUZ"),
    ("csacademy.com", "CSA"),
    ("projecteuler.net", "PE"),
    ("szkopul.edu.pl", "SZKOPUL"),
    ("acm.hdu.edu.cn", "HDU"),
)

_CPALGO_PROBLEM_HEADING_RE = re.compile(
    r"^#{1,3}\s+(?:Practi[cs]e\s+Problems|Problems|Related\s+problems.*|Related\s+tasks|Exercises)\b:?\s*$",
    re.MULTILINE | re.IGNORECASE,
)
_CPALGO_MD_LINK_RE = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\((https?://[^)\s]+)\)")


def _cpalgo_platform_from_url(url: str) -> str:
    """Map a problem URL to a short judge/platform label."""
    host = urllib.parse.urlparse(url).netloc.lower()
    for domain, label in _CPALGO_HOST_PLATFORMS:
        if domain in host:
            return label
    return "OTHER"


def _parse_cpalgo_nav(nav_md: str) -> list[dict]:
    """Parse cp-algorithms src/navigation.md into ordered article records."""
    articles: list[dict] = []
    category = ""
    subcategory = ""
    for line in nav_md.splitlines():
        stripped = line.lstrip(" ")
        if not stripped.startswith("- "):
            continue
        indent = len(line) - len(stripped)
        item = stripped[2:].strip()
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+\.md)\)", item)
        if not m:
            if indent == 0:
                category = item
                subcategory = ""
            else:
                subcategory = item
            continue
        if category.lower() == "home":
            continue
        title, rel_path = m.group(1).strip(), m.group(2).strip()
        html_path = rel_path[:-3] + ".html"
        articles.append(
            {
                "category": category,
                "subcategory": subcategory,
                "title": title,
                "path": rel_path,
                "url": f"https://cp-algorithms.com/{html_path}",
                "templates": [t for t in _CPALGO_TEMPLATE_MAP.get(rel_path, []) if (ROOT / t).exists()],
                "problems": [],
            }
        )
    return articles


def _extract_cpalgo_problems(article_md: str) -> list[dict]:
    """Extract problem links from an article's practice problems section."""
    m = _CPALGO_PROBLEM_HEADING_RE.search(article_md)
    if not m:
        return []
    section = article_md[m.end() :]
    next_h = re.search(r"^#{1,2}\s+", section, re.MULTILINE)
    if next_h:
        section = section[: next_h.start()]

    seen: set[str] = set()
    problems: list[dict] = []
    for lm in _CPALGO_MD_LINK_RE.finditer(section):
        label = " ".join(lm.group(1).split())
        url = lm.group(2).strip()
        if url in seen:
            continue
        seen.add(url)
        problems.append(
            {
                "title": label,
                "url": url,
                "platform": _cpalgo_platform_from_url(url),
            }
        )
    return problems


def _load_cpalgo_articles(refresh: bool = False) -> list[dict]:
    """Load cp-algorithms articles and practice problems, caching for 7 days."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "cpalgo_articles.json"
    max_age = DEFAULT_TTL_DAYS * 86400
    if not refresh and cache_path.exists() and (time.time() - cache_path.stat().st_mtime) < max_age:
        return json.loads(cache_path.read_text(encoding="utf-8"))

    raw = _http_get(CPALGO_TARBALL_URL, timeout=30)
    src_files: dict[str, str] = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
        for member in tf.getmembers():
            if not member.isfile() or "/src/" not in member.name or not member.name.endswith(".md"):
                continue
            rel = member.name.split("/src/", 1)[1]
            extracted = tf.extractfile(member)
            if extracted is not None:
                src_files[rel] = extracted.read().decode("utf-8", errors="replace")

    nav_md = src_files.get("navigation.md")
    if not nav_md:
        raise RuntimeError("Failed to find src/navigation.md in cp-algorithms archive.")

    articles = _parse_cpalgo_nav(nav_md)
    for art in articles:
        art_md = src_files.get(art["path"], "")
        art["problems"] = _extract_cpalgo_problems(art_md)

    cache_path.write_text(json.dumps(articles, indent=2), encoding="utf-8")
    return articles


def _cached_local_solved_ids() -> tuple[set[str], set[str]]:
    """Load solved CSES task IDs and LeetCode slugs from local caches if present."""
    cses_solved: set[str] = set()
    cses_path = CACHE_DIR / "cses_problems.json"
    if cses_path.exists():
        for item in json.loads(cses_path.read_text(encoding="utf-8")):
            if item.get("status") == "solved":
                cses_solved.add(str(item.get("id", "")))

    lc_solved: set[str] = set()
    lc_path = CACHE_DIR / "lc_problems.json"
    if lc_path.exists():
        for item in json.loads(lc_path.read_text(encoding="utf-8")):
            if item.get("status") == "solved":
                lc_solved.add(str(item.get("slug", "")).lower())
    return cses_solved, lc_solved


def _is_cpalgo_problem_solved(
    prob: dict,
    cf_solved: set[str],
    ac_solved: set[str],
    cses_solved: set[str],
    lc_solved: set[str],
) -> bool:
    """Best-effort solved check using CF/AtCoder handles and local CSES/LC caches."""
    platform = prob.get("platform", "")
    url = prob.get("url", "")
    if platform == "CF" and cf_solved:
        m = re.search(r"/(?:contest|gym)/(\d+)/problem/([a-zA-Z]\d*)|/problemset/problem/(\d+)/([a-zA-Z]\d*)", url)
        if m:
            cid = m.group(1) or m.group(3)
            idx = (m.group(2) or m.group(4)).upper()
            return f"{cid}{idx}" in cf_solved
    elif platform == "AC" and ac_solved:
        m = re.search(r"/tasks/([a-z0-9_]+)", url, re.IGNORECASE)
        if m:
            return m.group(1).lower() in ac_solved
    elif platform == "CSES" and cses_solved:
        m = re.search(r"/task/(\d+)", url)
        if m:
            return m.group(1) in cses_solved
    elif platform == "LC" and lc_solved:
        m = re.search(r"/problems/([^/]+)/?", url)
        if m:
            return m.group(1).lower() in lc_solved
    return False


def _resolve_solved_sets(args: argparse.Namespace) -> tuple[set[str], set[str], set[str], set[str]]:
    """Collect CF, AtCoder, CSES, and LC solved IDs from handles/config/caches."""
    cf_handle = _resolve_user_handle(args, "cf_user")
    ac_handle = _resolve_user_handle(args, "atcoder_user")
    cf_solved = _cf_solved_ids(cf_handle) if cf_handle else set()
    ac_solved = _atcoder_solved_ids(ac_handle) if ac_handle else set()
    cses_solved, lc_solved = _cached_local_solved_ids()
    return cf_solved, ac_solved, cses_solved, lc_solved


def _cmd_pick_cpalgo(args: argparse.Namespace) -> int:
    """List cp-algorithms topics and practice problems across all judges."""
    articles = _load_cpalgo_articles(refresh=args.refresh)

    if args.category.strip().lower() == "list":
        cats: dict[str, list[dict]] = {}
        for art in articles:
            cats.setdefault(art["category"], []).append(art)
        total_probs = sum(len(a["problems"]) for a in articles)
        if getattr(args, "json", False):
            _emit_json(
                {
                    "source": "cpalgo",
                    "total_articles": len(articles),
                    "total_problems": total_probs,
                    "categories": [
                        {
                            "category": cat,
                            "articles": len(items),
                            "problems": sum(len(i["problems"]) for i in items),
                        }
                        for cat, items in cats.items()
                    ],
                }
            )
            return 0
        print(f"cp-algorithms Categories ({len(articles)} articles, {total_probs} practice links):")
        for cat, items in cats.items():
            p_cnt = sum(len(i["problems"]) for i in items)
            print(f"  {cat:<24} | {len(items):2d} articles | {p_cnt:3d} problems")
        return 0

    if args.tags.strip().lower() == "list":
        counts: dict[str, int] = {}
        for art in articles:
            for prob in art["problems"]:
                counts[prob["platform"]] = counts.get(prob["platform"], 0) + 1
        if getattr(args, "json", False):
            _emit_json({"source": "cpalgo", "total_links": sum(counts.values()), "platforms": counts})
            return 0
        print(f"cp-algorithms Practice Platforms ({sum(counts.values())} total links):")
        for plat, cnt in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"  {plat:<10} | {cnt:3d}")
        return 0

    cat_filters = [c.strip().lower() for c in args.category.split(",") if c.strip()] if args.category else []
    want_plats = {t.strip().upper() for t in args.tags.split(",") if t.strip()} if args.tags else set()
    ban_plats = {t.strip().upper() for t in args.exclude_tags.split(",") if t.strip()} if args.exclude_tags else set()

    filter_solved = args.status == "unsolved"
    cf_solved, ac_solved, cses_solved, lc_solved = (
        _resolve_solved_sets(args) if filter_solved else (set(), set(), set(), set())
    )

    matches: list[tuple[dict, dict]] = []
    for art in articles:
        haystack = f"{art['category']} {art['subcategory']} {art['title']} {art['path']}".lower()
        if cat_filters and not any(cf in haystack for cf in cat_filters):
            continue
        for prob in art["problems"]:
            plat = prob["platform"]
            if want_plats and plat not in want_plats:
                continue
            if ban_plats and plat in ban_plats:
                continue
            if filter_solved and _is_cpalgo_problem_solved(prob, cf_solved, ac_solved, cses_solved, lc_solved):
                continue
            matches.append((art, prob))

    if args.random:
        random.shuffle(matches)

    shown = matches[: args.limit]
    hide = _hide_spoilers(args)
    if getattr(args, "json", False):
        _emit_json(
            {
                "source": "cpalgo",
                "total": len(matches),
                "shown": len(shown),
                "spoilers_hidden": hide,
                "problems": [
                    {
                        "platform": prob["platform"],
                        "title": prob["title"],
                        "url": prob["url"],
                        **(
                            {}
                            if hide
                            else {
                                "article": art["title"],
                                "article_url": art["url"],
                                "category": art["category"],
                                "templates": art["templates"],
                            }
                        ),
                    }
                    for art, prob in shown
                ],
            }
        )
        return 0

    if not shown:
        print("No matching cp-algorithms practice problems found.")
        return 0

    print(f"Showing {len(shown)} of {len(matches)} cp-algorithms matches:")
    for art, prob in shown:
        if hide:
            print(f"  {prob['platform']:<7} | {prob['title']} | {prob['url']}")
        else:
            tpl = f" ({', '.join(art['templates'])})" if art["templates"] else ""
            print(f"  {prob['platform']:<7} | {prob['title']} [{art['title']}{tpl}] | {prob['url']}")
    return 0


def _read_checked_cpalgo_urls(path: Path) -> set[str]:
    """Collect URLs already checked off as [x] in an existing checklist markdown file."""
    if not path.exists():
        return set()
    checked: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\s*-\s+\[[xX]\]\s+", line):
            m = _CPALGO_MD_LINK_RE.search(line)
            if m:
                checked.add(m.group(2).strip())
    return checked


def _cmd_cpalgo_doc(args: argparse.Namespace) -> int:
    """Generate cp_algorithms.md reference + practice problems checklist."""
    articles = _load_cpalgo_articles(refresh=args.refresh)
    out_path = Path(args.output).expanduser()
    if not out_path.is_absolute():
        out_path = ROOT / out_path

    checked_urls = _read_checked_cpalgo_urls(out_path)
    cses_solved, lc_solved = _cached_local_solved_ids()

    total_probs = sum(len(a["problems"]) for a in articles)
    lines: list[str] = [
        "# CP-Algorithms Reference & Practice Problems",
        "",
        f"> Auto-synced from `cp-algorithms/cp-algorithms` ({len(articles)} articles, {total_probs} practice problems across CF, CSES, AtCoder, SPOJ, UVa, Timus, CodeChef, TopCoder, etc.).",
        ">",
        "> **CLI usage:** `python3 cp.py pick --source cpalgo --category dsu` | `python3 cp.py cpalgo-doc --refresh`",
        "",
    ]

    tpl_entries = sorted({t for art in articles for t in art["templates"]})
    if tpl_entries:
        lines.append("## Local Repo Templates Covered")
        for tpl in tpl_entries:
            matched_arts = [f"[{a['title']}]({a['url']})" for a in articles if tpl in a["templates"]]
            lines.append(f"- [{tpl}]({tpl}) — {', '.join(matched_arts)}")
        lines.extend(["", "---", ""])

    cur_cat = ""
    cur_sub = ""
    for art in articles:
        if art["category"] != cur_cat:
            if cur_cat:
                lines.append("---")
                lines.append("")
            cur_cat = art["category"]
            cur_sub = ""
            lines.append(f"## {cur_cat}")
            lines.append("")
        if art["subcategory"] and art["subcategory"] != cur_sub:
            cur_sub = art["subcategory"]
            lines.append(f"### {cur_sub}")
            lines.append("")

        tpl_suffix = (
            " — Template: " + ", ".join(f"[{t}]({t})" for t in art["templates"])
            if art["templates"]
            else ""
        )
        lines.append(f"- **[{art['title']}]({art['url']})**{tpl_suffix}")
        for prob in art["problems"]:
            is_done = prob["url"] in checked_urls or _is_cpalgo_problem_solved(
                prob, set(), set(), cses_solved, lc_solved
            )
            box = "x" if is_done else " "
            lines.append(f"  - [{box}] [{prob['title']}]({prob['url']}) *({prob['platform']})*")
        lines.append("")

    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    rel_out = out_path.relative_to(ROOT) if out_path.is_relative_to(ROOT) else out_path
    print(f"Wrote {len(articles)} articles and {total_probs} practice problems -> {rel_out}")
    return 0


_USACO_SECTION_NAMES: dict[str, str] = {
    "general": "General",
    "bronze": "Bronze",
    "silver": "Silver",
    "gold": "Gold",
    "plat": "Platinum",
    "adv": "Advanced",
}


def _parse_usaco_ordering(ordering_ts: str) -> dict[str, tuple[str, str, int]]:
    """Parse content/ordering.ts into module_id -> (division, chapter, rank)."""
    m_obj = re.search(r"const\s+MODULE_ORDERING[^=]*=\s*\{(.*?)\n\};", ordering_ts, re.S)
    if not m_obj:
        return {}
    body = m_obj.group(1)
    sec_re = re.compile(r"^\s*(general|bronze|silver|gold|plat|adv)\s*:\s*\[", re.M)
    sec_matches = list(sec_re.finditer(body))

    order_map: dict[str, tuple[str, str, int]] = {}
    rank = 0
    chapter_re = re.compile(r"name\s*:\s*(['\"])(.*?)\1.*?items\s*:\s*\[(.*?)\]", re.S)
    for idx, sm in enumerate(sec_matches):
        sec_id = sm.group(1)
        start = sm.end()
        end = sec_matches[idx + 1].start() if idx + 1 < len(sec_matches) else len(body)
        chunk = body[start:end]
        for cm in chapter_re.finditer(chunk):
            chapter = cm.group(2).strip()
            for mod_id in re.findall(r"['\"]([a-z0-9-]+)['\"]", cm.group(3)):
                order_map[mod_id] = (sec_id, chapter, rank)
                rank += 1
    return order_map


def _parse_mdx_frontmatter(mdx_text: str) -> dict[str, str]:
    """Extract simple scalar metadata fields from MDX YAML frontmatter."""
    m = re.match(r"^---\s*\n(.*?)\n---", mdx_text, re.S)
    if not m:
        return {}
    out: dict[str, str] = {}
    cur_key = ""
    buf: list[str] = []
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z0-9_]+)\s*:\s*(.*)$", line)
        if km:
            if cur_key and buf:
                out[cur_key] = " ".join(buf).strip().strip("'\"")
            cur_key = km.group(1)
            val = km.group(2).strip()
            buf = [val] if val else []
        elif cur_key and line.startswith((" ", "\t")) and not line.lstrip().startswith("-"):
            buf.append(line.strip())
    if cur_key and buf:
        out[cur_key] = " ".join(buf).strip().strip("'\"")
    return out


def _usaco_platform(source: str, url: str) -> str:
    """Normalize USACO Guide problem source/URL into short platform tag."""
    src_map = {
        "CSES": "CSES",
        "CF": "CF",
        "AC": "AC",
        "LC": "LC",
        "YS": "YOSUPO",
        "SPOJ": "SPOJ",
        "UVA": "UVA",
        "CCC": "DMOJ",
        "DMOJ": "DMOJ",
        "KATTIS": "KATTIS",
        "TIMUS": "TIMUS",
        "BRONZE": "USACO",
        "SILVER": "USACO",
        "GOLD": "USACO",
        "PLAT": "USACO",
        "OLD BRONZE": "USACO",
        "OLD SILVER": "USACO",
        "OLD GOLD": "USACO",
    }
    up = source.strip().upper()
    if up in src_map:
        return src_map[up]
    parsed = _cpalgo_platform_from_url(url)
    return parsed if parsed != "OTHER" else (up or "OTHER")


def _load_usaco_guide(refresh: bool = False) -> list[dict]:
    """Fetch and cache USACO Guide modules and problem lists from GitHub."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "usaco_guide.json"
    max_age = DEFAULT_TTL_DAYS * 86400
    if not refresh and cache_path.exists() and (time.time() - cache_path.stat().st_mtime) < max_age:
        return json.loads(cache_path.read_text(encoding="utf-8"))

    tree_payload = json.loads(_http_get(USACO_TREE_URL, timeout=20).decode("utf-8"))
    tree_paths = {
        item["path"]
        for item in tree_payload.get("tree", [])
        if item.get("type") == "blob" and item.get("path", "").startswith("content/")
    }
    prob_paths = sorted(p for p in tree_paths if p.endswith(".problems.json"))
    mdx_paths = [p[:-len(".problems.json")] + ".mdx" for p in prob_paths if (p[:-len(".problems.json")] + ".mdx") in tree_paths]

    def _fetch_text(rel_path: str) -> tuple[str, str]:
        raw = _http_get(USACO_RAW_BASE + urllib.parse.quote(rel_path), timeout=20)
        return rel_path, raw.decode("utf-8", errors="replace")

    fetched: dict[str, str] = {}
    targets = ["content/ordering.ts", *prob_paths, *mdx_paths]
    with ThreadPoolExecutor(max_workers=16) as pool:
        for rel_path, content in pool.map(_fetch_text, targets):
            fetched[rel_path] = content

    order_map = _parse_usaco_ordering(fetched.get("content/ordering.ts", ""))
    modules: list[dict] = []
    for pp in prob_paths:
        prob_json = json.loads(fetched[pp])
        mdx_path = pp[:-len(".problems.json")] + ".mdx"
        meta = _parse_mdx_frontmatter(fetched.get(mdx_path, ""))
        mod_id = str(prob_json.get("MODULE_ID") or meta.get("id") or Path(pp).stem.split(".")[0]).strip()
        sec_id, chapter, rank = order_map.get(mod_id, ("other", "Other", 10**6))
        if sec_id == "other":
            folder = Path(pp).parent.name.lower()
            for candidate in _USACO_SECTION_NAMES:
                if candidate in folder:
                    sec_id = candidate
                    break

        seen_urls: set[str] = set()
        problems: list[dict] = []
        for val in prob_json.values():
            if not isinstance(val, list):
                continue
            for item in val:
                if not isinstance(item, dict):
                    continue
                url = str(item.get("url") or "").strip()
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)
                src = str(item.get("source") or "")
                problems.append(
                    {
                        "id": str(item.get("uniqueId") or item.get("name") or ""),
                        "title": str(item.get("name") or item.get("uniqueId") or ""),
                        "url": url,
                        "source": src,
                        "platform": _usaco_platform(src, url),
                        "difficulty": str(item.get("difficulty") or "Unknown"),
                        "starred": bool(item.get("isStarred")),
                        "tags": [str(t) for t in item.get("tags") or []],
                    }
                )

        modules.append(
            {
                "id": mod_id,
                "section": sec_id,
                "division": _USACO_SECTION_NAMES.get(sec_id, sec_id.title()),
                "chapter": chapter,
                "rank": rank,
                "title": meta.get("title") or mod_id.replace("-", " ").title(),
                "description": meta.get("description") or "",
                "url": f"https://usaco.guide/{sec_id}/{mod_id}",
                "problems": problems,
            }
        )

    modules.sort(key=lambda m: (m["rank"], m["title"]))
    cache_path.write_text(json.dumps(modules, indent=2), encoding="utf-8")
    return modules


def _cmd_pick_usaco(args: argparse.Namespace) -> int:
    """List USACO Guide problems filtered by division/module, difficulty, and tags."""
    modules = _load_usaco_guide(refresh=args.refresh)

    if args.category.strip().lower() == "list":
        divs: dict[str, list[dict]] = {}
        for m in modules:
            divs.setdefault(m["division"], []).append(m)
        total_probs = sum(len(m["problems"]) for m in modules)
        if getattr(args, "json", False):
            _emit_json(
                {
                    "source": "usaco",
                    "total_modules": len(modules),
                    "total_problems": total_probs,
                    "divisions": [
                        {
                            "division": div,
                            "modules": len(items),
                            "problems": sum(len(i["problems"]) for i in items),
                            "starred": sum(1 for i in items for p in i["problems"] if p.get("starred")),
                        }
                        for div, items in divs.items()
                    ],
                }
            )
            return 0
        print(f"USACO Guide Divisions ({len(modules)} modules, {total_probs} problems):")
        for div, items in divs.items():
            p_cnt = sum(len(i["problems"]) for i in items)
            s_cnt = sum(1 for i in items for p in i["problems"] if p.get("starred"))
            print(f"  {div:<12} | {len(items):2d} modules | {p_cnt:4d} problems ({s_cnt} starred)")
        return 0

    if args.tags.strip().lower() == "list":
        plats: dict[str, int] = {}
        diffs: dict[str, int] = {}
        for m in modules:
            for p in m["problems"]:
                plats[p["platform"]] = plats.get(p["platform"], 0) + 1
                diffs[p["difficulty"]] = diffs.get(p["difficulty"], 0) + 1
        if getattr(args, "json", False):
            _emit_json({"source": "usaco", "platforms": plats, "difficulties": diffs})
            return 0
        print("USACO Guide Platforms & Difficulties:")
        for plat, cnt in sorted(plats.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"  {plat:<10} | {cnt:4d}")
        print("Difficulties:", ", ".join(f"{k} ({v})" for k, v in diffs.items()))
        return 0

    cat_filters = [c.strip().lower() for c in args.category.split(",") if c.strip()] if args.category else []
    diff_tokens = (
        {d.strip().lower() for d in args.difficulty.split(",") if d.strip()}
        if args.difficulty and args.difficulty.lower() != "all"
        else set()
    )
    starred_only = "starred" in diff_tokens
    diff_tokens.discard("starred")

    want_tags = {t.strip().lower() for t in args.tags.split(",") if t.strip()} if args.tags else set()
    ban_tags = {t.strip().lower() for t in args.exclude_tags.split(",") if t.strip()} if args.exclude_tags else set()

    filter_solved = args.status == "unsolved"
    cf_solved, ac_solved, cses_solved, lc_solved = (
        _resolve_solved_sets(args) if filter_solved else (set(), set(), set(), set())
    )

    matches: list[tuple[dict, dict]] = []
    for mod in modules:
        haystack = f"{mod['division']} {mod['section']} {mod['chapter']} {mod['title']} {mod['id']}".lower()
        if cat_filters and not any(cf in haystack for cf in cat_filters):
            continue
        for prob in mod["problems"]:
            if starred_only and not prob.get("starred"):
                continue
            if diff_tokens and prob["difficulty"].lower() not in diff_tokens:
                continue
            ptokens = {prob["platform"].lower(), prob["source"].lower()} | {t.lower() for t in prob.get("tags", [])}
            if ban_tags and (ptokens & ban_tags):
                continue
            if want_tags:
                if args.all_tags and not want_tags.issubset(ptokens):
                    continue
                if not args.all_tags and not (ptokens & want_tags):
                    continue
            if filter_solved and _is_cpalgo_problem_solved(prob, cf_solved, ac_solved, cses_solved, lc_solved):
                continue
            matches.append((mod, prob))

    if args.random:
        random.shuffle(matches)

    shown = matches[: args.limit]
    hide = _hide_spoilers(args)
    if getattr(args, "json", False):
        _emit_json(
            {
                "source": "usaco",
                "total": len(matches),
                "shown": len(shown),
                "spoilers_hidden": hide,
                "problems": [
                    {
                        "id": prob["id"],
                        "platform": prob["platform"],
                        "difficulty": prob["difficulty"],
                        "starred": prob["starred"],
                        "title": prob["title"],
                        "url": prob["url"],
                        **(
                            {}
                            if hide
                            else {
                                "division": mod["division"],
                                "module": mod["title"],
                                "module_url": mod["url"],
                                "tags": prob["tags"],
                            }
                        ),
                    }
                    for mod, prob in shown
                ],
            }
        )
        return 0

    if not shown:
        print("No matching USACO Guide problems found.")
        return 0

    print(f"Showing {len(shown)} of {len(matches)} USACO Guide matches:")
    for mod, prob in shown:
        star = "*" if prob["starred"] else " "
        if hide:
            print(f"  {star}{prob['platform']:<7} | {prob['difficulty']:<9} | {prob['title']} | {prob['url']}")
        else:
            print(
                f"  {star}{prob['platform']:<7} | {prob['difficulty']:<9} | "
                f"{prob['title']} [{mod['division']} / {mod['title']}] | {prob['url']}"
            )
    return 0


def _cmd_usaco_doc(args: argparse.Namespace) -> int:
    """Generate usaco_guide.md curriculum and problem checklist."""
    modules = _load_usaco_guide(refresh=args.refresh)
    out_path = Path(args.output).expanduser()
    if not out_path.is_absolute():
        out_path = ROOT / out_path

    checked_urls = _read_checked_cpalgo_urls(out_path)
    cses_solved, lc_solved = _cached_local_solved_ids()

    total_probs = sum(len(m["problems"]) for m in modules)
    lines: list[str] = [
        "# USACO Guide Reference & Practice Problems",
        "",
        f"> Auto-synced from `cpinitiative/usaco-guide` ({len(modules)} modules, {total_probs} problems across Bronze $\\to$ Advanced; `★` marks starred priority problems).",
        ">",
        "> **CLI usage:** `python3 cp.py pick --source usaco --category gold --difficulty easy,starred` | `python3 cp.py usaco-doc --refresh`",
        "",
    ]

    cur_div = ""
    cur_chap = ""
    for mod in modules:
        if not mod["problems"]:
            continue
        if mod["division"] != cur_div:
            if cur_div:
                lines.append("---")
                lines.append("")
            cur_div = mod["division"]
            cur_chap = ""
            lines.append(f"## {cur_div}")
            lines.append("")
        if mod["chapter"] and mod["chapter"] != cur_chap:
            cur_chap = mod["chapter"]
            lines.append(f"### {cur_chap}")
            lines.append("")

        lines.append(f"- **[{mod['title']}]({mod['url']})**")
        for prob in mod["problems"]:
            is_done = prob["url"] in checked_urls or _is_cpalgo_problem_solved(
                prob, set(), set(), cses_solved, lc_solved
            )
            box = "x" if is_done else " "
            star = " ★" if prob["starred"] else ""
            lines.append(
                f"  - [{box}] [{prob['title']}]({prob['url']}) *({prob['platform']} — {prob['difficulty']}{star})*"
            )
        lines.append("")

    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    rel_out = out_path.relative_to(ROOT) if out_path.is_relative_to(ROOT) else out_path
    print(f"Wrote {len(modules)} modules and {total_probs} problems -> {rel_out}")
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


class _HTMLToMarkdown(HTMLParser):
    """Lightweight HTML-to-Markdown converter for spoiler-free problem statements."""

    _SKIP_TAGS = {"script", "style", "noscript"}

    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self._in_pre = False
        self._in_var = False
        self._in_code = False
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in self._SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return
        if t in {"h1", "h2", "h3", "h4"}:
            self._chunks.append("\n\n" + "#" * int(t[1]) + " ")
        elif t == "p":
            self._chunks.append("\n\n")
        elif t == "br":
            self._chunks.append("\n")
        elif t == "li":
            self._chunks.append("\n- ")
        elif t == "pre":
            self._in_pre = True
            self._chunks.append("\n```\n")
        elif t == "code" and not self._in_pre:
            self._in_code = True
            self._chunks.append("`")
        elif t == "var":
            self._in_var = True
            self._chunks.append("$")
        elif t == "sup":
            self._chunks.append("^{")
        elif t == "sub":
            self._chunks.append("_{")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in self._SKIP_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
            return
        if self._skip_depth > 0:
            return
        if t in {"h1", "h2", "h3", "h4", "p"}:
            self._chunks.append("\n")
        elif t == "pre":
            self._in_pre = False
            self._chunks.append("\n```\n")
        elif t == "code" and self._in_code:
            self._in_code = False
            self._chunks.append("`")
        elif t == "var" and self._in_var:
            self._in_var = False
            self._chunks.append("$")
        elif t in {"sup", "sub"}:
            self._chunks.append("}")

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        text = html.unescape(data)
        if not self._in_pre:
            text = re.sub(r"[ \t\r\n]+", " ", text)
        self._chunks.append(text)

    def markdown(self) -> str:
        raw = "".join(self._chunks).replace("\r\n", "\n")
        lines = [ln.rstrip() for ln in raw.splitlines()]
        cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
        return cleaned.strip() + "\n"


def _html_to_markdown(fragment: str) -> str:
    """Convert an HTML fragment into compact Markdown."""
    parser = _HTMLToMarkdown()
    parser.feed(fragment)
    parser.close()
    return parser.markdown()


def _extract_balanced_tag(raw_html: str, start_idx: int, tag: str) -> str:
    """Extract outer HTML for a balanced tag starting at start_idx."""
    open_re = re.compile(rf"</?{tag}\b[^>]*>", re.IGNORECASE)
    depth = 0
    for m in open_re.finditer(raw_html, start_idx):
        token = m.group(0)
        if token.startswith("</"):
            depth -= 1
            if depth == 0:
                return raw_html[start_idx : m.end()]
        elif not token.endswith("/>"):
            depth += 1
    return raw_html[start_idx:]


def _extract_statement_md(platform: str, raw_html: str, url: str) -> tuple[str, str]:
    """Return (title, spoiler_free_statement_md) from problem HTML."""
    title = ""
    body_md = ""
    if platform == "atcoder":
        tm = re.search(r"<title>(.*?)</title>", raw_html, re.S | re.I)
        if tm:
            title = html.unescape(tm.group(1)).strip()
        lm = re.search(r"Time Limit:\s*[^<\n]+.*?Memory Limit:\s*[^<\n]+", raw_html, re.S | re.I)
        limits = re.sub(r"<[^>]+>", "", lm.group(0)).strip() if lm else ""
        en_idx = raw_html.find('<span class="lang-en">')
        if en_idx != -1:
            frag = _extract_balanced_tag(raw_html, en_idx, "span")
        else:
            ts_idx = raw_html.find('id="task-statement"')
            frag = raw_html[ts_idx : ts_idx + 20000] if ts_idx != -1 else ""
        body_md = _html_to_markdown(frag) if frag else ""
        header = f"# {title or 'AtCoder Problem'}\n\nSource: {url}\n"
        if limits:
            header += f"{limits}\n"
        return title, (header + "\n" + body_md).strip() + "\n"

    if platform == "cses":
        hm = re.search(r"<h1[^>]*>(.*?)</h1>", raw_html, re.S | re.I)
        if hm:
            title = html.unescape(re.sub(r"<[^>]+>", "", hm.group(1))).strip()
        cm = re.search(r'<ul class="task-constraints">(.*?)</ul>', raw_html, re.S | re.I)
        limits = _html_to_markdown(cm.group(0)) if cm else ""
        md_idx = raw_html.find('<div class="md">')
        frag = _extract_balanced_tag(raw_html, md_idx, "div") if md_idx != -1 else ""
        body_md = _html_to_markdown(frag) if frag else ""
        header = f"# {title or 'CSES Problem'}\n\nSource: {url}\n"
        if limits:
            header += f"\n{limits}"
        return title, (header + "\n" + body_md).strip() + "\n"

    if platform == "cf":
        ps_idx = raw_html.find('<div class="problem-statement">')
        if ps_idx != -1:
            frag = _extract_balanced_tag(raw_html, ps_idx, "div")
            tm = re.search(r'<div class="title">(.*?)</div>', frag, re.S | re.I)
            if tm:
                title = html.unescape(re.sub(r"<[^>]+>", "", tm.group(1))).strip()
            body_md = _html_to_markdown(frag)
        header = f"# {title or 'Codeforces Problem'}\n\nSource: {url}\n"
        return title, (header + "\n" + body_md).strip() + "\n"

    return title, ""


def _resolve_fetch_target(target: str) -> tuple[str, str, str]:
    """Normalize a problem ID or URL into (platform, problem_id, url)."""
    t = target.strip()
    if t.startswith("http://") or t.startswith("https://"):
        if "atcoder.jp" in t:
            m = re.search(r"/tasks/([a-z0-9_]+)", t, re.I)
            return "atcoder", (m.group(1).lower() if m else t), t
        if "cses.fi" in t:
            m = re.search(r"/task/(\d+)", t)
            return "cses", (m.group(1) if m else t), t
        if "codeforces.com" in t:
            m = re.search(r"/(?:contest|gym)/(\d+)/problem/([a-zA-Z]\d*)|/problemset/problem/(\d+)/([a-zA-Z]\d*)", t)
            pid = f"{m.group(1) or m.group(3)}{(m.group(2) or m.group(4)).upper()}" if m else t
            return "cf", pid, t
        if "spoj.com" in t:
            m = re.search(r"/problems/([A-Za-z0-9_]+)", t)
            return "spoj", (m.group(1).upper() if m else t), t
        raise RuntimeError(f"Unsupported URL host: {t}")

    if re.fullmatch(r"\d+", t):
        return "cses", t, f"https://cses.fi/problemset/task/{t}"

    m_ac = re.fullmatch(r"([a-z0-9]+)_([a-z0-9]+)", t, re.IGNORECASE)
    if m_ac:
        cid = m_ac.group(1).lower()
        pid = t.lower()
        return "atcoder", pid, f"https://atcoder.jp/contests/{cid}/tasks/{pid}"

    m_cf = re.fullmatch(r"(\d+)/?([a-zA-Z]\d*)", t)
    if m_cf:
        pid = f"{m_cf.group(1)}{m_cf.group(2).upper()}"
        return "cf", pid, f"https://codeforces.com/problemset/problem/{m_cf.group(1)}/{m_cf.group(2).upper()}"

    raise RuntimeError(
        f"Could not recognize problem '{target}'. "
        "Use AtCoder ID (abc350_d), CSES ID (1643), CF ID (1795C), or full URL."
    )


def _write_samples(
    pairs: list[tuple[str, str]],
    statement_md: str = "",
    meta: dict | None = None,
) -> None:
    """Clear old .cp_samples files, write new pairs, statement, meta, and input.txt."""
    if SAMPLES_DIR.exists():
        shutil.rmtree(SAMPLES_DIR)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    for idx, (inp, out) in enumerate(pairs, start=1):
        (SAMPLES_DIR / f"sample_{idx}.in").write_text(inp.lstrip("\n"), encoding="utf-8")
        (SAMPLES_DIR / f"sample_{idx}.out").write_text(out.lstrip("\n"), encoding="utf-8")

    if statement_md:
        (SAMPLES_DIR / "statement.md").write_text(statement_md, encoding="utf-8")
    if meta:
        (SAMPLES_DIR / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    (ROOT / "input.txt").write_text(pairs[0][0].lstrip("\n"), encoding="utf-8")


def _cmd_fetch(args: argparse.Namespace) -> int:
    """Fetch sample tests and spoiler-free statement into .cp_samples/ and input.txt."""
    platform, pid, url = _resolve_fetch_target(args.target)
    as_json = getattr(args, "json", False)
    if platform == "spoj":
        msg = (
            "SPOJ blocks automated HTML fetches (HTTP 403 / anti-bot). "
            "Use `python3 cp.py sample add` (or `--clipboard` / `--in` / `--out`) to add samples locally."
        )
        if as_json:
            _emit_json({"ok": False, "platform": platform, "id": pid, "url": url, "error": msg})
        else:
            print(msg)
        return 1
    if platform == "cf":
        try:
            raw = _http_get(url).decode("utf-8", errors="replace")
        except RuntimeError as exc:
            msg = (
                f"{exc}. Codeforces frequently blocks automated HTML fetches (anti-bot/403). "
                "Use `python3 cp.py sample add` or paste into .cp_samples/sample_1.in & sample_1.out."
            )
            if as_json:
                _emit_json({"ok": False, "platform": platform, "id": pid, "url": url, "error": msg})
            else:
                print(msg)
            return 1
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
        msg = f"No sample input/output pairs parsed from {url}"
        if as_json:
            _emit_json({"ok": False, "platform": platform, "id": pid, "url": url, "error": msg})
        else:
            print(msg)
        return 1

    title, statement_md = _extract_statement_md(platform, raw, url)
    meta = {
        "platform": platform,
        "id": pid,
        "title": title,
        "url": url,
        "samples": len(pairs),
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _write_samples(pairs, statement_md=statement_md, meta=meta)

    if as_json:
        _emit_json(
            {
                "ok": True,
                "platform": platform,
                "id": pid,
                "title": title,
                "url": url,
                "samples": len(pairs),
                "statement_path": str((SAMPLES_DIR / "statement.md").relative_to(ROOT)) if statement_md else None,
            }
        )
        return 0

    print(f"Fetched {len(pairs)} sample(s) from {url}")
    if statement_md:
        print(f"  -> Statement saved to {(SAMPLES_DIR / 'statement.md').relative_to(ROOT)}")
    print(f"  -> Samples saved in {SAMPLES_DIR.relative_to(ROOT)}/ and copied sample 1 to input.txt")
    return 0


def _read_clipboard() -> str:
    """Try reading text from common Linux/macOS clipboard tools."""
    for cmd in (["wl-paste", "--no-newline"], ["xclip", "-o", "-selection", "clipboard"], ["xsel", "-ob"], ["pbpaste"]):
        if shutil.which(cmd[0]):
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode == 0:
                return proc.stdout
    raise RuntimeError("No clipboard utility found (tried wl-paste, xclip, xsel, pbpaste).")


def _read_interactive_block(label: str) -> str:
    """Read multi-line text from stdin until '===' line or EOF."""
    print(f"Paste {label} (end with a line containing '===' or Ctrl+D):")
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "===":
            break
        lines.append(line)
    text = "\n".join(lines)
    return text + ("\n" if text and not text.endswith("\n") else "")


def _sample_files_sorted() -> list[Path]:
    """Return existing sample_*.in files sorted numerically."""
    if not SAMPLES_DIR.exists():
        return []
    return sorted(
        SAMPLES_DIR.glob("sample_*.in"),
        key=lambda p: int(p.stem.split("_")[1]) if p.stem.split("_")[1].isdigit() else 0,
    )


def _cmd_sample(args: argparse.Namespace) -> int:
    """Manage local .cp_samples/ manually when a judge blocks automated fetch."""
    as_json = getattr(args, "json", False)
    if args.action == "clear":
        if SAMPLES_DIR.exists():
            shutil.rmtree(SAMPLES_DIR)
        if as_json:
            _emit_json({"ok": True, "cleared": True})
        else:
            print("Cleared .cp_samples/")
        return 0

    if args.action == "list":
        ins = _sample_files_sorted()
        items = [
            {
                "name": p.stem,
                "in": str(p.relative_to(ROOT)),
                "out": str(p.with_suffix(".out").relative_to(ROOT)) if p.with_suffix(".out").exists() else None,
            }
            for p in ins
        ]
        if as_json:
            _emit_json(
                {
                    "samples": items,
                    "has_statement": (SAMPLES_DIR / "statement.md").exists(),
                    "has_meta": (SAMPLES_DIR / "meta.json").exists(),
                }
            )
            return 0
        if not ins:
            print("No samples in .cp_samples/.")
            return 0
        for item in items:
            print(f"  {item['name']} | {item['in']} | {item['out'] or '(no .out)'}")
        return 0

    # args.action == "add"
    if args.reset and SAMPLES_DIR.exists():
        shutil.rmtree(SAMPLES_DIR)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    existing = _sample_files_sorted()
    next_idx = (
        max(int(p.stem.split("_")[1]) for p in existing if p.stem.split("_")[1].isdigit()) + 1
        if existing
        else 1
    )

    if args.clipboard:
        inp_text = _read_clipboard()
    elif args.in_file:
        inp_text = Path(args.in_file).expanduser().read_text(encoding="utf-8")
    else:
        inp_text = _read_interactive_block("INPUT")

    if args.out_file:
        out_text = Path(args.out_file).expanduser().read_text(encoding="utf-8")
    elif args.clipboard or args.in_file:
        out_text = ""
    else:
        out_text = _read_interactive_block("EXPECTED OUTPUT (leave empty to skip)")

    in_path = SAMPLES_DIR / f"sample_{next_idx}.in"
    in_path.write_text(inp_text.lstrip("\n"), encoding="utf-8")
    out_path = SAMPLES_DIR / f"sample_{next_idx}.out"
    if out_text.strip():
        out_path.write_text(out_text.lstrip("\n"), encoding="utf-8")
    if next_idx == 1 or args.reset:
        (ROOT / "input.txt").write_text(inp_text.lstrip("\n"), encoding="utf-8")

    if as_json:
        _emit_json(
            {
                "ok": True,
                "sample": f"sample_{next_idx}",
                "in_path": str(in_path.relative_to(ROOT)),
                "out_path": str(out_path.relative_to(ROOT)) if out_text.strip() else None,
            }
        )
    else:
        print(f"Saved {in_path.relative_to(ROOT)}" + (f" & {out_path.relative_to(ROOT)}" if out_text.strip() else ""))
    return 0


def _normalize_output(text: str) -> list[str]:
    """Strip trailing spaces per line and trailing empty lines for judge comparison."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").splitlines()]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def _compile_cpp(src: Path, bin_path: Path, debug: bool = False, quiet: bool = False) -> subprocess.CompletedProcess:
    """Compile a C++ source file with configured compiler and standard."""
    cxx = str(_get_setting("cxx") or "g++")
    std = str(_get_setting("cxx_std") or "c++20")
    cmd = [cxx, f"-std={std}"]
    if debug:
        cmd += ["-g", "-fsanitize=address,undefined", "-D_GLIBCXX_DEBUG", "-fno-omit-frame-pointer"]
    else:
        cmd += ["-O2"]
    cmd += ["-Wno-unused-result", str(src), "-o", str(bin_path)]
    bin_path.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(cmd, cwd=ROOT, capture_output=quiet, text=True)


def _cmd_test(args: argparse.Namespace) -> int:
    """Compile C++ file and run against every sample in .cp_samples/."""
    src_arg = args.source or str(_get_setting("source_file") or "cf.cpp")
    timeout = args.timeout if args.timeout is not None else float(_get_setting("timeout") or 4.0)
    as_json = getattr(args, "json", False)

    src = (ROOT / src_arg).resolve()
    if not src.exists():
        raise RuntimeError(f"Source file not found: {src}")

    sample_ins = _sample_files_sorted()
    if not sample_ins:
        msg = "No samples in .cp_samples/. Run `python3 cp.py fetch <target>` or `python3 cp.py sample add` first."
        if as_json:
            _emit_json({"ok": False, "error": msg, "results": []})
        else:
            print(msg)
        return 1

    bin_path = src.with_suffix("")
    if not as_json:
        print(f"Compiling {src.name}...")
    comp = _compile_cpp(src, bin_path, debug=args.debug, quiet=as_json)
    if comp.returncode != 0:
        if as_json:
            _emit_json(
                {
                    "ok": False,
                    "compile_error": True,
                    "returncode": comp.returncode,
                    "stderr": comp.stderr,
                    "results": [],
                }
            )
        return comp.returncode

    passed = 0
    results: list[dict] = []
    for sin in sample_ins:
        sout = sin.with_suffix(".out")
        expected_raw = sout.read_text(encoding="utf-8") if sout.exists() else ""
        t0 = time.monotonic()
        try:
            with sin.open("r", encoding="utf-8") as fh:
                proc = subprocess.run(
                    [str(bin_path)],
                    stdin=fh,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=ROOT,
                )
            elapsed_ms = round((time.monotonic() - t0) * 1000, 1)
        except subprocess.TimeoutExpired:
            results.append({"sample": sin.stem, "status": "TLE", "timeout_s": timeout})
            if not as_json:
                print(f"[{sin.stem}] TLE (> {timeout}s)")
            continue

        if proc.returncode != 0:
            results.append(
                {
                    "sample": sin.stem,
                    "status": "RE",
                    "returncode": proc.returncode,
                    "elapsed_ms": elapsed_ms,
                    "stderr": proc.stderr.rstrip(),
                }
            )
            if not as_json:
                print(f"[{sin.stem}] RE (exit {proc.returncode}) in {elapsed_ms:.1f}ms")
                if proc.stderr:
                    print(proc.stderr.rstrip())
            continue

        got = _normalize_output(proc.stdout)
        exp = _normalize_output(expected_raw)
        if not sout.exists():
            results.append({"sample": sin.stem, "status": "RAN", "elapsed_ms": elapsed_ms, "got": got})
            if not as_json:
                print(f"[{sin.stem}] RAN ({elapsed_ms:.1f}ms, no .out file):\n{proc.stdout.rstrip()}")
            passed += 1
        elif got == exp:
            results.append({"sample": sin.stem, "status": "PASS", "elapsed_ms": elapsed_ms})
            if not as_json:
                print(f"[{sin.stem}] PASS ({elapsed_ms:.1f}ms)")
            passed += 1
        else:
            results.append(
                {
                    "sample": sin.stem,
                    "status": "FAIL",
                    "elapsed_ms": elapsed_ms,
                    "expected": exp,
                    "got": got,
                }
            )
            if not as_json:
                print(f"[{sin.stem}] FAIL ({elapsed_ms:.1f}ms)")
                print("  Expected:")
                for line in exp:
                    print(f"    {line}")
                print("  Got:")
                for line in got:
                    print(f"    {line}")

    if as_json:
        _emit_json(
            {
                "ok": passed == len(sample_ins),
                "source": src.name,
                "passed": passed,
                "total": len(sample_ins),
                "results": results,
            }
        )
    else:
        print(f"\nSummary: {passed}/{len(sample_ins)} passed.")
    return 0 if passed == len(sample_ins) else 1


def _prepare_stress_runner(spec: str, label: str, debug: bool = False, quiet: bool = False) -> list[str]:
    """Resolve or compile a stress-test executable (.py, .cpp, or binary)."""
    path = Path(spec).expanduser()
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    if not path.exists():
        raise RuntimeError(f"Stress {label} file not found: {path}")

    if path.suffix == ".py":
        return [sys.executable, str(path)]
    if path.suffix in {".cpp", ".cc", ".cxx"}:
        bin_dir = CACHE_DIR / "bin"
        bin_path = bin_dir / f"{path.stem}_{label}"
        comp = _compile_cpp(path, bin_path, debug=debug, quiet=quiet)
        if comp.returncode != 0:
            detail = comp.stderr.strip() if comp.stderr else f"exit code {comp.returncode}"
            raise RuntimeError(f"Failed compiling {label} ({path.name}): {detail}")
        return [str(bin_path)]
    return [str(path)]


def _cmd_stress(args: argparse.Namespace) -> int:
    """Run differential stress testing (gen + brute vs solution) to isolate counterexamples."""
    src_arg = args.source or str(_get_setting("source_file") or "cf.cpp")
    timeout = args.timeout if args.timeout is not None else float(_get_setting("timeout") or 2.0)
    as_json = getattr(args, "json", False)

    if not as_json:
        print(f"Preparing stress binaries for {src_arg}...")
    sol_cmd = _prepare_stress_runner(src_arg, "sol", debug=args.debug, quiet=as_json)
    gen_cmd = _prepare_stress_runner(args.gen, "gen", debug=False, quiet=as_json)
    brute_cmd = _prepare_stress_runner(args.brute, "brute", debug=False, quiet=as_json)
    chk_cmd = _prepare_stress_runner(args.checker, "chk", debug=False, quiet=as_json) if args.checker else None

    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    for it in range(1, args.iters + 1):
        gproc = subprocess.run(gen_cmd + [str(it)], capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        if gproc.returncode != 0:
            raise RuntimeError(f"Generator failed on iter {it}: {gproc.stderr.strip()}")
        inp = gproc.stdout

        try:
            bproc = subprocess.run(brute_cmd, input=inp, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"Brute force timed out on iter {it}") from exc
        if bproc.returncode != 0:
            raise RuntimeError(f"Brute force exited {bproc.returncode} on iter {it}: {bproc.stderr.strip()}")

        fail_reason = ""
        stderr_txt = ""
        got_txt = ""
        try:
            sproc = subprocess.run(sol_cmd, input=inp, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
            got_txt = sproc.stdout
            stderr_txt = sproc.stderr.rstrip()
            if sproc.returncode != 0:
                fail_reason = f"RE (exit {sproc.returncode})"
            elif chk_cmd is not None:
                f_in = SAMPLES_DIR / "stress_fail.in"
                f_exp = SAMPLES_DIR / "stress_fail.exp"
                f_got = SAMPLES_DIR / "stress_fail.got"
                f_in.write_text(inp, encoding="utf-8")
                f_exp.write_text(bproc.stdout, encoding="utf-8")
                f_got.write_text(got_txt, encoding="utf-8")
                cproc = subprocess.run(
                    chk_cmd + [str(f_in), str(f_got), str(f_exp)],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=ROOT,
                )
                if cproc.returncode != 0:
                    fail_reason = f"WA (checker: {cproc.stderr.strip() or cproc.stdout.strip() or 'rejected'})"
            elif _normalize_output(got_txt) != _normalize_output(bproc.stdout):
                fail_reason = "WA"
        except subprocess.TimeoutExpired:
            fail_reason = f"TLE (> {timeout}s)"

        if fail_reason:
            (SAMPLES_DIR / "stress_fail.in").write_text(inp, encoding="utf-8")
            (SAMPLES_DIR / "stress_fail.exp").write_text(bproc.stdout, encoding="utf-8")
            (SAMPLES_DIR / "stress_fail.got").write_text(got_txt, encoding="utf-8")
            (ROOT / "input.txt").write_text(inp, encoding="utf-8")
            if as_json:
                _emit_json(
                    {
                        "ok": False,
                        "iteration": it,
                        "iters_total": args.iters,
                        "reason": fail_reason,
                        "stderr": stderr_txt,
                        "input": inp,
                        "expected": bproc.stdout,
                        "got": got_txt,
                        "saved_in": str((SAMPLES_DIR / "stress_fail.in").relative_to(ROOT)),
                    }
                )
            else:
                print(f"\nCounterexample found on iteration {it}/{args.iters}: {fail_reason}")
                print("Saved failing input -> .cp_samples/stress_fail.in & input.txt")
                print("--- Input ---")
                print(inp.rstrip())
                print("--- Expected ---")
                print(bproc.stdout.rstrip())
                print("--- Got ---")
                print(got_txt.rstrip())
                if stderr_txt:
                    print("--- Stderr ---")
                    print(stderr_txt)
            return 1

    if as_json:
        _emit_json({"ok": True, "passed": args.iters, "iters_total": args.iters})
    else:
        print(f"Stress passed: {args.iters}/{args.iters} iterations.")
    return 0


def _append_history(entry: dict) -> None:
    """Append a problem-solve log record to history.jsonl."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with HISTORY_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def _load_history() -> list[dict]:
    """Load training history records from history.jsonl."""
    if not HISTORY_PATH.exists():
        return []
    items: list[dict] = []
    for line in HISTORY_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            items.append(json.loads(line))
    return items


def _cmd_reset(args: argparse.Namespace) -> int:
    """Optionally save solution into solved/ + log history, then reset from template."""
    cf_path = ROOT / str(_get_setting("source_file") or "cf.cpp")
    tpl_path = ROOT / str(_get_setting("template_file") or "Template.cpp")
    as_json = getattr(args, "json", False)
    if not tpl_path.exists():
        raise RuntimeError(f"Template file not found in workspace: {tpl_path.name}")

    saved_rel = None
    logged_entry = None
    if args.save:
        if not cf_path.exists():
            raise RuntimeError(f"{cf_path.name} not found to save.")
        SOLVED_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", args.save.strip())
        if not safe_name.endswith(".cpp"):
            safe_name += ".cpp"
        dest = SOLVED_DIR / safe_name
        shutil.copyfile(cf_path, dest)
        saved_rel = str(dest.relative_to(ROOT))

        meta: dict = {}
        meta_path = SAMPLES_DIR / "meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))

        mistakes = [m.strip().lower() for m in (args.mistakes or "").split(",") if m.strip()]
        logged_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "name": args.save.strip(),
            "file": saved_rel,
            "problem": args.problem or meta.get("id") or args.save.strip(),
            "platform": meta.get("platform", ""),
            "url": meta.get("url", ""),
            "outcome": args.outcome,
            "mistakes": mistakes,
            "notes": args.notes or "",
        }
        _append_history(logged_entry)
        if not as_json:
            print(f"Saved {cf_path.name} -> {saved_rel} (outcome: {args.outcome})")

    shutil.copyfile(tpl_path, cf_path)
    if not as_json:
        print(f"Reset {cf_path.name} from {tpl_path.name}")

    if args.clear_samples and SAMPLES_DIR.exists():
        shutil.rmtree(SAMPLES_DIR)
        if not as_json:
            print("Cleared .cp_samples/")

    if as_json:
        _emit_json({"ok": True, "saved": saved_rel, "logged": logged_entry, "reset_from": tpl_path.name})
    return 0


def _cmd_review(args: argparse.Namespace) -> int:
    """Show spaced-repetition due items and mistake-tag stats from training history."""
    records = _load_history()
    as_json = getattr(args, "json", False)
    if not records:
        if as_json:
            _emit_json({"total": 0, "due": [], "mistakes": {}, "outcomes": {}})
        else:
            print("No training history yet. Log problems with `python3 cp.py reset --save <name> --outcome ...`.")
        return 0

    now = datetime.now(timezone.utc)
    intervals = {"upsolved": 1, "hinted": 3, "ac": args.days}
    outcome_counts: dict[str, int] = {}
    mistake_counts: dict[str, int] = {}
    due: list[dict] = []

    want_outcome = args.outcome.lower() if args.outcome else ""
    want_tag = args.tag.lower().strip() if args.tag else ""

    for rec in records:
        out = str(rec.get("outcome", "ac")).lower()
        outcome_counts[out] = outcome_counts.get(out, 0) + 1
        for m in rec.get("mistakes", []):
            mistake_counts[m] = mistake_counts.get(m, 0) + 1

        if want_outcome and out != want_outcome:
            continue
        if want_tag and want_tag not in rec.get("mistakes", []):
            continue

        ts_str = rec.get("timestamp", "")
        try:
            dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            age_days = max(0, (now - dt).days)
        except ValueError:
            age_days = 0

        threshold = intervals.get(out, args.days)
        is_due = age_days >= threshold
        if args.all or is_due:
            due.append({**rec, "age_days": age_days, "due": is_due})

    if as_json:
        _emit_json(
            {
                "total": len(records),
                "outcomes": outcome_counts,
                "mistakes": dict(sorted(mistake_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
                "items": due,
            }
        )
        return 0

    print(f"Training Log ({len(records)} total): " + ", ".join(f"{k}={v}" for k, v in sorted(outcome_counts.items())))
    if mistake_counts:
        top_m = ", ".join(f"{k} ({v})" for k, v in sorted(mistake_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:8])
        print(f"Top mistake tags: {top_m}")

    if not due:
        print(f"No problems currently due for review (use --all to inspect all {len(records)}).")
        return 0

    label = "All matching entries" if args.all else "Due for review"
    print(f"\n{label} ({len(due)}):")
    for item in due:
        tags = f" [{', '.join(item['mistakes'])}]" if item.get("mistakes") else ""
        note = f" — {item['notes']}" if item.get("notes") else ""
        url = f" | {item['url']}" if item.get("url") else ""
        print(f"  {item['name']:<18} | {item['outcome']:<8} | {item['age_days']:2d}d ago{tags}{note}{url}")
    return 0


_HINT_LINK_RE = re.compile(r"(\[[^\]]+\]\((https?://[^)]+)\)\s*\*\()([^)*]+?)(\)\*)")


def _cmd_hints(args: argparse.Namespace) -> int:
    """Toggle technique/tag spoilers in CLI pick output and weekly plan markdown."""
    cfg = _load_config()
    plan_path = ROOT / str(_get_setting("plan_file") or "cp_weekly_plan.md")
    saved: dict[str, str] = {}
    if PLAN_HINTS_PATH.exists():
        saved = json.loads(PLAN_HINTS_PATH.read_text(encoding="utf-8"))

    if args.mode == "status":
        state = "OFF (spoilers hidden)" if cfg.get("no_spoilers") else "ON (spoilers shown)"
        print(f"Hints: {state} | {len(saved)} checklist hints archived")
        return 0

    if not plan_path.exists():
        raise RuntimeError(f"Plan file not found: {plan_path}")
    text = plan_path.read_text(encoding="utf-8")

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
        plan_path.write_text("".join(out_lines), encoding="utf-8")
        print(f"Spoilers OFF: hid {changed} hint(s) in {plan_path.name} and disabled [tags] in `pick`.")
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

    plan_path.write_text("".join(out_lines), encoding="utf-8")
    print(f"Spoilers ON: restored {restored} hint(s) in {plan_path.name} and enabled [tags] in `pick`.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="cp.py",
        description="CP training & workflow CLI (AtCoder, CF, CSES, LC, CP-Algorithms, USACO Guide).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cfg = sub.add_parser("config", help="Show or update CLI preferences in .cp_cache/config.json.")
    p_cfg.add_argument("action", choices=["show", "set", "unset"], help="Config action.")
    p_cfg.add_argument("key", nargs="?", default="", help="Setting name for set/unset.")
    p_cfg.add_argument("value", nargs="?", default=None, help="New value for set.")
    p_cfg.add_argument("--json", action="store_true", help="Output JSON.")

    p_pick = sub.add_parser("pick", help="Find non-ad-hoc problems by difficulty, category, or tags.")
    p_pick.add_argument(
        "--source",
        choices=["atcoder", "cf-edu", "cf", "cses", "lc", "cpalgo", "usaco"],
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
        help="LC/USACO difficulty filter (e.g. easy,medium,hard or 'very easy,normal,starred'; default: all).",
    )
    p_pick.add_argument("--include-paid", action="store_true", help="Include LeetCode Premium problems.")
    p_pick.add_argument(
        "--tags",
        default="",
        help="CF/LC tags, USACO tags/platforms, or cpalgo platforms ('list' for breakdown).",
    )
    p_pick.add_argument("--all-tags", action="store_true", help="Require ALL listed tags instead of ANY.")
    p_pick.add_argument(
        "--exclude-tags",
        default="",
        help="Tags or platforms to exclude (e.g. 'constructive algorithms,games').",
    )
    p_pick.add_argument(
        "--category",
        default="",
        help="CSES/cpalgo/USACO category, division, or topic substring(s), or 'list' for stats.",
    )
    p_pick.add_argument(
        "--status",
        choices=["unsolved", "attempted", "solved", "all"],
        default="unsolved",
        help="Solved status filter (default: unsolved).",
    )
    p_pick.add_argument(
        "--sort",
        choices=["order", "solves", "hardest"],
        default="order",
        help="CSES/LC sort mode: order, solves (highest AC/rate), or hardest (lowest AC rate).",
    )
    p_pick.add_argument("--user", default="", help="AtCoder/CF handle (overrides configured default).")
    p_pick.add_argument("--limit", type=int, default=12, help="Number of results to print (default: 12).")
    p_pick.add_argument("--random", action="store_true", help="Shuffle matches instead of sorting.")
    p_pick.add_argument("--refresh", action="store_true", help="Force refresh cached API/guide data.")
    p_pick.add_argument(
        "--no-spoilers",
        "--hide-tags",
        dest="no_spoilers",
        action="store_true",
        help="Hide [tags] and categories/modules in output.",
    )
    p_pick.add_argument(
        "--spoilers",
        action="store_true",
        help="Show [tags] even when `hints off` is active.",
    )
    p_pick.add_argument("--json", action="store_true", help="Output JSON.")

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

    p_fetch = sub.add_parser("fetch", help="Fetch sample inputs/outputs and spoiler-free statement into .cp_samples/.")
    p_fetch.add_argument("target", help="AtCoder ID (abc350_d), CSES ID (1643), CF ID (1795C), or full URL.")
    p_fetch.add_argument("--json", action="store_true", help="Output JSON.")

    p_sample = sub.add_parser("sample", help="Manually add, list, or clear local samples in .cp_samples/.")
    p_sample.add_argument("action", choices=["add", "list", "clear"], help="Sample action.")
    p_sample.add_argument("--in", dest="in_file", default="", help="Path to input file for `add`.")
    p_sample.add_argument("--out", dest="out_file", default="", help="Path to expected output file for `add`.")
    p_sample.add_argument("--clipboard", action="store_true", help="Read input from system clipboard for `add`.")
    p_sample.add_argument("--reset", action="store_true", help="Clear existing samples before adding sample_1.")
    p_sample.add_argument("--json", action="store_true", help="Output JSON.")

    p_test = sub.add_parser("test", help="Compile and run solution against .cp_samples/.")
    p_test.add_argument("source", nargs="?", default=None, help="C++ file to test (default: configured source_file).")
    p_test.add_argument("--debug", action="store_true", help="Compile with ASan + UBSan + _GLIBCXX_DEBUG.")
    p_test.add_argument("--timeout", type=float, default=None, help="Per-sample timeout in seconds (default: configured).")
    p_test.add_argument("--json", action="store_true", help="Output JSON.")

    p_stress = sub.add_parser("stress", help="Differential stress tester (gen + brute vs solution).")
    p_stress.add_argument("source", nargs="?", default=None, help="C++ file to stress-test (default: configured source_file).")
    p_stress.add_argument("--gen", required=True, help="Generator (.py or .cpp); invoked with iteration index.")
    p_stress.add_argument("--brute", required=True, help="Reference brute-force (.py or .cpp).")
    p_stress.add_argument("--checker", default="", help="Optional custom checker (.py or .cpp) taking <in> <got> <exp>.")
    p_stress.add_argument("--iters", type=int, default=200, help="Max iterations (default: 200).")
    p_stress.add_argument("--timeout", type=float, default=None, help="Per-run timeout in seconds.")
    p_stress.add_argument("--debug", action="store_true", help="Compile target solution with ASan + UBSan.")
    p_stress.add_argument("--json", action="store_true", help="Output JSON.")

    p_reset = sub.add_parser("reset", help="Archive solution + log training history, then reset from template.")
    p_reset.add_argument("--save", default="", help="Save current solution into solved/<name>.cpp before resetting.")
    p_reset.add_argument("--problem", default="", help="Problem ID/URL (auto-detected from .cp_samples/meta.json if omitted).")
    p_reset.add_argument("--outcome", choices=["ac", "hinted", "upsolved"], default="ac", help="Solve outcome (default: ac).")
    p_reset.add_argument("--mistakes", default="", help="Comma-separated mistake/topic tags (e.g. overflow,dp-state).")
    p_reset.add_argument("--notes", default="", help="Short takeaway note for spaced repetition.")
    p_reset.add_argument("--clear-samples", action="store_true", help="Also clear .cp_samples/.")
    p_reset.add_argument("--json", action="store_true", help="Output JSON.")

    p_review = sub.add_parser("review", help="View spaced-repetition due items and mistake stats.")
    p_review.add_argument("--days", type=int, default=7, help="Days before AC problems become due for review (default: 7).")
    p_review.add_argument("--outcome", choices=["ac", "hinted", "upsolved"], default=None, help="Filter by outcome.")
    p_review.add_argument("--tag", default="", help="Filter by mistake/topic tag.")
    p_review.add_argument("--all", action="store_true", help="Show all logged entries regardless of due date.")
    p_review.add_argument("--json", action="store_true", help="Output JSON.")

    p_hints = sub.add_parser("hints", help="Toggle technique spoilers in `pick` output and weekly plan.")
    p_hints.add_argument("mode", choices=["on", "off", "status"], help="Turn spoilers on, off, or check status.")

    p_cpalgo_doc = sub.add_parser(
        "cpalgo-doc",
        help="Generate/refresh cp_algorithms.md reference and practice problems page.",
    )
    p_cpalgo_doc.add_argument("--output", default="cp_algorithms.md", help="Output markdown path (default: cp_algorithms.md).")
    p_cpalgo_doc.add_argument("--refresh", action="store_true", help="Force refresh cached cp-algorithms data.")

    p_usaco_doc = sub.add_parser(
        "usaco-doc",
        help="Generate/refresh usaco_guide.md curriculum and practice checklist.",
    )
    p_usaco_doc.add_argument("--output", default="usaco_guide.md", help="Output markdown path (default: usaco_guide.md).")
    p_usaco_doc.add_argument("--refresh", action="store_true", help="Force refresh cached USACO Guide data.")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.cmd == "config":
            return _cmd_config(args)
        if args.cmd == "pick":
            if args.source == "atcoder":
                return _cmd_pick_atcoder(args)
            if args.source == "cses":
                return _cmd_pick_cses(args)
            if args.source == "lc":
                return _cmd_pick_lc(args)
            if args.source == "cpalgo":
                return _cmd_pick_cpalgo(args)
            if args.source == "usaco":
                return _cmd_pick_usaco(args)
            return _cmd_pick_cf(args, edu_only=(args.source == "cf-edu"))
        if args.cmd == "import-cses":
            return _cmd_import_cses(args)
        if args.cmd == "import-lc":
            return _cmd_import_lc(args)
        if args.cmd == "lc-snippet":
            return _cmd_lc_snippet(args)
        if args.cmd == "fetch":
            return _cmd_fetch(args)
        if args.cmd == "sample":
            return _cmd_sample(args)
        if args.cmd == "test":
            return _cmd_test(args)
        if args.cmd == "stress":
            return _cmd_stress(args)
        if args.cmd == "reset":
            return _cmd_reset(args)
        if args.cmd == "review":
            return _cmd_review(args)
        if args.cmd == "hints":
            return _cmd_hints(args)
        if args.cmd == "cpalgo-doc":
            return _cmd_cpalgo_doc(args)
        if args.cmd == "usaco-doc":
            return _cmd_usaco_doc(args)
    except RuntimeError as exc:
        if getattr(args, "json", False):
            _emit_json({"ok": False, "error": str(exc)})
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
