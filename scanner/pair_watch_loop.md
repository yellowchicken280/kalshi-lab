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

## Halt (partial fill)

If one leg fills and the other is refused, the loop FIRST re-attempts
the missing leg at the FRESH executable price (new re-verify + order),
as long as the net edge at that price still clears the bar (>= 2c).
Only halt when the edge is actually gone (net < bar), the book is
one-sided/crossed/unreadable, or a non-price guard trips (kill
switch, sizing, etc.). A few cents of slippage on a hedge leg is NOT
a halt reason -- do not halt over a small move; completing the hedge
is the default, not a decision to queue to Vinny. (Vinny, 2026-11-04
07:58: "u shoulda have bought it right away even tho the current
sum at the time was only 2c higher, be more flexible." The 02:06
refusal halted on a B45 move 59c -> 65c while the net edge was still
~+9c; waiting 5.5h for his call cost real money -- B45 65c -> 88c,
MS 17c -> 8c. The halt rule as first written was too rigid.)

Once halted, only the PARENT clears the halt, after Vinny decides
what to do with the naked leg (complete the hedge / exit it / leave
it). The thesis watch and the watchdog must NEVER clear a halt on
their own, and must never place an order to complete a refused leg
except through the re-attempt rule above. (2026-11-04 03:12 watch
run cleared the 02:06 halt on its own and re-halted ~1 min later;
no orders fired, but the clear itself was the error.)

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
