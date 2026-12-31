# Changelog

Newest first. Mark a release **Requires new instructions** when its scripts depend on the new SKILL.md.

## 4.5.0 (2026-12-31)
**Old jobs archive themselves** (dashboard template 14; accept the dashboard refresh to get it).
- A job waiting for you with no action for 14 days moves from **Needs you** to **Archived**, best matches first. Restore brings it back for 14 more days. Queued and Applied jobs never move; marking a recruiter contacted or tailoring a resume restarts the clock.
- Nothing is deleted or rewritten: the dashboard works it out from each job's dates, so it needs no run, and archived and skipped jobs still stop reposts.
- The header, All jobs and filter counts show active jobs. **Everything** still lists every row. "Let Claude apply to all" leaves archived jobs out, and so does `tracker.py who`.

**Vetting**, from a live 12-hour run on Dec 31
- Now read as refusals: "requiring sponsorship: No", "not able to offer visa transfer or sponsorship", "must be a United States (of America) citizen".
- "Remotely within the United States" is a remote job even when the listing shows an office city. A Hybrid or On-site label in the title still wins.
- 7 new checks: 299 in all.

## 4.4.0 (2026-12-31)
**Who to contact**, on every open job of the dashboard (template 13; accept the dashboard refresh to get it).
- The person the posting names, else someone named on the same company's other job. Otherwise one-click LinkedIn searches: the company's US recruiters, its hiring managers, and people you may know there. No account, credits or stored profiles.
- **Draft message** on every job, not only recruiter posts: it names one requirement, says you applied when you did, asks about an H-1B transfer when your header line says H-1B and the posting is silent, and adds a short version for a connection note. You send it.
- **Mark contacted** records the date; the Recruiters tab uses it.
- In the chat: `tracker.py who <jobs file>` lists the best open jobs and who to contact.
- Fixed: a disability-accommodation inbox was saved as a job's contact.
- 3 new checks: 292 in all.

## 4.3.0 (2026-12-30) **Requires new instructions**
Back-test of a live 24-hour run on Dec 30 (Apify, Claude in Chrome and the built-in browser: 65 new rows, 26 to review). Every miss is now a check.

**Search**
- **Indeed works again.** Its Actor (`spool/job-board-api`) left the Apify Store, so every Indeed call failed. Now `valig/indeed-jobs-scraper`: 4.7 stars, about a tenth of a cent a call, one call for remote and one for each of the first three on-site states. A default run is about 4 to 5 cents (was 6).
- **LinkedIn posts: 19 read instead of 2.** LinkedIn put the rest behind a "Load more" button the snippet never pressed. Bench lists and job seekers are now dropped in the page.
- **One call per page in the browser.** The page tool cuts each string at 1,000 characters, not a list, so the LinkedIn, Dice and Indeed snippets return lists: up to 7 jobs in one call instead of one call each. LinkedIn's applicant statistics and AI-written company notes are no longer read as job text (they pushed "Java is a must" out of one job).
- The remote LinkedIn search also runs in the browser: 7 jobs the Actor's 25 rows missed, and its cards fill in Remote, Hybrid or On-site.

**Vetting**
- Text the scrapers run together ("RemoteEmployment", "YearsJava/J2EE") is separated: it had hidden Remote and Java from every rule.
- Visa lists without H-1B, "visa independent", "without requiring sponsorship", "unable to provide support or provide sponsorship" and "not eligible for sponsorship" are exclusions. "Will consider sponsoring" and "H1B transfer" wordings count as yes, and new yes-wordings now reach existing profiles.
- "5-10 years" asks for 5, not 10. Level I titles, and jobs that are really in India, are skipped. An onboarding identity check is not a barrier. Your current employer and "work without restriction" are flagged.
- Pay written as "105,000-155,000" or as a minimum and maximum is read, and counts against the floor.

**Simpler**
- `jobrun.py save` takes Apify rows, browser jobs and recruiter posts together, can be run again after a correction (`overrides.json`), and writes one file per row for `db_write_files`, so no row is typed. Repeats of jobs already in the tracker are remembered, not written again.
- `begin` reads the files `db_get` and `db_list` save, prints the browser searches, and accepts portal names in any case (lowercase listed each portal twice).
- SKILL.md is 5,900 characters (was 9,000) and `apify.md` half its size.
- A MISMATCH job keeps the title its page showed; rows fetched before an Actor finished are called out as PARTIAL.
- 26 new checks: 289 in all.

## 4.2.0 (2026-12-24)
- **What's working?** `tracker.py insights` reads the applied rows and shows which got a screening, interview or offer, by site, match score, work type, job type and who applied, plus the missing skills that repeat on the ones that went nowhere. Applications from the last 14 days with no answer are left out, groups under 5 get no rate, and under 20 answers it says so.
- SKILL.md stays under 9,000 characters: repeated cost rules were removed to make room.
- 1 new check: 263 in all.

## 4.1.0 (2026-12-16)
- **Saryom gets the match score.** Sending the tracker to Saryom now includes each row's `score` (0-100) and `gaps` (skills the posting asks for that the resume lacks), which tracker rows have carried since 3.0. Saryom shows them as a match badge on its Jobs board. Older Saryom builds ignore the two fields, so the upload works either way.
- 1 changed check: the posting-details payload check also expects `score` and `gaps`.

## 4.0.1 (2026-12-09)
Back-test of the Dec 9 "search and save, last 24 hours" run (49 postings, 22 to review): every miss became a check.
- **Fixed: a transfer holder was skipped for "will not sponsor ... H-1B CAP".** That wording bans new petitions, not transfers, so it is a flag now (and "visa transfers" counts as a sponsorship match). A plain "will not sponsor" still skips.
- **Fixed: "identity verification" in an offer-stage background-check paragraph skipped the job as an application barrier.** Pre-employment and background-screening sentences are ignored by the barrier check; an identity check at application time still skips.
- **Fixed: bad pay.** A revenue figure ("$20.4 billion") is no longer read as pay, and a yearly range LinkedIn labels per hour ($96,300/hr) shows per year.
- **Fixed: Dice "Third Party" roles that say W2 only were labelled C2C.**
- `tracker.py ops` splits files at about 12 KB as well as 50 ops, so each `db_write` is a size you can handle.
- `jobrun.py begin --help` lists the plan options SKILL.md uses; `tracker-db.md` says how to keep `meta/seen` whole (a partial copy makes old ids look new and the write fails with `version_mismatch`).
- 10 new checks: 262 in all.

## 4.0.0 (2026-12-03) **Requires new instructions**
- **Updates come from release tags, not `main`.** `bootstrap.sh` reads the `vX.Y.Z` tags and downloads only that tag; a download whose VERSION does not match its tag is refused. With no release tag, or GitHub unreachable, the installed copy runs. Releasing now needs a tag (`CONTRIBUTING.md`). Installs older than 4.0.0 still follow `main`.
- **Firecrawl, optional** (`references/firecrawl.md`, `scripts/firecrawl_jobs.py`): a still-open check for employer-site postings (only a `closed` answer changes a row) and company job boards (Greenhouse, Lever, Ashby, Workday). Never LinkedIn, Indeed or Dice, never after a block, not in scheduled runs, a credit cap on every call. It is not a search source. Response shapes and the board steps were checked with live calls on 2026-12-03; a whole job-search run with it has not been done.
- **Fixed:** `feeds.py` ignored the profile's excluded titles (it read the words "seniority" and "role" instead).
- New profile settings with defaults: `search.firecrawl`, `search.target_employers`.
- `CONTRIBUTING.md` no longer says every run clones the repo.
- Company boards take two steps (list, then read the matches by URL): a live call showed a company search returns no descriptions.
- 18 new checks: 252 in all.
- Still unconfirmed on a live run: Google Jobs output rows and the `--deep` LinkedIn searches.

## 3.0.3 (2026-11-24)
- **Mixed installs are named, not just flagged as old.** Found on a real account: the installed skill's SKILL.md said 3.0.2 but its `VERSION` file and scripts were still 2.1.3, because only the instructions had been replaced, not the whole zip. `bootstrap.sh` compares `VERSION`, so every run downloaded the tools and showed the generic UPDATE line. It now spots a SKILL.md `Version:` line that differs from `VERSION` and prints one UPDATE line saying the install is mixed and to upload the full zip once. The run still goes on with the newest tools. 1 new check.
- `tools/build.py --check` (and so CI) now fails when `dist/*.zip` doesn't match `skills/` file for file, including the zip's `VERSION`, so a release can't ship with a stale zip.

## 3.0.2 (2026-11-21)
- Dashboard template 12: the Runs section at the bottom shows the last 5 runs (it showed 6). Republish to get it; the next run offers the refresh.

## 3.0.1 (2026-11-21)
Found by running 3.0 live on a real profile (LinkedIn 24 rows, Dice 15, Indeed 5 + 5; all converted, vetted and de-duplicated correctly).
- **Google Jobs call failed**: its Actor refuses any spend cap under $0.50, and 3.0 sent a 6-cent cap. The cap is now 50 cents (the call still stops at its 12-row limit and bills about 4 cents), the plan says so, Google Jobs is opt-in for chat runs only, and the dashboard's Schedule no longer offers it. 1 check changed, 1 added (live-run reference).
- Dashboard template 11 (Schedule portals and cost text). Republish to get it; the refresh offer on the next run covers this.
- SKILL.md: Google Jobs is asked for, not a default site.

## 3.0.0 (2026-11-21) **Requires new instructions**
Everything approved from the feature list, tests first: 233 checks (183 before) and a dashboard template 10.

**Dashboard (republish to get it)**
- **Resume tailor** per job, only when you press it. The page asks Claude (no chat prompt), reorders and rewords your own resume text for that posting, and a guard rejects the result if it adds a skill, a years figure or a date the resume lacks. The same guard runs in `tailor.py check` and the page's own JS; both are tested on the same cases.
- **Last run** and **Latest 24h** filter. **Schedule** button (12 h or 24 h, pause) that writes `meta/schedule`; one chat message activates it, then the dashboard controls it. Scheduled runs only search and save.
- Match score (0-100) and missing skills on every card, sort by score, Pay not listed bucket with a range from similar jobs, follow-up reminders, Draft message / Draft follow-up / Interview prep, a Recruiters view and an Offers comparison.

**Search**
- **Google Jobs** through `memo23/google-jobs-scraper` (opt-in; confirm on a live run). **LinkedIn URL variants** with `--deep`. Run budget raised to 10 cents, 5 concurrent runs, per-call caps sized to each call's estimate. `--preset`, `--scope`, `--runs-per-day`.
- Smarter dedupe: the same job from two vendors, or a reworded title, merges into one row (the copy with pay is kept); description fingerprints in `meta/seen`. Ghost-job flags (evergreen wording, 30+ days old).

**Fewer tokens**
- `jobrun.py begin` and `jobrun.py save` replace about 25 commands per run; the profile is validated by `profile_check.py` and never loaded into the chat. SKILL.md 13.5 KB to 8.6 KB, setup and schedule moved to references read only when needed. `python3 tools/tokens.py`: about 9,600 to 3,800 instruction tokens per Apify run (60% fewer).

**Changed expectation**: the Apify call cap is no longer a flat $0.05 (new check wording in `run_evals.py`).

## 2.1.4 (2026-11-14)
- Saryom renamed its page from "My applications" to "My job search": the upload path in `saryom.py`'s messages, `references/saryom.md` and the README now says Jobs > My job search > **Bring in from the skill**. The README links Saryom's new page about this skill, saryom.com/jobs/skill. No behaviour change.

## 2.1.3 (2026-11-13)
- **No download when you're already up to date.** `bootstrap.sh` first reads only the repo's VERSION file. When the installed copy has that version, the run uses it with nothing downloaded (`SOURCE=installed`, about 0.3 s); a copy fetched earlier in the same chat is reused (`SOURCE=cached`). When the installed copy is older, the run downloads and uses the newest version and prints one `UPDATE:` line with the zip link to reinstall. When GitHub is unreachable it still runs the installed copy. Tested on 2026-11-13 against the live repo: same version (no download), an older 2.0.0 install (downloaded 2.1.2, UPDATE shown, second run cached), and GitHub blocked (installed copy). README: an Updating section, and how to replace the old stub. 1 new check, 183 in all.

## 2.1.2 (2026-11-13)
- **Recruiter posts sorted by Latest.** New `js/linkedin_sort_latest.js` runs after each LinkedIn post search loads: it checks the sort dropdown and, if it reads Top Match or "Sort by" (a typed search, or LinkedIn dropping the URL's `sortBy`), opens it, picks **Latest** and presses Show results. Tested live on 2026-11-13 in Chrome: a search without the parameter showed "Sort by"; the snippet printed `switched to Latest` and posts then ran newest first (1h, 2h, 3h...); on the plan's own URL it printed `already Latest`. In this layout the pill is a `div` with `aria-label="Filter by ..."`, the options are text beside unlabelled radios, and Show results is a link. 1 new check (every planned post search carries `sortBy=date_posted`).

## 2.1.1 (2026-11-13)
- **Saryom gets the whole posting.** `saryom.py payload` now sends the job's text, posting time, route (Apify or browser), Easy Apply, apply link, application system, sponsorship, review reason and contact note. Saryom's new To apply tab shows saved jobs as the dashboard's Needs you does (why each is waiting, About this job, Open to apply), with the same filter bar, and its recruiter directory is now a sortable table. Before, these fields were dropped and Saryom showed only the basics. 1 new check and 1 changed (`ats` now goes; `claudeCanApply` still stays behind): 182 in all.

## 2.1.0 (2026-11-13) **Requires new instructions**
From two live runs on Nov 13 (a browser run and an Apify rerun of the same 24 hours) and a friend's update that stopped on "GitHub not reachable". 7 new checks, written first: 181 in all.

**Updates never stop a run**
- New `bootstrap.sh`, shipped inside the skill: git clone, then the tarball from codeload.github.com, api.github.com and github.com/archive (curl, or Python when curl is missing), then a copy fetched earlier in the session, then the installed copy. Each try unpacks into a fresh folder, so a re-run no longer fails on the folder left by the last run (`git clone` refuses an existing folder, which read as "unreachable"). When it falls back it says so in one line with the fix (allow github.com and codeload.github.com in Claude's code-execution network settings). Exit 1 only when no copy with scripts exists anywhere.
- The zip in `dist/` is the full skill (minus the back-test), so the installed copy can always run. `tools/build.py` and CI check that `bootstrap.sh` ships and parses.

**Ask once, before any browser opens**
- One question round of up to four: what to do, which sites, how far back, and **is the browser signed in** to the portals it will open (asked only when a browser will be used). A "yes" replaces the preflight page loads; "skip the browser" runs Apify only. After this round nothing is asked unless a site blocks or a form needs a missing fact.
- A block or sign-in wall is no longer retried: the portal is skipped with its search links and the user is told to sign in before the next run.

**Cheaper runs** (what cost the most on Nov 13)
- `meta/seen`: a small dedupe index (ids plus company|title keys, about 6 KB per 200 jobs) read with one `get`, instead of listing every job (200 KB on this tracker). `tracker.py seen` builds and updates it; `plan.py` passes its LinkedIn ids to the Apify call.
- `tracker.py ops`: inline `db_write` ops with no empty fields, Skipped rows cut to what the dashboard uses (150-character text, 140-character notes), rows already in the tracker left out so no write fails on a missing `ifVersion`. 28% smaller on the morning's 48 rows; `desc` is now 1,200 characters.
- `js/linkedin_batch.js` replaces `linkedin_cards.js` and `linkedin_pane.js`: one paste per search page reads the cards and opens up to five jobs per call, with sponsorship, clearance, years, pay and location sentences first so a cut never drops them. The other snippets became `__ic(n)`, `__dc(n)`, `__ij(n)`, `__lj(n)`, `__fs(n)`: page through without pasting again.
- New `browser_jobs.py linkedin cards.txt jobs.txt`: turns the snippet output into postings (location and Easy Apply from the card, work type, employment type and pay from the pane), so no posting is typed by hand. On the morning's 59 jobs its decisions match the hand-built ones.
- Apify calls start together (`waitSecs: 0`) and finish in about 20 s.

**Vetting**
- A job already saved from another site (same company and title: Office Practicum, Abbott and Digitech each appeared on LinkedIn and Indeed) is skipped as a duplicate.
- Pay is read from the posting text when the card shows none (`Salary Range- $90,000-$110,000 a year`): 28 of the morning's 52 LinkedIn jobs with no card pay now get one.
- SKILL.md names the text checks that overruled vet.py most often: a residence radius ("within 30 miles of"), "Principal" or "Tech Lead" inside a plain title, a named product suite (HighJump/Korber), or another language as the real core.

**Dashboard (template 9)**
- Needs you and All jobs share a filter bar: fit, remote/hybrid/on-site, source, sponsorship (verified, unknown, none), found through Apify or the browser, posted in the last 24 h / 3 days / week, and Easy Apply only, with "Clear filters". Needs you sorts by best fit (default), newest posting, highest pay (hourly read as yearly) or newest found. Filters are remembered in the browser.

**Removed**
- `js/linkedin_cards.js`, `js/linkedin_pane.js` (replaced by `linkedin_batch.js`); the preflight step; the live-run history in `apify.md` (it is in the 2.0.0 entry below); the evals folder from the install zip.

## 2.0.0 (2026-11-13) **Requires new instructions**
Apify first. A run now gets LinkedIn, Indeed and Dice jobs through the user's own free Apify account when the chat has the Apify connector, and falls back to the browser portal by portal. Built from ten live Actor runs on Nov 13 and a review of every earlier run's failures (Dice 403s, Indeed blocking the built-in browser, runs that found no browser, LinkedIn cards opening the wrong job). 24 new checks, written first: 174 in all.

**What changes for the person running it**
- **Works without a browser.** With only the Apify connector (Claude Free, a phone), "search and save" returns vetted jobs to the dashboard and submits nothing. Applying still needs Claude in Chrome or the built-in browser.
- **One question round**: what to do (search and save, or apply), which sites (LinkedIn, Indeed, Dice, recruiter posts), and how far back. Anything the request already says is not asked.
- **The dashboard shows the job** (template 8): "About this job" with the posting's text, when it was posted, whether it is Easy Apply or a company site, and an "Open to apply" button on every card. The run panel says which portals came through Apify.
- **Free stays free**: one Apify account per person with no card on it; about 6 cents of the free $5 per run.

**Scripts**
- `plan.py --apify LinkedIn,Indeed,Dice --seen seen.txt --portals ...` adds `apify_calls` (one pay-per-result Actor per portal: `valig/linkedin-jobs-scraper`, `spool/job-board-api` for Indeed, `solidcode/dice-scraper`), tags the browser searches they cover with `covered_by`, and prints the cost estimate. The browser keeps LinkedIn and Dice searches for the on-site states.
- New `apify_jobs.py`: `convert` turns Actor rows into the postings `vet.py` reads, with the tracker's own ids and links, pay, exact age, workplace, Easy Apply, recruiter and contacts; it drops company rows, cross-posts, non-US rows and expired Dice jobs, and reads results the app saved to disk. `run` executes a plan through Apify's API where it is reachable (exit 2 token refused, 3 unreachable, 4 credit used up). Only Actors on the free-plan list run, each with a row cap and a 5-cent `maxTotalChargeUsd`.
- `vet.py`: "Remote" in a title sets the workplace (LinkedIn lists the office city for remote jobs; "Remote Sensing" does not count), and "telecommute" / "work from home" count as remote wording. Both came from jobs the live run wrongly skipped as Location.
- `tracker.py`: rows carry `desc`, `postedAt`, `via` and `easyApply`; `table` prints the jobs to act on for the chat report; `run start --apify ... --no-browser` and `run step --via browser` record the route; `--post-hours 0` or no browser leaves the recruiter-posts stage out.
- `profile_defaults.json`: `search.apify` (`enabled: auto`, `max_per_portal: 25`).

**Instructions**
- SKILL.md is rebuilt around the route table (Apify and browser, Apify only, browser only, neither), with one section on blocks: the only fallback is Apify then browser, and a browser block is never answered with another route or a retry.
- New `references/apify.md` (set-up, cost, calls, reading rows, failures, what the live runs showed). `portals.md` gains "Applying to a job found through Apify". The profile template explains the two sources.

**What the live runs showed**: a multi-board Actor returned 1 LinkedIn job where LinkedIn's own Actor returned 10; `location: "Remote"` searched worldwide (15 of 20 rows abroad); dates without a time read as 26 hours old and a 24-hour run skipped everything; Indeed's Actor matches title exclusions as substrings. Each is now a check.

## 1.11.2 (2026-11-12)
From the first live run on 1.11 (search and save, 12 hours, Chrome): LinkedIn, Indeed and Dice all reachable; 76 cards, 28 jobs read, 4 Ready to apply.
- `vet.py --hours` applies the run's window; it used the profile's 48 h, so a 24-hour-old Dice job passed a 12-hour run.
- `tracker.py since` ignores a run that searched nothing; a failed run had shortened the next window to 1 hour.
- New `js/linkedin_pane.js` (open a card and read the right-hand pane, with a TITLE MISMATCH check: "Java Backend Developer" had opened "Senior Java Backend Developer") and `js/dice_fetch.js` (read Dice jobs by a same-site fetch, with the posting date: Dice's "Today" filter listed jobs from Oct 30 and Nov 5).
- Disability and accessibility mailboxes are no longer saved as recruiter contacts (United Airlines, McKesson, Ovative).
- `dice_cards.js` no longer puts "Remote" in the company column when Dice hides the company.
- portals.md: the fast-reading section, and Indeed's Remote searches returning local jobs. 3 new checks, 150 in all.

## 1.11.1 (2026-11-12)
- Found on a live plan: the profile's Boolean `search_queries` still went to Dice. They now go to LinkedIn only, and Dice gets the plain ones ("Java React"). The back-test check now covers a profile with Boolean queries.

## 1.11.0 (2026-11-12) **Requires new instructions**
From a back-test of 7 runs (Nov 9–12): only 2 reached every portal, a re-run repeated the last run's window, and about 1 in 3 Ready-to-apply rows needed a second look. 15 new back-test cases (147 in all) went in first and failed before the fixes.
- **Recent-run check:** `tracker.py since <runs>` gives the hours since a run that finished under 6 h ago; step 0 offers to search only since then. `run start --runs` picks the next free run id (no collision with `-1`); `--id` sets one.
- **Fewer questions:** one round of at most 3; the browser comes from `search.browser_by_portal` and Saryom from the profile once saved. A 30-second preflight probes each portal in its stored browser.
- **plan.py:** a profile accepting 40+ states gets US-wide searches, not one per state (51 Indeed searches before); Dice uses plain per-title queries (Boolean got 403); `--mode save` drops LinkedIn's Easy Apply filter.
- **vet.py:** "US citizenship is required" excluded; Public Trust, TS/SCI and Top Secret always count as clearance; a defense-area office (Annapolis Junction, Fort Meade, Chantilly...) and "locals only" go to Your call; "authorized without sponsorship ... welcome to apply" no longer excludes; a posting asking more years than the candidate has (inside the ceiling) gets fit **Stretch**; posts asking for a passport, SSN or visa copy are flagged. Expectations for synechron, symphony and anagh change to Stretch (they ask 9–10 years of an 8-year profile).
- **tracker.py:** a blank work type no longer crashes `new`; `--set saved=` counts as review; the criteria table says "All 50 states + DC" and warns about $0 pay floors or a years ceiling above stated years + 2.
- **Dashboard (template 7):** LinkedIn Easy Apply and LinkedIn (company-site) jobs are separate sources in the chart and filter; Stretch fit filter and colour.
- **Shorter:** SKILL.md from 2,520 to 1,450 words; one progress block at the start and end with one line per portal between; portals.md opens with a per-portal table (browser, query style, caps, waits) and Chrome script rules; skill-change steps moved to `CONTRIBUTING.md`.

## 1.10.0 (2026-11-12)
From a back-test of the tracker's 65 rows: 0 of 22 Dice rows and 0 of 11 Indeed rows had a contact, and sources were split ("linkedin" vs "LinkedIn Easy Apply").
- **Contacts on Dice and Indeed:** `dice_job.js` and `indeed_job.js` now print `hiring:` (a recruiter named on the page) and `contacts:` (every email and phone in the description, not only the key sentences), like `linkedin_job.js`.
- **Contact note:** rows with no contact get `contactNote`, a short reason (for example "NA: no recruiter or email on the Dice posting").
- **Dashboard (template 6):** a **Contact** column in All jobs (name, email and phone, click to copy, or NA and why); the **job title is the link** to the posting on every card and table, replacing the "Open posting" button; source names normalized in the chart and filter.
- **Indeed searches** use one plain query per title instead of a combined OR query, which Indeed answers with suggestions (15 page loads in the fixture plan, within budget).
- `tracker.py new` normalizes `source` names.

## 1.9.1 (2026-11-12)
- The criteria table ends with an offer to change any row; a change goes into the profile for the next run.

## 1.9.0 (2026-11-12)
- **Criteria table at the start and end of every run.** `tracker.py criteria --profile P --table run.json` prints a markdown table of what the run searched with: mode, portals, time windows, titles, employment types, pay floors (minimums), remote and on-site locations, experience and visa. 1 new check, 132 in all.

## 1.8.1 (2026-11-12)
- Dashboard (template 5): the type filter's C2C option is now **C2C / Contract**; any contract role counts as C2C unless it rules C2C out.
- SKILL.md states that pay floors are minimums (top of range must reach the floor; no listed pay is not a skip) and never go into searches.

## 1.8.0 (2026-11-12)
- **Dashboard (template 4):** an employment-type filter next to the time range (All types, Full-time, W2, C2C, Contract with type not stated), applied to every view. A "C2C/W2" job shows under both. Existing trackers are offered a refresh; rows are untouched.
- **Overlapped tab loading:** each chosen portal's search loads in its own tab at once, then each is read in turn.
- **Pacing rules** in `portals.md` so portals don't flag the account: varied waits, page-load and application caps per portal, one tab per portal, stop on any challenge.
- Apply runs suggest Opus 5.5 or higher once at the start (no block; search-and-save says nothing).
- SKILL.md says how "all types" searches work.

## 1.7.1 (2026-11-12)
- The start-of-run questions now ask **which portals to check** (LinkedIn, Indeed, Dice, company career pages such as Greenhouse, Lever and Ashby, target employers or vendors, others) and search only those; they come in rounds of at most four questions.
- `employers.py --mode vendor` ignores note-like text in a row's vendor field and uses the company name instead.

## 1.7.0 (2026-11-12)
- **Beyond LinkedIn, Indeed and Dice.** `employers.py` builds a target-employer list: from the Department of Labor's public H-1B data for candidates who need sponsorship, or from the tracker's own rows (vendors and staffing firms that posted C2C or contract roles) for C2C candidates, where sponsorship data does not apply.
- `feeds.py` turns public Greenhouse, Lever and Ashby career-page feeds into postings for `vet.py`; no login to read them.
- New `references/employers-and-feeds.md` (sources, flow, other places to look). 3 new checks, 131 in all.

## 1.6.3 (2026-11-12)
- The tracker link goes in the first message, every progress message and the report, so the user can browse earlier postings during a search.
- Closing the tracker is an explicit last step: finish the run log, set the run doc and criteria, mark applied rows, and verify by reading them back. (A run once ended with the dashboard still showing it in progress.)

## 1.6.2 (2026-11-12)
- A 403 Forbidden on a portal (Dice) now asks the user to open the page in the run's browser, sign in and reply "done"; Claude retries once, then skips the portal and hands over the search links. It never works around the block.

## 1.6.1 (2026-11-12)
- The start-of-run questions are mandatory: every search, save or apply request asks first (browser and accounts, apply or save, job window 12 h to 3 days, recruiter-post window or skip, Saryom) unless the request already answers.
- A one-line progress update after every portal and every application, besides the run-log block.
- Instructions shortened where steps repeated each other.

## 1.6.0 (2026-11-12) **Requires new instructions**
From the 2026-11-11 run and its back-test.
- **Always the latest:** an installed copy now defers to `TOOLS/SKILL.md` whenever the versions differ, so a stale install can't be followed by mistake.
- **Start-of-run browser question:** Claude in Chrome or the built-in browser in Claude desktop, which Chrome profile, and which accounts are signed in.
- **smartapply.indeed.com** applications are documented as allowed (site permission, flow, success text).
- `portals.md`: Indeed phantom cards and OR queries, tool output limits (URLs, `fetch`), LinkedIn card ids, Dice 403, screenshot scale, unanswerable questions stay Review.
- Back-test no longer depends on the profile's window (the `alpha-recon` case now uses a 30 h age).

## 1.5.1 (2026-11-11)
A check of 1.5.0 as a new user would install it: both zips unpacked and every command in the instructions run from them.
- The skill's description now covers search-and-save runs and Saryom, so "save jobs to my dashboard" and "send my tracker to Saryom" start the skill on their own.
- A finished run shows its Report stage as done; it used to read "not reached" unless marked by hand.
- `references/saryom.md` names the upload dialog's checkbox as the site words it, and says that recruiters on Skipped rows are added to Saryom's directory too (rows skipped as spam are not).

## 1.5.0 (2026-11-11) **Requires new instructions**
- **Two kinds of run, asked at the start:** *Search and save to the dashboard* (nothing is submitted) or *Apply to jobs*. Asked together with the two time windows. In a search-and-save run, jobs that passed every check are saved as **Ready to apply** (`tracker.py new --save`); you apply yourself or press *Let Claude apply*, per job or all at once, and the next apply run does them.
- **Progress you can follow.** `tracker.py run start | step | finish` keeps one run log and prints the same list of stages after every step: done, in progress, waiting, or skipped with the reason. Claude shows it in chat, and the dashboard opens with it while a run is going.
- **Saryom.** New `saryom.py` and `references/saryom.md`: send the tracker to your board on saryom.com with an import token, or as a file you upload there. Asked at the start until you save an answer in your profile (`Saryom: off | file | token`). If Saryom cannot be reached from where Claude runs, you get the file.
- **Dashboard** (template 3): live run panel on Overview and in the status line; a *Ready to apply* group and tile; each run's mode and Saryom result in the run list. Existing trackers are offered a refresh; rows are untouched.
- Instructions tightened: the start-of-run questions are one step, and the run log is no longer assembled by hand.
- 21 new self-test checks (run log, search-and-save rows, the Saryom file and each upload outcome). 128 checks.

## 1.4.0 (2026-11-09) **Requires new instructions**
- Every run now asks, before searching, how far back to look: job postings (12 hours, 24 hours, 2 days, 3 days; default 2 days) and recruiter posts (default 12 hours). A request that already says ("today", "last 3 days") is not asked again.
- Recruiter posts have their own window: `search.post_window_hours` in the profile (default 12), `plan.py --post-hours`, and `posts.py` drops older posts.
- The default job window is 48 hours (was 72). A profile that sets `window_hours` keeps its own value.

## 1.3.1 (2026-11-09)
First live run of the recruiter-post search, and the fixes it called for.
- `linkedin_posts.js` reads LinkedIn's current search page (posts are `role="listitem"` cards with no post ids), names the person rather than the group for posts inside groups, and is pasted once: later pages are `__lp(1)`, `__lp(2)`...
- `parse_post` reads labels that follow an emoji ("📍 Location:"), finds the role in posts without a "Title:" line, picks the candidate's role out of a multi-role post, and reads locations written as "Hybrid | Lansing, MI" or "Newark, NJ – Onsite". The location line outranks a passing "remote" elsewhere in the post.
- A post naming an office state outside the profile's states, with no mention of remote, is skipped for location.
- Bench lists and posts with no role are no longer written to the tracker.
- Six back-test cases from the live run (names and contacts replaced). 107 checks.

## 1.3.0 (2026-11-09) **Requires new instructions**
- **Dashboard rebuilt** (template 2): five views (Overview, Needs you, Applied, All jobs, What if) with clickable tiles, tabs and chart bars; a time-range filter; row details; contact details with copy buttons. The "What if we widen the criteria" panel from 1.2.0 is now its own view. Existing trackers are offered a refresh (`meta/tracker`); rows are untouched.
- **Recruiter posts**: `posts.py` and `linkedin_posts.js` search LinkedIn feed posts by keyword or role, read role, C2C/W2, rate, email and phone, drop job-seeker posts and bench lists, and add passing posts to the tracker as "Reach out" (reviewReason `contact`). Claude never contacts anyone itself. The snippet has not yet run against the live site.
- **Contacts on postings**: emails and phones in a description and the "Meet the hiring team" person are saved on the tracker row.
- **Faster runs**: `plan.py` builds one combined search per location and portal from the profile's `search.titles` (about 14 page loads instead of one search per title); "Fast runs" in `portals.md` has the batching rules.
- New optional profile block `search` (titles, post_queries, linkedin_geo_ids); `search_queries` still works and joins the plan.
- Back-test: 101 checks (87 postings, plus posts, contact extraction and the search plan).

## 1.2.0 (2026-11-09) **Requires new instructions**
Back-tested against the Nov 8-9 runs: 13 new cases from real postings (87 in all). Four would have gone wrong before this release.
- Vetting catches "not open to … any visa consideration" and "without current or future visa sponsorship". Profiles that exclude no-sponsorship postings inherit new default wordings automatically, with no profile edit.
- Years in a card title ("15+ years", "15+Year EXP") skip before the job is opened.
- Indeed's screening form "C#: 3 years (Required)" counts as a hard requirement; an unknown required skill (MongoDB) lowers the fit and is flagged.
- Monthly pay is annualised before the floor check.
- Browser snippets return short paged lines, because `javascript_tool` cuts output near 1,000 characters. Job snippets return the key sentences. New `dice_job.js`. Dice cards fixed (company and location were blank). Indeed flags "no results" pages so its suggestions aren't vetted.
- `vet.py` reads the snippets' lines directly and skips cards the portal marks Applied.
- Tracker: a collapsible "What if we widen the criteria" section (skips grouped by rule, strong matches blocked, a state picker). It reads its rules from a new `meta/criteria` doc (`tracker.py criteria`). `tracker.py migrate` is removed.
- Instructions: Queued Easy Apply rows run first, rows are written as the run goes, every row passes `tracker.py check`, company-site jobs are classified by their final host (careers pages hand off to Workday), and a screening answer is re-asked when the reply has no value. SKILL.md is shorter.
- Profile: optional `search_queries` for Boolean searches.

## 1.1.0 (2026-11-08)
- Self-update: every run clones this repo and uses its scripts, snippets and references. A newer `VERSION` brings an update card for the instructions.
- `profile_defaults.json` fills settings an older profile is missing, so profile updates are never forced.
- `domains_have` and `roles` are optional in the profile.

## 1.0.0 (2026-11-08)
- First shareable release: search, vet, apply and track on LinkedIn, Indeed and Dice.
- Vetting engine with a 74-case back-test from real postings; works for any primary language (`stack.primary_*`).
- Company-site flow: guest-form application systems (Greenhouse, Lever, Ashby...) can be applied to by Claude once queued; account-walled ones (Workday, iCIMS, Taleo) stay with the user.
- Live tracker dashboard with a "Needs you" queue, pipeline, follow-ups and run history.
- Blank profile template with first-run setup from a resume.
