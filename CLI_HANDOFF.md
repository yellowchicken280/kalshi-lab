# kalshi-lab — AI coding CLI handoff

Written 2026-11-30 for Vincent, so this project can move into an AI
coding CLI (Claude Code, Antigravity, or similar) — either fully, or
as a hybrid where the CLI does code work and Muse keeps running the
daily harness. No secrets in this file, ever.

## Verdict: feasible, with one real coupling to break

Yes, the daily harness can run independently under a coding CLI. The
measurement and research jobs are already mostly plain Python scripts
driven by written job procedures (now in `scanner/jobs/`). Two things
tie the harness to Muse's runtime today, and both have a known fix:

1. **Gemini auth is Muse-coupled.** Every Gemini-dependent step
   (triage, proposer, red-team, fair-value, code review) shells out to
   `gemini_ask.py`, which authenticates through Muse's Secure Vault
   surrogate (`dynamic_credentials`, credential `custom.gemini`). That
   helper does not exist outside Muse. Fix: a small patch so
   `gemini_ask.py` also accepts a plain `GEMINI_API_KEY` env var
   (details in §4). Until that lands, run Gemini-dependent jobs on
   this VM, where the surrogate exists.
2. **Scheduling and delivery are Muse crons.** The five jobs are Muse
   scheduled tasks with chat delivery. Fix: the job bodies now live in
   `scanner/jobs/`, and `scanner/run_job.sh` runs their deterministic
   steps. Scheduling becomes cron/launchd on the CLI machine, and
   reports go to a run log instead of chat (details in §5).

The **live 2h thesis watch is the one job to move last, or not at
all.** It can place real-money orders. The guardrails are coded in
`live_trade.py`, so the safety does not depend on which agent drives
it — but moving it changes the trust boundary (a new agent holding
prod keys with auto-trade authority, no approval cards, no chat
delivery). Recommended order: hybrid first, then migrate the
read-only jobs, then decide on the watch with live evidence (see §6).

## 1. What this project is

Agentic prediction-market experiments on Kalshi (plus Polymarket US as
a cross-venue check). Measure everything, write a thesis before every
trade, let the harness enforce the guardrails.

- Repo: `github.com/yellowchicken280/kalshi-lab` (private).
  Primary checkout on this VM: `~/workspace/kalshi`.
- Live auto-trading is ARMED (Vinny approved 2026-10-02). The 2h watch
  may place real-money orders on LIVE-ARMED theses, inside coded limits.
- Current state (2026-11-30): funnel 129 hypotheses → 124 TESTING →
  95 closed → 10 CONFIRMED → 5 theses → 0 armed → 0 traded.
  LIVE-ARMED: T-001, T-002, T-005, T-007, T-008, T-009. Live realized
  P&L all-time +$4.40. Open live positions: RSENATESEATS-27-B45 +7 @
  79c (HOLD, decided by Vinny Nov 21), KXUSCPIYEAR-29FEB01-T1.5 +5 @
  68.6c. T-003 (Kalshi↔PMUS pairs) is NOT armed. SPR-004 deadline:
  95% chance of ≥1 live trade by Sat Feb 27, 2027.
- Full rulebook: `scanner/methodology.md`. Read it before changing
  how anything operates. Standing decisions digest:
  `vault/projects/kalshi-lab.md`.

## 2. Layout that matters

```
kalshi_client.py            minimal signed Kalshi REST client (demo + prod, RSA-PSS)
scanner/
  methodology.md            the rulebook (hypothesis/thesis lifecycle, authority, risk)
  theses.md                 strategy ledger; LIVE-ARMED section is the single
                            source of truth for what may trade real money
  hypotheses.md             research ledger (TESTING → CONFIRMED / REJECTED / INCONCLUSIVE)
  sources.md                source registry (S-NNN)
  learnings.md              distilled lessons from dead hypotheses — read before drafting
  mechanisms.md             mechanism library with generalization slots
  catalysts.md              dated catalyst feed (next 4 weeks)
  family_scoreboard.md/.py  yield scoreboard by hypothesis family
  anomaly_screen.py         anomaly screen (FLAG / NOTE / INFO)
  live_trade.py             PROD-only harness (refuses demo). Coded guardrails.
  paper_trade.py            DEMO-only harness (refuses prod). The lab notebook.
  second_opinion.py         Gemini second opinion: red-team + fair values
  review_code.py            Gemini code review (every new code addition, before commit)
  gate_check.py             mechanical pre-arm gate check
  bayes_arm.py              probationary arming (skeptical prior N(0,3c))
  senate_model.py           Gaussian-copula Senate model (T-001 / T-002)
  kalshi_client.py          (repo root) — prod reads go through live_trade.client()
  shared_snapshot.py        one fetch of the quotable board, reused by watch + jobs
  nowcast_watch.py          Cleveland Fed CPI nowcast freshness check
  egress_ensure.sh          keeps the CA egress tunnel up (see §3)
  pmus_pairs.py / pair_trade.py / pair_discover.py / pair_review.py
                            Polymarket US pair screen, verify, discovery, review
  clv_tracker.py            Kalshi NFL moneylines vs devigged sportsbook consensus (T-008)
  calibration.py / kelly.py calibration ledger + paper-only Kelly log
  h105_morning_read.py      H-105 weather-whiplash morning read (ends Dec 18, 2026)
  results/                  gitignored. Journals (live_trades.jsonl,
                            paper_trades.jsonl), calibration.jsonl, watch logs,
                            snapshots, market_index.json. Current numbers live here.
  jobs/                     the five scheduled jobs, verbatim (see §5)
  jobs/README.md            how to run a job outside Muse
  run_job.sh                runner for a job's deterministic steps
gemini_logs/                full prompt/response record of every Gemini exchange
vault/                      portable agent context (profile, norms, project briefs)
                            — read vault/AGENTS.md first. No secrets ever.
```

Python: repo venv at `.venv` (`python3 -m venv .venv && .venv/bin/pip
install -r requirements.txt`; only `cryptography` + `requests`).
From the repo root use `.venv/bin/python`; from `scanner/` use
`../.venv/bin/python`. `polymarket_compare.py` uses a bare relative
`results/` path, so run it with cwd `scanner/`.

## 3. Secrets inventory (names and locations only — never values)

Nothing below is in the repo, in chat, or in memory. On a new machine
each item must be provisioned by Vinny (or copied from this VM by him,
never by an agent writing values into files).

| Secret | Location on this VM | Used by | Notes |
| --- | --- | --- | --- |
| Kalshi prod key | `~/.kalshi/prod-key.pem` + `prod-key.json` (chmod 600) | `live_trade.py`, prod reads | Revokable at Kalshi Settings → API Keys. If missing, the watch skips the live section silently. |
| Kalshi demo key | `~/.kalshi/demo-key.pem` | `paper_trade.py` | Demo-only by construction. |
| Odds API key | `~/.kalshi/odds_api_key` | `odds_compare.py`, `clv_tracker.py`, `catalysts.py` | 500 credits/month. Alert only if <100 remain. |
| Gemini API key | Muse Secure Vault, `custom.gemini` | `gemini_ask.py` via the surrogate | ~$10/month budget, tracked as an estimate in `gemini_logs/gemini_spend.json`; at ~$9 the wrapper switches to the Muse fallback. A CLI needs its own key — see §4. |
| Meta Model API key | Muse Secure Vault, `custom.meta-model-api` | `gemini_ask.py` fallback (Muse Spark) | Fallback is NOT an independent second opinion (same model family as the lab agent). Egress-blocked from this VM since Nov 21 (api.meta.ai unresolvable, proxy 403) — platform issue, not a key problem. |
| Polymarket US keys | `~/.polymarket_us/` (chmod 600) | `pmus_client.py` (`~/workspace/polymarket_us/`, not in git) | Ed25519 signing. 70% taker rebate on API straights Nov 21–Dec 31, 2026. Do NOT rotate again. |
| GCP service account | `~/.gcp/sa-key.json` (chmod 600) | `gcp_call.py`, `gcp_quota_watch.py`; project `gen-lang-client-0498532751` ("atssim") | Also owns the egress VM (below). |
| SSH key for egress VM | `~/.ssh/id_ed25519` | `scanner/egress_ensure.sh` / `egress_tunnel.sh` | Authorized on `kalshi-egress-1`. |

**CA egress (why it exists):** this VM egresses via a proxy pool with
rotating exit IPs. Kalshi keys category restrictions on the request's
state: Sports, Elections, Politics, Culture, Tech/Science, Mentions
403 when the session egresses "in Washington" (DC); Economics passes
from anywhere. The account is NOT restricted (Vinny is CA). Prod reads
for restricted categories route through a SOCKS tunnel to GCP instance
`kalshi-egress-1` (us-west2-a, static IP 34.102.110.135) on
127.0.0.1:11080. `egress_ensure.sh` is idempotent and self-heals after
VM replacements (which wipe /etc). Prod reads fail loud without the
tunnel by design — never work around a tunnel failure by reading prod
direct. Diagnose a "dead" tunnel with `curl --socks5-hostname` (plain
`--socks5` resolves locally to a dead synthetic IP and misleads).

## 4. The Gemini coupling and its fix

`second_opinion.py`, `review_code.py`, and `scoped_review.py` all
shell out to `gemini_ask.py` at the hardcoded path
`~/workspace/skills/gemini/bin/gemini_ask.py` (a second byte-identical
copy lives at `~/workspace/custom-connectors/custom.legacy-gemini/bin/`).
That script authenticates via Muse's `dynamic_credentials` surrogate
and never sees the raw key. A coding CLI on another machine has
neither the script nor the surrogate.

Minimum viable fix (needs a Gemini review before commit, per the lab
rule — it is not yet implemented):

1. Add a plain-key auth path to `gemini_ask.py`: if the
   `dynamic_credentials` import fails, or if `GEMINI_API_KEY` is set,
   attach `?key=$GEMINI_API_KEY` (or the `x-goog-api-key` header) to
   the `generativelanguage.googleapis.com` request instead of the
   surrogate. Keep the surrogate path first on this VM so nothing
   changes for Muse runs.
2. Make `GEMINI_ASK` overridable by env var in `second_opinion.py`
   and `review_code.py` (today it is a hardcoded path), falling back
   to the current path.
3. The CLI machine provisions its own Gemini API key (Vinny creates it
   in Google AI Studio, ~2 min; it goes in the CLI's own secure env,
   never in the repo). The ~$10/month budget ledger
   (`gemini_logs/gemini_spend.json`) is shared via git, so both agents
   see the same spend estimate.
4. Alternative without touching the script: the Vertex AI service
   account (`~/.gcp/sa-key.json`) can call Gemini through
   `GOOGLE_APPLICATION_CREDENTIALS`, but that is a bigger change to the
   call path — prefer the API-key patch.

Model routing (Vinny, 2026-11-25): Neon ($3/$15, AA 61) proposes
hypotheses and red-teams; Hydrogen ($1.50/$7.50, AA 51) does code
review, fair-value checks, and daily triage; Flash 3.8 ($0.75/$3.75
thru Dec 31, then $1.50/$7.50, AA 31) is the cheapest tier, currently
unused. Red-team default switched Carbon → Neon Dec 1, 2026.

## 5. The five jobs, outside Muse

Job procedures live in `scanner/jobs/` and are the single source of
truth since Nov 30, 2026 (Vinny's call): the Muse crons carry only a
pointer to the matching file and read it fresh every run, so
instruction updates landed in the repo take effect on the next run.
The runner is `scanner/run_job.sh`. Read `scanner/jobs/README.md`
first — it covers the translations for running a job outside Muse
(paths, chat reports → run log, memory log → repo-local run log,
absence file) and the rules that do not change.

| Job | Schedule | Runner does | Agent still does |
| --- | --- | --- | --- |
| `daily-scan` | daily 08:00 PT | index refresh, pair discovery, snapshot, scan, linkcheck, Senate model, odds + polymarket checks | read summaries, apply the report triggers |
| `hypothesis-daily` | daily 08:46 PT | catalysts refresh, tennis CLV, scoreboard, anomaly screen | verdicts, pitches, triage, Neon proposals + red-team, pair review, source proposals |
| `h105-morning-read` | daily 05:45 PT | the read + commit of its two result files | gate-met decision (never arm/place anything from this job) |
| `thesis-watch` | every 2h at :12 PT | nowcast check, egress ensure, snapshot, PMUS screen | trigger evaluation, position management, any live order |
| `gemini-redteam-weekly` | weekly Mon 09:00 PT | list changed theses/rows | red-team calls, fair-value calls, verdict reporting |

Scheduling outside Muse: cron on Linux, launchd on macOS, or manual
`run_job.sh` invocations. The jobs are idempotent-ish (reads append
rows; the watch refuses duplicate orders through the harness), but do
not run two copies of the same job concurrently — the journals are
append-only JSONL with no locking.

Reporting outside Muse: "Report to the chat ONLY if …" becomes a
report in `scanner/results/run-log-YYYY-MM-DD.md` plus surfacing to
Vinny through the agent's own channel. The report conditions do not
change. Silence is still the default on a quiet run.

## 6. Migration plan (recommended order)

1. **Hybrid (now, no migration).** CLI does code work on a branch;
   Muse keeps running all five jobs. Branch rules: `git fetch` before
   branching; push to a branch, never main; Muse + Gemini review the
   diff on this VM before merge. Guardrail/money-path changes need
   Vinny's call. Agents report STARTED / BLOCKED / FINISHED in
   `AGENT_STATUS.md` at the repo root, read first every run.
   This is the default if nothing else is decided.
2. **Move the read-only jobs.** Daily scan, H-105 read, red-team
   weekly, then hypothesis-daily — in that order (increasing judgment
   content). Run each under the CLI for a week while Muse still runs
   it, compare run logs, then cut over one job at a time. The scan
   needs no keys at all; the H-105 read needs none either.
3. **Decide on the watch separately.** It is the only job that moves
   real money. Before moving it: the CLI machine must have prod keys
   + the egress tunnel working + the Gemini patch (§4) + a week of
   shadow runs (watch in dry-run, compare its would-be orders against
   Muse's). Vinny decides; do not move it unilaterally.
4. **Decommission Muse crons only after cutover.** Never run the same
   job from two schedulers at once.

## 7. Non-negotiables (for any agent, any runner)

- Two books, never mixed: `live_trade.py` is prod-only,
  `paper_trade.py` is demo-only, by construction.
- Live orders only on LIVE-ARMED theses, only through the harness,
  inside coded guardrails (2026-10-21 sizing reset): a position's max
  loss ≤ max(5% of the venue's portfolio, $5); positions sharing a
  factor (settlement driver + direction, `scanner/factors.json`)
  aggregate into ONE bucket at the same cap; probationary cap
  max(2.5%, $2.50). Daily realized-loss kill at max($10, 10% of the
  venue's portfolio). Kill switch at `~/.kalshi/kill_switch` halts
  both books. Never widen limits or touch the kill switch without Vinny.
- Every order needs a written thesis; every thesis states edge,
  trigger, invalidation. No thesis, no trade.
- Auto mode takes marketable fills only — never rest blind on a thin
  book. Resting orders only under a written quoting plan.
- Every new code addition gets a Gemini review via
  `scanner/review_code.py` BEFORE commit. BLOCKERs must be fixed.
  Doc/registry edits commit directly.
- Keys never enter chat, memory, logs, or the repo. No certification
  or compliance training completed under Vinny's name. Anything sent,
  filed, or posted under his name needs his explicit approval of the
  exact text first.
- Fix-first (Vinny, 2026-11-21): on an infrastructure failure, one
  bounded repair attempt first; record only after it fails, with the
  diagnosis and what was tried. Red-team verdicts and gate refusals
  are results, never retried until green.
- Absence-of-evidence discipline: when an apparent absence contradicts
  a strong prior, exhaust mundane explanations first (snapshot
  cutoffs, slug/date variants, pagination) before concluding the thing
  is really missing.
- Market existence: `scanner/market_find.py` on a fresh index is the
  only sanctioned check. Never claim a market does not exist from a
  hand-built registry or a search endpoint.

## 8. Gotchas already paid for (do not re-learn)

- `KalshiClient()` defaults to `env="demo"` — thin-leg books read
  EMPTY on demo even when the prod book is quoted. Live watch quote
  reads must go through `live_trade.client()` (prod).
- Orderbook shape: `get_orderbook(t)` returns YES/NO **bids** sorted
  ascending (best bid = LAST element). YES ask = 1 − best NO bid.
  Spreads printing 20c+ mean the parse is wrong.
- `series_ticker=` probes need the BASE series name
  (`KXCPI`, `RSENATESEATS`); event-level suffixes return empty.
- Cursor pagination on unfiltered `/markets` is NOT a reliable full
  enumeration. Discovery is on-demand only; never run `discover.py`
  in a job.
- Repeated `get_market(t)` calls in a loop can return dicts missing
  price fields — the orderbook read is the reliable path. Pace
  orderbook reads; sleep BEFORE the first call, not just between them
  (429 burst-limit, Nov 23).
- bCourses/Canvas submission status can lie (Gradescope is the ground
  truth for Physics 105) — unrelated to trading, but the same
  verify-before-nudging instinct applies everywhere in this repo.
- `git commit` takes the whole index. Check `git status` first;
  commit only your own files. `scanner/results/` is gitignored —
  result files the job says to commit need `git add -f`.
- Review verdicts: read the transcript in `gemini_logs/` before
  reporting ANY review verdict — stdout has contradicted the
  transcript twice.
- Verify red-team EXIT premises against live books before reporting
  or acting (Nov 9 / Nov 16 precedent: both weeks' EXITs were wrong).
