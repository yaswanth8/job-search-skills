#!/usr/bin/env python3
"""One command to start a run and one to process what the searches returned (3.0).

  python3 jobrun.py begin --profile PROFILE --out-dir SCRATCH [plan flags] [--seen-doc meta_seen.json] [--runs-dir DIR]
      plan + run log + criteria table in one step. Writes SCRATCH/plan.json, run.json, seen.txt; prints what to
      show the user and the Apify calls to start.

  python3 jobrun.py save --profile PROFILE --out-dir SCRATCH [--finish "summary"]
      reads what is there: apify-*.json (Actor rows), browser-cards.txt + browser-jobs.txt (linkedin_batch.js) and
      posts.txt (linkedin_posts.js). Converts, vets, builds the rows (duplicates merged, run id and score stamped) and
      writes one file per row (d/<id>.json) with files.N.json lists for db_write_files, the dedupe index and the run log.

What took about 25 tool calls and their output in 2.x is two commands here. The pieces (plan.py, apify_jobs.py,
vet.py, tracker.py) still work on their own for the browser route and for anything unusual.
"""
import argparse
import contextlib
import io
import json
import re
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apify_jobs  # noqa: E402
import plan as planmod  # noqa: E402
import browser_jobs  # noqa: E402
import posts as postsmod  # noqa: E402
import tracker  # noqa: E402
from jobkit_core import job_key, load_profile, vet  # noqa: E402


def _quiet(fn, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(types.SimpleNamespace(**kw))
    return buf.getvalue()


def begin(a):
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    profile = load_profile(a.profile)
    seen_txt = out / "seen.txt"
    if a.seen_doc and Path(a.seen_doc).exists():
        _quiet(tracker.cmd_seen, doc=a.seen_doc, add=[], from_list=None, out=str(out / "meta_seen.json"), txt=str(seen_txt))
    else:
        seen_txt.write_text("")
    (out / "seen_base.json").write_text((out / "meta_seen.json").read_text() if (out / "meta_seen.json").exists() else '{"seen":[]}')   # what save starts from every time
    pa = planmod.parser().parse_args(["--profile", a.profile] + a.plan_args + ["--seen", str(seen_txt)])
    plan, left = planmod.make_plan(pa, profile)
    remote = next((s for s in plan["job_searches"] if s["portal"] == "LinkedIn" and s["bucket"].startswith(("Remote US", "US-wide"))), None)
    if not a.no_browser and remote and remote.pop("covered_by", None):   # LinkedIn's own page adds jobs the Actor's 25 rows miss and names each workplace
        left.insert(0, remote)
    (out / "plan.json").write_text(json.dumps(plan, indent=1))
    calls = plan.get("apify_calls") or []
    proper = {"linkedin": "LinkedIn", "indeed": "Indeed", "dice": "Dice"}
    portals = [proper.get(p.strip().lower(), p.strip()) for p in (pa.portals or "LinkedIn,Indeed,Dice").split(",") if p.strip()]
    extra = list(dict.fromkeys(c["portal"] for c in calls if c["portal"] not in portals))   # Google Jobs is a call, not a plan portal
    mode = "save" if pa.mode == "save" else "apply"
    run = tracker.new_run(mode, pa.hours or profile.get("window_hours", 48), pa.post_hours if pa.post_hours is not None else 12, portals + extra, a.saryom, 1,
                          apify=list(dict.fromkeys(c["portal"] for c in calls)), browser=not a.no_browser)
    if a.runs_dir and Path(a.runs_dir).exists():
        rd = Path(a.runs_dir)   # a folder of run docs, or the file a `db_list runs` with as_file saved (one JSON object a line)
        used = {x.stem for x in rd.glob("*.json")} if rd.is_dir() else {json.loads(l).get("id") for l in rd.read_text(encoding="utf-8").splitlines() if l.strip().startswith("{")}
        n = 1
        while f"{tracker.today()}-{n}" in used:
            n += 1
        run["id"] = f"{tracker.today()}-{n}"
    (out / "run.json").write_text(json.dumps(run, indent=1))
    print(tracker.criteria_table(profile, run))
    print("\n" + tracker.progress_block(run))
    if calls:
        print(f"\nApify: {len(calls)} calls, about ${plan['apify_est_cost_usd']:.3f} (budget ${plan['apify_budget_usd']:.2f}). Start them with call-actor (waitSecs 0, at most 5 at once), wait for SUCCEEDED with get-actor-run, then get-dataset-items (its fields and limit, _save_result_to_file true) and copy each saved file to {out}/apify-<name>.json.")
        print(json.dumps([{k: c[k] for k in ("name", "actor", "input", "fields", "limit")} | {"callOptions": c["call_options"]} for c in calls], separators=(",", ":")))
    if plan.get("apify_note"):
        print("Note: " + plan["apify_note"])
    if left or plan["post_searches"]:
        print(f"\nBrowser: {len(left)} job searches, {len(plan['post_searches'])} post searches:")
        print("\n".join(f"{s['portal']} · {s.get('bucket') or s['query']}: {s['url']}" for s in left + plan["post_searches"]))
    if a.seen_doc and Path(a.seen_doc).exists():
        try:
            (out / "seen_version.txt").write_text(str(json.JSONDecoder().raw_decode(Path(a.seen_doc).read_text(encoding="utf-8").lstrip())[0].get("version") or ""))
        except ValueError:
            pass
    print(f"\nRun doc {run['id']}: write {out}/run.json to runs/{run['id']} (new doc).")


def _doc_files(out: Path, docs: list) -> list:
    """One small JSON file per row, plus lists of at most 50 of them in the shape db_write_files takes, so no row is typed into a call."""
    d = (out / "d").resolve()
    d.mkdir(exist_ok=True)
    for old in [*d.glob("*.json"), *out.glob("files.*.json"), *out.glob("ops.*.json")]:
        old.unlink()
    lists = []
    for n, i in enumerate(range(0, len(docs), 50), 1):
        ent = []
        for doc in docs[i:i + 50]:
            f = d / f"{doc['id']}.json"
            f.write_text(json.dumps(tracker.compact(doc), ensure_ascii=False))
            ent.append({"op": "set", "path": "jobs/" + doc["id"], "file_path": str(f)})
        lists.append(str(out / f"files.{n}.json"))
        Path(lists[-1]).write_text(json.dumps(ent, separators=(",", ":")))
    return lists


def save(a):
    out = Path(a.out_dir)
    profile = load_profile(a.profile)
    run = json.loads((out / "run.json").read_text())
    files = sorted(out.glob("apify-*.json"))
    cards, jobs, feed = out / "browser-cards.txt", out / "browser-jobs.txt", out / "posts.txt"
    if not (files or jobs.exists() or feed.exists()):
        sys.exit(f"jobrun save: nothing to save in {out} (apify-*.json, browser-jobs.txt or posts.txt)")
    items, per = [], {}
    for f in files:
        rows = apify_jobs.load_items(f)
        per[f.stem[6:]] = len(rows)
        items += rows
    postings, summ = apify_jobs.convert_items(items)
    have = {p["id"] for p in postings} | {job_key(p["company"], p["title"]) for p in postings}
    known = browser_jobs.parse_cards(browser_jobs.read_out(cards)) if cards.exists() else {}
    for p in postings:   # LinkedIn's own card names the workplace; the Actor's row often does not
        if p["source"] == "LinkedIn" and not p.get("work_type"):
            loc = next((c["location"] for (t, co), c in known.items() if t == browser_jobs.norm(p["title"]).replace("|", "/")[:90] and p["company"].startswith(co[:28])), "")
            p["work_type"] = next((w for w in ("Remote", "Hybrid", "On-site") if f"({w})" in loc), None)
    browser = browser_jobs.parse_jobs(browser_jobs.read_out(jobs), known) if jobs.exists() else []
    postings += [p for p in browser if p["id"] not in have and job_key(p["company"], p["title"]) not in have]
    seen_path, base = out / "seen.txt", out / "seen_base.json"
    if base.exists():   # a second save (after a correction) starts from the same list, so it sees its own rows as new
        seen_path.write_text("\n".join(json.loads(base.read_text())["seen"]) + "\n")
    seen = {l.strip() for l in seen_path.read_text().splitlines() if l.strip()} if seen_path.exists() else set()
    profile["window_hours"] = run["hours"]
    decisions = [vet(p, profile, "full", seen) for p in postings]
    if feed.exists():
        fp, fd = postsmod.process(postsmod.read_posts(feed.read_text(encoding="utf-8")), profile, seen, run.get("postHours"))
        postings, decisions = postings + fp, decisions + fd
        tracker.run_step(run, "posts", "done", f"{len(fp)} read, {sum(d['action'] == 'contact' for d in fd)} to contact", None, "browser")
    (out / "postings.json").write_text(json.dumps(postings))
    (out / "decisions.json").write_text(json.dumps(decisions))
    over = json.loads((out / "overrides.json").read_text()) if (out / "overrides.json").exists() else {}
    for d in decisions:   # Claude's own calls after reading the text: {"<id or link>": ["skip", "<category>", "<why>"] or ["review", "<why>"]}
        o = over.get(d["id"]) or over.get(tracker.doc_id(d["id"]))
        if o:
            d.update(action=o[0], category=o[1] if o[0] == "skip" else None)
            d["reasons"] = [("read by Claude: " if o[0] == "skip" else "overrode vet.py: ") + o[-1]] + d["reasons"]
    (out / "decisions.json").write_text(json.dumps(decisions))
    save_mode = run["mode"] == "save"
    _quiet(tracker.cmd_new, decisions=str(out / "decisions.json"), postings=str(out / "postings.json"), out=str(out / "new.json"), save=save_mode, run_id=run["id"])
    docs = json.loads((out / "new.json").read_text())
    fresh = [d for d in docs if d["id"] not in seen and d["link"] not in seen]
    # A repeat of a job the tracker already has is remembered in meta/seen, not written as another row.
    again = [d for d in fresh if d["status"] == "Skipped" and re.search(r"already in the tracker", d.get("notes", "")[:90])]
    fresh = [d for d in fresh if d not in again]
    check = io.StringIO()
    with contextlib.redirect_stdout(check):
        try:
            tracker.cmd_check(types.SimpleNamespace(docs=str(out / "new.json")))
        except SystemExit as e:
            bad = e.code
    errs = json.loads(check.getvalue()).get("errors", []) if check.getvalue() else []
    write = _doc_files(out, fresh)
    _quiet(tracker.cmd_ops, docs=str(out / "new.json"), out=str(out / "ops"), seen=str(seen_path))
    _quiet(tracker.cmd_seen, doc=str(base if base.exists() else out / "meta_seen.json"), add=[str(out / "new.json")], from_list=None,
           out=str(out / "meta_seen.json"), txt=str(seen_path))
    by = {}
    for d in fresh:
        b = by.setdefault(d["source"] if d["source"] in ("LinkedIn", "Indeed", "Dice", "Google Jobs") else "Other", [0, 0])
        b[0] += 1
        b[1] += d["status"] == "Review" or d["status"] == "New"
    for step in run["steps"]:
        if not step.get("portal"):
            continue
        k = step["key"].split()[0]
        got = [v for name, v in per.items() if name == k or name.startswith(k + "-")]
        inb = len(browser) if k == "linkedin" else 0
        if got or inb:
            tracker.run_step(run, step["key"], "done", " + ".join(([f"{sum(got)} read"] if got else []) + ([f"{inb} in the browser"] if inb else [])), None, "apify" if got else "browser")
    run["found"] = len(fresh)
    run["review"] = sum(1 for d in fresh if d["status"] in ("Review", "New"))
    run["skipped"] = sum(1 for d in fresh if d["status"] == "Skipped")
    if a.finish:
        tracker.run_step(run, "setup", "done")
        tracker.finish_run(run, a.finish)
    (out / "run.json").write_text(json.dumps(run, indent=1))
    print(tracker.progress_block(run))
    print(f"\n{summ['postings']} postings from {sum(per.values())} rows ({summ['duplicates']} cross-posts, {summ['not_us']} non-US, {summ['expired']} expired); "
          f"{len(fresh)} new rows: {run['review']} to review, {run['skipped']} skipped; {len(docs) - len(fresh)} already in the tracker (remembered, not written again).")
    if errs:
        print("CHECK FAILED:\n" + "\n".join(errs[:10]))
    print()
    print(_quiet(tracker.cmd_table, docs=str(out / "new.json"), limit=15).strip())
    print(f"\nWrite with db_write_files: {len(fresh)} rows, the `files` list of each of {', '.join(write) or 'nothing'}; then runs/{run['id']} from {out.resolve()}/run.json (ifVersion 1 if begin's write was the only one) and meta/seen "
          f"from {out.resolve()}/meta_seen.json (ifVersion {(out / 'seen_version.txt').read_text() if (out / 'seen_version.txt').exists() else 'from its get'}). No db_write_files: the same rows as db_write ops are in {out}/ops.N.json.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("begin", epilog="Also takes the plan.py options: --hours H --post-hours P --mode save|apply --portals a,b --apify a,b --preset NAME --scope all|remote|onsite --deep --max-per-portal N --budget USD", formatter_class=argparse.RawDescriptionHelpFormatter)
    b.add_argument("--profile", required=True); b.add_argument("--out-dir", required=True); b.add_argument("--seen-doc"); b.add_argument("--runs-dir")
    b.add_argument("--saryom", default="off"); b.add_argument("--no-browser", action="store_true")
    s = sub.add_parser("save")
    s.add_argument("--profile", required=True); s.add_argument("--out-dir", required=True); s.add_argument("--finish")
    a, rest = ap.parse_known_args()
    if a.cmd == "begin":
        a.plan_args = rest
        begin(a)
    else:
        if rest:
            sys.exit("jobrun save: unexpected " + " ".join(rest))
        save(a)


if __name__ == "__main__":
    main()
