# Mechanism Library

One entry per live or confirmed mechanism in the lab: the mechanism
statement, its origin hypothesis, the evidence so far, the
generalization slots it opens (each marked tested or untested), and
the falsification condition that kills it. Built from
`scanner/learnings.md` and ranked by `scanner/family_scoreboard.md`
(families ranked by theses graduated, then confirm rate).

Read this before drafting a new candidate. The first place to look for
the next pitch is a generalization slot marked **untested** under a
live mechanism — not a new family. The **Do not generalize** section
at the bottom is the closed list: mechanisms Vinny's direction or a
verdict has killed. A candidate that generalizes a dead family is dead
at drafting, not at the red-team.

How to update: when a hypothesis verdicts, update its mechanism's
evidence line and flip the slot it tested from untested to tested
(with the result). When a mechanism's falsification condition fires,
move the entry to Do not generalize and record the date.

## M-01 — Print-response lag (policy leg reprices after a data print)

**Mechanism.** A data print moves the futures-implied policy path
first; the Kalshi policy leg follows with a lag, or under-responds, so
the print window contains a tradeable move on the leg.

**Origin:** H-070 (Oct CPI print → Dec hike leg).

**Evidence.** Print window (pre-print Nov 9 levels → post-print):
Kalshi Dec H25 +6.5c vs FedWatch hike +8.0pp, ratio 0.81 — between the
<50% confirm bar and the ≥80% track bar, so marginal, not confirmed.
The 07:59 row scored 75%. The 05:35 one-time read's rows (ratio 15.0)
were anchored to the Nov 5 baseline, not the pre-print level, and are
superseded — deltas must anchor to the pre-print level (learnings
2026-11-10). Score moves against the survey surprise (S-049: Reuters
consensus 0.3%/0.2% vs actuals 0.4%/0.3%, +0.1pp on both legs), not
the raw print. H-082 (PPI, Nov 13) is the generalization test.
Verdict window: Nov 20.

**Generalization slots.**
- CPI print → Dec hike leg: **tested** (H-070, ratio 0.81, marginal).
- PPI print → Dec hike leg: **testing** (H-082, fires Nov 13; fires
  only if the leg is ≥5c behind the futures-implied move within 2h
  of the print).
- FOMC minutes (Nov 18) → Dec/Jan legs: **untested** (H-041 QUEUED;
  needs a named read owner before the window, per H-009/H-047).
- CPI print → Jan/Mar legs: **tested** (H-071 betas — see M-05; the
  Jan leg over-moved, so the lag direction failed on this slot).
- PPI print → Jan leg: **untested**.
- Jobs report / other data prints → Dec leg: **untested**.

**Falsification.** Ratio <50% on the print window (confirm bar) on
two independent prints, or the leg moving ≥80% of the futures move
on the print (track bar) on two prints — either way the leg is not
lagging, it is tracking. H-082's Nov 13 read is the second print.

## M-02 — Component-to-aggregate (a component outcome determines part of an aggregate)

**Mechanism.** A component outcome causally determines part of an
aggregate, the two are priced by different flows, and joint
consistency is not enforced — so the aggregate leg can be priced off
the component leg's implied joint, and the gap is tradeable when the
component moves.

**Origin:** T-016 (the lab's one live win), standing test H-069.

**Evidence.** T-016: MS Senate + seats-ladder pairs, Nov 3–4. Entry
trigger (Vinny-confirmed): sum of executable YES asks (MS + B45)
≤85c, net edge ≥2c/pair after exact taker fees. Filled 3 pairs at
84c (fair 94.7c, net +8.03c/pair) plus a completed 4-pair leg at 88c
after a refusal; account verified MS +7 / B45 +7. The legs are
mutually exclusive (MS red ⇒ R≥45 ⇒ B45 loses); exactly one wins
≈85%, both lose ≈15% — not a hedge, and "sum < 100c locks profit"
is false. H-069 tracks the race-implied joint vs the ladder within
~0.5c so far (tightest read B45 dev −0.56c, E45 −0.38c, Nov 8).
Trigger is the race-leg price move ≥5c, not the call — the market
moves on vote counts/news before AP/DDHQ calls it (Vinny, Nov 5).
Verdict window: Nov 13.

**Generalization slots.**
- Senate race leg → seats ladder (MS/AK): **tested** (T-016 win;
  H-069 tracking).
- Other component → seats-ladder links: **untested** (the 2026 races
  are done; the next instance needs a live race and a live ladder).
- CPI component → headline ladder: **untested** (a component print
  that determines part of the headline; needs the component's own
  market, which does not currently exist on Kalshi).
- State-level result → national aggregate: **untested**.

**Falsification.** H-069 verdict: if the race-implied joint tracks
the ladder within the 5c bar through the MS certification (Nov 13)
with no ≥5c trigger firing, the mechanism is a one-off (T-016's
win), not a standing edge. Separately, the mechanism is NOT
definitional identities or sums (H-064/65/66, all REJECTED Nov 5) —
a nested threshold or a complementary probability is the wrong
generalization; see Do not generalize below.

## M-03 — BTC weekend compression (the daily ladder's sigma compresses on weekend closes)

**Mechanism.** The Kalshi BTC daily-close ladder's fitted sigma sits
systematically below the Deribit-implied daily move on weekend closes
but tracks it on weekdays — a calendar split, not a persistent vol
gap.

**Origin:** H-072 (BTC daily ladder vs Deribit sigma), split H-078.

**Evidence.** Weekend reads: sigma dev −35.6% (Nov 7) and −39.5%
(Nov 8). Weekday reads: mean |dev| 3.7% (Nov 9 +2.1%, Nov 11 −0.5%).
The split holds across 3 weekday + 2 weekend reads. A panel that
mixes weekend and weekday closes averages two regimes — split by
close day before judging persistence (learnings 2026-11-09). The
trade-shaped version, T-017 (48× BUY NO KXBTCD-26NOV0817-T75249.99 @
13c, $6.72 max loss), graduated from H-072 and passed bayes_arm
(posterior mean +7.31c, P(θ>0) = 1.00) but is DRAFT on an Argon EXIT
whose one substantive reason stands: Deribit's 08:00 UTC expiry vs
the Kalshi 17:00 ET close is a genuine basis risk, and binary payoff
capping can justify a lower apparent sigma on Kalshi. That basis
question must be answered in writing before any arming; a full-text
red-team re-run is Vinny's decision. Verdict window: Nov 14.

**Generalization slots.**
- Daily ladder, weekend vs weekday: **tested** (H-072/H-078).
- 5-day ladder, weekend vs weekday: **untested** (H-076 tests the
  5-day level gap, not the weekend split).
- Other crypto ladders (ETH, etc.): **untested** (no Deribit
  benchmark wired for them; S-041 is BTC-only).
- Deribit weekend IV vs weekday IV (benchmark side): **testing**
  (H-086, Nov 13 — retrospective panel: weekend 1 mean IV −12.59pp
  vs adjacent weekdays; the live Nov 14–15 weekend tracks a fixed
  expiry to remove the roll).

**Falsification.** Weekday mean |dev| widening to weekend levels
(>20%) on 2+ reads, or the weekend dev narrowing to <20% — either
way the split is gone. If T-017's basis risk is answered in writing
and the thesis arms, the mechanism graduates to a traded edge;
if the Nov 14 verdict rejects the split, it moves to Do not
generalize.

## M-04 — BTC tail richness vs Deribit (the ladder's tails price rich vs ATM-IV-implied probability)

**Mechanism.** The Kalshi BTC ladder's far-tail legs trade rich
relative to the probability implied by Deribit's ATM IV — either the
smile is real (Deribit's risk-neutral density has fatter tails than
the ATM IV implies) or the tape is buying tail protection.

**Origin:** H-076 (BTC 5-day ladder sigma vs Deribit).

**Evidence.** Third scored read (Nov 11): sigma dev −32.7% (first
read in the confirm band), max tail dev +11.31c at T71999.99. The
+11–14c tail richness is the open question; S-051 (Deribit BTC
options smile / risk-neutral density) and S-052 (Kalshi BTC ladder
trade tape) adjudicate whether the smile or the tape explains it
(both in trial to Nov 18). Careful on units and close times:
Deribit mark_iv is already in percent (36.17 = 36.17%, not 0.3617 —
dividing by 100 fabricates a compression signal; three bad rows were
deleted Nov 9), and the event's actual close_time from the market
object must be used before time-scaling the benchmark (H-072's wrong
14:00 ET close overstated the sigma dev by ~19pp). Verdict window:
Nov 14.

**Generalization slots.**
- 5-day ladder tails vs Deribit: **testing** (H-076).
- Daily ladder tails vs Deribit: **tested** (H-072's tail devs;
  T-017 is the trade-shaped version, DRAFT on Argon EXIT).
- Other expiries / strikes: **untested**.
- Smile vs tape adjudication: **testing** (S-051/S-052 to Nov 18).

**Falsification.** Sigma dev outside the confirm band (≥−20%) on
the verdict panel AND max tail dev <5c, or S-051 showing the
risk-neutral density matches the ladder (no smile, no mispricing),
or S-052 showing the richness is maker thin quotes, not taker
protection buying — any of those kills the "rich tails" reading.

## M-05 — Fed term-structure lag (the Jan hike leg lags — or over-moves — the Dec leg on a release)

**Mechanism.** On a data release, the back-month hike leg reprices
relative to the front-month leg with a lag (or a beta ≠ 1) — the
term structure does not move as one.

**Origin:** H-071 (Fed term structure: Jan lags Dec on a release).

**Evidence.** Print window (pre-print Nov 9 → post-print): Jan beta
2.38, Mar beta 0.31 — the Jan leg OVER-moved the Dec leg (reject
direction for the lag as stated), while Mar under-moved. The
05:35 one-time read's betas (0.62/−0.54) were anchored to the Nov 5
baseline and are superseded — anchor to the pre-print level. The
mechanism as stated (Jan lags Dec) FAILED on the print window; the
live question is whether the over-move is the real pattern or noise.
Second window: FOMC minutes Nov 18. Verdict window: Nov 20.

**Generalization slots.**
- Dec → Jan on a CPI print: **tested** (H-071, beta 2.38,
  over-moved).
- Dec → Mar on a CPI print: **tested** (H-071, beta 0.31,
  under-moved).
- Dec → Jan on the Nov 13 PPI: **untested**.
- Dec → Jan/Mar on the Nov 18 FOMC minutes: **untested** (second
  window; S-044 minutes tone is in trial to Nov 19).

**Falsification.** Jan beta <1.0 on the minutes window would revive
the lag as stated; Jan beta ≥1.0 again (over-move twice) falsifies
the lag and reframes the mechanism as "back-month over-moves on
releases" — a different (and harder to trade) claim that needs its
own test. If both windows show betas scattered around 1 with no
pattern, the mechanism is noise.

## M-06 — CPI ladder mu anchoring (the ladder's fitted mu stays stuck while the nowcast moves)

**Mechanism.** The CPI ladder's fitted mu is anchored near its
opening level while the Cleveland Fed nowcast moves — the ladder is
sticky, the nowcast is volatile, and the convergence (or the
failure to converge) into the print is the trade.

**Origin:** H-068 (Nov ladder opening mu vs Nov nowcast), H-077
(Nov T0.3 long on nowcast convergence).

**Evidence.** Nov ladder mu −0.03% (day-4) vs nowcast 0.1351%, dev
−0.165pp — narrowed only because the nowcast fell toward the sticky
ladder. H-077 day-4: T0.3 mid 1.5c (was 3.5c); dev vs
nowcast-implied 3.5c (σ0.10) / 16.5c (σ0.18). Caution from the
October precedent (H-045/H-052, INCONCLUSIVE Nov 10): the Oct
ladder's persistent sub-nowcast dev was in the WRONG direction at
the print — Oct CPI +0.4%/+0.3% vs ladder mus 0.21%/0.18–0.19% and
nowcasts 0.2421%/0.2114%; the nowcast was the better anchor on both
legs, and both anchors were far below the print. A frozen mu is real
as a level but not a mispricing against the nowcast. And never use a
day-2-of-month nowcast as ground truth (Nov 2 nowcast 0.5415% had
almost no November data behind it; the ladder ~0.19% was pricing
the run rate, not a stale vintage). Verdicts: H-068 Nov 25, H-077
Nov 15.

**Generalization slots.**
- Nov ladder mu vs nowcast: **testing** (H-068).
- Nov T0.3 vs nowcast-implied: **testing** (H-077).
- Oct ladder mu vs nowcast: **tested** (H-045/H-052 — wrong
  direction at the print; the nowcast won).
- Dec ladder mu when listed: **untested** (ladder not yet listed
  as of Nov 11; H-081 is the PMUS Nov CPI pair, QUEUED to Nov 25).

**Falsification.** If the ladder mu stays ≥0.15pp below the nowcast
into the print and the print lands near the nowcast, anchoring is a
level bias, not a trade — the Oct precedent is the falsification
template. If the ladder mu converges to the nowcast before the print
and the print lands near the converged level, the mechanism is a
convergence trade, not a level trade, and the entry is the
convergence, not the dev.

## M-07 — Weather model-average (the ladder's width tracks the model-average sigma, not one model)

**Mechanism.** The weather ladder's implied width tracks the
ensemble-average sigma across models — a width verdict against one
model is provisional until the model average agrees.

**Origin:** H-079 (weather ladder width vs model-average sigma).

**Evidence.** Day-3 read NULL (thin books); panel 4 city-days, mean
diff +0.375°F, between the bars. Background: H-044 REJECTED on the
ICON model alone (width tracks ICON to +0.22°F, n=9); H-060
CONFIRMED on the literal bar (Nov 6 LAX metric 1.17°F ≥ 1.0°F) but
the metric collapses to |ICON − GFS| — the ladder cancels out —
so what confirmed is model disagreement, not ladder sensitivity,
and the panel was LAX-only (n=2 of 6 city-days; NYC/CHI never
fittable). The H-004 warmth gap (+1.66°F vs NWS) is mostly NWS
underforecasting, not a market mispricing: H-046 REJECTED Nov 11
(the ladder beats NWS against ASOS actuals by 1.05°F MAE, wins
13/16) — a vs-forecast gap is not an edge without a skill read
against actuals. S-050 (ECMWF IFS via Open-Meteo) is BLOCKED
(fix-or-kill Nov 14). Verdict window: Nov 14.

**Generalization slots.**
- Ladder width vs model-average sigma (GFS + ICON): **testing**
  (H-079).
- Ladder width vs ICON alone: **tested** (H-044, rejected).
- Ladder width vs GFS alone: **tested** (H-060, confirmed on a
  flawed metric — the ladder cancels).
- ECMWF as a third model: **untested** (S-050 BLOCKED; ECMWF S3
  route is the last path, due Nov 14).
- NYC/CHI ladders: **untested** (never produced a fittable sigma;
  thin-book selection effect — only the thickest book enters the
  panel).

**Falsification.** Mean |diff| ≤0.3°F (reject bar) on the verdict
panel, or a second model agreeing with the first — either way the
width is priced and the model-average version closes with H-044.
A metric in which the ladder's own quantity cancels (H-060's
difference-of-differences) is a design flaw, not evidence — expand
the metric algebraically before any read lands.

## M-08 — Cross-venue drift gaps (same-outcome gaps appear on drift days, not print days)

**Mechanism.** On a shared macro catalyst both venues reprice
together; the cross-venue gap, if any, opens in the slow drift
between prints, not on the print itself.

**Origin:** H-075 (Kalshi Dec-H25 vs PMUS Dec decision).

**Evidence.** Day-4 gaps 0.0c on both legs on the hot CPI print
(PMUS hike25 +8.0c, Kalshi H25 +6.0c); panel mean |gap| 1.25c over
4 days, inside the ≤2c reject bar. The same-outcome pair is a drift
test, not a release test. Background: liquid books agree to the cent
on hold legs (H-030: mean |dev| 0.44c, n=9) and series legs (H-032:
0.25c, n=4) — a gap claim needs an illiquidity, timing, or
settlement reason. And settlement equivalence is NOT established as
a class (S-039, REJECTED Nov 11: 5 pairs, 0 EQUIVALENT, 5 DIVERGENT
on actual contract text) — any future FLAG must pass the rules
screen pair-by-pair (T-012's exit is the precedent). Verdict
window: Nov 14.

**Generalization slots.**
- Dec H25/H0, Kalshi vs PMUS, drift days: **testing** (H-075).
- Dec H25/H0 on a print day: **tested** (H-075 day-4 — gaps 0.0c,
  both venues reprice together).
- Nov CPI ladder pair, Kalshi vs PMUS: **untested** (H-081 QUEUED;
  PMUS Nov CPI market not yet listed, confirmation deadline Nov 25).
- Other same-outcome pairs: **untested** (each needs its own
  settlement-equivalence screen first).

**Falsification.** Panel mean |gap| ≤2c at verdict (reject bar) —
the drift gap does not exist either. A gap that appears only on a
single morning is a snapshot of two repricing clocks, not a
dislocation (H-067's −16.2c → +10.1c → +0.2c whipsaw is the
template); a gap test needs a persistence bar (3+ reads) AND a
sign-agreement check.

## M-09 — BTC IV-sensitivity (the ladder's sigma over-responds to IV moves)

**Mechanism.** The Kalshi BTC ladder's fitted sigma responds to
Deribit IV moves — and may over-respond, repricing on realized vol
as well as implied vol.

**Origin:** H-074 (BTC ladder IV-sensitivity).

**Evidence.** Latest T-corrected ratio 1625.6% on Nov 9 (not an
IV-move day; denominator artifact — the ratio is meaningless when
IV barely moves). First real IV-move day (Nov 10): Deribit ATM IV
+6.58pp (36.09% → 42.67%) but the Kalshi sigma over-responded
(ratios 142.3% literal / 149.7% T-corrected) — the ladder repriced
on the index crash (BTC −$2,045 overnight) and realized vol, not
just IV. Sigmas must be time-scaled by sqrt(T) before comparing
across events with different T (Nov 7 T=0.975h vs Nov 8 T=5.03h;
the literal ratio 363.4% vs T-corrected 86.0%). The clean IV-move
days are the ones WITHOUT a big index move. Verdict window: Nov 14.

**Generalization slots.**
- Daily ladder IV-response: **testing** (H-074).
- 5-day ladder IV-response: **testing** (H-087, Nov 13 — the
  benchmark is time-scaled to the REMAINING horizon, fixing H-076's
  horizon contamination; the next 5-day ladder lists ~Nov 14).
- IV-crush days (IV falling): **tested** (the ladder over-responds
  to crushes, ~140% — H-074's early reads).
- IV-rise days without an index move: **untested** (the clean test).

**Falsification.** T-corrected response ratio <50% (confirm bar) on
an IV-move day without an index move — the ladder under-responds.
If the ratio sits ~100–150% on clean days, the ladder tracks IV
(plus realized vol) and there is no sensitivity edge.

## M-10 — Fed tail-leg vs ZQ bucket (the larger-hike tail leg vs the futures-implied >25bp probability)

**Mechanism.** The Dec H26 leg (a >25bp hike) should track the ZQ
futures-implied >25bp probability; a persistent gap is a tail-leg
mispricing on the same outcome, with no ZQ-futures basis objection
(the outcome is discrete on both sides).

**Origin:** H-083 (Dec H26 vs ZQ >25bp bucket), gate H-080.

**Evidence.** Day-1 gap +3.5c (H26 11.5c vs ZQ bucket 8.0%), between
the bars (confirm ≥5c, reject ≤2c). H-080 is the gate that worked:
the Nov 10 ZQ close showed the Dec hold at 0.0% (below the 8% gate),
so H0 at 3.5c was fairly priced and the candidate died before
capital — the "missing 10c" in H25+H0 was H26 all along. Never score
against a stale benchmark: H-053's ~10c panel collapsed to 1.0c once
the fresh ZQ closes landed (the benchmark had been frozen at Oct 29
for three days). Use the direct ZQ read (S-047, ACTIVE), not the
broken FedWatch scrape (failed 4 straight days as of Nov 11).
Verdict window: Nov 20.

**Generalization slots.**
- H26 vs ZQ >25bp bucket: **testing** (H-083).
- H0 vs ZQ hold bucket: **tested** (H-080 — gate-rejected; fairly
  priced once the fresh close landed).
- Jan/Mar tail legs vs ZQ buckets: **untested**.

**Falsification.** Gap ≤2c (reject bar) on the verdict panel, or a
gap inside the combined bid/ask bands (H26 spread 1c on an 11c
contract is a 9% spread; the ZQ tail bucket has term-premium
assumptions and low tick resolution at the boundary) — a gap inside
the spread is friction and rounding noise, not an edge. Score the
gap against the executable ask, not the mid.

## Do not generalize

These mechanisms are closed. A candidate that generalizes one of
them is dead at drafting, not at the red-team. Each note names the
verdict that closed it.

- **Sums / adding-up.** Closed by Vinny's direction (2026-10-25,
  2026-11-05). Adding-up deviations are structural over-rounding
  shared across venues (H-017/H-036/H-040) and fee-negative as
  baskets; the X=215 pair (T-015) paid ~7c per unit in per-leg
  minimum fees against a 5.10c max gross dev. No new sum candidates
  after H-040 (the cheap control).
- **Definitional identities.** H-064/65/66 REJECTED Nov 5 (Vinny).
  Nested thresholds, complementary probabilities, and title-vs-
  conference bounds are consistency audits, not edges — the bound
  is too obvious and the margin too wide for a real maker to
  misprice. The T-016 mechanism needs a component outcome that
  causally determines part of an aggregate priced by a different
  flow; a single-distribution identity is the wrong generalization.
- **Attention.** H-007/H-008/H-018, 0-3 record. "More eyeballs →
  tighter prices" failed on primetime, CPI week, and blackout
  spreads. Any attention candidate needs a sharper mechanism than
  watching.
- **Level gaps as a level trade.** H-067 REJECTED (gap whipsawed
  −16.2c → +10.1c → +0.2c in three days); H-073 REJECTED (sign
  agreement 1/4 — the venues move in opposite directions); H-053
  REJECTED (the ~10c panel was a stale benchmark, not a market lag).
  A gap needs a persistence bar AND a sign-agreement check, and must
  never be scored against a stale benchmark.
- **Lottery tails / longshot bias.** H-005 and H-026 REJECTED — both
  CPI tails and Senate tails trade BELOW model (B45 −3.34c, A57
  −0.64c, n=16). The lottery-premium story is dead venue-wide; any
  tail candidate needs a mechanism other than longshot bias, and tail
  tests must use true sim tails, not binned distributions.
- **Sportsbook-consensus level gaps.** H-062 INCONCLUSIVE (NBA book
  ~1c wide on average, 90 legs, never ≥3.5c — book thinness, not an
  edge); H-056 REJECTED (injury gap 0.40c; pre-game headlines are
  already in the consensus). A sports edge needs a trigger the books
  do not price (in-game injury) or a sample the consensus misses.
- **Flow triggers.** H-063 INCONCLUSIVE (the ≥70% trigger fired once
  in 7 days, base rate 1/7 — unpowered by design). A signal test
  whose trigger never fires is a test of the trigger, not the signal;
  future flow tests need a lower trigger or a longer window, must
  exclude print days, and must use the count share, not the
  whale-driven contract share.
- **Quoting / liquidity pools.** H-050 REJECTED (resting orders earn
  −0.39c/fill on liquid books — the maker rebate is swamped by
  adverse selection); H-051 REJECTED (no Rewards pool on House
  control; Senate cannot clear 1c/contract/day even at the $1,000/day
  cap). Never cite liquidity pools as a generic edge without a
  per-market badge check.
- **CPI headline-core wedge.** H-058 REJECTED (wedge glued,
  |dev| ≤0.02pp on all 7 reads through two energy moves). Both
  ladders price the same frozen nowcast vintage — a wedge between
  two legs on the same underlying print is not a pair.
- **Fundamentals (fundraising).** H-055 REJECTED (fundraising share
  is not a win-probability input the race book prices). A
  fundamentals screen needs a mapping check before its residuals
  mean anything.
- **Weather warmth bias as a trade.** H-004's +1.66°F warmth gap is
  largely NWS underforecasting (H-046: the ladder beats NWS by
  1.05°F MAE against actuals). A bias-vs-forecast gap is not an edge
  without a skill read against actuals.
- **Cross-venue gaps without a settlement screen.** S-039 REJECTED
  (5 pairs, 0 EQUIVALENT, 5 DIVERGENT on contract text); H-054
  INCONCLUSIVE (the E52 discount is at least partly the Feb 1
  snapshot vs election-attribution rules spread). A dev between
  non-equivalent contracts is a rules spread, not a mispricing —
  read both contracts' rules on day 1.
