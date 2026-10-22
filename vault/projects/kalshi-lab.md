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
  The LIVE-ARMED section lists what may trade real money.
- `scanner/results/` — journals (`live_trades.jsonl`, `paper_trades.jsonl`),
  calibration ledger, watch logs. This is where current numbers live.
- The primary agent runs scheduled automation: a 2h thesis watch, a daily
  market scan, a daily hypothesis engine.

## Safety (non-negotiable)

- Hard guardrails: $5 max notional per order, 10 contracts per order,
  15 per ticker, $10/day realized-loss kill, kill switch.
- Live trading only on theses listed LIVE-ARMED in `scanner/theses.md`.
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
- Arming (2026-10-17): the LIVE-ARMED list in theses.md is the single
  source of truth — `live_trade.check_thesis()` parses it to gate every
  live order, and `second_opinion.py` imports that same function (never
  hardcode the list). T-001/T-002 Status fixed research→armed (neither
  has fired yet, so no paper history behind the arming). T-007/T-009 are
  annotated NO NEW ENTRIES per the 2026-10-12 EXIT standing decision but
  STAY listed — check_thesis() gates exits too, so delisting them would
  trap the open positions (+5 T0.3/-5 T0.4, +5 29FEB01-T1.5). No-new-entry
  is enforced at the watch layer by the standing decision.
- Full detail lives in `scanner/methodology.md`; don't duplicate it here.
- Market existence (2026-10-22): never claim a market does not exist
  from a hand-built registry or a search endpoint. `scanner/market_index.py`
  fully enumerates both venues (Kalshi /series + /events sweep; PMUS
  gateway /v1/events) into `scanner/results/market_index.json` (~220k
  markets, refreshed daily); `scanner/market_find.py` is the sanctioned
  existence check — a miss reads "NOT FOUND in index as of <ts>", never
  "does not exist". Case study: PMUS lists the full Senate seats ladder
  (event 59842) that the 13-pair T-003 registry never saw. Blind spot:
  Kalshi KXMV* parlays do not flow through /events; only direct ticker
  reads settle those.
- Cross-venue trades (2026-10-22): verify settlement-rules equivalence
  BEFORE entry, not after. T-012 exited (−27c) when a skeptic audit
  found Kalshi settles Senate seats as held on 2027-02-01 while
  Polymarket uses as-elected attribution; the assumed-identical
  contracts diverged in a plausible tail, and the "structural" price
  gap was a 2-day spike (45d mean −0.7c).
