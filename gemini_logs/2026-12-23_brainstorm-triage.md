# 2026-12-23 brainstorm triage (gemini-4-hydrogen, low)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (Dec 23, 2026 morning, post quadruple print: core PCE +0.2% m/m 3.4% y/y, headline 3.8% y/y vs 3.7 cons, GDP 3rd 4.3% unrevised, durables -1.6%, claims 181k vs 190k cons): Kalshi Jan H25 86/87 (+3c), Mar 61/63, Apr 23/24; PMUS Jan hike25 87/88, nochng 11/12, Mar 60/61 (frozen since Dec 19), Apr 25/26 (frozen); ZQ Dec 22 close Jan hike 82.7%, Mar direct 71.6%, Apr bucket 21.6%. PMUS taker fees rebated 70% through Dec 31 (net coefficient 0.02085 vs Kalshi 0.07). Existing ledger already covers: Dec 23 print -> Jan/Mar/Apr lags both venues (H-158/167/171/174/176/181/182/186), minutes Dec 30 lags x4 (H-164/168/178/190), claims Dec 31 -> PMUS Apr (H-180) + Kalshi Jan (H-170), JOLTS Jan 5 -> PMUS Mar (H-179), payrolls Jan 8 -> Kalshi Mar (H-172) + PMUS Mar (H-188), PMUS Mar Monday freeze catch-up (H-184), PMUS Apr rich NO fade (H-173), Dec CPI ladder convergence T-0.1/T0.0/core T0.2/T0.3 (H-187/169/175/183). Dead families: sums, attention. Cross-venue agreement is the default on liquid books (mean |dev| 0.25-0.44c) — a gap claim needs an illiquidity/timing reason.

P1 — Christmas Day NFL stale-book trigger (PMUS-routable, catalyst coverage: Dec 25 games uncovered). Legs: PMUS aec-nfl-gb-chi-2026-12-25-v2 YES (GB win) 37/38, aec-nfl-buf-den-2026-12-25-v2 YES (BUF win) 61/62, spreads 1c, displayed depth 5.4-5.9M shares (indicative). Book devig consensus now: GB 38.2, BUF 61.2 (9 books, Odds API) — PMUS mids 37.5/61.5 sit on consensus, no gap today. Hypothesis: on Dec 24-25 injury/inactives/weather news, sportsbooks move >=3pp while the PMUS MM (holiday staffing, flagship Fed book priority) passes through <50% within 60m; buy the lagging side marketable IOC. Counterparty: PMUS MM quoting off a stale odds feed over Christmas; retail Netflix-game flow. Why-it-survives: nobody wires book-consensus moves into PMUS NFL legs on a holiday; our trigger is a computation, not a view. Economics: fee rebated ~0.49c at 38c/61c; a 3pp book move at <50% pass-through leaves >=1.5c gross, net ~+1.0c/contract; size 6 probationary (~$2.50 cap at 38-62c), ~$0.06-0.15 expected — thin dollars, value is the sports-venue-lag pattern inside the rebate window. Trade shape: trigger-gated, no trade if pass-through >=50% or book move <3pp. Hard window Dec 24-25, verdict Dec 26. Sample: 2 games, reads Dec 24 + Dec 25 pregame hourly. Pre-arm bar: trigger fires on either game with >=2c net edge at executable ask -> thesis draft + bayes same day. Falsifier: books move >=3pp and PMUS tracks >=80% within 60m on both games = REJECT (book is wired).

P2 — Jobless claims Dec 31 -> PMUS Jan hike25 lag (PMUS-routable, last rebate day). Leg: PMUS rdc-usfed-fomc-2027-01-27-hike25 87/88 now, spread 1c, fee rebated ~0.24c at 88c. Hypothesis: Dec 31 claims (8:30 ET, holiday week, thin book) surprise moves Kalshi Jan H25 >=2c while PMUS Jan passes through <50% by T+120m — the Jan tenor slot is open (H-180 is Apr, H-170 is Kalshi Jan). Counterparty: PMUS MM on New Year's Eve staffing; Jan book repriced +3c on Dec 23 in line with Kalshi, so the claim is holiday-thinness, not a standing lag. Why-it-survives: Dec 23 showed PMUS Jan wired on a Tier-1 print; claims is Tier-2 on the thinnest session of the year — the lag, if any, is staffing. Economics: 2c Kalshi move at <50% pass-through = >=1c gross, net ~+0.75c after rebated fee; size 3 probationary at 88c (~$2.64), ~$0.02-0.05 — very thin; honest value is rebate-window pattern completion. Hard window Dec 31-Jan 2, verdict Jan 3. Sample: 1 print, pre/T+120m/close reads. Pre-arm bar: trigger fires + >=50% catch-up by Jan 2 close -> thesis draft. Falsifier: Kalshi moves >=2c and PMUS mirrors >=80% by T+120m = REJECT; |dKalshi|<2c = INCONCLUSIVE.

P3 — Sunday slate Dec 27 inactives-news lag panel (PMUS-routable). Legs: PMUS NFL moneylines for the Dec 27 slate (16 games listed in catalog; flagship GB/BUF Christmas legs quote 1c spreads on 5M+ displayed depth). Hypothesis: at the 11:30 ET inactives release Dec 27, sportsbooks move >=2pp on >=4 games within 30m; PMUS passes through <50% on the non-flagship games (MM attention concentrated on 2-3 marquee legs) while tracking the marquee ones. Counterparty: PMUS MM quoting the full slate off a slower feed; retail Sunday flow. Why-it-survives: 16 simultaneous legs x inactives news is a bandwidth problem for a single MM; cross-checking 16 book moves vs 16 PMUS legs is exactly the computation nobody runs. Economics: fee rebated ~0.5c at mid prices; 2pp move at <50% pass-through = >=1c gross, net ~+0.5c/contract per leg; size 5/leg probationary across up to 4 legs, ~$0.10-0.25 total if trigger fires broadly. Hard window Dec 27-28, verdict Dec 29. Sample: up to 16 games, reads 11:00/12:00/13:00 ET Dec 27 (Odds API 1 credit per read). Pre-arm bar: >=3 legs trigger with >=1.5c net edge -> thesis draft same day. Falsifier: PMUS tracks >=80% on >=75% of moved games = REJECT.

P4 — Jan over-move fade, contingent on Dec 24 ZQ close (PMUS-routable). Leg: PMUS Jan hike25 NO ask 13c (YES 87/88), Kalshi Jan H25 86/87, ZQ Jan hike 82.7% at Dec 22 close (pre-print). Hypothesis: the Dec 23 quadruple print was only mildly hawkish (core m/m in line, durables soft) yet Jan legs repriced +3c both venues; if the Dec 23 ZQ close (published Dec 24) shows Jan hike <=84.7% (move <=2pp) while PMUS Jan mid stays >=87c, the leg overshot the benchmark by >=2.3c and fades toward it by Dec 29. Counterparty: print-headline retail flow + MM marking to the Kalshi move rather than futures. Why-it-survives: benchmark-vs-leg gap computation on a holiday week when the ZQ close publishes a day late. Economics: NO ask 13c, fee rebated ~0.24c; convergence of 2c = net ~+1.75c/contract; size 19 probationary (~$2.47), ~$0.33 at full convergence. Hard window Dec 24-29, verdict Dec 30. Sample: 1 leg, daily reads. Pre-arm bar: Dec 24 read shows gap >=2.3c with NO ask <=13c -> thesis draft + bayes same day. Falsifier: ZQ Jan close >=85.7% (benchmark validates the leg) = REJECT at entry read; gap persists >=2c through Dec 29 with benchmark flat = REJECT (no fade mechanism). Note: Dec 22 evening triage killed a Jan overshoot fade at +0.2c vs Kalshi; this version is vs the ZQ benchmark after a +3c print move — different anchor, stated openly.

P5 — Payrolls Jan 8 -> Kalshi Apr H25 tenor lag (Kalshi, post-rebate). Leg: KXFEDDECISION-27APR-H25 23/24 now, spread 1c, Kalshi fee ~1.3c at 24c; ZQ Apr bucket 21.6% (Dec 22). Hypothesis: on the Jan 8 payrolls print, the Apr tenor (uncovered: H-172 Kalshi Mar, H-188 PMUS Mar) moves <50% of the ZQ Apr bucket move — far-tenor under-transmission, the H-171 Apr slot on a Tier-1 labor print instead of the confounded quadruple print. Counterparty: Apr-leg makers pricing off Mar linearly. Why-it-survives: tenor-transmission computation; Apr book is 1c-spread but thin flow. Economics: 4pp ZQ Apr move at <50% pass-through = >=2c gross, net ~+0.7c after 1.3c fee; size 29 probationary (~$7 Kalshi cap at 24c), ~$0.20. Hard window Jan 8-9, verdict Jan 10. Sample: 1 print, pre/T+120m/close + ZQ close-to-close. Pre-arm bar: trigger fires + >=50% catch-up by Jan 9 close -> thesis draft. Falsifier: pass-through >=80% on |dZQ Apr|>=4pp = REJECT; |dZQ Apr|<4pp = INCONCLUSIVE.

## Response

### Red-Team Evaluation (Efficient-Market / Model-Error First)

#### P1 — Christmas Day NFL stale-book trigger (PMUS-routable)
* **Model-error / efficient-market case:** PMUS mids (`37.5` / `61.5`) currently sit directly on the 9-book devigged consensus (`38.2` / `61.2`) with 1c spreads and 5.4–5.9M displayed depth. That proves the PMUS MM is already wired to a live odds feed. Assuming the MM will fail to pass through >=50% of a >=3pp move on the *only two* NFL games on Christmas Day (high-profile Netflix broadcasts) ignores both automated odds-feed quoting and the likelihood that any stale quote is sniped in milliseconds, not 60 minutes.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** — Marquee 2-game slate with deep, automated quoting.
  * (b) Falsifiability: **4/5** — Clear >=3pp trigger and >=80% tracking falsifier.
  * (c) Novelty: **5/5** — Uncovered Dec 25 NFL catalyst.
  * (d) Expected edge / effort: **2/5** — Hourly reads Dec 24–25 for ~$0.06–0.15 expected.
  * (e) Viability: **2/5** — ~0.49c rebated fee; hard to beat automated sports MMs on flagship games.
  * (f) Meatiness: **2/5** — Immediate catalyst, but $2.50 cap / ~$0.06–0.15 expected.
  * (g) Executability: **4/5** — 1c spread, deep displayed book, PMUS-routable.

#### P2 — Jobless claims Dec 31 -> PMUS Jan hike25 lag (PMUS-routable)
* **Model-error / efficient-market case:** PMUS Jan `hike25` repriced +3c on Dec 23 in lockstep with Kalshi, showing the book is wired. Betting that a Tier-2 print (weekly claims) moves an 87/88% Jan FOMC contract >=2c on Kalshi—and that automated cross-venue MMs then leave PMUS unadjusted for >120 minutes—is a low-base-rate bet with high inconclusive risk.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** — Tier-2 print rarely moves an 87% FOMC leg >=2c; PMUS Jan is already wired.
  * (b) Falsifiability: **3/5** — High risk of `INCONCLUSIVE` (`|dKalshi| < 2c`).
  * (c) Novelty: **2/5** — Ledger already covers Dec 31 claims -> PMUS Apr (`H-180`) and Kalshi Jan (`H-170`).
  * (d) Expected edge / effort: **1/5** — ~$0.02–0.05 expected on a single print.
  * (e) Viability: **2/5** — ~0.75c net if triggered, against an automated MM.
  * (f) Meatiness: **1/5** — Negligible dollars ($2.64 cap / ~$0.02–0.05).
  * (g) Executability: **4/5** — 1c spread, ~0.24c rebated fee.

#### P3 — Sunday slate Dec 27 inactives-news lag panel (PMUS-routable)
* **Model-error / efficient-market case:** Automated sports-MM engines ingest unified odds feeds across all 16 games simultaneously; 16 legs is not a human bandwidth bottleneck for a script. Additionally, 11:30 ET Sunday inactives rarely move *moneylines* >=2pp unless a starting QB is a surprise scratch, as most injury news is already priced in by Sunday morning.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Non-marquee attention asymmetry across 16 simultaneous games is more plausible than 2 marquee games, though still faces automated feeds.
  * (b) Falsifiability: **4/5** — Clean 16-game panel and >=80% tracking on >=75% of moved games falsifier.
  * (c) Novelty: **5/5** — Uncovered Dec 27 NFL slate, multi-leg panel.
  * (d) Expected edge / effort: **3/5** — 3 Odds API reads for up to 16 games; ~$0.10–0.25 expected.
  * (e) Viability: **3/5** — ~0.5c net/leg after ~0.5c rebated fee; catches any non-marquee legs with slower feed updates.
  * (f) Meatiness: **3/5** — Dec 27 catalyst, up to 4 legs (~$0.10–0.25).
  * (g) Executability: **4/5** — PMUS-routable with 70% rebate (verify non-marquee spreads at 11:00 ET).

#### P4 — Jan over-move fade, contingent on Dec 24 ZQ close (PMUS-routable)
* **Model-error / efficient-market case:** ZQ futures reflect effective Fed funds rate expectations, not a pure binary hike contract. A 4.3c gap between PMUS mid (`87.5c`) and ZQ implied (`82.7%` pre-print) can be a structural basis or rate-expectation mapping artifact rather than a retail over-move—especially with Kalshi Jan (`86/87`) agreeing with PMUS.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Self-filters via the Dec 24 ZQ close (`<=84.7%`), though ZQ-vs-binary basis risk remains.
  * (b) Falsifiability: **4/5** — Dual falsifier (ZQ `>=85.7%` at entry; gap persisting `>=2c` through Dec 29).
  * (c) Novelty: **3/5** — New ZQ anchor vs the triaged Dec 22 Kalshi-anchored fade.
  * (d) Expected edge / effort: **3/5** — Low effort (daily reads Dec 24–29) for ~$0.33 expected.
  * (e) Viability: **3/5** — ~+1.75c net/contract at 13c NO ask (0.24c rebated fee).
  * (f) Meatiness: **3/5** — Immediate Dec 24 gate, ~$0.33 on $2.47 probationary, scalable on liquid Jan book.
  * (g) Executability: **4/5** — 1c spread, 13c NO ask, rebated fee.

#### P5 — Payrolls Jan 8 -> Kalshi Apr H25 tenor lag (Kalshi, post-rebate)
* **Model-error / efficient-market case:** Far-tenor FOMC contracts (`Apr 2027`) are thin because macro flow concentrates in front/belly tenors and ZQ. If Kalshi Apr moves <50% of ZQ Apr on Jan 8 payrolls, it may stay un-repriced rather than catching up by Jan 9, leaving a thin 24c contract paying a 1.3c post-rebate Kalshi taker fee on a ~2c gross move.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Far-tenor under-transmission is plausible, but fee drag is severe.
  * (b) Falsifiability: **4/5** — Clean pass-through falsifier, though `|dZQ Apr| < 4pp` is inconclusive.
  * (c) Novelty: **3/5** — Apr slot is open on payrolls, though payrolls -> Mar (`H-172`/`188`) and Dec 23 -> Apr (`H-171`) exist.
  * (d) Expected edge / effort: **2/5** — 16-day wait for ~$0.20 expected; 1.3c fee eats most of the gross move.
  * (e) Viability: **2/5** — +0.7c net after 1.3c fee on thin Apr flow.
  * (f) Meatiness: **2/5** — Jan 8 catalyst, ~$0.20 on $7 cap.
  * (g) Executability: **3/5** — 1c spread now, but thin flow and 1.3c taker fee hurt execution.

---

### Ranking (Best-First)
1. **P4 — Jan over-move fade (ZQ-contingent):** Highest net edge (+1.75c/contract), immediate Dec 24 ZQ-close gate that self-filters, and clean dual falsifier.
2. **P3 — Sunday slate Dec 27 inactives-news lag panel:** Best structural shot at an actual MM bandwidth bottleneck (16 simultaneous legs) with low collection effort inside the rebate window.
3. **P1 — Christmas Day NFL stale-book trigger:** Novel sports-lag pattern inside the rebate window, but 2 marquee Netflix games with 5M+ depth are unlikely to sit stale.
4. **P5 — Payrolls Jan 8 -> Kalshi Apr H25 tenor lag:** Plausible far-tenor lag, but post-rebate Kalshi fee (1.3c) consumes 65% of a 2c gross move.
5. **P2 — Jobless claims Dec 31 -> PMUS Jan hike25 lag:** Weakest; Tier-2 print rarely moves an 87% FOMC leg >=2c, high inconclusive risk, negligible dollars.

**TWO STRONGEST:** **P4** and **P3**.
