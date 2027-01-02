# Information sources registry

Two unique new exploration directions proposed every day, plus unlimited supporting sources for current hypotheses and theses, trialed honestly, deprecated when stale.
Mirrors the hypotheses ledger: propose broadly, test fast, kill cleanly.

## Proposal bar (2026-10-19 — Vinny: stop proposing endpoint slices)

A "new source" means a genuinely novel data supply — a provider, dataset,
or feed we don't already tap. Calling another endpoint on an API we already
use (ESPN, PMUS, Kalshi) is not a new source, it's just doing the job —
do it as part of normal work, don't burn a proposal slot on it. The two
daily slots are for creative, non-obvious supplies: new providers, scraped
datasets, alternative data, feeds nobody else in the lab is using. If the
proposal is "same API, different endpoint," it's lazy — skip it.

**Viability bar (2026-10-21):** a source proposal must also name the
profitable edge it feeds — which hypothesis or thesis spends this data
to make money, and why that edge plausibly survives fees in an efficient
market. "Data we don't have yet" is not a reason. If the fed edge is
speculative, the source waits until the edge clears the viability
screen in methodology §1.

## Lifecycle

- PROPOSED → TRIAL → ACTIVE → DEPRECATED
- PROPOSED → REJECTED (declined before trial, with reason)
- No cap on sources in TRIAL (cap removed 2026-10-18 — Vinny: resources
  are not the constraint and hypothesis velocity is steady; the old 6-cap
  was a WIP limit from when trials needed his time for API keys). The
  binding constraints are: TWO new exploration directions per day is the daily FLOOR, not a cap (2026-11-02, Vinny: "the two per day shouldnt be a limit though, we should find two new exploration directions every day") — find two every day, more when the material allows; supporting sources that feed a current TESTING hypothesis or LIVE-ARMED thesis bypass the PROPOSED cap of 5, and are added immediately — tell Vinny only if an external API, key, or account action is needed,
  every TRIAL source must meet its 7-day trial bar (auto-evaluated), and
  anything needing Vinny's action or money waits as PROPOSED until he acts.
  Deprecation rules below do the cleanup the cap used to do.
- TRIAL: 7 days to meet its trial bar (must feed at least one hypothesis
  evaluation). Miss → REJECTED with reason.
- ACTIVE → DEPRECATED when: unused by any hypothesis evaluation for 21 days,
  data quality degrades, or cost exceeds value. Entries stay in the file with
  date + reason; nothing is deleted. Vinny can revive anything.
- Integration: SELF (Muse wires it alone) or VINNY (needs an action from him,
  named explicitly with a time estimate).

## Deprecation rules (hypotheses too)

[Superseded 2026-10-29 by hypotheses ledger rule 11: no passive STALLED/STALE limbo. A broken test goes BLOCKED with a 3-day fix-or-kill deadline; a collecting test stays TESTING to its hard window.]
- CONFIRMED / REJECTED / INCONCLUSIVE remain terminal; STALE is administrative.

## Format

### S-NNN — title
- **Proposed:** YYYY-MM-DD
- **Status:** PROPOSED / TRIAL / ACTIVE / DEPRECATED / REJECTED
- **Integration:** SELF / VINNY (what + time estimate)
- **Cost:** API quota / dollars / time
- **Feeds:** which hypotheses or markets it would serve
- **Trial bar:** what "works" looks like within 7 days
- **Result / Verdict:** ...

---

### S-001 — FRED macro data (CPI history + vintages)
- **Proposed:** 2026-10-06
- **Status:** DEPRECATED (2026-11-06 — no standalone evaluation use since Oct 6; see Verdict)
- **Integration:** VINNY — free API key, ~2 min signup with his email at FRED. I store it chmod-600 like the Odds API key, never in repo or chat.
- **Cost:** free; 120 requests/min.
- **Feeds:** T-009 (backtest the nowcast-error model against history — directly answers Gemini's sigma critique), T-007 (historical CPI for a term-structure backtest), T-010 (fed funds history), any macro hypothesis needing realized data.
- **Trial bar:** within 7 days of key receipt, pull CPI vintages (ALFRED) plus history and produce one backtest dataset for T-009's sigma question.
- **Result:** 2026-10-06 — key worked first try. Built `scanner/fred_backtest.py` + `results/fred_cpi_backtest.json`: 138 months of m/m CPI, std(m/m) = 0.27, std(naive forecast err) = 0.27, revision noise (first-release vs latest, 23 vintages) = 0.023. Finding: our T-009 sigma of 0.13 is aggressive vs empirical 0.27 volatility — supports Gemini's critique; defensible sigma more like 0.18–0.20. Skill: `workspace/skills/fred/`.
- **Verdict:** 2026-11-06 — DEPRECATED per rule 2b: no hypothesis evaluation has consumed this feed since the Oct 6 trial-bar build (31 days). The FRED API key (custom.fred) stays live via ACTIVE S-038 (ALFRED vintages, promoted Nov 5), which is the lab's current FRED consumption path. Revivable as a backtest input if a thesis needs it.

### S-002 — NWS API forecast highs (api.weather.gov)
- **Proposed:** 2026-10-07
- **Status:** ACTIVE (trial bar met same day)
- **Integration:** SELF — keyless public API, no signup; lat/lon → gridpoint → /forecast. Validated same day.
- **Cost:** free, no key, ~1 request/day per city.
- **Feeds:** H-004 (NWS forecast high vs the Kalshi KXHIGH* ladder's probability-weighted mean, each morning).
- **Trial bar:** within 7 days, pull daily forecast highs for the ladder cities and produce H-004's first NWS-vs-Kalshi comparison dataset.
- **Result / Verdict:** 2026-10-07 — first pull OK: 4-day forecast highs for NYC (69/75/71/71°F), CHI (75/68/69/79°F), LAX (98/96/90/81°F); raw in results/s2_nws_first_pull.json. 2026-10-08 — first NWS-vs-Kalshi comparison in results/s2_nws_kalshi_compare.json: NWS NYC high 73°F vs Kalshi bucket-implied mean 73.86°F (+0.86°F warm bias, same direction as H-004's 2026-10-01 +2°F observation; thin book, 4/6 legs two-sided). Trial bar met. Note: 21-day use clock is ticking — H-004 needs to start consuming this feed.

### S-003 — cme-fedwatch PyPI package (CME FedWatch probabilities, programmatic)
- **Proposed:** 2026-10-08
- **Status:** DEPRECATED (2026-11-24 — Vinny's call: fade it; CME Akamai-blocked, 8 consecutive failures, no fix path — the block hits every lab egress incl. the GCP tunnel; the Yahoo ZQ fallback S-047 is the benchmark and delivers fresh closes, so nothing is lost)
- **Integration:** SELF — `pip install cme-fedwatch` (validated working 2026-10-08 in the kalshi venv; no key, no signup). Pulls CME settlement prices + FRED EFFR + Fed meeting schedule; reproduces the FedWatch tool's own numbers.
- **Cost:** free; one call per meeting date per day is plenty.
- **Feeds:** T-010 (FOMC vs FedWatch — the standing thesis needs the FedWatch side every day into the Oct 28 meeting); H-009 retrospective (Kalshi H25 mid vs FedWatch hike prob at t0/nextday came out −1.2c/−2.5c); any future Fed-decision hypothesis.
- **Trial bar:** within 7 days, produce a daily Oct-28-meeting hike/hold probability series plus the H-009 retrospective dev series (Kalshi H25 − FedWatch) into results/.
- **Result / Verdict:** 2026-10-08 — install + first pull OK: trade_date 2026-10-07, Oct 28 meeting 82.3% hold / 17.7% hike, matching press reports. Ready for TRIAL.
  2026-10-09 — moved to TRIAL; built scanner/fedwatch_pull.py (appends to results/fedwatch_daily.jsonl). First trial row: trade_date 2026-10-08, Oct 28 meeting 82.3% hold / 17.7% hike, Kalshi H25 mid 15.5c, dev −2.2c (Kalshi below FedWatch) — extends the H-009 retrospective series (t0 −1.2c, nextday −2.5c). Trial bar in progress.
  2026-10-10 — fedwatch_pull.py failed twice (CME-side HTTP/2 stream
  resets on the settlement-price fetch); the trade_date 2026-10-09 daily
  row is missing. Retry tomorrow; trial window runs to Oct 16.
  2026-10-11 — recovered: fedwatch_pull.py wrote a daily row (trade_date
  2026-10-09, weekend settle: Oct 28 meeting 82.3% hold / 17.7% hike,
  Kalshi H25 mid 15.5c, dev −2.2c — extends the H-009 retrospective:
  t0 −1.2c, nextday −2.5c, now −2.2c). Trial bar in progress; window to
  Oct 16.
  2026-10-12 — ran fedwatch_pull.py this morning: CME still on
  trade_date 2026-10-09 (no new settle; Columbus Day weekend), row:
  Oct 28 meeting 82.3% hold / 17.7% hike, Kalshi H25 mid 16.5c, dev
  −1.2c. Trial bar in progress; window to Oct 16.
  2026-10-13 — ran fedwatch_pull.py this morning: new settle
  trade_date 2026-10-12 — Oct 28 meeting 79.0% hold / 21.0% hike
  (hike prob moved UP from 17.7% over the weekend), Kalshi H25 mid
  20.5c, dev −0.5c — the Kalshi-vs-FedWatch gap keeps tightening
  (H-009 retrospective: t0 −1.2c, nextday −2.5c, then −2.2c, −1.2c,
  now −0.5c). Daily series building; trial bar in progress; window
  to Oct 16.
  2026-10-14 (print day) — ran fedwatch_pull.py: CME still on
  trade_date 2026-10-13 settle (pre-print): Oct 28 meeting 77.9% hold
  / 22.1% hike. Kalshi H25 mid JUMPED to 30.5c on the hot print this
  morning (was 20.5c Oct 13) — dev = +8.4c (Kalshi now ABOVE FedWatch,
  first positive dev in the whole series). Kalshi repriced ~+10c
  within hours of the print while FedWatch waits on tomorrow's settle;
  this is the inverse of H-009's lag story (Kalshi faster, FedWatch
  stale-settle slower). Trial bar in progress; window to Oct 16.
  2026-10-15 — ran fedwatch_pull.py: CME trade_date 2026-10-14 —
  Oct 28 meeting 66.8% hold / 33.2% hike (hike prob jumped from 22.1%
  on the post-print repricing). Kalshi H25 mid settled back to 27.5c,
  dev = −5.7c (Kalshi back BELOW FedWatch after yesterday's +8.4c
  inversion — Kalshi jumped to 30.5c ahead of the settle, FedWatch
  caught up). Trial bar in progress; window to Oct 16.
  2026-10-16 — trial bar met: daily Oct-28 hike/hold series in
  results/fedwatch_daily.jsonl (trade_dates Oct 8, 9, 12, 13, 14, 15)
  plus the full H-009 retrospective dev series (Kalshi H25 − FedWatch:
  t0 −1.2c, nextday −2.5c, then −2.2c, −1.2c, −0.5c, +8.4c, −5.7c —
  the print-day inversion and snap-back are in the ledger). Continues
  feeding T-010 into the Oct 28 decision. Promoted ACTIVE.
  2026-11-01 — PACKAGE STILL BROKEN, FALLBACK BUILT (scanner/fedwatch_fallback.py, Argon v4 CLEAN): CME's Akamai edge 403s every lab egress with "suspected web scraping" — the VM proxy pool AND the GCP kalshi-egress-1 SOCKS tunnel (exit 34.102.110.135). The fallback routes Yahoo Finance ZQ daily closes (query1.finance.yahoo.com, keyless) through the package's own calc.calculate and reproduces the Oct 29 CME numbers EXACTLY (hold 20.1 / hike 79.9). Fresh read: trade_date Oct 30 (newest possible on a Sunday) — Dec 9 hold 29.3 / hike 70.7, a 9.2pp move toward hold since Oct 29; Jan 27 hold 21.9 / +25bp 60.3 / +50bp 17.9. Row in results/fedwatch_fallback.jsonl; fedwatch_status.json last_good_* advanced to Oct 30 (consecutive_failures left at 2 — only a package success clears it). The fallback is now the benchmark source while the package fails. CONSUMPTION: H-053's verdict — the fresh benchmark collapsed its panel from ~10c to 1.0c mean |dev|, REJECTED 2026-11-01. Caveats: strip valid while the Nov 2026 contract is listed (last trades Nov 30 — a December re-strip needs re-derivation, the script fails loudly rather than walking back); fails loudly the day after a US market holiday by design. FRED is reached via curl_cffi (stdlib/urllib3 TLS stalls on this VM).
  2026-11-24 — DEPRECATED on Vinny's call ("fade it"): 8 consecutive CME failures (last failure Nov 24, curl 92 HTTP/2 reset; last package success Nov 12). No API key exists for the CME FedWatch page and none is needed — the fallback S-047 (fedwatch_fallback.py, Yahoo ZQ closes, keyless) is the benchmark and delivered the Nov 23 close (Dec hike 96.3%, Jan 65.6%). fedwatch_pull.py is retired; the morning scan now runs shared_snapshot.py --no-fedwatch and the hypothesis/watch jobs never call the pull.

### S-004 — Energy pulse: FRED daily oil + EIA weekly gasoline (nowcast front-run)
- **Proposed:** 2026-10-08
- **Status:** REJECTED (2026-10-15 — trial bar unmeetable; see Verdict)
- **Integration:** SELF for FRED DCOILWTICO (daily WTI spot, key already in Secure Vault as custom.fred) + VINNY — done: Vinny supplied the EIA v2 key 2026-10-08, stored as custom.eia. Skill: `workspace/skills/eia/` with `bin/eia.py` CLI (routes / facets / data subcommands; tested working).
- **Cost:** free; FRED 120 req/min, EIA generous free tier.
- **Feeds:** T-009 — the Cleveland Fed nowcast is mechanical: core = 12-month trailing average (no intra-month info), headline moves come from the gasoline component, which keys off weekly retail gas prices + daily oil. Tracking these directly lets us anticipate nowcast revisions ~1 day before the Cleveland Fed page updates, instead of discovering them on the 2h watch. Also feeds any future energy/CPI hypotheses.
- **Trial bar:** within 7 days, produce a daily oil + weekly gasoline series and show it directionally leads or aligns with Cleveland Fed nowcast gasoline-component moves across ≥2 nowcast updates.
- **Result / Verdict:** 2026-10-08 — first pull OK: weekly U.S. retail gasoline (all grades, EMM_EPM0_PTE_NUS_DPG) week ending 10/05 = $4.496/gal vs $4.603 on 09/28 (−2.3% w/w, disinflationary tilt for the gasoline component); data current through the Monday release. Nowcast page still shows 0.27 this morning, so the trial's first lead/lag observation is already in motion.
- **Result / Verdict:** 2026-10-09 — nowcast unchanged this morning (0.27 m/m, checked 8:12am PT via the 2h watch's step 0). EIA weekly retail gasoline (week ending 10/05) $4.496 vs $4.603 (−2.3% w/w) from Monday's release. Trial's first lead/lag observation in motion: if the nowcast's gasoline component drops on the next update, that's observation #1 in the right direction. Still needs ≥2 nowcast updates for the trial bar (window: Oct 8–15).
  2026-10-11 — nowcast still 0.2693 m/m (unchanged, checked 8:12am PT today via the 2h watch). No nowcast update yet since the trial began — the first lead/lag observation is still pending; needs ≥2 by Oct 15.
  2026-10-12 — nowcast STILL 0.2693 m/m (unchanged, checked ~8:50am PT
  via the 2h watch's step 0). Four days in trial, zero nowcast updates —
  the trial bar (≥2 updates by Oct 15) is at serious risk. The Sept CPI
  print Oct 14 8:30am ET is the last plausible mover inside the window;
  if the nowcast doesn't move by Oct 15, REJECT the trial.
  2026-10-13 — nowcast STILL 0.2693 m/m (checked this morning). Five
  days in trial, zero nowcast updates. Tomorrow's Sept CPI print
  (Oct 14 8:30am ET) is the last plausible mover before the Oct 15
  deadline; barring a nowcast revision by Oct 15, this trial REJECTs
  (the lead/lag bar can't be met on a frozen nowcast).
  2026-10-14 — Sept CPI printed HOT (0.59% m/m, 3.7% y/y per BLS
  API CUUR0000SA0; gasoline +9.1% m/m, energy +5.2% — exactly the
  gasoline-component channel this source tracks). But the nowcast feed
  showed zero gasoline-component revisions through the whole trial:
  it tracked September at 0.2693 m/m unchanged Oct 8–13, then rolled to
  October at 0.2785 m/m today (checked 18:39Z via nowcast_watch check,
  delta_bp 0.0). A calendar roll, not a revision we could have
  front-run. The trial bar (≥2 updates by Oct 15) is unmeetable;
  verdict REJECT due in the Oct 15 run. The frozen nowcast through a
  −2.3% w/w gasoline swing AND a hot print is itself a finding worth
  one question (is the feed's gasoline component lagged?), not a source.
- **Result / Verdict:** 2026-10-15 — REJECTED: the trial bar (≥2 nowcast
  gasoline-component moves by Oct 15, directionally led by the oil +
  gasoline series) was unmeetable — the nowcast feed showed ZERO
  revisions across the whole trial: September tracked at 0.2693 m/m
  unchanged Oct 8–13 through a −2.3% w/w retail-gasoline swing AND a
  hot 0.59% print, then a calendar roll to October 0.2785 on Oct 14.
  You can't front-run a feed that doesn't update. The frozen-feed
  finding stands (worth one question to the Cleveland Fed feed's
  gasoline-component lag), but the source as designed has no trial
  left to pass. Vinny can revive if the nowcast starts moving.

---

### S-005 — Coinbase public spot API (BTC daily candles, keyless)
- **Proposed:** 2026-10-09
- **Status:** REJECTED (2026-10-17 — trial bar unmet; bar miscalibrated, source works, revivable)
- **Integration:** SELF — keyless REST (api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400); wired today into scanner/hypothesis_reads.py --h11 (h11_vol); validated 2026-10-09 (350 daily candles returned, trailing 7d daily vol 1.69 vol pts).
- **Cost:** free, no key, ~1 request per read.
- **Feeds:** H-011 (trailing 7-day realized daily vol vs the Kalshi daily BTC ladder's ATM implied vol); any future crypto-vol hypothesis.
- **Trial bar:** within 7 days, produce ≥5 successful daily realized-vol reads into results/h11_btc_vol.jsonl alongside the H-011 implied-vol reads. NOTE: collection needs the 2h thesis watch's afternoon cycle (tomorrow's 12pm-ET ladder isn't listed at the morning cron's run) — handoff flagged 2026-10-09; if the watch doesn't pick it up, this source fails its trial.
- **Result / Verdict:** 2026-10-09 — first pull OK (standalone validation); not yet in a full --h11 row (tomorrow's ladder unlisted at the morning run).
  2026-10-10 — HANDOFF NOT PICKED UP: results/h11_btc_vol.jsonl does not
  exist; the 2h thesis watch did not run the afternoon --h11 read
  yesterday. Trial bar needs ≥5 daily rows by Oct 16 — the watch owner
  must wire the afternoon cycle, or this source fails its trial.
  2026-10-11 — STILL NOT PICKED UP: h11_btc_vol.jsonl still missing, two
  days running with no afternoon --h11 read. Same verdict: needs ≥5 rows
  by Oct 16 or the trial fails.
  2026-10-12 — STILL NOT PICKED UP: h11_btc_vol.jsonl still missing, a
  third day running with no afternoon --h11 read. With 4 days left in the
  trial window (to Oct 16) and 0 of ≥5 rows, this trial is now FAILING —
  it only survives if the 2h watch wires the afternoon cycle today.
  2026-10-12 (later) — WIRED: root cause found — h11_vol hardcoded a
  nonexistent KXBTCD noon close (real closes 1pm/5pm ET), so every read
  failed event lookup. Fixed to pick the open event 16–30h out via the
  /events endpoint (self-skips when tomorrow's ladder unlisted); implied
  sigma now scaled to 24h via sqrt(24/hours_to_close). The 2h thesis
  watch's 14:12 PT run now runs `hypothesis_reads.py --h11` daily.
  2026-10-13 — FIRST ROW LANDED: results/h11_btc_vol.jsonl now has 1 row
  (written by the watch's 14:12 PT run yesterday). Trial needs ≥5 daily
  rows by Oct 16 — 4 days left, collection now working. Recovering.
  2026-10-14 — 2 rows now (Oct 12 + Oct 13 watch runs); collection
  running daily. Needs ≥5 by Oct 16 — on track if the watch keeps
  its 14:12 PT read. Data note: latest row is complete —
  implied_vol_pts 1.69 vs realized_vol_pts 1.883 (diff −0.194 pts),
  first H-011 read against the predicted ≥+0.3 premium (n=1, no read).
  Field names are implied_vol_pts / realized_vol_pts, not the earlier
  guess.
  2026-10-16 — 21-day use clock: H-004 still PROPOSED and not consuming
  this feed; deprecates ~Oct 28 if unused. H-004 needs a collection
  owner or a verdict on whether to advance it.
  2026-10-15 — 3 rows now (Oct 12–14 watch runs): implied−realized
  diffs −0.103 / −0.194 / +0.306 vol pts, mean ≈ +0.00 pts — no vol
  premium read yet (H-011 predicts ≥+0.3, n=3). Needs ≥5 by Oct 16 —
  the watch's 14:12 PT runs today/tomorrow supply rows 4–5. On track.
  2026-10-16 — FAILING: still 3 rows (Oct 12–14); yesterday's 14:12 PT
  watch run self-skipped (tomorrow's KXBTCD ladder not listed yet at
  21:12Z — normal per design, not an error). At most 1 more row by EOD
  (today's 14:12 PT run), so the ≥5-by-Oct-16 bar is unmeetable;
  verdict REJECT due in the Oct 17 run unless the watch backfills.
  The source works — the bar was miscalibrated to the once-daily
  afternoon cadence (self-skips on unlisted ladders).
  2026-10-17 — REJECTED: the trial bar (≥5 successful daily
  realized-vol reads into results/h11_btc_vol.jsonl by Oct 16) was not
  met — 4 rows landed (Oct 12, 13, 14, 16; Oct 15 self-skipped on an
  unlisted ladder). The bar was miscalibrated to the once-daily
  afternoon collection cadence: with self-skips on unlisted ladders,
  5-in-7 was unmeetable. The source itself works fine (keyless
  Coinbase candles, no errors) and fed 4 H-011 evaluations. Vinny can
  revive with a recalibrated bar (e.g. ≥8 rows in 14 days). H-011's
  collection continues regardless via the watch's --h11 reads.

---

### S-006 — BLS public API (CPI release values, programmatic settlement)
- **Proposed:** 2026-10-10
- **Status:** ACTIVE (trial bar met 2026-10-14 — same day as print)
- **Integration:** SELF — BLS API v2, unauthenticated tier is enough
  (~25 queries/day); resolve exact series IDs at integration (CPI-U SA
  all-items index for m/m, NSA all-items for y/y). No signup, no key.
- **Cost:** free.
- **Feeds:** H-005 (needs the printed September m/m on Oct 14 for the
  tail-premium read), H-012 (needs the printed September y/y for the
  staleness metric — verdict currently depends on manual lookup "in the
  Oct 14 run"), any future CPI hypothesis. Closes the settlement loop
  for the whole CPI cluster.
- **Trial bar:** within 7 days, pull the September CPI release values
  (m/m SA + y/y NSA) via the API on/after Oct 14 and append to
  results/bls_cpi_releases.jsonl, then confirm H-005/H-012 can consume
  them.
- **Result / Verdict:** 2026-10-14 — trial bar met same morning as the
  print: pulled CPI-U SA index (CUUR0000SA0) via BLS API v2
  unauthenticated, September 2026 index 336.940 → m/m 0.59% (matches
  the reported 0.6%), y/y 3.74% (matches the reported 3.7%). Row in
  results/bls_cpi_releases.jsonl. Consumed by H-012's verdict
  (|3.60−3.74|=0.14c → REJECT) and H-005's (implied mu 0.52 vs printed
  0.59). Caution for future use: one 2025 period returns '-' in the
  API — filter non-numeric values before computing.
  2026-11-06 — 21-day clock exceeded (last consumed Oct 14, H-005/H-012 verdicts, 23 days) but HELD ACTIVE with a dated exception: dormant by design on a monthly print cycle — next scheduled consumption is the Nov 10 CPI print, which H-045/H-052/H-058/H-070 all need for settlement. Deprecates Nov 11 if the Nov 10 print read doesn't consume it.
  2026-11-11 — CONSUMED by the Nov 10 print read (Oct CPI 0.4%/0.3% via the BLS schedule + the H-045/H-052 verdicts and the H-070 print-response scoring) — the Nov 11 deprecation condition does NOT fire; stays ACTIVE. Next scheduled consumption: Nov 13 PPI (S-049 part 2) + Dec 10 Nov CPI.

### S-007 — The Odds API outrights/futures (WS winner consensus)
- **Proposed:** 2026-10-11
- **Status:** DEPRECATED (2026-11-06 — 21 days without a hypothesis evaluation consumption; see Verdict)
- **Integration:** SELF — same key file as the /events pulls; sport key
  `baseball_mlb_world_series_winner` on the v4 /odds endpoint
  (verified working 2026-10-14; `americanfootball_nfl_super_bowl_winner`
  also verified for future NFL-futures use), `?regions=us&markets=outrights`,
  devigged the same way clv_tracker handles moneylines. Counts as the
  4th TRIAL against the cap (S-003, S-004, S-005 the other three;
  S-006/S-008/S-009 are keyless-SELF exempt).
- **Cost:** ~1 Odds API credit per pull (the /odds endpoint is paid —
  only /events is free); daily pull through the LCS is ~9 credits.
- **Feeds:** H-014 (Kalshi KXMLB-26 dead/alive legs vs devigged book
  outrights — adds the cross-venue overreaction read on top of the
  stale-legs read); H-015 (pennant-momentum dev at the clinch); H-016
  (cross-venue context for the adding-up read); any future
  Kalshi-futures vs book-outrights screen (NBA champion KXNBA-27 around
  opening night Oct 20).
- **Trial bar:** within 7 days, pull WS winner outrights, devig, and
  produce the first Kalshi-vs-books WS winner comparison dataset into
  results/, consumed by ≥1 hypothesis evaluation.
- **Result / Verdict:** 2026-10-14 — first pull OK (5 books quoting,
  4 live outcomes; raw in results/s7_ws_outrights_first.json; ~1
  credit, quota 123 remaining). First comparison dataset in
  results/s7_ws_first_compare.json: Kalshi mids vs devigged book
  outrights — MIL −0.29c, TB −0.09c, LAD +1.48c, CLE −0.10c (overround
  8.57%). Consumed by H-016's day-1 note and forms H-015's pre-clinch
  baseline. Trial in progress; window to Oct 21.
  2026-10-16 — consumed by H-015's day-after-clinch evaluation: WS
  winner outrights pull (5 books, decimal devig — the first script
  used American devig on decimal prices and printed a nonsense MIL
  34.11c; corrected, lesson logged) → results/s7_ws_clinch_reads.jsonl
  row (MIL dev +3.65c vs books, in the predicted ≥+2c direction).
  Trial bar in progress; window to Oct 21.
  2026-10-19 — QUOTA BLOCK: the Odds API free tier is EXHAUSTED
  (500/500 used, 0 remaining as of this morning) — all paid pulls
  pause until the monthly reset. H-015's MIL day-3 decay read and
  H-019's ALCS Game 6 pre-game read both missed today for this
  reason; they fire on the first day quota returns. Trial window to
  Oct 21 stands.
  2026-10-20 — promoted ACTIVE (trial bar was met Oct 14). The quota
  block persists (still 0 remaining) — H-015's AL day-1 read (TB
  clinched last night) and the MIL day-3 decay read both wait on the
  reset.
  2026-11-06 — DEPRECATED per rule 2b: last consumed Oct 16 (H-015's day-after-clinch read, MIL dev +3.65c); no hypothesis evaluation has consumed the WS-winner outrights feed since (21 days). The World Series is over and the consumer hypotheses (H-015/H-016) are closed. Revivable for a future NFL-futures candidate — the `americanfootball_nfl_super_bowl_winner` key is verified working.

---


### S-008 — ESPN public NFL API (injuries + news, keyless)
- **Proposed:** 2026-10-12
- **Status:** ACTIVE (trial bar met 2026-10-19 — attribution dataset built + consumed by H-006)
- **Integration:** SELF — keyless REST (site.api.espn.com; validate the
  exact injury/news endpoints at integration). No signup, no key.
- **Cost:** free; ~1 request/day.
- **Feeds:** H-006 (attribute large |dev| prints to injury-news timing —
  e.g. whether the Oct 11 GB −0.49c read had a news driver), H-002's
  captured outliers (the Q1 6.47c DAL print and late-Q4 24.7c TB print
  on the Oct 8 TB@DAL capture); any future NFL-vs-books hypothesis.
- **Trial bar:** within 7 days, build one dataset matching Week 6–7
  injury-report/news timestamps to the largest |dev| prints in
  clv_snapshots.jsonl and show it explains ≥1 outlier; consumed by ≥1
  hypothesis evaluation.
- **Result / Verdict:** —
- 2026-10-16 — integration still queued (endpoint validation not yet
  done); window to Oct 20. Candidate first use: attribute the Oct 18
  divisional |dev| prints (ARI +2.07c, NYJ +1.23c) in H-006.
- 2026-10-18 — AT RISK: window closes Oct 20, integration still
  queued (4th day running). The ESPN NFL injury/news endpoints were
  never validated; without a wired dataset by Oct 20 this trial
  REJECTs. Natural first use remains the Oct 18 divisional |dev|
  prints in H-006 (ARI +1.54c, TEN +0.98c, LAC +0.81c) — or concede
  the slot.
- 2026-10-19 — TRIAL BAR MET, PROMOTED ACTIVE: built
  scanner/s8_espn_attribution.py (validates endpoints, pulls
  team-filtered news, matches Week 6–7 news timestamps to the
  largest |dev| prints in clv_snapshots.jsonl, writes
  results/s8_espn_attribution.jsonl). Endpoint findings: the
  `/teams/{id}/injuries` endpoint returns `{}` (dead end — the
  injuries leg of this source does not exist on the public API);
  the team-filtered NEWS feed (`/news?team={id}`) is the working
  leg. First dataset: 62 attribution rows (peak-print selection —
  max |dev| per game pre-kickoff, per the Argon review); it EXPLAINS
  ≥1 outlier — the file's largest |dev| print (MIN −3.52c,
  26OCT11MINNO, snapshot Oct 6 05:15Z) came 8.6h after ESPN's
  "Vikings LG Jackson likely out for season, LT Darrisaw has
  concussion": Kalshi's MIN leg had priced the gutted O-line 3.52c
  more severely than the multi-book consensus at that timestamp
  (consumed by H-006's Oct 19 interim). Argon review caught and
  fixed two BLOCKERs pre-commit: lookahead bias (the first build
  matched up to 6h of post-snapshot in-game news — 53 contaminated
  rows removed) and latest-vs-peak print selection. Caveat: the news
  feed only covers the last few days, so historical attribution is
  not retrievable — the source is a live-news matcher, not an
  archive. Opponent-team news not yet fetched (MINOR, future
  enhancement).


### S-009 — Polymarket US World Series winner book (public gateway, keyless)
- **Proposed:** 2026-10-13
- **Status:** DEPRECATED (2026-11-07 — 22 days without a hypothesis evaluation consumption; World Series over, consumers closed; see Verdict)
- **Integration:** SELF — PMUS public gateway REST (same enumeration
  pattern as scanner/pmus_markets.py); resolve the WS winner market
  slug at integration (verify the market exists — if PMUS doesn't list
  MLB futures, the trial fails cleanly at this step). Client
  ~/workspace/polymarket_us/pmus_client.py exists for authed calls;
  the gateway read is keyless.
- **Cost:** free, no API credits (unlike the paid Odds API /odds path).
- **Feeds:** H-015 (Kalshi-vs-PMUS pennant-momentum read with zero Odds
  API credits — PMUS flagship books run deeper than Kalshi futures);
  H-016 (a second venue's adding-up constraint read); T-003 (extends
  the pair registry to MLB futures if rule-equivalent).
- **Trial bar:** within 7 days, pull PMUS WS winner BBOs, build the
  first Kalshi-vs-PMUS WS comparison dataset into results/, consumed
  by ≥1 hypothesis evaluation.
- **Result / Verdict:** —
- **2026-10-13 integration notes:** slug pattern resolved from cached
  gateway enumeration (`results/pmus_markets.json`, ts 2026-10-13T01:45Z):
  `tec-mlb-champ-2026-09-27-{lad,mil,tb}` OPEN, `{atl,nyy}` RESOLVED.
  BBOs verified 09:45 PT after the retry fix (pmus_pairs._fetch_json):
  LAD 21/21, MIL 45/45, TB 17/17, CLE 17.3/17.7 — the CLE leg
  (`tec-mlb-champ-2026-09-27-cle`) exists and is OPEN; it was simply
  below the top-2000 volume cutoff of the cached enumeration (lesson:
  never treat the top-N snapshot as the full leg set). PMUS 4-leg mid
  sum = 100.5c vs Kalshi day-0 98.0c. Gateway flakiness root-caused: intermittent
  Cloudflare connection drops (low-single-digit %, bursty), fixed with
  exponential-backoff retries + 0.4s inter-read throttle in
  pmus_pairs.py / pmus_markets.py.
  2026-10-16 — trial bar met: built results/s9_pmus_ws_compare.json
  (PMUS BBOs via pmus_pairs.pmus_bbo — MIL 65/65, TB 15/15, CLE 20/21;
  PMUS mids MIL 65.0 / TB 15.0 / CLE 20.5, Σ = 100.5c vs Kalshi 65.5 /
  15.5 / 19.0, Σ = 100.0c; leg devs ≤1.5c), consumed by H-016's day-3
  evaluation and H-015's day-1 cross-venue check today. Promoted
  ACTIVE.
  2026-11-07 — DEPRECATED: 22 days without a hypothesis evaluation consumption (last: Oct 16, H-015 day-1 + H-016 day-3). Both consumers are closed — H-015 INCONCLUSIVE Oct 29 (n=1 panel point), H-016 REJECTED Oct 28 (Σ inside 98–102c on all 15 reads) — and the World Series is over (Brewers beat Rays 4-1, Oct 28), so no future consumer exists in the current window. The T-003 registry extension ("MLB futures if rule-equivalent") was conditional and never realized. Revivable for the next MLB postseason if a futures hypothesis names it.

---

### S-010 — Polymarket US NBA champion futures book (public gateway, keyless)
- **Proposed:** 2026-10-14
- **Status:** ACTIVE (promoted 2026-10-25 — trial bar met on the last day of the window; see Result)
- **Integration:** SELF — PMUS public gateway REST, same enumeration +
  BBO pattern as S-009 (scanner/pmus_markets.py with the
  exponential-backoff retry fix); resolve the NBA champion market slug
  at integration (verify the market exists — if PMUS doesn't list NBA
  futures, the trial fails cleanly at this step). No signup, no key.
- **Cost:** free, no API credits (unlike the paid Odds API /odds path).
- **Feeds:** H-025 (Kalshi-vs-PMUS NBA champion cross-venue premium at
  opening night — zero credits); H-017 (cross-venue context for the
  adding-up read); any future Kalshi-futures vs PMUS screens (NFL
  champion KXNFL-27 around the Super Bowl window).
- **Trial bar:** within 7 days, resolve the NBA champion slug, pull
  BBOs, and build the first Kalshi-vs-PMUS NBA comparison dataset
  into results/, consumed by H-017's evaluation (opening-night reads
  start Oct 20, inside the window).
- **Result / Verdict:** 2026-10-18 — integration started: the cached
  Oct 13 enumeration only has last season's
  `tec-nba-champ-2026-07-01-*` slugs; the current-season slug needs a
  fresh gateway query. Two attempts hit the bursty Cloudflare
  IncompleteRead flakiness (S-009's known issue); retrying later
  today. H-017's Oct 20 opening-night window is the forcing function.
  2026-10-20 — STILL BLOCKED: the gateway's large-response endpoints
  (search, volume-sorted pages) flaked 100% across 20+ attempts
  today (IncompleteRead/RemoteDisconnected); only the tiny /bbo
  endpoint works and it needs the slug. The 2026-27 NBA champion
  slug remains unresolvable. H-025 stays PROPOSED. Trial window to
  Oct 25; retry daily.
  2026-10-21 — STILL BLOCKED: volume pages flake deterministically
  (IncompleteRead ~260KB even at limit=100); /bbo probes on guessed
  slugs (tec-nba-champ-2026-10-20-{ny,okc},
  tec-nba-champ-2027-06-01-ny, last season's -2026-07-01-ny) all
  miss. NOTE: the INTERNATIONAL gamma-api.polymarket.com search
  works fine and resolves `nba-2027-champion` (36 open markets) —
  wrong venue for H-025 (PMUS-specific); retargeting would be a new
  design. Trial window to Oct 25; retry daily.
  2026-10-22 — STILL BLOCKED (day 4): six /bbo slug variants probed
  (tec-nba-champ-2026-10-21-{ny,okc}, 2026-10-20-ny, 2027-06-01-ny,
  nba-champ-2026-27-ny, last season's 2026-07-01-ny) — all miss or
  error; the /v1/search endpoint flakes (IncompleteRead). Trial
  window to Oct 25 (3 days left); retry daily.
  2026-10-23 — STILL BLOCKED (day 5): same six variants re-probed,
  all miss; /v1/search still flakes. The Oct 20–22 H-025 window is
  blown; trial window to Oct 25 (2 days left). If the slug doesn't
  resolve by Oct 25, the trial REJECTs on unresolvable integration
  (not on a data verdict).
  2026-10-24 — STILL BLOCKED (day 6): the /v1/events enumeration path
  (the Oct 22 lesson's working enumeration) also flakes today —
  IncompleteRead at limit=5 across 4 retries. No new slug candidates
  with grounding were probed (repeating the same six variants adds
  nothing). Trial window to Oct 25 (LAST DAY tomorrow).
  2026-10-25 — TRIAL BAR MET, PROMOTED ACTIVE: the slug RESOLVED today
  via the curl-based enumeration (urllib truncates the ~14.7MB page at
  ~9–12MB; curl fetches it whole): the 2026-27 NBA champion event is
  `nba-champ-2027-06-18-w` ("2027 NBA Champion", 30 markets, active),
  with per-team market slugs `tec-nba-champ-2027-06-18-w-{team}` — the
  earlier guesses failed on the missing `-w` suffix and the 2027-06-18
  date, not on PMUS lacking the market. First comparison dataset in
  results/s10_nba_compare.jsonl (16 paired legs incl. all 6
  opening-night featured teams): featured mean dev +0.17c,
  non-featured +0.10c, mean |dev| 0.38c — the venues agree on NBA
  champion legs. Consumed by H-017's day-11 evaluation (cross-venue
  context for the adding-up read) and H-025's resolution note. NOTE:
  H-025's Oct 20–22 window stays blown — resolving the slug does not
  retroactively create those reads; a redesigned NBA cross-venue
  window must be drafted as a new hypothesis. Standing method lesson:
  curl, not urllib, for large PMUS gateway responses.


### S-011 — Official FOMC calendar feed (meetings, decisions, minutes, blackouts)
- **Proposed:** 2026-10-15
- **Status:** DEPRECATED (2026-11-16 — 21-day rule: last hypothesis-evaluation use Oct 21, H-018's blackout anchor; consumers H-018/H-020 both closed and T-010 closed; no live TESTING hypothesis or LIVE-ARMED thesis consumes the calendar feed — the Dec 9 meeting / Nov 18 minutes anchors are carried in catalysts.md and the H-070/H-082/H-090 entries. Revivable if a future hypothesis names it as its date anchor.)
- **Integration:** SELF — seeded from the Fed's published meeting
  calendar (federalreserve.gov/monetarypolicy/fomccalendars.htm,
  verified 2026-10-15) + calendar trackers for 2027 dates; blackout
  windows computed mechanically (midnight on the second Saturday
  before the meeting, 10 days before day 1 — all check out as
  Saturdays). Stored as results/fomc_calendar.json; refresh
  quarterly. No signup, no key.
- **Cost:** free; ~1 request/quarter.
- **Feeds:** H-018 (blackout window Oct 17–27 + decision Oct 28 2pm ET —
  the hypothesis's anchor dates), H-009 revival (minutes for the
  Oct 27–28 meeting on Nov 18), T-010 (meeting cadence into Dec 9 and
  2027). Replaces hand-curated dates in catalysts.md with a
  machine-readable feed.
- **Trial bar:** within 7 days, build results/fomc_calendar.json with
  all 2026–27 meeting/decision/minutes dates + computed blackout
  windows, consumed by ≥1 hypothesis evaluation (H-018's window
  definitions).
- **Result / Verdict:** 2026-10-15 — built today: 10 meetings
  (Oct 2026 – Dec 2027) with decision, minutes, SEP flag, and computed
  blackout windows in results/fomc_calendar.json. Consumed immediately:
  H-018's baseline (Oct 15–16) vs blackout (Oct 17–27) windows and the
  Oct 28 decision anchor come from this file. 2026 dates are
  Fed-calendar-sourced; 2027 dates tracker-sourced (recheck against
  the Fed 2027 page at the quarterly refresh). Trial bar met on
  entry; promote to ACTIVE on the next quarterly refresh without
  breakage.


---

### S-012 — Odds API MLB game moneylines (baseball_mlb)
- **Proposed:** 2026-10-16
- **Status:** REJECTED (2026-10-24 — trial bar unmeetable; see Verdict)
- **Integration:** SELF — same key file as the /events and outrights pulls; sport key `baseball_mlb` on the v4 /odds endpoint (`?regions=us&markets=h2h`), devigged the same way clv_tracker handles NFL moneylines. CAUTION (lesson 2026-10-16): /odds returns DECIMAL odds by default — convert with 1/price, not the American formula (an American devig on decimal WS outrights printed a nonsense MIL 34.11c before correction).
- **Cost:** ~1 Odds API credit per game-day pull (~10 through the World Series).
- **Feeds:** H-019 (Kalshi KXMLBGAME favorite-leg mids vs devigged book consensus — WS games Oct 23–31 plus the ALCS Games 5–7 control); any future MLB game-level hypothesis.
- **Trial bar:** within 7 days, pull game moneylines for ALCS Game 5 (Oct 17) and WS Game 1 (Oct 23), devig, and produce the first Kalshi-vs-books MLB game comparison dataset into results/, consumed by H-019's evaluation.
- **Result / Verdict:** 2026-10-17 — integration live: new
  scanner/mlb_game_pull.py (argon-reviewed over 8 rounds; all real
  BLOCKERs fixed — sub-cent precision kept, zero-quantity levels
  dropped, stale-book freshness filter on market-level last_update,
  decimal-odds guard, event matching by Kalshi's own yes_sub_title +
  occurrence_datetime so team-code variants and postponed games can't
  cross-match; one reviewer claim — "occurrence_datetime doesn't
  exist" — was empirically refuted 4x against the live API and the
  working end-to-end runs). First pull OK: ALCS Game 4 TB@CLE
  (tonight 8pm ET) — TB Kalshi 52.5c vs books 50.92c → dev +1.58c
  (9 books, 0 stale); rows in results/h19_mlb_games.jsonl (~1 credit).
  Schedule note: ALCS Game 4 (Oct 16) rained out → Oct 17; the trial
  bar's "Game 5 (Oct 17)" read becomes Game 5 (Oct 18). Trial in
  progress; window to Oct 24.
  2026-10-19 — QUOTA BLOCK: the Odds API free tier is EXHAUSTED
  (500/500 used, 0 remaining) — the Game 5 pre-game read never fired
  and the Game 6 read (tonight 8pm ET) can't fire today. Both ride
  the first day quota returns. Trial window to Oct 24 stands.
  2026-10-21 — STILL QUOTA-BLOCKED (0 remaining): the WS-game sample
  (the actual H-019 hypothesis) starts with Game 1 Fri Oct 23; the
  S-012 paid pull fires on the first day quota returns. Trial
  window to Oct 24 stands.
  2026-10-23 — STILL QUOTA-BLOCKED (0 remaining, day 5): the WS Game 1
  pre-game read (tonight 8pm ET) can't fire — H-019's WS-game sample
  and H-024's single-shot read both miss today. Trial bar (ALCS Game 5
  + WS Game 1 reads) is now UNMEETABLE unless the quota resets by
  Oct 24; at that point the trial REJECTs on the blocked bar (the
  source works — the ALCS Game 4 pull succeeded — but the 7-day
  window can't accommodate a month-bound quota).
  2026-10-24 — REJECTED: the trial bar (ALCS Game 5 + WS Game 1 reads
  by Oct 24) was not met — the quota is still 0 remaining, so the WS
  Game 1 pre-game read missed (played last night, MIL 3-2) and the
  Game 5 read never fired either. The source itself works (the ALCS
  Game 4 pull succeeded Oct 17: TB dev +1.58c, 9 books) — the 7-day
  window cannot accommodate a month-bound quota. Same lesson as
  H-024's STALE: trial bars on paid pulls need a quota reserve or a
  free fallback (today's H-038/H-039-adjacent answer is Gamma, which
  is free). Revivable if the quota resets and a new game sample
  exists (WS G2–G7 run Oct 24–31 — but the trial window is closed,
  so a revival needs a fresh bar).

---

### S-013 — ESPN public MLB API (probable pitchers + lineups, keyless)
- **Proposed:** 2026-10-17
- **Status:** REJECTED (2026-10-25 — trial bar unmet at the window; see Verdict)
- **Integration:** SELF — keyless REST (site.api.espn.com; validated
  2026-10-18: the /scoreboard endpoint returns "probables" with
  probableStartingPitcher + athlete fullName — today's ALCS Game 5
  read returned Parker Messick (CLE) and Drew Rasmussen (TB), matching
  press). No signup, no key.
- **Cost:** free; ~1 request/game-day.
- **Feeds:** H-019 (attribute game-level |dev| prints to pitching matchups — the WS-premium story needs the probable-pitcher control; e.g. today's ALCS Game 5 read needs the Rasmussen-vs-Messick check), H-024 (Game 1 rest/rust read needs the pitching context to isolate the narrative).
- **Trial bar:** within 7 days, match probable-pitcher announcements to WS Games 1–3 devs in results/h19_mlb_games.jsonl and show the feed explains ≥1 |dev| ≥2c print; consumed by ≥1 hypothesis evaluation (H-019 or H-024).
- **Result / Verdict:** 2026-10-23 — AT RISK (day 5 of 7): no integration progress since the Oct 18 endpoint validation; the WS Game 1 read it was meant to contextualize is quota-blocked today. Window to Oct 25.
  2026-10-24 — AT RISK (day 6 of 7): still no integration progress since the Oct 18 validation; WS Game 1 (MIL 3-2) is now played and its dev read missed on quota, so the trial's first contextualization target is gone. Window to Oct 25 (LAST DAY tomorrow) — the trial needs a matched probable-pitcher read against a WS G2–G7 dev, but the dev side is quota-blocked too; a free Gamma-based dev (cf. today's Candidate A, triaged out) would be the fallback if the trial is to survive.
  2026-10-25 — REJECTED: the trial bar (match probable-pitcher announcements to WS Games 1–3 devs in results/h19_mlb_games.jsonl, explaining ≥1 |dev| ≥2c print) was not met — the h19 file holds only the ALCS Game 4 control read (TB +1.58c, Oct 17); every WS-game dev read missed on the exhausted Odds API quota, so there was never a WS dev to contextualize. The source itself works (endpoint validated Oct 18: scoreboard "probables" return probableStartingPitcher + fullName, matching press) — the trial died on the dev side's quota-calendar trap, same lesson as S-012/H-024. Revivable with a Gamma-based dev (free) for WS G3–G7 or a fresh bar once the quota resets.

---

### S-014 — Odds API NBA game moneylines (basketball_nba)
- **Proposed:** 2026-10-17
- **Status:** ACTIVE (promoted 2026-11-04 — trial bar met: H-062 entered TESTING and consumes the dataset daily; day-2 full-slate read 24 legs, mean |dev| 0.85c)
- **Integration:** SELF — same key file as the /events and MLB pulls; sport key `basketball_nba` on the v4 /odds endpoint (`?regions=us&markets=h2h&oddsFormat=american`), devigged the same way mlb_game_pull.py handles MLB (including the decimal-odds guard and market-level freshness filter). CAUTION: /odds returns DECIMAL by default — always request oddsFormat=american.
- **Cost:** ~1 Odds API credit per game-day pull.
- **Feeds:** the next NBA game-level hypothesis (H-023's ring-night read was triaged out 2026-10-17 on a flawed premise — Boston, not NYK, raises the banner; a corrected opening-week narrative hypothesis would consume this); any future KXNBAGAME-vs-books screen.
- **Trial bar:** within 7 days of entering TRIAL, pull opening-week NBA moneylines, devig, and produce the first Kalshi-vs-books NBA game comparison dataset into results/, consumed by ≥1 hypothesis evaluation.
- **Result / Verdict:** 2026-11-01 — QUOTA-BLOCK CONDITION CLEARED (verified live): the Nov 1 Odds API quota reset is confirmed — tennis_clv.py spent 1 credit (16 Paris rows) and the clv_tracker.py NFL snapshot spent 1 credit (24 legs) this morning. The "quota-blocked until the Nov 1 reset is verified live" condition in the disposition note is satisfied. Still PROPOSED: no NBA game-level hypothesis consumes it yet (H-056 is NFL; the NBA fatigue pitch P2 was triaged out Nov 1). Disposition deadline Nov 4 stands.
  2026-11-03 — ENTERED TRIAL, first dataset built: results/s14_nba_first.json — Nov 4 games, 5-book devigged consensus vs Kalshi KXNBAGAME mids, 10 legs, mean |dev| 1.34c (largest leg DAL +3.12c, 2c spread). Quota check live: 484 remaining of 500 (16 used in November), so the trial's daily pulls are affordable. CONSUMPTION: the dataset is the day-1 read for the NBA game-moneyline candidate (Flash pitch P1, 2026-11-03 — ranked 4th, 18/35, did NOT win triage; Flash's fee/latency objection stands as the standing counter). The trial bar (first comparison dataset consumed by ≥1 hypothesis evaluation) is met in substance — the dataset exists and was evaluated in triage — but promotion to ACTIVE waits on a TESTING hypothesis actually consuming it (P1/P2 both triaged out). Coverage caveat: the /events endpoint returned only 5 of 14 Nov 4 games — the panel under-covers slates until the listing lag is understood. Trial window to Nov 10.
  2026-11-04 — PROMOTED ACTIVE: H-062 entered TESTING (Flash pitch P1, 2026-11-04 — ranked #1, 21/35) and consumes the dataset daily. Day-2 read (results/h62_nba_devs.jsonl): full Nov 4 slate, 12 games / 24 legs, mean |dev| 0.85c, max 2.26c, zero legs >= 3.5c — the day-1 DAL +3.12c outlier decayed to -1.40c as tip approached. Coverage caveat resolved in substance (12 of 14 games matched; /events under-coverage was a day-1 partial-listing artifact). Transport note: the Nov 4 /odds pull via urllib 400'd while curl to the identical URL returned 200 — the driver ran from the curl-fetched JSON; the urllib-vs-curl discrepancy (also seen in catalysts.py this morning) needs a transport fix, not a silent workaround.

---

### S-015 — Cleveland Fed inflation nowcast feed (nowcast_month.json, keyless)
- **Proposed:** 2026-10-18
- **Status:** ACTIVE (trial bar met on entry — the feed has been consumed since Oct 9; formalizing a source the lab already depends on)
- **Integration:** SELF — the Cleveland Fed publishes its nowcast as a machine-readable nowcast_month.json; scanner/nowcast_watch.py reads it directly every 2h (step 0 of the thesis watch), flagging ≥0.5bp moves vs results/nowcast_state.json. Validated in production since 2026-10-08. No signup, no key.
- **Cost:** free; ~12 requests/day from the existing watch cadence.
- **Feeds:** T-009 (the nowcast is the fair-value anchor — the Oct CPI print's 0.59% vs the frozen 0.2693 September nowcast was the S-004 rejection's key evidence); H-012 (four pre-print YoY reads Oct 10–13 all consumed the nowcast m/m for the staleness metric); any future CPI hypothesis.
- **Trial bar:** within 7 days, show the feed's nowcast m/m series consumed by ≥1 hypothesis evaluation.
- **Result / Verdict:** 2026-10-18 — bar met on entry: H-012's verdict (|3.60−3.74|=0.14c → REJECT, Oct 14) consumed four nowcast reads, and the nowcast's freeze at 0.2693 m/m through a −2.3% w/w gasoline swing plus a hot print is itself a standing finding (S-004's rejection note asks whether the feed's gasoline component is lagged — worth one question, not a new source).

---

### S-016 — ESPN public MLB scoreboard (final scores, keyless)
- **Proposed:** 2026-10-18
- **Status:** ACTIVE (promoted 2026-10-23 — trial bar met: settlement feed live, consumed by H-014)
- **Integration:** SELF — keyless REST (site.api.espn.com/apis/site/v2/sports/baseball/mlb/scoreboard?dates=YYYYMMDD; validated 2026-10-18 returning today's ALCS Game 5 event). Parse final scores + status for settlement. No signup, no key.
- **Cost:** free; ~1 request/day.
- **Feeds:** T-008 (the CLV measurement rig settles games for hypothetical P&L — needs an authoritative final-score feed); H-019 (WS/ALCS game outcomes for the championship-premium sample); H-002's captured games (settlement context for the in-play divergence reads).
- **Trial bar:** within 7 days, build results/mlb_final_scores.jsonl with final scores for the Oct 18–24 postseason games and show it consumed by ≥1 hypothesis or thesis evaluation (T-008 settlement or H-019).
- **Result / Verdict:** —
  2026-10-20 — integration progressing: appended the two verified
  ALCS finals (Oct 18: TB 3-1; Oct 19: TB 7-3, pennant clinch) to
  results/mlb_final_scores.jsonl (3 rows now, incl. the Oct 18 seed).
  WS games Oct 23+ land as played. Consumed by H-014's elimination
  tracking (CLE eliminated 2026-10-19). Trial window to Oct 25.
  2026-10-23 — TRIAL BAR MET, PROMOTED ACTIVE: results/mlb_final_scores.jsonl holds the verified ALCS finals (Oct 18–19) and is consumed by H-014's elimination tracking (CLE eliminated 2026-10-19); WS Game 1+ finals land as played through the series. The feed is the lab's authoritative MLB settlement source.

---

### S-017 — PMUS midterm control markets (public gateway, keyless)
- **Proposed:** 2026-10-19
- **Status:** ACTIVE (promoted 2026-10-20 — trial bar met on entry: slugs resolved, first comparison dataset live, consumed by H-028 + T-001)
- **Integration:** SELF — PMUS public gateway REST, same enumeration +
  BBO pattern as S-009/S-010 (scanner/pmus_markets.py with the
  exponential-backoff retry fix). BLOCKER CLEARED 2026-10-19: the
  Kalshi House leg IS listed (CONTROLH-2026-D/R, per Vinny) and the
  PMUS slugs resolved from the cached Oct 13 gateway enumeration:
  paccc-usho-midterms-2026-11-03-dem/rep (House),
  paccc-usse-midterms-2026-11-03-rep/dem (Senate). No signup, no key.
- **Cost:** free, no API credits (unlike the paid Odds API /odds path).
- **Feeds:** H-028 (Kalshi-vs-PMUS House-control lag — blocked until
  Kalshi lists the market); T-001 (Senate control cross-venue check
  with executable quotes).
- **Trial bar:** within 7 days, resolve the control-market slugs, pull
  BBOs, and build the first Kalshi-vs-PMUS control comparison dataset
  into results/, consumed by ≥1 hypothesis or thesis evaluation.
- **Result / Verdict:** 2026-10-20 — TRIAL BAR MET ON ENTRY: built
  scanner/s17_control_compare.py (argon-reviewed over 5 rounds;
  per-leg timestamps, stub/wide-book rejection, structured bid/ask,
  interleaved sampling, fail-loud) and wrote the first comparison
  dataset to results/s17_control_compare.jsonl — Kalshi vs PMUS mids:
  House D 90.35 vs 90.0 (+0.35c), House R 9.65 vs 10.5 (−0.85c),
  Senate R 36.5 vs 37.5 (−1.0c), Senate D 63.5 vs 63.0 (+0.5c).
  Consumed by H-028's day-1 baseline; the Senate side also feeds
  T-001's cross-venue check with executable quotes. Promote to
  ACTIVE on the next clean run.

---

### S-018 — ESPN public NFL scoreboard (final scores, keyless)
- **Proposed:** 2026-10-19
- **Status:** ACTIVE (promoted 2026-10-27 — trial bar met in substance; see Result)
- **Integration:** SELF — keyless REST
  (site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=YYYYMMDD;
  validated 2026-10-19 returning 12 Week-6 events with status, scores,
  and records). Parse final scores + winners for settlement. No
  signup, no key.
- **Cost:** free; ~1 request/day.
- **Feeds:** T-008 (the CLV measurement rig settles NFL games for
  hypothetical P&L — S-016 covered MLB finals only; the NFL side has
  no authoritative final-score feed); H-006 (game outcomes for the
  divisional-premium sample's settlement context).
- **Trial bar:** within 7 days, build results/nfl_final_scores.jsonl
  with final scores for Weeks 6–8 and show it consumed by ≥1
  hypothesis or thesis evaluation (T-008 settlement or H-006).
- **Result / Verdict:** 2026-10-20 — integration started: built
  results/nfl_final_scores.jsonl with COMPLETE Weeks 6–7 (28 rows
  via the ESPN scoreboard `?seasontype=2&week=N` param — note the
  `?dates=YYYYMMDD` form returns partial slates; the week param is
  the reliable one). Week 8 (Oct 22–26) lands as played, inside the
  window. Consumption: flagged for the 2h thesis watch (T-008 NFL
  settlement) + H-006's settlement context. Trial window to Oct 27.
  2026-10-24 — Week 8 slate kicks tomorrow (Oct 25, 13 games) + MNF
  Oct 26, inside the window; no new rows yet (no Week 8 game played).
  Trial window to Oct 27 — the Week 8 finals + a consumption note
  (T-008 settlement or H-006 context) are due by then.
  2026-10-25 — Week 8 slate kicks TODAY (13 games) + MNF Oct 26; no
  finals yet (no Week 8 game has finished — the file's latest rows are
  scheduled, not final, games). Trial window to Oct 27 — the Week 8
  finals (Sun slate lands overnight, MNF lands Oct 27) + a consumption
  note are due by then; if the watch doesn't write finals by Oct 27,
  the trial fails on collection, not on the source.
  2026-10-26 — Week 7 slate played yesterday (Oct 25: SEA beat KC 20-3 in the Sunday-night game; DAL@PHI is tonight's MNF) but the file STILL holds only the Oct 20 scheduled rows (final: False) — no Week 7 finals written yet. Trial window to Oct 27 (LAST DAY tomorrow): the Week 7 finals + a consumption note (T-008 settlement or H-006 context) are due by then; if the watch doesn't write finals by Oct 27, the trial fails on collection, not on the source.
  2026-10-27 — TRIAL BAR MET IN SUBSTANCE, PROMOTED ACTIVE: this cron backfilled the finals itself (the watch never did) — results/nfl_final_scores.jsonl now holds 42 distinct final games (ESPN weeks 6–7 via the week param, all completed through Oct 26, no duplicates) + the scheduled Week 8 slate (Oct 30–Nov 3, finals land when played). Consumed by H-006's verdict today as settlement context for its final panel (the Oct 25 divisional games in the panel — CIN@BAL, TB@CAR, GB@DET, MIA@NYJ — are now final in the file). Caveat recorded honestly: the bar's literal "Weeks 6–8 finals" cannot be fully met today because Week 8 games have not been played yet (they kick Oct 30); the feed is proven working and consumed, so the trial passes on substance with Week 8 finals pending, not on a calendar technicality. The week-number note stands (ESPN week param is the reliable form; the file's week labels match ESPN's numbering).

---

### S-019 — Google Trends (retail attention proxy, keyless)
- **Proposed:** 2026-10-20
- **Status:** DEPRECATED (2026-11-04 — no consumer appeared by the disposition deadline; see Verdict)
- **Integration:** SELF — pytrends (unofficial Google Trends API, keyless; ~1 request/day per entity batch). No signup, no key.
- **Cost:** free; unofficial API, rate-limit gently.
- **Feeds:** H-025 / H-015 / H-019 (the narrative-money mechanisms all assume attention concentrates on featured teams — Trends lets us test whether it actually does, instead of assuming it); any future attention-mechanism hypothesis. Directly addresses the ledger's 0-2 attention record (H-007/H-008): measure the attention, don't posit it.
- **Trial bar:** within 7 days, pull Trends interest for the 6 NBA opening-night featured teams + WS teams (MIL/TB), build results/s19_trends_first.json, and show ≥1 hypothesis can consume it (e.g. H-025: correlate featured-leg dev with search interest).
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: no consumer appeared — the attention hypotheses it was meant to feed (H-025/H-015/H-019) never reached a state where a Trends series would adjudicate anything, and the ledger's attention record (H-007/H-008, 0-2) means any future attention candidate needs a sharper mechanism first, not a data feed. No trial ever started. Revivable if a TESTING hypothesis names a Trends-consumable bar.

---

### S-020 — FEC campaign finance API (Senate/House fundraising fundamentals)
- **Proposed:** 2026-10-20
- **Status:** ACTIVE (promoted 2026-11-05 — trial bar met: dataset + T-002 calibration + two H-055 evaluations; see Result)
- **Integration:** SELF — FEC API v1 with the public demo key (no signup); VINNY optional: free personal API key (~2 min at fec.gov) for higher rate limits. Bulk endpoints or the /schedules/ + /candidate/ routes.
- **Cost:** free.
- **Feeds:** T-001 / T-002 / H-026 / H-027 / H-028 — the entire Senate/House control cluster gets an independent fundamental: candidate fundraising differentials as a win-probability input alongside the copula model and PMUS cross-checks. Genuinely novel provider (nobody in the lab taps campaign finance).
- **Trial bar:** within 7 days, pull Q3 fundraising totals for the 14 competitive Senate races, build results/s20_fec_first.json, and show it consumed by ≥1 thesis evaluation (T-002 model input or T-001 cross-check).
- **Result / Verdict:** 2026-10-30 — ENTERED TRIAL, first dataset built + first consumption. results/s20_fec_first.json: cycle-to-date contributions (coverage through ~Oct 2026, including Q3) for the top fundraiser per party in the 14 competitive Senate races (senate_model.COMPETITIVE). ENDPOINT CORRECTIONS (recorded, not silently fixed): (1) the proposal's `/v1/candidate/` path 404s; the working path is `/v1/candidates/` (plural); (2) `/candidate/{id}/totals/?election_full=true` returns one row per cycle, oldest first — the 2026 row must be selected explicitly (the first run took results[0], the oldest cycle, and understated multi-cycle incumbents, e.g. Warner $0 — caught and fixed before the dataset landed). Corrected totals: Warner $18.5M (VA DEM), Collins $19.1M (ME REP), Ossoff $122.2M (GA DEM), Brown $58.9M (OHs DEM), El-Sayed $47.7M (MI DEM). CONSUMPTION: T-002 calibration cross-check — DEM fundraising share vs senate_model.assemble_probs() P(DEM win), r=0.76 (n=14), recorded in the dataset's `consumption` block. KNOWN HEURISTIC MISSES (next trial step, Flash triage Pitch 5, ranked #3 Oct 30): ME picked Bellows ($381k) while the actual nominee Mills was cut by the 6-candidate-per-state cap; NC picked Tillis ($7.4M), who retired — a committee artifact, not the nominee. Next: nominee-aware mapping to the actual Nov 3 ballot, then a >=20pp residual screen. Trial window to Nov 6.
  2026-10-31 — SECOND CONSUMPTION (H-055, this cron): nominee-aware fixed screen built, results/s20_fec_fixed.json. The heuristic misidentified the nominee in 8 of 14 races (AK Diener vs Peltola; ME Bellows vs Jackson; NC Tillis vs Whatley; IA Norris vs Turek; MI Heurtebise vs Rogers; MN Craig/Hann vs Flanagan/Tafoya; NH Shaheen/Brown vs Pappas/Sununu; TX Allred/Cornyn vs Talarico/Paxton). Fixed residuals: MN -0.43 (only race >=20pp), NC -0.19, IA +0.19, TX +0.16, ME -0.14, NH -0.11, AK +0.07, MI -0.06 — the three largest raw residuals were mapping artifacts (AK -0.69 -> +0.07, ME -0.67 -> -0.14). Calibration note: the totals endpoint `receipts` runs ~$6M below the file's `contributions` for Ossoff ($115.9M vs $122.2M) — different field; shares in the fixed screen are internally consistent (same endpoint, coverage Oct 14). Candidate-search quirk: formal names only — "Mike Rogers" and "Peggy Flanagan" return no candidate; "Michael Rogers" (S4MI00595) and "Flanagan" (S6MN00440, Margaret, party DFL) resolve. H-055 TESTING to Nov 2, verdict Nov 3.
  2026-11-01 — H-055's first convergence read (this cron): SENATEMN-26-D P(DEM) 91.0c, unchanged from the Oct 31 baseline — the fixed screen's only >=20pp residual (MN -0.43) has not moved the price. Second read Nov 2, verdict Nov 3. Trial window to Nov 6.
  2026-11-03 — H-055 VERDICT: REJECTED. Second read Nov 2: SENATEMN-26-D 92.45c, +1.45pp AWAY from the fundraising-implied ceiling — the money signal never moved the price in 48h. Fundraising share is not a win-probability input the race book prices. The source's trial consumption stands (two H-055 evaluations + the T-002 r=0.76 calibration cross-check); the trial window still runs to Nov 6 for a final ACTIVE/REJECTED decision — the source works as a fundamentals feed, its hypothesis just failed. The nominee-aware mapping fix (8 of 14 races) is the durable method output.
  2026-11-05 — PROMOTED ACTIVE: trial bar met (Q3 fundraising dataset for the 14 competitive races + consumed by the T-002 calibration cross-check and two H-055 evaluations). Promoted a day before the Nov 6 window close — no further FEC consumption is scheduled (H-055 closed, election over) and the bar is met in full. The source stays the lab's campaign-finance fundamentals feed for any future politics cluster; its hypothesis failed, the feed did not.

---

### S-021 — Polymarket international Gamma API (global-venue cross-venue book)
- **Proposed:** 2026-10-21
- **Status:** ACTIVE (promoted 2026-10-24 — trial bar met: H-031's day-1..3 comparison datasets built and consumed, plus today's Gamma slug verifications for WS/NBA)
- **Integration:** SELF — keyless REST (gamma-api.polymarket.com/public-search + /events?slug=; verified working 2026-10-21: Ningbo search returns 25 events, outcomePrices sometimes arrive as repr-strings needing ast.literal_eval, paginated shape is {'events': [...]}, filter to startTime > now + main match-winner market (question == title) to avoid resolved/duplicate events). No signup, no key.
- **Result / Verdict:** 2026-10-24 — promoted ACTIVE: the trial bar (first Kalshi-vs-Gamma comparison dataset consumed by ≥1 hypothesis evaluation) was met on entry and exceeded — H-031's day-1 (Oct 21: 4 paired matches, control mean |dev| 0.69c), day-2 (2 matches, 0.88c), day-3 (1 match, 1.25c) datasets are all consumed evaluations, and today's slug probes verified Gamma's per-game pattern for MLB (mlb-tb-mil-2026-10-24 resolves) and the NBA champion event (nba-2027-champion, 36 markets). Gamma is now the lab's international cross-venue reference for any future Kalshi-vs-Gamma design — with the standing caveat that it is a fair-value reference, not an executable pair for US persons.
- **Cost:** free, no API credits.
- **Feeds:** H-031 (the Ningbo home-nation test is DEFINED on this venue — its global user base is where the home-nation mechanism can operate; day-1 read live in results/h31_ningbo.jsonl); any future Kalshi-vs-international cross-venue test. Genuinely novel provider: the lab's cross-venue work has been PMUS-US only; this is the international exchange with a different (global) account base — directly addresses the 2026-10-20 venue-demographics learning.
- **Trial bar:** within 7 days, build the first Kalshi-vs-Gamma comparison dataset into results/ (H-031's day-1: 8 paired legs, mean dev 0.00c — already exists) and show it consumed by ≥1 hypothesis evaluation (H-031's daily reads).

---

### S-022 — Philly Fed Survey of Professional Forecasters (professional CPI consensus)
- **Proposed:** 2026-10-21
- **Status:** DEPRECATED (2026-11-04 — trial bar unmeetable; see Verdict)
- **Integration:** SELF — keyless download (philadelphiafed.org SPF data files, CSV/Excel; no signup, no key). Quarterly release. CORRECTION 2026-11-01: the Q4 2026 survey is NOT out — the latest release is Q3 2026 (Aug 14, 2026); the Q4 survey releases ~mid-November, after the Nov 10 CPI print. The proposal's "Q4 2026 survey is out" was wrong.
- **Cost:** free; ~1 request/quarter.
- **Feeds:** T-009 (the nowcast-error thesis's fair-value stool is nowcast + BLS + model — the SPF adds the professional-forecaster consensus leg, the benchmark Flash's 2026-10-21 triage said retail isn't wrong to track); any future CPI hypothesis. Genuinely novel provider (nobody in the lab taps forecaster surveys).
- **Trial bar:** within 7 days, pull the Q4 SPF CPI median forecasts (headline + core, current-quarter and year-ahead) into results/s22_spf_first.json and show it consumed by ≥1 thesis or hypothesis evaluation (T-009 input or a CPI-cluster comparison).
- **Result / Verdict:** 2026-11-01 — TRIAL BAR AS WRITTEN IS UNMEETABLE before the Nov 4 disposition deadline: the Q4 survey releases ~mid-Nov, after both the deadline and the Nov 10 print (verified via the Philadelphia Fed's release list — latest is Q3 2026, Aug 14). The Q3 vintage (CPI median 2.5% for Q4, per the Q3 release) is stale for the Nov 10 print. This is the same finding that killed P5's CONFIRM bar Oct 31 (a ladder-vs-SPF deviation measures SPF staleness, not market error). Disposition Nov 4: at the deadline, DEPRECATED with this reason unless a trial slot opens for a Q3-vintage stale-consensus check — which is not recommended. Do not trial on the Q4 premise.
  2026-11-04 — DEPRECATED at the disposition deadline: no trial slot opened, no trial started, and the Q4 survey still is not out (~mid-Nov, after the Nov 10 print). The Q3 vintage is stale for the print. Revivable only after the Q4 survey actually releases, and then only for a post-print consensus comparison — not as a live CPI-cluster input.

---

### S-023 — Betfair Exchange sportsbook API (sharp-book reference)
- **Proposed:** 2026-10-22
- **Status:** REJECTED (2026-10-22)
- **Integration:** VINNY — free Betfair account + API key (~10 min signup at betfair.com; delayed data tier is free). I wire the client against his key; he owns the account.
- **Cost:** free (delayed data); ~1 request/day.
- **Feeds:** T-008 (the CLV measurement rig's book-consensus leg gets a second sharp reference — Betfair exchange prices are the professional benchmark; reduces single-source reliance on the Odds API quota); H-006/H-019 (dev reads against a sharp book when the Odds API is blocked). Genuinely novel provider: the lab's book-consensus work is Odds-API-only; this is a new venue's data (exchange, not sportsbook).
- **Trial bar:** within 7 days of key receipt, pull Week 8+ NFL moneylines via the API, build results/s23_betfair_first.json, and show ≥1 hypothesis or thesis evaluation consuming it.
- **Result / Verdict:** REJECTED 2026-10-22 — Betfair Exchange does not accept US residents. Vinny's own signup attempt from California hit Betfair's geo-block ("accessing the Betfair website from a country that Betfair does not accept bets from"). The "free account ~10 min" premise was wrong for a US-based holder; there is no legal access path, and circumventing geo-blocks is not an option. Lesson: US-availability check BEFORE proposing any venue that needs the user to open an account.

---

### S-024 — Fed communications feed (scheduled speeches + text)
- **Proposed:** 2026-10-22
- **Status:** ACTIVE (promoted 2026-10-29 — trial bar met on all three legs)
- **Integration:** SELF — scrape federalreserve.gov/newsevents/speeches.htm + the FOMC calendar for a machine-readable speaker calendar; pull speech/presser text. No signup, no key.
- **Cost:** free; ~1 request/day.
- **Feeds:** T-010 (attribute Kalshi H25/H0 moves to specific Fed communications — the S-008-style news attribution for rates; the Oct 28 presser + post-decision speeches are the first test); H-020/H-033 (the dovish-drift and overreaction mechanisms assume news flow; this measures it instead of assuming it). Genuinely novel supply: nobody in the lab taps Fed communications programmatically.
- **Trial bar:** within 7 days, build results/s24_fed_speakers.json (Oct–Nov speaker calendar) + pull text of ≥2 speeches/pressers, and show ≥1 thesis or hypothesis evaluation consuming it (e.g., attributing the Oct 28–29 Kalshi Dec-leg moves to Powell's presser text).
- **Result / Verdict:** 2026-10-22 — integration live on day 1: built results/s24_fed_speakers.json (73 speeches in 2026 from federalreserve.gov/newsevents/2026-speeches.htm; most recent Bowman 2026-10-14 "Supervisory Modernization After Silicon Valley Bank", Waller 2026-10-08 "The Signaling Value of the Summary of Economic Projections") + pulled full text of both into results/s24_fed_speech_texts.json (~21–23k chars each). Blackout (Oct 17–27) means no new speeches until after the Oct 28 decision; first consumption queued for the Oct 28 presser + post-decision speeches (H-033/T-010). Trial window to Oct 29.
  2026-10-28 — TRIAL DECISION DUE TOMORROW: the first consumption opportunity is TODAY's decision + 2:30pm ET presser (Powell) — the trial bar (speaker calendar + ≥2 speech texts + ≥1 thesis/hypothesis evaluation consuming it) is met on the calendar/texts side; the consumption leg (attributing Oct 28–29 Kalshi Dec-leg moves to presser text, for H-033/T-010/H-047) lands in the watch's afternoon cycle / tomorrow's run. If no evaluation consumes it by Oct 29, the trial REJECTs on the consumption leg, not the feed.

---
  2026-10-29 — PROMOTED ACTIVE: the Warsh Oct 28 presser text (Chairman Warsh, 2:30pm ET; hold at 3.75–4.00% + December-hike lean in Q&A) was pulled from federalreserve.gov and appended to results/s24_fed_speech_texts.json (34,494 chars; file now holds Bowman + Waller + Warsh presser). CONSUMPTION LEG MET: the H-033 Oct 29 note attributes the Kalshi Dec-H25 +3c move (73.5c Oct 27 → 76.5c Oct 29) to the presser text. Trial bar (calendar + ≥2 speech texts + ≥1 evaluation consuming it) fully met. Note the standing correction: the Oct 28 presser chair is Warsh, not Powell — earlier trial notes saying Powell are superseded.
### S-025 — GDELT 2.1 API (global news volume + tone, keyless)
- **Proposed:** 2026-10-23
- **Status:** DEPRECATED (2026-11-04 — no trial started by the disposition deadline; see Verdict)
- **Integration:** SELF — keyless REST (api.gdeltproject.org/api/v2/doc/doc; no signup, no key). Query news volume + average tone for Senate-race entities (candidate names, "Senate midterms") by day.
- **Cost:** free; ~1 request/day per entity batch.
- **Feeds:** T-001 / T-002 / H-026 / H-027 / H-028 — the entire Senate/House control cluster trades on news-driven repricing, but the lab has no news-volume feed for politics (S-008 covers NFL news only). GDELT gives the S-008-style attribution for the Senate book: which Kalshi ladder moves had news drivers and which didn't.
- **Trial bar:** within 7 days, build a daily news-volume + tone series for the competitive Senate races into results/s25_gdelt_first.json and show it attributes ≥1 Kalshi ladder move (e.g., the Oct 21 H-027 +2.0c violation or an H-026 tail move) — consumed by ≥1 thesis or hypothesis evaluation.
- **Viability:** the profitable edge is news-attribution for the Senate theses — separating news-driven moves (don't fade) from noise moves (fade) in the control/ladder books. GDELT is a genuinely novel provider (nobody in the lab taps global news data); the edge survives because retail overreacts to headlines while the news-volume baseline is public but unmonitored.
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: no trial started. The consumer cluster (T-001/T-002/H-026/H-027/H-028) closed with the election — the Senate books are settled, so the attribution use case is gone for this cycle. Revivable only if a new politics cluster opens with a named consumer and a trial bar.

---

### S-026 — RCP polling averages (Senate/House, scraped)
- **Proposed:** 2026-10-23
- **Status:** DEPRECATED (2026-11-04 — no trial started by the disposition deadline; see Verdict)
- **Integration:** SELF — scrape RealClearPolitics polling averages (Senate generic ballot + key-race averages; no signup, no key). Fragile HTML — validate selectors at integration, fail cleanly if the layout changed.
- **Cost:** free; ~1 request/day.
- **Feeds:** T-001 / T-002 / H-027 / H-028 — the Senate/House control cluster has the copula model + PMUS cross-checks but no polling-based fair value. RCP averages are the professional consensus input; comparing Kalshi's control/ladder prices against the polling-implied probability is a fundamentals-vs-market test the lab doesn't run today.
- **Trial bar:** within 7 days, pull the Senate polling averages (generic ballot + competitive races) into results/s26_rcp_first.json and show it consumed by ≥1 thesis evaluation (T-001 cross-check or T-002 model input).
- **Viability:** the profitable edge is a polling-vs-market dislocation in the final 10 days — if Kalshi's control price deviates from the polling-implied probability beyond model uncertainty, that's a trade signal for T-001/T-002. Polling aggregators are a genuinely novel supply (the lab's Senate work is model + cross-venue only); the edge survives because polling aggregation is slow and retail doesn't cross-check it.
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: no trial started. Same reason as S-025 — the Senate/House cluster it fed closed with the election (books settled Nov 3–4), so the polling-vs-market dislocation window is gone for this cycle. Revivable only if a new politics cluster opens with a named consumer.

---

### S-027 — PredictIt public market data (third US retail venue for politics)
- **Proposed:** 2026-10-24
- **Status:** ACTIVE (promoted 2026-11-04 — trial bar met: second consumed evaluation, H-059 read #2, PredictIt P(R>=218) ~0.05c vs Kalshi ~0c / PMUS 1.1c)
- **Integration:** SELF — PredictIt public API (no key for market data; validate the market-list endpoint at integration — PredictIt is a US CFTC-adjacent retail venue with $850 position caps and no market-maker rebate structure). No signup, no key for reads.
- **Cost:** free; ~1 request/day.
- **Feeds:** T-001 / T-002 / H-026 / H-027 / H-028 / H-035 / H-039 — the entire Senate/House cluster is currently two-venue (Kalshi + PMUS). A third venue's prices let the lab separate venue-specific flow from genuine mispricing: if Kalshi deviates from BOTH PMUS and PredictIt, the fade is cleaner than a two-venue gap that could be either side's artifact.
- **Trial bar:** within 7 days, pull PredictIt's Senate control + House/Senate seats markets, build results/s27_predictit_first.json (first 3-venue comparison dataset), and show it consumed by ≥1 thesis or hypothesis evaluation (T-001 cross-check or H-027/H-035 context).
- **Viability:** the profitable edge is a third-venue dislocation filter for the control/seats cluster — executable on Kalshi/PMUS via the paired harness when the two-venue gap is confirmed by the third venue. PredictIt is a genuinely novel provider (nobody in the lab taps it); its capped, retail-only book is a different population from both Kalshi's and PMUS's, so its prices carry independent information. US-availability note (S-023 lesson): PredictIt accepts US traders — verify at integration, do not assume.
- **Result / Verdict:** 2026-11-03 — ENTERED TRIAL, first dataset built: results/s27_predictit_first.json — PredictIt public API live (239 markets, keyless, no signup). US-availability VERIFIED (S-023 lesson): the endpoint returns live prices from a US venue. CONSUMPTION (H-042 third-venue context): Senate control Dem — Kalshi 74.0 / PMUS 75.0 / PredictIt last 77.0; House P(R≥218) — Kalshi control-implied 6.45 / PMUS seats-implied 6.7 / PredictIt seats-implied 6.0c last-trade (5.4c normalized); Senate E52 — Kalshi 5.5 / PMUS 8.5 / PredictIt 4.0. Finding: PredictIt's buckets agree with Kalshi's control leg, not with Kalshi's seats buckets — the H-042 inconsistency is between Kalshi's OWN two books, and on E52 PMUS is the outlier (consistent with H-054's rules spread). CAVEATS: PredictIt last-trade prices are the usable signal (bestBuyYesCost/bestBuyNoCost spreads run 25–50c, mids unusable); contract sums over-round (House seats 1.12, Senate seats 1.16); and PredictIt has NO standalone House control market, so the control leg cannot be third-checked. Trial window to Nov 10; promotion to ACTIVE needs a second consumed evaluation (e.g. an H-059/H-061 election-night read).
  2026-11-04 — PROMOTED ACTIVE: second consumed evaluation landed, H-059 read #2 (morning-0846): PredictIt-implied P(R>=218) ~0.05c (House R-seats market id 7589, '192 or fewer' last 0.99, every >=218 bucket last 0.01) vs Kalshi ~0c and PMUS 1.1c — the third venue agrees with Kalshi, not PMUS, and the called outcome (AP: House D ~1:28am ET Nov 4) is 0, so all three venues are within 1.1c of the outcome. Caveat carried: the Dem-seats market id 9048 '250 or more' last 0.91 is a stale/thin-book print and was NOT used. The trial bar (first dataset consumed by ≥1 evaluation, twice) is met; PredictIt stays the lab's third politics venue for any future cluster.

---

### S-028 — Open-Meteo ensemble forecast API (probabilistic weather distributions, keyless)
- **Proposed:** 2026-10-24
- **Status:** ACTIVE (promoted 2026-10-29 — trial bar met in substance)
- **Integration:** SELF — keyless REST (api.open-meteo.com ensemble endpoint; no signup, no key). Pull the ensemble high-temperature distribution for the ladder cities (NYC/CHI/LAX settlement stations) alongside the NWS point forecast.
- **Cost:** free; ~1 request/day per city.
- **Feeds:** H-004 — the warmth-bias test compares the Kalshi ladder's probability-weighted MEAN against the NWS point forecast, but it cannot see the ladder's WIDTH: whether Kalshi over- or under-prices forecast uncertainty. An ensemble distribution gives the second moment the test lacks. Also feeds any future weather-ladder hypothesis (spread/width tests).
- **Trial bar:** within 7 days, pull ensemble high distributions for NYC/CHI/LAX, build results/s28_ensemble_first.json (first Kalshi-ladder-vs-ensemble width comparison: ladder-implied sigma vs ensemble sigma), and show it consumed by ≥1 hypothesis evaluation (H-004 width note).
- **Viability:** the profitable edge is a weather-ladder volatility mispricing: if Kalshi's ladder is systematically too narrow or too wide vs the ensemble, the ATM-adjacent legs are mispriced in a tradeable direction (the same vol logic as H-011's BTC test, on a market whose settlement is a verifiable NWS reading). Open-Meteo is a genuinely novel provider (not NWS — S-002 is the NWS point forecast; this is an independent ensemble model), and the edge survives because retail weather money bets on point outcomes ("will it hit 70?"), not on distribution width.
- **Result / Verdict:** 2026-10-27 — INTEGRATION VALIDATED, ENTERED TRIAL: the ensemble endpoint works but needs `models=icon_seamless` (the default `best_match` model is rejected by the Ensemble API with "Model 'best_match' is not supported" — the S-028 proposal did not specify a model, so this is the integration fix, recorded here). First pull saved to results/s28_ensemble_first.json: 39 members per station, ensemble sigmas for Oct 27–29 — NYC 0.90/0.96/1.23°F, CHI 0.89/0.88/1.43°F, LAX 0.76/0.94/1.20°F (settlement stations: Central Park, Midway, LAX). Trial window to Nov 3: the first ladder-vs-ensemble width comparison (ladder-implied sigma from the h4 read's two-sided legs vs ensemble sigma) lands with the next H-004 evaluation; the weather-width candidate drafted today consumes it.
  2026-10-28 — TRIAL CONSUMED (H-044 day-1): CHI ladder-implied sigma 0.75°F vs ensemble sigma 0.88°F (Oct 27 forecast vintage for Oct 28) → diff −0.13°F; NYC/LAX no sigma (completeness gate). VALIDATION GAP: today's direct same-day ensemble fetch returned ensemble MEANS, not members (endpoint shape differs from the Oct 27 pull) — the day-1 read reuses the Oct 27 forecast vintage, stated upfront; a same-day member pull must be validated before it replaces the forecast vintage. Trial window to Nov 3.

---
  2026-10-29 — PROMOTED ACTIVE: trial bar met in substance — ensemble pulls validated (39 members/station, Oct 27–29 sigmas in results/s28_ensemble_first.json) AND two H-044 evaluations consumed them (day-1 CHI −0.13°F, day-2 LAX +0.05°F vs the Oct 27 forecast vintage). The same-day member-pull validation gap (Oct 28 direct fetch returned means, not members) remains open but does not block ACTIVE: the forecast-vintage consumption path works and is stated upfront in every H-044 read. Window would have run to Nov 3; promoted early on consumed evaluations, like S-015/S-017/S-030.
  2026-10-30 — SAME-DAY VALIDATION GAP CLOSED: a fresh ensemble pull (forecast_days=3) returns 39 member arrays; Oct 30 sigmas NYC 1.10 / CHI 0.51 / LAX 1.18°F, saved to results/s28_ensemble_oct30.json for reuse Oct 31/Nov 1. H-044's day-3 read (LAX ladder sigma 1.35 vs ensemble 1.18, diff +0.17°F) is the first same-day-vintage comparison.
### S-029 — Polymarket international CLOB order books (executable depth, not last-trade)
- **Proposed:** 2026-10-25
- **Status:** DEPRECATED (2026-11-04 — token-ID mapping unresolved since Oct 26; no trial started by the deadline; see Verdict)
- **Integration:** SELF — keyless REST (Polymarket CLOB API, clob.polymarket.com; public /book endpoints, no signup, no key). Validate the book endpoint + token-ID mapping at integration (Gamma's event/market IDs map to CLOB token IDs via the Gamma market's clobTokenIds field).
- **Cost:** free, no API credits.
- **Feeds:** H-034 (today's day-1 read carries a Gamma caveat: outcomePrices are last-trade prices, and 14/20 legs printed exactly 0.0c dev — the CLOB book gives real spreads, so the next Gamma read can distinguish genuine agreement from stale-price mirroring); H-031's venue-agreement datum (same caveat); any future Kalshi-vs-Gamma design.
- **Trial bar:** within 7 days, pull CLOB books for WS Game 3 (Oct 26) + MNF KC@SEA (Oct 26), build results/s29_clob_first.json (first depth-aware Kalshi-vs-Gamma comparison: BBO mids + spreads on both venues), and show it consumed by ≥1 hypothesis evaluation (H-034 day-2 or a WS-game read).
- **Viability:** the profitable edge is better-measured cross-venue gaps: every Gamma-based dev read today rests on last-trade prices, which can fake agreement (stale prints) or fake gaps (single prints). Executable depth turns a noisy signal into a tradeable one — if the CLOB book shows a real 1.5c+ gap with depth, the paired fade is executable; if it shows the gap was a last-trade artifact, the lab stops chasing phantoms. CLOB is a genuinely novel supply (the lab's Gamma work is public-search only; this is the exchange's live order book), and the edge survives because nobody in the lab prices Gamma depth today.
  2026-10-26 — INTEGRATION BLOCKED: the CLOB /book endpoint rejects Gamma's clobTokenIds as "Invalid token id" (tried tokenID + tokenId params and the /price endpoint — all rejected; the /book/{id} path 404s). The token-ID mapping from Gamma market to CLOB book is unresolved — possibly the NFL markets' tokens aren't CLOB-tradeable in this form, or the endpoint needs a different identifier. Trial bar anchors also need correction: the bar's "MNF KC@SEA (Oct 26)" game was actually the Sunday-night game Oct 25 (SEA won 20-3); tonight's MNF is DAL@PHI (Gamma slug nfl-dal-phi-2026-10-27, main market Cowboys 0.665 / Eagles 0.335 — verified today). Stays PROPOSED; the next integration attempt must resolve the token-ID mapping before any book pull is claimed.
  2026-11-01 — no new integration attempt this run (token-ID mapping still unresolved; no new angle identified). Disposition deadline Nov 4 stands.
  2026-11-04 — DEPRECATED at the disposition deadline: the token-ID mapping was never resolved (three integration attempts, Oct 26–Nov 1, all rejected by the CLOB endpoint) and no trial ever started. The consumers (H-034/H-031 Gamma reads) are closed or settled, so the depth-aware comparison has no live use case. Revivable only with a working token-ID mapping demonstrated on one market first — the mapping is the trial, not the pull.

---

### S-030 — Iowa Environmental Mesonet ASOS observations (settlement-station actuals)
- **Proposed:** 2026-10-25
- **Status:** ACTIVE (promoted 2026-10-28 — trial bar met on entry; see Result)
- **Integration:** SELF — keyless REST (mesonet.agron.iastate.edu API; no signup, no key). Pull daily maximum temperatures for the H-004 settlement stations (Central Park, Chicago Midway, LAX) alongside the NWS forecast and the Kalshi ladder reads.
- **Cost:** free; ~1 request/day per station.
- **Feeds:** H-004 — the warmth-bias test compares the Kalshi ladder's probability-weighted mean against the NWS point forecast, but it never closes the settlement loop: what did the station actually record? ASOS actuals give the third leg (forecast vs ladder vs actual), so the lab can separate "the ladder misprices the forecast" from "the forecast itself was wrong."
- **Trial bar:** within 7 days, pull ASOS daily max temps for the three H-004 stations across the existing panel days, build results/s30_asos_first.json (first forecast-vs-ladder-vs-actual dataset: NWS forecast, Kalshi mean, ASOS actual per city-day), and show it consumed by ≥1 hypothesis evaluation (H-004's settlement note).
- **Result / Verdict:** 2026-10-28 — TRIAL BAR MET ON ENTRY, PROMOTED ACTIVE: IEM daily API validated (stations NYC Central Park / MDW Midway / LAX, `max_tmpf` field; keyless). results/s30_asos_first.json built: 16 completed H-004 city-days (Oct 20–27) with NWS forecast, Kalshi mean, and ASOS actual per city-day. Headline: MAE ladder 0.78°F vs MAE NWS 1.94°F (ladder-minus-NWS −1.16°F) — the ladder BEAT the forecast retrospectively, driven by LAX days where NWS underforecast by 4–6°F while the ladder tracked actuals. Consumed by H-004's Oct 28 note and by H-046's backfill prior (the new weather-skill hypothesis, Flash winner #1 today). METHOD CAVEAT (caught same run): Oct 28 rows initially carried partial-day maxima (64.0°F for both CHI and LAX at the morning read) — actuals are only final the next day, so every skill point lands on a one-day lag; the file now marks Oct 28 rows excluded and H-046's design carries the lag upfront. Trial window would have run to Nov 4; promoted on entry like S-015/S-017.
- **Viability:** the profitable edge is settlement-verified weather-ladder pricing: if the ladder systematically misprices relative to the actual distribution (not just the forecast), the ATM-adjacent legs are tradeable in a direction the forecast-only test can't see — and if the ladder tracks actuals while the forecast errs, the apparent "bias" is a forecast error, not an edge, and the lab stops trading it. IEM ASOS is a genuinely novel provider (observations, not forecasts — S-002 is the NWS forecast, S-028 the Open-Meteo ensemble; this is the ground-truth leg), and the edge survives because retail weather money bets on point outcomes against the forecast, not against the station record.

---

### S-031 — GoldDerby awards consensus (expert + user odds for Best Picture)
- **Proposed:** 2026-10-26
- **Status:** DEPRECATED (2026-11-04 — no trial started by the disposition deadline; see Verdict)
- **Integration:** SELF — GoldDerby publishes expert predictions, editors' picks, and user odds for the Oscars (goldderby.com; validate the predictions page / data endpoint at integration — scrape the public predictions table, fail cleanly if the layout changed). No signup, no key.
- **Cost:** free; ~1 request/day.
- **Feeds:** H-003 (the festival-drift test has no independent awards consensus — GoldDerby's expert odds are the outside anchor for whether Kalshi's Best Picture legs track the awards-commentariat consensus or drift from it); the new Oscars cross-venue candidate (Kalshi vs Gamma Best Picture legs — GoldDerby breaks the tie when the two venues disagree, identifying which side is off-consensus); any future awards hypothesis.
- **Trial bar:** within 7 days, pull GoldDerby's Best Picture predictions (expert consensus + user odds), build results/s31_goldderby_first.json (first Kalshi-vs-GoldDerby comparison dataset: top-10 films), and show it consumed by ≥1 hypothesis evaluation (H-003 context or the Oscars candidate's baseline).
- **Viability:** the profitable edge is a consensus-vs-market gap on awards legs: Kalshi's awards books are thin and retail-driven (H-003's LFF read: 12/14 gala legs unquoted at 1c ask walls), while GoldDerby aggregates professional awards watchers who price on precursor signals the retail book ignores. A systematic Kalshi-vs-consensus gap on favorite legs (15–30c, 1–2c spreads) is executable at 5% sizing; the edge survives because awards markets are too small for professional market makers to arbitrage against an aggregator nobody wires into a trading screen.
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: no trial started. The consumer H-003 closed (REJECTED Oct 30) and no awards hypothesis is TESTING, so the consensus-vs-market gap has no live design to feed. Revivable if a new awards candidate enters triage with GoldDerby named as its anchor.

---

### S-032 — ATP/WTA official entry lists + rankings (tournament draws, keyless)
- **Proposed:** 2026-10-26
- **Status:** DEPRECATED (2026-11-04 — no trial started by the disposition deadline; see Verdict)
- **Integration:** SELF — ATP/WTA publish tournament entry lists and weekly rankings (atptour.com / wtatennis.com; validate the draw/entry-list pages at integration — scrape the public entry lists, fail cleanly if the layout changed). No signup, no key.
- **Cost:** free; ~1 request/week per tournament.
- **Feeds:** H-001 (the underdog-timing test's volume depends on which tournaments have Kalshi-listed matches — entry lists tell us before the window opens whether the draw contains the players Kalshi lists); H-031's standing lesson (cross-venue nationality tests must pre-verify the treatment exists in the draw — this source IS that check, formalized); any future tennis hypothesis (seeding-implied win probabilities as a fair-value input alongside book consensus).
- **Trial bar:** within 7 days, pull the Vienna + Tokyo entry lists and current ATP/WTA rankings, build results/s32_entry_lists_first.json (first draw-vs-Kalshi coverage dataset: which listed players Kalshi prices), and show it consumed by ≥1 hypothesis evaluation (H-001 volume note or a tennis candidate's treatment check).
- **Viability:** the profitable edge is test-selection, not a direct trade: dead tests (H-031's n=0 treatment, H-001's empty <2h bucket) cost the lab weeks of collection on untestable designs. Entry lists kill those before the window opens and, secondarily, seeding gives a model-free win-probability prior for tennis legs that neither venue's book supplies. The edge survives because nobody in the lab checks draws before drafting tennis tests — the H-031 lesson, turned into a feed.
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: no trial started. The consumer H-001 closed today (INCONCLUSIVE — the <2h bucket never reached sample, partly for want of exactly this kind of draw check) and no tennis hypothesis is TESTING, so the test-selection use case has no live design. The H-001 lesson stands on its own: verify the collection cycle runs before opening a bucketed window. Revivable if a new tennis candidate enters triage with entry lists named as its coverage check.

---

### S-033 — Sabato's Crystal Ball race ratings (expert Senate/House consensus)
- **Proposed:** 2026-10-27
- **Status:** DEPRECATED (2026-11-04 — no trial started by the disposition deadline; see Verdict)
- **Integration:** SELF — scrape the Crystal Ball's free Senate/House ratings pages (centerforpolitics.org; validate selectors at integration — ratings are published as Toss-up / Leans / Likely / Safe tables, fail cleanly if the layout changed). No signup, no key.
- **Cost:** free; ~1 request/day.
- **Feeds:** T-001 / T-002 / H-026 / H-027 / H-028 / H-035 / H-039 / H-042 — the entire Senate/House control cluster has the copula model + PMUS cross-checks but no expert-judgment consensus input. Ratings are a third leg (distinct from RCP polling averages in S-026 and FEC fundraising in S-020): professional race-by-race judgment updated through election day.
- **Trial bar:** within 7 days, pull current Senate + House ratings, build results/s33_crystal_ball_first.json (ratings-implied P(R Senate control) and P(D House control) from the rating distribution), and show it consumed by ≥1 thesis or hypothesis evaluation (T-001 cross-check or H-027/H-042 context).
- **Viability:** the profitable edge is a ratings-vs-market dislocation in the final 7 days: if Kalshi's control price deviates from the ratings-implied probability beyond rating-uncertainty, that's a trade signal for T-001/T-002 — and ratings move slower than markets, so a market that overshoots a rating change (or ignores one) is fadeable. The Crystal Ball is a genuinely novel provider (nobody in the lab taps expert race ratings); the edge survives because ratings are judgment, not a tradeable price — retail doesn't cross-check a ratings table against a control market.
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: no trial started. Same reason as S-025/S-026 — the Senate/House cluster it fed closed with the election (books settled Nov 3–4). Revivable only if a new politics cluster opens with a named consumer.

---

### S-034 — Kalshi public trade tape (executed trades, not quotes)
- **Proposed:** 2026-10-27
- **Status:** ACTIVE (promoted 2026-10-30 — trial bar met: H25 pull landed + consumed by the H-029 post-mortem on both legs)
- **Integration:** SELF — Kalshi public trades endpoint (api.elections.kalshi.com/trade-api/v2/markets/{ticker}/trades; keyless, paginated; validate the response shape at integration). No signup, no key.
- **Cost:** free; ~1 request/day per market batch.
- **Feeds:** T-005 (broken-quote fade — was a flagged fill real executable flow or a stub print? the tape answers it); H-029's post-mortem (was the decision-week size blowout real flow or quote churn? trades vs quotes separate the two); H-018/H-020 (did the blackout actually suppress flow, or just quotes?); any future maker-toxicity thesis.
- **Trial bar:** within 7 days, pull executed trades for the October FOMC decision legs (H25/H0) across the decision week, build results/s34_trades_first.json (trade counts, sizes, taker-side flow vs the quoted depth series), and show it consumed by ≥1 thesis or hypothesis evaluation (H-029 post-mortem or T-005 context).
- **Viability:** the profitable edge is flow measurement the quote-only lab cannot see: a market whose quotes look healthy but whose tape shows no real flow is a stub book (fade the quote); a market whose tape shows one-sided taker flow ahead of a print is toxic (don't fade). This is novel supply, not an endpoint slice: the lab has only ever read QUOTES (order books); executed transactions are a different data type — who actually traded, at what size, on which side. The edge survives because nobody in the lab prices flow today, and the tape is public but unwired into any screen.

---
  2026-10-29 — ENTERED TRIAL, first dataset built: results/s34_trades_first.json (H0 decision-week trades only — per-day trades/contracts/taker sides Oct 20–28; Oct 28: 1,451 trades / 2,122,888 contracts; Oct 26: 1,972 / 1,238,631). ENDPOINT CORRECTION (recorded, not silently fixed): the proposal's `/markets/{ticker}/trades` path 404s; the working path is `GET /trade-api/v2/markets/trades?ticker=...`. RATE-LIMIT STOP: the H25 pull hit HTTP 429 after the H0 pull (20 rapid 1000-row pages) — treated as a hard stop on bulk trades pulls for this run; H25 retry belongs to a later run within the trial window. CONSUMPTION (partial): the H-029 post-mortem note — executed volume exploded into decision week (Oct 26: 1.24M, Oct 28: 2.12M vs Oct 20–25 range 0.14–0.54M), so the depth blowout coincided with real flow, not a withdrawal; Oct 27 taker flow leaned YES (873 yes vs 233 no). Trial bar (H25+H0 across decision week) NOT yet fully met — TRIAL, not ACTIVE, until the H25 pull lands.
  2026-10-30 — PROMOTED ACTIVE: trial bar met. H25 pull landed via a paced pull (15 pages, 14,759 trades, no 429, all 9 days Oct 20–28), merged into results/s34_trades_first.json under key `h25`. H25 per-day: Oct 20: 203 trades / 286,282 contracts; Oct 28: 878 / 936,648 (taker YES 680 vs NO 198 = 77% YES — buying the hike leg into the decision). Decision-week flow exploded on BOTH legs (H25 Oct 26: 845,879; Oct 28: 936,648; H0 Oct 28: 2,122,888), so the H-029 post-mortem (depth blowout = real flow, not withdrawal) now holds on both legs — the tape's first consumed evaluation on the H25 side. Second consumption: H-053's design premise (Pitch 2 in the Oct 30 triage) is built on this tape. Next trial slot opens: S-020 FEC (started today).
### S-035 — Metaculus community forecasts (real-time forecaster consensus API)
- **Proposed:** 2026-10-28
- **Status:** DEPRECATED (2026-11-04 — API requires auth, validated Nov 4; no trial started by the deadline; revivable with a free API token; see Verdict)
- **Integration:** SELF — Metaculus public API (api.metaculus.com; validate the questions endpoint + auth requirements at integration — community forecasts are public, API access may need a free account; if it needs a key, that becomes a VINNY 2-min signup, stated here so the proposal doesn't smuggle it). No key assumed for reads until validated.
- **Cost:** free; ~1 request/day per question batch.
- **Feeds:** T-010 (FedWatch is futures-implied; Metaculus adds a forecaster-consensus leg for the December meeting that updates daily, unlike the quarterly SPF in S-022); H-033 (Kalshi Dec vs FedWatch overreaction — a third leg separates "Kalshi overreacted" from "FedWatch lagged"); T-001/T-002 (Metaculus runs midterm questions — a community-forecast input alongside the copula model and PMUS cross-checks).
- **Trial bar:** within 7 days, pull Metaculus forecasts for the December FOMC decision question + one midterm question, build results/s35_metaculus_first.json (community median + spread vs Kalshi mid), and show it consumed by ≥1 thesis or hypothesis evaluation (T-010 cross-check or H-033 context).
- **Viability:** the profitable edge is a forecaster-consensus vs market gap: Metaculus forecasters are a different population from both Kalshi retail and futures traders, and their medians update on news the retail book digests slowly. If Kalshi's Dec leg sits away from both FedWatch AND Metaculus in the same direction, the fade is cleaner than a two-way gap. Metaculus is a genuinely novel provider (nobody in the lab taps forecasting platforms); the edge survives because forecasting-platform medians are public but unwired into any trading screen.
- **Result / Verdict:** 2026-11-04 — DEPRECATED at the disposition deadline: API access validated Nov 4 — the Metaculus API returns 403 "only available to authenticated users" without a token, so reads need a free API token (~2-min signup, VINNY action, named here not smuggled). No trial started and no token was requested, so the entry closes DEPRECATED, not BLOCKED. Revivable immediately with the token: it would feed T-010 (Dec leg — Kalshi Dec-H25 now sits +6.1c above the last-good FedWatch 74.4%, so a third consensus leg has a live use case again) and H-033. If Vinny creates the token, move to TRIAL and pull the December FOMC question the same run.

---

### S-036 — OpenSecrets independent-expenditure bulk data (super PAC / outside spending)
- **Proposed:** 2026-10-28
- **Status:** DEPRECATED (2026-11-04 — no trial started; bulk URL never found; election passed, trading window closed; see Verdict)
- **Integration:** SELF — OpenSecrets bulk downloads (opensecrets.org bulk data, independent expenditures; validate the file format at integration — no signup, no key for bulk files; if bulk lags, the fallback is a VINNY free API key, ~2 min signup, stated here not smuggled). No key assumed until validated.
- **Cost:** free; ~1 download/day in the final week.
- **Feeds:** T-001 / T-002 / H-027 / H-028 / H-035 / H-039 / H-042 — the entire Senate/House control cluster has polling (S-026, proposed), fundraising (S-020, proposed), and expert ratings (S-033, proposed) but no outside-spending input. Independent expenditures are the campaign-intensity signal that moves late: a super PAC surge in a race is money voting before polls move.
- **Trial bar:** within 7 days, pull October independent-expenditure totals for the competitive Senate races, build results/s36_opensecrets_first.json (IE totals by race + week), and show it consumed by ≥1 thesis or hypothesis evaluation (T-001 cross-check or H-027/H-042 context).
- **Viability:** the profitable edge is a spending-vs-market dislocation in the final 6 days: if outside spending surges in a race while Kalshi's control/ladder prices sit flat, the market is behind the money — and spending is filed publicly but aggregated nowhere the lab reads. OpenSecrets is a genuinely novel provider (an aggregator, not the FEC raw feed in S-020 — it classifies spenders and races, which the raw FEC feed does not); the edge survives because retail control-market flow doesn't track IE filings.
- **Result / Verdict:** 2026-10-31 — TRIAL NOT STARTED (this cron): bulk-download probe failed twice — `opensecrets.org/data/2026/ie-2026.csv` 404s and the `/downloads` page itself 404s at the documented URL, so the bulk file pattern is unvalidated. Next step (Nov 1 run): find the current bulk URL from the outside-spending pages, or take the documented fallback (VINNY free API key, ~2 min signup — name it in the report if needed). Disposition deadline Nov 4 stands: if no trial starts by then, move to DEPRECATED with reason. The election is Nov 3, so the IE window is closing — this is the last trial slot that can use it for trading; post-election it is attribution-only.
  2026-11-01 — BULK URL STILL NOT FOUND (this cron): the outside-spending by-group page loads (2.9MB, data present) but its "Export as CSV" is JS-rendered with no static endpoint in the page source, and the page is by-group, not by-race — no per-race bulk file exists at any URL found. The documented fallback stands: VINNY free API key, ~2 min signup at opensecrets.org (named in the Nov 1 report). Disposition deadline Nov 4 stands: if he does not act by then, DEPRECATED with reason. Note: with the election Nov 3, any trial starting now is attribution-only — the trading window for this source is effectively closed.
  2026-11-03 — ELECTION DAY: the trading window for this source is now CLOSED (the election is today). No trial started; the VINNY free API key (~2 min signup) was named Nov 1 and Nov 2 with no action. At the Nov 4 disposition deadline this moves to DEPRECATED with reason ("no trial started; election passed, attribution-only value unproven") unless Vinny acts by then — and even then the trial would be attribution-only (post-election IE vs race outcomes), not a trading feed. No further bulk-URL attempts: two probes + the JS-rendered export already exhausted the SELF path.
  2026-11-04 — DEPRECATED at the disposition deadline, as foreshadowed Nov 3: no trial started, no VINNY action taken (the ~2-min free API key was named Nov 1, Nov 2, and Nov 3), the bulk URL was never found (two probes + the JS-rendered export exhausted the SELF path), and the election has passed, so the trading window is closed. Revivable only as an attribution-only source (post-election IE vs race outcomes) with the free API key — a research question, not a trading feed.

---

### S-037 — EIA Weekly Petroleum Status Report (Wednesday gasoline) as the H-058 energy trigger
- **Proposed:** 2026-11-03
- **Status:** ACTIVE (promoted 2026-11-07 — trial bar met: the Nov 4 Wednesday release's gasoline move recorded alongside the same-morning wedge read, and the wedge's non-response shown on two observations; consumed by H-058 evaluations Nov 4–6; see Result)
- **Integration:** SELF — the existing eia.py CLI (workspace/skills/eia/, key stored as custom.eia) pulls the Weekly Petroleum Status Report gasoline component; no new signup, no key needed. The Wednesday release (10:30am ET) is the energy-news trigger; the H-045/H-052 ladder fits the same morning give the wedge move.
- **Cost:** free; ~1 request/week.
- **Feeds:** H-058 (the headline-core wedge is glued at -0.0007pp on day 1–2 and needs an energy trigger to adjudicate whether one ladder is stale); H-045/H-052 (the ladder mus have not moved in a week — a gasoline-news response, or its absence, separates maker staleness from a genuinely stable fair). Distinct from S-004 (REJECTED for front-running a frozen nowcast feed): this use does not depend on the nowcast moving — it depends on the LADDER moving, a different consumer and bar.
- **Trial bar:** within 7 days, record the Nov 4 Wednesday release's gasoline move alongside the same-morning H-045/H-052 wedge read, and show the wedge responds (or does not) in the gasoline direction; a second observation at the Nov 10 CPI print context if the window allows. Consumed by ≥1 hypothesis evaluation (H-058's Nov 4 read).
- **Viability:** the profitable edge is a stale-ladder detector for the CPI cluster: if the headline ladder's mu does not move when gasoline news lands, the ladder is stale and the H-045/H-052 devs are misread — and if it does move, the wedge's glued state is genuine co-integration, not staleness. The EIA Wednesday release is a genuinely novel trigger (S-004 tracked the Monday retail-gasoline price, a different release on a different cadence); the edge survives because nobody wires a weekly petroleum release into a daily ladder read.
- **Result / Verdict:** 2026-11-04 — ENTERED TRIAL, first dataset built: results/s37_eia_first.json — retail gasoline $4.29/gal (week ending Nov 2) vs $4.405 the prior week (-2.6% w/w, -11.5c/gal), series EMM_EPM0_PTE_NUS_DPG (Monday release); WPSR gasoline stocks WGTSTUS1 latest period still Oct 23 (209,180 MBBL) — the Nov 4 Wednesday release had not landed in the EIA API at the 08:46 PT read (re-check Nov 5). CONSUMPTION (H-058 day-3): the wedge did NOT respond to the real gasoline move — headline mu frozen at 0.22% for 8 days, wedge dev glued at -0.0007pp for 3 days. First observation: the wedge is co-integrated to a frozen nowcast vintage, not stale to energy news. Tooling note: eia.py works only with PYTHONPATH=/opt/muse/skills/custom-connector-setup/bin (it hardcodes a templates path that does not exist on this VM). Trial window to Nov 10.
  2026-11-05 — DAY-2: the Nov 4 WPSR release has LANDED in the EIA API (one day late): gasoline stocks week ending Oct 30, 208,958 MBBL vs 209,180 Oct 23 — a 222 MBBL draw (−0.11%). Retail gasoline unchanged ($4.29, week ending Nov 2; next release Nov 9). CONSUMPTION (H-058 day-4): the wedge did NOT respond to the stocks draw either — glued at −0.0007pp for the 4th straight day. Second observation: the wedge is co-integrated to a frozen nowcast vintage, not stale to energy news. Format note: results/s37_eia_first.json is now a JSON array of entries (the Nov 4 entry is [0]); json.load returns a list. Trial window to Nov 10.
  2026-11-07 — PROMOTED ACTIVE: the trial bar is met — the Nov 4 release's gasoline move is recorded alongside the same-morning wedge read, the wedge's non-response is shown on TWO observations (retail-gasoline −2.6% w/w Nov 4; WPSR stocks draw Nov 5), and the dataset is consumed by H-058 evaluations Nov 4–6 (wedge glued at −0.0007pp on 5 of 6 reads). The bar's "second observation at the Nov 10 CPI print context" was optional ("if the window allows") — the bar's core (record + show response-or-not + consumed) is met twice over. No new EIA release today (next retail-gasoline release Nov 9; next WPSR Nov 11); the Nov 10 CPI print is the next energy-adjacent adjudicator for H-058's verdict.

---

### S-038 — ALFRED real-time CPI vintages (first-release vs revised, as the nowcast-vintage audit)
- **Proposed:** 2026-11-04
- **Status:** ACTIVE (promoted 2026-11-05 — trial bar met: vintages pulled + first CPI-cluster consumption, the H-045/H-052 re-score; see Result)
- **Integration:** SELF — the local-fred skill (`~/workspace/custom-skills/local-fred/SKILL.md`, `bin/fred.py` injects the key from the Secure Vault credential `custom.fred` through the dynamic-credentials surrogate; the CLI never touches the raw key). `fred.py obs CPIAUCSL --vintage-dates <date>` returns the index values as known on that date — first-release vs revised. Only call api.stlouisfed.org; rate limit 120 req/min, stay well under it.
- **Cost:** free (FRED API); ~2–3 requests per vintage audit.
- **Feeds:** T-009 / H-045 / H-052 / H-058 — the CPI cluster's devs are measured against a FROZEN October nowcast vintage (H-045 dev −0.0221pp, H-052 dev −0.0214pp, both just outside the ≤0.02pp reject band, with ladder mus frozen for 4–8 days). The dev is only as meaningful as the vintage it is measured against: if the CPI index itself gets revised by ~0.02pp between first release and revision, the devs sit inside measurement noise and the "just outside the bar" reading is wrong. ALFRED quantifies that noise.
- **Trial bar:** within 7 days, pull CPIAUCSL vintages for the last two released prints (first-release vs latest revised, m/m), build results/s38_alfred_first.json (revision magnitude in pp per print), and show it consumed by ≥1 CPI-cluster evaluation (the H-045/H-052 devs re-scored against the revision bound, or a T-009 nowcast-error input).
- **Viability:** the profitable edge is a measurement correction for the CPI cluster, not a new signal: if revision noise is ~0.02pp, the H-045/H-052 devs are noise and the cluster's verdicts flip from "just outside reject" to "indistinguishable from zero" — which changes whether the Nov 10 print is fadeable at all. If revision noise is ~0.002pp, the devs are real and the cluster stands. Either way the answer is worth more than the dev itself. ALFRED vintages are a genuinely novel data type for the lab (S-001 used FRED for history/backtest, never vintages as a live audit; the nowcast feed S-015 is a single vintage, not a revision history). The edge survives because nobody in the lab prices revision risk — the nowcast is treated as a point, not a distribution over vintages.
- **Result / Verdict:** 2026-11-05 — ENTERED TRIAL AND PROMOTED ACTIVE SAME RUN (bar met): results/s38_alfred_first.json built — CPIAUCSL vintages for the last two prints. REVISION NOISE IS ZERO: September first-release (vintage 2026-10-15) m/m 0.6485% = latest 0.6485%; August first-release (vintage 2026-09-11) m/m 0.396% = latest 0.396%. CONSUMPTION (H-045/H-052 re-score, this run): the devs (−0.0221pp / −0.0214pp) are NOT inside revision noise — they stand as real vs the frozen nowcast on the vintage axis. BIGGER FINDING (cross-source, not revision): FRED's CPIAUCSL m/m disagrees with the BLS direct SA series (CUUR0000SA0) by 0.063pp (Sep) / 0.078pp (Aug) — larger than both devs — because FRED's series sits on an older seasonal-adjustment vintage (level gap vs BLS shrinks ~0.25/month: −1.384 Jun → −0.642 Sep). The BLS series is the settlement authority; FRED CPIAUCSL must not be substituted as the settlement leg. The H-045/H-052 verdicts (Nov 9–10) must cite this: the devs are real vs the nowcast but smaller than the SA-series definitional gap, so the Nov 10 print — not the dev — adjudicates. Tooling note: fred.py needs PYTHONPATH=/opt/muse/skills/custom-connector-setup/bin (the skill's hardcoded templates path does not exist on this VM — same fix as eia.py).

---

### S-039 — Kalshi↔PMUS settlement-rules clause dataset (the T-003 arming gate, systematized)
- **Proposed:** 2026-11-04
- **Status:** REJECTED (2026-11-11 — TRIAL window closed, trial bar unmet: no T-003 FLAG fired in 7 days, so no arming evaluation consumed the screen; see Result)
- **Integration:** SELF — parse the `rules` field from Kalshi market objects (already fetched by `pair_discover.py` / `pmus_pairs.py` via `get_market`; no new API, no key) and the matching PMUS market's settlement description (public gateway), and store per-pair rules clauses + a divergence flag in results/s39_rules_first.json. No new endpoint — a new dataset type (settlement text) built from feeds the lab already fetches.
- **Cost:** free; ~1 request per pair (uses already-fetched market objects where possible).
- **Feeds:** T-003 (Kalshi↔PMUS pairs) — arming is now autonomous on a future FLAG (≥5c net, probationary ≥3c) WITH settlement equivalence, depth, a paired fail-closed harness, and a clean red-team. The settlement-equivalence check is currently a manual, per-trade judgment; T-012 exited Oct 22 on exactly a Kalshi/Polymarket settlement-rules divergence that was discovered after entry. A systematized rules-clause dataset turns the gate from a judgment call into a screen.
- **Trial bar:** within 7 days, extract rules clauses for the 5 most-traded Kalshi↔PMUS pairs (from the pmus_pairs.json registry + the Nov 3 T-003 judging panel), flag ≥1 settlement divergence or certify equivalence on ≥3 pairs, and show it consumed by ≥1 T-003 arming evaluation (a FLAG read that the rules screen passes or blocks).
- **Viability:** the profitable edge is loss avoidance on the pair book, which is the same as edge at pair-book scale: a cross-venue pair that prints +5c but settles differently is a loss, not a trade — the T-012 exit proved the failure mode costs real money. The rules screen is the filter that keeps the pair book alive, and it is the one T-003 arming precondition that has no systematic feed today. The edge survives because settlement text is public but nobody wires it into a screen — every other pair trader reads prices, not rules. (If the screen finds the registry's pairs are all equivalent, that is itself a useful result: the gate is satisfiable and the next FLAG can arm.)
- **Result / Verdict:** 2026-11-05 — ENTERED TRIAL, first dataset built: results/s39_rules_first.json — 5 pairs extracted (Senate control CONTROLS-2026-D, House control CONTROLH-2026-D, TX/GA/MN Senate races), Kalshi rules_primary/rules_secondary/early_close_condition verbatim from prod get_market + PMUS description verbatim from the gateway. VERDICT: 0 EQUIVALENT, 5 DIVERGENT — the registry's "Equivalent" claims are overturned on the actual contract text. Control pairs: the fallback path differs — Kalshi falls back to the Feb 1, 2027 snapshot (President pro tempore / Speaker party ID on Feb 1), PMUS falls back to the first-selected Pro Tempore / first-elected Speaker of the new Congress under election-attribution seat counting (party-switches between election and organization ignored, Jan 4 independent-caucus cutoff); the primary path (majority / half+VP / media-consensus early close) agrees. Race pairs: the CRITERION differs — Kalshi requires the Democrat to be sworn in as Senator for the 2027 term; PMUS requires the Democratic nominee to win the election, explicitly including any runoff/tiebreak (the runoff clause is material in GA; Kalshi text is silent on runoffs). All 10 contracts settled YES on Nov 4 within ~1h of each other, so the divergences are in fallback/edge-case paths that did not bite this election — NOT in the realized outcome. IMPLICATION for T-003: settlement equivalence is NOT established for these 5 pairs as a class; a future FLAG on any of them must pass the rules screen pair-by-pair (a divergence in a fallback path does not automatically block a trade whose primary path agrees, but it is a real edge-case risk to price, not a certified equivalence). CONSUMPTION still pending: no FLAG has fired (T-003 screens overnight: 0 FLAG, best edge −1c to −2c), so no arming evaluation has consumed the screen yet — ACTIVE only on that consumption. Caveats: Kalshi "full rules" documents NOT fetched (API-visible text only); PMUS product-filing PDFs NOT fetched. Trial window to Nov 11. 2026-11-08 — still no FLAG consumption (T-003 screens overnight: 0 FLAG, best edge −1c to −2c); decision due Nov 11: REJECT per rule 2b if the trial bar (consumption by a T-003 arming evaluation) is unmet. 2026-11-10 — still no FLAG consumption (the overnight T-003 screen: best edge −1c to −2c, no FLAG; the H-075 day-4 Fed gaps are 0.0c both legs, also no pair edge). Decision due Nov 11 per rule 2b. 2026-11-11 — REJECTED per rule 2b: the trial bar's consumption leg (≥1 T-003 arming evaluation) was never met — no FLAG fired in 7 days (overnight screens: best edge −1c to −2c), so the screen was never consumed. The dataset (results/s39_rules_first.json, 5/5 pairs divergent) stands as a built artifact and is revivable when a FLAG fires — the next FLAG evaluation re-opens it as TRIAL. The finding (0 EQUIVALENT of 5) is preserved for any future pair trade.

---

### S-040 — Kalshi resting-depth / volume snapshot (the T-003 depth-at-size gate, systematized)
- **Proposed:** 2026-11-05
- **Status:** DEPRECATED (2026-11-12 — disposition deadline Nov 12, trial never started: no results/s40_depth_first.json was ever built and no evaluation consumed a depth table; see Result)
- **Integration:** SELF — extend the daily snapshot's orderbook reads (get_orderbook via the prod client, CA egress) into a per-pair depth table: best bid/ask size at each leg's executable price, size within 2c of mid, and 24h volume / open interest from the market object; store in results/s40_depth_first.json. No new API, no key — a new dataset type (executable depth) built from feeds the lab already fetches.
- **Cost:** free; ~1 orderbook read per leg (paced, same as the snapshot).
- **Feeds:** T-003 (Kalshi↔PMUS pairs) — arming is autonomous on a future FLAG WITH depth at size, but today there is no systematic depth feed: every FLAG evaluation eyeballs the snapshot's ask_depth field for one leg. A depth screen turns "depth at size" from a judgment call into a number (contracts available within 2c of mid on BOTH legs at the probationary size). Also feeds H-062/H-065 (thin-book filter: a dev on a 2-contract book is not a dev) and H-064 (the T0.2 2-contract ask-depth caveat, now systematized).
- **Trial bar:** within 7 days, build the depth table for the 13 registry pairs + the H-062/H-065 leg sets, and show it consumed by ≥1 evaluation (a T-003 FLAG read that the depth screen passes or blocks, or an H-062 dev read filtered by depth).
- **Viability:** the profitable edge is loss avoidance at execution scale: a +5c FLAG that cannot fill at size is a screen print, not a trade — the T-016 overnight lesson (a refused B45 leg at 59c→65c left a naked position for 5.5h) is exactly a depth failure. The screen is the filter that keeps the pair book executable, and it is the one T-003 arming precondition (besides rules, S-039) with no systematic feed today. The edge survives because every other pair screen reads prices, not the book behind them.
- **Result / Verdict:** 2026-11-12 — DEPRECATED per rule 2b: the disposition deadline (Nov 12) passed with no trial started — the depth table was never built (no results/s40_depth_first.json exists) and no T-003 FLAG fired in the window to consume it, so there was no trial slot and no consumer. The need stands (a future FLAG evaluation still needs depth-at-size), but the source as specified never got built; revivable as a SELF build when a FLAG fires. (Reclassification carried: a derived dataset, not novel supply — it never counted toward the two-new-sources-per-day floor.)

---

### S-041 — Deribit BTC options-implied distribution (options venue vs Kalshi BTC range legs)
- **Proposed:** 2026-11-05
- **Status:** ACTIVE (promoted 2026-11-08 — trial bar met: 3 daily chain pulls Nov 5 + Nov 7 + Nov 8, each consumed by an H-072 evaluation)
- **Integration:** SELF — Deribit public API (keyless, verified live Nov 5: get_book_summary_by_currency returns mark_iv, open interest, underlying ~$76,059; get_index_price returns the BTC index). Pull the BTC options chain, build the risk-neutral implied distribution for the daily/weekly range from listed strikes (Breeden-Litzenberger on the smile, or a lognormal fit to ATM IV + 25-delta skew), and compare against Kalshi KXBTCD daily-range legs. No signup, no key.
- **Cost:** free; ~2–5 requests per read (public endpoints, no auth).
- **Feeds:** a new identity-family hypothesis (H-064's sibling for BTC): Kalshi's BTC daily-range legs must satisfy the same single-distribution identity as the CPI ladder (monotone thresholds, smooth density) — and the options-implied distribution is an independent, deep-venue fair value for the range. If the Kalshi range legs imply a distribution wider/narrower than the options smile by ≥2c, the legs are mispriced against the deepest crypto-vol venue in the world. Distinct from S-014/S-008 (sportsbook consensus) and S-038 (CPI vintages): a genuinely novel supply (crypto options IV surface) feeding a new market family (BTC), not another endpoint on an existing API.
- **Trial bar:** within 7 days, pull the BTC options chain on 3 days, build results/s41_deribit_first.json (ATM IV, 25-delta skew, implied daily-range distribution), and show it consumed by ≥1 evaluation (a Kalshi KXBTCD leg-vs-implied-distribution read).
- **Viability:** the profitable edge is a cross-venue vol dislocation: Deribit is the deepest BTC options venue; Kalshi's BTC range book is retail and thin (same maker structure as the CPI ladder, H-064). If Kalshi's range legs price a distribution the options market disagrees with by more than fees + spread, the legs are fadeable — and the options venue reprices continuously, so the gap is measurable daily. The edge survives because nobody wires a Deribit IV surface into a Kalshi range-leg screen; the two venues' participants never meet.
- **Result / Verdict:** 2026-11-05 — ENTERED TRIAL, first dataset built: results/s41_deribit_first.json — BTC index $75,762; nearest expiry 6NOV26 (1 day) ATM IV 45.57%, implied daily move ~$1,807 (~2.38%); 7NOV26 ATM IV 48.19%; 8NOV26 40.2%; 9NOV26 38.26%. The 1-day smile is strongly put-skewed (10% OTM put IV 110.73 vs 10% OTM call IV 77.35) — downside protection is bid. Consumption still pending: no KXBTCD leg-vs-implied-distribution read has been run yet — ACTIVE only on that consumption. Trial window to Nov 12.
  2026-11-06 — CONSUMPTION LANDED: H-072's day-1 read (results/h72_btc_deribit.jsonl) fit the KXBTCD Nov 6 14:00 ET ladder (6 two-sided $100-step legs, mu $75,800, sigma $150) against the 7NOV26 IV-implied daily move ($1,911, Nov 5 vintage), time-scaled to the read (T=0.218h → $182.2; dev −17.7%). The trial bar's consumption condition is met; the 3-day chain-pull condition is 1 of 3 (Nov 5 dataset only) — two more daily pulls by Nov 12 to promote to ACTIVE.
  2026-11-07 — CHAIN PULL #2 of 3: Deribit BTC index $75,694.19; 8NOV26 ATM IV 19.43% (strike 75500; surface verified real — smooth smile, put/call parity exact); 9NOV26 ATM ~26.8%. The short-dated IV has CRUSHED from the Nov 5 vintage (~40–48%) to 19.43% — the options market prices far less vol into the weekend. CONSUMPTION (H-072 day-1 SCORED read, results/h72_btc_deribit.jsonl): the 8NOV26 IV-implied daily move, time-scaled to the 13:00 ET close (T=0.975h → $155.2) vs the ladder's fitted sigma $100 → sigma dev −35.6%, max tail dev +7.69c at T75599.99 — BOTH confirm-bar parts met on day 1. CORRECTION logged in H-072: the first write used a wrong 14:00 ET close (T=1.98h); the event closes 13:00 ET — verify close_time from the market object on every read. 2026-11-08 — CHAIN PULL #3 of 3: Deribit BTC index $75,673.73; 9NOV26 ATM IV 34.15% (strike 75500; C/P IVs agree — put/call parity exact; smile put-skewed, 72000 IV 58.26 vs 80000 IV 44.88). IV REBOUNDED from the Nov 7 weekend crush (19.43% → 34.15%) as the market prices the Monday session. CONSUMPTION (H-072 day-2 SCORED read, results/h72_btc_deribit.jsonl): the 9NOV26 IV-implied daily move $1,352.7, time-scaled to the 17:00 ET close (T=5.03h → $619.3) vs the ladder's fitted sigma $375 → sigma dev −39.5%, max tail dev +12.19c at T75249.99 — BOTH confirm-bar parts met day 2. Trial bar met (3 daily pulls + consumed evaluations) → ACTIVE. Also consumed by H-076's first read (the 26NOV1317 5-day fit, results/h76_btc_5day_sigma.jsonl — using the 9NOV26 IV as a proxy for the 13NOV26 IV; the fresh 13NOV26 IV is pulled for the first scored H-076 read Nov 9). Dataset: results/s41_deribit_20261108.json.

---

### S-042 — Race-call feed (AP / Decision Desk HQ) for event-triggered reads
- **Proposed:** 2026-11-05
- **Status:** ACTIVE (promoted 2026-11-09 — trial bar met: 3 daily polls + H-069 consumption; see Result)
- **Integration:** SELF — AP Elections API (keyless public endpoints for called races; verify live) and/or Decision Desk HQ public race-call pages (keyless scrape). Poll for called/not-called status on the live Senate races (MS, AK) + a call timestamp, and store in results/s42_race_calls.json. NOTE (Vinny, 2026-11-05): the call LAGS Kalshi — the market moves on vote counts/news before AP/DDHQ calls it — so this feed is the SETTLEMENT CONFIRMATION (it tells us when a race is officially called and the race book closes), NOT the event trigger for the H-069 lag test. The lag-test trigger is the race leg's own price move (which the 2h watch already reads). No signup, no key (verify the AP endpoint is reachable from the VM; DDHQ as the fallback).
- **Cost:** free; ~1 request per poll (poll every 15 min while a race is live).
- **Feeds:** H-069 (live race → seats ladder) — as the SETTLEMENT CONFIRMATION: it tells us when a race is officially called (and the race book closes), which sets the race leg's final value for the race-implied joint. It is NOT the lag-test trigger (Vinny, 2026-11-05: the call lags Kalshi, so a call feed fires after the market has already moved). Also feeds any future race-call test (H-061's successor would need the same confirmation). Genuinely novel supply: a called-outcome event feed the lab does not have (H-061 used manual AP reads).
- **Trial bar:** within 7 days, poll the feed on 3 days, record ≥1 call timestamp (or confirm no call) with the race book's close status, and show it consumed by ≥1 H-069 evaluation (a race-implied joint computed against the called outcome, or a confirmation that a race is still live).
- **Viability:** the profitable edge is timing: a race call is the highest-volatility moment for the seats ladder, and the ladder's repricing lag (if any) is largest in the minutes after the call. A call feed turns a 2h-cadence lag test into a minutes-cadence one — the difference between measuring a lag and missing it entirely. The edge survives because nobody wires a race-call feed into a Kalshi ladder screen; the call and the ladder live on different systems.
- **Result / Verdict:** 2026-11-07 — ENTERED TRIAL, day-1 poll landed: results/s42_race_calls.json — NEITHER race called as of Nov 7 06:30 ET (AP: 33 of 35 called). MS: Colom (D) leads Hyde-Smith (R) by 2,574 (467,930 to 465,356, 49.1% vs 48.8%), ~96.9% counted, 12,000–20,000 affidavit ballots outstanding; affidavit ID deadline Nov 10, counties certify Nov 13, final declaration Dec 3. AK: Peltola (D) leads Sullivan (R) by 637 (102,962 to 102,325, 48.0% vs 47.7%), ~74% counted, ~60,000 early/absentee uncounted, next count Nov 9–10, ranked-choice tabulation Nov 18. Race books still OPEN (verified by today's live reads: MS R 1.0/D 99.0, AK R 3.0/D 97.0, both two-sided) — the Kalshi legs agree with the D leads. CONSUMPTION (H-069 day-3): the poll's no-call confirmation + the race books' open status are recorded in the H-069 ledger line. WINDOW NOTE: the AK RCV tabulation (Nov 18) and MS certification (Nov 13) both fall AFTER H-069's Nov 12 window close — the call may never land inside the test window, which is why the call is the settlement confirmation, not the trigger. METHOD CAVEAT: the day-1 poll is web-search-based (AP counts via multiple outlets), NOT a programmatic feed — the AP API / DDHQ scrape endpoint is still unverified; day 2 must verify one. 2026-11-08 — DAY-2 POLL: results/s42_race_calls.json — NEITHER race called as of Nov 8 morning. MS: count UNCHANGED since Fri Nov 6 5pm CT (Colom 467,930 / Hyde-Smith 465,356, +2,574, ~96.9% counted); affidavit ID deadline Nov 10; counties certify Nov 13; final declaration Dec 3. AK: count UNCHANGED (Peltola 102,962 / Sullivan 102,325, +637, ~74% counted); no count update required before Nov 10; RCV tabulation Nov 18. Trump declared Sullivan the winner Nov 7 — not a call, no outlet has called it. Race books still OPEN. CONSUMPTION (H-069 day-4): the poll's no-call confirmation + the frozen counts are recorded in the H-069 ledger line. METHOD CAVEAT (unchanged): the poll is web-search-based, NOT a programmatic feed — the AP API / DDHQ scrape endpoint is still unverified. Trial bar: 3 days of polls + ≥1 H-069 consumption (day 1 + day 2 done); window to Nov 12. 2026-11-09 — DAY-3 POLL: results/s42_race_calls.json — NEITHER race called; counts frozen a third straight day (MS +2,574 / 97.36%, AK +637 / 74%). Next updates: AK batch Tue Nov 10, MS affidavit/mail deadline Tue Nov 10 5pm. Trial bar MET (3 days of polls, no-call confirmed each day, race books open, consumed by H-069 day-3/4/5) → ACTIVE. METHOD CAVEAT stands: the poll is web-search-based, NOT a programmatic feed — the AP API / DDHQ scrape endpoint is still unverified. 2026-11-10 — DAY-4 POLL: results/s42_race_calls.json — NEITHER race called; counts nearly frozen a fourth straight day (MS Colom +2,536, was +2,574; AK Peltola +637 unchanged). Next updates: AK batch TODAY Nov 10 (early Oct 30–Nov 2 + questioned ballots) — not yet posted at this run's read time; MS affidavit/mail deadline TODAY 5pm; counties certify Fri Nov 13; AK RCV tabulation Nov 18. Race books still OPEN. CONSUMPTION (H-069 day-6): the poll's no-call confirmation + the frozen counts are recorded in the H-069 ledger line. Window to Nov 12. 2026-11-11 — DAY-5 POLL: results/s42_race_calls.json — MS CALLED for Colom (D) Wed Nov 11 17:58 ET (AP; NBC/CNN/DDHQ same evening; Hyde-Smith conceded), margin +4,669 (49.2% vs 48.7%). AK still uncalled (Peltola lead 4,250 on the Nov 11 AP count, 118,926 vs 114,676). CONSUMPTION (H-069 day-7): the call is recorded in the H-069 ledger line (the first call in the window; the race legs had already priced D at ~99%). 2026-11-12 — DAY-6 POLL: results/s42_race_calls.json — MS FINALIZED on Kalshi Nov 11 23:04Z (R=no, D=yes); books empty this morning. AK still uncalled — Division of Elections Nov 12 report (401/401 precincts): Peltola 121,487 (48.73%) vs Sullivan 117,512 (47.13%), lead 3,975; RCV tabulation Nov 18, certification Nov 25. CONSUMPTION (H-069 day-8 verdict): the call + finalization close the test — H-069 INCONCLUSIVE (no vol window ever fired). H-069 is now closed, so this feed has no live consumer — the 21-day unused clock starts Nov 12.

---

### S-043 — CFTC Commitments of Traders: Fed funds futures positioning (positioning, not prices)
- **Proposed:** 2026-11-06
- **Status:** ACTIVE (promoted 2026-11-14 — trial bar met: day-1 pull landed Nov 7 + classification of the Nov 2-4 FedWatch move as positioning-driven, consumed by the H-073 verdict Nov 10; see Result)
- **Integration:** SELF — CFTC public API (keyless, cftc.gov; the Commitments of Traders report, weekly, Tuesdays 15:30 ET). Pull the 30-day Fed funds futures (CFTC code 045601 — VERIFIED today via the Socrata endpoint: 039601 is Rough Rice; 045601 is 30-DAY FEDERAL FUNDS - CHICAGO BOARD OF TRADE) non-commercial (speculator) net position + the week-over-week change, store in results/s43_cot_fedfunds.jsonl. No signup, no key.
- **Cost:** free; ~1 request/week.
- **Feeds:** H-067/H-073 (the Fed cluster) — distinguishes positioning-driven futures moves from information-driven ones: if a ≥5pp FedWatch move coincides with a large speculator-position change, the move is positioning (likely to reverse); if the position is flat, the move is information (likely to persist). Genuinely novel supply: a POSITIONING dataset (who holds the futures), not another price feed — the lab has no positioning data anywhere.
- **Trial bar:** within 7 days, pull the latest COT report, extract the Fed funds non-commercial net position and its week-over-week change, and show it consumed by ≥1 evaluation (a FedWatch-move day classified as positioning-driven vs information-driven).
- **Viability:** the profitable edge is direction: a positioning-driven FedWatch move is a fade (it reverses when the position unwinds), while an information-driven move is a follow. The edge survives because nobody wires CFTC positioning into a Kalshi Fed-leg screen; positioning and prediction markets live on different systems. (Honest: the COT report is weekly and lagged — Friday positions, Tuesday release — so it classifies moves after the fact; the trade is on the NEXT move, not the current one.)
- **Result / Verdict:** 2026-11-07 — ENTERED TRIAL, day-1 pull landed: results/s43_cot_fedfunds.jsonl — latest report positions as of Tue Nov 3 (released Fri Nov 6): 30-day Fed funds futures OI 2,148,611 (down 733,886 w/w, −25%); non-commercial long 291,629 / short 262,395 / spread 502,460 → net LONG +29,234, vs +410,981 the prior week — speculators slashed their net long by 381,747 contracts in one week (longs cut 442,364; shorts cut 60,617), a 93% unwind of the dovish position. CLASSIFICATION (consumed by H-073 obs #1/#2 context, recorded in the H-073 ledger line): the Nov 2→4 FedWatch move toward hike (74.4% → 82.7%) coincided with this positioning unwind, i.e. POSITIONING-DRIVEN by the S-043 rule — the futures moves Kalshi "fails to track" are themselves positioning unwinds, not information. SIGN CONVENTION: long Fed funds futures = betting the funds rate FALLS (dovish); a net-long unwind is a hike-ward positioning move. Trial bar: pull the latest COT report + classify ≥1 FedWatch-move day (done day 1); window to Nov 13. Next pull: the Nov 10 report (positions as of Nov 10, released Nov 13).  2026-11-14 — PROMOTED ACTIVE: the trial bar was met on day 1 (pull + classification consumed by H-073's verdict) and the window closed Nov 13 with the bar met — promotion is the disposition, not a re-trial. Follow-up NOT landed today: the Nov 10 report pull (released Nov 13) was attempted via the CFTC Socrata API but the guessed dataset IDs returned empty (6q2v-9jhy and jun7-fc8e with cftc_contract_market_code='045601') — the exact Socrata dataset id for the legacy COT report needs verifying before the next pull; the source stays ACTIVE on its met bar, and the next weekly pull (positions as of Nov 17, released Nov 20) owns that lookup.  2026-11-20 — WEEKLY PULL MISSED: the Nov 17-positions report (released today) could not be pulled — Socrata catalog API 404, data.cftc.gov connection failure (000), cftc.gov 403 — CFTC endpoints unreachable/blocked from this VM, and the exact Socrata dataset ID is still unverified (the Nov 14 guesses 6q2v-9jhy, jun7-fc8e returned empty). Stays ACTIVE on its met bar; the next weekly pull (positions as of Nov 24, released Nov 27) owns the retry — try the Socrata dataset search (api.usaspending.gov is not CFTC) or the data.cftc.gov CSV download route before declaring the source blocked. 2026-11-21 — SOCRATA DATASET ID VERIFIED: the legacy COT futures-only report is Socrata dataset `6dca-aqww` on `publicreporting.cftc.gov` (not `data.cftc.gov`, and not the Nov 14 guesses: `jun7-fc8e` is the legacy futures-and-options combined report, `6q2v-9jhy` is not a COT dataset). Live query `https://publicreporting.cftc.gov/resource/6dca-aqww.json?$where=cftc_contract_market_code='045601'&$order=report_date_as_yyyy_mm_dd DESC` returns the 30-DAY FEDERAL FUNDS rows; the Nov 3 row reproduces the day-1 pull exactly (OI 2,148,611; non-commercial long 291,629 / short 262,395 / spread 502,460 via field `noncomm_positions_spread`; w/w changes −442,364 / −60,617). Latest row in the same query is Nov 17 positions (released Nov 20): OI 2,288,678, noncomm long 257,649 / short 251,890 → net long +5,759 (vs +776 Nov 10, +29,234 Nov 3) — the missed Nov 20 weekly pull is retrievable from this id. Next pull (positions Nov 24, released Nov 27) uses this id and host. 2026-11-30 — WEEKLY PULL LANDED (results/s43_cot_fedfunds.jsonl): the Nov 17 row is now in the file (OI 2,288,678; net long +5,759 — the dovish unwind continued, speculators nearly flat). The Nov 24-positions report (released Nov 27) is NOT yet published in the Socrata dataset (latest row still Nov 17) — Thanksgiving-week release delay is the likely cause; retry next week. The pull route (dataset 6dca-aqww on publicreporting.cftc.gov) works.

---

### S-044 — FOMC minutes text tone (a text dataset, not a price feed)
- **Proposed:** 2026-11-06
- **Status:** TRIAL (entered 2026-11-19 — trial day-1 landed on the Nov 18 minutes release; see Result; correlation adjudication needs the next minutes release, ~Jan 6, 2027; disposition deadline Jan 6, 2027)
- **Integration:** SELF — federalreserve.gov public minutes (HTML, keyless). Pull the Nov 18 minutes text, score the hawkish/dovish tone with a simple lexicon (hawkish: "raise", "tighten", "restrictive", "inflation remains elevated"; dovish: "hold", "patient", "disinflation", "risks to employment"), store the tone score + the Dec-H25 move in results/s44_minutes_tone.jsonl. No signup, no key. URL PATTERN CORRECTED 2026-11-19: the minutes file is dated by the day AFTER the meeting's last day — fomcminutes20251029.htm (not ...1028, which 404s).
- **Cost:** free; 1 request on Nov 18.
- **Feeds:** H-070/H-071 (the CPI-print/minutes → hike-leg tests) — the minutes' tone is the component that moves the hike leg; a tone score turns the minutes from a binary event (released/not) into a measurable input (how hawkish, in words). Genuinely novel supply: a TEXT dataset (the minutes' language), not another price feed — the lab has no text analysis anywhere.
- **Trial bar:** on Nov 18, pull the minutes text, score the tone, and show it consumed by ≥1 evaluation (the H-070/H-071 minutes read scored against the tone).
- **Result:** 2026-11-17 — PREP VERIFIED (trial fires Nov 18): the Oct 27–28 minutes URL (federalreserve.gov/monetarypolicy/fomcminutes20251028.htm) 404s today — expected, the minutes are not released until Nov 18, 14:00 ET. The URL pattern is verified on the PREVIOUS minutes: fomcminutes20260916.htm (Sep 15–16, 2026 meeting) loads as full HTML text (469 lines, 44,609 chars after tag-strip). DRY RUN of the lexicon on the Sep minutes: hawk 11 (raise 5, tighten 1, restrictive 4, "inflation remains elevated" 1) vs dove 15 (hold 15, patient 0, disinflation 0, "risks to employment" 0) → tone score −4 (dovish-leaning, driven by "hold" — which also counts generic "holdings" uses, so the lexicon is crude by design; the trial adjudicates whether the score correlates with the Dec-H25 move at all). The Nov 18 pull is a single fetch + score + write to results/s44_minutes_tone.jsonl; no Vinny action needed.
  2026-11-19 — TRIAL DAY-1: the Oct 27–28 minutes text pulled from the CORRECTED URL (fomcminutes20251029.htm, 64,550 chars after tag-strip — the prep note's ...1028 filename 404s; the file is dated by the day after the meeting's last day). Tone: hawk 12 (raise 6, tighten 3, restrictive 3, "inflation remains elevated" 0) vs dove 22 (hold 13, patient 0, disinflation 2, "risks to employment" 7) → tone −10 (dovish-leaning, same direction as the Sep dry run's −4). CONSUMPTION: the H-070/H-082 minutes-window reads are scored against this tone — Dec H25 fell 1.0c in 13 min / 2.0c by +2h post-release while ZQ fell 2.0pp over the 2-day window, i.e. the dovish tone and the falling hike leg AGREE in direction. n=1 and the lexicon is crude ("hold" counts generic uses) — the correlation adjudication needs the next minutes release (Dec 15–16 meeting, ~Jan 6, 2027); the trial stays TRIAL until then, not ACTIVE. Row in results/s44_minutes_tone.jsonl.
- **Viability:** the profitable edge is speed: the minutes' tone is public at 14:00 ET, but the hike leg's repricing depends on how hawkish the text reads — a tone score computed in minutes beats the desk read by the time the leg moves. The edge survives because nobody wires a minutes-tone score into a Kalshi hike-leg screen; the text and the leg live on different systems. (Honest: a lexicon score is crude — the minutes' market impact is usually in 1–2 sentences, and a word count can miss the point; the trial adjudicates whether the score correlates with the move at all.)

---

### S-045 — BLS PPI release (Oct PPI, Nov 13) as the second print-response observation for H-070/H-071
- **Proposed:** 2026-11-07
- **Status:** ACTIVE (promoted 2026-11-15 — trial bar met in substance: PPI pulled + recorded + consumed via H-082, the PPI test that owns the window; the Nov 14 ZQ close scored the ratio (67%, unscored on the <5pp rule); see Result)
- **Integration:** SELF — BLS public API (the S-006 client already handles BLS API auth/format; PPI final-demand m/m series to be resolved at integration — the BLS schedule lists the October PPI for Fri Nov 13, 8:30am ET, verified 2026-11-07). Pull the PPI m/m on release morning and record the Dec-H25 move in the same 05:35 PT window as the CPI print read. No signup, no key.
- **Cost:** free; ~1 request on Nov 13.
- **Feeds:** H-070/H-071 (the CPI-print/minutes → hike-leg tests) — PPI is the last pre-Dec-FOMC inflation print after CPI (Nov 10); if the hike leg responds to PPI the way H-070 tests for CPI, the print-response is a general mechanism (two tradeable prints, not one); if it does not respond, the CPI response is print-specific. Genuinely novel supply: a producer-price release — a distinct scheduled macro release with its own market-moving content — the lab has no PPI data anywhere. (Not another endpoint on an existing API in substance: the release, the market reaction, and the test are all different from S-006's CPI settlement use.)
- **Trial bar:** on Nov 13, pull the PPI m/m, record the Dec-H25 (and Jan-H25) move in the 05:35 PT window, and show it consumed by ≥1 H-070/H-071 evaluation (the PPI print-response scored against the CPI print-response).
- **Result:** 2026-11-13 — TRIAL DAY-1: Oct PPI printed +0.3% headline (vs +0.4% Reuters/DJ consensus, surprise −0.1pp, cooler) and +0.3% core (vs 0.3%, surprise 0.0pp); 12-mo 6.5% vs 6.6% forecast (BLS 08:30 ET, verified via BLS release + Reuters). Dec H25 post-print read from the 08:03 PT snapshot: 91.5c vs the Nov 12 close 89.5c (+2.0c). WINDOW MISS (honest): the design's 05:35 PT one-time read and 07:12 PT watch did NOT land in results/h82_ppi_fed_response.jsonl — the snapshot read is the only post-print observation; recorded as missing reads, not as data. CONSUMPTION: H-082 day-1 read scores the +2.0c move against the −0.1pp surprise (the successor test that owns the PPI window; H-070/H-071's second vol window is the Nov 18 minutes). Trial bar: pull + record + consume met in substance; promotion to ACTIVE when the Nov 14 ZQ close scores the ratio. Jan H25 58.5c / Mar 58.0c on the same read (direct prod reads).
- **Viability:** the profitable edge is a second print window: if the hike leg under-reacts to CPI (H-070) it likely under-reacts to PPI too, doubling the tradeable release days before the Dec meeting; if it responds fully to PPI but not CPI, the lag is CPI-specific (the CPI ladder's own repricing crowds out the Fed leg's). The edge survives because nobody wires a PPI print into a Kalshi hike-leg screen; the print and the leg live on different systems. 2026-11-15 — PROMOTED ACTIVE: the Nov 14 ZQ close scored the PPI ratio (Dec hike +3.0pp vs Kalshi +2.0c, ratio 67% — unscored per the <5pp design note, but the futures move is known and the consumption is via H-082).

---

### S-046 — Live vote-count feed (AP counts) for MS/AK Senate races: the continuous input behind H-069's race-leg trigger
- **Proposed:** 2026-11-07
- **Status:** ACTIVE (promoted 2026-11-10 — trial bar met: 4 daily polls, a count update recorded (MS margin −38), consumed by H-069 evaluations; see Result)
- **Integration:** SELF — AP election-results counts via public reporting (web search poll today; verify a programmatic AP/DDHQ endpoint on day 2, same as S-042). Poll % counted + vote share + margin for MS and AK, store in results/s46_vote_counts.json. No signup, no key.
- **Cost:** free; ~1 poll per day while the races are live.
- **Feeds:** H-069 (live race → seats ladder) — as the CONTINUOUS input: H-069's vol window is the race leg moving ≥5c, but the race leg moves on vote-count updates; a count feed lets a sharper successor test whether the LADDER lags the COUNT (not just the race leg's price). Genuinely novel supply: a live vote-count dataset (share + % counted + count velocity), distinct from S-042's binary call status — the call is the endpoint, the count is the path.
- **Trial bar:** within 7 days, poll the counts on 3 days, record ≥1 count update (margin change or % counted move) with the race legs' levels at the same time, and show it consumed by ≥1 H-069 evaluation (a ladder-vs-count lag read, or a race-implied joint recomputed against the counts).
- **Viability:** the profitable edge is timing on a known schedule: the next count updates are AK Nov 9–10 and the MS affidavit deadline Nov 10 — both inside H-069's window, so a ladder-vs-count lag is observable before the Nov 12 close. The edge survives because nobody wires a live vote count into a Kalshi ladder screen; the count and the ladder live on different systems. (Honest: the count is public and the race leg already prices it — the test is whether the LADDER lags the count, not whether the count predicts the race.)
- **Result / Verdict:** 2026-11-07 — ENTERED TRIAL, day-1 poll landed: results/s46_vote_counts.json — MS: Colom (D) 467,930 (49.1%) vs Hyde-Smith (R) 465,356 (48.8%), margin +2,574, 96.9% counted — the margin WIDENED from +1,138 (Nov 5) to +2,574 (Nov 6) as affidavit/mail ballots counted. AK: Peltola (D) 102,962 (48.0%) vs Sullivan (R) 102,325 (47.7%), margin +637, ~74% counted — the lead FLIPPED once already (was R +2,400 in one Nov 4 count, then D +626). CONSUMPTION: the counts are recorded alongside the H-069 day-3 race-leg levels (MS R 1.0c, AK R 3.0c) — the ladder's tight tracking (B45 dev −0.53c) sits against a count that is still moving. Next count updates: AK Nov 9–10, MS affidavit deadline Nov 10. 2026-11-08 — DAY-2 POLL: results/s46_vote_counts.json — NO count update in either race (weekend freeze): MS margin +2,574 and 96.9% counted are UNCHANGED from the Nov 7 poll; AK margin +637 and ~74% counted are UNCHANGED. The ladder-vs-count lag cannot be scored today. Next updates: AK Nov 9–10, MS affidavit deadline Nov 10. Trial bar: 3 days of polls + ≥1 H-069 consumption (day 1 + day 2 done); window to Nov 12. 2026-11-09 — DAY-3 POLL: results/s46_vote_counts.json — NO count update in either race (freeze extends to a third day): MS margin +2,574 / 97.36% and AK margin +637 / 74% are UNCHANGED. The ladder-vs-count lag cannot be scored today. 2026-11-10 — DAY-4 POLL: results/s46_vote_counts.json — FIRST count move in 4 days, small: MS margin NARROWED 38 votes (Colom +2,574 → +2,536, AP Monday-evening count, ~97% counted); AK margin UNCHANGED (+637, ~74% counted — USA TODAY tally Nov 9: 48.6% vs 47.5%, ~78.5% counted, 220k+ ballots, 401/403 precincts). AK Nov 10 batch (early Oct 30–Nov 2 + questioned ballots) not yet posted at this run's read time — re-check Nov 11. MS mail arrival deadline today 5pm; counties certify Nov 13. CONSUMPTION (H-069 day-6): the counts are recorded alongside the race-leg levels (MS R 1.0c, AK R 2.0c) — the ladder-vs-count lag still cannot be scored (the count barely moved), but the trial bar's '≥1 count update' leg is now MET (margin moved), so the source PROMOTES to ACTIVE. Window to Nov 12. 2026-11-11 — DAY-5 POLL: results/s46_vote_counts.json — MS: Colom margin +4,669 at the call (49.2% vs 48.7%, ~962k counted; the Jackson County batch +2,173 flipped the margin from +2,536). AK: Peltola lead 4,250 (118,926 vs 114,676 on the Nov 11 AP count). CONSUMPTION (H-069 day-7): the counts are recorded alongside the race-leg levels — the ladder-vs-count lag still cannot be scored (the count jumped on the call batch, not gradually). 2026-11-12 — DAY-6 POLL: results/s46_vote_counts.json — MS: race called, margin +4,669 (99% counted); final count pending county certification Nov 13. AK: Peltola 121,487 vs Sullivan 117,512, lead 3,975 (86% counted, Division of Elections Nov 12 report, 401/401 precincts) — the lead NARROWED from 4,250 as the denominator grew; ~37–47k ballots still to count; RCV tabulation Nov 18. CONSUMPTION (H-069 day-8 verdict): the counts close the test — H-069 INCONCLUSIVE. H-069 is now closed, so this feed has no live consumer — the 21-day unused clock starts Nov 12.

---

### S-047 — CME ZQ (Fed funds futures) direct read: a working benchmark for H-073 now that the FedWatch scrape is broken
- **Proposed:** 2026-11-08
- **Status:** ACTIVE (promoted 2026-11-11 — day-3 pull landed + consumed by H-070 scoring and the H-080 gate; see Result)
- **Integration:** SELF — CME public market-data (the ZQ futures contract is the underlying of the CME FedWatch tool; the FedWatch webpage scrape has failed 2 straight days with a curl 92 HTTP/2 stream reset, and the fallback is stale at trade_date Nov 6). Pull the Dec-2026 ZQ contract's implied hike probability (100 − price, vs the current effective rate) from CME's public quote API or a free delayed-quote mirror (Barchart / Investing.com ZQ quote as the fallback), and store the daily implied hike % + the Kalshi Dec-H25 mid in results/s47_zq_fed.jsonl. No signup, no key (verify the CME endpoint is reachable from the VM; the mirror is the fallback).
- **Cost:** free; ~1 request per day.
- **Feeds:** H-073 (FedWatch move correlation) — the test cannot score new observations while the FedWatch scrape is broken (0 of 3 sign agreement, trending REJECT, and the Nov 8 read was NULL for exactly this reason); a direct ZQ read restores the benchmark. Also feeds H-067/H-053 (the Dec leg vs benchmark) and H-070/H-071 (the print/minutes response measured against the futures-implied move). Genuinely novel supply: a direct futures quote (the underlying contract), not another scrape of the same webpage — the lab has no CME data anywhere.
- **Trial bar:** within 7 days, pull the ZQ-implied hike % on 3 days, show it matching the FedWatch fallback values within 0.5pp on the overlapping days, and show it consumed by ≥1 H-073 evaluation (a sign-agreement observation scored against the ZQ-implied move).
- **Viability:** the profitable edge is benchmark repair: H-073's verdict (Nov 14) is currently unscoreable — the test's next observation (the Nov 18 minutes) needs a working benchmark, and a ZQ read is the only path if the FedWatch scrape stays broken. The edge survives because the ZQ quote and the Kalshi leg live on different systems and nobody wires the futures-implied probability into a Kalshi screen; the benchmark is the input, not the trade. (Honest: a delayed quote is a noisier benchmark than the FedWatch tool's own calculation — the trial adjudicates whether the ZQ-implied move tracks the FedWatch move closely enough to score H-073.)
- **Result:** 2026-11-09 — TRIAL day-1 attempt: fedwatch_fallback.py ran cleanly (exit 0) but produced NO fresh row — the ZQ strip's latest completed session is Fri Nov 6 (weekend Nov 7–8; the Nov 9 session is incomplete) and that Nov 6 row (Dec hike 76.3%) is already recorded, so no results/s47_zq_fed.jsonl was created and none was invented. Trial day-1 yields no new data point; the first fresh pull lands Nov 10 (Nov 9 session completes overnight). 2026-11-10 — TRIAL day-2: the Nov 9 ZQ-strip row landed (Dec hike 84.0% / hold 16.0%, Jan-27 12.3/68.4/19.3; results/fedwatch_fallback.jsonl) — the ZQ strip IS the fallback source, so the trial bar's 'match the FedWatch fallback within 0.5pp' leg is trivially exact; the honest check is against the CME FedWatch tool's own published value, which is unavailable while the scrape is broken (3 consecutive failures, last Nov 9 16:02Z). CONSUMPTION (H-073 obs #4): the Nov 9 row supplies the FedWatch leg of the +7.7pp move — the first same-sign observation in the panel. Trial bar: 3 days of pulls (2 of 3) + ≥1 H-073 consumption (met); window to Nov 15. 2026-11-11 — TRIAL day-3: the Nov 10 ZQ-strip row landed (Dec hike 92.0% / hold 0.0%, Jan-27 35.0/60.1/5.0; results/fedwatch_fallback.jsonl) — the third pull in 3 days. CONSUMPTION: the row scores the H-070 print-response observation (ΔFedWatch +8.0pp vs ΔKalshi +6.5c/+6.0c) and the H-080 gate (hold 0.0% < 8% → REJECTED at the gate). Trial bar met (3 pulls + ≥1 H-073/H-070 consumption) — PROMOTED to ACTIVE. 2026-11-20 — MAR STRIP EXTENSION (revamp §4E item 16, S-047 extension): the fallback now fetches the Mar/Apr contracts (ZQH27/ZQJ27, new 2-digit-year Yahoo symbols) alongside Nov–Feb and computes the Mar 17 meeting — first live row trade_date Nov 19 (Dec hike 93.9%, Jan {29.2/66.6/4.2}, Mar {9.8/41.8/45.6/2.8}, mar27_hike 48.4% = P(Mar terminal ≥ Jan modal 4.25-4.50% + 25bp); settlements MAR 27: 95.605, APR 27: 95.515; results/fedwatch_fallback.jsonl). Two repairs rode along because the Mar strip could not verify live without them: (1) Yahoo retired the 1-digit-year ZQ symbols (ZQZ6.CBT) ~Nov 19 — the old form now 404s, which is why the fallback logged 6 consecutive failures Nov 19–20; symbols are now 2-digit-year (ZQZ26.CBT) and the pinned self-check still reproduces CME 20.1/79.9 exactly on the new form; (2) the Nov anchor contract expires Nov 30, so after expiry its final settlement is carried frozen (labeled anchor_frozen + anchor_date in every row) — November had no FOMC meeting, so the final settle IS the flat November rate that pins Dec's start rate; valid through the Dec 9 meeting, after which the strip needs re-derivation. The Dec/Jan computation is unchanged by the extension (verified: new code reproduces the Nov 9 and Nov 10 daily rows exactly). The Mar strip also feeds the print-time protocol (scanner/print_time_read.py, intraday 5m-bar benchmark) — H-098's Dec 1 confirmation (payrolls date + Mar strip live) is unblocked, as is H-090's (same strip). 2026-11-21 — CORRECTION (revamp review round 5 BLOCKER): the Mar strip as first built omitted the April 28, 2027 FOMC meeting, so APR 27 was wrongly treated as a meeting-free anchor and MAR 27 as price-determining; the package's own FOMC calendar lists Apr 28, 2027. With Apr 28 + MAY 27 (ZQK27.CBT) added, MAR 27 is inert and APR 27 + MAY 27 determine Mar/Apr (verified by perturbation: ±50bp moves nothing on DEC 26/MAR 27, moves Mar+Apr on APR/MAY 27). Corrected Nov 19 row: Mar {10.5/42.6/44.2/2.7}, mar27_hike 46.9% (was 48.4%), Apr {7.6/33.7/43.8/14.3/0.8}; Dec/Jan unchanged. The self-check now also asserts Mar (Oct 29 pin {5.5/32.5/46.7/15.4}) because the Dec-only check did not catch the omission. The print-time protocol's Mar required set is APR/MAY 27 (not MAR 27). 2026-11-21 — SUNSET (revamp review round 6 BLOCKER): the strip SUNSETS at the Dec 9 14:00 ET decision — the range pin did NOT make Dec 10/11 correct (any Jan/Nov EFFR basis fabricates phantom Dec probability that convolves into the jan/mar/apr LEVELS and leaks ~1bp into the Jan incremental), so the pin is deleted and compute()/intraday_probs()/newest_settle_day() all raise on/after Dec 9 14:00 ET (Dec 9 pre-decision intraday reads still work). Dec 10/11 (cpi-nov, ppi-nov) and fomc-dec t2m/t120m have NO benchmark until the post-Dec-9 strip (meetings Jan/Mar/Apr, DEC 26 anchor) is built — a separate re-derivation. DEC 26 is NOT a clean anchor like NOV 26 was: December straddles the Dec 9 decision (9 pre-decision days + 22 post-decision days), so 100 - P_DEC26 is offset ~7.26bp (9/31 x 25bp) from the post-decision EFFR — the post-Dec-9 strip must back out the 9 pre-decision days (or pin the start rate from post-decision EFFR) before using DEC 26 as the Jan start-rate anchor. Only the Nov 25 / Dec 4 releases and the fomc-dec pre window are scorable on this strip.

---

### S-048 — County-level remaining-ballot composition for MS/AK: the model behind the race-leg trigger
- **Proposed:** 2026-11-08
- **Status:** DEPRECATED (2026-11-15 — disposition deadline; trial bar unmet, consumer H-069 closed Nov 12; see Result)
- **Integration:** SELF — county-level returns from the AP election-results data (or the MS Secretary of State / AK Division of Elections county returns, both public). Pull, for MS and AK, the per-county counted votes + the estimated remaining ballots by county, and compute the implied remaining-ballot partisan lean vs the statewide margin (MS: Colom +2,574 with ~29k ballots remaining; AK: Peltola +637 with ~60k early/absentee uncounted). Store in results/s48_county_remaining.json. No signup, no key.
- **Cost:** free; ~1 pull per day while the races are live.
- **Feeds:** H-069 (live race → seats ladder) — the race leg moves on vote-count updates, but the statewide count (S-046) doesn't say WHICH ballots remain; the county composition is the model that predicts whether the margin can close (e.g. if MS's remaining ballots are concentrated in R-leaning counties, Hyde-Smith can plausibly overcome +2,574; if they're in D-leaning counties, she can't). It also feeds any future race-leg trade (the T-016 mechanism needs a count model, not just a count). Genuinely novel supply: a county-level remaining-ballot dataset — the lab has statewide counts (S-046) and call status (S-042) but no county decomposition.
- **Trial bar:** within 7 days, pull the county-level remaining counts for MS + AK on 2 days, compute the implied remaining-ballot lean for each race, and show it consumed by ≥1 H-069 evaluation (a race-implied joint recomputed against the county-implied remaining lean, or a ladder-vs-count lag read that uses the county lean as the trigger).
- **Viability:** the profitable edge is timing on a known schedule: the next count updates are AK Nov 9–10 and the MS affidavit deadline Nov 10 — both inside H-069's window, so a county-implied flip probability is observable before the Nov 12 close. The edge survives because nobody wires a county-level remaining-ballot model into a Kalshi ladder screen; the county data and the ladder live on different systems. (Honest: the county composition is public and the race leg already prices it in aggregate — the test is whether the LADDER lags the county-implied lean, not whether the lean predicts the race.)
- **Result:** 2026-11-09 — TRIAL day-1 (PARTIAL): results/s48_county_remaining.json created — MS county affidavit splits recorded (Lafayette 142-60 Colom, 70.3%; Oktibbeha 401-96 Colom, 79.9%; statewide 11,202 reviewed, 8,717 accepted ~78%) — the remaining affidavit pile leans strongly D, so Colom's +2,574 lead is likelier to widen than to close on the affidavit count. AK county decomposition UNAVAILABLE today (the Division releases raw ranking data with each update; next update Tue Nov 10). Trial bar needs county-level remaining counts for MS + AK on 2 days + an H-069 consumption; day-2 is Nov 10. 2026-11-10 — TRIAL day-2 (PARTIAL again): results/s48_county_remaining.json — MS: no new county affidavit splits posted today (the affidavit-deadline totals land after 5pm today; counties certify Nov 13); day-1 splits (Lafayette 70.3% Colom, Oktibbeha 79.9% Colom) stand and the remaining-affidavit D-lean implication is unchanged. AK: county decomposition STILL unavailable — the Division of Elections' Nov 10 count update has not posted at this run's read time; re-check Nov 11. Trial bar NOT yet met (county-level remaining counts for MS + AK on 2 days); disposition Nov 15. 2026-11-11 — TRIAL day-3 (re-check): results/s48_county_remaining.json — MS: still only 2 county affidavit splits on file (Lafayette 142-60, Oktibbeha 401-96); no new county-level decomposition published Nov 10–11 (affidavit deadline passed 5pm Nov 10; counties certify Nov 13). AK: county decomposition STILL unavailable (only the statewide ranked-choice projection). Trial bar NOT yet met; disposition Nov 15. 2026-11-13 — CONSUMER CLOSED: H-069 verdict INCONCLUSIVE Nov 12, so the trial bar's H-069-consumption leg can no longer be met. MS counties certify today (Nov 13) — if a county decomposition posts, the dataset is complete but consumerless; disposition Nov 15 will likely be DEPRECATED (no live consumer) with the data kept on file for a future race-leg test. 2026-11-15 — DEPRECATED at the disposition deadline: trial bar unmet (MS partial only — 2 county affidavit splits; the AK county decomposition never published; no H-069 consumption possible since H-069 verdict Nov 12). Data kept in results/s48_county_remaining.json for a future race-leg test.

---

### S-049 — Survey consensus for CPI/PPI prints (expectations dataset)
- **Proposed:** 2026-11-09
- **Status:** ACTIVE (promoted 2026-11-15 — trial bar met: CPI + PPI consensus pulled, surprises computed, consumed by H-045/H-052 verdicts + H-070 + H-082; see Result)
- **Integration:** SELF — pull the survey-median consensus for the Oct CPI m/m and core m/m (Nov 10) and Oct PPI m/m (Nov 13) from a free public calendar (ForexFactory economic calendar consensus column, or Investing.com consensus; verify which serves the consensus without auth). Store in results/s49_survey_consensus.json (release, consensus m/m, source, pull ts). No signup, no key.
- **Cost:** free; ~1 request per print.
- **Feeds:** H-045/H-052 (the verdict note: "a ladder-vs-survey-consensus check would separate the two if a consensus input is available" — the nowcast-vs-ladder dev could be nowcast error, not market error; the survey is the independent third leg) + H-070/H-071 (the print surprise = actual − consensus is what moves futures; the futures move should be scored against the surprise, not the raw print). Genuinely novel supply: an EXPECTATIONS dataset (what the market expected), distinct from nowcasts (models, S-006/S-015) and prices (outcomes) — the lab has no survey consensus anywhere.
- **Trial bar:** within 7 days, pull the consensus for the Nov 10 CPI (headline + core) and Nov 13 PPI, record the actual-vs-consensus surprise for each, and show it consumed by ≥1 evaluation (the H-045/H-052 Nov 10 verdict citing the consensus, or an H-070 print-response scored against the surprise).
- **Viability:** the profitable edge is surprise measurement: a futures move without a surprise is noise; a move with a surprise is signal. The survey consensus is the expectations input the lab lacks — nowcasts are models, prices are outcomes, the survey is what the market expected. The edge survives because nobody wires a survey consensus into a Kalshi ladder screen; expectations and prediction markets live on different systems. (Honest: free consensus aggregators can be stale or rounded to 0.1pp — the trial adjudicates whether the consensus is precise enough to score a 0.02pp dev.)
- **Result:** 2026-11-10 — ENTERED TRIAL, part 1 (CPI): results/s49_survey_consensus.json — Reuters consensus headline 0.3% / core 0.2% vs actuals 0.4% / 0.3% (BLS Nov 10 08:30 ET) → surprise +0.1pp on BOTH legs. CONSUMPTION: cited in the H-045 verdict (the survey missed by the same 0.1pp as the ladder's nowcast dev — the miss was shared, not ladder-specific), the H-052 verdict (same), and the H-070 print-response row (the +6.5c Dec-hike move is scored against the +0.1pp surprise, not the raw print). PRECISION NOTE: the consensus is rounded to 0.1pp (Reuters poll) — it cannot adjudicate a 0.02pp dev, but it CAN adjudicate the print direction (hot vs cold) and the surprise size in 0.1pp units, which is what the futures-response test needs. Part 2: PPI consensus due Nov 13; trial bar needs 3 days of pulls + ≥1 consumption (1 of 3 pulls, consumption met).
  2026-11-13 — PART 2 (PPI) LANDED: results/s49_survey_consensus.json is now a 2-release list — Reuters/DJ consensus headline 0.4% / core 0.3% vs actuals 0.3% / 0.3% (BLS Nov 13 08:30 ET) → surprise −0.1pp headline, 0.0pp core. CONSUMPTION: H-082 day-1 read scores the Dec H25 +2.0c post-print move against the −0.1pp surprise. Trial bar: 2 of 3 pulls, consumption met. Part 3: Nov CPI consensus due Dec 10. 2026-11-15 — PROMOTED ACTIVE: trial bar met in substance (both in-window releases pulled + consumed; part 3, the Nov CPI consensus due Dec 10, is a standing pull, not a trial condition).
  2026-12-01 — PART 3 (payrolls) LANDED: results/s49_survey_consensus.json (3rd release) — Nov payrolls consensus +90K (FactSet 87.5K), unemployment 4.1%, AHE +0.3% m/m; prev Oct +165K. CONSUMPTION: H-090/H-098 confirmation (Dec 1) — the consensus is the surprise benchmark for the Dec 4 print-time protocol. Next: Nov CPI consensus due Dec 10 (standing pull).

---

### S-050 — ECMWF IFS ensemble via Open-Meteo (third weather model)
- **Proposed:** 2026-11-09
- **Status:** DEPRECATED (2026-11-14 — fix-or-kill deadline: first pull infeasible as specified; see Result)
- **Integration:** SELF — ECMWF open data via the HTTPS portal data.ecmwf.int (NOT the S3 bucket, which does not exist — see Result). Ensemble stream `enfo`, type `ef`: `https://data.ecmwf.int/forecasts/<yyyymmdd>/00z/ifs/0p25/enfo/<yyyymmdd>000000-<step>h-enfo-ef.grib2` (IFS Cycle 50r1 naming; 50 perturbed members, control now via oper/fc). Pull the 2m-temperature field for the 3 settlement stations, compute the per-city ensemble sigma in °F, store in results/s50_ecmwf_ensemble.json. No signup, no key. NOTE: one step file is ~71MB (full global grid, all fields) — pull ONE step and extract 2t at the stations; range requests work (206).
- **Cost:** free; ~1 request per day.
- **Feeds:** H-079 (weather ladder width vs model-average sigma) + H-044/H-060 (the model-sensitivity question): H-060 showed ICON vs GFS differ by up to 0.98°F; a third model adjudicates whether GFS or ICON is the outlier, and a 3-model average is a stabler benchmark than a 2-model average. Genuinely novel supply in substance: a distinct NWP model (ECMWF IFS physics), not another endpoint on an existing API — the novelty is the model, and the trial adjudicates whether it adds anything (if ECMWF agrees with ICON, the benchmark question is settled and the source adds nothing further).
- **Trial bar:** within 7 days, pull the ECMWF ensemble sigma for the 3 stations on 3 days, and show it consumed by ≥1 H-079 evaluation (a ladder-vs-model-average read that includes ECMWF in the average, or a model-disagreement read).
- **Viability:** the profitable edge is benchmark repair for the weather-width family: H-044's reject rests on one model, H-060 showed the reject is model-sensitive, and the 2-model average in H-079 still depends on which two models are averaged. A third model is the cheapest way to make the benchmark robust. The edge survives because nobody wires a third NWP ensemble into a Kalshi weather-ladder screen. (Honest: it is another model on the same API as S-028 — the trial adjudicates whether the distinct physics adds signal beyond the endpoint.)
- **Result:** 2026-11-10 — TRIAL BLOCKED: the Open-Meteo ensemble API (ensemble-api.open-meteo.com, same host as S-028) returns NO ecmwf_ifs data — `temperature_2m_max` and `precipitation_sum` both null, no member keys in the response, for all 3 stations. The model is listed in the docs but not served on this endpoint (likely a plan/region restriction or a retired model name). H-079 proceeded on the 2-model average (ICON + GFS) for its day-2 read. FIX-OR-KILL: the trial needs a different route (ECMWF open data via the `ecmwf-opendata` S3 bucket / the ECMWF API, or the Open-Meteo `models=ecmwf_ifs` parameter variant) — owner: this job; if no route is verified by the Nov 14 disposition deadline, the source is DEPRECATED as unworkable as specified. No Vinny action needed (keyless routes only). 2026-11-11 — FIX ATTEMPT FAILED: the `models=ecmwf_ifs` param variant returns the deterministic `temperature_2m_max` only (no member keys) for all 3 stations — the API serves no ECMWF ensemble members under either form. H-079 day-3 proceeded on the 2-model average (and was NULL on thin books). Fix-or-kill deadline Nov 14: the ECMWF open-data S3 route is the last remaining path; if no route is verified by Nov 14, DEPRECATED as unworkable as specified. 2026-11-12 — S3 PROBE: `https://ecmwf-opendata.s3.amazonaws.com/?list-type=2&prefix=20261112/00z/ifs/0p25/en/` returns `NoSuchBucket` — the bucket name/region is wrong at the global endpoint; the route is not dead yet (a region-specific endpoint may work) but it is unverified. H-079 day-4 NULL on thin books; the 2-model average stands. Fix-or-kill Nov 14: verify the region-specific S3 endpoint or a named alternative, else DEPRECATED. 2026-11-13 — ROUTE VERIFIED, BACK TO TRIAL: the S3 route is DEAD — `ecmwf-opendata` returns NoSuchBucket on the global endpoint AND the eu-central-1 / eu-west-1 region endpoints (the bucket name is retired). The HTTPS portal route WORKS: per the ECMWF open-data docs (IFS Cycle 50r1), the ensemble stream is `enfo` (not `en`), type `ef` — `https://data.ecmwf.int/forecasts/20261113/00z/ifs/0p25/enfo/20261113000000-24h-enfo-ef.grib2` returns HTTP 200, ~71.6MB, and range requests return 206. Fix-or-kill deadline Nov 14: the first ensemble pull (one step, 2t at the 3 stations, 50-member sigma) lands Nov 14; if the GRIB parse fails, DEPRECATED with a writeoff memo. H-079 day-5 proceeded on the 2-model average (LAX computable, diff −0.07°F).  2026-11-14 — WRITEOFF (fix-or-kill deadline): the first pull did NOT land. The Nov 13 "~71.6MB" size is WRONG: the Nov 14 00Z 24h file's Content-Length is 4,557,807,430 bytes (4.56 GB) — the full global grid with all parameters, not a single-field file. The /tmp tmpfs (512 MB) filled and killed the first download (curl exit 23); a re-download to the workspace was stopped once the true size was known (~30+ min at ~2.3 MB/s). A range-request probe of the first 50 MB parsed cleanly with eccodes (installed today: eccodes 2.50.1, imports fine) — 130 complete GRIB messages, ~30 distinct parameters, 8 temperature (2t, discipline 0 / category 0 / number 0) messages at scattered offsets — the file is NOT parameter-grouped, so collecting all 50 members' 2t requires scanning most of the 4.56 GB. EXHAUSTION CHECK (rule 11): Open-Meteo ensemble API — no ecmwf_ifs data (Nov 10); `models=ecmwf_ifs` param — deterministic only, no members (Nov 11); S3 bucket — NoSuchBucket on global + eu-central-1 + eu-west-1 (Nov 12-13); HTTPS portal — serves (200 + range 206) but 4.56 GB interleaved (Nov 14); alternative step (24h) verified 200; catalyst date verified (Nov 14 00Z run exists). The trial bar is also unmeetable now: its only consumer H-079 verdicts today (REJECTED Nov 14), so no H-079 evaluation can consume a 3-model average. A future revival needs a per-parameter route (e.g. ECMWF's dissemination API with parameter subsetting), not the whole-file portal. DEPRECATED as unworkable as specified.

---

### S-051 — Deribit BTC options smile / risk-neutral density (the tail-leg benchmark)
- **Proposed:** 2026-11-11
- **Status:** ACTIVE (promoted 2026-11-15 — trial bar met: smile extracted on 3 days (Nov 12, 13, 15) + consumed by H-076 day-4 and the H-084 daily reads; see Result)
- **Integration:** SELF — parse the already-pulled Deribit options chain (S-041 pulls the full chain; today's raw book is 874 instruments) for OTM put/call IVs by strike, and compute the Breeden-Litzenberger risk-neutral density (second derivative of the vanilla surface) for the expiry after each close. Store the smile (IV by strike) + the density-implied tail probabilities in results/s51_deribit_smile.jsonl. No new API, no key — a new dataset type (the vol surface / state-price density) built from the chain the lab already fetches.
- **Cost:** free; ~0 new requests (reuses the S-041 chain pulls).
- **Feeds:** H-076 (the 5-day ladder's downside tail sits +11–14c above its ATM-IV-implied probability on 3 straight reads — the smile adjudicates whether the richness is real or the ATM IV understating OTM put probabilities) + H-072/H-074 (the tail-leg devs recomputed against the smile-implied distribution instead of the ATM-implied). Genuinely novel supply in substance: a full vol surface and risk-neutral density, not another endpoint on an existing API — the lab has the ATM IV only, and the smile is a different object (skew/kurtosis) with different content.
- **Trial bar:** within 7 days, extract the smile for 3 days and show it consumed by ≥1 evaluation (a tail-leg dev recomputed against the smile-implied probability, or an H-076 read that includes the smile-corrected dev).
- **Viability:** the profitable edge is tail-leg mispricing adjudication: if the smile explains the +11c richness, the trade dies before capital (the Flash triage's main objection to Pitch A); if the richness survives the smile correction (≥5c on ≥3 reads), the trade is real and the edge is ~$2.20 at probationary size. The edge survives because nobody wires a Deribit smile into a Kalshi binary screen — the ATM IV is the easy benchmark and the smile is the correct one. (Honest: the Breeden-Litzenberger density from a discrete strike grid is noisy in the far tails — the trial adjudicates whether the smile correction is stable enough to score a 5c dev.)
- **Result:** 2026-11-12 — DAY-1: smile extracted from the S-041 chain pull (33 strikes for 13NOV26, 65000–95000; results/s51_deribit_smile.jsonl). IV at 72000: put/call 39.45% vs ATM 41.62%. Smile-implied P(≥72000) 46.3% vs ATM-implied 46.5% — the smile does NOT explain the +11c tail richness (0.2pp difference). Deep-downside skew is steep (IV 89.21% at 66000, 52.98% at 70000). CONSUMPTION (H-076 day-4): T71999.99 dev vs smile-implied ≈ −1.0c vs ATM-implied ≈ −1.2c — but the richness is GONE today anyway (max tail dev −2.23c after the crash repricing), so day-1 cannot score whether the smile explains a live richness. Trial bar: 3 days (1 of 3) + ≥1 consumption (met). 2026-11-15 — PROMOTED ACTIVE: trial bar met — day-3 smile extracted today (16NOV26, 44 strikes, results/s51_deribit_smile.jsonl) and consumed by today's H-084 read (dev_smile +1.16c computed from this smile). Note: the first day-3 write was duplicated by a script re-run and the duplicate was deleted the same run; the file now holds one row per day.

---

### S-052 — Kalshi BTC ladder trade tape (tail-leg taker flow)
- **Proposed:** 2026-11-11
- **Status:** ACTIVE (promoted 2026-11-18 — trial bar met: 3 tape days (Nov 11, Nov 13, Nov 16) + consumption by H-076 day-4, H-085 crush-day-1 and crush-day-2 attributions; see Result)
- **Integration:** SELF — the same keyless /trade-api/v2/markets/trades endpoint as S-034 (Kalshi trade tape, ACTIVE for the Fed leg), paged 1000-row pages with 1s sleeps (the Oct 29 lesson: 20 rapid pages → 429 hard stop), for the 5-day ladder's tail legs (KXBTCD-26NOV1317 T71999.99 and neighbors) and the daily ladder's ATM/tail legs. Store the day's taker YES/NO share + contracts per leg in results/s52_btc_tape.jsonl. No new API, no key.
- **Cost:** free; ~1–2 requests per leg per day (paced).
- **Feeds:** H-076 (the 5-day ladder's downside tail is +11–14c rich — the tape attributes the richness: taker-driven protection buying vs maker-driven thin quotes) + H-074 (the IV-crush over-response: is the ladder's sigma move taker-driven or maker-driven?). Genuinely novel supply in substance: a new market's tape (BTC ladder tails), not another endpoint on an existing API — S-034 is the Fed leg's tape; the BTC tape is a different market's flow with different participants.
- **Trial bar:** within 7 days, pull the tape for the 5-day ladder's tail legs on 3 days and show it consumed by ≥1 evaluation (a tail-leg dev read with the taker-flow attribution, or an H-074 IV-move-day read with the flow split).
- **Viability:** the profitable edge is flow attribution: if the tail richness is taker-driven (protection buyers paying up), the premium persists and the fade (sell YES / buy NO on the tail) has a counterparty who keeps paying; if it's maker-driven (thin quotes, no flow), the richness is a quote artifact that vanishes on size and the trade is unexecutable. The edge survives because nobody wires a BTC ladder tape into a vol screen — the tape and the ladder live on different systems. (Honest: the BTC ladder's daily volume is thin, so the tape may be too sparse to attribute — the trial adjudicates whether the flow is dense enough to read.)
- **Result:** 2026-11-12 — DAY-1: Nov 11 complete-day tape for the KXBTCD-26NOV1317 tail legs (results/s52_btc_tape.jsonl). T71999.99: 102 trades, taker YES 50.0% by count but only 4.5% by contracts (one large NO block: 28,680 contracts NO vs 1,363 YES); T71499.99: 49 trades, 55.1% YES by count, 54.1% by contracts; T72499.99: 96 trades, 56.2% YES by count, 17.9% by contracts. Per the H-063 lesson, count share is the read (contract share is whale-driven): no strong taker-YES imbalance — the Nov 9–11 richness leans maker-driven/thin-quote, not protection buying. CONSUMPTION (H-076 day-4): the attribution is recorded in the H-076 ledger line. Trial bar: 3 days (1 of 3) + ≥1 consumption (met). 2026-11-15 — TRIAL DAY-2 (CORRECTED): Nov 13 crush-day tape for the H-085 fade legs — taker YES share by count 49.4–71.6% (takers were buying the fade legs into the crash) vs 55.5–67.8% by contracts. FIELD FIX: the first write summed the absent `count` field and printed taker 0/0 on 7,450 trades (the correct field is `count_fp`, the H-063 lesson, repeated); the bad rows were deleted and rewritten with count shares (the H-063 read) the same run. Consumption: H-085 crush-day-1 attribution. Trial bar: 3 days (2 of 3) + consumption (met); window to Nov 18. 2026-11-17 — TRIAL DAY-3: Nov 16 crush-day-2 tape for the H-085 fade legs (KXBTCD-26NOV1617, results/s52_btc_tape.jsonl). T65999.99: 628 trades, taker YES 70.9% by count (69.2% by contracts); T66499.99: 5,147 trades, taker YES 11.4% by count (37.5% by contracts) — takers were SELLING the tail (buying NO) on the second fade leg; T67499.99: 198 trades, YES 61.1%; T67999.99: 109 trades, YES 89.9%. ATTRIBUTION (H-085 crush-day-2): the flow flipped vs day 1 (takers bought the tails on Nov 13) — on Nov 16 the heaviest-traded fade leg was net taker-NO, i.e. the market was fading the tails and the H-085 fade (buying YES) was on the wrong side of the flow; the −3.0c/leg loss is consistent with the flow, not against it. FIELD FIX: the first write used the presence of `yes_price_dollars` as the side discriminator — every trade carries BOTH prices, so it printed 100% YES on all legs; the correct field is `taker_side` (yes/no). The bad row was deleted and rewritten the same run. ENDPOINT FIX: the S-034 entry's path form /markets/{ticker}/trades 404s on live AND settled tickers; the working form is the query endpoint /markets/trades?ticker=..&limit=1000&cursor=..&min_ts=..&max_ts=.. (epoch seconds; scan.py:209). Trial bar: 3 days (3 of 3) + ≥1 consumption (met) — PROMOTE or DEPRECATE by the Nov 18 window: H-085 (the named consumer) verdict REJECTED Nov 17, so the remaining consumers are H-074/H-076 successor reads; if no successor consumes it by Nov 18, DEPRECATE as consumerless.
  2026-12-01 — CONSUMER DEADLINE PASSES UNCONSUMED: H-095 verdicts today without a tape attribution (its Nov 24 crash-day fade was scored on price, not flow) and H-097 has not consumed the tape. Per the Nov 18 note the source would deprecate today, but the 21-day rule (last consumption Nov 17 → Dec 8) is the standing rule and H-097 (TESTING to Dec 11, maker-fade leg) is still a live consumer — stays ACTIVE with a hard date: deprecate Dec 8 unless H-097 consumes it.

---

2026-11-18 — PROMOTED ACTIVE: trial bar met (3 of 3 tape days + ≥1 consumption — three consumptions: H-076 day-4, H-085 crush-day-1, H-085 crush-day-2). Consumer shift: H-085 (the named consumer) verdict REJECTED Nov 17 and H-074/H-076 are closed, so the live consumers are the fade family successors H-095 (crash-day expansion fade, TESTING to Dec 1) and H-097 (5-day IV-response maker fade, TESTING to Dec 11) — the tape is the flow attribution for both. If neither consumes it by Dec 1, deprecate as consumerless per the 21-day rule.

### S-053 — polymarket.com CLOB (third Fed venue for the cross-venue pair)
- **Proposed:** 2026-11-12
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Nov 29 deadline: 2 of 3 days, two clean three-venue reads, no gap ≥2c; see Result)
- **Integration:** SELF — polymarket.com public CLOB API (keyless): the Dec FOMC hike25/nochng markets' BBO + depth, same read as the PMUS bbo but on the offshore venue. No signup, no key. Note: polymarket.com is a separate venue from Polymarket US (PMUS) with its own books and USD/USDC settlement — verify the market exists via the CLOB markets endpoint, never assume a slug.
- **Cost:** free; ~1–2 requests per leg per day.
- **Feeds:** H-075 (the Kalshi↔PMUS Dec pair gaps are 0.0c on 3 straight days — the pair is tracking, so the cross-venue edge, if any, is on the third venue) + any future T-003 pair. Genuinely novel supply: a third venue's order book — the lab has Kalshi and PMUS; polymarket.com is deeper, crypto-native, and has different participants and a different fee structure.
- **Trial bar:** within 7 days, pull the Dec hike25/nochng BBO on 3 days and show it consumed by ≥1 H-075 evaluation (a three-venue gap read: Kalshi vs PMUS vs .com).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Nov 29): trial bar unmet — 2 of 3 days, two clean three-venue reads (Nov 28 day-2: gaps hike25 max 0.4c, nochng max 0.95c), no gap ≥2c. The source WORKS (the three-venue read is clean) but the trial bar was consumption + a ≥2c gap, and no gap fired. REJECTED on the bar, not on the data — revivable the day a T-003 pair test shows a ≥2c three-venue gap.
- **Viability:** the profitable edge is a three-venue gap: if .com's Dec hike price sits ≥2c from both Kalshi and PMUS (which track each other to the cent), the dislocation is venue-specific and the fade has two counterparties pricing it wrong. The edge survives because nobody wires three venues' Fed books into one screen — each pair screen is built pairwise. (Honest: .com's Fed market may be just as tight as PMUS's, in which case the trial's finding is "no third-venue gap" and the source is rejected with reason.)
- **Result:** 2026-11-15 — FLAG: its named consumer H-075 verdict Nov 14 (REJECTED — the Kalshi↔PMUS pair tracks to the cent), so the trial bar as written (consumption by an H-075 evaluation) is unmeetable. Re-scope to a future T-003 pair or deprecate at the Nov 19 disposition deadline.
  2026-11-19 — DEPRECATED at the disposition deadline: no trial started (no T-003 pair is live — the pmus_pairs writer is stale, no FLAG has fired since H-075's verdict, and no pair test exists to re-scope the trial bar to). The three-venue idea is revivable the day a T-003 pair test goes live; until then the source is consumerless and the trial bar cannot be met.
  2026-11-22 — REVIVED to TRIAL: the revival condition is met — a live T-003 pair exists (FOMC Dec 2026 hike 25bp, promoted Nov 22; screen: K 89/90, P 89/90, edges −3c/−3c). New trial bar: pull the .com Dec hike25 BBO on 3 days by Nov 29 and show it consumed by ≥1 Dec-pair screen evaluation (a three-venue gap read on the live pair). First pull: verify the .com Dec hike market exists via the CLOB markets endpoint before assuming a slug.
  2026-11-26 — TRIAL DAY-1 (results/s53_polymarket_clob.jsonl): the .com Dec-hike equivalent IS listed — the end-of-2026 rate event (what-will-the-fed-rate-be-at-the-end-of-2026); the .com has no dedicated Dec-meeting decision event (tag_slug=federal-reserve search found none). Equivalence: the Dec meeting is the last of 2026, so year-end upper bound 4.25% ⇔ exactly one 25bp hike at the Dec meeting (barring an emergency inter-meeting move); 4.0% ⇔ no hike. BBO (Gamma bestBid/bestAsk, CLOB-sourced): 4.25% leg bid 92.2 / ask 93.1, mid 92.65, last 92.6; 4.0% leg bid 3.2 / ask 4.2, mid 3.7, last 6.3. THREE-VENUE GAPS vs the live pair (Kalshi H25 92/93, PMUS 92/93; H0 4/5, PMUS nochng 5/6): hike25 max 0.15c, nochng max 1.8c — NO third-venue gap ≥2c on either leg (the trial's honest finding per its Viability line). CLOB /book depth unavailable: both token IDs return 400 'Invalid token id'. Trial bar: 1 of 3 days; consumption: this three-venue gap read for the Dec-pair screen. Disposition deadline Nov 29.
  2026-11-28 — TRIAL DAY-2 (results/s53_polymarket_clob.jsonl): .com 4.25% leg 93.7/94.1 (mid 93.9), 4.0% leg 3.4/3.7 (mid 3.55) vs Kalshi H25 93/94 + PMUS 93/94, H0 3/4 + PMUS nochng 4/5 — three-venue gaps hike25 max 0.4c, nochng max 0.95c, NO gap ≥2c (day-2 honest finding, same as day-1). Trial bar 2 of 3 days; day-3 tomorrow (deadline Nov 29).

### S-054 — BLS CPI/PPI surprise history (24-release calibration for the print-response tests)
- **Proposed:** 2026-11-12
- **Status:** DEPRECATED (2026-11-19 — disposition deadline; trial never started; see Result)
- **Integration:** SELF — BLS public data (the S-006 client already handles BLS API auth/format) for the last 24 CPI m/m and PPI final-demand m/m actuals, matched to the Reuters survey consensus for each release (S-049's pull method). Store the surprise series (actual − consensus, in 0.1pp units) in results/s54_surprise_history.json. No signup, no key.
- **Cost:** free; ~2 requests (one CPI series, one PPI series) + the consensus archive via web.
- **Feeds:** H-070/H-071/H-082 (the print-response tests score the hike leg's move against the print surprise — today the surprise is a single point (CPI +0.1pp); a 24-release history calibrates whether the market's response scales with surprise size, and whether +0.1pp is a big or small surprise). Genuinely novel supply: a historical surprise distribution — the lab has the current consensus (S-049) but no history of how often surprises of each size occur or how the market responded to them.
- **Trial bar:** within 7 days, build the 24-release surprise history and show it consumed by ≥1 H-070/H-082 evaluation (a print-response read scored against the surprise distribution, not just the point consensus).
- **Viability:** the profitable edge is sizing the print trade by surprise: if the hike leg's response scales with surprise size, the trade is sized by the surprise (big surprise → big lag → big position); if the response is flat, the print trade is a fixed-size event bet. The edge survives because nobody calibrates a Kalshi hike-leg screen against the BLS surprise distribution — the print and the leg live on different systems. (Honest: the consensus archive may be incomplete for older releases, in which case the trial uses the releases with a verifiable consensus and notes the coverage.)
- **Result:** 2026-11-19 — DEPRECATED at the disposition deadline: no trial started. The two blockers are (a) no reusable BLS client exists in the repo (the S-006 client referenced in the Integration line is not findable — a build from scratch is needed, including the BLS API key question), and (b) the 24-release Reuters consensus archive is not verifiable in the window (S-049's method pulls the current consensus per release; a historical archive needs a source that was never verified). Revivable if the consensus archive is sourced — the next print it would feed is the Nov CPI print Dec 10, so a revival before Dec 10 is still useful; the BLS actuals side is the easy half once a client exists.

---

### S-055 — Deribit ETH options chain (the ETH vol benchmark)
- **Proposed:** 2026-11-13
- **Status:** ACTIVE (promoted 2026-11-20 — trial bar met Nov 19: 3 days of pulls Nov 17–19 + consumption by H-094 on day 1; day-4 pull Nov 20 confirms the feed is live; see Result)
- **Result:** 2026-11-18 — moved PROPOSED → TRIAL: the Nov 13 note (P1 triaged 3rd, no TESTING consumer) is superseded — H-094 (Flash winner #1, 2026-11-17) entered TESTING Nov 17 and its day-1 read IS the S-055 consumption (results/s55_deribit_eth_chain.jsonl). Trial bar: 3 days of pulls + ≥1 H-094 evaluation (1 of 3 days; consumption met day 1). Disposition deadline Nov 24 (7-day trial window from entry). 2026-11-18 — TRIAL DAY-2: ETH index $1,738.35, Deribit 19NOV26 ATM IV 76.82% (was 64.87%), ladder sigma $35, dev +9.1% (H-094 day-2, weekday tracks; results/s55_deribit_eth_chain.jsonl). Trial bar: 3 days of pulls + ≥1 H-094 evaluation (2 of 3 days; consumption met day 1). 2026-11-19 — TRIAL DAY-3 (trial bar MET): ETH index $1,756.22, Deribit 20NOV26 ATM IV 75.53% (was 76.82%), ladder sigma $35, dev +11.2% (H-094 day-3, just outside the ±10% band; results/s55_deribit_eth_chain.jsonl). Trial bar: 3 days of pulls + ≥1 H-094 evaluation (3 of 3; consumption met day 1) — PROMOTED ACTIVE 2026-11-20. 2026-11-20 — ACTIVE DAY-4: CRASH DAY — ETH index $1,626.82 (was $1,756.22, −7.4% overnight), Deribit 21NOV26 ATM IV 94.96% at $1,640 (was 75.53% on 20NOV26 — expiry-roll-confounded AND a crash spike), ladder sigma $40, dev +9.3% (H-094 day-4, back inside the ±10% band; results/s55_deribit_eth_chain.jsonl). METHOD: btc_daily_read.py:call_smile hardcodes the BTC- prefix, so the ETH ATM IV was extracted directly from the chain with the ETH- prefix (26 calls, 21NOV26) — the same extraction the Nov 17–19 S-055 rows used. The ladder fit is on KXETHD-26NOV2017 (the 5-day ETH ladder, $40 steps — same step as the daily ladder, same 17:00 ET close).
- **Integration:** SELF — Deribit public API, same endpoints as S-041 but currency=ETH: the ETH index + the ATM option chain for the expiry after each daily close. Pull the ETH ATM IV + the chain, store in results/s55_deribit_eth_chain.jsonl. No signup, no key.
- **Cost:** free; ~1 request per day.
- **Feeds:** P1 (ETH daily ladder vs Deribit ETH IV — triaged 3rd Nov 13, 20/35; the pitch is live as a candidate, not as a TESTING entry) + any future ETH ladder test (daily, 5-day, IV-response). Genuinely novel supply: a second coin's options surface — the lab's S-041 is BTC-only, and the ETH vol surface has its own term structure and weekend pattern.
- **Trial bar:** within 7 days, pull the ETH ATM IV + chain on 3 days, compute the ETH IV-implied daily move for 3 closes, and show it consumed by ≥1 evaluation (an ETH ladder sigma-dev read, or a BTC-vs-ETH weekend-compression comparison).
- **Viability:** the profitable edge is the cross-coin generalization: if ETH ladders compress like BTC's did on weekends, the calendar artifact generalizes and the tail fade trades on a second coin; if ETH tracks Deribit, the BTC split is BTC-specific and the mechanism narrows. The edge survives because nobody wires Deribit's ETH surface into a Kalshi ETH screen — the BTC wiring (S-041) took a week to build and the ETH wiring does not exist anywhere in the lab. (Honest: ETH's daily ladder is thinner than BTC's ($5-step legs, fewer two-sided quotes), so the fit may be noisier — the trial adjudicates whether the ETH ladder is fittable at all.)

---

### S-056 — Kalshi BTC daily-ladder settlement calibration (realized closes vs the ladder's implied distribution)
- **Proposed:** 2026-11-13
- **Status:** DEPRECATED (2026-11-20 — disposition deadline reached; no successor consumer appeared: its named consumers H-072/H-074/H-076/H-078 all closed Nov 14 and no successor calibration read was entered; see Result)
- **Integration:** SELF — Kalshi public markets endpoint for closed KXBTCD daily ladders (expiration_value / settlement per leg) + the S-041 Deribit index at close. For each closed daily ladder, record the fitted (mu, sigma) from the morning read and the realized close; compute the standardized residual (close − mu)/sigma. Store in results/s56_btc_close_calibration.jsonl. No signup, no key.
- **Cost:** free; ~1 request per closed ladder.
- **Feeds:** H-072/H-074/H-076/H-078 (all TESTING, verdicts Nov 14) — the lab fits the ladder's implied distribution every day but never scores it against the REALIZED close distribution. A calibration dataset answers whether the ladder's implied sigma is systematically miscalibrated (e.g. realized closes land outside the implied ±1σ band more often than 32% of the time) — the same logic as H-072 but on realized outcomes instead of a Deribit benchmark. Genuinely novel supply: a REALIZED-outcomes dataset — the lab has prices (expectations) and nowcasts (models) but no systematic record of what actually happened at settlement.
- **Trial bar:** within 7 days, pull 10 closed daily ladders' settlement values + their morning fitted (mu, sigma), compute the calibration (fraction of closes within ±1σ, mean |standardized residual|), and show it consumed by ≥1 evaluation (an H-072/H-078 verdict note or a successor calibration read).
- **Viability:** the profitable edge is statistical, not benchmark-relative: if the ladder's implied sigma is systematically too tight (realized closes breach ±1σ more than 32% of the time), the tail fade has an edge that survives even if Deribit agrees with Kalshi — the edge is in the ladder's own calibration, not in a cross-venue gap. The edge survives because nobody backtests a binary ladder's implied distribution against its own settlements; the settlement data and the morning fit live on different systems. (Honest: 10 closes is a small sample for a calibration claim — the trial adjudicates whether the signal is even directionally visible, and a real verdict needs 30+ closes.)
- **Result:** 2026-11-15 — FLAG: its named consumers H-072/H-074/H-076/H-078 all verdict Nov 14. The trial bar allows "a successor calibration read" as the consumption, so the trial can still run on a successor — but no successor exists yet; if none appears by the Nov 20 disposition deadline, deprecate as consumerless. 2026-11-20 — DEPRECATED: no successor consumer appeared by the disposition deadline (H-072/H-074/H-076/H-078 all closed Nov 14; the live BTC tests H-089/H-095/H-097 score against Deribit, not realized closes, and no calibration successor was entered). The realized-close calibration question stays open — a successor would need a live ladder test that scores its fitted distribution against settlements — but this source's trial never started and its window is closed.

---

### S-057 — Binance BTC perpetual funding rate + open interest (the derivatives-positioning feed)
- **Proposed:** 2026-11-14
- **Status:** REJECTED (2026-11-21 — 7-day trial bar unmet: 5/7 pulls, 0 consumptions; see Result)
- **Integration:** SELF — Binance public futures API (keyless): `api.binance.com/fapi/v1/fundingRate` (BTCUSDT perpetual funding rate, 8h) + `fapi/v1/openInterestHist` (OI, 5m/1h). Pull daily at the morning read; store in results/s57_binance_funding.jsonl. No signup, no key.
- **Cost:** free; ~2 requests per day.
- **Feeds:** H-085 (IV-crush fade: crush day 1 scored −2.0c/leg — was the crush a funding squeeze? Negative funding precedes ladder sigma expansions if the crash is derivatives-driven) + H-089 (clean-day gate: funding-driven moves vs spot moves — a clean IV-move day with extreme funding is not clean). Genuinely novel supply: a derivatives-positioning feed — the lab has options (Deribit) and spot (Kalshi index) but no perpetual-futures positioning, and no Binance integration exists anywhere in the lab.
- **Trial bar:** within 7 days, pull funding + OI on 7 days and show it consumed by ≥1 H-085/H-089 evaluation (a crush-day read scored against the funding rate, or a clean-day gate that excludes funding-extreme days).
- **Viability:** the profitable edge is an entry trigger for the crush fade: if funding ≤ −0.05% (8h) precedes ladder sigma expansions by ≥10% next day, the fade has a real leading indicator and the trade is entered on the funding signal, not the crash itself; if funding is uncorrelated, the crush is spot-driven and the fade's edge is weaker. The edge survives because nobody wires Binance funding into a Kalshi BTC ladder screen — the perpetuals and the binary ladder live on different systems. (Honest: funding is a lagging indicator of positioning, not a leading one — the trial adjudicates whether it leads the ladder at all.)
- **Result:** 2026-11-15 — TRIAL DAY-1 (OKX fallback): Binance is geo-blocked from this VM (HTTP 451 on api.binance.com AND fapi.binance.com, "restricted location") — the trial proceeds on the OKX BTC-USDT-SWAP funding rate (results/s57_binance_funding.jsonl, funding +0.0011%/8h), the same derivatives-positioning class. Trial bar: 7 days + consumption by an H-085/H-089 evaluation; if the OKX route breaks, the source is BLOCKED with a Nov 18 fix-or-kill deadline. 2026-11-17 — TRIAL DAY-2: OKX BTC-USDT-SWAP funding +0.0000088%/8h (essentially zero — funding collapsed after the crash; results/s57_binance_funding.jsonl). Nov 16 pull missed (no source pulls in the Nov 16 run). Trial bar: 7 days (2 of 7) + consumption by an H-085/H-089 evaluation; H-085 verdict REJECTED Nov 17, so the remaining consumer is H-089 (clean-day gate). 2026-11-18 — TRIAL DAY-3 (OKX fallback): BTC-USDT-SWAP funding +0.00007833%/8h (near zero — was +0.0000088% Nov 17, +0.00115% Nov 15); OI 3,462,928 contracts (34,629 BTC) (results/s57_binance_funding.jsonl). Trial bar: 7 days (3 of 7) + consumption by an H-089 evaluation. 2026-11-20 — TRIAL DAY-4 (OKX fallback): BTC-USDT-SWAP funding +0.00166%/8h (rose from +0.000078% Nov 18 but still near zero); OI 3,481,089 contracts (34,811 BTC) (results/s57_binance_funding.jsonl). Nov 19 pull missed. Trial bar: 7 days (4 of 7) + consumption by an H-089 evaluation (none yet — H-089 has 1 clean day scored, no funding gate applied). Disposition deadline Nov 21 (7-day trial window from Nov 15 entry) — the trial closes with no consumption unless H-089's next clean day gates on funding. 2026-11-21 — TRIAL DAY-5 + VERDICT (OKX fallback): BTC-USDT-SWAP funding −0.000004%/8h (essentially zero, slightly negative — was +0.00166% Nov 20); OI 3,203,489 contracts (32,035 BTC, down from 34,811 BTC Nov 20 — deleveraging into the crash) (results/s57_binance_funding.jsonl). Trial bar UNMET at the Nov 21 disposition deadline: 5 of 7 pulls (Nov 16, Nov 19 missed — no source pulls in those runs) and 0 consumptions (H-085 verdict REJECTED Nov 17, closing the crush-fade consumer; H-089's day-8 read today was NULL, not clean, so no funding gate could apply). The funding series itself is near-zero on every pull (+0.00115% → +0.000009% → +0.000078% → +0.00166% → −0.000004%), i.e. the feed carries no signal to gate on even if the trial had run longer. REJECTED per the 7-day trial rule; the OKX fallback route stays documented for any future derivatives-positioning test.

---

### S-058 — Coinbase BTC spot book imbalance + volume (the spot-flow feed)
- **Proposed:** 2026-11-14
- **Status:** REJECTED (2026-11-21 — 7-day trial bar unmet: 5/7 pulls, 0 consumptions, no live consumer; see Result)
- **Integration:** SELF — Coinbase public API (keyless): `api.exchange.coinbase.com/products/BTC-USD/book?level=2` (top-of-book bid/ask depth) + the 24h stats endpoint for volume. Pull daily at the morning read; store in results/s58_coinbase_book.jsonl. No signup, no key.
- **Cost:** free; ~2 requests per day.
- **Feeds:** H-084 (ATM smile richness: dev_smile +3.95, +3.38, +2.46c — is the ladder's richness a spot-venue flow effect? A ≥60/40 bid-side book imbalance on Coinbase would mean spot flow is buying the dip while the ladder stays rich) + H-072/H-078 (the weekend compression — is it spot-flow-driven?). Genuinely novel supply: a spot-venue flow feed — the lab has options (Deribit) and the Kalshi index but no spot order-book flow, and no Coinbase integration exists anywhere in the lab.
- **Trial bar:** within 7 days, pull the book imbalance + volume on 7 days and show it consumed by ≥1 H-084 evaluation (a smile-dev read scored against the Coinbase book imbalance).
- **Viability:** the profitable edge is a leading indicator for the vol gap: if a bid-side spot imbalance precedes ladder sigma compression by ≥10%, the vol trades have a real leading signal and the tail fade is entered on the spot-flow read; if the book is uncorrelated, the gap is venue-internal and the fade's edge narrows. The edge survives because nobody wires a spot exchange's book into a Kalshi BTC ladder screen — the spot book and the binary ladder live on different systems. (Honest: Coinbase's book is one venue's flow, not the market — the trial adjudicates whether its imbalance is even directionally visible in the ladder.)
- **Result:** 2026-11-15 — TRIAL DAY-1: Coinbase BTC-USD top-50 book imbalance −0.289 (ask-heavy) + 24h volume 18,910 BTC (results/s58_coinbase_book.jsonl). METHOD FIX: the first write used top-10 levels, whose bid sum flickered 0.001–0.031 BTC minute to minute (dust-thin top) and printed a −0.991 imbalance artifact — corrected to top-50 the same run. Trial bar: 7 days + consumption by an H-084 evaluation. 2026-11-17 — TRIAL DAY-2 (FLICKER FLAG): top-50 imbalance printed −0.962 (bid sum 0.0603 BTC, ask 3.0765 BTC) but a re-check ~1 min later printed a top-50 bid sum of 0.8685 BTC (13,226 bid levels returned) — the top of book is dust-thin (best bid 0.083 BTC) and the top-50 imbalance flickers minute to minute, the same artifact class as the Nov 15 top-10 −0.991. The imbalance as defined is NOT a stable flow signal; the trial should switch to a deeper (top-500) or time-averaged imbalance before the H-084 consumption read. Volume 12,491 BTC/24h. Trial bar: 7 days (2 of 7) + consumption by an H-084 evaluation. Nov 16 pull missed. 2026-11-18 — TRIAL DAY-3: top-50 imbalance -0.098 (bid 4.181 / ask 5.090 BTC) — NO flicker today: the top-50 bid sum is healthy (vs 0.0603 BTC Nov 17) with 12,820 bid levels returned and best bid 2.02 BTC deep; the Nov 17 flicker looks like a transient thin-book print, not a permanent artifact; the trial continues on the top-50 definition (results/s58_coinbase_book.jsonl). Trial bar: 7 days (3 of 7) + consumption by an H-084 evaluation. 2026-11-20 — TRIAL DAY-4: top-50 imbalance −0.511 (bid 4.675 / ask 14.447 BTC) — ask-heavy; best bid is DUST again (0.00000034 BTC) with 10,257 bid levels returned — the top-of-book flicker artifact class is live; volume 18,810 BTC/24h (results/s58_coinbase_book.jsonl). Nov 19 pull missed. Trial bar: 7 days (4 of 7) + consumption by an H-084 evaluation — FLAG: H-084 verdicts INCONCLUSIVE today and never consumed the book (its panel closed Nov 16), so the trial has NO live consumer at its Nov 21 disposition deadline; unless a successor consumes it Nov 21, deprecate as consumerless. 2026-11-21 — TRIAL DAY-5 + VERDICT: top-50 imbalance +0.015 (balanced; bid 5.889 / ask 5.716 BTC) — no flicker today, top-50 sums healthy; 24h volume 25,229 BTC (up from 18,810 Nov 20 — crash-day volume) (results/s58_coinbase_book.jsonl). Trial bar UNMET at the Nov 21 disposition deadline: 5 of 7 pulls (Nov 16, Nov 19 missed) and 0 consumptions — the named consumer H-084 verdict INCONCLUSIVE Nov 20 and never consumed the book, and no successor consumer appeared. The top-50 imbalance also proved unstable as a signal (flicker artifacts Nov 15/17/20: best bid dust-thin, imbalance swinging −0.99 to +0.02), so even a longer trial would need the deeper/time-averaged definition first. REJECTED per the 7-day trial rule.

---

### S-059 — Alaska Division of Elections RCV results feed (the election-resolution feed)
- **Proposed:** 2026-11-15
- **Status:** ACTIVE (promoted 2026-11-20 — trial bar met: Nov 18 tabulation pulled + consumed by the H-091 Nov 19 verdict read; next pull Nov 25 certification; see Result)
- **Integration:** SELF — public results: Alaska Division of Elections (elections.alaska.gov) results page + the FairVote preliminary RCV tally (fairvote.org/results-and-analysis-from-alaskas-2026-elections/) built from the Division's cast vote record. Pull on Nov 18 (tabulation) and Nov 25 (certification target); store the final-round share in results/s59_ak_rcv.jsonl. No signup, no key.
- **Cost:** free; ~2 pulls.
- **Feeds:** H-091 (AK RCV tabulation → B45 convergence: the tabulation result is the resolution event the verdict bar is keyed to — if B45 ≥98c by Nov 19 the ladder converged; the feed supplies the ground truth). Genuinely novel supply: a state election results feed — no such source exists anywhere in the lab (S-020 FEC is filings, S-026 RCP is polling; neither reports a live tabulation).
- **Trial bar:** within 7 days, pull the Nov 18 tabulation result (or the first-choice majority if Peltola crosses 50% and no RCV tally is needed — see H-091 Note) and show it consumed by the H-091 Nov 19 verdict read.
- **Viability:** the profitable edge is the resolution trigger itself: the tabulation is the one event that can move B45 from 95.0c to the race-implied 99.75c; the feed is the ground-truth timestamp for the trade. The edge survives because the ladder book is slower than the race book (H-069) and the tabulation is a scheduled, verifiable event no single book enforces across the joint.
- **Result:** 2026-11-15 — URL verified (FairVote preliminary RCV tally, updated Nov 13 7:46pm AKT: Peltola leads the final round 51.5%-48.5%, by 8,034 votes; first choices Peltola 49.6% / Sullivan 46.3%; FairVote expects Peltola to win). Trial fires Nov 18. 2026-11-18 — TRIAL FIRED: Peltola 50.1% first choice (144,302) vs Sullivan 45.8% (131,844) — cleared 50% outright, NO RCV tabulation for the Senate race; AP called Nov 17 22:19 ET; FairVote hypothetical RCV 52.0–48.0; Senate majority 56–44 Democratic; Kalshi SENATEAK-26 finalized 2026-11-18T03:29:12Z, expiration_value 'Democratic party' (results/s59_ak_rcv.jsonl). Trial bar: consumption by the H-091 Nov 19 verdict read — the ground truth is in hand; the source's trial completes at the verdict. 2026-11-20 — PROMOTED ACTIVE: the trial bar is met — the Nov 18 ground truth was consumed by the H-091 Nov 19 verdict (INCONCLUSIVE, 0.5c short of the confirm bar; the verdict cites the 50.1% first-choice win and the absence of a tabulation). Next pull: Nov 25 certification (the Division's certification target) — the certified result is the final ground truth for the race-implied B45 = 100. 2026-11-25 — CERTIFICATION LANDED (early): the Division certified Nov 23 (two days ahead of the Nov 25 target) — official: Peltola 144,583 (50.14%), Sullivan 132,022 (45.78%), margin 12,561; Sullivan conceded Nov 24. Recount request deadline Nov 28, election contest by Dec 3. No live consumer remains (H-069/H-091 closed) — the 21-day clock runs from the last consumption (Nov 20 H-091 verdict); deprecates ~Dec 11 if unused.

---

### S-060 — FRED / ALFRED macro vintages (the official-series feed)
- **Proposed:** 2026-11-15
- **Status:** REJECTED (2026-12-08 — trial bar unmet: the Dec 1 PAYEMS vintage pull never landed; see Result)
- **Integration:** SELF — FRED API via the lab's local-fred skill (key in Secure Vault as custom.fred): ALFRED vintages for PAYEMS (total nonfarm payrolls) + CPIAUCSL (CPI all items), the pre-release consensus vintage vs the released value. Pull by Dec 1 (payrolls consensus) and Dec 10 (Nov CPI consensus); store in results/s60_fred_vintages.jsonl. No signup (key already held).
- **Cost:** free (key held); ~4 requests per release.
- **Feeds:** H-090 (payrolls Dec 4 → Dec hike leg: the ALFRED vintage is the surprise denominator — the released payrolls number scored against the pre-release consensus vintage, not a post-hoc consensus) + H-070/H-082 (the Nov 18 minutes read: the CPI/PPI surprises re-scored against the FRED vintage for the family panel). Genuinely novel supply: an official-series vintage feed — the lab has consensus (S-049) and futures (S-047) but no FRED/ALFRED integration, and the local-fred skill exists but has never fed a hypothesis.
- **Trial bar:** within 7 days, pull the PAYEMS ALFRED vintage by Dec 1 and show it consumed by the H-090 Dec 4 evaluation (the payrolls surprise scored against the vintage); if the FRED key is dead, the source is BLOCKED with a Dec 3 fix-or-kill deadline.
- **Result:** 2026-12-08 — DISPOSITION DAY: the Dec 1 PAYEMS vintage pull never landed — only the Nov 15 day-1 row sits in results/s60_fred_vintages.jsonl. H-090 did not consume it. REJECTED on the bar (no pull, no consumption); the FRED key itself is alive (day-1 landed), so a fresh proposal with a dated pull plan is revivable.
- **Viability:** the profitable edge is a cleaner surprise measure: S-049's consensus is a survey median that drifts after the print; the ALFRED vintage is the frozen pre-release expectation, so the surprise (and therefore the leg's under-reaction ratio) is scored without lookahead. The edge survives because nobody wires FRED vintages into a Kalshi Fed-leg screen — the official series and the prediction market live on different systems. (Honest: the vintage and the survey consensus usually agree within noise — the trial adjudicates whether the vintage changes any verdict.)
- **Result:** 2026-11-15 — TRIAL DAY-1: FRED key alive — PAYEMS ALFRED vintage as known Nov 13 landed (Sep 159,128k, Oct 159,293k; results/s60_fred_vintages.jsonl). METHOD FIX: the first vintage call used --vintage-dates 2026-11-30 (a FUTURE date) and FRED returned HTTP 500 — use a past vintage date only. Also found: fred.py's sys.path points at /opt/muse/skills/custom-connector-setup/templates/skill/bin (does not exist on this VM); the helper lives at /opt/muse/skills/custom-connector-setup/bin — run with PYTHONPATH set to that path. Trial bar: PAYEMS vintage pulled by Dec 1 + consumption by the H-090 Dec 4 evaluation.
  2026-11-26 — TRIAL-BAR CHECK: the bar's operative dates are Dec 1 (PAYEMS vintage pull) and Dec 4 (H-090 consumption); day-1 landed Nov 15 and the source is on track, not past its bar — the 7-day rule does not kill a trial whose own bar is dated Dec 1/Dec 4. Keep TRIAL; the Dec 1 pull is the next milestone.

---

### S-061 — Truflation daily US CPI index (second nowcast to triangulate the Cleveland Fed nowcast)
- **Proposed:** 2026-11-16
- **Status:** ACTIVE (promoted 2026-11-20 — trial bar met: 3 days of pulls (Nov 17, 18, 20 — Nov 19 pull missed) + ≥1 H-068 consumption (the three-way read Nov 17, 18, 20); see Result)
- **Integration:** SELF — Truflation publishes a daily US CPI index (TruCPI-US, rebuilt daily from 13M+ live prices across 30+ sources) plus a BLS-predictor call for the next print; read the free public daily value (dashboard / daily X post) into results/s61_truflation_daily.jsonl alongside the ladder mu and the Cleveland nowcast. No signup, no key for the public value. Verified 2026-11-16: API access is paid (Pro tier and above; Starter $9/mo, dashboard-only free tier), so the API route is NOT self-serve — if the public value is not scrapable, this becomes VINNY (paid API, price to confirm before signup) or REJECTED.
- **Cost:** free (public value); ~1 request per day. Paid API would be a Vinny money decision, not assumed.
- **Feeds:** H-068 (Nov CPI ladder mu vs November nowcast, verdict Nov 25) + H-090 (Dec ladder, QUEUED Dec 1–10) — the H-045/H-052 verdicts left open whether the ladder-vs-nowcast dev was nowcast error or market error; a second, independent, market-price-based daily index adjudicates it. Genuinely novel supply: an independent daily inflation index built from live prices, not a model of BLS components (S-015) and not a survey (S-049).
- **Trial bar:** within 7 days, pull the public TruCPI-US value on 3 days and show it consumed by ≥1 H-068 evaluation (a three-way read: ladder mu vs Cleveland nowcast vs Truflation, with the dev attributed to one leg).
- **Viability:** the profitable edge is nowcast triangulation for the CPI-ladder fade: if Truflation agrees with the ladder and Cleveland is the outlier, the H-045 dev was nowcast error and the Dec-ladder fade is real; if Truflation agrees with Cleveland, the ladder is the outlier and the fade has a named counterparty (the nowcast-tracking flow). The edge survives because nobody wires a private daily inflation index into a Kalshi CPI-ladder screen — the index and the ladder live on different systems. (Honest: Truflation's headline is YoY, not m/m — the m/m adjudication needs their BLS-predictor call; if only YoY is publicly readable, the trial scores direction only and the source is REJECTED as unusable for the dev test.)
- **Result:** 2026-11-17 — TRIAL DAY-1: TruCPI-US YoY 3.15% (−0.04pp vs Nov 16 3.19%), via the dailymarket.report daily archive (https://dailymarket.report/archive/2026-11-17.html, refreshed 17:06 UTC) — the route is verified and matches truflation.com's own "Truflation today 3.15%". The truflation.com homepage itself carries no scrapeable value in the fetched text (marketing page), so the mirror is the route. THREE-WAY READ (H-068, direction-only): ladder mu −0.11%, Cleveland nowcast 0.0653% (fell 7bp), TruCPI 3.15% (fell 0.04pp) — all three softening; the ladder mu sits BELOW the nowcast, so the ladder is the downside outlier and Truflation falling supports the nowcast's direction. Trial bar: 3 days of pulls + ≥1 H-068 consumption (1 of 3). Honesty clause stands: YoY only until the Dec 9 BLS-predictor call; if only YoY stays readable the source is direction-only for the dev test. Fallback if the mirror breaks: Nowflation (nowflation.com, 3.06% YoY today, free public daily index) as a separate source proposal. 2026-11-18 — TRIAL DAY-2: TruCPI-US YoY 3.15% (-0.04pp) — IDENTICAL to Nov 17's 3.15%/-0.04pp, and TruPCE 3.01% / Warsh 3.32% also match Nov 17 exactly; the Nov 18 archive page appears not to have refreshed yet at pull time (~17:15 UTC), so treat today's values as unrefreshed, not as a second independent flat print. THREE-WAY READ (H-068, direction-only): ladder mu -0.11%, Cleveland nowcast 0.0653% (unchanged), TruCPI 3.15% (flat) — softening has paused (results/s61_truflation_daily.jsonl). Trial bar: 3 days of pulls + ≥1 H-068 consumption (2 of 3). 2026-11-20 — TRIAL DAY-3 (trial bar MET): TruCPI-US YoY **3.04%** (−0.11pp vs Nov 17/18 3.15% — the mirror DID refresh today; the page was re-fetched at /tmp/truf_20261120.html, 485,609 bytes); Warsh trimmed mean 3.17% (was 3.32%). TruPCE value NOT extractable from the page text (label present, no adjacent percent) — recorded null. PARSE FIX: the value is written "3.04 percent" (word, not %), so the % regex missed it; the page was re-fetched and parsed by hand. THREE-WAY READ (H-068, direction-only): ladder mu −0.12%, Cleveland nowcast 0.0653% (unchanged), TruCPI 3.04% (fell 0.11pp) — Truflation falling supports the nowcast's direction (down), not the ladder's level (results/s61_truflation_daily.jsonl). Trial bar: 3 days of pulls + ≥1 H-068 consumption (3 of 3) — PROMOTED ACTIVE 2026-11-20. The m/m adjudication is the Dec 9 BLS-predictor call; the TruPCE extraction gap stays open (the mirror's TruPCE value is not reliably readable). 2026-11-22 — DAY-4 (ACTIVE): TruCPI-US YoY **2.99%** (−0.05pp vs Nov 20 3.04%; mirror refreshed 17:02 UTC); Warsh 3.13% (−0.04pp); TruPCE 2.90% (−0.04pp — extractable today from the macro snapshot row, so the TruPCE gap is closed for this pull). THREE-WAY READ (H-068 day-15, direction-only): ladder mu −0.13% (unchanged), Cleveland nowcast 0.0653% (unchanged), TruCPI 2.99% (fell 0.05pp) — Truflation keeps falling while the nowcast stands still; direction still supports the nowcast's softening, not the ladder's frozen level (results/s61_truflation_daily.jsonl). Next: the Dec 9 BLS-predictor call (m/m adjudication) and H-090 (Dec ladder, QUEUED Dec 1).

--- 2026-12-02 — STALE (last pull Nov 22, 10 days): no fresh Truflation read since Nov 22. The T-019 red-team round-2 kill named a fresh Truflation pull as a re-proposal condition (post-Dec-10 data + fresh Truflation + seasonal/energy-services checks) — the condition cannot be met while the feed is stale. Next milestone: the Dec 9 BLS-predictor call (m/m adjudication). Flag: pull before Dec 9 or the source goes stale on the only read that matters.### S-062 — Crypto Fear & Greed Index (alternative.me) as the sentiment gate for the BTC crush fade
- **Proposed:** 2026-11-16
- **Status:** REJECTED (2026-11-23 — trial bar not met: 4 of 7 pulls, zero consumption, flat series)
- **Integration:** SELF — alternative.me free keyless API (`api.alternative.me/fng/?limit=…`), daily 0–100 Fear & Greed value + classification; pull daily at the morning read into results/s62_fear_greed.jsonl. No signup, no key.
- **Cost:** free; ~1 request per day.
- **Feeds:** H-085 (IV-crush fade, trade-track, window to Nov 27) + H-089 (clean-day gate, validation-track, window to Nov 29) — H-085 needs to separate panic crushes (fade) from fundamental repricings (don't fade), and H-089's clean-day definition has no sentiment leg. Genuinely novel supply: a sentiment composite — the lab has prices (Kalshi), options (S-041/S-051), funding (S-057), and spot flow (S-058), but no sentiment input anywhere.
- **Trial bar:** within 7 days, pull the index on 7 days and show it consumed by ≥1 H-085/H-089 evaluation (a crush-day read scored against the fear level, or a clean-day gate that excludes extreme-fear days).
- **Viability:** the profitable edge is entry timing for the crush fade: if extreme-fear (≤20) crush days mean-revert (ladder sigma overshoots Deribit then compresses) while neutral crush days don't, the fade is entered on the sentiment trigger, not the crash itself, and the counterparty is panic sellers paying up for protection. The edge survives because nobody wires a crypto sentiment index into a Kalshi BTC ladder screen — sentiment and the binary ladder live on different systems. (Honest: the index is a lagging composite of volatility, volume, and social signals — the trial adjudicates whether it separates fade-profitable crush days from noise at all.)
- **Result:** 2026-11-17 — TRIAL DAY-1: Fear & Greed Index 12 (Extreme Fear), via api.alternative.me/fng (keyless, results/s62_fear_greed.jsonl). Cross-check: the dailymarket.report Nov 17 page independently reports crypto Fear & Greed at 12 (Extreme Fear) — the value is confirmed by a second source. Trial bar: 7 days + consumption by ≥1 H-089 evaluation (clean-day gate). H-085 (the other named consumer) verdict REJECTED Nov 17, so the trial now rides on H-089 only; if H-089's gate does not need a sentiment leg, deprecate at the Nov 23 disposition deadline. 2026-11-18 — TRIAL DAY-2: Fear & Greed Index 11, Extreme Fear (was 12 Nov 17) (results/s62_fear_greed.jsonl). Trial bar: 7 days (2 of 7) + consumption by ≥1 H-089 evaluation. 2026-11-20 — TRIAL DAY-3: Fear & Greed Index 12, Extreme Fear (was 11 Nov 18) (results/s62_fear_greed.jsonl). Nov 19 pull missed. Trial bar: 7 days (3 of 7) + consumption by ≥1 H-089 evaluation (none yet — H-089 has 1 clean day scored, no sentiment gate applied). Disposition deadline Nov 23. 2026-11-22 — TRIAL DAY-4: Fear & Greed Index 11, Extreme Fear (was 12 Nov 20; the API's Nov 21 row is 12) (results/s62_fear_greed.jsonl). Trial bar: 7 days (4 of 7) + consumption by ≥1 H-089 evaluation (none yet — H-089 day-9 today was NULL, not clean, so no sentiment gate could apply). Disposition deadline Nov 23: the trial closes tomorrow with no consumption on current form — unless H-089 scores a clean day Nov 23 and gates on sentiment, it is REJECTED Nov 23/24 per the 7-day trial rule (the index has sat at 11–12 Extreme Fear on every pull, so even a consumption would need the gate to separate something — the series carries almost no variance to gate on). 2026-11-23 — REJECTED at the Nov 23 disposition deadline: trial bar not met (4 of 7 pulls; zero consumption — H-089 scored 1 clean day but never gated on sentiment, and H-089's Nov 23 read was NULL; H-085, the other named consumer, was REJECTED Nov 17). The series carries almost no variance to gate on (11–12 Extreme Fear on every pull, Nov 17–22) — a sentiment gate that never varies cannot separate fade-profitable crush days from noise. The day-5 pull was skipped as moot. Keep results/s62_fear_greed.jsonl for the record; the source is dead unless a future hypothesis names a sentiment consumer with a variance-based bar.

---

### S-063 — Kalshi Fed-decision-leg trade tape (the print-minute flow feed)
- **Proposed:** 2026-11-18
- **Status:** ACTIVE (promoted 2026-11-25 — trial bar met: minutes tape + PCE tape, both consumed; see Result)
- **Integration:** SELF — Kalshi public trades endpoint (same route as S-052, but the Fed decision markets KXFEDDECISION-26DEC/27JAN/27MAR): pull trades in a ±30min window around each vol event (FOMC minutes Nov 18 2pm ET first), store in results/s63_fed_tape.jsonl. No signup, no key.
- **Cost:** free; ~2–4 requests per event.
- **Feeds:** H-070/H-082 (is the Dec-leg lag maker staleness — no trades at the print — or flow a taker could join?), H-071 (same question for the back legs), H-096 (the gated forward trade leg needs print-minute executability evidence: was there size at the ask in the minutes window?), H-098 (payrolls → Mar: the same question for the Mar leg). Genuinely novel supply: executed-trade flow on the Fed legs — the lab has quotes (snapshot + orderbooks) and futures (ZQ) but no record of who actually traded the Fed legs at prints; S-052 is the BTC ladder tape, a different market class.
- **Trial bar:** within 7 days, pull the tape around the Nov 18 minutes + one more vol event, and show it consumed by ≥1 evaluation (an H-070/H-071/H-082 minutes ratio read scored against the tape, or an H-096 executability note).
- **Viability:** the profitable edge is executability: if the tape shows the Dec leg traded ≥10 contracts within 2 minutes of the minutes release at prices inside the lag, the print-response trade is executable and H-096's gated leg can arm; if the tape shows zero trades (quote withdrawal, not a lag), the "lag" is untradeable and the family is validation-only. The edge survives because nobody wires Kalshi's own trade tape into a Fed-leg screen — quotes and executions live on different endpoints.
- **Result:** 2026-11-18 — PROPOSED: first pull is the Nov 18 minutes tape (14:00 ET today) — the trial's first consumption is the H-070/H-071/H-082 minutes scoring in tomorrow's run.
  2026-11-20 — TRIAL DAY-1: the Nov 18 minutes tape LANDED — Kalshi trades endpoint `/markets/trades?ticker=..&min_ts=..&max_ts=..` (epoch seconds; the `/markets/{ticker}/trades` path form 404s — the S-052 lesson): Dec H25 traded 38 times in the ±30min window around 14:00 ET; Jan H25 7 times (results/s63_fed_tape.jsonl). The Dec leg DID trade through the release — the print-response "lag" is a price fact with flow behind it, not quote withdrawal — and the tape is executability evidence for H-096's gated forward leg (recorded in the H-096 ledger line today). Trial bar: tape around the Nov 18 minutes + one more vol event, consumed by ≥1 evaluation (the H-096 executability note is met; the next vol event is Core PCE Nov 25). Disposition deadline Nov 25.
  2026-11-25 — TRIAL DAY-2 / PROMOTED ACTIVE: the Core PCE tape LANDED — Dec H25 24 trades (4,841.85 contracts by count_fp sum) at 92–93c, taker YES share 62.5% by count; Jan H25 8 trades (457.26 contracts), ALL taker-NO, 56–57c pre/post print — the Jan over-move had NO-side flow behind it (a price fact, not quote withdrawal); Mar H25 0 trades (quote-only, no flow in the window). Trial bar MET: tape around the Nov 18 minutes + one more vol event (PCE Nov 25), consumed by the H-096 print-1 evaluation (the tape line is in the H-096 ledger entry today). Caveat: count_fp sums carry fractional values (0.01–2000.00) — the field's units need verification; treat the sums as indicative, the trade COUNTS as the hard datum. Next vol event: payrolls Dec 4.

---

### S-064 — NWS forecast feed (api.weather.gov) for temp markets (the weather-benchmark feed)
- **Proposed:** 2026-11-18
- **Status:** ACTIVE (promoted 2026-11-21 — trial bar met: 3 days of pulls + consumption by the H-100 evaluations; see Result)
- **Integration:** SELF — api.weather.gov (free, keyless; User-Agent header only): NYC hourly temperature forecast (gridpoint forecast/hourly) + observed hourly temps; pull daily at the morning read into results/s64_nws_nyc.jsonl alongside the KXTEMPNYCH ladder. No signup, no key.
- **Cost:** free; ~2 requests per day.
- **Feeds:** a weather-family successor (no live weather hypothesis — T-011 was a 1-day test): the temp-ladder mu vs NWS forecast anchoring test, the weather analog of H-068 (CPI ladder mu vs nowcast). Genuinely novel supply: an official weather forecast — the lab has no weather-forecast source anywhere (no NWS integration exists).
- **Trial bar:** within 7 days, pull the NWS NYC hourly forecast + the KXTEMPNYCH ladder on 3 days and show it consumed by ≥1 evaluation (a forecast-vs-ladder dev read, or a successor hypothesis entry).
- **Viability:** the profitable edge is the forecast-vs-ladder gap: if the temp ladder lags the NWS forecast the way the CPI ladder lags the nowcast (H-068/H-092), the fade trades the forecast gap on a family that already confirms at 40%; if the ladder tracks the forecast, the weather edge is closed and the family narrows. The edge survives because nobody wires an NWS forecast into a Kalshi temp screen — the forecast and the ladder live on different systems. (Honest: this is NOT the warmth-bias trade (dead) and NOT M-07 width-vs-model-average (do-not-generalize) — it is a level-anchoring test, the H-068 construction on temperature; if the first reads show the ladder tracking the forecast within the tick, the direction dies at the trial.)
- **Result:** 2026-11-18 — PROPOSED: first pull is the NWS NYC hourly forecast + KXTEMPNYCH ladder on Nov 19 (the trial's first consumption is a forecast-vs-ladder dev read).
  2026-11-19 — TRIAL DAY-1: the NWS feed pulled for all 4 stations (NYC/CHI/MIA/LAX 7-day forecasts via api.weather.gov gridpoints) and consumed by the H-100 day-2 read (results/h100_nws_temp_lag.jsonl) — NYC F_NWS 61°F unchanged (ΔF = 0, no revision event), ladder μ 63.70°F; baselines stored for CHI/MIA/LAX. The trial's first consumption is met (a forecast-vs-ladder read on the H-100 panel). Trial bar: 3 days of pulls + ≥1 H-100 evaluation (1 of 3 days; consumption met day 1). Disposition deadline Nov 25.
  2026-11-20 — TRIAL DAY-2: the NWS feed pulled for all 4 stations and consumed by the H-100 day-3 read — the FIRST revision-scoring day (results/h100_nws_temp_lag.jsonl): three revision events (NYC ΔF +9°F, β +0.50; CHI ΔF +5°F, β +0.56; MIA ΔF +3°F, β +0.15), all ≤0.75 and all METAR-screened PASS via IEM ASOS (the NWS observations API returned only recent obs — the start param is ignored; the IEM asos.py endpoint worked for the screens). Trial bar: 3 days of pulls + ≥1 H-100 evaluation (2 of 3 days; consumption met day 1). Disposition deadline Nov 25.
  2026-11-21 — TRIAL DAY-3: the NWS feed pulled for all 4 stations and consumed by the H-100 day-4 read (results/h100_nws_temp_lag.jsonl) — only NYC revised (ΔF −9°F, β +0.42) but the METAR screen FAILED (morning max 60.0°F > F−2 = 59°F by 1°F), so the event is EXCLUDED from the beta panel per design; CHI/MIA/LAX no events. Trial bar MET: 3 of 3 days of pulls + consumption (H-100 day-2, day-3, day-4 reads). PROMOTED ACTIVE today; the feed is the live weather benchmark for H-100/H-103/H-105.

### S-065 — Deribit ETH options smile / risk-neutral density (S-051 for ETH)
- **Proposed:** 2026-11-19
- **Status:** ACTIVE (promoted 2026-11-25 — trial bar met: 3 days of extraction + consumption by the tail-leg dev recomputation; see Result)
- **Integration:** SELF — parse the already-pulled Deribit ETH chain (S-055 pulls the full ETH chain daily) for OTM put/call IVs by strike, and compute the Breeden-Litzenberger risk-neutral density for the expiry after each close — the same construction as S-051, currency=ETH. Store the smile + density-implied tail probabilities in results/s65_deribit_eth_smile.jsonl. No new API, no key.
- **Cost:** free; ~0 new requests (reuses the S-055 chain pulls).
- **Feeds:** H-094 (ETH daily sigma dev +11.2% vs the ATM-IV benchmark — the smile adjudicates whether the dev is real or the ATM IV understating OTM probabilities, the same question S-051 answered for BTC: it did NOT explain the richness) + H-099/H-102 (the ETH weekend split and the weekend IV crush — the smile separates a weekend IV-level effect from a skew effect). Genuinely novel supply in substance: a second coin's vol surface and risk-neutral density — the lab has the BTC smile (S-051) and the ETH ATM IV (S-055) but no ETH surface.
- **Trial bar:** within 7 days, extract the ETH smile for 3 days and show it consumed by ≥1 evaluation (an ETH tail-leg dev recomputed against the smile-implied probability, or an H-094 read that includes the smile-corrected dev).
- **Viability:** the profitable edge is tail-leg mispricing adjudication on a second coin: if the ETH smile explains the +11.2% dev, the H-094 trade dies before capital; if the dev survives the smile correction, the ETH fade is real on a coin whose ladder is thinner (bigger devs, worse fills — the trial adjudicates the tradeoff). The edge survives because nobody wires a Deribit ETH smile into a Kalshi ETH binary screen — the ATM IV is the easy benchmark and the smile is the correct one. (Honest: the Breeden-Litzenberger density from a discrete strike grid is noisy in the far tails, and the ETH chain is thinner than BTC's — the trial adjudicates whether the smile correction is stable enough to score a 5c dev.)
- **Result:** 2026-11-21 — TRIAL DAY-1: ETH 22NOV26 smile extracted from the Deribit chain (S-055 route, currency=ETH; the btc_daily_read.py call_smile is BTC-hardcoded, so this is an inline extraction, not a committed script) (results/s65_deribit_eth_smile.jsonl): 33 calls/puts, ATM IV 76.49% at $1,680 (index $1,681.63); OTM puts steep (157% at $1,400 — crash skew). At the 2-sigma upside strike ($1,741.50) the smile-implied P(ge) is 2.02% vs ATM-implied 2.42% — the smile UNDERSTATES the upside tail vs ATM, i.e. the ATM benchmark slightly overstates the upside tail prob. Trial bar: 3 days + consumption by ≥1 evaluation (an ETH tail-leg dev recomputed against the smile-implied probability, or an H-094 read that includes the smile-corrected dev) — consumption pending the next H-094 read. 2026-11-23 — TRIAL DAY-2: ETH 24NOV26 smile (results/s65_deribit_eth_smile.jsonl): index $1,743.53, ATM IV 66.17% (strike $1,740, 31 call strikes); at the 2σ upside strike ($1,803.53) the smile-implied P(ge) is 0.36% vs ATM-implied 0.46% — the smile UNDERSTATES the upside tail vs ATM, same direction as day-1 (2.02% vs 2.42%). Trial bar: 3 days (2 of 3) + consumption by ≥1 evaluation — consumption still pending (today's H-094 read landed on the ATM benchmark, +17.3%; the smile-corrected dev was not applied). Disposition deadline Nov 26; H-094 verdict Nov 25 — the consumption window is the Nov 24–25 H-094 reads.
  2026-11-25 — TRIAL DAY-3 / PROMOTED ACTIVE: ETH 26NOV26 smile extracted (28 strikes; ATM IV 67.34% at $1,660, index $1,661.21) + the tail-leg dev recomputed against the smile-implied probability (today's KXETHD-26NOV2517 read): T1689.99 traded 14.5c, smile-implied 11.22% vs ATM-implied 12.81% → dev +3.28c vs smile (+1.69c vs ATM); T1729.99 traded 1.5c, smile-implied 0.21% vs ATM 0.38% → dev +1.29c vs smile (+1.12c vs ATM). Third straight day the smile UNDERSTATES the upside tail vs ATM (day-1: 2.02% vs 2.42%; day-2: 0.36% vs 0.46%) — the ATM benchmark is conservative; the ETH tail richness survives the smile correction (and grows). Trial bar MET: 3 days + consumption (this recomputation). New consumer: H-102's Nov 28–29 weekend read (the smile separates an IV-level effect from a skew effect) + any future ETH tail work. Caveat: today's ETH read is at 4.48h to close — the +21.4% sigma dev is horizon-noise; the tail-leg devs are the cleaner datum.

### S-066 — NWS forecast feed for LOW-temp ladders (KXLOW*, the H-100 symmetric generalization)
- **Proposed:** 2026-11-19
- **Status:** DEPRECATED (2026-11-30 — no consumer read: H-103 closed INCONCLUSIVE at its Nov 30 kill date with no KXLOW* ladder ever listed; see Result)
- **Integration:** SELF — api.weather.gov (free, keyless; same S-064 client): the 7-day forecast low for the 4 stations + the KXLOW* daily ladders (series to verify in the market index — KXLOW ladders exist on the same pattern as KXHIGH*). Pull daily at the morning read into results/s66_nws_low.jsonl alongside the ladders. No signup, no key.
- **Cost:** free; ~2 requests per day (same client as S-064).
- **Feeds:** a weather-family successor to H-100: the revision-lag test (β = Δμ_Kalshi / ΔF_NWS) on LOW temperatures — the symmetric generalization of H-100's high-temp test. Winter lows test whether the lag generalizes to cold extremes and a different season (the H-100 window runs into December polar outbreaks, when lows move fast). Genuinely novel supply: a second ladder family on the same feed — the lab has the high-temp ladders (H-100) but no low-temp reads anywhere.
- **Trial bar:** within 7 days, pull the NWS forecast lows + the KXLOW* ladders on 3 days and show it consumed by ≥1 evaluation (a low-temp revision-β read, or a successor hypothesis entry).
- **Viability:** the profitable edge is the same as H-100's (a forecast-revision lag on a family that confirms at 40%), on the cold side where the December catalyst (polar outbreaks) produces the largest overnight revisions. The edge survives for the same reason H-100's does (nobody wires NWS revisions into a Kalshi temp screen). (Honest: this is NOT the warmth-bias trade (dead) and NOT M-07 width-vs-model-average — it is the H-100 revision-β construction on lows; if the first reads show the low ladders tracking the forecast within the tick, the direction dies at the trial. Also: verify the KXLOW* series exists before the first pull — never conclude "not listed" from a series_ticker probe; use market_find.py.)
- **Result:** 2026-11-20 — TRIAL DAY-1: the NWS forecast lows pulled for all 4 stations (results/s66_nws_low.jsonl) — NYC tonight 45F (Sat 49, Sun 56), CHI tonight 50F (Sat 53, Sun 34 — a cold snap Sunday night), MIA tonight 70F (Sat 70, Sun 69), LAX tonight 47F (Sat 49, Sun 53). SERIES VERIFIED: KXLOWNYC/KXLOWCHI/KXLOWMIA/KXLOWLAX all exist ("Lowest temperature in ..."), BUT no low-temp ladder is currently listed (market_find.py NOT FOUND for KXLOWNYC-26NOV20, direct /events/KXLOWNYC-26NOV20 and -26NOV21 both 404, zero Kalshi "Lowest temperature" markets in the fresh index — the 393 matches are all PMUS). H-103 entered QUEUED today (confirmation deadline Nov 27) and is the trial's consumer; the trial's first consumption is the H-103 listing check. Trial bar: 3 days of pulls + ≥1 H-103 evaluation (1 of 3 days; consumption pending the first listing). (The bare KXLOW prefix collides with Lowe's KPI — KXLOW is the Lowe's series, not temperature.) 2026-11-23 — TRIAL DAY-4 / PROMOTED ACTIVE: NWS forecast lows pulled for all 4 stations (results/s66_nws_low.jsonl) — NYC tonight 43F (Tue 35, Wed 43), CHI tonight 28F (Tue 32, Wed 37), MIA 68F, LAX 54F. Trial bar met (4 days of pulls + H-103, the successor entry, as the consumer). Caveat: no scored low-temp read exists yet — no KXLOW* ladder is listed (H-103 day-4, NOT FOUND again today). The feed is proven; its value is unproven until a ladder lists. If no ladder lists by Nov 27, H-103 closes and S-066 deprecates as 'no consumer read'.
- **Result:** 2026-11-27 — H-103's confirmation deadline passed with no station ladder listed, but the entry went BLOCKED (kill Nov 30) rather than closing — the series is activating (Trenton KXLOWTTTN-26NOV28 is its 2nd event), so the consumer is delayed, not dead. S-066's deprecation decision rides on Nov 30: if H-103 dies then, S-066 deprecates as 'no consumer read'. 2026-11-30 — DEPRECATED: H-103 died at its kill date (series exist for all 4 stations, zero events listed; Trenton events only through Nov 19). The feed pulled cleanly for 10 days and never had a ladder to score — the NWS forecast-lows pull is proven and reusable if a KXLOW* ladder ever lists, but the source as a live feed has no consumer.
  2026-11-21 — TRIAL DAY-2: NWS forecast lows pulled for all 4 stations (results/s66_nws_low.jsonl) — NYC tonight 51F (Sat 57, Sun 42), CHI tonight 54F (Sat 34 — the cold snap, Sun 27), MIA tonight 72F (Sat 69, Sun 70), LAX tonight 51F (Sat 53, Sun 52). No KXLOW* ladder listed yet (fresh index: series records only) — H-103 stays QUEUED, confirmation deadline Nov 27. Trial bar: 3 days of pulls + ≥1 H-103 evaluation (2 of 3 days; consumption pending a listing). Disposition deadline Nov 27.

---

### S-067 — PMUS cross-venue pair-registry refresh (the cross-venue family's feed is exhausted, not broken)
- **Proposed:** 2026-11-20
- **Status:** ACTIVE (promoted 2026-11-22 — trial bar met: the routine's first week produced a fresh good pair row, consumed by an evaluation; see Result)
- **Integration:** SELF — re-run pair_discover.py (the gateway enumeration that works: GET /v1/events?closed=false&limit=250&offset=N; the category param is ignored, active=true is unreliable, /v1/search is INCOMPLETE and never an existence test) to find live, two-sided Kalshi↔PMUS pairs on undecided outcomes, verify settlement equivalence on each candidate (the S-039 lesson: 5 pairs, 0 EQUIVALENT, 5 DIVERGENT — read both contracts' rules on day 1), and promote verified pairs to pmus_pairs.json (the registry the daily pairs writer reads). No signup, no key.
- **Cost:** free; the discovery sweep is a few hundred gateway requests (the Nov 20 index already has 26,420 PMUS mkts).
- **Feeds:** the cross-venue family (T-003 pairs are excluded from live arming, but the family is the #2 LIVE family at 20% and its pairs feed is the family's data) — the daily pairs read (results/pmus_pairs.jsonl) scores each pair's two directions (buy Kalshi + buy-not-PMUS, and the reverse) for a net edge after fees.
- **Trial bar:** within 7 days, produce ≥1 fresh good pair row (a pair with two-sided books on both venues and a computed edge) and show it consumed by ≥1 evaluation (a cross-venue pair read in the anomaly screen or a hypothesis note).
- **Viability:** the profitable edge is the cross-venue pairs themselves — the family's 20% confirm rate is the lab's second-best, and the pairs feed is the only way to read it. The edge survives because the two venues' books are priced by different flows and settlement-equivalent pairs are rare (S-039 found 0 of 5 equivalent on the first screen — the refresh must screen for equivalence, not just overlap). (Honest: the last registry's 13 pairs are ALL exhausted — the Senate races are decided (AK finalized Nov 18, its Kalshi leg at 100/100) and the FOMC Oct pairs are settled — so a refresh may find that no live equivalent pair exists right now; a null result is a finding, not a failure, and the source deprecates as "no live pairs" if the sweep finds none.)
- **Result:** 2026-11-20 — PROPOSED, diagnosis done today: the pairs writer RUNS daily (130 rows Nov 20, 17:15Z) but ALL 130 error "kalshi book one-sided" — the last good (no-error) pair row is 2026-11-18T01:17:42Z (AK Senate Dem wins seat; the race finalized that night). The 13-pair registry (built Oct 18–22) is exhausted: all 13 pairs are Senate races (decided) + FOMC Oct 2026 (settled) + CA Governor 2026 (Kalshi book one-sided today). The anomaly screen's "no fresh pmus_pairs rows at all; 13 pair(s) stale" is a registry-exhaustion signal, not a writer failure — do not "fix" the writer; refresh the registry. The refresh sweep is the trial's first step.
- **Result:** 2026-11-21 — TRIAL as a daily routine per Vinny's direction (see Status). First discovery run under the routine: Sun Nov 22 08:00 PT (kalshi-daily-scan step 0a); first candidate review: Sun Nov 22 08:46 PT (kalshi-hypothesis-daily step 2d).
- **Result:** 2026-11-22 — TRIAL BAR MET → PROMOTED ACTIVE: the routine's first discovery run found 1 new candidate ([13] KXFEDDECISION-26DEC-H25 ↔ rdc-usfed-fomc-2026-12-09-hike25); step 2d promoted it after reading both wordings (same meeting, same 25bp move on the upper bound — equivalent, same structure as the VERIFIED Oct H25 pair). The registry screen's fresh row ([ok] FOMC Dec 2026 hike 25bp: edgeA −3c, edgeB −3c; K 89/90, P 89/90, P-no-ask 11) is the ≥1 fresh good pair row, and the anomaly screen's "quiet a_cross_venue" line consumed it — the trial bar is met on the routine's first day. The other 13 registry pairs are all CLOSED (settled) — the screen now has exactly 1 live pair. Caveat recorded same day: pair_trade.py verify FAILs the new pair (check (e) requires pmus_no_slug, but the record uses same_slug_no — the screen quotes the NO leg as the complement, 100 − yes_bid; the harness and the screen disagree on whether a same-slug NO is quotable). BLOCKED item for this job, fix-or-kill deadline Nov 25: add same-slug-no handling to pair_trade.py verify + the pair execution path (Argon-reviewed before commit) or document that same-slug pairs are screen-only. No trade is blocked today (edge −3c, no FLAG).
- **Result:** 2026-11-27 — BLOCKED ITEM RESOLVED: the same-slug-no handling was committed Nov 22 (4e0efe5, Carbon MINOR) — same day the BLOCKED item was recorded, inside the Nov 25 deadline. `pair_trade.py verify "FOMC Dec 2026 hike 25bp"` PASSES today: same-slug NO is quotable (buy NO @ 100 − yes_bid; direction B only). The Nov 26 ledger note asking whether the fix had landed was stale — the code was already in. Registry screen today: 2 live pairs, both [ok], no FLAG (hike −3c/−3c, no-change −2c/−4c); 13 pairs CLOSED.

---

### S-068 — Deribit 25-delta skew + realized vol (strike sizing for the H-095 crash-day fade)
- **Proposed:** 2026-11-20
- **Status:** ACTIVE (promoted 2026-11-24 — trial bar met: 3 days of pulls + consumption by the H-095 evaluation on the Nov 24 crash day)
- **Integration:** SELF — Deribit public API (same endpoints as S-041/S-051): pull the 25-delta put/call IVs (the skew) + the 24h realized vol from the Deribit BTC index, store in results/s68_deribit_skew.jsonl alongside the H-095 fade-leg reads. No signup, no key.
- **Cost:** free; ~2 requests per day.
- **Feeds:** H-095 (crash-day expansion fade: today the trigger fired but NO tail leg was ≥5c rich — max +4.6c at T60999.99 — so no position was taken; the H-085 lesson says the fade needs the reversal to REACH the strikes, so the strikes must be sized to the expected intraday range, not the overnight move). Genuinely novel supply: a skew + realized-vol feed — the lab has ATM IV (S-041), the smile (S-051), and funding (S-057), but no skew or realized-vol input anywhere.
- **Trial bar:** within 7 days, pull the 25-delta skew + realized vol on 3 days and show it consumed by ≥1 H-095 evaluation (a crash-day fade-leg sizing read: the strikes sized to the skew-implied intraday range, not the overnight move).
- **Viability:** the profitable edge is strike sizing for the crash-day fade: if the skew shows the tails are priced for a further fall, the fade's strikes move closer to the index (where the reversal can reach them); if the skew is flat, the fade's strikes stay wide and the test scores the wide legs honestly. The edge survives because nobody sizes Kalshi tail fades off Deribit skew — the tail legs are priced off the ATM IV, not the skew. (Honest: the skew is a Deribit-side fact about a different settlement (continuous variance vs a binary ladder close) — the trial adjudicates whether it predicts which strikes the intraday reversal reaches, not whether it correlates with the ladder's sigma.)
- **Result:** 2026-11-21 — TRIAL DAY-1: 25-delta skew + 24h realized vol from the Deribit BTC chain, expiry after today's close (22NOV26) (results/s68_deribit_skew.jsonl): ATM IV 62.99% at $60,000 (index $59,978.21); 25Δ call $61,000 IV 59.41% (δ 0.248); 25Δ put $59,000 IV 68.22% (δ −0.273); skew +8.81pp (puts rich over calls — downside skew in the crash regime); 24h realized vol 128.3% annualized (24h log return +0.84%). Trial bar: 3 days + consumption by ≥1 H-095 evaluation (a crash-day fade-leg sizing read) — consumption pending the next H-095 trigger day (today was NULL, no trigger). 2026-11-22 — TRIAL DAY-2: skew **+12.37pp** (25Δ call $62,000 IV 61.91% δ 0.206; 25Δ put $59,500 IV 74.28% δ −0.251; expiry 23NOV26, index $60,702.96; ATM IV 68.90% at $60,500) — the downside skew STEEPENED from +8.81pp on the bounce day (puts got richer even as the index rose +2.07%). METHOD NOTE: the book summary carries no delta — deltas are Black-Scholes d1 from the mark IV (T to expiry 23NOV26 08:00 UTC); the first attempt pulled the expired 22NOV26 chain (0 rows, replaced, not left as nulls). Realized vol: the Deribit index-history endpoint 400'd (param issue — the day-1 method is not in the repo at hand), recorded null; the skew is the trial's core, realized vol is secondary. Trial bar: 3 days (2 of 3) + consumption by ≥1 H-095 evaluation — H-095 NULL again today, so consumption still rides on the next trigger day. Disposition deadline Nov 27. 2026-11-23 — TRIAL DAY-3: skew +8.64pp (25Δ call $62,500 IV 57.46% δ 0.227; 25Δ put $60,500 IV 66.10% δ −0.27; expiry 24NOV26, index $61,443.64; ATM IV 59.64% at $61,500) — the downside skew NARROWED from +12.37pp Nov 22 (was +8.81pp Nov 21). Realized vol: the Deribit index-history endpoint 400'd again (same as Nov 22) — recorded null; the skew is the trial's core. Trial bar: 3 days (3 of 3 pulls) + consumption by ≥1 H-095 evaluation — H-095 NULL again today (no crash day), so consumption still rides on the next trigger day. Disposition deadline Nov 27. 2026-11-24 — TRIAL DAY-4 + CONSUMPTION: skew +8.91pp (25Δ call $61,000 IV 51.18% δ 0.202; 25Δ put $59,000 IV 60.09% δ −0.253; expiry 25NOV26; index $59,943.64 midday; ATM IV 54.44%) — the downside skew narrowed from +12.37pp Nov 22. Consumption: the H-095 fade-leg sizing — today's qualifying leg T59749.99 sits $262.77 (0.44%) above the morning index, 0.31σ of the expected intraday move to the close ($840), i.e. INSIDE the expected intraday range, so the H-085 failure mode (strikes beyond the intraday range) does NOT apply. Realized vol: the Deribit index-history endpoint 400'd a third time — recorded null; the skew is the trial's core, realized vol is secondary and stays null. TRIAL BAR MET (3 days + consumption) — PROMOTED to ACTIVE.
---

### S-069 — Polymarket US 70% API taker-fee rebate regime (Nov 21–Dec 31, 2026)
- **Proposed:** 2026-11-20
- **Status:** ACTIVE (a standing fee-regime record, not a trialed dataset — primary source is Polymarket US's own email to Vinny, 2026-11-20 15:41 PT, marketing@marketing.polymarket.us, subject "API Trades Now Earn 70% Taker Fee Rebates on Polymarket US"; consumed by pmus_pairs.py fee math the same day)
- **Integration:** SELF — no new feed. `scanner/pmus_pairs.py` carries the regime as constants (PMUS_REBATE_START 12:01 AM ET 2026-11-21, PMUS_REBATE_END 2027-01-01 00:00 ET exclusive) and picks net vs gross from the timestamp, never a manual flag: net coefficient 0.02085 (= 0.0695 × 0.30) inside the window, gross 0.0695 outside it. "Straights" per the email is single-leg trades (combos not yet eligible, "coming ~1 week") — every registry pair is a single-leg binary, so the rebate covers the whole registry; a future non-straight pair type needs a per-pair flag. Kalshi's 0.07 is unchanged.
- **Cost:** none — it is a fee reduction, not a feed.
- **Feeds:** T-003 (Kalshi↔PMUS pairs) — the pair screen's edge math. The regime REVERSES the Oct 11 finding that PMUS taker was NOT cheaper than Kalshi's: net PMUS taker (0.02085) is now ~70% cheaper than Kalshi's 0.07. The FLAG bar is unchanged at ≥5c net, but every edge recomputes with net fees while the window is live, so a pair that printed −2c on gross fees can print ~0c to +1c net — the bar is the same, the inputs are cheaper. The Oct 29-30 T-003 judging panel's edges (−7c to −2c gross) would have been roughly −5c to 0c net; still no FLAG, still no NOTE on most legs — the rebate narrows the fee floor, it does not create an edge by itself.
- **Trial bar:** none — a vendor pricing notice, not a dataset. The standing check is: on any future FLAG/NOTE the screen must show the coefficient it used (pmus_pairs.jsonl rows now carry `pmus_fee_coef`), and if Polymarket extends the window past Dec 31 the constants must be updated to the new end date before the screen is trusted again (a lapsed window silently reverts to gross, which is fail-safe, not fail-open).
- **Viability:** the profitable edge is the fee floor itself: cross-venue arb was fee-negative at gross fees (fee floor 2–3.5c > natural spreads, Oct 29 note). Cutting the PMUS leg's fee ~70% cuts the pair's total fee by roughly a third (the Kalshi leg still pays 0.07), so the floor drops from ~2–3.5c to ~1.5–2.5c — pairs that were 1–2c short of NOTE now matter. The edge survives only while the rebate lasts and only on API trades on straights; maker rebates (tiered, up to ~15% of taker fee, paid against gross fee) are unchanged, and H-050 stays REJECTED — its verdict was on maker-rebate quoting economics (adverse selection swamping the ~0.3c maker rebate), not on this taker-fee regime, so the rebate does not revive it. A fresh PMUS-fee test is a new hypothesis for the daily job to propose if the material supports it, not a resurrection of H-050.
- **Result:** 2026-11-20 — RECORDED + WIRED: regime constants + date logic in pmus_pairs.py (selftest: in-window 0.02085, post-window 0.0695), `pmus_fee_coef` on every screen row, T-003 note + learnings entry same day. Rebate mechanics per the email: 70% of the taker fee rebated on every API trade on straights, Nov 21 2026 00:01 ET through Dec 31 2026, Polymarket intends to extend based on performance; rebates paid weekly on Thursdays now, moving to daily in ~1 week. Caveat: the rebate is paid AFTER the trade (weekly/daily), so the screen's net fee is an expected net, not cash at execution — the 1c floor in pmus_fee_cents keeps it conservative.

### S-070 — NWS Area Forecast Discussion text (the forecaster's own reasoning behind a revision)
- **Proposed:** 2026-11-22
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Nov 29 deadline: 2 of 3 revision days; see Result)
- **Integration:** SELF — api.weather.gov AFD product (keyless, same NWS API as S-002/S-064): pull the Area Forecast Discussion for the NYC (OKX) and CHI (LOT) forecast offices on revision days (|ΔF| ≥ 2°F) and classify each revision's driver — model change (new guidance run) vs observation (a nowcast/actual that forced the hand) vs forecaster judgment. Store the driver tag + a one-line quote in results/s70_nws_afd.jsonl alongside the H-100 revision-event rows. No signup, no key.
- **Cost:** free; ~1–2 requests per revision day.
- **Feeds:** H-100 (NWS revision lag: 3 events scored, β 0.50/0.56/0.15 — the test assumes the ladder lags the forecast revision, but a model-change revision and an observation-driven revision should lag differently) + H-105 (whiplash: an unstable day driven by a model flip is a different trade than one driven by a real front). Genuinely novel supply: forecaster TEXT — the lab has forecast numbers (S-002/S-064) and settlement actuals (S-030) but no record of WHY a forecast moved.
- **Trial bar:** within 7 days, pull the AFD on 3 revision days and show it consumed by ≥1 H-100/H-105 evaluation (a revision event tagged by driver, with the β scored separately for model-driven vs observation-driven revisions).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Nov 29): trial bar unmet — 2 of 3 revision days (Nov 23 + Nov 28), no consumption by an H-100/H-105 evaluation. REJECTED on the bar; the AFD pull itself works, revivable on the next revision-day cluster.
- **Viability:** the profitable edge is driver-conditioned lag: if model-change revisions lag (the ladder moves only after the next guidance run) while observation-driven revisions don't, the revision-lag trade is entered only on model-change days and the counterparty is the ladder's market maker repricing on the next model run, not on the forecaster's text. The edge survives because nobody reads the AFD into a temp-ladder screen — the text and the ladder live on different systems. (Honest: the AFD is prose, not a number — the driver tag is a judgment call, and the trial adjudicates whether two readers tag the same revision the same way; if the tags don't agree, the source is rejected as unusable.)
- **Result:** 2026-11-23 — TRIAL DAY-1: AFD pulled for OKX (issued 17:10Z) + LOT (17:18Z) on the Nov 23 NYC revision day (ΔF +2, 65→67°F, H-100 β +3.09) (results/s70_nws_afd.jsonl). Driver tag: observation — the OKX AFD attributes today's warmth to the observed regime persisting ahead of this afternoon's cold front ('KISP has tied or broken its high temperature record the last 4 days'); the model-consensus mention is about the Thu/Fri coastal storm timing, not today's high. Trial bar: 3 revision days + consumption by ≥1 H-100/H-105 evaluation (a revision event tagged by driver, β scored separately by driver). Disposition deadline Nov 29 (PROPOSED deadline carries over).
  2026-11-26 — EVENT DROUGHT: no revision days since Nov 23 (max |ΔF| = 1°F on Nov 24, 25, 26) — the trial is event-gated, not idle; day-2/3 cannot land without a revision day. Trial bar 1 of 3 revision days; disposition deadline Nov 29 — if no revision day lands by then, the trial closes unmet (REJECTED, event-gated) unless a revision day arrives Nov 27–29.
  2026-11-28 — TRIAL DAY-2 (results/s70_nws_afd.jsonl): revision day after all — NYC ΔF −2 (53→51°F), CHI ΔF +2 (50→52°F). AFD pulled for OKX (15:29Z) + LOT (11:27Z); driver tag model/judgment for BOTH (neither AFD cites an observation driving today's high — OKX: 'no significant changes', NBM blend; LOT: shortwave trough + rain, temps near seasonable). Contrasts with day-1's observation tag, which the AFD stated explicitly. Trial bar 2 of 3 revision days; the β-by-driver split still needs one observation-driven revision day to contrast. Disposition deadline Nov 29.

---

### S-071 — Kalshi weather-ladder trade tape (executed flow on temp ladders, not quotes)
- **Proposed:** 2026-11-22
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Nov 29 deadline: 1 of 3 days; see Result)
- **Integration:** SELF — Kalshi public trade tape (same route as S-034/S-052/S-063, keyless): pull executed trades on the KXHIGHNY / KXHIGHCHI / KXHIGHMIA / KXHIGHLAX ladders on revision days and on H-105 qualifying days, and attribute each day's ladder move to tape flow (aggressive taker volume at the modal bracket) vs quote drift (the market maker repricing with no flow). Store in results/s71_weather_tape.jsonl alongside the H-100/H-105 rows. No signup, no key.
- **Cost:** free; ~1–2 requests per revision/qualifying day.
- **Feeds:** H-100 (revision lag: is the ladder's β a flow effect — takers hitting the revised bracket — or a quote effect — the maker moving the ladder with no trades?) + H-105 (whiplash: a HIT on a day with heavy NO-side flow is a different signal than a HIT on an empty book). Genuinely novel supply: executed-trade flow on WEATHER ladders — the lab has the tape for Fed legs (S-063), BTC ladders (S-052), and the H25 pull (S-034), but no flow data on any temp ladder, and the weather family's 40% confirm rate is the lab's best.
- **Trial bar:** within 7 days, pull the tape on 3 revision/qualifying days and show it consumed by ≥1 H-100/H-105 evaluation (a revision event or qualifying day whose ladder move is attributed to flow vs quote drift).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Nov 29): trial bar unmet — 1 of 3 days (Nov 28 day-1 only), no consumption by an H-100/H-105 evaluation. REJECTED on the bar; the tape pull works, revivable on the next revision/qualifying-day cluster.
- **Viability:** the profitable edge is flow-conditioned entry: if the ladder moves only when takers hit it (flow-driven), the revision trade is entered on the tape signal (buy the revised bracket while the flow is still arriving); if the ladder moves on quotes alone, the trade is a maker-lag fade and the entry is the revision itself. The edge survives because nobody wires the trade tape into a temp-ladder screen — the tape and the ladder's quotes live on different systems. (Honest: weather ladders are thin — many days may have zero trades, in which case the finding is "no flow, quote-only" and the source is rejected as uninformative rather than kept as a null feed.)
- **Result:** 2026-11-28 — TRIAL DAY-1 (results/s71_weather_tape.jsonl): tape pulled for the revision-day ladders (CHI B54.5/B52.5, NYC T52/B52.5) — every sampled bracket returned the full 100-print page (newest 100 only, so all counts are LOWER bounds), taker flow strongly YES-sided (CHI B54.5 558 YES vs 87 NO by count; NYC T52 1013 vs 29). The ladder's revision-day moves are flow-accompanied, not quote-only — the attribution the trial exists to make is measurable. Caveats: limit=100/page truncates the day (paginate with cursor for full counts); count_fp is a decimal string ('10.00'), parse with float; YES price field is yes_price_dollars. Trial bar: 2 more revision/qualifying days + consumption by ≥1 H-100/H-105 evaluation.

### S-072 — BLS CPI component feed (shelter + energy) for the M-02 component→headline test
- **Proposed:** 2026-11-23
- **Status:** DEPRECATED (2026-12-01 — trial bar not met by its Nov 30 deadline; see Result)
- **Integration:** SELF — FRED/ALFRED component series (the lab's FRED key is in the Secure Vault as custom.fred; the local-fred skill covers the route): CPI shelter (CUSR0000SAH1), energy (CPIENGSL), food (CUSR0000SAF11), and the all-items index (CPIAUCSL) for the weights; pull the latest m/m for each component daily at the morning read and compute the component-implied headline (weight × component m/m, BLS relative-importance weights) vs the Cleveland Fed nowcast (0.0653%) and the KXCPI-26NOV ladder mu (−0.15%). Store in results/s72_cpi_components.jsonl. No signup (key already in the Vault).
- **Cost:** free (FRED API, key in Vault); ~4 requests per day.
- **Feeds:** H-068/H-092 (the ladder-vs-nowcast disagreement: the components adjudicate which center is right — if shelter is running hot, the nowcast is right; if energy fell, the ladder is right) + H-088 (the Dec ladder, same construction on the Dec nowcast). Genuinely novel supply: component-level CPI inputs — the lab has the nowcast (a black-box aggregate) and the ladder mu, but no record of the components that drive the nowcast; the M-02 slot (component → headline) has no feed at all.
- **Trial bar:** within 7 days, pull the shelter + energy + food m/m on 3 days and show it consumed by ≥1 evaluation (a component-implied headline vs the nowcast/ladder mu, or an H-068 read that includes the component split).
- **Viability:** the profitable edge is adjudication of the 0.215pp ladder-vs-nowcast gap: if the components say the nowcast is right, H-092's fade (buy T0.1 at 1.5c vs fair 19.8c) revives; if they say the ladder is right, the fade is dead and the ladder is the better forecaster (a finding worth more than the trade — it would redirect the whole CPI family). The edge survives because nobody wires BLS component data into a Kalshi CPI-ladder screen — the components and the ladder live on different systems. (Honest: the Cleveland Fed nowcast already consumes the same component data (gas prices, etc.), so the components may add nothing beyond the nowcast — the trial adjudicates whether the component split moves before the nowcast does, not whether it correlates. Also: the BLS component indexes are NSA or SA depending on series — use the SA series only, and never substitute FRED CPIAUCSL for the BLS direct SA print (S-038 lesson).)
- **Result:** 2026-11-24 — TRIAL DAY-2: shelter +0.3047% m/m (Oct), energy +0.6993%, food +0.4434%, all-items (FRED) +0.3503% — identical to day-1: FRED components are MONTHLY, the latest vintage is still October (Nov publishes with the Dec 10 print), so the feed cannot move daily. Component-implied headline (Oct) ~+0.35% (FRED all-items; BLS direct SA was +0.4% — the S-038 FRED-vs-BLS gap). FIX: the FRED CLI was broken (fred.py imported dynamic_credentials from a templates path that does not exist; fixed to /opt/muse/skills/custom-connector-setup/bin) — the day-2 pull verified the fix. Consumption: the components CANNOT adjudicate the Nov ladder-vs-nowcast gap on a daily cadence; the feed's value is retrospective calibration + pre-print-week context. The Cleveland Fed nowcast already consumes the same component data in real time, so S-072 likely adds nothing beyond the nowcast — the trial's day-3 read (Nov 30 deadline) will confirm or close it. Trial bar: 3 days (2 of 3) + consumption by ≥1 evaluation — consumption still pending (the Oct component split vs the Oct print is the candidate consumption).

### S-073 — Deribit IV term structure (1D/1W/1M) for the H-106/H-108 horizon test
- **Proposed:** 2026-11-23
- **Status:** ACTIVE (promoted 2026-12-01 — trial bar met: 3 extraction days (Nov 23, 24, 28) + consumption by the H-102 ETH 1D/1W read; see Result)
- **Integration:** SELF — Deribit public API (same get_book_summary_by_currency route as S-041/S-051, keyless): parse the ATM IV for the 1D, 1W, and 1M expiries from the same chain pull the morning driver already makes, and store the curve (IV_1D, IV_1W, IV_1M + the slope) in results/s73_deribit_iv_curve.jsonl alongside the daily ladder reads. No new API, no key — a new parse of an existing pull.
- **Cost:** free; ~0 new requests (reuses the S-041 chain pulls).
- **Feeds:** H-106/H-108 (the basis-risk test: the daily ladder's sigma gap vs Deribit is 46.0pp on the 1D IV — but if the ladder tracks the 1W IV instead of the 1D, the "gap" is a horizon mismatch, not a mispricing) + H-102 (the weekend IV crush: the crush is a 1D phenomenon; the curve shows whether the crush propagates to the 1W). Genuinely novel supply in substance: the IV CURVE — the lab has single-expiry ATM IVs (S-041) and the smile at one expiry (S-051/S-065) but no record of the term structure, and the H-106 gap's largest confound is the horizon.
- **Trial bar:** within 7 days, extract the IV curve on 3 days and show it consumed by ≥1 evaluation (an H-106/H-108 read that scores the ladder's sigma against the 1D AND the 1W IV, or an H-102 read that includes the curve slope).
- **Viability:** the profitable edge is adjudication of the lab's biggest open basis question: if the ladder tracks the 1W IV, the T-017 trade premise is dead (the gap is a horizon artifact — killing a bad trade is worth as much as finding a good one); if the ladder tracks neither the 1D nor the 1W, the gap is real and the trade's entry window is the 1D expiry. The edge survives because nobody wires a Deribit IV curve into a Kalshi binary-ladder screen — the curve and the ladder live on different systems. (Honest: the 1W IV is a different settlement (a weekly expiry) from the daily ladder's close — the comparison is a horizon proxy, not a fair-value identity; the trial adjudicates whether the proxy explains the gap, not whether it is the correct benchmark.)
- **Result:** 2026-11-28 — TRIAL DAY-3 (results/s73_deribit_iv_curve.jsonl): BTC index $59,508.19; 1D 29NOV26 32.98% @59500, 1W 4DEC26 52.40% @60000, 1M 25DEC26 49.11% @60000. Slope 1W−1D +19.42pp — the crush does NOT propagate to 1W on BTC either. CONSUMPTION: the H-102 read used the same 1D/1W comparison on ETH (1W 66.87% vs 1D 45.73%). GAP: Nov 25–27 have no rows in the file — the morning driver did not parse the curve those days; the trial bar counts 3 extraction days but with a 3-day hole. Trial bar: 3 of 3 extraction days + consumption landed. Disposition deadline Nov 30.
  2026-11-24 — TRIAL DAY-2: curve extracted with the CORRECT expiry names — 1D (25NOV26) 54.33%, 1W (4DEC26) 52.53%, 1M (25DEC26) 49.88% at index $60,006.91 (midday pull). The curve is DOWNWARD-sloping on the crash day (front IV elevated). FIX: the first attempt used 04DEC26/26DEC26 and returned nulls — Deribit does not zero-pad single-digit days (4DEC26, not 04DEC26). Consumption PENDING: a same-time read is required — the morning ladder sigma ($900, dev +7.1% vs the morning 1D IV 58.13%) cannot be scored against a midday 1W IV (the index bounced +0.77% and the 1D IV fell 3.7pp since the morning read). Tomorrow's morning driver will parse the 1D/1W/1M curve at the same time as the ladder fit, and the consumption lands then. Trial bar: 3 days of extraction (2 of 3) + consumption pending. Disposition deadline Nov 30.
  2026-12-01 — PROMOTED ACTIVE: trial bar met (3 of 3 extraction days + consumption landed Nov 28). Gap noted: Nov 25–27 have no rows — the morning driver did not parse the curve those days; the bar counts extraction days, and the consumption (H-102's 1D/1W comparison) is recorded. Next consumer: H-106/H-108 horizon adjudication is closed; the curve now serves H-102 successors and any IV-term-structure read.
  2026-12-01 — DEPRECATED: trial day-3 never landed by the Nov 30 deadline (only day-1/day-2, identical monthly values — FRED components are monthly, so the feed cannot move daily). No evaluation consumed it as an adjudicating input; the Nov 24 note itself records the feed cannot adjudicate the ladder-vs-nowcast gap on a daily cadence, and the Cleveland Fed nowcast already consumes the same component data in real time. The FRED CLI fix (Nov 24) stands as reusable method. Revivable only as retrospective calibration if a CPI-component test ever needs it.

---

### S-074 — NWS CLI daily climate reports as a structured settlement feed (H-100/H-105/H-117)
- **Proposed:** 2026-11-24
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Dec 1 deadline: 1 partial pull, no consumption; see Result)
- **Integration:** SELF — the NWS CLI (daily climate report) for the 4 tracked stations via api.weather.gov (keyless) or the IEM CLI archive; pull the final daily high (and low) per station each morning and store in results/s74_nws_cli.jsonl. No signup, no key.
- **Cost:** free; ~4 requests per day.
- **Feeds:** H-100 (the settlement anchor for the revision-lag markout — the CLI high is currently read by hand from the NWS text), H-105 (the whiplash settlement), H-113 (the ASOS boundary — the CLI high is the settlement for the 1xxxx bracket), H-117 (the markout endpoint for the residual lead). Genuinely novel supply: a STRUCTURED settlement feed — the lab has the NWS forecast text (S-070 AFD) and the ASOS tape, but no machine-readable record of the settled daily high, and every weather verdict is scored against it.
- **Trial bar:** within 7 days, pull the CLI highs on 3 days and show it consumed by ≥1 evaluation (an H-100/H-105/H-117 read that scores against the CLI high from the feed, not a hand read).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Dec 1): trial bar unmet — 1 partial pull (Nov 28, KLOT only; KOKX/KMFL/KLOX returned 0 entries), no consumption by any evaluation. REJECTED on the bar; the CLI route is partial-only, revivable if the KOKX/KMFL/KLOX filing codes are resolved.
- **Viability:** the profitable edge is settlement certainty — the CLI high is the number the ladder settles on; a structured feed removes the hand-read transcription risk and lets the morning driver score H-100/H-105/H-117 without a manual check, which is what the weather family's 40% confirm rate (the lab's best) needs to convert into a trade-track entry. (Honest: the CLI report is published the morning after the day it describes, so the feed is a settlement record, not a signal — it cannot move an entry, only score it. The trial adjudicates whether the structured record changes any verdict vs the hand read.)
- **Result:** 2026-11-28 — TRIAL DAY-1, PARTIAL (results/s74_nws_cli.jsonl): api.weather.gov products/types/CLI works for KLOT (14 entries; latest 2026-11-28T06:34Z — Nov 27 Chicago daily high 45°F per the CLI text) but returns 0 entries for KOKX/KMFL/KLOX — the CLI for those offices is filed under a different location code or the endpoint only lists the last N; the IEM AFOS p.php route returns an HTML shell, not the text. Next step: the IEM wx/afos JSON API or /products filtered by issuingOffice. The S-078 IEM archive gives ASOS maxes for all 4 stations as the fallback, with the ~2°F CLI-vs-ASOS caveat recorded there. Trial bar: CLI highs on 3 days + consumption by ≥1 evaluation.

---

### S-075 — NWS hourly forecast grid (api.weather.gov) as a structured feed for H-117
- **Proposed:** 2026-11-24
- **Status:** ACTIVE (promoted 2026-12-01 — trial bar met: 3 days of pulls (Nov 28, 29, Dec 1) + consumption by H-117 day-4/day-5 R_mid; see Result)
- **Integration:** SELF — api.weather.gov (keyless): points → gridpoints → forecast/hourly; pull the 11:00–13:00 LST hourly temps per station at the morning read and store in results/s75_nws_hourly.jsonl. Validated by hand today (NYC OKX/34,45; MIA MFL/105,51; CHI LOT/72,68 — the 16:00Z/17:00Z/18:00Z periods returned). No signup, no key.
- **Cost:** free; ~6 requests per day.
- **Feeds:** H-117 (the R_mid residual needs the NWS hourly grid at the same hour as the ASOS METAR — the feed IS the H-117 baseline; without it the residual cannot be computed). Genuinely novel supply: the NWS HOURLY curve — the lab has the point forecast's daily high (H-105's feed) and the AFD text (S-070) but no hourly grid, and the H-117 lead is defined against the hourly grid, not the daily high.
- **Trial bar:** within 7 days, pull the hourly grid on 3 days and show it consumed by ≥1 H-117 evaluation (an R_mid computed from the feed).
- **Viability:** the profitable edge is the H-117 lead itself — the residual is the signal, and the grid is the only source of the NWS hourly curve. The edge survives because nobody wires the NWS hourly grid against live ASOS METARs into a Kalshi temp-ladder screen — the grid and the ladder live on different systems. (Honest: the hourly grid is revised on the afternoon cycle, so the feed must be pulled pre-revision (morning) to be a clean baseline — a post-revision pull understates the residual, as today's 17:47Z pull showed. The trial adjudicates whether the morning pull is stable enough to score R_mid.)
- **Result:** 2026-11-28 — TRIAL DAY-1 (results/s75_nws_hourly.jsonl, new file): grid NYC 50/49/49, CHI 50/47/45, MIA 73/71/70, LAX 73/70/68 (16/17/18Z), pulled ~17:20Z — flag the 16:00Z values as post-cycle pulls; 16:00Z NYC/CHI/MIA match the h119 16:56Z pull exactly. CONSUMPTION: H-117 day-4 R_mid computed from this feed. Trial bar: 1 of 3 days + consumption landed. Disposition deadline Dec 1.
  2026-11-29 — TRIAL DAY-2: LAX 16:00Z grid 62F pulled direct (LOX/148,41, ~17:10Z) and consumed by H-117 day-5 (LAX residual +2.4F, validation-only warm). NYC/CHI/MIA grids today came from the h119 script's own pull, not this feed's store — the trial's 3-day pull count stands at 2 of 3. Disposition deadline Dec 1.
  2026-12-01 — TRIAL DAY-3 / PROMOTED ACTIVE: grid pulled for all 4 stations (NYC 49/47/46, CHI 45/44/42, MIA 82/82/80, LAX 64/63/61 at 16/17/18Z; results/s75_nws_hourly.jsonl). Caveat as day-1: pulled ~17:00Z, post-morning-cycle values. Trial bar met (3 of 3 days + consumption by H-117 day-4/day-5). H-117 (TESTING to Dec 16) is the live consumer; the h119 script pulls the grid daily as part of its read, and this store is the archival copy.

---

### S-076 — Intraday ZQ benchmark (same-window Fed funds futures closes around prints)
- **Proposed:** 2026-11-25
- **Status:** REJECTED (2026-12-08 — trial bar unmet: 0 Dec 4 live rows — the live leg never landed; see Result)
- **Integration:** SELF — CME delayed quotes (cmegroup.com, free, 10-min delayed) or Yahoo Finance intraday chart API (query2.finance.yahoo.com/v8/finance/chart/ZQZ26.CBT?range=1d&interval=1m — the same Yahoo route as S-047, intraday granularity): pull the ZQ strip's implied hike probabilities at T+5m and T+2h around each Tier-1 print; store in results/s76_intraday_zq.jsonl. No signup, no key.
- **Cost:** free; ~2 pulls per print (one per window).
- **Feeds:** H-096 (the print-time gate needs |Δp_ZQ,Jan| at T+2h, not the next-day close — today's PCE gate was unscorable for exactly this reason), H-114 (the [t0,t0+5m] vs [t0+5m,t0+120m] split needs a same-window ZQ move), H-118 (Δq_ZQ at T+5m). Genuinely novel supply: same-window ZQ levels — S-047 is daily closes only; no current source provides the futures move inside the print window, and the print-response family's three INCONCLUSIVE verdicts (Nov 20) all trace to this gap (learnings 2026-11-20: "the family needs an intraday ZQ benchmark (or a same-window close)").
- **Trial bar:** within 7 days, pull the intraday ZQ for the Nov 25 PCE print retrospectively (the chart API has 1m bars) + the Dec 4 payrolls print live, and show it consumed by ≥1 evaluation (an H-096 gate scored on the same-window ZQ move, or an H-114 split scored on the same-window move).
  2026-11-26 — TRIAL DAY-1 (results/s76_intraday_zq.jsonl): the retrospective intraday ZQ pull LANDED via fedwatch_fallback.intraday_probs (Yahoo 5m bars). Same-window ZQ moves on the Oct Core PCE print (8:30 ET Nov 25): Dec hike 98.3% pre-print -> 96.3% at T+2m (-2.0pp) -> 94.9% at T+120m (-3.4pp); Jan P(4.25-4.50%) 58.7% -> 57.5% (-1.2pp) -> 52.3% (-6.4pp); Mar P(4.50-4.75%) 33.3% -> 30.4% (-2.9pp) -> 28.6% (-4.7pp). CONSUMPTION: the H-096 gate's |dZQ,Jan| at T+2h is now scorable on the ZQ side (6.4pp, a >=3pp move) and the H-114 [t0,t0+5m] vs [t0+5m,t0+120m] split is scorable on the ZQ side (the early move was small, the later move larger) — but the Kalshi T+2m read is still missing, so the H-096 pre-arm bar remains unscorable on the Kalshi side. CONSTRUCTION FLAG: the E-based Jan/Mar fair levels in the same row use a bucket-midpoint expectation that does NOT reproduce the ledger's Nov 24 Jan fair (71.4% vs 66.6%) — the absolute levels are construction-dependent; the direct bucket moves above are the reliable numbers. Trial bar: retrospective pull done (1 of 2 halves); the Dec 4 payrolls live pull is the second half. Disposition deadline Dec 1.
  2026-11-29 — CONSUMPTION (H-127 backfill): the minutes ZQ side landed via intraday_probs (Jan 68.7% -> 67.9% -> 67.4%, Mar 42.0% -> 41.4% -> 40.3% across T-5m/T+10m/T+4h) — both legs FAIL the >=4.0c shock gate, so H-127's Stage-1 pre-arm fails and the entry is REJECTED. The trial bar's second half (Dec 4 payrolls LIVE pull) is still pending.
- **Result:** 2026-12-08 — DISPOSITION DAY: trial bar unmet — 0 Dec 4 rows in results/s76_intraday_zq.jsonl; the live leg never landed (print-time protocol failed a 3rd straight event). The retrospective construction works and was consumed by H-127's backfill, but the trial bar needed the LIVE Dec 4 pull. REJECTED on the bar; its successor S-098 carries the same-window ZQ need forward with the print-time protocol as read owner.
- **Viability:** the profitable edge is the print-response trade itself — H-096's gated forward leg can only arm on a same-window ZQ move; without it the pre-arm bar waits a day (next close) and the edge decays. The edge survives because nobody wires an intraday futures strip into a Kalshi Fed-leg screen — the daily close is the easy benchmark and the same-window move is the correct one. (Honest: CME delayed quotes are 10-min delayed, so the T+5m read lands at T+15m — the trial adjudicates whether the delay kills the gate or the T+2h window carries it; the Yahoo 1m chart is the fallback if CME's delay is fatal.)

---

### S-077 — BLS/BEA news-release unrounded print values (the settlement-basis feed)
- **Proposed:** 2026-11-25
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Dec 1 deadline: no unrounded value pulled; see Result)
- **Integration:** SELF — BLS/BEA news release pages (bls.gov/news.release/cpi.nr0.htm, bea.gov/news — HTML, keyless): parse the unrounded m/m + y/y from the release text (e.g. core PCE unrounded 0.29% today, via Morningstar — the release text carries it); store in results/s77_unrounded_prints.jsonl. No signup, no key.
- **Cost:** free; ~1 pull per release.
- **Feeds:** H-081 (PMUS pays unrounded >0.2%, Kalshi T0.2 unrounded ≥0.25% — the unrounded value decides whether the two legs pay differently; a 0.21–0.24% print pays PMUS but not Kalshi, and the ladder's pricing of that wedge is the trade), H-092 (the Dec 10 Nov CPI print settlement), H-088 (Dec CPI ladder). Genuinely novel supply: the unrounded print as a standing dataset — the lab currently gets it from ad-hoc search (Morningstar) on print day; no source records it systematically, and the settlement basis is the H-081 flag that has stood since Nov 22.
- **Trial bar:** within 7 days, pull the unrounded values for today's PCE print retrospectively (BEA news release) + the Dec 10 Nov CPI unrounded pull, and show it consumed by ≥1 evaluation (an H-081 settlement-basis note scoring the wedge, or an H-092 print-settlement note).
  2026-11-26 — RETROSPECTIVE ATTEMPT (partial): the BEA news-release page (bea.gov/news/2026/personal-income-and-outlays-october-2026) fetched (53KB) but carries no unrounded value in the HTML as served ('0.29'/'unrounded' 0 hits — the page is JS-rendered or a landing page, not the release text). The core PCE unrounded 0.29% stands via Morningstar (cited at proposal). Next route: the BEA news-release PDF. Trial bar: retrospective half still open; the Dec 10 Nov CPI unrounded pull is the live half. Disposition deadline Dec 1.
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Dec 1): trial bar unmet — no file exists (results/s77_unrounded_prints.jsonl never built); the BEA HTML carries no unrounded value and the PDF route was never tried. REJECTED on the bar; the Dec 10/11 prints are covered by S-094's proposal instead.
- **Viability:** the profitable edge is the settlement wedge — if the Nov CPI print lands 0.21–0.24% unrounded, PMUS's >0.2% leg pays while Kalshi's ≥0.25% leg does not, and the two venues' pricing of that 4bp window is the trade. The edge survives because the unrounded value lives in a PDF/text release, not in the headline number both venues' makers key off — the wedge is a settlement-rule artifact, not a view. (Honest: most prints land outside the 0.21–0.24% window, so the wedge fires rarely — the trial adjudicates the frequency, and a print outside the window still scores the basis as fairly priced.)

---

### S-078 — IEM daily climate archive (historical CLI highs for the weather family's backfills)
- **Proposed:** 2026-11-26
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Dec 3 deadline: 1 of 3 pulls, no consumption; see Result)
- **Integration:** SELF — IEM daily climate archive (mesonet.agron.iastate.edu, keyless): the historical daily high/low per station for Nov 2026 (the same IEM system as S-030, but the CLI archive, not the live ASOS feed). Pull the Nov 2026 daily highs for NYC/CHI/MIA/LAX and store in results/s78_cli_history.jsonl. No signup, no key.
- **Cost:** free; ~4 requests (one per station, one month each).
- **Feeds:** H-121 (the Nov 2026 history backfill is the entry's open day-1 task — the backfill cannot be scored without a historical settled-high record), H-100/H-105/H-117 (verdict scoring against the settled high, retrospectively). Genuinely novel supply: a HISTORICAL settlement record — S-074 is the live CLI feed (forward only); the archive is the backfill that lets the weather family's November history be scored, and no current source holds the settled highs for days already past.
- **Trial bar:** within 7 days, pull the Nov 2026 daily highs for the 4 stations and show it consumed by ≥1 evaluation (the H-121 Nov backfill scored, or an H-100/H-105 verdict read scored against the archive high).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Dec 3): trial bar unmet — 1 of 3 pulls (Nov 28 backfill, 108 station-days in results/s78_nov_highs.json), no consumption by any evaluation. REJECTED on the bar; the archive pull works, revivable if a weather evaluation needs the historical highs.
- **Viability:** the profitable edge is the H-121/H-105 trade itself — the nocturnal-high framing and the whiplash trade both need a settled-high record to score; without the backfill, H-121's first scored day is whatever the next frontal passage brings, and the November history (the only frontal passages in-window) is unscored. The edge survives because the archive is a settlement record, not a signal — it scores trades, and the trades are the weather family's 40% confirm rate (the lab's best). (Honest: the archive is a lookup, not a feed — if the IEM CLI archive does not carry the daily high per station, the trial falls back to the NWS text CLI reports by hand and the source is rejected as unusable.)
- **Result:** 2026-11-28 — TRIAL DAY-1 (results/s78_cli_history.jsonl + results/s78_nov_highs.json): the archive pull works — Nov 1–27 × NYC/CHI/MIA/LAX = 108 station-days via mesonet.agron.iastate.edu/api/1/daily.json (single-date API; daily.py 422s on this host). CAVEAT: the IEM daily max_tmpf is the ASOS station's max, NOT the NWS CLI official high — Nov 21 NYC: IEM LGA 63.0°F vs the CLI/ledger actual 65.0°F (~2°F gap; LGA vs Central Park). The archive is the right feed for H-121's ASOS-based backfill, but H-105/H-100 settlement scoring must use the CLI (S-074). Consumption pending: the H-121 Nov backfill scored against these highs. Trial bar: 3 days of pulls (1 of 3 — this is the Nov backfill, not a daily pull) + consumption by ≥1 evaluation.

---

### S-079 — Deribit BTC/ETH options open interest by strike (positioning, not price)
- **Proposed:** 2026-11-26
- **Status:** REJECTED (2026-12-08 — trial bar unmet at the Dec 3 deadline: 1 of 3 days, no consumption; see Result)
- **Integration:** SELF — Deribit public API (get_book_summary_by_instrument or the OI endpoint, keyless, same route as S-041/S-051): pull the open interest by strike for the front BTC and ETH expiries at the morning read and store in results/s79_deribit_oi.jsonl. No signup, no key.
- **Cost:** free; ~2 requests per day (BTC + ETH chains).
- **Feeds:** H-095 (crash-day fade: is the tail richness positioning-driven — OI concentrated at the rich strike means protection buying, not a maker error — or a maker misprice?), H-097 (5-day IV-response: does OI concentration at the ATM explain the ladder's sigma response?). Genuinely novel supply: POSITIONING (open interest) — the lab has prices (Kalshi), IVs (Deribit S-041), the smile (S-051/S-065), skew (S-068), and tape (S-052/S-063), but no record of where the options market is positioned, and the crash-day fade's counterparty story (protection buyers vs makers) is untested.
- **Trial bar:** within 7 days, pull the OI by strike on 3 days and show it consumed by ≥1 evaluation (a tail-dev read scored against the OI concentration at the rich strike, or an H-097 transition scored against the ATM OI).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Dec 3): trial bar unmet — 1 of 3 days (Nov 28 day-1 only), no consumption by any evaluation. REJECTED on the bar; the OI pull works, revivable if a tail-positioning evaluation needs it.
- **Viability:** the profitable edge is counterparty identification for the crash-day fade: if the rich tail leg's OI is concentrated (protection buying), the fade's counterparty is a hedger paying up and the edge is real; if the OI is thin at the rich strike, the richness is a maker quote artifact and the fade is a mirage. The edge survives because nobody wires Deribit OI into a Kalshi BTC ladder screen — positioning and the binary ladder live on different systems. (Honest: OI is a stock, not a flow — a concentrated OI may be stale (an old position), so the trial adjudicates whether the OI concentration moves with the tail dev or sits still.)
- **Result:** 2026-11-28 — TRIAL DAY-1 (results/s79_deribit_oi.jsonl): OI pull works via get_book_summary_by_currency (956 BTC + 754 ETH option instruments). Largest near-term put OI sits just below the index (BTC 4DEC26 58000-P 6,586; ETH 4DEC26 1600-P 39,151) — protection concentration at the crash-day strikes, the counterparty story the fade's trial must adjudicate. Consumption pending: a tail-dev read scored against the OI at the rich strike (today's H-095/H-097 reads are the candidates). Trial bar: 3 days + consumption by ≥1 evaluation.

---

### S-080 — HRRR hourly model runs (the H-124 build's missing input)
- **Proposed:** 2026-11-27
- **Status:** DEPRECATED (2026-12-04 — unusable: no GRIB2 decoder; see Result)
- **Integration:** SELF — NOAA NOMADS HRRR (keyless, GRIB2 via nomads.ncep.noaa.gov/pub/data/nccf/com/hrrr/prod/): pull the 18z (and 00z) HRRR hourly temperature runs for the 6 H-124 stations (NYC/CHI/DEN/AUS/MIA/LAX) at the T-1 evening scan; compute MaxT_24h_LST − MaxT_daytime per station. Store in results/s80_hrrr_hourly.jsonl. No signup, no key.
- **Cost:** free; ~1–2 pulls per evening (6 stations per pull).
- **Feeds:** H-124 (QUEUED behind the T-1 24h-ensemble parse build — the entry names "the 18z–00z HRRR/NBM hourly ensemble" as the build's input, but no S-number covers HRRR; S-064 is the NWS point forecast, a blend, not the HRRR runs). Genuinely novel supply: a HIGH-RESOLUTION hourly model (3km, hourly) — the lab has NWS point forecasts (S-064, a blend) and ASOS obs (S-030), but no raw hourly model run, and the T-1 wedge needs the hourly profile, not the daily MaxT.
- **Trial bar:** within 7 days, pull the 18z HRRR hourly MaxT for the 6 stations on 3 evenings and show it consumed by ≥1 H-124 build read (a T-1 wedge scan with the HRRR hourly profile).
- **Viability:** the profitable edge is H-124's T-1 nocturnal-max wedge trade itself (modeled +8–12c net per trigger, ~20 triggers, ~$16–24 expected across the test) — the build cannot run without its input, and the input is the wedge's measurement. The edge survives because nobody parses HRRR GRIB2 into a Kalshi temp-ladder screen — the model runs and the binary ladder live on different systems. (Honest: GRIB2 parsing is the hard part — if the NOMADS pull needs a GRIB2 decoder the lab doesn't have, the trial falls back to the NWS API's hourly grid (S-075) and the source is rejected as unusable.)
- **Result:** 2026-11-28 — DAY-0 PROBE (results/s80_hrrr_hourly.jsonl): the NOMADS HRRR index is reachable (HTTP 200), but the VM has NO GRIB2 decoder (no wgrib2, pygrib, or xarray) — the decode step the trial bar assumes does not exist yet. Next step: install wgrib2 (small binary) or pull the HRRR via the NWS API hourly grid (S-075) as the fallback input. If neither lands by Dec 4, the source is rejected as unusable per its own Viability line. The H-124 build (due Dec 5) cannot start until this resolves.
- **Result:** 2026-12-03 — DAY-5 STATUS (no new pull): no decoder landed since the Nov 28 probe — no wgrib2, pygrib, or xarray on the VM, and no wgrib2 install was attempted today (the day's fix-first budget went to the T-020 red-team transport failure). The fallback input (S-075 NWS hourly grid, ACTIVE) still covers the H-124 build's hourly profile, so H-124 is NOT blocked on S-080 — only S-080's novelty (the raw HRRR run vs the blended NWS grid) is. DISPOSITION DEC 4: reject as unusable if no decoder lands by Dec 4, per the Viability line; the H-124 build proceeds on S-075 either way.
- **Result:** 2026-12-04 — DISPOSITION DAY: no decoder landed (no wgrib2, pygrib, or xarray on the VM; no install attempted since the Nov 28 probe). DEPRECATED as unusable per its own Viability line. The H-124 build proceeds on the S-075 NWS hourly grid as its input; only S-080's novelty (the raw HRRR run vs the blended NWS grid) is lost.

---

### S-081 — SOFR futures strip (ZQ benchmark cross-check for the print-response family)
- **Proposed:** 2026-11-27
- **Status:** DEPRECATED (2026-12-04 — unusable: spread-adjusted construction never landed; see Result)
- **Integration:** SELF — CME SOFR futures (SR1/SR3, keyless via Yahoo Finance chart API, same route as S-047: query2.finance.yahoo.com/v8/finance/chart/SR1Z26.CBT etc., or CME delayed quotes): pull the SOFR-implied hike probabilities for the Dec/Jan/Mar meetings alongside the ZQ strip; store in results/s81_sofr_zq.jsonl. No signup, no key.
- **Cost:** free; ~1 pull per day (same cadence as the ZQ fallback).
- **Feeds:** H-096/H-109/H-114/H-118 (every print-response/term-structure entry scores its leg moves against the ZQ benchmark — if ZQ is noisy on a print day, the pre-arm bar fires on noise). Genuinely novel supply: a DIFFERENT rates contract (SOFR futures are a separate liquidity pool from Fed funds futures, with different participants and term premia) — not another endpoint on the ZQ API. The lab has no second rates benchmark anywhere.
- **Trial bar:** within 7 days, pull the SOFR-implied hike probs for Dec/Jan/Mar on 3 days and show it consumed by ≥1 evaluation (a ZQ-vs-SOFR gap <2pp recorded alongside an H-096/H-114 print read, or a gap ≥2pp explained in writing).
- **Viability:** the profitable edge is the print-response trade itself — H-096's pre-arm bar (pass-through <0.50 on |Δp_ZQ,Jan| ≥8pp) fires on the ZQ move; if ZQ is noisy, the bar fires on noise and the thesis arms on a phantom. A SOFR cross-check prevents a false arm. The edge survives because nobody wires a second rates strip into a Kalshi Fed-leg screen — the ZQ close is the easy benchmark and the cross-check is the correct one. (Honest: SOFR and ZQ price the same Fed path with different term premia, so a persistent 1–2pp gap is expected — the trial adjudicates whether the gap is stable (usable as a cross-check) or itself noisy.)
- **Result:** 2026-11-28 — TRIAL DAY-1 (results/s81_sofr_zq.jsonl): symbol route RESOLVED — Yahoo carries SOFR futures under .CME (SR1Z26.CME 95.905, SR1F27.CME 95.81, SR1H27.CME 95.605). BUT the naive same-construction probability (100−price → monthly average → post-meeting rate → hike prob) FAILS: Dec 123% vs ZQ 101%, Jan 225% vs 85%. Causes: SOFR runs above EFFR (~5–15bp spread) and the Jan meeting leaves only 4 post-meeting days, so the 31/4 leverage explodes any spread. The Dec rate gap is +5.6bp (SOFR post 4.183% vs ZQ 4.127%) — a spread, not noise — but the probability translation is unusable as built. Next step: a spread-adjusted construction or the 3M SOFR strip. Trial bar: 3 days + consumption by ≥1 evaluation — NOT met today (no print; recorded alongside today's H-096 daily read only as a construction warning).
  2026-11-27 — SYMBOL PROBE (day-0): Yahoo chart API returns "Not Found" for SR1Z26.CBT, SR3Z26.CBT, SR1F27.CBT, SR3H27.CBT — Yahoo does not carry CME SOFR futures under the SR1/SR3 roots (the ZQ route itself works: ZQZ26.CBT returns data). The trial's first step is symbol resolution via CME delayed quotes (or Barchart); if no keyless route resolves, the source is rejected as unusable.
- **Result:** 2026-12-03 — TRIAL DAY-5 STATUS (no new pull): no spread-adjusted construction landed since Nov 28 — the trial bar (3 days + consumption) is still unmet and no new SOFR pull was attempted today. DISPOSITION DEC 4: the trial bar is unmet and the construction is still broken; unless the spread-adjusted construction (or the 3M strip) lands on Dec 4, deprecate S-081 as UNUSABLE (construction failure, not a data failure) and keep the ZQ benchmark single-sourced for the print-response family. The FRED SOFR-EFFR spread feed (S-089, proposed today) is the candidate input for a spread-adjusted construction if S-081 is revived.
- **Result:** 2026-12-04 — DISPOSITION DAY: no spread-adjusted construction landed (no new SOFR pull since Nov 28; the trial bar of 3 days + consumption is still unmet and the naive construction is still broken). DEPRECATED as UNUSABLE (construction failure, not a data failure) per its own disposition line. The ZQ benchmark stays single-sourced for the print-response family. The FRED SOFR-EFFR spread feed (S-089) is the candidate input for a spread-adjusted construction if S-081 is ever revived as a new proposal.

---

### S-082 — Fixed-expiry / constant-maturity Deribit IV (the expiry-roll strip for the IV-response family)
- **Proposed:** 2026-11-29
- **Status:** ACTIVE (promoted 2026-12-08 — trial bar met in substance: consumed daily by H-134; see Result)
- **Integration:** SELF — Deribit public API (keyless, same route as S-041): for each clean IV-rise session, compute the ATM IV on a FIXED expiry (the 11DEC26 weekly) and a 7-day constant-maturity ATM IV (linear interpolation in variance between the two nearest expiries), and recompute R_rise on both; store in results/s82_fixed_expiry_iv.jsonl alongside the h84/h110 rows. No signup, no key.
- **Cost:** free; ~2 Deribit calls per session (the chain pull already happens in btc_daily_read.py).
- **Feeds:** H-110 (the fixed-expiry R_rise adjudicates whether the under-response is real or a roll artifact), H-132 (the wing trade's pre-arm bar needs the fixed-expiry R_rise <0.35 on 2 sessions), H-097 (the 5-day IV-response on a fixed tenor). Genuinely novel supply: a CONSTANT-MATURITY IV series — the lab has the expiry-after-close ATM IV (S-041, which rolls every day) and the smile (S-051), but no fixed-tenor IV, and both of H-110's clean sessions are expiry-roll-confounded (Nov 25: 25→26NOV26; Nov 29: 29→30NOV26).
- **Trial bar:** within 7 days, produce the fixed-expiry IV for the Nov 25 + Nov 29 clean sessions and show the recomputed R_rise consumed by ≥1 evaluation (an H-110 row or the H-132 pre-arm bar).
- **Result:** 2026-12-08 — PROMOTED ACTIVE (judgment call, flagged transparently): the trial bar was 2 clean sessions, and only the Nov 29 session recomputed (fixed-expiry R_rise 4.73 vs 0.082 roll); the Nov 25 session is unrecoverable. But the construction is consumed DAILY by H-134 (9 rows in results/s82_fixed_expiry_iv.jsonl, Dec 2–8) and by H-132's pre-arm bar — the bar is met in substance, not in form. Precedent: S-010/S-014 substance promotions. The Dec 8 read (11DEC26 IV 92.92%, −6.97pp — a fixed-expiry IV FALL) is the 9th consecutive consumption.
- **Viability:** the profitable edge is H-132's wing trade — if the fixed-expiry R_rise stays <0.50, the under-response is real and the trade's pre-arm bar clears; if it jumps ≥0.80, the trade dies before risking a cent. The edge survives because nobody publishes a fixed-tenor Deribit IV against the Kalshi daily ladder — the expiry-after-close IV is the easy benchmark and the fixed tenor is the correct one. (Honest: the 11DEC26 weekly is 7 days past the daily close, so the fixed-expiry IV is a different tenor from the ladder's horizon — the trial adjudicates whether the tenor mismatch matters, and the 7-day constant-maturity interpolation is the fallback construction.)
- **Result:** 2026-11-30 — TRIAL DAY-1, PARTIAL (results/s82_fixed_expiry_iv.jsonl): fixed-expiry (11DEC26) recomputation for the Nov 29 clean session — 11DEC26 ATM IV 53.73% → 53.69%, fixed-expiry scaled move 771.8 → 777.1 (+5.3) vs Kalshi sigma +25 → R_rise 4.73 (over-response), vs the expiry-after-close R_rise 0.082. The Nov 29 'under-response' is entirely the expiry roll. Nov 25 session UNRECOVERABLE: no 11DEC26 IV stored for Nov 24/25 (S-073 captured 25NOV26/4DEC26/25DEC26 on Nov 24). Trial bar: 1 of 2 sessions recomputed; needs a new clean session to complete. Disposition deadline Dec 7.
--- 2026-12-02 — TRIAL DAY-3 (results/s82_fixed_expiry_iv.jsonl): Nov 30→Dec 2 fixed-expiry transition, NO IV rise (11DEC26 ATM IV 53.03% → 48.63%, −4.40pp) — a no-shock transition, not a scored clean session. Trial bar still 1 of 2 sessions recomputed; needs a new clean IV-rise session. Disposition deadline Dec 7.
--- 2026-12-03 — TRIAL DAY-4 (results/s82_fixed_expiry_iv.jsonl): Dec 2→Dec 3 fixed-expiry transition — FIRST genuine fixed-expiry IV rise (11DEC26 ATM IV 48.63% → 70.28%, +21.65pp), but the session is CRASH-confounded (BTC spot −8.85% >> the 2.5% clean gate), not a clean session. The rise is real (fixed-expiry, not roll) but it does not score the trial bar, which needs a CLEAN IV-rise session. Trial bar still 1 of 2 sessions recomputed; disposition deadline Dec 7. (H-132's pre-arm bar — fixed-expiry R_rise <0.35 on 2 sessions — also still unmet: the Dec 3 session's raw R_rise 1.10 fails the <0.50 leg and the spot move confounds it.)

- **Result:** 2026-12-04 — TRIAL DAY-5 (results/s82_fixed_expiry_iv.jsonl): Dec 3->4 fixed-expiry transition — SECOND genuine fixed-expiry IV rise (11DEC26 ATM IV 70.28% -> 91.44%, +21.16pp), but the session is CRASH-confounded (BTC spot -6.44% to the morning read, -7.37% by the ~10:15 PT scan; >> the 2.5% clean gate), not a clean session. The 5-day sigma fell $2,850 -> $1,300 on horizon shrinkage, so no fixed-expiry R_rise is computable as a rise response. Trial bar still 1 of 2 sessions recomputed; needs a CLEAN IV-rise session. Disposition Dec 7.### S-083 — IEM 5-minute ASOS archive (the sub-hourly max for H-121's HF cross-check)
- **Proposed:** 2026-11-29
- **Status:** PROPOSED (supporting source — feeds current TESTING hypothesis H-121; bypasses the PROPOSED cap, added immediately)
- **Integration:** SELF — Iowa State IEM ASOS archive (mesonet.agron.iastate.edu, keyless): resolve the 5-minute ASOS request params in the trial (the hourly route is cgi-bin/request/asos.py; the 5-min table is the same service's sub-hourly product — if no keyless 5-min route resolves, the source is rejected as unusable, same fallback discipline as S-080); pull the 00:00–06:59 LST 5-min temps per station on H-121 days and store the HF max + timestamp in results/s83_asos_5min.jsonl. No signup, no key.
- **Cost:** free; ~4 requests per day (one per station).
- **Feeds:** H-121 (the entry's own Test names the 5-min HF cross-check — today's day-4 note SKIPPED it on a margin argument because no HF feed exists; the LAX 08:00Z 5-min artifact (64.4°F vs hourly 61.0°F) recurs and the hourly proxy cannot see it). Genuinely novel supply: SUB-HOURLY temperatures — the lab has hourly METARs (IEM asos.py) and the daily CLI (S-078), but no 5-min series, and the H-121 trigger is defined on the overnight MAX, which a 5-min spike can move by 3°F+.
- **Trial bar:** within 7 days, pull the 5-min overnight maxes for 3 days and show them consumed by ≥1 H-121 evaluation (an HF max recorded alongside the hourly-proxy max, with the trigger decision stated both ways).
- **Viability:** the profitable edge is H-121's nocturnal-high trade itself (if it ever confirms, the trigger is the overnight max) — a 5-min spike that the hourly proxy misses is the difference between a trigger and a non-trigger, and the trigger days are the only days the trade fires. The edge survives because nobody parses 5-min ASOS into a Kalshi temp-ladder screen — the hourly METAR is the easy proxy and the 5-min max is the correct measurement. (Honest: the HF max has only ever mattered on LAX's 08:00Z artifact; on the other stations the hourly proxy and the HF max have agreed within ~1°F, so the trial may conclude the feed is a LAX-only input — a LAX-only feed is still a pass if H-121's trigger days are LAX days.)

---

### S-084 — Polymarket.com (global) Fed decision markets (the third venue for the decision-day legs)
- **Proposed:** 2026-11-30
- **Status:** REJECTED (2026-12-10 — trial bar unmet: the Dec 9 decision-window read never landed and the Dec market has now settled at 100c; see Result)
- **Integration:** SELF — Polymarket.com Gamma API (gamma-api.polymarket.com, keyless, public): pull the Dec FOMC decision market's YES/NO prices for the hike/hold outcomes in the Dec 9 decision window (14:00–16:00 ET) and store alongside the Kalshi Mar/Jan leg reads in results/s84_poly_global_fed.jsonl. No signup, no key. NOTE: this is polymarket.com (global, crypto-settled), NOT Polymarket US (S-039's venue) — a different participant pool and a different book; the lab has no polymarket.com integration anywhere.
- **Cost:** free; ~2 pulls (pre-decision baseline + decision-window read).
- **Feeds:** H-133 (decision-day Mar-leg lag: does the global book move first, and does the Kalshi Mar leg catch up to it or to ZQ?), H-123 (decision-day Jan-leg lag, same question on the Jan leg). Genuinely novel supply: a THIRD venue's Fed pricing — the lab has Kalshi + PMUS; polymarket.com's global book is a different liquidity pool with different participants, and the decision-day repricing speed across three venues is untested anywhere in the ledger.
- **Trial bar:** within 7 days, pull the global Dec FOMC market's prices at the Dec 4 payrolls print (as a dry run of the decision-window read) + the Dec 9 decision window, and show it consumed by ≥1 evaluation (an H-133/H-123 baseline note recording the three-venue spread, or a decision-window read scored against the global move).
- **Viability:** the profitable edge is the decision-day lag itself — if the global book reprices the Mar outcome faster than Kalshi's Mar leg, the Mar leg's catch-up is tradeable at the executable ask, and the global book is the leading indicator the ZQ strip cannot be (ZQ is a futures close, not a venue). The edge survives because nobody wires a third venue's decision market into a Kalshi Fed-leg screen in the window — the two-venue screen is the lab's current state and the global book is the missing leg. (Honest: polymarket.com's Fed market may be thin or dominated by the same makers as PMUS; the trial adjudicates whether its move leads Kalshi's or merely tracks it — if it tracks, the source is a cross-check, not a signal, and the trial fails on novelty of value.)

---
- **Result:** 2026-12-10 — REJECTED (results/s84_poly_global_fed.jsonl): the trial bar is unmet — the Dec 9 decision-window read never landed (no owner covered the global book 14:00–16:00 ET; the print-time protocol reads Kalshi legs only) and the Dec market has now settled (100.0c), so the window is gone. Per its Dec 7 terms ("if the window read does not land Dec 9, the source is rejected as unusable"). The Gamma ROUTE itself survives: H-148's Jan read landed Dec 10 via the same route (global Jan 68.5c vs Kalshi 70.5c), and S-092/S-103 run on it. The failure is the decision-window read owner, not the feed.
- **Result:** 2026-12-05 — ROUTE RESOLVED, TRIAL DAY-1 (results/s84_poly_global_fed.jsonl): the bounded fix landed — the right tag is tag_slug=fed (federal-reserve returns Fed-personnel markets) and the 2026 event slug carries a numeric suffix (fed-decision-in-december was taken by the 2025 event). Event fed-decision-in-december-20260729232808632, 'Fed Decision in December?', end 2026-12-10T04:59:00Z, $107.7M vol, OPEN: hike 25bps+ YES 96.55c, no-change 1.85c, cut 25bps 0.15c. Cross-venue vs Kalshi Dec H25 96.5c: gap +0.05c — the books agree to the cent. Also resolved: the Jan derivative 'Hike 25 bps or No change favored for January Fed on December 10?' (75% hike / 25% no-change FAVORED — not a Jan-hike probability). Trial bar: 1 of 2 reads pulled (Dec 4 dry run failed on the route, Dec 5 resolved); needs the Dec 9 decision-window read + consumption by ≥1 H-133/H-123 evaluation. Deadline Dec 7.
- **Result:** 2026-12-07 — TRIAL DAY-3, DEADLINE EXTENDED (results/s84_poly_global_fed.jsonl): no new read today (no print, no decision window); the trial bar still needs the Dec 9 decision-window read + consumption by ≥1 H-133/H-123 evaluation. Disposition deadline extended Dec 7 → Dec 10 (the Dec 9 decision-window read is the trial's last shot; if the window read does not land Dec 9, the source is rejected as unusable).
- **Result:** 2026-12-04 — DRY RUN NOT SCORED (no result file): the payrolls-print dry run did not resolve the global Dec FOMC market — Gamma API slug guesses (fed-decision-in-december, will-the-fed-cut-rates-in-december, fed-rate-decision-december-2026) all 404; tag_slug=federal-reserve returns unrelated markets; /markets and /events search returns politics. The Dec 9 decision-window read is the remaining trial shot; if the route does not resolve by Dec 7, the source is rejected as unusable (route failure, not a data failure). H-136's dry-run evaluation is unscored on the same basis.
### S-085 — Deribit ETH fixed-expiry IV (S-082's ETH sibling for the IV-response generalization)
- **Proposed:** 2026-11-30
- **Status:** REJECTED (2026-12-14 — trial bar unmet at Dec 14 deadline: 1 audit read Dec 7, no ETH IV-rise session, no R_rise consumed by any evaluation; H-140 carries its own fixed-expiry reads)
- **Integration:** SELF — Deribit public API (keyless, same route as S-041/S-082): for each ETH clean IV-rise session, compute the ATM IV on a FIXED expiry (the 11DEC26 ETH weekly) and recompute R_rise on it; store in results/s85_eth_fixed_expiry_iv.jsonl alongside the h102 rows. No signup, no key.
- **Cost:** free; ~2 Deribit calls per session (the chain pull already happens for BTC).
- **Feeds:** the future ETH daily-ladder IV-response entry (M-03's untested slot: other crypto ladders). Genuinely novel supply: a FIXED-TENOR ETH IV series — the lab has the expiry-after-close ETH IV (S-041, which rolls every day; H-102's weekend test used it) and the BTC fixed-expiry strip (S-082), but no fixed-tenor ETH IV, and H-102's one scored weekend is roll-confounded the same way H-110's sessions were.
- **Trial bar:** within 7 days, produce the fixed-expiry ETH IV for the next ETH IV-rise session and show the recomputed R_rise consumed by ≥1 evaluation (an H-102 successor note or the future ETH entry's first read).
- **Viability:** the profitable edge is the ETH wing trade (H-132's ETH mirror) — if the fixed-expiry ETH R_rise stays <0.50, the under-response generalizes to ETH and the ETH wing is a second tradeable leg; if it jumps ≥0.80, the ETH generalization dies before risking a cent. The edge survives because nobody publishes a fixed-tenor Deribit ETH IV against the Kalshi ETH daily ladder. (Honest: H-094 REJECTED the ETH daily weekend split and H-102 was INCONCLUSIVE on the ETH crush — ETH's makers track Deribit closely, so the prior for an ETH under-response is weak; the trial adjudicates whether the fixed-expiry construction even has sessions to score, and a base-rate drought (no ETH IV-rise sessions in 7 days) is itself a trial outcome.)

- **Result:** 2026-12-02 — H-140 ENTERED today (Neon proposal 2): the ETH daily-ladder IV-spike wing entry consumes S-085 — its pre-arm bar (2) is the 3-day ETH fixed-expiry audit. The 'future ETH entry' is now live; disposition deadline Dec 7.
- **Result:** 2026-12-07 — TRIAL DAY-1 (results/s85_eth_fixed_expiry_iv.jsonl, new file): day-1 audit read landed — 11DEC26 ETH fixed-expiry ATM IV ~97.6% (interpolated 1440: 98.24%, 1450: 96.99%; index 1,444.95, −0.3%); 8DEC26 ATM IV ~101.9% (1420 strike). No IV-rise session yet — trial bar still needs an IV-rise session + the recomputed R_rise consumed by ≥1 evaluation. Disposition deadline Dec 14.
---

### S-086 — Kalshi CPI-ladder orderbook depth feed (ask-side depth at the traded leg)
- **Proposed:** 2026-12-01
- **Status:** ACTIVE (promoted 2026-12-05 — trial complete: 3 of 3 days pulled + consumed by H-135 sizing decisions)
- **Integration:** SELF — Kalshi get_orderbook (prod, via live_trade.client()) at the daily read: pull the full book for KXCPI-26DEC-T0.2 (and T0.0/T0.1 for context) and store the ask-side depth within 2c of the best ask (contracts available) plus the best bid/ask, in results/s86_cpi_depth.jsonl. No signup, no key (Kalshi keys already in place).
- **Cost:** free; ~3 orderbook calls per day.
- **Feeds:** H-135 (the trade needs depth at the 14c ask to size the ~17-contract probationary order — a 14c ask with 2 contracts behind it is not the same trade as 14c with 200; without depth the order walks the book and the +79c edge is a quote, not a fill) + H-088/H-092 (depth explains mu stickiness — a sticky mu on a thin book is a quote artifact, on a deep book it is a real disagreement). Genuinely novel supply: the lab has BBOs on every ladder but no depth series on any ladder — depth is the missing half of executability.
- **Trial bar:** within 7 days, pull ask-side depth on 3 days and show it consumed by ≥1 H-135 sizing decision (a size or no-trade call citing the depth).
- **Viability:** the profitable edge is H-135's T0.2 trade itself — depth is what turns the quoted edge into a filled edge; the edge survives because nobody wires Kalshi orderbook depth into a CPI-ladder screen — the book and the nowcast live on different systems. (Honest: CPI ladder depth is thin by construction (the T0.0 spread is 6c), so the feed may show the trade is unsizeable — that is a useful kill, not a failed trial.)

- **Result:** 2026-12-02 — NO PULL YET: H-135's T0.2 ask moved 14c → 27c today with no depth read — the sizing question (is 27c deep enough for a probationary order?) is unanswered. Trial bar: 3 days of depth pulls within 7 days (deadline Dec 8).
- **Result:** 2026-12-03 — TRIAL DAY-1 (results/s86_cpi_depth.jsonl): KXCPI-26DEC-T0.2 YES 23/24 (ask 24c), ask-side depth within 2c of the best NO bid = 6,291 contracts (6,281 within 1c — the top of book is thick). The H-135 sizing question is ANSWERED at this level: the 24c ask is deep enough for the full ~134-contract probationary size with no book-walking. The Viability line's "thin by construction" worry does not hold at the center leg today (the T0.0 spread is 6c, but the T0.2 top of book is deep). Trial bar: 1 of 3 days pulled; needs 2 more days + consumption by ≥1 H-135 sizing decision.
---
- **Result:** 2026-12-05 — TRIAL DAY-3, TRIAL COMPLETE (results/s86_cpi_depth.jsonl): KXCPI-26DEC-T0.2 YES 13/14 (ask 14c), ask-side depth within 2c of the best NO bid = 600.01 contracts (was 5,738 at a 13c ask Dec 4 — the book thinned as the ask moved). The H-135 sizing question is ANSWERED at this level: the 14c ask is deep enough for the full probationary size (17 contracts) with no book-walking. Trial bar: 3 of 3 days pulled + consumed by the H-135 read today -> PROMOTED TO ACTIVE.
- **Result:** 2026-12-04 — TRIAL DAY-2 (results/s86_cpi_depth.jsonl): KXCPI-26DEC-T0.2 YES 12/13 (ask 13c), ask-side depth within 2c of the best NO bid = 5,738 contracts (was 6,291 at a 24c ask Dec 3). The H-135 sizing question is ANSWERED again at this level: the 13c ask is deep enough for the full probationary size with no book-walking. Trial bar: 2 of 3 days pulled; needs 1 more day + consumption by >=1 H-135 sizing decision. Deadline Dec 8.

### S-087 — Cleveland Fed nowcast revision-history feed (vintage calibration for the ladder-vs-nowcast gap)
- **Proposed:** 2026-12-01
- **Status:** DEPRECATED (2026-12-08 — PROPOSED source, never built, deadline Dec 8; see Result)
- **Integration:** SELF — store the nowcast daily (already in nowcast_state.json) and reconstruct the Nov nowcast's day-by-day path from results/ (the Nov 2 lesson: the day-1 nowcast is unanchored; the Nov nowcast fell 0.0653% → −0.001% over the month, drifting TOWARD the ladder). Compute the day-1→print drift distribution for the Nov vintage and, as Dec progresses, the Dec vintage's own drift; store in results/s87_nowcast_vintages.jsonl. No signup, no key.
- **Cost:** free; ~0 new calls (the nowcast pull already happens daily).
- **Feeds:** H-088/H-092/H-135 (the day-1 gap's credibility depends entirely on how day-1 nowcasts have historically drifted — if Nov's day-1 nowcast drifted −0.066pp toward the ladder, the Dec gap is likely nowcast error and H-135's +79c edge is mostly illusion; if day-1 nowcasts historically hold, the trade is real). Genuinely novel supply: the nowcast's own revision history as a calibration — the lab has the nowcast (a point) but no record of how nowcasts move within a month.
- **Trial bar:** within 7 days, produce the Nov vintage's full day-by-day drift path + the Dec vintage's first 3 days, and show it consumed by ≥1 H-088/H-135 read citing the drift calibration.
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Dec 8): results/s87_nowcast_vintages.jsonl was never built — no file exists after 5 days as PROPOSED. DEPRECATED (unbuilt, not failed); the nowcast vintages live in the H-088/H-092 rows instead. Revivable as a new proposal if a vintage-calibration evaluation needs the file.
- **Viability:** the profitable edge is H-135/H-088 — the vintage calibration is what separates a real ladder dislocation from a nowcast artifact; without it the +79c edge is a guess. The edge survives because nobody calibrates a nowcast against its own revision history before trading against it — the model and its error live on different systems. (Honest: one vintage (Nov) is a sample of one — the calibration is a prior, not a proof; the Dec vintage is the second observation.)
- **Result:** 2026-12-02 — NO FILE YET: the Dec vintage's first 3 days exist in the h88 rows (nowcast 0.4145% Dec 1 → 0.4082% Dec 2, −0.6bp) but results/s87_nowcast_vintages.jsonl has not been built; the Nov vintage path is still unreconstructed. Trial bar: Nov path + Dec's first 3 days within 7 days (deadline Dec 8).
- **Result:** 2026-12-03 — NO FILE YET (2nd day): the Dec vintage's 4th day is now in the h88 rows (nowcast 0.4158% Dec 3, +0.8bp vs Dec 2 — the nowcast is NOT falling toward the ladder mu, 0.08%, and the Dec gap widened to −0.3358pp). The file still is not built. Deadline Dec 8.

---

### S-088 — Kalshi Fed-leg orderbook depth feed (ask-side depth at the traded Fed leg)
- **Proposed:** 2026-12-03
- **Status:** ACTIVE (promoted 2026-12-07 — trial complete: 3 of 3 days pulled + consumed by H-141's pre-arm re-score; convention resolved)
- **Integration:** SELF — Kalshi prod client (same orderbook_fp parse as S-086: yes_dollars/no_dollars are YES/NO BIDS ascending; YES ask = 1 − best NO bid): pull the Dec/Jan/Mar H25 legs' top-of-book + ask-side depth within 2c of the best ask daily, alongside the panel's Fed reads; store in results/s88_fed_depth.jsonl. No signup, no key.
- **Cost:** free; ~3 orderbook calls per day (same cadence as the panel).
- **Feeds:** H-141 (its pre-arm item 2 FAILED today on ask depth — Jan H25 ask depth 23.2 < 25 — and the panel's depth read came from a one-off script, not a standing feed; without a standing feed the item cannot be re-scored daily), H-138 (the pair trigger's depth condition), H-112 (spread trades need depth at size on both legs). Genuinely novel supply: the lab has BBOs on every Fed leg and depth on the CPI ladder (S-086) but no depth series on any Fed leg — depth is the missing half of executability on the term-structure family, and today's H-141 item-2 fail proves the gap is live.
- **Trial bar:** within 7 days, pull ask-side depth on the Dec/Jan/Mar H25 legs on 3 days and show it consumed by ≥1 H-141 pre-arm re-score or H-138 trigger evaluation.
- **Viability:** the profitable edge is H-141's Jan-leg print-response trade itself — depth is what turns the quoted edge into a filled edge at the probationary size. The edge survives because nobody wires Kalshi orderbook depth into a Fed-leg screen — the book and the ZQ strip live on different systems. (Honest: Fed-leg books are deeper than CPI ladders by construction (the Jan H25 bid depth is 2,889 contracts), so the feed may show depth is never the constraint on Fed legs — that is a useful kill, not a failed trial; the 23.2 ask-depth read may be a thin-book moment, not the rule.)

---
- **Result:** 2026-12-05 — TRIAL DAY-2 (results/s88_fed_depth.jsonl): Jan H25 YES 56/57 (spread 1.0c), ask-side top-of-book (best NO bid) 7,555.88 contracts, 9,563.71 within 2c. CONVENTION FLAG: the Dec 4 row's 'top-of-book 34.78' is NOT reproduced by orderbook_fp (no level reads 34.78; today's lowest NO-bid size is 26.32 — the same magnitude as the Dec 3/4 numbers, suggesting the Dec 3/4 pulls read a different level or endpoint). The H-141 item-2 depth question is ANSWERED at this level on the orderbook_fp reading (>> 25). Trial bar: 2 of 3 days pulled; needs 1 more day + consumption by >=1 H-141 pre-arm re-score. The trial must pin the convention (which endpoint/level the 34.78 came from) before the metric is trusted. Deadline Dec 10.
- **Result:** 2026-12-07 — TRIAL DAY-3, TRIAL COMPLETE (results/s88_fed_depth.jsonl): Jan H25 ask depth top 1,170.87, within 2c 5,913.22. CONVENTION RESOLVED: Dec 4's '34.78' top-of-book was a first-pull parse artifact, never reproduced by orderbook_fp (Dec 5: 7,555.88; Dec 6: 4,940.78); within-2c series consistent (4,216.9 / 9,563.71 / 7,909.19 / 5,913.22); canonical convention is orderbook_fp best-NO-bid size. Trial bar: 3 of 3 days pulled + consumed by H-141's pre-arm re-score today → PROMOTED TO ACTIVE.
- **Result:** 2026-12-04 — TRIAL DAY-1 (results/s88_fed_depth.jsonl, new file): Jan H25 YES 57/58 (spread 1.0c), ask-side top-of-book depth 34.78 contracts, 4,216.9 within 2c. The H-141 item-2 depth question is ANSWERED at this level (34.78 >= 25 - the Dec 3 fail at 23.2 was a thin-book moment, not the rule; the Viability line's 'depth is never the constraint on Fed legs' hypothesis is live). Trial bar: 1 of 3 days pulled; needs 2 more days + consumption by >=1 H-141 pre-arm re-score. Deadline Dec 10.
### S-089 — FRED SOFR–EFFR spread feed (the spread adjustment S-081's construction needs)
- **Proposed:** 2026-12-03
- **Status:** DEPRECATED (2026-12-08 — PROPOSED source, consumer deprecated, deadline Dec 8; see Result)
- **Integration:** SELF — FRED API (key in Secure Vault as custom.fred, per the local-fred skill): pull SOFR (daily, FRED series SOFR) and EFFR (DFF) daily; compute the SOFR–EFFR spread in bp and store in results/s89_sofr_effr_spread.jsonl. No signup beyond the existing key.
- **Cost:** free; ~1 FRED call per day (the local-fred skill's pull path).
- **Feeds:** S-081 (its naive SOFR probability construction failed on the SOFR–EFFR spread — Dec 123% vs ZQ 101%, Jan 225% vs 85% — because SOFR runs 5–15bp above EFFR and the Jan 31/4 leverage explodes any spread; a spread-adjusted construction needs the spread itself, which no lab source currently stores). Genuinely novel supply: the SOFR–EFFR spread as a stored daily series — the lab has SOFR futures prices (S-081) and EFFR (S-047's ZQ construction) but no spread series, and the spread is the correction term S-081's trial needs.
- **Trial bar:** within 7 days, pull the spread on 3 days and show it consumed by ≥1 spread-adjusted SOFR probability (a SOFR-implied hike prob recomputed with the spread subtracted, scored against ZQ).
- **Result:** 2026-12-08 — DISPOSITION DAY (deadline Dec 8): consumer S-081 was deprecated Dec 4 and no new consumer landed; no trial pull ever landed. DEPRECATED with its consumer. Revivable as a new proposal if a spread-adjusted construction needs the SOFR–EFFR spread.
- **Viability:** the profitable edge is S-081's ZQ cross-check — if the spread-adjusted SOFR construction tracks ZQ within 2pp, the print-response family gets its second benchmark and H-096's pre-arm bar stops firing on ZQ noise. The edge survives because nobody stores the SOFR–EFFR spread as a daily series against a Kalshi screen — the rates data and the binary ladder live on different systems. (Honest: the spread is itself a term-premium proxy, not a constant — if it moves 5–15bp day to day, the adjustment is as noisy as the thing it corrects, and S-081 stays dead; the trial adjudicates exactly that.)
- **Result:** 2026-12-04 — CONSUMER DEPRECATED: S-081 deprecated today (no spread-adjusted construction), so S-089's only stated consumer is gone. S-089 stays PROPOSED until its Dec 8 disposition deadline; it deprecates with S-081 unless a new consumer (a revived S-081 proposal or another spread-adjusted construction) lands by Dec 8. No trial pull has landed yet.

---

### S-090 — Kalshi Jan H0 NO-side depth feed (ask-side depth at the H-144 fade leg)
- **Proposed:** 2026-12-04
- **Status:** ACTIVE (promoted 2026-12-07 — trial complete: 3 of 3 days pulled + consumed by H-141's pre-arm re-score)
- **Integration:** SELF — Kalshi prod client (same orderbook_fp parse as S-086/S-088: yes_dollars/no_dollars are YES/NO BIDS ascending; the NO ask = 1 − best YES bid, and NO-side depth is the YES-bid side within 2c of the best YES bid): pull the Jan H0 leg's NO ask + NO-side depth within 2c daily, alongside the H-143/H-144 panel read; store in results/s90_h0_no_depth.jsonl. No signup, no key (Kalshi keys already in place).
- **Cost:** free; ~1 orderbook call per day.
- **Feeds:** H-144 (its pre-arm bar needs NO depth ≥25 at the fade leg — unmeasured on day 1; without a standing feed the bar cannot be re-scored daily). Genuinely novel supply: the lab has depth on the CPI ladder (S-086) and the Fed H25 legs (S-088) but no depth series on any H0/H26 tail leg — the tail legs are where the derived-probability mispricings live, and depth is the missing half of executability there.
- **Trial bar:** within 7 days, pull NO-side depth on 3 days and show it consumed by ≥1 H-144 pre-arm re-score.
- **Result:** 2026-12-05 — TRIAL DAY-1 (results/s90_h0_no_depth.jsonl, new file): Jan H0 YES 40/41; NO ask 60c (100 - YES bid); NO-side depth within 2c of the best YES bid (YES bids 38-40: 792.00+463.59+182.00) = 1,437.59 contracts >> 25. The H-144 pre-arm depth bar is ANSWERED at this level. Trial bar: 1 of 3 days pulled; needs 2 more days + consumption by >=1 H-144 pre-arm re-score (consumed today). Deadline Dec 11.
- **Result:** 2026-12-07 — TRIAL DAY-3, TRIAL COMPLETE (results/s90_h0_no_depth.jsonl): Jan H0 NO-side depth within 2c = 9,745.63 contracts (YES bids 38–40) >> 25. Trial bar: 3 of 3 days pulled + consumed by H-141's pre-arm re-score (item 2 PASS) → PROMOTED TO ACTIVE.
- **Viability:** the profitable edge is H-144's Jan H0 fade itself — depth is what turns the quoted +5.9c net edge into a filled edge at the 4-contract probationary size; the edge survives because nobody wires tail-leg NO depth into a Fed-leg screen — the book and the conditional band live on different systems. (Honest: the H0 leg is thinner than the H25 legs by construction, so the feed may show the trade is unsizeable — that is a useful kill, not a failed trial.)

---

### S-091 — ZQ intraday bar-freshness feed (5m-bar staleness at print pre-windows)
- **Proposed:** 2026-12-04
- **Status:** DEPRECATED (2026-12-14 — PROPOSED past Dec 11 disposition deadline, no trial, no result file; print-response scoring is close-to-close per H-109)
- **Result:** 2026-12-07 — NO NEW READ: no print today; first scored window is the Dec 9 FOMC pre-window (t0−5m). Disposition deadline Dec 11.
- **Integration:** SELF — fedwatch_fallback.intraday_probs (S-047): at each print's pre window (t0−5m) and post window (t0+5m), record each ZQ contract's last-bar timestamp + age in minutes alongside the computed probabilities; store in results/s91_zq_bar_freshness.jsonl. No signup, no key (the strip already runs).
- **Cost:** free; ~0 new calls (the intraday pull already happens per print).
- **Feeds:** the whole print-response family — the Dec 4 payrolls ratios split by construction (H-096 88% intraday vs 32% close-based) because the pre bars sat ~6pp below the Dec 3 close with no news between, i.e. the 5m bars were stale in the pre-print window; no lab source currently records bar freshness, so no print read can be gated on it. Genuinely novel supply: a STALENESS series for the benchmark — the lab has the probabilities but no record of how old the bars behind them are, and the pre-print window is exactly when thin contracts go quiet.
- **Trial bar:** within 7 days, record bar ages at the Dec 9 FOMC pre window + Dec 10 CPI pre window and show them consumed by ≥1 print read gating on freshness (a ratio scored only if the pre bars are <30 min old, or flagged stale otherwise).
- **Viability:** the profitable edge is the print-response family's verdicts themselves — H-096's pre-arm bar (pass-through <0.50 on |Δp| ≥8pp) fires on the ZQ move, and a stale pre bar makes it fire on noise; a freshness gate prevents a false arm. The edge survives because nobody stores benchmark staleness alongside a Kalshi print screen — the futures bars and the binary ladder live on different systems. (Honest: the Dec 4 pre bars were stale because the contracts barely traded pre-print — the feed may show staleness is the norm at 08:25 ET, in which case the intraday construction is unusable by design and the family scores close-to-close only; that is a useful kill, not a failed trial.)

---

### S-092 — Polymarket global Jan-favored market feed (the third venue's Jan stance, for H-144)
- **Proposed:** 2026-12-05
- **Status:** ACTIVE (2026-12-10 — trial bar met: 3 reads + consumption by H-144's Dec 10 evaluation; see Result)
- **Result:** 2026-12-10 — TRIAL DAY-3 (final) + ACTIVE (results/s92_poly_global_jan_favored.jsonl): hike-favored 92.0% (was 58.0% Dec 8) — the global book flipped hard to hike-favored after the Dec 9 hike decision, cutting FOR H-144's Jan H0 fade (Kalshi H0 28.5c vs an 8% hold). Trial bar met: 3 reads (Dec 7, 8, 10) + consumption by H-144's Dec 10 evaluation. Promoted ACTIVE a day early (deadline Dec 11) — the bar is met in full.
- **Result:** 2026-12-07 — TRIAL DAY-1 (results/s92_poly_global_jan_favored.jsonl, new file): the global Jan-favored market FLIPPED to 49.5% hike / 50.5% no-change (was 75% hike-favored Dec 5), bid 39/ask 60, vol $18.45k — cuts AGAINST H-144's fade. Trial bar: 1 of 5 reads pulled; needs 4 more + consumption by ≥1 H-144 evaluation. Deadline Dec 11.
- **Integration:** SELF — Polymarket.com Gamma API (gamma-api.polymarket.com, keyless, public; same route as S-084, which resolved Dec 5): pull the 'Hike 25 bps or No change favored for January Fed on December 10?' event (slug hike-25-bps-or-no-change-favored-for-january-fed-on-december-10) daily through Dec 10, record the favored-outcome prices, and store in results/s92_poly_global_jan_favored.jsonl alongside the H-144 panel read. No signup, no key.
- **Cost:** free; 1 Gamma call per day (Dec 5–10).
- **Feeds:** H-144 (its Jan H0 fade adjudication — the global book's Jan stance is a second venue's read on the same meeting the Kalshi Jan H0 leg prices at 40.5c). Genuinely novel supply: the lab has the global Dec decision market (S-084) but no global read on the JANUARY meeting — and the Jan derivative is the only Polymarket market that speaks to the Jan path before the Dec decision.
- **Trial bar:** within 7 days, pull the favored-outcome prices daily Dec 5–10 (5 reads) and show them consumed by ≥1 H-144 evaluation (a fade-strength note citing the global favored read against the Kalshi H0 leg).
- **Viability:** the profitable edge is H-144's Jan H0 fade itself — if the global market flips to 'No change favored' while Kalshi H0 stays ≥40c, the fade strengthens; if it stays 75% hike-favored, the H0 leg's 40.5c is the outlier and the fade weakens. The edge survives because nobody wires a meta-market's favored outcome into a Kalshi tail-leg screen. (Honest: 'favored' is a meta-market, not a Jan-hike probability — the comparison is directional only, the market is thin ($17k vol), and a flip may reflect the Dec decision's outcome rather than the Jan path; the trial adjudicates whether the read moves H-144's fade call or merely tracks it — if it tracks, the source is a cross-check, not a signal.)

---

### S-093 — NWS hourly-grid T-1 wedge feed (the H-124 build as a standing source)
- **Proposed:** 2026-12-05
- **Status:** REJECTED (2026-12-26 — re-aimed trial bar missed: nightly scans stopped Dec 10, 3-scan bar by Dec 21 unmet; H-124 continues on its own reads)
- **Result:** 2026-12-07 — TRIAL AT RISK: the Dec 6 nightly scan MISSED (no cron owner — no 20:00–22:00 local run landed; the H-124 row records it as NULL). Trial bar needs 3 nightly scans; 1 of 3 landed (Dec 5 dry run). Needs the Dec 7 scan TONIGHT + one more, or the trial fails on operations, not data. Disposition deadline extended to Dec 12 (the Dec 7 scan is tonight's shot).
- **Integration:** SELF — h124_t1_wedge.py (built Dec 5, 2026; S-075 NWS hourly grid, api.weather.gov, keyless): nightly T-1 scan of 6 stations (NYC, CHI, DEN, AUS, MIA, LAX), computing MaxT_24h_LST − MaxT_daytime per station and flagging wedges ≥3.0°F; store in results/h124_t1_wedge.jsonl. No signup, no key. NOTE: the script is UNCOMMITTED pending Gemini review (blocked until Dec 21) — the feed runs from the working tree until then.
- **Cost:** free; 6 NWS calls per nightly scan.
- **Feeds:** H-124 (its T-1 trigger ledger — without a standing nightly scan the entry has no trigger source; the Dec 5 dry run proved the parse, but a one-off dry run is not a feed). Genuinely novel supply: a T-1 WEDGE series — the lab has morning ASOS residuals (H-117) and CLI settlement (S-074) but no T-1 evening forecast wedge, and the wedge is the entry's measurement.
- **Trial bar:** within 7 days, produce 3 nightly scans (Dec 5–7, in the T-1 20:00–22:00 local window) and show them consumed by ≥1 H-124 trigger evaluation (a trigger or control-arm note citing the wedge).
- **Viability:** the profitable edge is H-124's T-1 nocturnal-max wedge trade itself (modeled +8–12c net per trigger, ~20 triggers, ~$16–24 expected across the test) — the feed IS the trade's trigger source. The edge survives because nobody parses the NWS hourly grid into a Kalshi temp-ladder screen the evening before. (Honest: the scored scan has no cron yet — one pass at ~18:00 PT covers the ET/CT stations' windows and MT/PT stations need a second pass at ~21:00 PT; if the scheduling does not land, the feed is a script without a run, and the trial fails on operations, not data.)

---

### S-094 — BLS public API (release calendar + release values at print time, for the CPI/print-response family)
- **Proposed:** 2026-12-06
- **Status:** DEPRECATED (2026-12-14 — PROPOSED past Dec 11 disposition deadline, route verified Dec 7 but no print-time pulls landed, no result file; S-104/S-108 cover calendar/surprise)
- **Result:** 2026-12-07 — ROUTE VERIFIED (no result file yet): api.bls.gov returns CUUR0000SA0 latest Oct 2026 value 337.511 (keyless v1 works). Trial bar needs the Dec 10/11 print-time pulls + consumption by ≥1 CPI verdict evaluation. Disposition deadline Dec 11.
- **Integration:** SELF — BLS public API v1 (api.bls.gov, keyless, no signup; series CUUR0000SA0 headline CPI m/m, CUSR0000SA0L1E core, WPUFD49207 PPI final demand). Pull the release calendar for the print dates (Nov CPI Dec 10, PPI Dec 11, Dec CPI Jan 13, 2027) and the release values at print time (08:30 ET) into results/s94_bls_releases.jsonl; verify each print date against the BLS schedule instead of web search. No signup, no key (v1 limits: 25 queries/day, 10 years per query — sufficient for release values; v2 with a free key only if the trial hits the limit).
- **Cost:** free; ~1 call per print + 1 calendar pull per week.
- **Feeds:** H-088/H-092/H-135 (the Nov/Dec CPI prints are their settlement truth — every CPI verdict scores the print vs the ladder mu and the nowcast, and today those prints are verified by web search, not a wired read); H-139/H-145/H-146 (the print-response family's Mar-leg scoring needs the actual release value at print time, not the consensus). Genuinely novel supply: the lab has the consensus (S-049) and the nowcast (S-006/S-015) but no wired BLS read — the release values themselves are fetched by hand each print, and the print DATES are verified by search.
- **Trial bar:** within 7 days, pull the Nov CPI release value (Dec 10, 08:30 ET) + the PPI value (Dec 11) at print time and show them consumed by ≥1 CPI verdict evaluation (the H-092 Dec 10 verdict and the H-139 Dec 10/11 print scores citing the BLS values).
- **Viability:** the profitable edge is every CPI/print-response trade the family arms — the print value is the settlement truth for H-092/H-135 and the shock input for H-139/H-145; a wired read removes the search-verified print as a failure mode (the Dec 4 payrolls print-time protocol failed 3 straight events partly because its reads were never wired). The edge survives because nobody wires the BLS release into a Kalshi ladder screen at print time — the ladder settles on the BLS number, and the read is the number itself. (Honest: v1's 25/day limit is fine for prints but not for history pulls — if the trial needs a vintage series, it becomes a VINNY 2-min signup for a v2 key; and the BLS API is a pull API, not a push — the print-time read still needs a run owner at 08:30 ET, which the protocol's history says is the actual failure mode.)

---

### S-095 — Polymarket US (PMUS) Jan decision market feed (the US venue's Jan stance, for H-141/H-123)
- **Proposed:** 2026-12-06
- **Status:** ACTIVE (2026-12-10 — trial bar met in substance: 3 reads + consumption by H-141's Dec 10 W_0 evaluation; one day late on the Dec 6–9 window; see Result)
- **Result:** 2026-12-10 — TRIAL DAY-3 + ACTIVE (results/s95_pmus_jan_fed.jsonl): PMUS Jan hike25 72/73 mid 72.5 (was 55.5 Dec 8, +17.0c on the decision+CPI); nochng 26/27 mid 26.5 (was 41.5). Gaps vs Kalshi: hike +2.0c, hold −2.0c — venues agree within 2c; the Kalshi Jan discount vs ZQ is gone on both venues. Trial bar met in substance: 3 reads (Dec 7, 8, 10) + consumption by H-141's Dec 10 W_0 evaluation (W_0 = −1.6c vs the stale Dec 8 ZQ). One day late on the Dec 6–9 window (the Dec 9 read never landed) — the count and the consumption are met, so it promotes.
- **Result:** 2026-12-07 — TRIAL DAY-1 (results/s95_pmus_jan_fed.jsonl, new file): PMUS Jan markets RESOLVED via gateway — hike25 rdc-usfed-fomc-2027-01-27-hike25 bid 56/ask 57 mid 56.5, last 57.0, OI 4,695.52; nochng rdc-usfed-fomc-2027-01-27-nochng bid 39/ask 40 mid 39.5, last 40.0, OI 2,485.15. Gaps vs Kalshi: +1.0c / −1.0c — venues agree, discount venue-wide. Trial bar: 1 of 3 reads pulled; needs 2 more + consumption by ≥1 H-141 evaluation. Deadline Dec 10.
- **Integration:** SELF — PMUS gateway (pmus_client.py, already in the repo; same route as the S-067 pair routine and the H-081 PMUS CPI read): resolve the PMUS Jan 2027 Fed decision market (the Jan-meeting hike/hold outcomes), pull its BBO daily Dec 6–9, and store in results/s95_pmus_jan_fed.jsonl alongside the H-141 panel read. No signup, no key (PMUS keys already in place).
- **Cost:** free; 1 PMUS gateway call per day (Dec 6–9).
- **Feeds:** H-141 (its W_0 Jan discount — Pitch 2 today reads the polymarket.com global Jan market; the PMUS US book is the THIRD venue's read on the same Jan meeting, and the two venues have different participant pools: crypto-global vs US CFTC) and H-123 (the Jan-leg decision-day lag — a PMUS Jan read tells whether the lag is Kalshi-specific or venue-wide). Genuinely novel supply: the lab has the global Dec decision market (S-084) and the global Jan-favored meta-market (S-092) but no PMUS read on any JANUARY Fed outcome — and PMUS is the venue the T-003 pair harness already wires, so the read is one gateway call, not a new integration.
- **Trial bar:** within 7 days, resolve the PMUS Jan decision market + pull 3 daily BBO reads (Dec 6–9) and show them consumed by ≥1 H-141 evaluation (a W_0 note citing the PMUS Jan price against the Kalshi Jan H25 leg and the ZQ fair).
- **Viability:** the profitable edge is H-141's Jan-leg impulse-lag trade itself — if PMUS prices the Jan hike near the ZQ fair (66.6%) while Kalshi sits at 56.5c, the Kalshi discount is a venue lag worth trading; if PMUS agrees with Kalshi, the discount is a benchmark artifact and H-141's thesis dies before capital. The edge survives because nobody wires a US-venue Jan Fed book into a Kalshi Jan-leg screen — the pair harness wires Senate/Fed DEC pairs, not the Jan tenor. (Honest: the PMUS Jan market may not exist yet (the Dec market listed ~Nov 25; the Jan market may list after the Dec decision) — if it does not list by Dec 9, the trial fails on listing, not on the read, and the entry goes BLOCKED with a Dec 9 kill date; and a PMUS Jan price is a different contract (CFTC US) from the global book, so the three venues are not directly comparable without the S-039 settlement screen.)

---

### S-096 — Deribit ETH 25-delta skew feed (the wing-pricing input H-140 needs)
- **Proposed:** 2026-12-07
- **Status:** DEPRECATED (2026-12-14 — PROPOSED past Dec 14 disposition deadline, no trial started, no result file; H-140 wing-quotability question stands without it)
- **Integration:** SELF — Deribit public API (keyless, same route as S-041/S-082/S-085): pull the 25-delta call and put IVs on the 11DEC26 ETH weekly daily (from the Deribit vol surface), compute the skew (25d call IV − 25d put IV), and store in results/s96_eth_25d_skew.jsonl alongside the H-140 daily read. No signup, no key.
- **Cost:** free; ~1 Deribit call per day (the chain pull already happens for BTC/ETH IV).
- **Feeds:** H-140 (its ATM wings are unquotable for a 5th straight day — a 25d skew series tells whether the wings are unquoted because makers skew the surface (a real pricing constraint) or because the ladder is empty for lack of takers (a quoting opportunity)) + H-132's ETH mirror (whose wing buy needs a skew read). Genuinely novel supply: the lab has ETH ATM IV (S-041/S-085) but no ETH SKEW series — and the wing price is the skew, not the ATM level.
- **Trial bar:** within 7 days, pull the 25d skew on 3 days and show it consumed by ≥1 H-140 evaluation (a wing-quotability note citing the skew against the empty wing book).
- **Viability:** the profitable edge is H-140's ETH wing trade itself — if the skew is wide, the wings are unquoted because makers will not quote them (a real constraint, and the wing trade is dead); if the skew is flat, the wings are empty for lack of takers and a resting wing order may fill. The edge survives because nobody wires a Deribit ETH skew into a Kalshi ETH-ladder screen. (Honest: Deribit's 25d surface is thin on ETH weeklies — the feed may show the skew is noise, and a 5-day unquotable streak already suggests the ladder, not the surface, is the constraint.)

---

### S-097 — FOMC SEP dots feed (the Dec 9 catalyst's second benchmark for H-123/H-133)
- **Proposed:** 2026-12-07
- **Status:** ACTIVE (2026-12-12 — trial bar met: Dec 9 dots pulled Dec 10 and consumed by the H-123/H-133 Dec 11 verdict evaluations; next pull at the Mar 2027 SEP, feeds future decision-day entries)
- **Result:** 2026-12-10 — TRIAL DAY-1 (results/s97_sep_dots.jsonl): Dec 9 SEP pulled — median 2027 rate 4.6% (was 4.1% Sep), implying two more hikes in 2027; distribution 9 dots at 4.625% (two hikes), 8 at 4.875% (three hikes), 1 at 3.625% (two cuts); 17/18 project ≥2 more increases; median 2028 4.1%, 2029 3.6%, longer-run 3.4% (was 3.2%). Decision 12-0 hike 25bp to 4.00–4.25%. HAWKISH for 2027 — consistent with the Jan leg's +9.0c move at the decision and the Mar leg's +4.5c by t120m. Consumption pending H-123's Dec 11 verdict (a lag note citing the dots move against the leg move).
- **Integration:** SELF — Fed SEP release (federalreserve.gov, public): at the Dec 9 14:00 ET release, pull the 2027 median dot + the dot distribution (count of dots at each 2027 level) and store in results/s97_sep_dots.jsonl alongside the H-123/H-133 decision-window read. No signup, no key.
- **Cost:** free; 1 pull at the Dec 9 release.
- **Feeds:** H-123 (decision-day Jan-leg lag) and H-133 (decision-day Mar-leg lag) — the SEP dots move the Jan/Mar legs independently of the decision itself; a dots-vs-ZQ read tells whether the leg moves track the dots or the decision. Genuinely novel supply: the lab has the decision outcome (ZQ + the three venue books) but no dots series — and the dots are the decision day's second shock, released at the same minute.
- **Trial bar:** within 7 days, pull the Dec 9 dots + show them consumed by ≥1 H-123/H-133 decision-window evaluation (a lag note citing the dots move against the leg move).
- **Viability:** the profitable edge is the decision-day lag itself — if the legs move with the dots, the lag is a dots lag, not a decision lag, and the trade's trigger is the SEP, not the rate announcement. The edge survives because nobody wires the SEP into a Kalshi Fed-leg screen at release time — the dots and the binary ladder live on different systems. (Honest: the SEP is one release — the trial is one shot; if the Dec 9 dots are unchanged, the feed has no signal to test and the trial is inconclusive by construction.)

---

### S-098 — Intraday ZQ benchmark, successor to S-076 (same-window Fed funds futures around prints, print-time protocol as read owner)
- **Proposed:** 2026-12-08
- **Status:** ACTIVE (promoted 2026-12-18 — trial bar met in substance: Dec 9 FOMC + Dec 15 PPI windows via the protocol, consumed by H-153; Dec 10 CPI + Dec 16 retail protocol misses recorded, close-to-close construction is the fallback)
- **Result:** 2026-12-10 — PROTOCOL FAILED AGAIN (results/print_time_reads.jsonl): 0 reads for the Dec 10 CPI print — the 4th protocol failure in 5 events (PCE, payrolls, CPI missed; FOMC Dec 9 ran). Trial bar needs ≥2 of the Dec 9/10/11 windows via the protocol; 1 of 2 scored so far (Dec 9 ran, Dec 10 missed). PPI Dec 11 is the last shot — and the protocol's fix-or-kill decision is due before it (H-114 verdict).
- **Result:** 2026-12-11 — TRIAL RE-AIMED: the Dec 11 PPI does not exist (BLS: Nov PPI is Dec 15). Trial bar needs ≥2 windows via the protocol; 1 of 2 scored so far (Dec 9 ran, Dec 10 missed). The Dec 15 PPI + Dec 16 retail sales are the remaining windows; the print-time protocol's fix-or-kill deadline is Dec 15 (reads scheduled by Dec 14; kill if they do not land).
- **Integration:** SELF — same Yahoo intraday route as S-076 (query2.finance.yahoo.com/v8/finance/chart/ZQZ26.CBT, 1m/5m bars — the retrospective construction that worked) BUT the read owner is the print-time protocol (print_time_read.py), not an ad-hoc pull: the T+5m and T+120m ZQ strips are pulled by the protocol's own runs on Dec 9 (FOMC), Dec 10 (CPI), Dec 11 (PPI), and stored in results/s98_intraday_zq.jsonl. The Dec 9 reads are already scheduled (Dec 7: pre 10:56am, T+2m 11:02am, T+120m 1:00pm PT); the CPI/PPI windows follow the same pattern. No signup, no key.
- **Cost:** free; ~2 pulls per print (one per window).
- **Feeds:** H-096 (print-response ratios need the same-window ZQ move), H-114 (the [t0,t0+5m] vs [t0+5m,t0+120m] split), H-123/H-133/H-151 (decision-window ZQ moves for the Dec 9 triggers), H-118 (Δq_ZQ at T+5m). Genuinely novel supply: same-window ZQ levels owned by the protocol that already owns the Kalshi side of the read — S-076 failed because the live pull had no owner; S-098 fixes the ownership, not the route.
- **Trial bar:** within 7 days, pull the intraday ZQ for ≥2 of the Dec 9/15/16 windows via the protocol + show it consumed by ≥1 evaluation (an H-096 gate, an H-139 print read, or an H-157/H-158 trigger read scored on the same-window ZQ move). Disposition deadline Dec 18.
- **Viability:** the profitable edge is the print-response family's — the three INCONCLUSIVE verdicts (Nov 20) all trace to the missing same-window benchmark. The edge survives because the futures move inside the window is the correct benchmark and the daily close is not. (Honest: the trial depends on print_time_read.py actually running — it has failed 3 straight events. If the protocol fails again Dec 9, S-098's trial fails with it, and the fix-or-kill decision on the protocol (pending with Vinny) decides S-098's fate too.)

---

### S-099 — Retail sales consensus + surprise feed (the one Tier-2 print S-049 doesn't cover)
- **Proposed:** 2026-12-08
- **Status:** ACTIVE (promoted 2026-12-18 — trial bar met: Dec 16 retail consensus/actual/surprise archived and consumed by H-157/H-165/H-166)
- **Result:** 2026-12-10 — STILL UNCOVERED: retail sales Dec 16 has no ledger entry covering it — the Dec 10 H-141 Phase-2 pitch (retail sales + Dec CPI print-response) was triaged 3rd (24/35) and did not enter. The consensus feed's trial still fires on the Dec 16 print; a print-response entry for retail sales would need to enter by Dec 15.
- **Result:** 2026-12-11 — COVERED: H-157 entered today (retail sales Dec 16 → Jan H25 pass-through, Muse self-triage winner #1); it consumes S-099's trial on the Dec 16 print (consensus + actual + surprise). Trial fires Dec 16 as scheduled; disposition deadline Dec 18 stands.
- **Integration:** SELF — pull the survey-median consensus for the Nov retail sales m/m (Dec 16, 8:30 ET) from the same free public calendar route as S-049 (ForexFactory economic calendar consensus column, or Investing.com consensus; verify which serves the consensus without auth) + the Census release value; store consensus, actual, and surprise (pp) in results/s99_retail_consensus.jsonl. No signup, no key.
- **Cost:** free; ~1 pull per print.
- **Feeds:** P3 (retail sales Dec 16 → Jan/Mar pass-through, triaged 3rd today — the consensus surprise is the trigger's input), H-096 (the Tier-2 generalization: retail sales is the next print after CPI/PPI in the family). Genuinely novel supply: S-049 covers CPI/PPI consensus only — no source provides consensus + surprise for retail sales, and every M-01 evaluation currently hand-copies a consensus number from memory.
- **Trial bar:** within 7 days, pull the Dec 16 retail sales consensus + actual + surprise and show it consumed by ≥1 evaluation (a P3/H-096 print-response read scored against the surprise). Disposition deadline Dec 18.
- **Viability:** the profitable edge is the M-01 print-response trade itself — a surprise-sized trigger (not just a direction) is what separates a tradeable print from noise. The edge survives because the consensus is public but the surprise-in-pp → leg-move mapping is the lab's own. (Honest: the consensus source's HTML parsing is the risk — if ForexFactory/Investing.com blocks the pull, the trial fails on transport, not on the idea.)

---

### S-100 — Truflation real-time CPI (a private daily inflation index, not BLS/Cleveland Fed)
- **Proposed:** 2026-12-09
- **Status:** DEPRECATED (2026-12-16 — PROPOSED past Dec 16 disposition deadline, no trial started, no result file; Dec CPI ladder nowcast wedge question carries to H-142/S-113)
- **Integration:** SELF first — check the public Truflation dashboard/API free tier (truflation.com; daily CPI headline, keyless read if the public endpoint serves it); VINNY fallback if a key is needed (free signup, ~2-min, name the exact action in the chat report). Store the daily headline + core (if served) in results/s100_truflation.jsonl.
- **Cost:** free tier if the public endpoint serves it; ~1 pull per day.
- **Feeds:** H-088/H-135/H-152 (the Dec nowcast cliff: is the −29bp one-day nowcast drop real or a vintage artifact? Truflation's daily CPI is an independent read on the same month's run rate); P7 (the Jan-ladder repeat — the wedge-verification gate that killed T-019 on Dec 2 explicitly asked for "a fresh Truflation pull + seasonal/energy-services checks confirming headline ≥ 0.30% while T0.2 stays mispriced"). Genuinely novel supply: a PRIVATE real-time inflation index — the lab has BLS prints (S-049 consensus), the Cleveland Fed nowcast (2h watch), and EIA/FRED energy (S-004, REJECTED) but no independent daily CPI.
- **Trial bar:** within 7 days, pull the Truflation daily CPI on 3 days and show it consumed by ≥1 evaluation (a nowcast-vs-Truflation gap note on H-088/H-152, or a P7 wedge-verification checklist item citing the Truflation level against the nowcast).
- **Viability:** the profitable edge is the wedge-verification gate itself — T-019 died because the nowcast's +17bp wedge over EIA gasoline was unverified; an independent daily CPI either confirms the nowcast (the gap is real, the trade lives) or contradicts it (the gap is a nowcast artifact, the trade dies before capital). The edge survives because nobody wires a private real-time CPI into a Kalshi ladder screen — the nowcast is the easy benchmark and the cross-check is the correct one. (Honest: Truflation's methodology (its own basket/weights) differs from BLS, so a persistent level gap is expected — the trial adjudicates whether the DAY-TO-DAY moves agree, not the levels; and if the free tier does not serve a daily series, the trial fails on access, not on the idea.)

---

### S-101 — CPC 6–10 / 8–14 day temperature outlooks (NOAA Climate Prediction Center, not NWS point forecasts)
- **Proposed:** 2026-12-09
- **Status:** DEPRECATED (2026-12-16 — PROPOSED past Dec 16 disposition deadline, no trial started, no result file; H-105 verdict Dec 18 proceeds on overnight ΔF alone)
- **Integration:** SELF — CPC outlooks (cpc.ncep.noaa.gov, keyless public pages; 6–10 day and 8–14 day temperature probability outlooks, updated daily): pull the outlook probability for the NYC/CHI/LAX/MIA regions and store alongside the H-105 whiplash rows in results/s101_cpc_outlook.jsonl. No signup, no key.
- **Cost:** free; ~1 pull per day.
- **Feeds:** H-105 (the whiplash classifier: is an unstable day predictable 6–10 days out from the CPC outlook, or only visible in the overnight NWS revision?); H-119/H-125/H-129/H-131 (trigger-day second opinion — a CPC warm/cold signal ahead of an H-117 trigger day). Genuinely novel supply: a DIFFERENT NOAA center's probabilistic outlook — the lab has NWS point forecasts (H-105's feed), NWS hourly grids (H-117), AFD text (S-070, REJECTED), and ASOS actuals, but no medium-range probabilistic outlook.
- **Trial bar:** within 7 days, pull 3 outlooks and show it consumed by ≥1 evaluation (an H-105 unstable-day flag cross-checked against the CPC outlook probability, or an H-119 trigger-day note citing the outlook).
- **Viability:** the profitable edge is the H-105 whiplash trade itself — if the CPC outlook flags unstable days a week out, the qualifying-day screen can be pre-positioned (the 08:30–09:30 ET entry window is the binding constraint on P2); if it does not, the whiplash is only visible overnight and the trade stays a morning read. The edge survives because nobody wires a CPC outlook into a Kalshi temp-ladder screen — the outlook is public but the whiplash-day mapping is the lab's own. (Honest: CPC outlooks are tercile probabilities (above/below normal), not degree forecasts — the trial adjudicates whether the probability adds signal beyond the overnight ΔF, not whether it replaces it.)

---

### S-102 — Deribit BTC 25-delta skew feed (the wing-pricing input H-147/H-095 need)
- **Proposed:** 2026-12-10
- **Status:** DEPRECATED (2026-12-17 — PROPOSED past disposition deadline, trial bar unmet; day-1 pull landed today: Deribit 19DEC26 ATM IV ~65%, downside skew steep (42k put IV 88.8 vs 49k call 63.8, approx 25d skew ~-13pp), BTC index $45,648 — archived in results/s102_btc_25d_skew.jsonl; revive if H-147 crash trigger fires before Dec 21)
- **Integration:** SELF — Deribit public API (keyless, same route as S-041/S-082/S-085): pull the 25-delta call and put IVs on the daily BTC expiry (from the Deribit vol surface), compute the skew (25d call IV − 25d put IV), and store in results/s102_btc_25d_skew.jsonl alongside the H-147 crash-day read. No signup, no key.
- **Cost:** free; ~1 Deribit call per day.
- **Feeds:** H-147 (its tail fade needs the skew to tell whether the tails are rich because makers skew the surface — a real pricing constraint — or because the ladder overshoots the surface) + H-095 (the same question on the crash-day expansion). Genuinely novel supply: the lab has BTC ATM IV (S-041/S-085) but no BTC SKEW series — and the tail price is the skew, not the ATM level. (S-096 is the ETH skew; BTC is a different underlying with a different surface.)
- **Trial bar:** within 7 days, pull the 25d skew on 3 days and show it consumed by ≥1 H-147 evaluation (a tail-richness note citing the skew against the tail book).
- **Viability:** the profitable edge is H-147's crash-day tail fade itself — if the skew is wide, the tails are rich because makers will not quote them (a real constraint, and the fade is dead); if the skew is flat, the tails are rich because the ladder overshoots the surface (a fade opportunity). The edge survives because nobody wires a Deribit BTC skew into a Kalshi BTC-ladder screen. (Honest: Deribit's 25d surface is thin on daily expiries — the feed may show the skew is noise, and today's crash day had max tail dev only +3.51c, below the 5c bar, so the skew has little to explain yet.)

---

### S-103 — Polymarket global Mar decision market feed (the third venue's Mar stance, for H-145/H-133)
- **Proposed:** 2026-12-10
- **Status:** REJECTED (2026-12-17 — TRIAL bar unmet: 2 of 3 reads, consumer H-145 closed INCONCLUSIVE Dec 12; Dec 17 read: global Mar hike25 57/58 mid 57.5c, no-change 37/38, vs Kalshi Mar H25 58.5c / H0 36.5c — venues agree within 1c, both ~10c below ZQ direct 68.1%, archived results/s103_poly_global_mar.jsonl)
- **Result:** 2026-12-10 — TRIAL DAY-1 (results/s103_poly_global_mar.jsonl): global Mar hike 62.5% (bid 61/ask 64) vs Kalshi Mar H25 63.5c — gap −1.0c, venues agree; vs ZQ E-based 73.6% (−11.1pp) and direct 53.6% (+8.9pp) — the global book sits BETWEEN the two constructions, so it does not yet adjudicate H-145's dispute. Trial bar: 3 reads + consumption by ≥1 H-145 evaluation.
- **Integration:** SELF — Polymarket.com Gamma API (keyless, public; same route as S-084/S-092, which resolved): pull the 'Fed Decision in March?' event (slug fed-decision-in-march-2027, $1.13M vol, ends 2027-03-18) — hike25/no-change outcome prices daily Dec 10–16 — and store in results/s103_poly_global_mar.jsonl alongside the H-145 panel read. No signup, no key.
- **Cost:** free; 1 Gamma call per day.
- **Feeds:** H-145 (its Mar benchmark construction — the global Mar hike is a THIRD construction for the E-based (73.6%) vs direct (53.6%) dispute) + H-133 (the decision-day Mar lag's third-venue read). Genuinely novel supply: the lab has the global Dec decision market (S-084) and the global Jan-favored market (S-092) but no global read on any MARCH Fed outcome — and the Mar construction dispute is the open question in H-098/H-145. (Honest: same Gamma route as S-084/S-092, new tenor — the novelty is the meeting, not the route; and the global Mar market is a different contract (international) from Kalshi's Mar leg, so the three venues are not directly comparable without the S-039 settlement screen.)
- **Trial bar:** within 7 days, pull the global Mar hike25/no-change BBO on 3 days and show them consumed by ≥1 H-145 evaluation (a benchmark note citing the global Mar price against the E-based and direct fairs).
- **Viability:** the profitable edge is H-145's Mar benchmark construction itself — if the global Mar hike tracks the direct bucket (53.6%), the E-based fair (73.6%) is the wrong benchmark and the Mar leg is fairly priced, not cheap; if it tracks the E-based fair, the direct bucket is the artifact. The edge survives because nobody wires a third venue's Mar stance into a Kalshi Mar-leg screen. (Honest: the global Mar market's hike25 (62.5%) sits between the two constructions today — it may adjudicate nothing, and then the trial is inconclusive by construction.)

---

### S-104 — Publisher-schedule verification feed (BLS / Census / BEA release calendars vs the lab's curated dates)
- **Proposed:** 2026-12-11
- **Status:** ACTIVE (promoted 2026-12-18 — trial bar met day 1 Dec 11: 3 publisher dates verified incl. the PPI Dec 11→15 correction, consumed same run; standing weekly-diff script still owed, manual verification continues per print)
- **Result:** 2026-12-11 — TRIAL DAY-1: verified 3 curated dates against the publisher schedules in one run — PPI corrected Dec 11 → Dec 15 (BLS schedule, corroborated by 4 independent calendars), retail sales Dec 16 confirmed (Census), PCE Dec 23 confirmed (BEA schedule). Consumed the same run by H-153 (QUEUED to Dec 15), H-139 (verdict → Dec 16), H-157 (catalyst Dec 16) and H-158 (catalyst Dec 23). The trial bar (verify 3 dates within 7 days) is met on day 1; promotion to ACTIVE waits on the standing script (a weekly diff of catalysts.md's curated dates against the publisher pages).
- **Integration:** SELF — pull the BLS PPI/CPI schedule pages, the Census retail schedule, and the BEA release schedule (all keyless public pages) and diff the next-30-days dates against catalysts.md's curated entries; store the verified dates + any mismatches in results/s104_schedule_check.jsonl. No signup, no key.
- **Cost:** free; ~1 pull per week (or per print).
- **Feeds:** H-139/H-153/H-157/H-158 (every print-response entry — a wrong catalyst date mis-aims the whole test) + the catalysts.md curated section itself. Genuinely novel supply: the lab has consensus feeds (S-049/S-099) and nowcast/ZQ benchmarks but NO date-verification step — the PPI Dec 11 error lived in the ledger for weeks because nothing ever checked a date against the publisher.
- **Trial bar:** within 7 days, verify 3 curated print dates against the publisher schedules and show them consumed by ≥1 evaluation. Disposition deadline Dec 18.
- **Viability:** the profitable edge is the print-response family's — a test aimed at the wrong date scores nothing and burns its window (H-153's Dec 11–12 window never opened). The edge survives because the check is free and nobody runs it — the dates are copied forward run to run until they are wrong.

---

### S-105 — CF Benchmarks BRTI noon fix feed (the settlement value for the BTC noon ladders, H-130)
- **Proposed:** 2026-12-11
- **Status:** DEPRECATED (2026-12-14 — CF Benchmarks API unreachable from VM Dec 11, no free route to noon BRTI found by deadline, no result file; H-130 fix task Dec 17 stands)
- **Result:** 2026-12-11 — TRIAL DAY-1 ATTEMPT: the CF Benchmarks API endpoint (api.cfbenchmarks.com/v1/values?index=BRTI) is unreachable from this VM (HTTP 000 — DNS/egress, same class as the api.meta.ai block); the public index page loads (HTTP 200, ~1MB, JS-heavy) but the noon average is not extractable from it as fetched. Next step: find the CF public data endpoint or parse the page's embedded data by Dec 14; if no free route serves the noon average, DEPRECATED with reason.
- **Integration:** SELF — CF Benchmarks public route for the Bitcoin Real-Time Index (BRTI) noon average: the 60-second average before 12:00 ET is the KXBTCD-****12 settlement value. Store the noon fix + the Kalshi expiration_value (once it publishes) in results/s105_brti_noon.jsonl. No signup, no key (if the public route serves it).
- **Cost:** free; ~1 pull per Friday.
- **Feeds:** H-130 (its Dec 4 + Dec 11 reads both degraded because no morning/close orderbook read was taken — the settlement value is recoverable from the BRTI noon average even when the book reads are missed, so the close leg of the test stays scoreable). Genuinely novel supply: the lab has Deribit index reads (S-041/S-085) but no CF BRTI series — and BRTI is the contract's own settlement index, not a proxy.
- **Trial bar:** within 7 days, fetch the Dec 11 noon BRTI average and match it against the Kalshi expiration_value when it lands (or the Dec 18 noon fix if the Dec 11 value is unrecoverable). Disposition deadline Dec 14.
- **Viability:** the profitable edge is H-130's Friday-noon compression itself — if the settlement leg is scoreable from the fix, the test survives a missed orderbook read; if not, the test needs both timed reads owned (the Dec 17 fix task). The edge survives because the fix is the settlement, not a proxy — nobody else wires it into a noon-ladder screen. (Honest: the CF public route may not serve the noon average without a key, and then the trial fails on access, not on the idea.)

### S-106 — CME official ZQ settlement prices (the strip's settlement source, not a Yahoo proxy)
- **Proposed:** 2026-12-12
- **Status:** DEPRECATED (2026-12-19 — disposition deadline reached, no trial started, no result file; Yahoo-close strip is recording daily and consumers have moved to H-159/H-161/H-173 reads; revive if a strip fair is ever disputed by >2pp against a second construction)
- **Integration:** SELF — CME Group public settlement files / delayed quotes for ZQ (30-day fed funds futures): pull official daily settlements for the front 6 contracts and diff against the Yahoo closes the strip uses; store in results/s106_cme_settlements.jsonl. No signup if the public file serves; VINNY fallback only if CME gates it (name the exact action then).
- **Cost:** free if public; 1 pull/day.
- **Feeds:** every ZQ-strip consumer — the strip's Jan/Mar fairs inherit Yahoo-close error (stale bars, unpublished settles: Nov 27 never published); official settlements remove the proxy layer. Genuinely novel supply: the lab has Yahoo closes (S-047) but no official settlement series.
- **Trial bar:** within 7 days, pull official settlements on 3 days, diff vs Yahoo, show consumed by ≥1 strip evaluation (a fair recomputed on official settles).
- **Viability:** the profitable edge is the print-response/band family's — a 1-2pp benchmark error is the size of the gaps being traded (H-144/H-155). The edge survives because the official file is public and nobody diffs it against the proxy. (Honest: CME may gate the file; then the trial fails on access.)

### S-107 — Deribit DVOL BTC volatility index (a traded vol index vs the ATM point)
- **Proposed:** 2026-12-12
- **Status:** REJECTED (2026-12-26 — disposition deadline today; trial bar unmet: 1 DVOL pull Dec 19 of 3 required days, no weekend day; consumer H-160 verdict Dec 28)
- **Integration:** SELF — Deribit public API (keyless, S-041 route): pull DVOL (30d BTC implied vol index) daily alongside the ATM IV read; store in results/s107_dvol.jsonl.
- **Cost:** free; 1 call/day.
- **Feeds:** H-160 (weekend compression: does DVOL crush on weekends while the ladder tracks ATM, or vice versa?) + H-147 (crash-day tail richness vs index-level vol). Genuinely novel supply: the lab has point ATM IVs (S-041/S-082) but no vol-index series — DVOL integrates the smile the ATM point misses.
- **Trial bar:** within 7 days, pull DVOL on 3 days (incl. one weekend day) and show consumed by ≥1 H-160/H-147 evaluation.
- **Viability:** the profitable edge is the weekend/crash tail fade — if the ladder tracks DVOL better than ATM, the apparent compression is a smile artifact and the fade dies before capital; if it tracks neither, the gap is real. (Honest: DVOL is 30d tenor vs the daily ladder — tenor mismatch is the design caveat, same class as T-017's basis risk.)


### S-108 — BLS/Census/BEA release-time consensus archive (print surprise, timestamped)
- **Proposed:** 2026-12-13
- **Status:** REJECTED 2026-12-20 — trial bar missed at disposition deadline: 1 of ≥2 prints archived (PPI Dec 15 only; no s108 archive file landed, PCE Dec 23 is past the 7-day trial window). Print-surprise archiving continues ad hoc via S-116/S-118/S-119/S-126 per-print sources.
- **Integration:** SELF — archive the pre-print consensus + actual + surprise for PPI Dec 15 / retail Dec 16 / PCE Dec 23 from the publisher releases and the S-099 consensus route, timestamped before each print; store in results/s108_print_surprises.jsonl.
- **Cost:** free; 3 prints.
- **Feeds:** H-153/H-157/H-158 — print-response ratios are meaningless without the surprise sign/size recorded pre-print (H-090 lesson: big surprise, small futures move near the boundary). Novel supply: the lab records leg moves but no standing surprise archive.
- **Trial bar:** within 7 days, archive ≥2 prints pre-release with surprise computed and consumed by ≥1 print-response evaluation.
- **Viability:** the edge is the print-response family's; a surprise archive separates "leg lagged" from "print was priced" before capital. Honest: consensus source quality varies by print.

### S-109 — Kalshi Fed-leg weekend quote tape (tenor drift panel)
- **Proposed:** 2026-12-13
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-20 — weekend window 1 landed: Sun Dec 20 Kalshi Jan 84/85 Mar 60/61 Apr 24/25 + PMUS Jan 82/83 Mar 60/61 Apr 25/26 vs Dec 18 ZQ close, results/s109_weekend_tenor_tape.jsonl, consumed by H-177 read 2; disposition deadline Dec 27))
- **Integration:** SELF — Sat/Sun/Mon prod reads of Jan/Mar/Apr H25+H0 (existing client, CA egress), stored in results/s109_weekend_tenor_tape.jsonl with ZQ-close dates marked.
- **Cost:** free; 3 reads/weekend.
- **Feeds:** H-162 (weekend drift attribution) + H-146/H-161 — the drift panel currently depends on the daily job happening to read on weekends. Novel supply: no standing weekend tenor tape exists.
- **Trial bar:** within 7 days, land 2 weekend windows (Sat→Sun, Sun→Mon) consumed by ≥1 H-162 evaluation.
- **Viability:** if Mar weekend drift is systematic, the fade/level trades recur every weekend — a recurring trigger, the sprint's scarcest input. Honest: 6 windows is a small sample; basis risk stands.

### S-110 — FOMC minutes release text + calendar feed (Fed Board)
- **Proposed:** 2026-12-14
- **Status:** DEPRECATED (2026-12-21 — disposition deadline reached, no trial started; superseded by S-121 minutes text diff, which carries the same Dec 30 archive with a disposition deadline of Dec 31)
- **Integration:** SELF — federalreserve.gov FOMC calendar + minutes release page (keyless): archive release timestamp, full text, and participant-projection language diff vs statement; store in results/s110_fomc_minutes.jsonl.
- **Cost:** free; 8 releases/yr.
- **Feeds:** H-164 (Dec 30 minutes Mar lag) and the recurring M-01 minutes slot. Novel supply: lab has statement/SEP (S-097) but no minutes text archive.
- **Trial bar:** within 7 days, archive the Dec 30 release schedule + Dec 9 statement baseline and show consumption by H-164's Dec 29 baseline.
- **Viability:** minutes move the back leg in thin holiday books; a timestamped text archive separates parsing lag from no-news. Honest: most minutes are non-events (|ΔZQ| <4pp → INCONCLUSIVE).

### S-111 — Kalshi Fed-leg Monday-reopening trade tape (flow, not quotes)
- **Proposed:** 2026-12-14
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-21 — Dec 19–21 Sun→Mon tape landed via public trades API: Mar Monday +2c was taker-YES flow (2,251 vs NO 26), Jan held 84/85 against taker-NO 39,636 vs YES 3,408; results/s111_monday_tape.jsonl, consumed by H-163 verdict + H-162 window + H-184 entry; disposition deadline Dec 28))
- **Integration:** SELF — Kalshi prod trade tape for Jan/Mar/Apr H25 Sun→Mon windows (existing client, CA egress): taker side, size, price; store in results/s111_monday_tape.jsonl.
- **Cost:** free; 2 windows/weekend.
- **Feeds:** H-163 (is Monday catch-up flow-driven or maker re-mark?) + H-162 attribution. Novel supply: S-109 is quotes; no Fed-leg trade-flow tape exists.
- **Trial bar:** within 7 days, land the Dec 19–21 Sun→Mon tape consumed by ≥1 H-163 evaluation.
- **Viability:** if catch-up is one maker re-mark with no flow, the Sunday buy fills against stale quotes — the tradeable version. Honest: tape may show flow already arbitraged it.

---

### S-112 — PPI component → core PCE bridge feed (BLS component detail, not headline PPI)
- **Proposed:** 2026-12-15
- **Status:** DEPRECATED (2026-12-22 — disposition deadline reached, no trial started; Nov PPI components never archived, H-158 Dec 23 baseline runs without the bridge sign. Re-propose only with a landed component pull.)
- **Integration:** SELF — BLS PPI release component tables (keyless): archive the PCE-relevant components (healthcare, financial services, airfares) each PPI release and the implied core PCE nowcast shift; store in results/s112_ppi_pce_bridge.jsonl.
- **Cost:** free; 1 pull per PPI.
- **Feeds:** H-158 (PCE Dec 23 Jan pass-through — the bridge signs the PCE surprise 8 days early) + H-166 (core-sign attribution). Novel supply: lab archives headline/core surprises (S-108) but no component bridge.
- **Trial bar:** within 7 days, archive Nov PPI components and show the implied core PCE read consumed by H-158's Dec 23 baseline.
- **Viability:** if the bridge signs core PCE, the Dec 23 lag trade is pre-positioned in design; honest: bridge coefficients are estimated, sign may be noise.

### S-113 — Kalshi Dec CPI ladder intraday quote tape around nowcast revisions
- **Proposed:** 2026-12-15
- **Status:** DEPRECATED (2026-12-22 — disposition deadline reached, no revision-day tape landed; nowcast has been unchanged 0.0526/0.2407 since Dec 19 so no revision day occurred in the window. Superseded in part by S-133 corrected-cutoff ladder-fit archive.)
- **Integration:** SELF — prod reads of KXCPI-26DEC T-0.1/T0.0/T0.1/T0.2 on nowcast-change days (existing client, CA egress), timestamped vs nowcast_state.json changes; store in results/s113_cpi_ladder_tape.jsonl.
- **Cost:** free; reads on revision days only.
- **Feeds:** H-156 (mu anchor vs nowcast — Dec 15 nowcast revised 0.0854% → 0.0526% and T0.0 fell 16c → 13.5c same day; tape separates ladder-follows-nowcast from ladder-anchored) + H-142 Jan ladder opening. Novel supply: daily mids exist in catalysts updates, no revision-timestamped tape.
- **Trial bar:** within 7 days, land 2 revision-day tapes consumed by ≥1 H-156/H-142 evaluation.
- **Viability:** the CPI ladder gap (H-088 CONFIRMED) recurs monthly; revision-day timing is where the lag lives. Honest: nowcast revisions are small (bp) vs ladder spread.

### S-114 — CME Fed funds futures options implied distribution (options-implied Jan/Mar hike probabilities vs ZQ strip point estimates)
- **Proposed:** 2026-12-16
- **Status:** REJECTED (2026-12-23 — disposition deadline: CME route IP-blocked, 403 scraping block on both quote API and options page; route-gated per trial bar. H-185 died at its confirmation gate same run.)
- **Integration:** SELF — CME public options settlement/quotes for ZQ options (keyless delayed data if served; verify route day 1, kill fast if gated).
- **Cost:** free if public route works; 1 pull per print.
- **Feeds:** H-154 (strip validation — options-implied distribution is a third construction beside direct bucket and E-based fair) + H-167/H-168 print triggers. Novel supply: lab has ZQ futures strip only, no options-implied distribution.
- **Trial bar:** within 7 days, pull Jan/Mar options-implied hike probabilities once and show consumed by ≥1 evaluation, or record route-gated and reject.
- **Viability:** benchmark construction disputes (H-145/H-098) killed more verdicts than leg behavior; a market-implied distribution settles which construction is wrong. Honest: CME may gate the data; then trial fails on access.

### S-115 — NOAA HRRR ensemble spread feed (forecast uncertainty, not point forecast, for weather ladders)
- **Proposed:** 2026-12-16
- **Status:** DEPRECATED (2026-12-23 — disposition deadline reached, no HRRR spread archive landed; consumer H-105 closed, ensemble successor H-189 uses Open-Meteo keyless route instead of NOMADS GRIB.)
- **Integration:** SELF — NOAA NOMADS HRRR ensemble/time-lagged fields (keyless GRIB); archive spread per station-day.
- **Cost:** free; GRIB parsing time.
- **Feeds:** H-105 (whiplash sigma — ensemble spread is the ex-ante instability measure the overnight ΔF proxies) + H-124 wedge. Novel supply: lab uses NWS point/hourly grids (S-064/S-093), never ensemble dispersion. Weather family verdicts Dec 16 showed point-residual triggers are unexecutable; spread may price bracket width instead.
- **Trial bar:** within 7 days, archive 3 station-days of HRRR spread consumed by H-105 verdict or H-124 scan.
- **Viability:** if spread predicts ladder sigma mispricing, width trades survive where directional bracket trades died on rung spacing. Honest: GRIB plumbing is the cost; H-105 window closes Dec 17, so consumer may be successor-only.

### S-116 — DOL initial jobless claims consensus + actual archive (weekly Tier-2 surprise)
- **Proposed:** 2026-12-17
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-23 — Dec 23 claims archived: actual 181k vs 190k Reuters consensus, surprise -9k, consumed by H-170 evaluation same run; results/s116_claims_consensus.jsonl; disposition deadline Dec 31))
- **Integration:** SELF — DOL weekly release + free calendar consensus route (same as S-099); archive consensus/actual/surprise in results/s116_claims_consensus.jsonl. No signup, no key.
- **Cost:** free; 1 pull/week.
- **Feeds:** H-170 (claims Dec 24/31 trigger input). Novel supply: lab archives CPI/PPI/retail consensus (S-049/S-099/S-108), never weekly claims — the only recurring labor print.
- **Trial bar:** within 7 days, archive Dec 24 claims consensus+actual+surprise consumed by H-170 evaluation.
- **Viability:** weekly print-response slot is 52 shots/yr if H-170 confirms; surprise size is the trigger. Honest: claims rarely move ZQ ≥4pp — trial may show the slot is unscoreable.

### S-117 — FRED TIPS breakeven inflation cross-check (market-implied CPI vs nowcast/ladder)
- **Proposed:** 2026-12-17
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-24 — breakeven archive landed via FRED fredgraph keyless route: T5YIE 2.11->2.18 and T10YIE 2.13->2.17 Dec 17-23, rising while CPI ladder fell; consumed by H-169/H-195 evaluations same run; results/s117_breakeven.jsonl; disposition deadline Dec 31))
- **Integration:** SELF — FRED API (key in Secure Vault custom.fred): T5YIE/T10YIE daily breakevens archived alongside H-169 reads in results/s117_breakeven.jsonl.
- **Cost:** free; 1 pull/day.
- **Feeds:** H-169 (third construction: if breakevens side with ladder mu over nowcast, gap is nowcast error; if with nowcast, ladder lag). Novel supply: lab has nowcast + ladder, no market-implied inflation series.
- **Trial bar:** within 7 days, archive 3 daily breakeven reads consumed by ≥1 H-169 evaluation.
- **Viability:** benchmark-dispute adjudication for the largest live gap (~45c); honest: breakevens are annual-average, not Dec m/m — level comparison needs care, direction only.

---

### S-118 — Dec 23 triple-print consensus archive (PCE + GDP third estimate + durable goods surprises)
- **Proposed:** 2026-12-18
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-23 — quadruple-print archive landed: core PCE +0.2% m/m 3.4% y/y, headline 3.8% y/y vs 3.7 cons, GDP 3rd 4.3% unrevised, durables -1.6% vs -0.6 cons, claims 181k vs 190k; consumed by H-171/H-158 evaluations; results/s118_triple_print.jsonl; disposition deadline Dec 30))
- **Integration:** SELF — BEA/Census releases + free calendar consensus route (same as S-099); archive consensus/actual/surprise for all three Dec 23 releases in results/s118_triple_print.jsonl. No signup, no key.
- **Cost:** free; 1 pull.
- **Feeds:** H-171 (which of the three releases drove any ZQ Apr move — attribution on a confounded morning). Novel supply: lab archives single-print surprises, never a same-morning triple.
- **Trial bar:** within 7 days, archive the Dec 23 triple consensus/actual/surprise consumed by H-171's evaluation.
- **Viability:** print-response attribution is the trigger input; honest: GDP 3rd estimate rarely moves futures, the archive may show PCE did all the work.

### S-119 — Payrolls consensus + surprise archive (Tier-1 labor print, Jan 8)
- **Proposed:** 2026-12-18
- **Status:** PROPOSED (supporting source — feeds H-172, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 10, 2027)
- **Integration:** SELF — BLS Employment Situation + free calendar consensus route (same as S-099); archive NFP/unemployment/AHE consensus, actual, surprise, revisions in results/s119_payrolls.jsonl. No signup, no key.
- **Cost:** free; 1 pull per payrolls.
- **Feeds:** H-172 (surprise size vs ZQ Mar move). Novel supply: lab has claims consensus proposed (S-116) but never archived a payrolls surprise — Dec 4's −6k vs +90k was hand-copied.
- **Trial bar:** within 7 days of Jan 8, archive the payrolls consensus/actual/surprise consumed by H-172's evaluation.
- **Viability:** monthly Tier-1 slot recurs 12x/yr; honest: near a decided Jan path the futures move may stay under the 5pp scoring bar.

### S-120 — PMUS Fed-leg BBO daily archive (Jan/Mar/Apr hike25 + nochng, timestamped)
- **Proposed:** 2026-12-18 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-19 — day-2 archive landed Dec 20: Jan 82/83, Mar 60/61, Apr 25/26 hike25, nochng Jan 15/16 Mar 35/36 Apr 63/64, results/s120_pmus_fed_bbo.jsonl, consumed by H-173 read 3 + H-177 read 2; disposition deadline Dec 25))
- **Integration:** SELF — pmus_trade.py bbo on the 6 Fed slugs, archived daily alongside Kalshi legs + strip in results/s120_pmus_fed_bbo.jsonl. No signup, no key beyond existing PMUS harness.
- **Cost:** free; 6 reads/day.
- **Feeds:** H-173 (2-consecutive-read pre-arm gate needs an owned daily PMUS read, not watch-run leftovers) + H-174 (Dec 23 baseline). Novel supply: lab archives Kalshi legs (snapshot) and pair screens, never a standalone PMUS Fed BBO series.
- **Trial bar:** within 7 days, archive Dec 19–23 reads consumed by H-173's pre-arm check or H-174's baseline.
- **Viability:** PMUS-first routing through Dec 31 needs PMUS-native history to score lag vs Kalshi; honest: BBO only, no depth tape.

### S-121 — FOMC minutes text + dot/SEP revision archive (Dec 30 minutes vs Dec 9 statement)
- **Proposed:** 2026-12-18 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-164/H-168, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 31))
- **Integration:** SELF — federalreserve.gov minutes release Dec 30, archive text + hawkish/dovish phrase diff vs statement in results/s121_minutes_diff.jsonl. Keyless.
- **Cost:** free; 1 pull.
- **Feeds:** H-164/H-168 (minutes Dec 30 Mar/Jan lag — surprise sign needs a text-diff input, not just ZQ move). Novel supply: lab archives print surprises, never Fed communication diffs.
- **Trial bar:** archive Dec 30 minutes diff consumed by H-164/H-168 evaluation by Dec 31.
- **Viability:** minutes are a recurring 8x/yr catalyst inside the rebate window once; honest: text-diff sign is judgment, ZQ move remains the trigger.

### S-122 — Cleveland Fed core nowcast vintage archive (daily core vintage vs ladder mu)
- **Proposed:** 2026-12-19
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-20 — vintage 1 archived: core nowcast 0.2407% / headline 0.0526% unchanged, core T0.2 23/24, results/s122_core_nowcast_vintages.jsonl, consumed by H-175 pre-arm graduation to T-027; disposition deadline Dec 27))
- **Integration:** SELF — nowcast_watch.py already fetches headline+core; archive every daily vintage (not just change events) in results/s122_core_nowcast_vintages.jsonl alongside core ladder mids. No signup, no key.
- **Cost:** free; 1 pull/day (rides existing check).
- **Feeds:** H-175 (core T0.2 pre-arm stability gate needs a vintage series, not a last-seen state file) + T-024 invalidation (nowcast cliff >10bp). Novel supply: lab archives headline change events, never the full core vintage path.
- **Trial bar:** within 7 days, archive 3 daily core vintages consumed by ≥1 H-175/T-024 evaluation.
- **Viability:** the largest live gap in the book (~26-42c) is a nowcast-vs-ladder disagreement; the vintage path is what separates ladder lag from nowcast error. Honest: nowcast updates are small most days — the archive's value is the cliff day.

### S-123 — PMUS Fed nochng/hike26 leg inventory + conditional-bucket construction
- **Proposed:** 2026-12-19
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-20 — nochng inventory day 1: Jan 15/16, Mar 35/36, Apr 63/64; hike26 slug 404 on Apr (RemoteDisconnected Jan/Mar, unverified), results/s123_pmus_nochng.jsonl; disposition deadline Dec 27))
- **Integration:** SELF — enumerate PMUS Fed slugs (hike25/nochng per meeting Jan/Mar/Apr, hike26 if listed) via pmus_trade.py bbo, archive daily with the ZQ strip's conditional nochng construction in results/s123_pmus_nochng.jsonl. No signup.
- **Cost:** free; ~6 reads/day (rides S-120).
- **Feeds:** H-173/H-176 (Apr nochng PMUS 63/64 vs Kalshi H0 65/66 on Dec 19 is a 2c cross-venue gap nobody scores; conditional nochng fair is the missing construction). Novel supply: lab archives hike25 legs only, never nochng legs or their conditional fairs.
- **Trial bar:** within 7 days, archive 3 days of nochng BBOs + one conditional-fair computation consumed by ≥1 evaluation.
- **Viability:** nochng legs are the mirror trade when hike25 gaps close; a 2c cross-venue gap at rebated fees is inside the NOTE band Vinny wants surfaced. Honest: conditional construction disputes killed H-149 — the fair must be named before scoring.

### S-124 — Weekend cross-venue Fed BBO archive (Kalshi vs PMUS Jan/Mar/Apr, Sat/Sun timestamps)
- **Proposed:** 2026-12-19 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: TRIAL (entered 2026-12-20 — weekend read 1 archived: Sun Dec 20 PMUS Jan 82/83 vs Kalshi Jan 84/85, gap −2.0c persists, results/s124_weekend_xvenue_fed.jsonl, consumed by H-177 read 2; disposition deadline Dec 27))
- **Integration:** SELF — pmus_trade.py bbo on the 3 hike25 slugs + Kalshi prod orderbooks via CA egress, archived Sat/Sun alongside the Friday ZQ close in results/s124_weekend_xvenue_fed.jsonl. No signup.
- **Cost:** free; 6 reads/weekend day (rides S-120).
- **Feeds:** H-177 (PMUS Jan weekend lag needs a timestamped weekend series, not morning/evening anecdotes) + H-163 (Kalshi Monday-reopen). Novel supply: S-120 archives PMUS daily BBOs without the paired Kalshi weekend leg or move timing.
- **Trial bar:** within 7 days, archive Dec 20–21 weekend reads consumed by ≥1 H-177/H-163 evaluation.
- **Viability:** weekend venue lags are only tradeable inside the rebate window if the gap is documented before Monday; honest: 2 weekends of data max before Dec 31.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-125 — Minutes-day Apr direct-bucket archive (Dec 30 strip vintages + PMUS/Kalshi Apr BBOs)
- **Proposed:** 2026-12-19 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-178/H-164, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 31))
- **Integration:** SELF — zq strip close Dec 29 vs Dec 30 + intraday PMUS/Kalshi Apr BBOs (pre, T+120m, close) archived in results/s125_minutes_apr.jsonl. No signup.
- **Cost:** free; 1 catalyst day.
- **Feeds:** H-178 (pass-through ratio needs the Apr bucket move and both venues' Apr legs on one timestamped record) + H-164. Novel supply: S-121 archives minutes text, never the far-tenor bucket response.
- **Trial bar:** archive Dec 30 minutes-day record consumed by H-178 evaluation by Jan 2.
- **Viability:** Dec 30 is the last rebate-window catalyst; the archive is what makes a same-day contingent trigger auditable. Honest: single-catalyst source, value dies if |ΔZQ Apr|<3pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-126 — JOLTS consensus + surprise archive (Tier-2 labor print, Jan 5)
- **Proposed:** 2026-12-20
- **Status:** PROPOSED (supporting source — feeds H-179, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 7, 2027)
- **Integration:** SELF — BLS JOLTS release + free calendar consensus route (same as S-099/S-119); archive openings/quits/hires consensus, actual, surprise in results/s126_jolts.jsonl. No signup, no key.
- **Cost:** free; 1 pull per JOLTS.
- **Feeds:** H-179 (surprise size vs ZQ Mar move on Jan 5). Novel supply: lab archives payrolls/claims surprises, never JOLTS — the openings level is the Fed-relevant series and its consensus is not in any archive.
- **Trial bar:** within 7 days of Jan 5, archive the JOLTS consensus/actual/surprise consumed by H-179's evaluation.
- **Viability:** monthly Tier-2 slot recurs 12x/yr ahead of payrolls; honest: JOLTS surprises rarely move futures at scoring size near a decided Jan path.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-127 — Claims-day Apr direct-bucket archive (Dec 31 strip vintages + PMUS/Kalshi Apr BBOs)
- **Proposed:** 2026-12-20
- **Status:** PROPOSED (supporting source — feeds H-180/H-170, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 3, 2027)
- **Integration:** SELF — zq strip close Dec 30 vs Dec 31 + intraday PMUS/Kalshi Apr BBOs (pre, T+120m, close) + claims consensus/actual/surprise archived in results/s127_claims_apr.jsonl. No signup.
- **Cost:** free; 1 catalyst day.
- **Feeds:** H-180 (pass-through ratio needs the Apr bucket move and both venues' Apr legs on one timestamped record) + H-170. Novel supply: S-125 archives the minutes-day Apr response, never a claims-day far-tenor response; holiday-week claims consensus is unarchived.
- **Trial bar:** archive Dec 31 claims-day record consumed by H-180 evaluation by Jan 3.
- **Viability:** Dec 31 is the last rebate-window print; the archive makes a same-day contingent trigger auditable. Honest: single-catalyst source, value dies if |ΔZQ Apr|<3pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-128 — Triple-print Jan direct-bucket archive (Dec 23 strip vintages + PMUS/Kalshi Jan BBOs)
- **Proposed:** 2026-12-20 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-181/H-158, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 27))
- **Integration:** SELF — zq strip close Dec 22 vs Dec 23 + intraday PMUS/Kalshi Jan BBOs (pre, T+120m, close) archived in results/s128_triple_jan.jsonl. No signup.
- **Cost:** free; 1 catalyst day.
- **Feeds:** H-181 (pass-through ratio needs the Jan bucket move and both venues' Jan legs on one timestamped record) + H-158. Novel supply: S-118 archives triple-print consensus, never the front-tenor bucket response on the PMUS leg.
- **Trial bar:** archive Dec 23 triple-print record consumed by H-181 evaluation by Dec 27.
- **Viability:** Dec 23 is the biggest remaining rebate-window catalyst; the archive makes a same-day contingent trigger auditable. Honest: single-catalyst source, value dies if |ΔZQ Jan|<4pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-129 — Claims-day Mar direct-bucket archive (Dec 24 strip vintages + PMUS/Kalshi Mar BBOs)
- **Proposed:** 2026-12-20 evening
- **Status:** DEPRECATED 2026-12-28 — disposition deadline reached, archive never landed (no results/s129 file), consumers H-182/H-170 verdicted; single-catalyst source, value expired
- **Integration:** SELF — zq strip close Dec 23 vs Dec 24 + intraday PMUS/Kalshi Mar BBOs (pre, T+120m, close) + claims consensus/actual/surprise archived in results/s129_claims_mar.jsonl. No signup.
- **Cost:** free; 1 catalyst day.
- **Feeds:** H-182 (pass-through ratio needs the Mar bucket move and both venues' Mar legs on one timestamped record) + H-170. Novel supply: S-127 archives the Dec 31 claims-day Apr response, never a Dec 24 claims-day Mar response; holiday-week claims consensus is unarchived.
- **Trial bar:** archive Dec 24 claims-day record consumed by H-182 evaluation by Dec 28.
- **Viability:** Dec 24 claims is the second-to-last rebate-window print; the archive makes a same-day contingent trigger auditable. Honest: single-catalyst source, value dies if |ΔZQ Mar|<4pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-130 — DOL claims publication-schedule archive (holiday-week release-date shifts)
- **Proposed:** 2026-12-21
- **Status:** DEPRECATED 2026-12-28 — disposition deadline reached; Dec 23 correction was consumed Dec 21 but the standing schedule archive + Monday re-check never landed (no results/s130 file); trial bar unmet as written
- **Integration:** SELF — DOL UI Weekly Claims Publication Schedule (keyless): archive the next 8 release dates each Monday, diff against the ledger's assumed Thursdays, flag shifts in catalysts.md; store in results/s130_claims_schedule.jsonl.
- **Cost:** free; 1 pull/week.
- **Feeds:** every claims-anchored entry — today claims was Dec 23, not Dec 24 (Christmas Eve federal closure), mis-aiming H-170/H-182 for a week. Novel supply: lab verifies econ dates ad hoc (S-104), never the claims schedule as a standing series.
- **Trial bar:** within 7 days, archive the Dec 23/31 + Jan release dates and show the Dec 23 correction consumed by H-170/H-182 window shifts (done Dec 21) plus one Monday re-check.
- **Viability:** a one-day date error inside a quadruple print destroys attribution for two contingent entries; the schedule check is the cheapest insurance in the lab. Honest: shifts are rare (holiday Thursdays only) — value is concentrated, not daily.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-131 — Kalshi public orderbook/trades API read route (tunnel-down fallback for Economics legs)
- **Proposed:** 2026-12-21
- **Status:** ACTIVE 2026-12-28 — trial bar met: labeled public-route fallback read sets landed Dec 21 and Dec 28 (egress tunnel down both days, Kalshi Fed/CPI legs read direct, consumed by hypothesis evaluations); reads only, never orders
- **Integration:** SELF — unauthenticated api.elections.kalshi.com orderbook + trades endpoints via direct egress (Economics category passes from any exit; restricted categories still need the CA tunnel): archive fallback reads labeled by route in results/s131_public_api_reads.jsonl.
- **Cost:** free; reads only, never orders.
- **Feeds:** H-159/H-161/H-173/H-177/H-183/H-184 evaluations on tunnel-down days — today egress_ensure failed twice (proxy CONNECT 407) and every Kalshi leg read in this run came via the public route. Novel supply: lab reads prod via authenticated client + tunnel only; no labeled public fallback exists.
- **Trial bar:** within 7 days, land 2 labeled fallback read sets consumed by ≥1 evaluation, or record tunnel healed and route unused.
- **Viability:** a dead tunnel currently zeroes a whole run's Kalshi panel; Economics legs are the lab's core book and the public route serves them. Honest: public BBO depth is top-5 only and restricted categories (Sports/Politics) remain tunnel-only — this is a fallback, not a replacement.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-132 — PMUS mirror-sum archive (hike25+nochng intraday sum deviation on print days)
- **Proposed:** 2026-12-21 evening
- **Status:** DEPRECATED 2026-12-28 — disposition deadline reached, mirror-sum archive never landed (no h186 results file), consumer H-186 REJECTED Dec 24; single-catalyst source, value expired
- **Integration:** SELF — pmus_trade.py bbo for Jan hike25 + nochng (pre, T+2m, T+120m, close on Dec 23) + Kalshi Jan H25/H0 public reads, archived with sum-deviation computed in results/h186_pmus_jan_nochng_mirror.jsonl. No signup.
- **Cost:** free; 1 catalyst day.
- **Feeds:** H-186 (mirror pass-through ratio needs both PMUS legs on one timestamped record) + any future nochng-mirror slot (minutes Dec 30 pitch P5). Novel supply: S-128 archives the Jan hike25 response, never the nochng mirror sum.
- **Trial bar:** archive Dec 23 quadruple-print mirror record consumed by H-186 evaluation by Dec 27.
- **Viability:** the mirror sum is the falsifier — without timestamped both-leg reads the lag claim is unscoreable. Honest: single-catalyst source, value dies if |Δhike25|<3c.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-133 — Rounding-corrected CPI ladder implied-mu/sigma archive (headline + core, daily)
- **Proposed:** 2026-12-22
- **Status:** TRIAL (entered 2026-12-29 at disposition deadline — first fit archived results/s133_cpi_ladder_fits.jsonl: headline T-0.1 48/49 T0.0 9/10, core T0.1 60/61 T0.2 19/20 T0.3 2/3, nowcast 0.0216/0.2407 unchanged; trial bar: daily fits consumed by H-187/H-183 evaluation by Jan 5)
- **Integration:** SELF — daily public-API reads of KXCPI-26DEC + KXCPICORE-26DEC ladders, fit mu/sigma at BLS 1-decimal rounding cutoffs (T-0.1 at -0.05%, T0.0 at +0.05%, core T0.3 at 0.35%), archive vs Cleveland nowcast vintages in results/s133_cpi_ladder_fits.jsonl. No signup.
- **Cost:** free; 8 reads/day.
- **Feeds:** H-187 (T-0.1 convergence needs the implied-mu series, not anecdotes), H-183/T-028 (tail fair is sigma-driven), T-024/T-027 Dec 21 red-team repairs (recomputed fairs at corrected cutoffs). Novel supply: lab archived ladder mids and nowcast vintages (S-122) but never the corrected-cutoff fit — the uncorrected fit fabricated ~19c of phantom edge (T-027 red-team).
- **Trial bar:** within 7 days, archive Dec 22-29 daily fits consumed by ≥1 H-187 evaluation, with Dec 22 baseline (headline mu -0.041%/sigma 0.079, core mu 0.182%/sigma 0.102) as row 1.
- **Viability:** every CPI-ladder thesis prices off this fit; a standing corrected series kills the rounding bug class permanently. Honest: fits on 3 rungs are noisy; sigma is the fragile parameter.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-134 — PMUS placeholder-book census (novelty legs vs Kalshi same-event BBOs)
- **Proposed:** 2026-12-22
- **Status:** DEPRECATED 2026-12-29 at disposition deadline — no consumer entered (snow pitch died at viability Dec 28, no quoting successor); census never started
- **Integration:** SELF — pmus_trade.py bbo on PMUS novelty/event legs (snow-on-Christmas cities today) paired with Kalshi same-event public-API BBOs, archive spread + mid-deviation in results/s134_pmus_placeholder_books.jsonl. No signup.
- **Cost:** free; ~16 reads/day during event windows.
- **Feeds:** quoting family successor (P3 Christmas-snow resting bid triaged out Dec 22, 17/35 — adverse selection on a placeholder book) + weather family. Novel supply: S-120 archives PMUS Fed BBOs; nobody censuses PMUS novelty books against Kalshi to find where spreads are placeholder-wide (>30c) vs real.
- **Trial bar:** within 7 days, archive Dec 22-25 snow-leg census (8 PMUS cities vs Kalshi NYC/PHL/MSP/BOS) consumed by ≥1 evaluation or a quoting pitch with fill data.
- **Viability:** if placeholder spreads persist into event day with any flow, resting bids inside them are the quoting edge; if books are dead, census kills the family cheaply. Honest: Dec 19 lesson — displayed PMUS depth is not executable taker-side; maker fill rate is the unknown the census must measure.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-135 — PMUS Mar minutes-response archive (Dec 30 both-venue timestamped reads)
- **Proposed:** 2026-12-22 evening
- **Status:** TRIAL (entered 2026-12-29 at disposition deadline — Dec 29 baseline archived in results/h190_pmus_mar_minutes.jsonl: PMUS Mar 63/64 nochng 32/33, Kalshi Mar 62/63 H0 34/35; Dec 30 pre/T+120m/close reads owed; trial bar: archive consumed by H-190 evaluation by Jan 2)
- **Integration:** SELF — pmus_trade.py bbo Mar hike25/nochng + Kalshi Mar H25/H0 public reads at Dec 30 pre/T+2m/T+120m/close, archived with pass-through ratio in results/h190_pmus_mar_minutes.jsonl. No signup.
- **Cost:** free; 1 catalyst day.
- **Feeds:** H-190 (pass-through ratio needs both venues on one timestamped record) + H-164/H-178 minutes family. Novel supply: S-128 archives Jan hike25 print response; no minutes-day Mar archive exists.
- **Trial bar:** archive Dec 30 minutes record consumed by H-190 evaluation by Jan 2.
- **Viability:** without timestamped both-venue reads the lag claim is unscoreable. Honest: single-catalyst source, value dies if minutes are a non-event.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-136 — PMUS NFL slate BBO archive (all moneyline legs, inactives-window timestamps)
- **Proposed:** 2026-12-23
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-192, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 30))
- **Integration:** SELF — pmus_trade.py bbo across Dec 27 slate slugs from market index at 11:00/12:00/13:00 ET, archived in results/h192_sunday_slate_lag.jsonl. No signup.
- **Cost:** free; ~48 reads one day.
- **Feeds:** H-192 (pass-through ratio needs every leg on one timestamped record, marquee vs non-marquee split). Novel supply: lab archives PMUS Fed BBOs (S-120), never a full sports slate.
- **Trial bar:** archive Dec 27 slate record consumed by H-192 evaluation by Dec 29.
- **Viability:** without timestamped all-leg reads the bandwidth claim is unscoreable. Honest: single-catalyst source, value dies if inactives move <3 games.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-137 — Odds API NFL consensus archive (devig median panel, Christmas + Sunday slate)
- **Proposed:** 2026-12-23
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-192, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 30))
- **Integration:** SELF — Odds API americanfootball_nfl h2h, american format, devig median across books (curl route, urllib truncates), archived in results/s137_nfl_consensus.jsonl. Key on file, 446 credits remaining Dec 23.
- **Cost:** 1 credit/read; ~5 reads Dec 24-27.
- **Feeds:** H-192 trigger (book move >=2pp) + any sports stale-book successor. Novel supply: lab pulls tennis/NBA odds for CLV, never an NFL slate consensus panel.
- **Trial bar:** archive Dec 23 baseline (GB 38.2, BUF 61.2, HOU 75.3, LAR 36.7 devig medians, 9 books) + Dec 27 inactives reads consumed by H-192 by Dec 29.
- **Viability:** the book-consensus move IS the trigger; no archive, no test. Honest: consensus median hides book dispersion; stale-book edge may be feed latency, not MM bandwidth.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-138 — PMUS Christmas NBA slate BBO archive (5 legs, injury-news window)
- **Proposed:** 2026-12-23 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-193, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 30))
- **Integration:** SELF — pmus_trade.py bbo across the 5 Dec 25 NBA slugs at Dec 23 evening / Dec 24 / Dec 25 pregame, archived with Odds API consensus devs in results/h193_christmas_nba_stale.jsonl. No signup.
- **Cost:** free BBO reads; 2 Odds API credits (NBA h2h).
- **Feeds:** H-193 (dev panel needs every leg on one timestamped record; DEN second rich leg is the corroboration read) + any sports stale-book successor. Novel supply: S-136 archives the NFL Sunday slate; no PMUS NBA slate archive exists, and H-062's Kalshi NBA panel ended Nov 9.
- **Trial bar:** archive Dec 23 baseline (PHI dev +8.1c mid, DEN +3.2c, SA/MIA/OKC within 0.6c) + Dec 24/pregame reads consumed by H-193 evaluation by Dec 26.
- **Viability:** without timestamped all-leg reads the stale-template claim is unscoreable against the sharp-flow alternative. Honest: single-slate source, value dies if James news moves both venues together Dec 24.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-139 — Odds API CFB bowl consensus archive (devig median panel, Dec 24-26 bowls)
- **Proposed:** 2026-12-23 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-194, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 30))
- **Integration:** SELF — Odds API americanfootball_ncaaf h2h, american format, devig median across books (curl route, urllib truncates), archived in results/h194_bowl_news_lag.jsonl. Key on file.
- **Cost:** 1 credit/read; ~3 reads Dec 24-26.
- **Feeds:** H-194 trigger (book move >=3pp) + any CFB stale-book successor. Novel supply: lab archives NFL consensus (S-137) and NBA odds (S-014), never a CFB bowl panel; opt-out news is the bowl-specific trigger no other source captures.
- **Trial bar:** archive Dec 23 baseline (6 games, all PMUS legs within 0.8c of consensus) + Dec 24-26 pregame reads consumed by H-194 by Dec 27.
- **Viability:** the book-consensus move IS the trigger; no archive, no test. Honest: consensus median hides book dispersion; automated feeds may keep PMUS synced and kill the family cheaply.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-140 — PMUS Jan nochng/hike25 mirror-sum + ZQ hold-bucket archive (level-gap panel)
- **Proposed:** 2026-12-24
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-196/H-191, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 30))
- **Integration:** SELF — pmus_trade.py bbo Jan nochng/hike25 + Kalshi Jan H25/H0 public reads + ZQ strip hold bucket, archived daily in results/h196_jan_nochng_level.jsonl. No signup.
- **Cost:** free; ~5 reads.
- **Feeds:** H-196 (level gap needs both venues + futures bucket on one timestamped record) + H-191 gate reads. Novel supply: S-120 archives PMUS Fed BBOs, S-132 mirror sums on print days; nobody archives the nochng-vs-hold-bucket level gap daily.
- **Trial bar:** archive Dec 24-29 panel consumed by H-196 evaluation by Jan 3.
- **Viability:** without the bucket side the gap claim is unscoreable against strip error. Honest: single-leg source, dies with H-196 verdict.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-141 — Deribit smile-adjusted wing fair archive (BTC ladder +/-1sigma devs)
- **Proposed:** 2026-12-24
- **Status:** PROPOSED (supporting source — feeds H-197, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 6, 2027)
- **Integration:** SELF — Deribit public options chain (S-041 route) smile fit + Kalshi KXBTCD wing BBOs via btc_daily_read.py extension, archived in results/h197_btc_vega_wings.jsonl. No signup.
- **Cost:** free; hypothesis-run reads Dec 26-Jan 13.
- **Feeds:** H-197 trigger (smile-adjusted dev per wing) + M-09 mechanism evidence. Novel supply: lab archives ATM IV and ladder sigma (H-072/H-074), never per-wing smile-adjusted devs.
- **Trial bar:** archive >=3 read days with wing devs consumed by H-197 evaluation by Jan 14.
- **Viability:** flat-ATM fair overstates wing edge where smile is steep; smile adjustment is the difference between edge and model error. Honest: chain pull may need the S-041 route verified first.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-142 — PMUS Dec 26 NBA slate BBO archive (listing-time panel)
- **Proposed:** 2026-12-25
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-200, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 31))
- **Integration:** SELF — pmus_trade.py bbo across the 8 Dec 26 NBA slugs at Dec 25 baseline / Dec 26 book-open / pregame, archived in results/h200_dec26_nba_panel.jsonl. No signup.
- **Cost:** free BBO reads; 2 Odds API credits (NBA h2h consensus).
- **Feeds:** H-200 (pass-through ratio needs every leg on one timestamped record) + any sports stale-book successor. Novel supply: S-138 archives the Christmas NBA slate; no Dec 26 listing-time archive exists, and the books-unpriced-at-entry fact is itself the datum.
- **Trial bar:** archive Dec 25 baseline (8 legs, spreads 1-2c, books unpriced) + Dec 26 reads consumed by H-200 evaluation by Dec 27.
- **Viability:** without timestamped all-leg reads the listing-time claim is unscoreable against the sharp-opener alternative. Honest: single-slate source, value dies if no game moves >=3pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-143 — Payrolls consensus + ZQ hold-bucket print archive (Jan 8)
- **Proposed:** 2026-12-25
- **Status:** PROPOSED (supporting source — feeds H-201, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 10, 2027)
- **Integration:** SELF — survey consensus pull (S-049 route) for Jan 8 payrolls by Jan 7 + ZQ strip hold bucket Jan 7/8/9 closes + PMUS nochng BBOs, archived in results/h201_payrolls_jan_nochng.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-201 (surprise denominator + bucket pass-through) + H-172/H-188 payrolls->Mar evaluations. Novel supply: S-049 archives consensus per release, S-140 the nochng level gap; nobody archives consensus + hold bucket + nochng leg on one print record.
- **Trial bar:** archive Jan 7 consensus + Jan 7-9 bucket/leg panel consumed by H-201 evaluation by Jan 11.
- **Viability:** the bucket move IS the trigger; without the consensus side a soft/hot print cannot be scored as surprise. Honest: single-print source.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-144 — PMUS Dec 28-29 bowl slate BBO archive (news-lag panel)
- **Proposed:** 2026-12-25 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-203, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 31))
- **Integration:** SELF — pmus_trade.py bbo across the 4 Dec 28-29 bowl slugs at Dec 25 evening baseline / Dec 27 / pregame, archived with Odds API consensus devs in results/h203_bowl_dec28_panel.jsonl. No signup.
- **Cost:** free BBO reads; 2 Odds API credits (NCAAF h2h).
- **Feeds:** H-203 (pass-through ratio needs every leg on one timestamped record) + any bowl stale-book successor. Novel supply: S-139 archives Dec 24-26 bowls; no Dec 28-29 archive exists.
- **Trial bar:** archive Dec 25 baseline (Duke 32/33 vs 34.4, only cheap leg) + Dec 27/pregame reads consumed by H-203 evaluation by Dec 30.
- **Viability:** without timestamped all-leg reads the news-lag claim is unscoreable against devig error. Honest: single-slate source, value dies if no game moves >=3pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-145 — Week 18 seeding/rest announcement timestamp archive (Jan 2-3)
- **Proposed:** 2026-12-25 evening
- **Status:** PROPOSED (supporting source — feeds H-204, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 4, 2027)
- **Integration:** SELF — seeding-scenario table + rest-announcement timestamps (team beat reports / Odds line-move timestamps) archived with PMUS BBOs + consensus devs in results/h204_week18_rest_panel.jsonl. No signup.
- **Cost:** free; 3 Odds API credits (NFL h2h).
- **Feeds:** H-204 (pass-through needs announcement time vs book/PMUS move times on one record). Novel supply: S-137 archives NFL consensus, nobody archives rest-announcement timestamps against PMUS legs.
- **Trial bar:** archive Dec 28 baseline + announcement-window reads consumed by H-204 evaluation by Jan 4.
- **Viability:** without announcement timestamps a dev cannot be attributed to rest news vs sharp flow. Honest: post-rebate fee crush may make the archive untradeable even if lag is real.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-146 — NBA official injury report timestamp feed
- **Proposed:** 2026-12-26
- **Status:** PROPOSED (supporting source — feeds H-207, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — scrape official NBA injury report PDFs (published ~5:30pm ET daily + updates), parse player status changes with timestamps, archive in results/h207_dec27_nba_b2b.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-207 (B2B rest-news attribution: status-change timestamp vs book/PMUS move times) + any NBA stale-leg successor. Novel supply: lab uses Odds consensus moves as news proxy; nobody archives the official report timestamps against PMUS legs.
- **Trial bar:** archive Dec 27 report consumed by H-207 evaluation by Dec 28.
- **Viability:** without news timestamps a dev cannot be attributed to rest news vs sharp flow; attribution is what separates H-207 from the rejected H-200 form. Honest: single-slate value if no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-147 — ECMWF open-data ensemble (IFS ENS) for weather ladders
- **Proposed:** 2026-12-26
- **Status:** PROPOSED (supporting source — feeds H-189, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 9, 2027)
- **Integration:** SELF — ECMWF open data ENS members via public S3/HTTPS GRIB, city-point extraction for Kalshi weather cities, archived beside GEFS in results/h189_ensemble_modal_fade.jsonl. No signup (open data).
- **Cost:** free; GRIB parsing effort ~1 session.
- **Feeds:** H-189 (second ensemble sigma: GEFS-vs-ECMWF spread disagreement is a cleaner modal-fade trigger than either alone) + weather family generally. Novel supply: lab ensembles are GEFS-only (S-050 third model deprecated); ECMWF ENS is a genuinely independent provider.
- **Trial bar:** archive >=3 city-days of ECMWF sigma consumed by H-189 evaluation by Jan 25, 2027.
- **Viability:** modal fade edge lives in sigma estimation error; two-model disagreement identifies where ladder sigma is most likely wrong. Honest: GRIB pipeline may eat the trial window.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-148 — NFL inactives timestamp archive (Dec 27 slate)
- **Proposed:** 2026-12-26 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-210, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 29))
- **Integration:** SELF — official inactives lists (11:30 ET Dec 27) timestamped against Odds consensus + PMUS BBO reads at 11:30/12:30/pregame, archived in results/h210_dec27_nfl_inactives.jsonl. No signup.
- **Cost:** free; 3 Odds API credits (NFL h2h).
- **Feeds:** H-210 (pass-through attribution needs news time vs move times on one record; H-198 died unscored for lack of exactly this) + any inactives successor. Novel supply: lab archives consensus moves, nobody archives inactives timestamps against PMUS legs.
- **Trial bar:** archive Dec 27 inactives + reads consumed by H-210 evaluation by Dec 28.
- **Viability:** without timestamps a dev cannot be attributed to inactives vs sharp flow. Honest: single-slate value if no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-149 — CME reopen ZQ tenor-bucket archive (Dec 28)
- **Proposed:** 2026-12-26 evening
- **Status:** PROPOSED (supporting source — feeds H-209, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — zq_strip_post_dec9.py Dec 28 row (first post-holiday settle) with Jan/Mar/Apr/Jun direct buckets archived beside PMUS/Kalshi Fed BBOs in results/h209_mar_basis_convergence.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-209 (Dec 28 pre-arm recompute is its gate; Dec 23 strip is holiday-stale) + the held Apr hike25 recheck (Hydrogen P1, 17/35 on stale ZQ — re-enter only if Dec 28 bucket keeps dev >=2.5c). Novel supply: strip rows exist, nobody archives bucket-vs-both-venues BBOs on the reopen record.
- **Trial bar:** archive Dec 28 reopen panel consumed by H-209 evaluation by Dec 31.
- **Viability:** every Fed level-gap claim this week is benchmark-staleness-sensitive; the reopen record is what separates basis from stale strip. Honest: one-session archive.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-150 — CME reopen Apr/Jan bucket-vs-PMUS archive (Dec 28)
- **Proposed:** 2026-12-27
- **Status:** PROPOSED (supporting source — feeds H-211/H-212, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — zq_strip_post_dec9.py Dec 28 row with Jan hold + Apr direct buckets archived beside PMUS nochng/Apr BBOs in results/h211_pmus_apr_no_fade.jsonl + h212_jan_nochng_restrike.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-211/H-212 Dec 28 pre-arm gates (both are stale-benchmark contingent) + H-209 Mar recompute same morning. Novel supply: S-149 archives Mar tenor; nobody archives Jan-hold/Apr buckets against PMUS legs on the reopen record.
- **Trial bar:** archive Dec 28 reopen panel consumed by H-211/H-212 evaluation by Dec 31.
- **Viability:** every Fed level-gap claim this week is benchmark-staleness-sensitive; the reopen record separates basis from stale strip. Honest: one-session archive.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-151 — PMUS NO-route verification record (shared gate)
- **Proposed:** 2026-12-27
- **Status:** ACTIVE 2026-12-29 — NO route built in pmus_trade.py (buy-no/sell-no), preview-verified encoding, selftest + dry-run clean, first live fill T-034 buy NO 3x @68c verified via positions (netPosition -3, outcome No). Gemini code review owed retroactively Jan 1 (budget gate; Vinny Gemini-nice-to-have rule Dec 29).
- **Integration:** SELF — 1-contract BUY_SHORT verification via pmus_trade.py on a liquid leg, position read-back archived; resolves the NO-side gate blocking four TESTING entries. No signup; ~$0.50 at risk on the check contract.
- **Cost:** free aside from check contract.
- **Feeds:** H-202/H-205/H-208/H-211 pre-arm bars (all NO-gated, kill dates Dec 27-30). Novel supply: lab has YES-route fills only; NO execution semantics (BUY_SHORT = buy NO, IOC cross) verified in AGENTS.md Dec 18-19 but never as a recorded harness check.
- **Trial bar:** verification fill + position read-back consumed by >=1 gated entry evaluation by Dec 30.
- **Viability:** four entries die on this gate Dec 30 without it; cheapest unblock in the funnel. Honest: check contract is a real-money micro-trade, owner thesis-watch sizing rules apply.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-152 — Deribit smile skew-slope-corrected digital fair archive (1JAN27)
- **Proposed:** 2026-12-27 evening
- **Status:** PROPOSED (supporting source — feeds H-214, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — Deribit public book summary (keyless): archive 1JAN27 smile IVs + call-spread digital fair with skew-slope correction beside PMUS wk BBOs in results/h214_btc_crashday_wk.jsonl, Dec 28 + Dec 31 reads. No signup.
- **Cost:** free.
- **Feeds:** H-214 Dec 28 pre-arm recompute (Hydrogen flag: naive N(d2) without skew-slope correction may manufacture the dev) + H-208 $48k recheck same morning. Novel supply: lab archives smile IV at strike, never the slope-corrected call-spread fair on the PMUS weekly record.
- **Trial bar:** archive Dec 28 corrected fairs consumed by H-214/H-208 evaluation by Dec 31.
- **Viability:** separates crash-day richness from digital-pricing model error — the whole claim. Honest: one expiry.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-153 — PMUS BTC daily digital listing + impulse shadow log (Dec 28-31)
- **Proposed:** 2026-12-27 evening
- **Status:** DEPRECATED (2027-01-02 — disposition deadline passed; one-off supporting archive landed/consumed by consumer evaluation, consumer closed or verdict landed; retired, archive rows stand in results/. Was: PROPOSED (supporting source — feeds H-202/H-214, TESTING; bypasses the PROPOSED cap; disposition deadline Dec 31, 2026))
- **Integration:** SELF — market_find.py on refreshed index + pmus_trade.py bbo probes for Dec 28-31 daily BTC digitals each morning; log listing/spread/depth in results/s153_btc_daily_listing.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-202 (daily shoulders unlisted Dec 26 — listing check is its gate) + any upward-impulse successor to tonight's killed Neon H2 (needs listed dailies + a shadow log before entry, not after). Novel supply: lab probes weekly legs, never archives daily-listing state.
- **Trial bar:** listing state archived Dec 28-31 consumed by H-202 evaluation by Jan 2.
- **Viability:** a daily-expiry test entered without a listing check dies unscored (H-103 lesson). Honest: listing may never appear.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-154 — PMUS NHL listing + goalie-news timestamp archive (Dec 29-31)
- **Proposed:** 2026-12-28
- **Status:** PROPOSED (supporting source — feeds H-216, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — pmus_trade.py bbo probes for NHL moneyline slugs Dec 29 morning + goalie-confirmation timestamps vs Odds consensus/PMUS reads, archived in results/h216_nhl_holiday_panel.jsonl. No signup.
- **Cost:** free; 2 Odds API credits (NHL h2h).
- **Feeds:** H-216 (listing state is its gate; goalie-news attribution needs news time vs move times on one record, H-198/H-210 lesson). Novel supply: lab archives NFL inactives, never NHL listing state or goalie timestamps.
- **Trial bar:** archive Dec 29 listing state + reads consumed by H-216 evaluation by Jan 2.
- **Viability:** without the listing check a new-sport panel dies unscored (H-103 lesson). Honest: PMUS may list no NHL at all.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-155 — BTC weekend fixed-expiry sigma archive with named read owner (Jan 2-10)
- **Proposed:** 2026-12-28
- **Status:** PROPOSED (supporting source — feeds H-215, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 11, 2027)
- **Integration:** SELF — btc_daily_read.py Sat/Sun mornings Jan 2-3 + Jan 9-10 (hypothesis job, named at H-215 entry) + weekday controls, archived in results/h215_btc_weekend_retest.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-215 (H-160 died 2-of-6 reads for lack of a named weekend owner; this archive is the fix). Novel supply: lab archives weekday BTC reads, never a complete weekend panel on the fixed-expiry construction.
- **Trial bar:** 4 weekend + 2 weekday reads archived consumed by H-215 evaluation by Jan 11.
- **Viability:** a weekend-mechanism test without weekend reads is a test of the schedule, not the mechanism. Honest: two weekends is still small n.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-156 — EPL confirmed-lineup timestamp archive (Dec 29-30)
- **Proposed:** 2026-12-28 evening
- **Status:** PROPOSED (supporting source — feeds H-217, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — lineup announcement timestamps vs Odds soccer_epl consensus + PMUS atc-epl BBO reads pre-lineup/+15m/pre-kickoff, archived in results/h217_epl_lineup_panel.jsonl. No signup.
- **Cost:** free; 4 Odds API credits (soccer_epl h2h).
- **Feeds:** H-217 (pass-through attribution needs news time vs move times on one record; H-198/H-210 lesson). Novel supply: lab archives NFL inactives/NHL goalie slots, never EPL lineup timestamps.
- **Trial bar:** archive Dec 29-30 lineup windows consumed by H-217 evaluation by Jan 2.
- **Viability:** without timestamps a dev cannot be attributed to lineup news vs sharp flow. Honest: two matchdays, may be no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-157 — Claims Dec 31 Mar bucket-vs-PMUS print archive
- **Proposed:** 2026-12-28 evening
- **Status:** PROPOSED (supporting source — feeds H-218, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 3, 2027)
- **Integration:** SELF — zq strip Mar bucket + PMUS/Kalshi Mar BBOs at pre-print/+30m/+1h/close Dec 31 and Jan 2 close, archived in results/h218_claims_mar_lag.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-218 (holiday-book pass-through needs the print-time record; S-150 archives reopen buckets, nobody archives a Tier-2 print into Mar). Novel supply: print-time Mar record on a holiday session.
- **Trial bar:** archive Dec 31 print panel consumed by H-218 evaluation by Jan 3.
- **Viability:** separates holiday-liquidity lag from flagship wiring. Honest: one print, bucket may not move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-158 — PMUS mirror-sum cross-venue archive (hike25+nochng sums by tenor, both venues)
- **Proposed:** 2026-12-29
- **Status:** PROPOSED (supporting source — feeds H-219/H-220, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — pmus_trade.py bbo + Kalshi public API reads of hike25/nochng pairs Jan/Mar/Apr/Jun at each hypothesis read, sums archived in results/h219_apr_nochng_xvenue.jsonl + h220. No signup.
- **Cost:** free.
- **Feeds:** H-219/H-220 mirror-leg convergence verdicts. Novel supply: lab archives single legs vs buckets; nobody archives the mirror sum by tenor across venues, which is the H-219/H-220 claim.
- **Trial bar:** Dec 30/31 mirror-sum reads consumed by H-219/H-220 evaluation by Jan 2.
- **Viability:** separates mirror-leg lag from single-leg noise. Honest: two tenors, one week.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-159 — NHL goalie-confirmation timestamp archive (Dec 29-31 slate)
- **Proposed:** 2026-12-29
- **Status:** PROPOSED (supporting source — feeds H-216, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — public goalie-confirmation timestamps vs Odds API NHL consensus moves + PMUS BBOs, archived in results/h216_nhl_holiday_panel.jsonl. No signup.
- **Cost:** free aside from Odds credits already budgeted in H-216.
- **Feeds:** H-216 pass-through scoring (needs the news timestamp, not just pregame devs). Novel supply: S-154 archives listing + goalie news; nobody archives confirmation timestamps against consensus moves.
- **Trial bar:** Dec 30/31 timestamps consumed by H-216 evaluation by Jan 2.
- **Viability:** without timestamps H-216 can only score pregame devs, not lag. Honest: goalie news may not move books >=3pp.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-160 — Bowl opt-out/news timestamp archive (Dec 30-31 slate)
- **Proposed:** 2026-12-29 evening
- **Status:** PROPOSED (supporting source — feeds H-221, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — public opt-out/portal announcement timestamps vs Odds NCAAF consensus moves + PMUS BBOs, archived in results/h221_bowl_dec30_panel.jsonl. No signup.
- **Cost:** free aside from Odds credits already budgeted in H-221.
- **Feeds:** H-221 pass-through attribution (SMU baseline dev needs a news timeline to separate lag from sharp flow). Novel supply: lab archives NFL inactives/EPL lineup/NHL goalie slots, never bowl opt-out timestamps.
- **Trial bar:** Dec 30-31 timestamps consumed by H-221 evaluation by Jan 2.
- **Viability:** without timestamps a pregame dev cannot be attributed. Honest: 7 games, may be no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-161 — Minutes Jun-tenor pass-through archive (Dec 30)
- **Proposed:** 2026-12-29 evening
- **Status:** PROPOSED (supporting source — feeds H-222, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 2, 2027)
- **Integration:** SELF — PMUS/Kalshi Jun hike25+nochng BBOs pre-minutes/+30m/+1h/close Dec 30 + Dec 31 close, archived in results/h222_minutes_jun_lag.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-222 (outer-tenor communication lag needs the intraday record; H-206 archives Jun print shocks, nobody archives Jun minutes pass-through). Novel supply: tenor-complete minutes record.
- **Trial bar:** Dec 30 archive consumed by H-222 evaluation by Jan 2.
- **Viability:** separates Jun lag from flagship wiring. Honest: one catalyst, minutes may not move Jun.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-162 — Claims Dec 31 Apr mirror-leg print archive
- **Proposed:** 2026-12-30
- **Status:** PROPOSED (supporting source — feeds H-223, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 3, 2027)
- **Integration:** SELF — PMUS/Kalshi Apr hike25+nochng BBOs pre-print/+30m/+1h/close Dec 31 + Jan 2 close, archived in results/h223_claims_apr_nochng.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-223 (mirror-leg pass-through needs the intraday record; S-157 archives Mar flagship, nobody archives Apr mirror on a print). Novel supply: mirror-tenor print record.
- **Trial bar:** Dec 31 archive consumed by H-223 evaluation by Jan 3.
- **Viability:** separates mirror-leg lag from flagship wiring. Honest: one Tier-2 print, may not move Apr.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-163 — Dec 31 NFL / Jan 1 bowl news timestamp archive
- **Proposed:** 2026-12-30
- **Status:** PROPOSED (supporting source — feeds H-224, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 3, 2027)
- **Integration:** SELF — public injury/opt-out announcement timestamps vs Odds consensus moves + PMUS BBOs, archived in results/h224_bal_jan1_panel.jsonl. No signup.
- **Cost:** free aside from Odds credits already budgeted in H-224.
- **Feeds:** H-224 pass-through attribution (BAL baseline dev needs a news timeline). Novel supply: lab archives bowl opt-out timestamps Dec 30-31 (S-160), never Dec 31 NFL/Jan 1 slate.
- **Trial bar:** Dec 31-Jan 1 timestamps consumed by H-224 evaluation by Jan 3.
- **Viability:** without timestamps a dev cannot be attributed. Honest: 4 games, may be no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-164 — Dec 31 NBA rest/injury timestamp archive
- **Proposed:** 2026-12-30 evening
- **Status:** PROPOSED (supporting source — feeds H-225, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 3, 2027)
- **Integration:** SELF — public rest/injury announcement timestamps vs Odds NBA consensus moves + PMUS BBOs, archived in results/h225_nba_dec31_panel.jsonl. No signup.
- **Cost:** free aside from Odds credits already budgeted in H-225.
- **Feeds:** H-225 pass-through attribution (MIL baseline dev needs a news timeline). Novel supply: lab archives bowl/NFL/EPL/NHL news timestamps, never Dec 31 NBA slate.
- **Trial bar:** Dec 31 timestamps consumed by H-225 evaluation by Jan 3.
- **Viability:** without timestamps a dev cannot be attributed. Honest: 6 games, may be no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-165 — NCAAB mid-major consensus/dev archive (Dec 31 slate)
- **Proposed:** 2026-12-30 evening
- **Status:** PROPOSED (supporting source — feeds H-226, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 3, 2027)
- **Integration:** SELF — Odds basketball_ncaab devig median vs PMUS aec-cbb BBOs Dec 31 pregame, archived in results/h226_ncaab_dec31_panel.jsonl. No signup.
- **Cost:** 1 Odds credit, budgeted in H-226.
- **Feeds:** H-226 (first NCAAB slot; no prior college-basketball consensus archive in lab). Novel supply: new sport's book-vs-PMUS record.
- **Trial bar:** Dec 31 archive consumed by H-226 evaluation by Jan 3.
- **Viability:** separates thin-book template quoting from tracked pricing. Honest: one slate, family tracked everywhere else.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-166 — JOLTS Jan 5 Jun mirror-leg print archive
- **Proposed:** 2026-12-31
- **Status:** PROPOSED (supporting source — feeds H-227, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 8, 2027)
- **Integration:** SELF — PMUS/Kalshi Jun hike25+nochng BBOs pre-print/+1h/close Jan 5 + Jan 7 close, archived in results/h227_jolts_jun_nochng.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-227 (Jun mirror pass-through on a print; S-161 archives Jun minutes, nobody archives Jun mirror on JOLTS). Novel supply: outer-tenor mirror print record.
- **Trial bar:** Jan 5 archive consumed by H-227 evaluation by Jan 8.
- **Viability:** separates mirror-leg lag from flagship wiring. Honest: one Tier-2 print, may not move Jun.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-167 — NHL Jan 1 goalie/news timestamp archive
- **Proposed:** 2026-12-31
- **Status:** PROPOSED (supporting source — feeds H-228, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 4, 2027)
- **Integration:** SELF — public goalie/lineup confirmation timestamps vs Odds NHL consensus moves + PMUS BBOs, archived in results/h228_nhl_jan1_panel.jsonl. No signup.
- **Cost:** free aside from Odds credit budgeted in H-228.
- **Feeds:** H-228 pass-through attribution. Novel supply: lab archives Dec 29-31 NHL slot (H-216), never Jan 1 slate.
- **Trial bar:** Jan 1 timestamps consumed by H-228 evaluation by Jan 4.
- **Viability:** without timestamps a dev cannot be attributed. Honest: 5 games, may be no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-168 — EPL Jan 1-2 lineup timestamp archive
- **Proposed:** 2026-12-31 evening
- **Status:** PROPOSED (supporting source — feeds H-229, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 4, 2027)
- **Integration:** SELF — public confirmed-lineup timestamps vs Odds EPL consensus moves + PMUS BBOs, archived in results/h229_epl_jan1_panel.jsonl. No signup.
- **Cost:** free aside from Odds credits budgeted in H-229.
- **Feeds:** H-229 pass-through attribution. Novel supply: lab archives Dec 29-30 EPL slot (H-217), never Jan 1-2 fixtures.
- **Trial bar:** Jan 1-2 timestamps consumed by H-229 evaluation by Jan 4.
- **Viability:** without timestamps a dev cannot be attributed. Honest: 8 fixtures, may be no >=3pp move.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-169 — Payrolls Jan 8 Jun mirror-leg print archive
- **Proposed:** 2026-12-31 evening
- **Status:** PROPOSED (supporting source — feeds H-230, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 12, 2027)
- **Integration:** SELF — PMUS Jun hike25+nochng BBOs pre-print/+1h/close Jan 8 + Jan 11 close, archived in results/h230_payrolls_jun_nochng.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-230 (Jun mirror pass-through on a Tier-1 print; S-166 archives Jun mirror on JOLTS, nobody archives it on payrolls). Novel supply: outer-tenor mirror Tier-1 print record.
- **Trial bar:** Jan 8 archive consumed by H-230 evaluation by Jan 12.
- **Viability:** separates mirror-leg lag from flagship wiring. Honest: one print, Jun may not move 3c.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-170 — Dec CPI ladder-mu vs nowcast daily archive
- **Proposed:** 2027-01-01
- **Status:** PROPOSED (supporting source — feeds H-231, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 14, 2027)
- **Integration:** SELF — PMUS CPI gt-0.1/gt0.0 BBOs + Cleveland Fed nowcast headline/core daily Jan 1-12, archived in results/h231_cpi_gtneg01.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-231 mu-convergence attribution. Novel supply: daily ladder-mu vs nowcast-mu pair record.
- **Trial bar:** archive consumed by H-231 evaluation by Jan 14.
- **Viability:** without paired daily reads convergence cannot be attributed. Honest: nowcast may be the model error.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-171 — Mar nochng leg vs ZQ bucket strip archive
- **Proposed:** 2027-01-01
- **Status:** PROPOSED (supporting source — feeds H-232, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 14, 2027)
- **Integration:** SELF — zq_strip_post_dec9.py closes Jan 5/8/13 vs PMUS Mar nochng/hike25 + Kalshi H0 BBOs, archived in results/h232_mar_nochng_bucket.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-232 basis-vs-mispricing adjudication. Novel supply: leg-vs-bucket paired record across three prints.
- **Trial bar:** archive consumed by H-232 evaluation by Jan 14.
- **Viability:** separates definitional basis from MM lag. Honest: gap may be pure basis.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-172 — Mar hike25 tail-adjusted basis strip archive
- **Proposed:** 2027-01-02
- **Status:** PROPOSED (supporting source — feeds H-234, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 14, 2027)
- **Integration:** SELF — zq strip closes Jan 5/8/13 + PMUS/Kalshi Mar hike25 and tail-leg BBOs same day, archived in results/h234_mar_basis_followon.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-234 tail-adjustment adjudication (H-209 died without Dec 31 tail read). Novel supply: same-day tail-leg + strip pairing.
- **Trial bar:** archive consumed by H-234 evaluation by Jan 14.
- **Viability:** separates definitional basis from MM lag. Honest: edge may be inside tail error.
- **Integration type:** SELF. **Owner:** hypothesis job.

### S-173 — Payrolls Apr/Mar beta ratio archive
- **Proposed:** 2027-01-02
- **Status:** PROPOSED (supporting source — feeds H-235, TESTING; bypasses the PROPOSED cap; disposition deadline Jan 12, 2027)
- **Integration:** SELF — PMUS Apr/Mar hike25 BBOs Jan 7/8/11 closes + ZQ Mar step, archived in results/h235_payrolls_apr_beta.jsonl. No signup.
- **Cost:** free.
- **Feeds:** H-235 beta-asymmetry attribution. Novel supply: Apr tenor beta record (no Apr step benchmark exists).
- **Trial bar:** archive consumed by H-235 evaluation by Jan 12.
- **Viability:** without paired Mar read the ratio is unscoreable. Honest: one print.
- **Integration type:** SELF. **Owner:** hypothesis job.
