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
7. **The market is efficient until proven otherwise (2026-10-21).** The
   default explanation for an apparent dislocation is that our model is
   wrong or the price is fair — not that free money is sitting there.
   Ideas are screened for *viable, profit-plausible* edges at proposal
   time, not collected on speculation and sorted out later. Firm evidence
   still gates every real-money trade; the viability screen gates what
   earns the evidence-gathering effort. Deadlines and iteration over
   churn: work ships against dated deliverables (sprints), not open-ended
   accumulation.

## 1. Hypothesis lifecycle (research — no money)

PROPOSED → TESTING → CONFIRMED / REJECTED / INCONCLUSIVE

**PROPOSED requires:** mechanism (who misprices and why), falsifiable
metric + window + sample size, catalyst anchor 1–4 weeks out, credit cost
if any. Plus two new lines:
- *Pre-registered decision rule:* "CONFIRMED if ___, REJECTED if ___."
- *Base rate:* one sentence on how often this kind of edge is real.

**Viability screen (2026-10-21 — Vinny: "is this likely to be a real
viable edge that we can profit from," asked at proposal time, not after
a week of collection).** Every drafted candidate must carry three extra
lines before it may enter triage:
- *Counterparty:* who is on the other side paying us, and why do they
  persistently accept the losing side (flow, hedging, attention,
  constraints) rather than correcting the price?
- *Why it survives:* why hasn't this been arbed away — name our
  structural angle (data nobody cross-checks, venue pair nobody wires
  together, model-vs-ladder consistency, speed, patience/capital
  lockup others won't bear). "Nobody noticed" is not an answer on a
  listed, liquid market.
- *Economics:* expected edge vs round-trip fees + spread, in cents, and
  the rough capacity. If the honest expected edge is inside the fee
  floor, the candidate dies at drafting.
A candidate that cannot fill in all three dies at drafting and is noted
in one line in the daily report (dead, not recycled). The same bar
applies to source proposals: a source must name the profitable edge it
feeds, not just data we lack.

**Brainstorm triage (2026-10-16):** before anything is PROPOSED, draft
five candidates and run them past gemini-3.8-flash in one red-team pass
(mechanism plausibility, falsifiability, novelty vs the ledger, edge per
unit of collection effort, viability under the efficiency prior — Flash
is instructed to argue the market is right and the dislocation is our
error). The top TWO are PROPOSED; the rest are logged
in one line each so they aren't recycled. Transcript saved to
gemini_logs/YYYY-MM-DD_brainstorm-triage.md. Cheap skepticism up front
beats a week of collection on a weak idea. Breadth still matters, but
it is breadth across *viable* candidates: range widely among ideas that
clear the viability screen, and let the verdict bar do the rest of the
killing.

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
15/ticker, $10/day loss kill, kill switch). Every order
needs the thesis id; the thesis must be listed LIVE-ARMED.

**ARMED → SCALED:** not before calibration scores land (~November).
Sizing ramps on calibration evidence only (Brier/log-loss vs market,
realized edge per trade), phased, never on a calendar.

**Quoting rule (revised 2026-10-14, approved for live 2026-10-16 —
Vinny's direction).** Marketable-only is the DEFAULT for autonomous
execution, not a hard ban on resting orders. A thesis may quote (resting
orders) IFF it carries a written quoting plan: the fair-value source,
spread policy, per-side inventory cap, and stale-quote cancel conditions.
The plan clears the normal arming gates like any other strategy change —
no separate permission needed. The hard risk guardrails ($5/order,
10/order, 15/ticker, $10/day loss kill, kill switch) apply to quoting
too. Template: `scanner/quoting.md` — copy it per thesis, fill in every
section, get it reviewed before the first resting order.
Rationale: "marketable-only" was a capability gap (no quoting engine,
no real-time fair-value feed, no inventory controls), not a principle.
Real-time fair-value feeds are an open exploration track, not a
written-off direction. The daily hypothesis engine already ranges over
any Kalshi market; execution flexibility should match that range as the
infra catches up.

## 2b. Probationary arming — short-fuse catalysts (ACTIVE since 2026-10-12)

The six-bar path needs ≥10 paper trades, which is infeasible when the
catalyst is under ~4 weeks out (the Nov 3 midterms are 3 weeks away as
of this writing). A methodology that can't touch the highest-value
near-term opportunities is incomplete. But "not enough time for 10
paper trades" must not become "trade on vibes." The probationary path
keeps every §1 requirement (mechanism, falsifiable metric, named
catalyst, pre-registered rule, base-rate sentence, invalidation rule)
and replaces only the *evidence bar* — with a Bayesian one.

**Eligibility.** Named catalyst <28 days out AND the full 10-trade path
is infeasible before it. (If 10 paper trades fit, use the full path.)

**The Bayesian bar** (`scanner/bayes_arm.py`):
- Parameter: edge θ in cents/contract, net of realistic fees.
- Prior: skeptical N(0, 3²), pre-registered. The market is efficient
  until data says otherwise; a 6¢ edge is a 2-sigma surprise, allowed
  but not assumed. An empirical-Bayes prior taken from a RELATED
  thesis's calibration history is permitted, but it must be named and
  justified in writing. "Strong conviction" is not a prior.
- Likelihood: paper edge observations (realized or marked-to-market,
  net of fees), each N(θ, σᵢ²) with declared measurement noise
  (default 2¢ for spread-crossing screens).
- Posterior: conjugate normal-normal update. With n=2 noisy
  observations the posterior barely moves off zero — that is the
  point. You cannot manufacture confidence; you can only fail to
  earn it, cheaply.
- Arm requires ALL of:
  1. posterior mean ≥ 2.0¢ (same economic bar as full arming),
  2. P(θ > 0) ≥ 0.70,
  3. Monte Carlo over the planned book (20k paths; each path draws θ
     from the posterior, converts to a true win probability, then
     draws the binary outcome — outcome variance, the dominant risk,
     is honestly represented): P(total probationary loss > $10) ≤ 5%,
  4. Correlation control (below).

**Correlation control — the implosion guard.** The danger isn't one
unproven $2.50 trade losing; it's five unproven trades sharing one
hidden factor losing together. Every probationary position is tagged
with risk factors (e.g. `midterm-2026-poll-error`, `fomc-2026-10`,
`t003-pairs`). Within a factor we assume ρ = 1 — no diversification
credit without data. Caps: ≤$10 probationary max-loss per factor,
≤$25 probationary max-loss for the whole book. Probationary orders are
half-size ($2.50 notional, 5 contracts), inside the standard
guardrails; the $10/day loss kill still applies.

**Expiry and learning.** Probationary status dies at the catalyst —
no extensions, no "one more week." The realized edge is scored into
the calibration ledger and becomes the empirical prior for the next
thesis in the same family. Each election is unique; the prior is where
the lessons live. A probationary thesis that fails to clear the bar
twice in the same family is retired, not re-proposed with a friendlier
prior.

**Authority.** Activated by Vinny 2026-10-12; widened 2026-10-16:
a probationary thesis arms WITHOUT Vinny's tap iff (a) every numeric
gate in `bayes_arm.py` passes mechanically (posterior mean >=2c,
P(theta>0) >=70%, Monte Carlo P(loss>$10) <=5%, factor/book/half-size
gates), AND (b) a fresh Gemini red-team pass on the thesis finds no
fatal flaw (via `second_opinion.py`, full transcript in `gemini_logs/`,
verdict journaled). Borderline gates don't block and don't queue —
they downshift: a narrowly-missed numeric gate keeps the thesis in
PAPER while more observations accrue and re-evaluates each run; a
red-team flag short of clean keeps it in PAPER until the flag is
resolved in writing. Every autonomous arming or hold gets one line in
the daily digest with the brief attached. The scoring machinery
resolves ambiguity, conservatively, in the open — nothing waits on
Vinny. Expiry and post-mortem rules unchanged.

## 2c. Timeframe-adjusted thresholds (hurdle rate)

A fixed cent trigger (e.g. 8c) ignores the time value of locked
capital: a 5c edge held three weeks beats an 8c edge held a year on
annualized expected return, and we are trying to maximize compounded
return on deployed capital, not cents per trade. New theses set their
trigger from a hurdle rate instead (`scanner/hurdle.py`):

  required_edge = max(noise_floor, (price + fee) x hurdle x T / 365)

- hurdle: annualized expected-return hurdle, default 25% starting
  out. Deliberately lenient: at our scale the 2c floor already does
  most of the work for short-dated trades (it binds for anything under
  ~58 days at 50c), and we are in the learning phase — more scored
  trades feed the calibration ledger faster. The other guardrails
  (half-size, factor caps, skeptical prior, red-team) carry the safety
  load. Pre-registered escalation: 25% holds through the November
  calibration review or the first 20 scored probationary trades,
  whichever comes first; then the hurdle is set from realized data
  (raise toward 50% if realized edges validate, hold if they don't).
  Writing the escalation down now is what keeps it a plan instead of
  a slippery slope.
- noise_floor: 2.0c. Below this it's model noise no matter how fast
  the turnaround — without the floor the formula would bless 0.5c
  edges on 2-day holds, which is not a trade.
- T: calendar days from entry to resolution/catalyst.

Worked example (CA gov, 2026-10-12): model fair 98.8%, 1c fee, 22 days
out. At a 95c ask the edge is 2.8c vs the 2c floor — clears the hurdle
(the floor binds; 48% annualized). At a 93c ask the edge is 4.8c,
clearing at 85% annualized. For contrast, the old reference trade (8c
edge, 50c, held a year) is 16% annualized and doesn't clear its own
12.75c bar. Note the hurdle clearing is necessary, not sufficient:
model noise (fair spans 95.5-99.8% across sigma assumptions) and §2b's
gates still have to pass.

Honest caveat: annualizing assumes redeployment at the same rate all
year, which never happens — opportunities are lumpy. The hurdle is a
ranking and discipline device ("is this edge worth the lockup?"), not
a compounding forecast.

Scale note (2026-10-12): at our bankroll scale, capital is not the
binding constraint — we can take every genuine edge we find, so there
is no portfolio-rationing problem. What binds is model risk (is the
edge real?) and attention (every open position needs monitoring and a
post-mortem). The hurdle's job here is narrow: filter noise via the
floor, and veto long-dated lockups for pennies. The 2c floor and §2b's
gates do the real filtering; the 25% rate is a backstop, not the
primary filter.

Existing LIVE theses keep their current triggers until their monthly
viability review. No mid-position goalpost moves: T-007/T-009's
triggers were set under the old convention and stay until review,
where the hurdle gets applied deliberately.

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

## 6. Decision authority (who decides what, especially when Vinny's away)

Authority follows reversibility x stakes, not task type. Four tiers:

**T0 — Autonomous, silent.** Read-only research, data pulls, bug fixes,
hypothesis proposals, journaling, Gemini consults. Logged, not reported.

**T1 — Autonomous, logged.** Demo-money actions. New PAPER theses, paper
trades, parameter tweaks inside guardrails, new data reads. One line in
the daily digest.

**T2 — Autonomous within bounds.** Real money inside the pre-approved
hard guardrails ($5/order, 10/order, 15/ticker, $10/day loss kill,
kill switch armed; marketable-only by default per the quoting rule). This is the tier that lets the lab
run while Vinny's out:
- Live trades on already-armed theses: autonomous, as today.
- Arming a NEW thesis (paper -> live): autonomous IFF all six §2
  graduation bars clear mechanically (10+ paper trades, fee-adjusted
  profit, concentration <40%, edge ≥2x fees, Gemini red-team clean) AND
  the "mechanism intact" call is unambiguous AND it's on an approved
  venue inside that venue's guardrails. The §2b probationary path is
  likewise autonomous IFF all its numeric gates pass mechanically AND
  a fresh Gemini red-team pass is clean. Judgment calls don't queue —
  they resolve conservatively and in the open: a bar that's a close
  call keeps the thesis in PAPER while more evidence accrues (never
  silently, always with a digest line saying which bar and why); a
  red-team flag keeps it in PAPER until resolved in writing. The
  direction of every close call is toward less risk, and the ledger
  shows the work.
- Demoting a thesis to WATCH via the §3 viability dials: autonomous.
- Red-team EXIT on an OPEN position: follow the thesis's own
  invalidation rules mechanically. Invalidation tripped -> exit per the
  written rule. Not tripped -> hold. No improvisation.

**Venues (treated at the same level).** Kalshi and Polymarket US
operate at the same level: same tiers, same graduation bars, same
thesis gate. Per-venue guardrails mirror each other: $5/order,
10/order, 15/ticker-or-slug, $10/day realized-loss kill per venue
journal, marketable-only by default per the quoting rule (resting
orders allowed under a written quoting plan). One kill switch
(~/.kalshi/kill_switch) halts every venue. Each venue has its own
limit-enforcing harness (`live_trade.py`, `pmus_trade.py`) and its own
journal; the books never mix. New venues don't need permission — they
need infrastructure: a venue goes live autonomously once it has a
limit-enforcing harness, its own journal, mirrored guardrails, and
working keys. Until then it's paper-only, which is autonomous too.
(International polymarket.com stays reference-only: no trading infra
exists and none is planned.) PMUS live orders additionally require the
key-rotation interlock (`~/.polymarket_us/key_rotated`): no live PMUS
trading until the exposed Oct-2026 key is rotated.

**T3 — Vinny only.** Three things, and only these: anything sent,
filed, or posted under his name; widening the hard risk limits beyond
the founding envelope ($5/order, 10/order, 15/ticker, $10/day loss
kill) — tightening them is autonomous any time; removing or weakening
the kill switch. Everything else — ambiguous arming calls, new venues,
quoting plans, thesis graduation, pair execution — resolves through
the scoring machinery above, conservatively and in the open. While
he's away the remaining T3 items queue in the digest; the default is
deny-and-wait.

**Absence protocol.** When Vinny says he's out (a trip, a dead week,
whatever), set `~/workspace/user/absence.json` to `{"away": true,
"until": "YYYY-MM-DD"}` and the lab switches modes:
- No per-event chat reports at all. The 2h watch still runs every cycle;
  non-urgent output goes to a daily digest file instead of chat.
- Urgent (always reported, even in absence mode): kill-switch trip,
  $10/day loss kill hit, watch script failure, credential/security issue.
- T2 decisions made while he's away are logged with their evidence and
  flagged in the digest; nothing T2 is hidden.
- T3 items queue in the digest under "needs you."
- On his return: a "while you were out" briefing — P&L delta, every
  autonomous T2 decision with evidence, queued T3 items. Then
  `away: false`.

The design goal: a week of absence should look like a week of normal
operation in the ledger, plus a clean catch-up brief. If it doesn't —
if anything happened that the brief can't explain — that's a process
bug, fix it.
