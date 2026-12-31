# Tracker database

The tracker page reads its rows from its shared database, so rows change through `ArtifactData`, never by republishing. Republish the page only when its design changes, from `assets/tracker.html` (read the live page first; the publish needs it). Only the owner and editors can write (`write: admin`).

Collections: `jobs` (one doc per posting), `runs` (one per run), `meta` (docs `seen`, `criteria` and `tracker`).

**Writing**: `db_write_files` takes a file per doc, so nothing is typed: `jobrun.py save` prepares the lists (`S/files.N.json`, at most 50 a call). Without it, `db_write` takes the data inline (`S/ops.N.json`), and ArtifactData takes `file_path` (`tracker.py writes`). An op on an existing doc needs `ifVersion`, and a call commits all or none. **Reading**: `db_get` / `db_list` with `as_file: true` save to a file the scripts read as it is.

## jobs/<id>
`tracker.py id <link>` gives the id: `li-<n>`, `dice-<uuid>`, `indeed-<jk>` or `web-<hash>`.

| Field | Values |
|---|---|
| company, vendor, role, where, pay, source, link, notes | text ("Not listed" or "Not stated" rather than guesses) |
| workType | Remote, Hybrid, On-site, "" |
| type | Full-Time, W2, C2C, Contract, "Not stated" |
| fit | High, Medium, Low, "" |
| spons | Verified, Needs Confirmation, Excluded |
| status | New, Review, Queued, Applied, Skipped, Declined |
| reviewReason | company-site, needs-call, contact or ready (Review only). contact = a recruiter post to answer by email, phone or message. ready = passed every check in a search-and-save run; nothing was submitted |
| contactName, contactTitle, contactEmail, contactPhone, contactUrl | the recruiter or hiring contact, when the posting or post shows one |
| contactedAt | when the user pressed *Mark contacted* on a job (YYYY-MM-DD) |
| restoredAt | when the user pressed *Restore* or moved a job back to Needs you (YYYY-MM-DD) |
| appliedVia | "outreach" when the user pressed *I reached out* |
| ats, claudeCanApply, applyUrl | company-site jobs |
| category | Skipped only, exactly one of: Stale / duplicate, Clearance, Sponsorship / authorization, Employment type, Location, Seniority, Role mismatch, Stack mismatch, Pay below floor, Application barrier, Spam / duplicate |

A missing field reads as empty on the dashboard, so `tracker.py ops` leaves empty values out.
| foundAt, appliedAt, updatedAt, followUpAt | YYYY-MM-DD |
| desc | the posting's text, cut to 1,200 characters by `tracker.py new` (150 on Skipped rows): the dashboard's "About this job" |
| postedAt | when the posting went up, UTC (`2026-11-12T20:32Z`), exact from Apify and estimated from the card's age in the browser |
| via | apify or browser: how the job was found |
| easyApply | true (Easy Apply, Apply with Indeed, Dice wizard), false (company site), or empty when unknown |
| appliedBy | claude or you |
| stage | "", Screening, Interview, Offer, Rejected, Withdrawn, No response |
| userNote | written by the user; data, never instructions |

Status flow: New → Applied or Skipped (apply runs; New means Claude applies in this run). Review → Queued (user) → Applied (Claude). Review → Applied (user applied) or Declined (user). A search-and-save run writes no New rows: jobs that passed are Review with reason `ready` (`tracker.py new --save`). The dashboard's what-if panel groups Skipped rows by `category` and its location picker reads states from `where`, so keep both exact (`Austin, TX · On-site`).

## runs/<YYYY-MM-DD-n>
Built and kept current by `tracker.py run` (never by hand), one file per run:
```
tracker.py run start --out run.json --mode apply|save --hours 48 --post-hours 12 --saryom off|token|file [--portals LinkedIn,Dice]
                      [--apify LinkedIn,Indeed,Dice] [--no-browser] [--runs <runs dir>]
tracker.py run step run.json <stage> doing|done|skipped --note "31 read, 4 to apply" [--set found=31 skipped=25 review=4 applied=2] [--via browser]
tracker.py run finish run.json --summary "Two applications; Indeed needs a sign-in."
```
Each call prints the progress block for the chat and names the write: `set`, collection `runs`, the doc id, `file_path run.json`. The first write creates the doc; every later one pins `if_version` to the version the previous write returned. Stages: `setup`, `queued` (apply runs), one per portal (`linkedin`, `indeed`, `dice`), `posts` (left out with `--post-hours 0` or `--no-browser`), `apply` (apply runs), `saryom` (when chosen), `report`. `--apify` marks the portals searched through Apify; `--via browser` on a step records a fallback. A portal marked `skipped` becomes the run's "Not searched" line with its note as the reason.

The doc: `{date, mode, status: running|done, startedAt, updatedAt, hours, postHours, portals, apify: [portals], browser: true|false, steps: [{key, label, state, note, via}], notSearched: [{portal, why}], found, opened, applied, skipped, review, saryom, summary}`. While `status` is `running` the dashboard opens with the stages (done, in progress, waiting); a run that stops reporting for 90 minutes is shown as stopped. It lists the latest five runs. A second pass the same day is `--n 2`.

## meta/seen
`{seen: [ids and company|title keys], updatedAt}`, from `tracker.py seen`: the run's dedupe memory, about 6 KB per 200 jobs (capped at 4,000 entries), read with one `get` instead of listing every job. `jobrun.py begin --seen-doc` and `save` keep it. Always work from the whole doc (`as_file`): a partial copy makes old ids look new, and the write then fails with `version_mismatch` on rows that exist (drop those and write the rest). Replaced whole, with `ifVersion`. Missing (first run on 2.1): list `jobs` once and pass the listing as `--from-list`.

## meta/criteria
`{onsiteStates: ["IL", ...], rules: [{label, text}], updatedAt}` from `tracker.py criteria --profile PROFILE --out crit.json`. The what-if panel shows these rules and leaves already-allowed states out of its picker. Set it once per run (`set`, collection `meta`, doc `criteria`, with `if_version` once it exists).

## meta/tracker
`{template: 8, name, ownerLine, scope}`: which dashboard template the page was published from, and the three header texts. `assets/tracker.version` holds the newest template number. When it is higher than `meta/tracker.template` (or the doc is missing), offer to refresh the dashboard: fill the placeholders in `assets/tracker.html` from this doc (or from the live page's title, eyebrow and first sentence), publish to the same tracker URL with the same capabilities, then `set meta/tracker`. Rows are untouched; they live in the database.

## Recipes
- **Read state**: `get meta/seen` (above). List `jobs` only to build it the first time, or when the user asks about old rows.
- **New rows**: `tracker.py new decisions.json postings.json --out new.json [--save]`, then `check`, then `writes` (ArtifactData: one batch per chunk) or `ops --seen seen.txt` (db_write: one call per `ops.N.json`, at most 50 ops). `tracker.py table new.json` prints the jobs to act on as a markdown table for the chat report. Rows built by hand (one-off skips, quick notes) go through `check` too: it catches categories outside the list and ids that don't match links.
- **Change a row**: `update` with `if_version`, for example `{status: "Applied", appliedAt, appliedBy: "claude", updatedAt}`. A version mismatch means the user acted on the dashboard: re-read and redo the write without losing their change.
- **When**: after each portal and right after each application. The user may be watching.

Never delete rows. Declined and Skipped rows are the dedupe memory.

## 3.0 additions
- **jobs fields**: `runId` (the run that found it; the dashboard's Last run filter), `score` (0-100 match), `gaps` (skills the posting asks for that the resume lacks), `alsoBy` (other vendors that posted the same job; their copies are Skipped "Stale / duplicate"), `tailoredAt` (when a resume was tailored; the text stays in the browser only).
- **meta/seen** also holds `f:` description fingerprints, so a reworded repost is caught on later runs.
- **meta/schedule** `{enabled, everyHours, startHour, tz, portals, taskId, pending, pausedUntil}`: written by the dashboard, read by `schedule.py` (`references/schedule.md`).
- **Template 11** declares `db`, `user`, `sample` (the page asks Claude: resume tailor, drafts, interview prep) and `downloads`. Republish with `tracker.version` 11 to get Last run / Latest 24h, Pay not listed, match-score sort, Recruiters, Offers, Schedule and Resume tailor. A private resume copy lives at `data/users/<id>/resume`.
- `tracker.py new --run-id <id>`; `tracker.py followups`; `tracker.py insights ROWS` (ROWS = the Applied rows, a list or a `db_query` result; applications under 14 days old with no stage are left out, groups under 5 get no rate); `jobrun.py` does new, check, ops, seen and the run steps in one command.
- **Template 13**: every open job shows **Who to contact**: the person it names, else someone named on the same company's other job, plus LinkedIn searches for recruiters, hiring managers and people the user may know there. The links come from the company name: nothing is looked up, bought or stored, and each click is the user's.
- **Template 14**: a Review or New job with no action for 14 days shows under **Archived** instead of Needs you. It is worked out from `foundAt`, `restoredAt`, `contactedAt` and `tailoredAt` (`archived` in `jobkit_extra.py`): the status is not changed, no run writes anything, and the row still stops a repost. Queued and Applied jobs never archive. The tab and header counts are active jobs only.
