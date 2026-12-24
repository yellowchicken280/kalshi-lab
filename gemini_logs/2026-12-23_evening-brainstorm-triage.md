# 2026-12-23 evening brainstorm triage (gemini-4-hydrogen, low)

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (Dec 23, 2026 evening, ~20:50 PT; PMUS taker fees rebated 70% through Dec 31, net coefficient 0.02085 vs Kalshi 0.07; probationary cap ~$2.50 max loss): Morning run entered H-191 (Jan over-move fade vs ZQ, PMUS NO gate Dec 24) + H-192 (Dec 27 Sunday NFL inactives panel, PMUS). Evening needs 2 more to reach the 4/day floor; both morning entries are PMUS-routable. Evening books: PMUS Fed Jan hike25 87/88, nochng 11/12, Mar 60/61 (frozen since Dec 19), Mar nochng 34/35, Apr 25/26, Apr nochng 63/64; Kalshi Jan H25 87/88, H0 12/13, Mar H25 61/62, H0 35/36, Apr H25 23/24, H0 62/63; ZQ Dec 22 close Jan hike 82.7%, Mar direct 71.6%, Apr bucket 21.6%. CPI ladders: headline T-0.1 51/52 (fell from 54/55 this morning), T0.0 12/13, core T0.2 22/24, T0.3 4/5. Ledger already covers: minutes Dec 30 lags x4 (H-164/168 Kalshi, H-178 PMUS Apr, H-190 PMUS Mar), claims Dec 31 (H-170/180), JOLTS Jan 5 -> PMUS Mar (H-179), payrolls Jan 8 -> Mar both venues (H-172/188), PMUS Apr rich fade (H-173), Dec CPI ladder legs (H-169/175/183/187), Christmas NFL stale-book (triaged out this morning, marquee wired), claims Dec 31 -> PMUS Jan (triaged out this morning), payrolls -> Kalshi Apr (triaged out this morning). Dead families: sums, attention. H-062 (Kalshi NBA vs book consensus, INCONCLUSIVE Nov 10): 90 legs, mean |dev| 1.02c, ZERO legs >=3.5c — NBA legs never got wide enough to fade after Kalshi fees. Cross-venue agreement is the default on liquid books (mean |dev| 0.25-0.44c).

P1 — Christmas NBA injury-news stale leg: PHI@LAL Dec 25 (PMUS-routable, catalyst coverage: Dec 25 NBA uncovered). Leg: PMUS aec-nba-phi-lal-2026-12-25-v2 YES (PHI win). Three evening reads: 34/37, then 36/38, then 37/38 (mid 37.5c, spread 1c, displayed depth ~34-54k). Book consensus (Odds API, 5 books, devig median, american format): PHI 28.9%, Lakers -7.5 at every book; PHI opened ~47.8% devig before Embiid (ankle, out, re-eval Dec 27) and LeBron James (back/sciatica, out Wed, Fri status unannounced) news. Other Christmas legs sit on consensus: SA 60/61 vs 60.0, MIA 32/33 vs 32.9, OKC 38/39 vs 39.1; DEN 54/55 vs 51.3 is a second, smaller rich leg (+3.2c mid). Hypothesis: the PMUS MM/retail flow has not fully incorporated the PHI injury news (leg still rising into the evening against the news), so PHI YES is ~8.6c rich vs consensus and converges toward it by tip Dec 25 17:00 ET. Counterparty: PMUS MM quoting off a slow/stale odds template for this leg + Christmas retail PHI flow; the other four legs prove the feed exists, this leg's template is behind. Why-it-survives: nobody wires book-consensus devs into PMUS NBA legs; H-062 showed Kalshi NBA never produced a >=3.5c leg in 90 tries, so this size dev on PMUS is either a venue-specific stale template or the books are wrong about James's status — the test separates them by tracking both to tip. Economics: BUY NO ask 63c (100-37 bid), fair NO 71.1c, gross +8.1c, rebated fee ~0.48c at 63c, net ~+7.6c/contract; size 3 probationary (~$1.89) -> ~+$0.23 expected; at 5% cap (~$5) size 7 -> ~+$0.53. Trade shape: marketable IOC via pmus_trade.py, only while NO ask <=66c (net >=+4.6c); displayed depth is indicative (Dec 19 lesson), IOC cross 1 tick if needed. Hard window Dec 23-25, verdict Dec 26. Sample: 5-leg panel, reads Dec 24 + Dec 25 pregame. Pre-arm bar: gap >=4c net persists on Dec 24 read with books still -7.5 -> thesis draft + bayes + gate same day. Falsifier: books move toward PMUS (PHI consensus >=34% by Dec 25 pregame, i.e. James plays / books were stale) = REJECT (PMUS was right); PMUS mid converges to within 1.5c of consensus before any trade window = mechanism confirmed but untradeable, scored CONFIRM-no-trade.

P2 — Bowl-season opt-out/portal news lag panel Dec 24-26 (PMUS-routable, catalyst coverage: bowls uncovered). Legs: PMUS CFB moneylines SDSU@UNLV Dec 24 (40/41 vs consensus SDSU 41.3), UVA@NW Dec 26 (43/44 vs 43.6), JMU@PITT (65/66 vs 64.8), ILL@UNC (31/32 vs 32.2), MRSH@CMU (61/62 vs 60.7), MINN@UCF (41/42 vs 41.2) — all six on consensus tonight (Odds API 8 books devig median), spreads 1c. Hypothesis: bowl opt-outs, portal entries, and interim-coach news break Dec 24-26 and move books >=3pp on >=2 games while PMUS passes through <50% within 2h (MM templates set at open, holiday staffing, six simultaneous low-profile games). Counterparty: PMUS MM on stale bowl templates; retail bowl flow. Why-it-survives: opt-out news is team-specific and breaks on social media before odds feeds reprice low-profile bowls; cross-checking 6 book moves vs 6 PMUS legs is the computation. Economics: fee rebated ~0.5c at mid prices; 3pp book move at <50% pass-through leaves >=1.5c gross, net ~+1.0c/contract; size 5/leg probationary across up to 3 legs, ~$0.15 total if trigger fires. Hard window Dec 24-26, verdict Dec 27. Sample: 6 games, reads Dec 24/25/26 pregame (Odds API 1 credit/read). Pre-arm bar: >=2 legs trigger with >=1.5c net at executable ask -> thesis + bayes same day. Falsifier: books move >=3pp on >=2 games and PMUS tracks >=80% within 2h on both = REJECT; <2 games move >=3pp = INCONCLUSIVE.

P3 — Christmas snow placeholder-book quoting (PMUS, catalyst Dec 25). Legs: PMUS snowcli-snow-christmas-2026-12-25-kord (Chicago) 14/97, -knyc (NYC) no bid/29 ask, -kmsp (Minneapolis) 1/9; Kalshi same-event KXSNOWCHRISTMAS-25DEC26-BOS 22/23 (tight), -NYC 18/29. Hypothesis: PMUS snow legs are placeholder books (83c spread Chicago) with no real MM; a resting bid inside the placeholder at Kalshi-implied fair minus 5c+ gets filled by novelty retail flow before Dec 25 settlement, earning the spread. Counterparty: novelty Christmas-snow retail flow crossing a placeholder ask/bid. Why-it-survives: nobody quotes novelty weather legs; S-134 census (proposed Dec 22) exists precisely because these books are unquoted. Economics: maker fee ~0; bid e.g. Chicago YES at fair-8c, size 10 (~$1-2), expected +$0.30-0.80 IF filled; fill probability unknown — Dec 19 lesson says displayed PMUS depth is not executable taker-side, maker fill rate is the unknown. Quoting plan required (resting order, cancel Dec 25 00:00 ET). Hard window Dec 23-25, verdict Dec 26. Sample: 8 PMUS cities vs Kalshi cities. Pre-arm bar: any fill at >=5c inside Kalshi-implied fair -> quoting thesis draft. Falsifier: zero fills across 8 cities by Dec 25 = REJECT (books are dead, not mispriced); fills only at fair = REJECT.

P4 — FOMC minutes Dec 30 -> PMUS Jan nochng mirror lag (PMUS-routable, last rebate days). Leg: PMUS rdc-usfed-fomc-2027-01-27-nochng 11/12 tonight vs Kalshi Jan H0 12/13 (PMUS 1c cheap); PMUS Jan hike25 87/88 mirrored Kalshi fully on the Dec 23 print (H-186 trending REJECT). Hypothesis: the nochng mirror leg is quoted off a different (slower) template than hike25 — Dec 22 evening triage killed the Mar/Apr nochng mirrors because those books matched Kalshi H0 exactly, but Jan nochng sits 1c off tonight; if Dec 30 minutes move Kalshi Jan H0 >=2c by T+120m, PMUS nochng pass-through is <50%. Counterparty: PMUS nochng MM on stale template. Why-it-survives: mirror-leg template asymmetry is a computation nobody runs; honest objection: hike25 leg proved wired Dec 23, minutes are usually non-events, and four minutes-lag entries already exist (H-164/168/178/190) — this is the fifth slot. Economics: trigger-only; 2c Kalshi move at <50% pass-through = >=1c gross, fee rebated ~0.22c at 12c, net ~+0.75c; size 19 probationary at 12c (~$2.28), ~$0.14 conditional. Hard window Dec 30-31, verdict Jan 2. Sample: 1 catalyst, pre/T+2m/T+120m/close reads. Pre-arm bar: trigger fires + >=50% catch-up by Dec 31 -> thesis + bayes same day. Falsifier: Kalshi H0 moves >=2c and PMUS nochng mirrors >=80% by T+120m = REJECT; |dKalshi H0|<2c = INCONCLUSIVE.

P5 — Dec CPI print Jan 13 -> PMUS Mar hike25 lag (PMUS, post-rebate). Leg: PMUS rdc-usfed-fomc-2027-03-17-hike25 60/61 tonight (frozen since Dec 19), Kalshi Mar H25 61/62, ZQ Mar direct 71.6%. Hypothesis: the Jan 13 Dec-CPI print (Tier-1, first CPI after the Dec 23 PCE) moves Kalshi Mar >=3c while the frozen PMUS Mar book passes through <50% by T+120m — the M-01 print-response slot on the venue×tenor cell that has frozen through every December catalyst; no CPI-print -> PMUS-Mar entry exists (H-179 is JOLTS, H-188 payrolls, H-190 minutes). Counterparty: PMUS Mar MM stale template. Why-it-survives: freeze pattern documented since Dec 19 across quadruple print; honest objection: post-rebate PMUS fee (~1.4c at 61c unrebated) eats most of a 1.5c gross lag, and by Jan 13 the book may unfreeze. Economics: 3c Kalshi move at <50% pass-through = >=1.5c gross, net ~+0.1c after unrebated fee — thin; value is pattern completion for future CPI prints. Size 4 probationary. Hard window Jan 13-14, verdict Jan 15. Sample: 1 print, pre/T+2m/T+120m/close. Pre-arm bar: trigger + catch-up >=50% by Jan 14 -> thesis + bayes. Falsifier: pass-through >=80% on >=3c Kalshi move = REJECT; |dKalshi|<3c = INCONCLUSIVE.

## Response

### Red-Team Evaluation (Efficient-Market / Model-Error First)

---

#### **P1 — Christmas NBA injury-news stale leg: PHI@LAL Dec 25**
* **Efficient-Market / Model-Error Case:** Four other Christmas NBA legs on PMUS sit right on book consensus. A single marquee game being 8.6c off—and *rising* from 34/37 to 37/38 against the injury news—looks less like a frozen template and more like active sharp flow on PHI (e.g., pricing a higher chance LeBron plays Friday, as his status is unannounced) or noisy Odds API devigging from a -7.5 spread. Furthermore, per the Dec 19 lesson, displayed PMUS depth is indicative; the 63c NO ask may vanish on IOC.
* **Scores (1–5):**
  * (a) Mechanism plausibility: **3** (Single-leg stale template is possible, but rising price suggests active flow.)
  * (b) Falsifiability: **5** (Clean: books moving >=34% PHI rejects; PMUS converging pre-trade = CONFIRM-no-trade.)
  * (c) Novelty: **5** (Dec 25 NBA uncovered; H-062 was Kalshi.)
  * (d) Expected edge / effort: **4** (+7.6c net/contract on 2 pregame reads.)
  * (e) Viability: **3** (Strong net edge during rebate, though exposed to adverse selection if PMUS flow knows something on LeBron.)
  * (f) Meatiness: **4** (~$0.53 expected at 5% cap; Dec 25 catalyst.)
  * (g) Executability: **3** (1c spread, IOC-routable, but indicative depth risk.)

---

#### **P2 — Bowl-season opt-out/portal news lag panel Dec 24–26**
* **Efficient-Market / Model-Error Case:** All six CFB bowl legs are *already* synced to Odds API consensus tonight (1c spreads). That proves PMUS MMs are wired to automated odds feeds for these exact games. The proposer's model error is assuming "holiday staffing" causes automated scrapers to lag >2h when opt-out news breaks.
* **Scores (1–5):**
  * (a) Mechanism plausibility: **2** (Automated feeds don't take Christmas off once wired.)
  * (b) Falsifiability: **4** (Clear >=80% tracking = REJECT, though <2 games moving >=3pp risks INCONCLUSIVE.)
  * (c) Novelty: **5** (Bowls uncovered.)
  * (d) Expected edge / effort: **2** (Tracking 6 games across 3 days for ~+$0.15 conditional.)
  * (e) Viability: **2** (Thin +1.0c net/contract; relies on a conditional lag that may be arb'd instantly.)
  * (f) Meatiness: **2** (~$0.15 probationary; Dec 24–26 catalyst.)
  * (g) Executability: **4** (1c spreads, PMUS-routable, rebated fees.)

---

#### **P3 — Christmas snow placeholder-book quoting**
* **Efficient-Market / Model-Error Case:** An 83c spread (14/97 Chicago) is not a mispriced market—it is a dead book with zero MMs and zero retail flow. Resting bids 5–8c inside "Kalshi-implied fair" (which is itself 11c wide on NYC at 18/29) will almost certainly sit unfilled, or worse, get picked off if a forecast shifts.
* **Scores (1–5):**
  * (a) Mechanism plausibility: **2** (Dead books rarely generate retail fills.)
  * (b) Falsifiability: **4** (Zero fills across 8 cities by Dec 25 = REJECT.)
  * (c) Novelty: **4** (Novelty weather quoting, though S-134 already flagged these as unquoted.)
  * (d) Expected edge / effort: **2** (Quoting 8 cities for near-zero expected fill rate.)
  * (e) Viability: **2** (~0 maker fee, but adverse selection risk and likely zero volume.)
  * (f) Meatiness: **2** (+$0.30–0.80 only *if* filled; Dec 25 catalyst.)
  * (g) Executability: **2** (Maker-only on dead books; unknown fill rate.)

---

#### **P4 — FOMC minutes Dec 30 -> PMUS Jan nochng mirror lag**
* **Efficient-Market / Model-Error Case:** PMUS Jan `nochng` at 11/12 vs Kalshi 12/13 is 1-tick spread/rounding noise, not proof of a separate stale template—especially since `hike25` (87/88) proved fully wired on Dec 23. FOMC minutes rarely move Jan H0 >=2c, and four minutes-lag entries already exist in the ledger.
* **Scores (1–5):**
  * (a) Mechanism plausibility: **2** (1c diff on a 12c leg is noise; `hike25` is wired.)
  * (b) Falsifiability: **3** (High INCONCLUSIVE risk if minutes are a non-event.)
  * (c) Novelty: **1** (5th slot on Dec 30 FOMC minutes lag.)
  * (d) Expected edge / effort: **2** (+0.75c net conditional; ~$0.14 expected.)
  * (e) Viability: **2** (Thin conditional edge on a low-volatility catalyst.)
  * (f) Meatiness: **2** (~$0.14 conditional; Dec 30 catalyst.)
  * (g) Executability: **4** (1c spread, rebated fee.)

---

#### **P5 — Dec CPI print Jan 13 -> PMUS Mar hike25 lag**
* **Efficient-Market / Model-Error Case:** A book frozen during pre-Christmas week (Dec 19–23) will likely unfreeze before a Tier-1 CPI print three weeks out (Jan 13). Even if it lags <50% on a 3c move, post-rebate PMUS fees (~1.4c at 61c) wipe out the 1.5c gross edge, leaving +0.1c net—pure noise.
* **Scores (1–5):**
  * (a) Mechanism plausibility: **3** (Dec 19 freeze is real, but 3-week persistence is a stretch.)
  * (b) Falsifiability: **4** (Tier-1 CPI likely moves Kalshi >=3c.)
  * (c) Novelty: **3** (First CPI->PMUS-Mar, though PMUS Mar lag is already covered by H-179/188/190.)
  * (d) Expected edge / effort: **1** (+0.1c net is zero edge.)
  * (e) Viability: **1** (Unrebated fees kill the trade.)
  * (f) Meatiness: **1** (+0.1c/contract; catalyst 21 days away.)
  * (g) Executability: **3** (1c spread, but uneconomic post-rebate.)

---

### Ranking (Best-First)
1. **P1** — Only candidate with immediate, meaty net edge (+7.6c/contract) and clean falsifiability, despite sharp-flow risk.
2. **P2** — Uncovered bowl catalyst with 1c spreads and rebated fees, though automated feeds likely keep it synced.
3. **P3** — Zero maker fee on novelty weather, but dead books make fills unlikely.
4. **P4** — Redundant 5th minutes-lag slot with 1-tick noise and high INCONCLUSIVE risk.
5. **P5** — Post-rebate fees (~1.4c) consume the entire expected edge (+0.1c net).

**Two Strongest:** **P1** and **P2**.
