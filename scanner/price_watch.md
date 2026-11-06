# price_watch.md — Hibernation-mode price-move watcher

Status: LIVE on GCP since 2026-11-05 23:32 UTC (kalshi-egress-1, direct CA egress, no tunnel). The lab-VM copy is RETIRED (service stopped, watchdog cron deleted 2026-11-05); the lab-VM results/price_watch.jsonl is frozen at 2026-11-05 23:24 UTC — the live log is /home/hatch/kalshi/scanner/results/price_watch.jsonl on the GCP VM. Do NOT alert on the lab-VM log being stale; check the GCP service instead.
Read-only: the watcher NEVER places, modifies, or cancels an order.
It evaluates and logs. Any trade goes through the existing
`live_trade.py` harness if a thesis is armed.

## Why

Vinny, 2026-11-05: "the two hour watch is too passive. is it
possible that there is a hibernation mode and the moment there is
price movement the program is activated." The 2h thesis watch reads
on a fixed clock; the H-069/H-070/H-071 hypotheses are all
component-to-aggregate tests whose signal lives in a volatility
window (a race leg moving, a CPI print, a Fed release). A fixed
clock can miss the window entirely. This watcher hibernates on
cheap 60s polls and wakes only when a watched leg actually moves.

## Design

`price_watch.py` (one reusable file; no per-run scripts). A loop
(`--loop`) that:

1. Polls every 60s. Each poll reads ONLY the watchlist orderbooks
   via `live_trade.client()` (prod, CA egress) — 15 books, ~15
   reads per poll, no writes, no orders.
2. Parses orderbook_fp the standard way: `yes_dollars` /
   `no_dollars` are YES/NO BIDS ascending (best bid = LAST);
   YES ask = 1 - best NO bid; mid = (best YES bid + YES ask)/2.
3. Compares each leg's mid to its last-seen mid. If a leg moves
   >= its wake threshold (default 2c), it logs a WAKE event
   (ticker, old/new mid, move) to `results/price_watch.jsonl`
   and runs the full evaluation for the affected hypothesis.
4. If nothing moves, it logs only a 30-min HEARTBEAT row.
   No chat output from the watcher itself.
5. State (last-seen mids, uncomputable legs, poll count) is kept
   in `results/price_watch_state.json`, atomically written.

## Watchlist (`price_watch_config.json`)

15 legs across the three hypotheses. Wake threshold 2c;
CONFIRM bar 5c for all three.

| Hypothesis | Legs | Wake | Confirm bar |
|---|---|---|---|
| H-069 (race -> seats ladder) | SENATEMS-26-R/D, SENATEAK-26-R/D, RSENATESEATS-27-B45/E45/E46 | 2c | \|B45 dev\| >= 5c for 2 reads in a vol window |
| H-070 (CPI print -> Dec hike) | KXCPI-26OCT-T0.1..T0.4, KXFEDDECISION-26DEC-H25/H0 | 2c | \|dKalshi\| < 50% of \|dFedWatch\| while \|dFedWatch\| >= 5c, or opposite signs |
| H-071 (Jan leg lags Dec on a release) | KXFEDDECISION-26DEC-H25, -27JAN-H25, -27MAR-H25 | 2c | Jan beta < 0.3 on 2 releases while Dec moves >= 5c |

Evaluation rows go to the hypothesis's own results file:
`results/h69_race_seats.jsonl`, `results/h70_cpi_fed_baseline.jsonl`,
`results/h71_fed_term.jsonl`.

Evaluation details:
- H-069: race-implied joint vs ladder legs. P(red) from the R leg,
  P(blue) from the D leg directly (the R+D sum is 99.95-100.3c,
  the over-round); P(0 reds) = ak_blue * ms_blue, P(2) =
  ak_red * ms_red, P(1) = the two mixed terms. A rho=0.3
  sensitivity is reported alongside (Frechet-clamped). The vol
  window is the race leg moving; the AP/DDHQ call LAGS Kalshi
  and is only the settlement confirmation (Vinny, 2026-11-05).
- H-070: dKalshi (Dec H25 mid vs the FIXED Nov 5 config baseline
  66.5c, not last-seen) vs dFedWatch (the FedWatch fallback row
  from `fedwatch_fallback.py` -- the fallback cache only; NO
  direct CME pull is retried, because CME Akamai 403s on every lab
  egress). The CPI ladder legs (T0.1-T0.4) are included in the row
  (mid + delta vs baseline) when quotable. On the first poll there
  is no dKalshi yet, so the row is a baseline (no_signal).
- H-071: Jan-on-Dec beta = d_jan / d_dec when |d_dec| >= 1c;
  also Mar-on-Dec. Null beta when Dec has not moved.

## Fail-closed rules

- Egress tunnel down (SOCKS probe fails): log an ERROR row and
  back off 60s, doubling to 300s. Do NOT crash-loop. The loop
  resumes on its own when the tunnel is back. No prod read ever
  happens without a VERIFIED egress route: an `egress_ok` flag
  starts False, is cleared on any RuntimeError and while the
  kill switch is present, and is set True only by a successful
  `ensure_egress()` call; every poll waits for it (including
  the first poll after the kill switch clears).
- Kill switch present (`~/.kalshi/kill_switch`): hibernate.
  The loop stays alive but skips all reads and sleeps; removing
  the switch resumes watching without a restart.
- One-sided / crossed / dead book: that leg is UNCOMPUTABLE.
  Logged, skipped; its hypotheses are not evaluated that poll.
  A price is never invented. A crossed book raises inside the
  parser (no "crossed" flag for callers to check).
- A failed evaluation is retried via a pending set, not by
  re-firing the wake. When a hypothesis fails (a required leg
  is Unquotable), it goes into `state["pending"]` and is
  re-attempted on every subsequent poll with fresh books until
  it succeeds. The wake anchor moves when the wake fires (so a
  succeeded sibling hypothesis is never evaluated twice -- Dec
  H25 feeds both H-070 and H-071). The failure is logged only
  when the hypothesis first becomes pending, so a stuck leg
  does not spam the log every 60s.
- A 429 (Kalshi rate limit): stop polling for that round and
  back off 60s (then 120s, 240s, capped at 300s). Never retry
  inside the same poll.
- A poll-level error (client build failure, network exception):
  log an ERROR row and back off. The loop never exits on an
  error; it exits only on max_polls (test mode) or SIGTERM.
- Per-leg orderbook errors are caught individually; one bad leg
  does not fail the poll.
- On 429 during an evaluation read, the whole evaluation is
  aborted (the books are from mixed times) rather than logged
  with stale legs.
- The config file is validated at startup (unknown hypotheses,
  missing tickers, non-positive thresholds all fail fast).

## Transport: polling, not websocket

Kalshi DOES offer a native WebSocket feed for market data
(verified 2026-11-05 against the official docs, docs.kalshi.com,
last updated 2026-09-23): `wss://api.elections.kalshi.com/trade-api/ws/v2`
(prod; recommended host
`wss://external-api-ws.kalshi.com/trade-api/ws/v2`), with public
channels `ticker`, `trade`, `market_lifecycle_v2` and private
channels `orderbook_delta`, `fill`, `market_positions`. The
handshake requires authentication with the same KALSHI-ACCESS-*
headers (RSA-PSS signed) even for public market-data channels,
and `orderbook_delta` carries deltas (with a sequence number,
so a gap means a re-sync is required) rather than a full book.

The build still uses REST polling, for three reasons:
1. A signed WS handshake through the CA SOCKS tunnel, plus
   reconnect / sequence-gap / re-sync handling, is a separate
   build with new failure modes. The watcher must be
   fail-closed and boring; a WS client that silently drops a
   delta is worse than a poller that misses a minute.
2. Latency is not the binding constraint. The watchlist books
   move on news/event timescales, and every H-069/H-070/H-071
   verdict bar is a 2h-scale move (a 5c gap persisting 2 reads,
   a beta over 2 releases). 60s polling beats the verdict bars
   by ~120x.
3. Cost is trivial: 15 orderbook reads per minute is ~900
   reads/hour, well inside the API budget (and far below the
   2h watch's burst reads).

The WS feed is the documented follow-up transport if a future
hypothesis needs sub-minute latency (e.g. a live-game leg). The
subscription shape is: authenticate, subscribe to
`orderbook_delta` (or `ticker` for mid-only) per market ticker,
track the sequence number, re-sync the full book on any gap.

## Start / stop

Install the service (parent decision only -- the builder does
not start it):

    sudo cp scanner/price_watch_loop.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now price_watch_loop

Verify:

    sudo systemctl status price_watch_loop
    sudo journalctl -u price_watch_loop -f
    tail -f ~/workspace/kalshi/scanner/results/price_watch.jsonl

Stop (when the H-069/H-070/H-071 windows close, or on Vinny's call):

    sudo systemctl stop price_watch_loop
    sudo systemctl disable price_watch_loop

Manual (no systemd), for testing:

    cd ~/workspace/kalshi/scanner
    ../.venv/bin/python price_watch.py --selftest   # pure-function tests, no network
    ../.venv/bin/python price_watch.py --once      # one poll + force-evaluate all three, then exit
    ../.venv/bin/python price_watch.py --loop --max-polls 3 --interval 5   # short loop test
    ../.venv/bin/python price_watch.py --loop      # hibernation loop (60s polls, 30-min heartbeat)

`--once` does NOT save state (it is a check mode; it must not
clobber a running loop's last-seen mids). It does append
evaluation rows to the hypothesis files.

## Watchdog (VM-replacement survival)

The VM is replaced frequently and /etc is wiped, so the service
must be reinstalled by a watchdog cron, the same pattern as
pair_watch. The parent wires the cron; this is the pattern to
use (model on the pair_watch watchdog):

- Cron every 5 min, running a small shell script that checks
  whether `price_watch_loop.service` is active; if not, it
  reinstalls the unit from `scanner/price_watch_loop.service`,
  reloads systemd, and starts it. The script must be idempotent
  (a no-op when the service is already running) and must log
  its actions to `results/price_watch_watchdog.log`.
- The service itself has `Restart=always`, so systemd covers
  crashes; the watchdog covers the VM-replacement case where
  the unit file itself is gone.
- The watchdog must NOT clear a kill-switch hibernation: a
  hibernating watcher (kill switch present) is healthy, not
  broken. The watchdog checks the service state, not the log
  freshness, for that reason. (A stale-log alert is a separate
  concern; the 30-min heartbeat row is the freshness signal
  for a human or a monitor to check.)

## Selftest (2026-11-05, before start)

- `--selftest`: 18/18 PASS, exit 0. Covers: orderbook parse
  (two-sided, one-sided-raises, no-NO-bids-raises,
  crossed-raises), mid calc + float rounding (an exact 2.0c move
  must not read as 1.9999999999999929), the H-069 dev on the Nov
  5 baseline (B45 -2.29c, E45 -0.35c, E46 +1.34c, signal
  between_bars), the H-069 rho sensitivity (93.14c) and Frechet
  clamp, the anchor behavior (a 1.5c/poll drift accumulates and
  wakes on the 3rd poll at +3.0c; the anchor does not reset on a
  quiet poll), the pending mechanism (a wake whose evaluation
  fails goes to pending, the anchor still moves so no duplicate
  wake fires, and the retry succeeds with no duplicate rows
  when the leg recovers), config validation (rejects unknown
  hypotheses and non-positive wake_c), the H-071 beta-confirm
  rule, and the config watchlist (15 unique tickers). The
  selftest writes only to temp files (no real results files
  touched).
- `--once` (live, 2026-11-05 ~10:45 PT): 14/15 quotable,
  3 evals attempted, 0 errors, exit 0. E46 was one-sided (no YES
  bids) -- correctly UNCOMPUTABLE, so H-069 was skipped; H-070
  and H-071 evaluated. H-070: Dec H25 66.5, FedWatch 82.7%
  (2026-11-04 row), d_kalshi 0.0c, CPI ladder T0.1 94.0 / T0.2
  58.5 / T0.3 15.0 / T0.4 1.5, no_signal. H-071: Dec 66.5, Jan
  22.5, Mar 48.0, betas null, no_signal. Exactly one row per
  evaluated hypothesis (no double-append). `--once` writes no
  WAKE rows and touches no state.
- Wake-path test (2026-11-05 ~10:46 PT): seeded the state
  file with B45 last-seen 85.0c, ran `--loop --max-polls 1`.
  Result: WAKE row (B45 85.0 -> 93.0, +8.0c, H-069), E46
  UNCOMPUTABLE row, H-069 eval correctly SKIPPED (missing E46),
  HEARTBEAT row, exit 0, loop exited in ~5s (no 60s sleep after
  the final poll). The B45 anchor MOVED to 93.0c in the state
  file (the anchor moves on the wake even when the eval fails)
  and H-069 went into `pending`, so the retry happens from
  pending on the next poll -- no duplicate WAKE row and no
  duplicate evaluation row for any sibling hypothesis. The
  seeded state and the test WAKE rows were deleted after the
  test; the deployed loop starts fresh (first poll sets
  baselines, no wake). The h69/h70/h71 eval rows from the live
  --once runs were kept (real reads).
- Note: between the H-069 day-1 read (~10:00 PT, B45 90.0c,
  dev -2.29c) and the --once reads (~10:23 PT, B45 92.0c,
  dev -0.63c), the ladder closed most of the gap toward the
  race-implied value. The watcher is reading live books
  correctly.
- Argon review (gemini-4-argon, 2026-11-05): four review rounds.
  v1 BLOCKER (4 blockers), v2 BLOCKER (4 more blockers, incl. a
  truncated-diff artifact), v3 BLOCKER (3 blockers), v4 MINOR
  (no blockers in either half -- price_watch.py reviewed alone,
  config + service + doc reviewed alone, because the full diff
  exceeds review_code.py's 60,000-char truncation). Every
  BLOCKER was fixed and verified against the code and live data
  before the next round. The one v3 BLOCKER not changed was
  `User=root` in the service file: there is no `hatch` user on
  this VM (`id hatch` -> no such user) and every lab process
  runs as root, so root is required, not a shortcut. Review
  transcripts in gemini_logs/ (price-watch-v1/v2/v3/v4-py/
  v4-rest-codereview.md).
