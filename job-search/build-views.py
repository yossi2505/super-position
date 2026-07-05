#!/usr/bin/env python3
"""
Build human-readable views from the scout's machine log (scored-jobs.jsonl).

Always regenerates:
  - all-positions.md   every position ever found, newest+highest first
  - this-week.md       only positions found in the last 7 days (quick briefing)

Optionally appends one health entry to run-history.md when --status is passed
(so you can confirm each run covered everything and did not fail mid-step).

Usage:
  python3 build-views.py
  python3 build-views.py --status completed \
      --keywords-searched 7 --keywords-total 7 \
      --companies-searched 17 --companies-total 17 \
      --reviewed 142 --notes "clean run"
"""

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
LOG = RESULTS / "scored-jobs.jsonl"
ALL_MD = RESULTS / "all-positions.md"
WEEK_MD = RESULTS / "this-week.md"
HISTORY_MD = RESULTS / "run-history.md"

TS_FMT = "%Y-%m-%dT%H:%M:%S"


def load_jobs():
    """Read jsonl, de-duplicate by url keeping the most recently scored entry."""
    by_url = {}
    if not LOG.exists():
        return []
    for line in LOG.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            j = json.loads(line)
        except json.JSONDecodeError:
            continue
        url = j.get("url", "")
        prev = by_url.get(url)
        if prev is None or j.get("ts", "") >= prev.get("ts", ""):
            by_url[url] = j
    return list(by_url.values())


def parse_ts(j):
    try:
        return datetime.strptime(j.get("ts", ""), TS_FMT)
    except ValueError:
        return datetime.min


def sort_key(j):
    # highest score first, then most recent
    return (-int(j.get("score", 0)), j.get("ts", ""))


def table(jobs, threshold):
    rows = [
        "| ✓ | Score | Fit | Title | Company | On-list | Found | Link |",
        "|---|------:|-----|-------|---------|:------:|-------|------|",
    ]
    for j in sorted(jobs, key=sort_key):
        score = int(j.get("score", 0))
        star = "⭐" if score >= threshold else ""
        onlist = "✅" if j.get("on_list") else ""
        found = (j.get("ts", "") or "")[:10]
        title = (j.get("title", "") or "").replace("|", "\\|")
        company = (j.get("company", "") or "").replace("|", "\\|")
        rows.append(
            f"| {star} | {score} | {j.get('fit_class','')} | {title} | {company} "
            f"| {onlist} | {found} | [view]({j.get('url','')}) |"
        )
    return "\n".join(rows)


def breakdown(jobs):
    counts = {}
    for j in jobs:
        counts[j.get("fit_class", "?")] = counts.get(j.get("fit_class", "?"), 0) + 1
    order = ["INTERSECTION", "TECH-BUSINESS", "DEEP-TECH", "EXCLUDED"]
    parts = [f"{k} {counts[k]}" for k in order if k in counts]
    parts += [f"{k} {v}" for k, v in counts.items() if k not in order]
    return ", ".join(parts) if parts else "none"


def write_views(jobs, threshold):
    now = datetime.now()
    stamp = now.strftime("%Y-%m-%d %H:%M")
    shortlisted = [j for j in jobs if int(j.get("score", 0)) >= threshold]

    ALL_MD.write_text(
        f"# All positions found ({len(jobs)})\n\n"
        f"_Regenerated {stamp}. Every position the scout has ever scored, "
        f"highest score first. ⭐ = cleared threshold ({threshold}). "
        f"Full machine log: scored-jobs.jsonl._\n\n"
        f"**Breakdown:** {breakdown(jobs)}  ·  **Shortlisted:** {len(shortlisted)}\n\n"
        + table(jobs, threshold) + "\n",
        encoding="utf-8",
    )

    cutoff = now - timedelta(days=7)
    recent = [j for j in jobs if parse_ts(j) >= cutoff]
    WEEK_MD.write_text(
        f"# This week's positions ({len(recent)})\n\n"
        f"_Regenerated {stamp}. Positions found in the last 7 days, "
        f"highest score first. ⭐ = cleared threshold ({threshold}). "
        f"Your quick briefing list._\n\n"
        + (table(recent, threshold) if recent else "_No positions found in the last 7 days._")
        + "\n",
        encoding="utf-8",
    )
    return len(jobs), len(shortlisted), len(recent)


def append_history(args, totals):
    total, shortlisted, recent = totals
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    status_icon = {"completed": "✅", "partial": "⚠️", "failed": "❌"}.get(args.status, "•")
    block = [
        f"\n## {stamp}  ·  {status_icon} {args.status}",
        f"- **Role keywords reviewed:** {args.keywords_searched} of {args.keywords_total} configured",
        f"- **Companies reviewed:** {args.companies_searched} of {args.companies_total} configured",
        f"- **Positions reviewed this run:** {args.reviewed}",
        f"- **Total in catalog / shortlisted / last 7 days:** {total} / {shortlisted} / {recent}",
    ]
    if args.notes:
        block.append(f"- **Notes:** {args.notes}")
    if not HISTORY_MD.exists():
        HISTORY_MD.write_text(
            "# Run history\n\n_One entry per scout run — confirms how much was reviewed "
            "and whether the run completed. Newest at the bottom._\n", encoding="utf-8")
    with HISTORY_MD.open("a", encoding="utf-8") as f:
        f.write("\n".join(block) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--threshold", type=int, default=70)
    p.add_argument("--status", choices=["completed", "partial", "failed"])
    p.add_argument("--keywords-searched", type=int, default=0)
    p.add_argument("--keywords-total", type=int, default=0)
    p.add_argument("--companies-searched", type=int, default=0)
    p.add_argument("--companies-total", type=int, default=0)
    p.add_argument("--reviewed", type=int, default=0)
    p.add_argument("--notes", default="")
    args = p.parse_args()

    jobs = load_jobs()
    totals = write_views(jobs, args.threshold)
    if args.status:
        append_history(args, totals)

    total, shortlisted, recent = totals
    print(f"views rebuilt: {total} positions ({shortlisted} shortlisted, {recent} in last 7 days)")
    print(f"  -> {ALL_MD.name}, {WEEK_MD.name}" + (f", {HISTORY_MD.name}" if args.status else ""))


if __name__ == "__main__":
    main()
