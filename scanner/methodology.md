# Kalshi Lab Methodology

Operating methodology for the prediction-market experiments. Rigor scales
with dollars at risk. Adopted 2026-10-12.

## 0. Principles

1. **Pre-register decisions before data.** Write down what would confirm,
   reject, or kill an idea *before* running the numbers.
2. **Rigor scales with stakes.** A PROPOSED hypothesis costs nothing; a
   live dollar needs evidence.
3. **Kill fast, graduate deliberately.** Most ideas die; the process should
   make dying cheap and graduation meaningful.
4. **Every edge decays.** Track viability continuously. The market learning
   your trick is the default outcome, not a surprise.
5. **One ledger of truth.** hypotheses.md, theses.md, calibration.jsonl,
   the journals. If it isn't written down, it didn't happen.
6. **Vinny can override any gate.** He's the PM. The methodology advises;
   it doesn't veto him. Overrides get a note and still get scored.

## 1. Hypothesis lifecycle (research — no money)

PROPOSED → TESTING → CONFIRMED / REJECTED / INCONCLUSIVE

**PROPOSED requires:** mechanism (who misprices and why), falsifiable
metric + window + sample size, catalyst anchor 1–4 weeks out, credit cost
if any. Plus two new lines:
- *Pre-registered decision rule:* "CONFIRMED if ___, REJECTED if ___."
- *Base rate:* one sentence on how often this kind of edge is real.

**TESTING:** collect data per the registered plan. Progress notes only —
no verdict-shopping, no moving the goalposts mid-stream.

**Verdict bar:**
- CONFIRMED: pre-registered metric met at pre-registered sample size,
  effect in the predicted direction, AND economically meaningful. For
  trading-relevant claims that means ≥2c after realistic fees —
  statistical significance without economic significance doesn't graduate.
- REJECTED: adequate sample, effect absent or wrong-signed. Dead is dead;
  don't re-run the same test hoping for a different answer.
- INCONCLUSIVE: underpowered or confounded. May re-test with a *better
  design*, not by repeating the same test until it passes.
- Multiple comparisons: we run ~15 hypotheses at once; at p<0.05 expect
  ~1 false CONFIRMED by luck. A lone marginal CONFIRMED needs a big
  effect or an out-of-sample repeat before it becomes a thesis.

## 2. Thesis lifecycle (strategies — money)

IDEA → PAPER → ARMED → SCALED

**IDEA → PAPER:** written trigger rule (exact entry conditions),
invalidation rule (exact exit conditions), max size. A thesis without an
invalidation rule doesn't paper trade. (This is already our practice.)

**PAPER → ARMED** — all six must hold:
1. ≥10 paper trades on the exact trigger rule, or ≥20 trading days of
   signal data.
2. Net paper P&L positive after realistic fees (taker fees modeled on
   both legs wherever the strategy crosses the spread).
3. Concentration: no single trade >40% of total paper P&L.
4. Mechanism intact: the "why" hasn't been explained away.
5. Gemini red-team finds no fatal flaw (independent validator; verify
   its claims against code/data before acting).
6. Average edge ≥2x round-trip fee drag per trade (not a fee-margin
   artifact).

**ARMED:** live trading inside the hard guardrails ($5/order, 10/order,
15/ticker, $10/day loss kill, marketable only, kill switch). Every order
needs the thesis id; the thesis must be listed LIVE-ARMED.

**ARMED → SCALED:** not before calibration scores land (~November).
Sizing ramps on calibration evidence only (Brier/log-loss vs market,
realized edge per trade), phased, never on a calendar.

## 3. Viability monitoring (does the edge still exist?)

Every live thesis gets a monthly health check on four dials:

- **Trigger rate** (triggers/week, trend). Zero triggers in 4 weeks →
  auto-demote to WATCH. A dead trigger rate is the market telling you
  it learned. (This is where T-009 sits right now.)
- **Realized edge per trade** (rolling mean net P&L per live trade).
  ≤0 over the last 10 trades → pause new entries, review. Distinguish
  "no edge" from "bad luck" with the calibration data, not vibes.
- **Calibration drift.** Our fair's Brier score vs the market's, over
  time. If we no longer beat the market's implied probs, the model is
  stale — update it or demote.
- **Spread regime.** Median spread on traded legs vs the paper period.
  >2x wider → the edge may exist but be unharvestable. Demote to WATCH.

Demotion isn't death: WATCH theses keep their data pipelines. Re-arming
needs fresh evidence, not a re-vote.

## 4. Anti-overfitting rules

- Pre-registration (§1). No changing the metric after seeing the data;
  if the design must change, it becomes a NEW hypothesis.
- Backtest standard (2026-10-08): lookahead audit, realistic slippage,
  walk-forward, doubled-cost survival, multiple regimes, stress test.
  Small-money forward testing preferred over backtests.
- One dataset, one conclusion: don't test five variants on the same data
  and report the best.
- Independent validation: Gemini red-team before arming; the us-vs-Gemini
  scoreboard (gemini_disagreements.jsonl + calibration ledger) keeps
  score on who's right.
- Journal everything: paper_trades, live_trades, calibration,
  disagreements. The November review scores all of it.

## 5. Deliberately lightweight (what we DON'T do)

- No committee reviews. Vinny + the ledger + Gemini is the review.
- No formal power calculations for exploratory work; "adequate sample"
  is judged honestly at verdict time.
- No ban on intuition-led ideas. A hunch with a mechanism becomes a
  PROPOSED hypothesis like anything else — it just has to survive the
  same gates.
- Process never blocks a Vinny override (§0.6).
