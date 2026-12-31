# Apify: searching without opening job pages

An Apify Actor returns a portal's jobs as rows (full text, posting time, pay, how to apply), so `jobrun.py save` decides without a page load. Runs use the user's own free Apify account.

## Setting up (once per person, about three minutes)
1. Sign up at apify.com. The free plan needs **no payment card**: do not add one. Without a card Apify stops at the month's free $5 and can never bill.
2. In Claude: Customize > Connectors > Add custom connector, URL `https://mcp.apify.com`, then Connect and sign in to Apify. Turn the connector on in the chat. (Claude Free allows one custom connector: this is the one to use it on.)
3. Say "run my job search". Nothing changes in the profile: Apify is used whenever the session can reach it.

Claude Code on the user's own computer can use a token instead of the connector: `export APIFY_TOKEN=...` (Apify > Settings > API & Integrations).

No Apify and no browser in the session: say that a search needs one of the two, give steps 1 and 2 above, and mention that a browser (Claude in Chrome, paid Claude plans) is what applying needs.

## What it costs
Every Actor is pay-per-result, paid from the free $5 a month (no rollover). A default run is about **5 cents**; `begin` prints the estimate and each call carries a hard stop. `search.apify.budget_usd` (default 0.10) sizes the calls, `max_per_portal` the rows. One account per person, no card; never put a token in the repo, profile, run log, a row or a chat message. Only the Actors in `apify_jobs.py` (`FREE_PLAN_ACTORS`) and `search.apify.allowed_actors` run, never a rental Actor.

## The calls
| Call | Actor | Covers |
|---|---|---|
| `linkedin` | `valig/linkedin-jobs-scraper` | remote US, 25 rows. Its rows rarely say Remote or On-site: the browser's cards fill that in |
| `indeed`, `indeed-onsite-<state>` | `valig/indeed-jobs-scraper` | remote, and one call for each of the first three on-site states. Takes one plain query ("java developer"); a quoted OR list returns nothing |
| `dice` | `solidcode/dice-scraper` | remote; workplace, pay, Easy Apply, expired postings marked |
| `google` | `memo23/google-jobs-scraper` | on request only, never scheduled: it refuses a cap under $0.50 (real cost about 4 cents). Output rows unconfirmed live |

LinkedIn and Dice in the on-site states stay with the browser (no browser: list them under "not searched").

## Running them
Pass `actor`, `input` and `callOptions` as printed. `get-actor-run` until **SUCCEEDED**: rows fetched earlier are a part of the list with nothing to say so. Then `get-dataset-items` with the entry's `fields` and `limit` and `_save_result_to_file: true`, and copy the saved file to `S/apify-<name>.json` as it is. A result that came back in the chat instead: write it as `{"items": [...]}`, keeping whole sentences about visa, years, location, contract type, pay and skills word for word.

With a token (Claude Code on the user's computer): `apify_jobs.py run S/plan.json --out-dir S`. A pasted token goes into a file with the file tool, is passed as `--token-file` and deleted afterwards.

## When a call fails
| What happened | Then |
|---|---|
| "Actor was not found" | It left the Store (Indeed's did in Dec 2026). Browser for that portal; tell the user the skill needs a new Actor: `search-actors`, check pay-per-result pricing and rating, then `ACTORS`, `PRICE`, `FIELDS` in `apify_jobs.py` |
| Out of credit ("usage", "limit", 402; `run` exit 4) | Browser until the monthly reset |
| Token refused (exit 2) or the connector asks to sign in | Ask once, otherwise browser |
| Unreachable (exit 3) | Use the connector, no other route |
| Failed, timed out, or 0 rows where there are usually some | Browser this run; note the Actor's name |

A gateway error on `call-actor` may still have started the run: check before repeating. Portal in the browser instead: `tracker.py run step S/run.json <portal> doing --via browser --note "<why>"`.
