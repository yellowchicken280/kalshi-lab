# Sprint mode — spec

Scheduled-event sprinting: be fast in a 30-minute window we prepared for all
week, not fast always. The watch stays 2-hourly; sprints are separate,
per-event runs with minute-level polling, pre-computed fair values, and
pre-written triggers. No new theses are invented during a sprint.

## Modes

- `measure` — collect data only, no orders. Used for hypothesis tests
  (H-009) and for dry-running the loop.
- `armed` — may place live orders against pre-computed fairs, inside all
  existing live guardrails plus the sprint limits below.

First sprint is always `measure` for a new event type.

## Sprint plan (written before the window, this is the "thesis" for the sprint)

Stored in `scanner/sprints/<SPR-NNN>.md`:

- event, window (PT), mode
- exact market tickers (resolved via `series_ticker=` probe at plan time)
- fair values per ticker, computed BEFORE the window, with source
- entry triggers: |fair − market| ≥ X¢ AND spread ≤ Y¢ (≤5¢ recommended
  for macro events) AND contra-side size ≥ order size at-or-better
- max contracts per order, max orders for the window
- invalidation / exit rules for any position opened
- kill scenarios: 2–3 things that break the plan and what we'd see
- fee math: expected taker fee per contract at these prices

A sprint plan requires the thesis it serves to be LIVE-ARMED (armed mode),
or a TESTING hypothesis (measure mode). No plan, no sprint.

## Sprint limits (on top of the coded live guardrails)

- max 3 orders per sprint window
- ≥5 min cooldown between orders (no double-firing on one quote)
- sprint stop-loss: halt sprint trading if sprint-window realized P&L < −$3
  (tighter than the $10/day kill; speed amplifies mistakes)
- IOC only: every sprint order is immediate-or-cancel. Nothing rests on the
  book, so there are no zombie fills during the cooldown.
- no-trade buffer: no new orders within 2 min before/after the scheduled
  release timestamp. That is the quote-pull and halt zone (MMs yank quotes
  30–90s before macro prints; Kalshi halts around major releases). Polling
  and measurement continue; only new entries are blocked.
- on any order API timeout or ambiguous response, re-read positions before
  the next trigger evaluation. Never assume flat.
- `--marketable` always: real book must show contra-side size, else refused
- kill switch gates sprints like everything else
- poll cadence 60s; quote reads go through prod (`live_trade.client()`;
  thin legs read empty on demo — see AGENTS.md)

## Worker loop (what the sprint run does)

1. At window start − 15 min: verify kill switch absent, keys present,
   tickers quotable. If not, abort and report.
2. Every 60s until window end:
   - `watch_quotes.py` on the sprint tickers
   - append one JSON line per poll to `results/sprint-<id>.jsonl`
     (timestamp, ticker, bid/ask/size/spread)
   - armed mode only: evaluate triggers in order; on fire, place via
     `live_trade.py --live --marketable --thesis T-NNN` within limits;
     on harness refusal, stop and report the refusal
   - check open sprint positions against invalidation; close if hit
3. End of window: final position/P&L summary, then exit.

Reports to chat ONLY on: order placed/filled/canceled, harness refusal,
realized P&L move ≥ $2, script error. Polls are silent (log file only).

## Scheduling

One `runonce` cron per sprint, `at` = window start − 15 min,
`flexible_time: false`, timeout covering the window. The full sprint plan
goes in the job body. Created when the plan is approved, not before.

Known limitation: a sprint worker is best-effort. If the VM is replaced
mid-window, the sprint dies; the regular 2h watch still manages positions.
Sprint windows are short enough that this is acceptable.

## Relationship to existing infra

- Unchanged: `live_trade.py` guardrails, `theses.md` LIVE-ARMED gate,
  2h thesis watch, calibration snapshots.
- `catalysts.md` remains the source of sprint candidates; the daily
  hypothesis cron may propose sprint plans, but installing a sprint run
  needs approval per plan (armed mode) until the pattern is proven.
- Measure-mode sprints feed hypotheses (H-008/H-009 style data collection).

## SPR-001 (proposed): FOMC minutes, 2026-10-07

- mode: measure (H-009 data collection; no orders possible)
- window: 10:45am–1:00pm PT (release 11:00am PT / 2:00pm ET)
- tickers: KXFEDDECISION-26OCT legs (resolve exact tickers at install)
- worker: 60s Kalshi snapshots to results/sprint-SPR-001.jsonl;
  FedWatch reference points captured separately (11:00/11:15/12:00/13:00)
- success: a minute-by-minute repricing path showing when/how fast
  Kalshi moved after the minutes
