# 2026-12-25 evening brainstorm triage (gemini-4-hydrogen, low)

## Prompt
Red-team these candidate prediction-market hypotheses (evening run 2026-12-25, PMUS 70% API taker rebate through Dec 31, rebated fee coefficient 0.02085 vs Kalshi 0.07; triage floor is +EV after fees at executable prices; arming gates unchanged). Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility; (b) falsifiability; (c) novelty vs existing ledger (context below); (d) expected edge per unit of collection effort; (e) viability after fees with a persistent counterparty; (f) meatiness — capacity/dollars at probationary size and catalyst closeness; (g) executability at named leg/spread/fee. Rank best-first with one-line reasons and name the TWO strongest. Total each /35.

Ledger context (do not duplicate): H-192 Sunday Dec 27 NFL inactives lag panel PMUS; H-194 bowl opt-out panel Dec 24-26; H-198 Christmas NFL panel; H-199 Illinois bowl YES level Dec 26; H-200 Dec 26 NBA listing panel (evening read: PMUS tracked book-open, MEM 69/71->75/76 vs consensus 74.3, trending REJECT); H-201 payrolls Jan 8 -> PMUS Jan nochng; H-202 PMUS BTC Dec 28-31 shoulder digitals vs Deribit; H-190 minutes Dec 30 -> PMUS Mar; H-178 minutes -> PMUS Apr; H-180 claims Dec 31 -> PMUS Apr; H-170 claims -> Jan H25; H-191/H-196 Jan level/mirror; H-195 CPI T-0.1 spread. Morning entered H-200/H-201/H-202; evening owes 2 for the 4/day floor (shared, at least 2 PMUS-routable already met).

P1. Dec 28-29 bowl news-lag panel (uncovered catalyst; H-194 covers Dec 24-26 only). PMUS legs vs Odds devig consensus Dec 25 evening: Duke aec-cfb-duke-arz-2026-12-28 32/33 vs 34.4% (cheap, gross +1.4c at ask, rebated fee 0.46c, net +0.94c); Army 47/48 vs 45.8 rich; ECU Dec 29 15/16 vs 16.4; OkSt Dec 29 44/46 vs 44.7. Mechanism: bowl opt-out/portal/coaching news Dec 26-28 moves books >=3pp, PMUS MM templates lag <50% pass-through (non-marquee bowls, thin attention). Counterparty: PMUS MM + holiday retail. Why-it-survives: 4-leg devig cross-check nobody wires; Duke already cheap at baseline. Economics: net ~+0.9c/contract on Duke today, size 8 probationary ~$2.64 max loss, ~+$0.08 expected if gap holds; trigger legs >=1.5c net. Trade shape: BUY YES cheap leg ask<=33c Duke (or triggered leg), spread 1c, IOC pmus_trade.py; NO-side route unverified, YES-side only unless verified. Hard window Dec 26-29, verdict Dec 30. Verdict bar: CONFIRM >=1 game books move >=3pp with PMUS pass-through <50% at +90m or pregame dev >=2c; REJECT all pregame devs <1c and pass-through >=80%; INCONCLUSIVE no >=3pp move. Sample 4 games, 3 reads. Pre-arm: pregame dev >=1.5c net persists -> thesis+bayes+gate same day (never arm on first dev).

P2. Monday Dec 28 MNF NYG@DET inactives/weather lag (H-192 is Sunday slate only; Monday standalone primetime is a different attention regime — but marquee). PMUS aec-nfl-nyg-det-2026-12-28-v2 28/29 vs consensus NYG 29.6% (gross +0.6c at ask, fee 0.41c, net +0.19c — inside devig noise today). Mechanism: Dec 28 inactives (90 min pregame) move books, PMUS lags. Counterparty: PMUS MM. Why-it-survives: standalone game, inactives timestamp cross-check. Economics: only trigger economics matter: 3pp book move <50% pass-through leaves >=1.5c gross, net ~+1.1c, size 5, ~+$0.06. Hard window Dec 28-29, verdict Dec 30. Bar: CONFIRM book move >=3pp inactives window with pass-through <50%; REJECT pass-through >=80% or dev <1c pregame; INCONCLUSIVE move <3pp. Sample 1 game. Pre-arm: trigger >=1.5c net persisting to pregame read.

P3. Saturday Dec 26 NFL level+inactives: WAS@MIN PMUS aec-nfl-was-min-2026-12-26-v2 24/25 vs consensus WAS 25.7% (gross +0.7c, fee 0.39c, net +0.31c); CIN@IND 79/80 vs CIN 77.5 rich (fade needs NO side, unverified). Mechanism: Saturday non-marquee legs, Dec 26 inactives lag; WAS already cheap. Counterparty: PMUS MM holiday templates. Why-survives: devig cross-check, Saturday attention split with bowls/NBA. Economics: net +0.31c today size 8 ~+$0.02; trigger leg net >=1c. Hard window Dec 26-27, verdict Dec 28. Bar: CONFIRM pregame dev >=1.5c net on a leg or >=3pp move <50% pass-through; REJECT devs <1c; INCONCLUSIVE no move and dev 1-1.5c. Sample 2 games. Pre-arm: Dec 26 pregame dev >=1c net persists. Novelty risk: Saturday panel was triaged out Dec 24 as H-192 duplicate; level gap is new evidence.

P4. Claims Dec 31 (last rebate day) -> PMUS Jan nochng YES mirror lag. Leg rdc-usfed-fomc-2027-01-27-nochng 11/12 vs ZQ hold bucket 15.0% (Dec 23 close; Dec 24 settle unpublished). Mechanism: holiday claims surprise moves ZQ Jan bucket, non-flagship nochng leg lags hike25 leg (H-186 mirror mechanism was REJECTED Dec 24 — mirror wired on Dec 23 print; this pitch must overcome that). Counterparty: flagship-only MMs. Economics: level gap already H-196's trade; incremental claims-lag net ~+0.5c if bucket moves 2pp and leg lags half, fee 0.22c rebated, size 10, ~+$0.05. Hard window Dec 31-Jan 2, verdict Jan 3. Bar: CONFIRM bucket move >=2pp with nochng pass-through <50% at +2h; REJECT >=80%; INCONCLUSIVE bucket move <2pp. Pre-arm: trigger fires -> thesis+bayes+gate Dec 31.

P5. Week 18 Jan 2-3 starters/rest-news panel PMUS (post-rebate, unrebated fee coeff 0.0695). Mechanism: playoff-seeding/rest announcements Dec 28-Jan 2 move books >=4pp on locked-seed teams, PMUS templates lag. Counterparty: PMUS MM + retail anchoring on team quality. Why-survives: seeding-scenario computation + announcement timestamp cross-check. Economics: 4pp move <50% pass-through leaves >=2c gross, unrebated fee ~1.7c at mid prices eats most, net ~+0.3c, size 5/leg — fee crush is the honest problem. Hard window Dec 28-Jan 3, verdict Jan 4. Bar: CONFIRM >=2 legs trigger dev >=2c pregame; REJECT all devs <1c; INCONCLUSIVE <2 announcements. Sample up to 6 legs. Pre-arm: dev >=2c net (unrebated) persisting pregame.

## Response
### Red-Team Evaluation (Evening Run 2026-12-25)

---

#### **P1. Dec 28–29 Bowl News-Lag Panel**
* **Efficient-Market / Model-Error Critique:** Duke at 32/33 vs. 34.4% devig consensus (+0.94c net) is easily explained by devigging method error (e.g., power vs. multiplicative on a 34% underdog) or stale/outlier books in the consensus. Moreover, H-200’s evening read showed PMUS tracked book-open on NBA, indicating PMUS MMs wire sportsbook feeds rather than relying on stale holiday templates.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Non-marquee bowls have thinner attention than NBA/NFL, though H-200 suggests MMs are wired to books.
  * (b) Falsifiability: **4/5** — 4-game sample, 3 reads, hard Dec 26–29 window, clear ≥3pp / <50% pass-through bar.
  * (c) Novelty vs. ledger: **4/5** — H-194 covers Dec 24–26 only; Dec 28–29 is an uncovered slate.
  * (d) Expected edge / collection effort: **3/5** — Moderate effort (4 games, 3 reads) with Duke already +0.94c net today.
  * (e) Viability after fees: **3/5** — Rebated fee (0.46c on Duke) leaves +0.94c net today and ≥1.5c on triggers.
  * (f) Meatiness: **3/5** — Size 8 probationary (~$2.64 max loss, ~+$0.08 EV) is small, but 4-game panel with Dec 26–29 catalyst is decent.
  * (g) Executability: **3/5** — 1c spread on Duke (32/33), IOC `pmus_trade.py`, YES-side only (unverified NO-side blocks fading rich Army 47/48).
* **Total: 23/35**

---

#### **P5. Week 18 Jan 2–3 Starters/Rest-News Panel (Post-Rebate)**
* **Efficient-Market / Model-Error Critique:** Even if MMs lag 50% on a 4pp rest announcement (2c gross), the post-rebate fee (~1.7c at mid prices) leaves +0.3c net—smaller than typical devigging/model error on NFL Week 18 lines, leaving zero margin of safety against adverse selection.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Seeding/rest announcements genuinely move lines ≥4pp and tiebreaker complexity can cause temporary lag.
  * (b) Falsifiability: **4/5** — Up to 6 legs, clear ≥2c net pregame bar, Jan 4 verdict.
  * (c) Novelty vs. ledger: **4/5** — Uncovered Week 18 Jan 2–3 slate and distinct rest/seeding catalyst.
  * (d) Expected edge / collection effort: **2/5** — Tracking seeding scenarios across 6 games for ~+0.3c net/leg is poor ROI on effort.
  * (e) Viability after fees: **1/5** — Unrebated fee coeff (0.0695) crushes 85% of a 2c gross edge.
  * (f) Meatiness: **2/5** — Size 5/leg, ~+0.3c net/leg, Jan 2–3 catalyst is furthest out.
  * (g) Executability: **2/5** — No specific legs/spreads named yet; unrebated fees make mid-price legs nearly untradable.
* **Total: 18/35**

---

#### **P2. Monday Dec 28 MNF NYG@DET Inactives/Weather Lag**
* **Efficient-Market / Model-Error Critique:** NYG 28/29 vs. 29.6% (+0.19c net) is pure devig noise. Assuming PMUS MMs will lag during the 90-minute pregame window of a standalone Monday Night Football primetime game ignores that MNF is the most heavily automated, arb'd NFL window of the week.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** — Standalone MNF primetime is marquee; MMs are maximally alert.
  * (b) Falsifiability: **3/5** — Clear bar (≥3pp move, <50% pass-through), but N=1 game carries high INCONCLUSIVE risk.
  * (c) Novelty vs. ledger: **3/5** — H-192 is Sunday only, though same NFL inactives mechanism.
  * (d) Expected edge / collection effort: **2/5** — Watching a single MNF game for a low-probability 3pp inactive surprise.
  * (e) Viability after fees: **2/5** — +0.19c net today is non-viable; +1.1c conditional net won't survive MNF MMs.
  * (f) Meatiness: **2/5** — Size 5, ~+$0.06 conditional EV, N=1 game.
  * (g) Executability: **3/5** — 28/29 1c spread, rebated fee 0.41c, YES-side executable.
* **Total: 17/35**

---

#### **P4. Claims Dec 31 → PMUS Jan `nochng` YES Mirror Lag**
* **Efficient-Market / Model-Error Critique:** H-186 (the mirror-lag mechanism) was already **REJECTED Dec 24** because the mirror wired on the Dec 23 print, and the baseline level gap (11/12 vs. 15.0%) is already H-196's trade. That leaves ~+0.5c EV contingent on weekly claims moving ZQ by ≥2pp *and* a previously falsified lag reappearing.
* **Scores:**
  * (a) Mechanism plausibility: **1/5** — H-186 mirror mechanism was rejected Dec 24 with no new reason to expect un-wiring.
  * (b) Falsifiability: **4/5** — Clean Dec 31 event and clear ≥2pp / <50% pass-through bar at +2h.
  * (c) Novelty vs. ledger: **1/5** — Level gap is H-196; mirror lag is rejected H-186; claims-to-PMUS is H-180/H-170.
  * (d) Expected edge / collection effort: **2/5** — ~+$0.05 conditional EV on a low-probability 2pp ZQ move.
  * (e) Viability after fees: **3/5** — Rebated fee 0.22c is cheap, but MMs already wired the mirror.
  * (f) Meatiness: **2/5** — Size 10, ~+$0.05 EV, Dec 31 catalyst.
  * (g) Executability: **3/5** — 11/12 1c spread, 0.22c rebated fee, YES-side.
* **Total: 16/35**

---

#### **P3. Saturday Dec 26 NFL Level+Inactives (WAS@MIN, CIN@IND)**
* **Efficient-Market / Model-Error Critique:** WAS@MIN at 24/25 vs. 25.7% (+0.31c net) is devig noise, and fading rich CIN@IND (79/80 vs. 77.5%) requires the unverified NO-side. This panel was already triaged out Dec 24 as an H-192 duplicate; a +0.31c level gap does not change that.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** — Saturday NFL inactives are still heavily automated by MMs.
  * (b) Falsifiability: **3/5** — 2-game sample, clear bars, fast Dec 26–27 window.
  * (c) Novelty vs. ledger: **1/5** — Triaged out Dec 24 as H-192 duplicate.
  * (d) Expected edge / collection effort: **2/5** — +0.31c net today (~+$0.02 EV), and CIN@IND isn't tradable.
  * (e) Viability after fees: **2/5** — +0.31c net cannot survive adverse selection.
  * (f) Meatiness: **2/5** — Size 8, ~+$0.02 EV, effectively 1 tradable leg.
  * (g) Executability: **2/5** — WAS 24/25 is 1c spread, but CIN@IND fade needs unverified NO-side.
* **Total: 14/35**

---

### Ranking (Best-First)
1. **P1 (23/35)** — Only candidate with uncovered slate novelty, rebated fee viability, and an existing +0.94c net baseline leg.
2. **P5 (18/35)** — Novel Week 18 rest/seeding catalyst, but severely handicapped by post-rebate fee crush (~1.7c fee leaving +0.3c net).
3. **P2 (17/35)** — Uncovered MNF window, but +0.19c baseline is noise and primetime MMs are unlikely to lag.
4. **P4 (16/35)** — Relies on a mirror-lag mechanism already rejected in H-186 and a level gap already owned by H-196.
5. **P3 (14/35)** — Previously triaged H-192 duplicate with +0.31c noise and an unexecutable NO-side leg.

**Two Strongest:** **P1** and **P5** (noting P5 only clears the floor if post-rebate net edge ≥2c actually materializes).
