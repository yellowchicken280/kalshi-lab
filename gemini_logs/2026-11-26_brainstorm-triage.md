# 2026-11-26 Hydrogen triage — five pitches

## Prompt

Red-team these five candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (today, Thu 2026-11-26, Thanksgiving; CME closed, no Nov 26 ZQ close — the Nov 25 close is the live benchmark: Dec hike 97.0%, Jan fair 60.4%, Mar fair 60.2%):
- Live levels: Dec H25 92/93 mid 92.5, H0 4/5 mid 4.5; Jan H25 56/57 mid 56.5, H0 41/42 mid 41.5, H26 1/2 mid 1.5; Mar H25 52/53 mid 52.5, H0 44/45 mid 44.5, H26 ask-only 3 (stub).
- Nov 25 Core PCE print: Jan H25 OVER-moved (−3.0c vs Dec −1.0c) — the Jan leg is a fast follower on prints, not a laggard. The print-time protocol (T+2m/T+120m reads) never ran on Nov 25; the fix is due for the Dec 4 payrolls print.
- H-108 control (5-day ladder basis risk): day-4 gap exploded to −43.4pp BTC / −42.6pp ETH as the expiry closed to 15h vs the 29h close (horizon ratio 1.93x) — the gap scales with the horizon ratio (the H-106 horizon-artifact signature). Panel mean |gap| 17.0pp over 8 obs; verdict Nov 27.
- BTC index $60,468.81 (+3.67% overnight); Deribit 27NOV26 ATM IV 38.08% (roll-confounded, was 63.07% on 26NOV26).
- Live ledger: H-101 back-month drift (verdict Dec 3), H-112 Jan-vs-Mar RV (verdict Dec 4, spread 4.0c vs ZQ-implied 0.2c), H-096 Jan print-response (verdict Dec 12), H-109 Dec-leg print-response (verdict Dec 5), H-114 cross-tenor lag (verdict Dec 10), H-118 ZQ tail-skew lag (verdict Dec 24), H-081 Nov CPI pair (verdict Dec 10, gap 0.0c on 3 scored reads), H-092 Nov CPI center-leg fade (verdict Dec 10), H-105 whiplash (verdict Dec 18, 1 qualifying day of 20), H-117 ASOS residual lead (verdict Dec 16, 2 cold triggers Nov 25, both unquotable), H-119 modal-bracket fade (QUEUED behind a 09:00 PT read build due Nov 27), H-120 clean-weekend BTC compression (QUEUED to Nov 28), H-115 5-day BTC level (QUEUED, KXBTCD-26DEC0217 not listed yet, deadline Nov 27), H-103 low-temp revision lag (QUEUED, KXLOW* no events listed, deadline Nov 27).
- Dead (do not re-pitch without new reviving evidence): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals, weather warmth bias as a trade, cross-venue gaps without a settlement screen, M-07 weather width, M-08 cross-venue drift gaps, H-083 Dec H26 vs ZQ bucket (REJECTED Nov 20), H-093/H-099 5-day weekend splits (REJECTED Nov 24), H-094 ETH daily weekend split (REJECTED Nov 24), H-085 IV-crush fade (REJECTED Nov 17), H-070/H-071/H-082 print-response (all INCONCLUSIVE Nov 20, unpowered).

PITCH 1 — FOMC decision-day Jan-leg lag (trade-track; contingent thesis).
Mechanism: M-05 (Fed term-structure lag) applied to the Dec 9 FOMC decision. The Dec leg reprices instantly on the decision (it is the meeting's own leg); the Jan leg is the NEXT meeting's leg and its makers reprice off the Dec leg's move with a lag — the same maker-staleness that H-070/H-082 tested on CPI/PPI prints, now on the decision itself. Note the counter-evidence honestly: on the Nov 25 PCE print the Jan leg OVER-moved (−3.0c vs Dec −1.0c), so the Jan leg is a fast follower on prints; this test asks whether the DECISION (a bigger, cleaner repricing event) produces the lag the prints did not.
Counterparty: the Jan leg's makers, who price off the Dec leg's post-decision level rather than the decision text.
Why-it-survives: nobody wires the Dec decision's repricing into the Jan leg in the 2h after the decision — the Dec leg and the Jan leg live on different maker sets, and the Jan leg's fair value needs the Dec decision's implication for the Jan meeting (a 25bp Dec hike shifts the Jan starting point), which takes a model, not a quote.
Economics: Jan H25 56/57 mid 56.5, spread 1c, taker fee 2c at 56.5c. Probationary size ~11 contracts (max loss $6.25 at 2.5% of venue book). If the Jan leg lags by 5c, net +2c/contract = +$0.22; by 10c, net +7c = +$0.77. At full 5% size (~22 contracts) a 10c lag = +$1.54. Modest in dollars; the value is the mechanism and the contingent-thesis structure on the year's biggest remaining Fed catalyst.
Catalyst: FOMC decision Dec 9, 2pm ET (13 days). Exact leg and side: BUY YES KXFEDDECISION-27JAN-H25 at the ask if the Dec leg has moved ≥5c within 2h of the decision and the Jan leg has moved <50% of it; marketable via CA egress (Economics category).
Hard window: Dec 9–10, verdict Dec 11. Sample: 1 decision (+ the ZQ move as benchmark). Verdict bar: CONFIRM if the Jan leg moves <50% of the Dec leg's decision-day move AND the gap at the read is ≥5c; REJECT if the Jan leg moves ≥80% of the Dec leg's move; INCONCLUSIVE if the Dec leg moves <2c (a non-event decision).
Pre-arm bar: Jan/Dec move ratio <0.50 within 2h of the decision + gap ≥5c → same-day thesis draft + bayes_arm + red-team. Contingent thesis drafted BEFORE Dec 9 with the pre-registered trigger + design red-team.

PITCH 2 — Nov PPI → Jan H25 print-response successor (trade-track).
Mechanism: H-082's successor on the live leg. H-082 (Dec H25 vs ZQ on the Oct PPI) closed INCONCLUSIVE with zero scored ratios — the Dec leg is now near-decided (92.5c) and settles Dec 9, so the Nov PPI print (Dec 11) must be tested on the JAN leg, the next live meeting leg. The Jan leg's print-response is untested as a standalone: the PCE read showed it over-moving, so the test is whether it under-reacts to PPI the way the Dec leg was supposed to.
Counterparty: the Jan leg's makers, who wait for the futures market to move first on the PPI print.
Why-it-survives: same as H-070 — the PPI print and the Jan decision are priced by different books with different makers and different update speeds; nobody wires a PPI print into a Kalshi Jan-leg screen.
Economics: Jan H25 56/57 mid 56.5, spread 1c, taker fee 2c. Probationary size ~11 contracts. If the Jan leg under-reacts by 5c vs the ZQ-implied move, net +2c = +$0.22; by 10c, net +7c = +$0.77. At full size a 10c lag = +$1.54.
Catalyst: Nov PPI print Fri Dec 11, 8:30am ET (15 days). Exact leg and side: BUY YES KXFEDDECISION-27JAN-H25 at the ask if the Jan leg has moved <50% of the ZQ-implied move at the T+2m read; marketable via CA egress.
Hard window: Dec 11–12, verdict Dec 13. Sample: 1 print. Verdict bar: CONFIRM if the Jan leg moves <50% of the ZQ-implied move AND |ΔZQ| ≥3pp; REJECT if the Jan leg moves ≥80% of the ZQ-implied move; INCONCLUSIVE if |ΔZQ| <3pp.
Pre-arm bar: Jan/ZQ ratio <0.50 at the T+2m read + gap ≥5c → same-day thesis draft + bayes_arm + red-team. Dependency (named): the print-time protocol fix must land on the Dec 4 payrolls print — this entry degrades to the daily-window construction if the Dec 4 fix fails.

PITCH 3 — 5-day ladder last-day tail fade (trade-track).
Mechanism: H-106/H-108 (the Deribit 08:00 UTC expiry vs Kalshi 17:00 ET close is a real basis risk — H-106 CONFIRMED Nov 25, mean gap 42.5pp). On the final day of a 5-day ladder the expiry is ~15h out while the close is ~29h out, so the ladder's sigma prices to the CLOSE while the Deribit benchmark prices to the EXPIRY — the ladder is systematically too wide vs the expiry-scaled Deribit move (today: 5-day sigma $1,475 vs expiry-scaled $953, +54.7% rich), so the far-tail YES legs are too rich. Fade them: buy NO on a tail leg ≥5c rich vs the expiry-scaled Deribit-implied price.
Counterparty: the 5-day ladder's makers, who fit the ladder to the close (the settlement) rather than the expiry — and the tail buyers paying up for lottery protection on the final day.
Why-it-survives: nobody wires the Deribit expiry-scaled IV into a Kalshi 5-day ladder screen on the final day — the ladder's makers fit to the close, and the expiry-vs-close horizon mismatch is a structural feature of the contract, not a mispricing anyone arbitrages (the two settlements differ by 9 hours).
Economics: tail legs ~10–30c (today's 5-day ladder: T61999.99 mid 14.5c, bid 14 / ask 15). Buy NO on a leg ≥5c rich: the NO costs 100 − mid (e.g. 85.5c at mid 14.5c), max loss 85.5c/contract, probationary size ~7 contracts (max loss $6.25). A 5c-rich leg = +5c × 7 = +$0.35; a 10c-rich leg = +$0.70. Modest; the edge is the horizon artifact, and the position is small because the NO side is expensive.
Catalyst: the 5-day ladders' final days — Nov 27 (current KXBTCD-26NOV2717 ladder) and Dec 2 (H-115's ladder, KXBTCD-26DEC0217, lists ~Nov 27). Exact leg and side: BUY NO on the richest tail leg (Deribit-implied price ≥5c below the leg mid, expiry-scaled) at the morning read on a final day; marketable.
Hard window: Nov 27–Dec 2, verdict Dec 3. Sample: 2 final days. Verdict bar: CONFIRM if on ≥1 of 2 final days a tail leg is ≥5c rich vs expiry-scaled Deribit AND the fade settles in favor (the tail YES settles 0); REJECT if the tail legs track the expiry-scaled benchmark within 2c on both final days; INCONCLUSIVE if no 5-day ladder lists.
Pre-arm bar: on a final day, ≥1 tail leg ≥5c rich vs expiry-scaled Deribit at the morning read → same-day thesis draft + bayes_arm + red-team (paper-only entry at the morning read).

PITCH 4 — H-117 LAX arm: the LAX ASOS residual lead as a live station (trade-track).
Mechanism: the H-117 ASOS-residual-lead mechanism (weather family) applied to a new station. H-117 tests whether the 16:51Z ASOS METAR temp minus the 16:00Z NWS hourly grid (R_mid) leads the ladder: a cold trigger (R ≤ −2°F) means the actual temp is running below the forecast, so the ladder's mu is too high. LAX is validation-only in H-117; today LAX printed R +7.0°F (a warm trigger — the actual temp is running 7°F ABOVE the grid), the largest residual of any station today, and the LAX ladder is quotable (modal B80.5 50/50, mu 81.03). The mechanism generalizes to LAX: a warm trigger means the day's high will run hotter than the ladder prices.
Counterparty: the LAX ladder's makers, who price off the NWS point forecast (the daily high) rather than the live ASOS residual — the residual is a nowcast the forecast hasn't absorbed yet.
Why-it-survives: nobody wires the live ASOS METAR into a temp-ladder screen — the METAR and the ladder live on different systems, and the residual is a 16:51Z observation the morning forecast (issued hours earlier) cannot contain.
Economics: LAX modal bracket B80.5 50/50; the bracket above the modal (81–82°F) prices ~25–30c (from mu 81.03, sigma ~1.5°F). Taker fee at ~28c is 2c; spread ~1–2c. Probationary size ~22 contracts (max loss $6.25 at 28c). If a warm trigger lifts the above-bracket HIT rate to ~50% (vs ~28% priced), the edge is ~20c gross, ~19c net × 22 = ~+$4.18. Honest: the HIT rate is unproven — H-117's 2 live triggers (Nov 25) were both unquotable, so the test's first job is to price the above-bracket at the trigger read.
Catalyst: recurring LAX warm/cold triggers (|R| ≥ 2.0°F at the 16:51Z METAR read), next window Nov 27–Dec 16. Exact leg and side: on a LAX warm trigger (R ≥ +2.0°F), BUY YES the bracket one above the modal at the T+10m read; on a cold trigger (R ≤ −2.0°F), BUY YES the bracket one below the modal; marketable.
Hard window: Nov 26–Dec 16, verdict Dec 16. Sample: the LAX triggers in the window (expect 2–4). Verdict bar: CONFIRM if on ≥2 triggers the triggered bracket settles in the bracket (a HIT) AND the trigger-day HIT rate is ≥ the priced probability + 15pp; REJECT if 0 HITs on ≥2 triggers; INCONCLUSIVE if <2 triggers in the window.
Pre-arm bar: 2 LAX triggers with the triggered bracket settling in the bracket → thesis draft + bayes_arm + red-team.

PITCH 5 — Dec CPI cross-venue pair, H-081's successor (trade-track, QUEUED).
Mechanism: H-081's design on the Dec ladder. H-081 (Kalshi Nov CPI ladder vs PMUS Nov CPI market) has scored 0.0c on all 3 scored reads — the two venues agree on the Nov print. The Dec ladder is a new print with a new nowcast: the Dec ladder's mu is 0.11% (baseline Nov 16) and the PMUS Dec CPI market lists ~Dec 1 (the Nov market listed Nov 25, 15 days before its print). If PMUS's Dec CPI market prices the modal outcome near its own nowcast while Kalshi's Dec ladder prices mu 0.11%, the two venues' Dec books may disagree the way the Nov books did not — the test is whether the cross-venue agreement generalizes to a new print.
Counterparty: the two venues' different flows (Kalshi's thin CPI makers vs PMUS's crypto-native CPI traders) pricing the same Dec print.
Why-it-survives: nobody wires a Kalshi Dec CPI ladder against a PMUS Dec CPI market — the T-003 registry is Senate/Fed only, and the Dec CPI market does not exist yet, so the pair cannot be pre-arbitraged.
Economics: if the PMUS-equivalent leg prices ≥20c vs Kalshi's ~10c T0.2 leg, the pair edge is ~10c gross; the Kalshi leg at ~10c allows ~60 contracts probationary (max loss $6.00); a 10c convergence = ~$6.00. Illustrative until the Dec 1 confirmation read (the PMUS market does not exist yet; the Kalshi Dec T0.2 price is unread today).
Catalyst: PMUS Dec CPI market lists ~Dec 1; Nov CPI print Dec 10. Exact leg and side: BUY YES Kalshi KXCPI-26DEC-T0.2 at the ask + the PMUS ≥0.2% leg the other way via the paired harness (T-003 rules: settlement-equivalence screen first — the CPI settlement (BLS m/m) is the same on both venues, but the rules text must be verified pair-by-pair per S-039). Paired execution only, never legged alone.
Hard window: test Dec 1–10, verdict Dec 11. Sample: 5 reads. Verdict bar: CONFIRM if the gap is ≥10c on ≥3 of 5 reads; REJECT if ≤3c on all reads; INCONCLUSIVE if the market never lists.
Pre-arm bar: gap ≥10c on 2 consecutive reads → thesis draft + bayes_arm + red-team.
Status: QUEUED behind the PMUS Dec CPI market listing, confirmation deadline Dec 1 (owner: hypothesis job).

## Response (gemini-4-hydrogen, thinking low)

### Red-Team Evaluation

---

#### PITCH 1 — FOMC decision-day Jan-leg lag
**Efficient-market / model-error case:** On the Nov 25 Core PCE print, Jan H25 *over-moved* (−3.0c vs Dec −1.0c), proving the Jan leg is a fast follower—not a laggard—on macro news. Assuming makers who instantly reprice Jan on a PCE print will suddenly go stale on the year's biggest FOMC decision is ungrounded. Moreover, Dec H25 is already at 92.5c (97.0% ZQ-implied); a 25bp hike is near-certain, so any real surprise comes from the statement/dot plot, which reprices Jan *directly* rather than through Dec's mechanical move. If Dec moves <2c, the test is inconclusive.
- **(a) Mechanism plausibility:** 2/5 — Contradicted by Nov 25 PCE; Dec's 92.5c level leaves little room for a clean Dec-led shock.
- **(b) Falsifiability:** 3/5 — Clear confirm/reject bars, though high risk of INCONCLUSIVE if Dec barely moves.
- **(c) Novelty:** 3/5 — Applies M-05 to decision day rather than prints, though H-096/H-109/H-114 already crowd the Fed term-structure ledger.
- **(d) Expected edge / effort:** 2/5 — Single-event contingent thesis with high inconclusive risk.
- **(e) Viability:** 2/5 — No persistent counterparty; on FOMC day, makers reprice Jan directly off the statement.
- **(f) Meatiness:** 2/5 — +$1.54 at full 5% size for a 10c lag; Dec 9 is 13 days out.
- **(g) Executability:** 4/5 — 1c spread, 2c fee, marketable via CA egress (though FOMC-day spreads may widen).
- **Total: 18/35**

---

#### PITCH 2 — Nov PPI → Jan H25 print-response successor
**Efficient-market / model-error case:** This is a direct re-pitch of H-070/H-071/H-082 (all INCONCLUSIVE Nov 20, unpowered) on a leg that *already* proved on Nov 25 Core PCE that it over-moves (−3.0c vs Dec −1.0c). The proposer assumes Jan makers wait for ZQ, when the only live data point shows Jan moving faster/more than Dec. It also depends on a print-time protocol fix (Dec 4) that hasn't landed yet.
- **(a) Mechanism plausibility:** 1/5 — Contradicted by Nov 25 PCE; H-070/H-082 already failed to find it.
- **(b) Falsifiability:** 3/5 — 1 print, clear bars, but high risk of |ΔZQ| < 3pp → inconclusive.
- **(c) Novelty:** 1/5 — Dupe of H-082/H-096, just rolling from Dec to Jan.
- **(d) Expected edge / effort:** 1/5 — 1 print, dependent on an unbuilt Dec 4 fix.
- **(e) Viability:** 2/5 — 2c fee + 1c spread eats most of a 5c lag.
- **(f) Meatiness:** 2/5 — +$1.54 at full 5% size; Dec 11 is 15 days out.
- **(g) Executability:** 3/5 — Depends on Dec 4 protocol fix; otherwise degrades to daily window.
- **Total: 13/35**

---

#### PITCH 3 — 5-day ladder last-day tail fade
**Efficient-market / model-error case:** The proposer confuses *horizon* with *mispricing*. Kalshi's 5-day ladder settles at 17:00 ET (29h out), NOT at Deribit's 08:00 UTC expiry (15h out). The ladder *should* price to the 29h close. Comparing a 29h option's sigma ($1,475) to a 15h expiry-scaled Deribit sigma ($953) and calling the difference "+54.7% rich" is a textbook model error: the extra 14 hours of variance is real settlement risk that Kalshi's makers *must* price. Selling NO at 85.5c because a 15h benchmark says the tail is 5c lower is just selling 14 hours of unhedged BTC tail risk for pennies.
- **(a) Mechanism plausibility:** 1/5 — Pure horizon-mismatch model error; Kalshi settles at 29h, not 15h.
- **(b) Falsifiability:** 2/5 — Settling 0 on a tail leg doesn't prove +EV; 2 final days is a tiny sample.
- **(c) Novelty:** 2/5 — Piggybacks on H-106/H-108 basis risk, already on the ledger.
- **(d) Expected edge / effort:** 2/5 — Tiny dollar edge, high tail-risk exposure.
- **(e) Viability:** 1/5 — Selling 85.5c NOs on BTC tails for 5c gross edge is negative-EV if the 14h variance is real.
- **(f) Meatiness:** 1/5 — +$0.35 to +$0.70 at probationary size; max loss 85.5c/contract.
- **(g) Executability:** 4/5 — 1c spread on T61999.99, marketable.
- **Total: 13/35**

---

#### PITCH 4 — H-117 LAX arm: ASOS residual lead
**Efficient-market / model-error case:** A 16:51Z ASOS METAR residual of +7.0°F vs the 16:00Z NWS hourly grid does not automatically mean the daily high will beat the NWS daily-high forecast. Coastal stations like LAX have sharp sea-breeze cutoffs; an 8:51 AM PT warm spike often reflects early-morning offshore clearing before the sea breeze caps the afternoon high, which the NWS point forecast already models. Furthermore, H-117's 2 live triggers on Nov 25 were both unquotable, so the HIT-rate lift is unproven.
- **(a) Mechanism plausibility:** 3/5 — Intraday nowcast vs stale morning forecast is a real information edge, though LAX sea-breeze dynamics could confound it.
- **(b) Falsifiability:** 4/5 — Clear trigger and HIT-rate vs priced-probability + 15pp bar over 2–4 triggers.
- **(c) Novelty:** 3/5 — New station arm of H-117, incremental to the live ledger.
- **(d) Expected edge / effort:** 4/5 — Low effort (reuses H-117 pipeline) and LAX is actually quotable.
- **(e) Viability:** 3/5 — 1–2c spread and 2c fee leave room on a ~28c contract if the HIT-rate lift is real; counterparty is static NWS-anchored makers.
- **(f) Meatiness:** 4/5 — ~+$4.18 at probationary size (~+$8.36 at 5% size); recurring triggers Nov 27–Dec 16.
- **(g) Executability:** 4/5 — LAX B80.5 is 50/50, quotable, marketable.
- **Total: 25/35**

---

#### PITCH 5 — Dec CPI cross-venue pair (H-081's successor)
**Efficient-market / model-error case:** H-081 (Nov CPI pair) scored **0.0c** on all 3 scored reads—Kalshi and PMUS agreed completely. Assuming the Dec print will suddenly produce a ≥10c cross-venue gap just because it's a new month is wishful thinking, especially when the PMUS Dec CPI market doesn't exist yet and the Kalshi Dec T0.2 price is unread.
- **(a) Mechanism plausibility:** 2/5 — H-081 already showed 0.0c gap; no reason Dec should diverge.
- **(b) Falsifiability:** 4/5 — Clear 5-read test, ≥10c vs ≤3c bars.
- **(c) Novelty:** 2/5 — Direct roll of H-081 to Dec.
- **(d) Expected edge / effort:** 2/5 — Requires settlement-equivalence screen + paired harness for a market that doesn't exist yet and showed no gap in Nov.
- **(e) Viability:** 2/5 — Paired arb is viable if a 10c gap exists, but H-081 suggests it doesn't.
- **(f) Meatiness:** 3/5 — ~$6.00 at probationary size if a 10c gap appears; Dec 1–10 window.
- **(g) Executability:** 2/5 — PMUS market not listed yet; Kalshi T0.2 unread; requires paired execution.
- **Total: 17/35**

---

### Ranking (Best-First)
1. **PITCH 4 (H-117 LAX arm)** — *25/35*: Only pitch with both a plausible information edge (live METAR vs morning NWS grid) and meaningful dollar capacity (~+$4.18 prob / ~$8.36 at 5%) on a quotable station.
2. **PITCH 1 (FOMC decision-day Jan-leg lag)** — *18/35*: Cleanly structured contingent thesis on a major catalyst, though weakened by Nov 25 PCE counter-evidence and Dec's 92.5c level.
3. **PITCH 5 (Dec CPI cross-venue pair)** — *17/35*: Clean paired-arb structure, but H-081's 0.0c gap on Nov CPI suggests no dislocation exists.
4. **PITCH 2 (Nov PPI → Jan H25)** — *13/35*: Redundant roll of inconclusive H-082 onto a leg that already over-moved on PCE, gated by an unbuilt Dec 4 fix.
5. **PITCH 3 (5-day ladder last-day tail fade)** — *13/35*: Pure horizon-mismatch model error (comparing 29h settlement to 15h expiry) with negative-EV tail risk for pennies.

**TWO STRONGEST:** **PITCH 4 (H-117 LAX arm)** and **PITCH 1 (FOMC decision-day Jan-leg lag)** (with Pitch 4 clearly the strongest).

## Stderr / call metadata

