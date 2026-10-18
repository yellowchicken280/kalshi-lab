# kalshi-lab

Prediction-market experiments lab. Two venues (Kalshi, Polymarket US):
automated data collection, a hypothesis ledger for research, paper and
live trading with scored calibration.

- Repo: github.com/yellowchicken280/kalshi-lab (private)
- This vault lives inside it at `vault/` — portable agent context any AI
  agent can read (see `vault/README.md`).
- Primary agent's checkout: `~/workspace/kalshi`

## Structure that matters

- `scanner/methodology.md` — the rulebook: hypothesis lifecycle, thesis
  lifecycle, decision authority, risk rules. Read this before proposing
  any change to how the lab operates.
- `scanner/hypotheses.md` — research ledger
  (PROPOSED → TESTING → CONFIRMED / REJECTED / INCONCLUSIVE). Research
  only, never trades real money.
- `scanner/theses.md` — strategy ledger (IDEA → PAPER → ARMED → SCALED).
  The `LIVE-ARMED` section lists theses that may place new real-money
  entries (`T-001, T-002, T-005, T-008`), parsed directly by code
  (`second_opinion.py`); `HOLD-ONLY` (`T-007, T-009`) tracks existing
  positions managed strictly per exit/invalidation rules with no new
  entries.
- `scanner/thesis_watch_log.md` — extracted 2h watch append log (kept
  separate from `scanner/theses.md` so the strategy ledger stays clean);
  each 2h cycle runs the reusable `scanner/watch_batch.py` /
  `scanner/thesis_watch_reads.py --record`.
- `scanner/results/` — journals (`live_trades.jsonl`, `paper_trades.jsonl`,
  `pmus_trades.jsonl`), calibration ledger, watch logs. This is where
  current numbers live.
- The primary agent runs scheduled automation: a 2h thesis watch, a daily
  market scan, a daily hypothesis engine.

## Safety (non-negotiable)

- Hard guardrails: $5 max notional per order, 10 contracts per order,
  15 per ticker, $10/day realized-loss kill (`live_trade.py` uses -$15/day
  circuit breaker), kill switch.
- Realized P&L for daily loss limits is computed strictly from each
  harness's own trade journal (`live_trades.jsonl`, `paper_trades.jsonl`,
  `pmus_trades.jsonl`) rather than account-wide cash balance deltas, so
  personal trades on the same account never trip or mask harness limits
  (2026-10-17).
- Live trading only on theses listed `LIVE-ARMED` in `scanner/theses.md`.
- Never widen risk limits or touch the kill switch without Vincent.
- API keys live in the primary agent's secure storage. They are not in
  any repo, and no other agent should expect to have them.

## Standing decisions (digest, 2026-10-17)

- Execution is marketable-by-default (take liquidity); resting orders are
  allowed under a written quoting plan (fair-value source, spread policy,
  inventory cap, stale-quote cancels).
- Ambiguous calls resolve conservatively in the open — stay in paper,
  log the reasoning — rather than queuing silently.
- New venues and pair execution go live autonomously once the required
  infrastructure (harness, journal, guardrails, keys) exists.
- `LIVE-ARMED` means new live entries may fire (`T-001, T-002, T-005, T-008`;
  note `T-001` and `T-002` are deliberately armed with `Status: armed`
  despite zero prior triggers/paper history). `T-007` and `T-009` live
  under `HOLD-ONLY` per the 2026-10-12 red-team EXIT decisions (existing
  lots held and managed per exit rules; no new entries) (2026-10-17).
- Full detail lives in `scanner/methodology.md`; don't duplicate it here.
