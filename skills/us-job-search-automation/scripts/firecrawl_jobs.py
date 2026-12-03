#!/usr/bin/env python3
"""Optional Firecrawl extras (4.0), for employers' own career sites only. See references/firecrawl.md.

  firecrawl_jobs.py urls OPS.json ... [--profile PROFILE] [--max N]
      prints {"urls": [...], "max_credits": N}: the postings worth a "still open?" check, best score first.
  firecrawl_jobs.py mark RESULT.json OPS.json ...
      edits the ops files in place: a row whose posting came back "closed" becomes Skipped. Every other answer
      (open, unverified, not_found, error) leaves the row as it was.
  firecrawl_jobs.py shortlist --profile PROFILE [--hours N] [--seen seen.txt] BOARD.json ...
      prints {"urls": [...], "max_credits": N}: the board postings worth reading in full (a company search
      returns no descriptions).
  firecrawl_jobs.py convert --profile PROFILE --out postings.json [--hours N] RESULT.json ...
      postings read by URL -> postings for vet.py. A row with no description is left out.

RESULT.json is what the jobs_search tool returned. LinkedIn, Indeed and Dice are never sent to Firecrawl: those
portals are searched through Apify or the browser, and a block there must not be answered by another route.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jobkit_core import load_profile  # noqa: E402
from tracker import doc_id  # noqa: E402

PORTALS = re.compile(r"(^|\.)(linkedin|indeed|dice)\.[a-z.]+$")


def employer_url(url: str) -> bool:
    u = urlparse(url or "")
    host = (u.hostname or "").lower()
    return u.scheme in ("http", "https") and bool(host) and not PORTALS.search(host)


def settings(profile_path: str | None) -> dict:
    base = {"enabled": "auto", "max_credits": 60, "max_checks": 10, "max_boards": 5}
    if profile_path:
        base.update(load_profile(profile_path).get("search", {}).get("firecrawl", {}))
    return base


def cmd_urls(a):
    s = settings(a.profile)
    cap = min(a.max if a.max is not None else s["max_checks"], 10)   # jobs_search takes at most 10 urls
    rows = [op["data"] for f in a.ops for op in json.loads(Path(f).read_text())]
    rows = [r for r in rows if r.get("status") in ("New", "Review") and r.get("reviewReason") != "contact"]
    rows.sort(key=lambda r: r.get("score") or 0, reverse=True)
    urls = []
    for r in rows:
        url = r.get("applyUrl") or r.get("link") or ""
        if employer_url(url) and url not in urls:
            urls.append(url)
    urls = [] if s["enabled"] is False else urls[:cap]
    print(json.dumps({"urls": urls, "max_credits": s["max_credits"]}))


def cmd_mark(a):
    results = json.loads(Path(a.result).read_text()).get("results", [])
    closed = {r.get("url"): r for r in results if r.get("status") == "closed"}
    n = 0
    for f in a.ops:
        ops = json.loads(Path(f).read_text())
        for op in ops:
            d = op["data"]
            hit = closed.get(d.get("applyUrl")) or closed.get(d.get("link"))
            if not hit or d.get("status") not in ("New", "Review"):
                continue
            why = f"closed on the employer's board (checked {str(hit.get('checked_at', ''))[:10]})"
            d.update(status="Skipped", category="Stale / duplicate", reviewReason="",
                     notes="; ".join(x for x in (why, d.get("notes", "")) if x)[:400])
            n += 1
        Path(f).write_text(json.dumps(ops, ensure_ascii=False, separators=(",", ":")))
    unknown = sum(r.get("status") not in ("open", "closed") for r in results)
    print(f"checked {len(results)}: {n} closed and skipped, {unknown} could not be confirmed (left as they were)")


def hours_ago(value, now):
    try:
        d = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if len(str(value)) == 10:                                  # a date alone counts from the end of that day
        d += dt.timedelta(hours=23, minutes=59)
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return max(0, round((now - d).total_seconds() / 3600))


def matching(files, prof, hours):
    """Open employer-board rows whose title and age fit the profile. Returns (rows read, [(row, age)])."""
    inc = [t.lower() for t in prof.get("title_include", [])]
    ex = prof.get("title_exclude", [])
    exc = [t.lower() for t in (ex.get("role", []) if isinstance(ex, dict) else ex)]
    hours = hours or prof.get("window_hours", 48)
    now = dt.datetime.now(dt.timezone.utc)
    keep, read = [], 0
    for f in files:
        for r in json.loads(Path(f).read_text()).get("results", []):
            read += 1
            url, t = r.get("url") or "", (r.get("title") or "").lower()
            if r.get("status") != "open" or r.get("source_type") == "aggregator" or not employer_url(url):
                continue
            if (inc and not any(k in t for k in inc)) or any(re.search(rf"(?<![a-z0-9]){re.escape(k)}(?![a-z0-9])", t) for k in exc):
                continue
            age = hours_ago(r.get("posted_at"), now)
            if age is not None and age > hours:
                continue
            keep.append((r, age))
    return read, keep


def cmd_shortlist(a):
    prof = load_profile(a.profile)
    s = settings(a.profile)
    seen = set(Path(a.seen).read_text().split()) if a.seen and Path(a.seen).exists() else set()
    _, keep = matching(a.results, prof, a.hours)
    keep.sort(key=lambda x: x[1] if x[1] is not None else 0)
    urls = []
    for r, _age in keep:
        url = r["url"]
        if url not in seen and doc_id(url) not in seen and url not in urls:
            urls.append(url)
    urls = [] if s["enabled"] is False else urls[:min(s["max_checks"], 10)]
    print(json.dumps({"urls": urls, "max_credits": s["max_credits"]}))


def cmd_convert(a):
    prof = load_profile(a.profile)
    read, keep = matching(a.results, prof, a.hours)
    out, bare = [], 0
    for r, age in keep:
        title, url = r.get("title") or "", r["url"]
        text = " ".join(x for x in (r.get("description"), r.get("requirements")) if x)
        if not text:
            bare += 1
            continue
        name = re.sub(r"-(com|io)$", "", str(r.get("source", "")))
        vendor = {"ashbyhq": "ashby", "myworkdayjobs": "workday", "firecrawl": "employer", "": "employer"}.get(name, name)
        out.append({"id": url, "link": url, "title": title, "company": r.get("company", ""), "location": r.get("location", ""),
                    "work_type": "Remote" if r.get("remote") else "", "employment_type": r.get("employment_type", ""),
                    "pay": r.get("salary", ""), "age_hours": age if age is not None else 0, "apply_type": "company_site",
                    "apply_url": r.get("apply_url") or url, "source": f"ats-{vendor}",
                    "description": text[:6000]})
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(f"{read} rows read, {len(out)} open employer-board jobs match the titles and window -> {a.out}"
          + (f"; {bare} left out with no description (read them by URL first)" if bare else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("urls"); s.add_argument("ops", nargs="+"); s.add_argument("--profile"); s.add_argument("--max", type=int)
    s = sub.add_parser("mark"); s.add_argument("result"); s.add_argument("ops", nargs="+")
    s = sub.add_parser("shortlist"); s.add_argument("--profile", required=True); s.add_argument("--hours", type=int); s.add_argument("--seen"); s.add_argument("results", nargs="+")
    s = sub.add_parser("convert"); s.add_argument("--profile", required=True); s.add_argument("--out", required=True); s.add_argument("--hours", type=int); s.add_argument("results", nargs="+")
    a = ap.parse_args()
    {"urls": cmd_urls, "mark": cmd_mark, "shortlist": cmd_shortlist, "convert": cmd_convert}[a.cmd](a)


if __name__ == "__main__":
    main()
