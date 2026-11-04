# T-016 loop supervision plan (tonight only, live)

Vinny, 2026-11-03 23:16 PT: no 30-minute cron loop. Constant
monitoring with triggers, because the volatile moments are fast and
that is when mispricings emerge. The monitor is now a persistent
loop (`pair_watch.py --loop`, 30s polls). This file is the plan for
running and supervising it. **Nothing in this plan is installed or
started by the builder** -- install/start is a parent decision after
Vinny confirms the loop parameters.

## What runs

- `pair_watch.py --loop --live --interval 30 --heartbeat-min 30`
  - Every 30s: T-016 core read (MS + B45 + AK books), live fair,
    trigger decision, B45 triangulation.
  - Every 10th poll (~5 min): full screens -- ladder sum, control vs
    seats, MI/MT/NE re-check, T-003 PMUS screen, PMUS AK/MS race
    pairs, PMUS ladder legs.
  - On a trigger: re-verify on a FRESH read immediately before any
    (simulated) order. Never trade on a stale poll.
  - Idempotency: max 100 pairs TOTAL across the night (state file
    `results/pair_watch_state.json`), plus a re-arm rule (after a
    fire the sum must rise back above trigger+5c before the next
    fire). Never re-buy the same dip twice.
  - Guards at fire time: kill-switch file (`~/.kalshi/kill_switch`)
    and the daily realized-loss kill (max $10 / 10% of portfolio,
    from `results/live_trades.jsonl`). A present kill switch
    disables firing outright.
  - 429 / tunnel failure: pause polling with backoff (60s, doubling
    to a 300s cap), log it, never trade on stale data.
  - Logging: JSONL rows only for fires, near-misses (net >= 0c or
    sum within 5c of the trigger), errors, fills, and a heartbeat
    every 30 min -- NOT a row per poll. Stdout gets one compact line
    per poll (goes to the service journal).
- The script runs LIVE with `--live`: a re-verified trigger places
  BOTH legs via `live_trade.py --live --marketable --thesis T-016`.
  A "fill" in the loop is a REAL fill, recorded in
  `results/live_trades.jsonl`; the state file tracks the night cap
  and the re-arm rule.

## Install and start (parent only)

```
sudo cp scanner/pair_watch_loop.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now pair_watch_loop
```

Verify: `sudo systemctl status pair_watch_loop`,
`sudo journalctl -u pair_watch_loop -f`,
`tail -f scanner/results/pair_watch.jsonl`.

## Watchdog (belt and braces)

`pair_watchdog.py` checks every 5 min (cron, parent creates it):

```
*/5 * * * * /home/hatch/workspace/kalshi/.venv/bin/python /home/hatch/workspace/kalshi/scanner/pair_watchdog.py >> /home/hatch/workspace/kalshi/scanner/results/pair_watchdog.log 2>&1
```

It restarts the service if the state file is stale > 5 min or the
service is inactive, and logs the action. systemd `Restart=always`
covers crashes; the watchdog covers wedges (process alive, not
polling). Either one alone would probably suffice; both run because
tonight is the one night the loop matters.

If systemd is not feasible tonight (no sudo / unit install blocked),
the fallback is: `nohup python pair_watch.py --loop ... &` in a
screen/tmux session plus the same watchdog cron (it restarts via
`systemctl restart` when the service exists, and logs UNKNOWN
otherwise -- in the fallback case, restart the background process
by hand from the watchdog log alert).

## Stop (morning)

The T-016 hard window closes **2026-11-04 08:00 PT**. At close (or
when Vinny says stop):

```
sudo systemctl stop pair_watch_loop
sudo systemctl disable pair_watch_loop
```

Then delete the watchdog cron line. The state file and JSONL log
stay as the night's record; the thesis closes STALE if no trigger
fired, with a verdict note from the logged rows.

## What to watch for overnight

- A `fill` row in `pair_watch.jsonl` means the trigger fired,
  re-verified, and both legs were placed LIVE (check
  `results/live_trades.jsonl` for the orders).
- A `loop_429` row means Kalshi rate-limited the loop; the backoff
  handles it, but repeated 429s mean the poll rate should drop
  (restart with `--interval 60`).
- A `third_race_live` flag in a row means MI, MT, or NE went live
  again and the 2-variable triangulation is invalid -- the
  triangulation flags in that row are unreliable.
- A heartbeat row every 30 min proves the loop is alive; a gap
  means the watchdog should have fired -- check
  `results/pair_watchdog.log`.
