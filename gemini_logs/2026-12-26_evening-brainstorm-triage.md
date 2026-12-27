# 2026-12-26 evening brainstorm triage (Hydrogen)

## Prompt
Red-team these candidate prediction-market hypotheses (evening run Dec 26, 2026; PMUS 70% taker rebate ends Dec 31, net fee coefficient 0.02085 vs Kalshi 0.07; probationary size ~$2.50 max loss; trade bar +EV after fees; NO-side PMUS route unverified, build queued by Dec 30). Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. Context: morning entered H-207 (Dec27 NBA B2B panel), H-208 (BTC wk Jan1 $48k NO vs Deribit), H-209 (Mar hike25 basis convergence); sports stale-book family just REJECTED (H-193/194/199, PMUS pass-through 83-101%; tonight every Dec27 NFL/NBA, MNF, Dec28-29 bowl leg within 1.1c of devig consensus, no cheap YES >=1.5c). For each pitch score 1-5 on: (a) mechanism plausibility, (b) falsifiability, (c) novelty vs ledger, (d) expected edge per collection effort, (e) viability after fees with persistent counterparty, (f) meatiness/capacity/catalyst closeness, (g) executability at named leg/spread/fee. Rank best-first, one-line reasons, name the TWO strongest. Note: only ONE more entry is needed to reach today's 4/day floor, so be strict — a pitch that is merely the least-bad should score low.

P1 — PMUS Apr 2027 hike25 rich vs ZQ direct bucket, NO fade into Dec28 reopen/minutes. Leg rdc-usfed-fomc-2027-04-28-hike25 YES 25/26 (nochng 63/64, residual cut/hike50 ~11c mids); ZQ Apr direct hike bucket 22.8% (Dec23 close, holiday-stale), Kalshi Apr H25 23/24 corroborates rich PMUS. Mechanism: outer-tenor PMUS flow anchors Apr to Mar (62/63) narrative, MM pegs PMUS-Kalshi gap not STIR. Counterparty: pause-after-Jan narrative flow + MM. Why-survives: cross-asset arb capital lockup, rebate cuts fee to 0.39c. Economics: BUY NO ask 75c, fair NO 77.2, net +1.8c/contract, size 3 ($2.25), ~+$0.05; NO-route gated, paper-log if unverified Dec30. Catalyst Dec28 CME reopen + Dec30 minutes + Dec31 claims, verdict Jan2, hard window Dec26-31. Pre-arm: Dec28 recompute ZQ Apr bucket, arm only if dev >=2.5c bid-side + NO route verified. Sample 1 leg, 8 snapshots, Jan/Mar/Apr panel.

P2 — Dec27 NFL inactives-lag panel (H-198 unscored successor, read owner fixed). 9 games PMUS aec-nfl-*-2026-12-27-v2, all spreads 1c, tonight devs vs consensus -1.9..+0.4c (ARI +0.4 best); MNF NYG 28/29 vs fair 30.0 (+1.0). Mechanism: inactives drop 11:30 ET Dec27, books move on QB/OL news, PMUS MM bandwidth on 9 simultaneous games lags <50% at +60m. Counterparty: PMUS MM template quotes. Why-survives: simultaneous-news bandwidth, channel H-193/194 lacked (they were book-open, not timestamped news). Economics: trigger leg dev >=2c, net >=+1.5c after 0.5c rebated fee, size 5/leg, ~+$0.08/leg. Trade: triggered cheap YES only, spread <=2c, IOC. Pre-arm: dev >=1.5c net persisting to pregame -> thesis+bayes+gate same day. Test: baseline tonight + Dec27 11:30/12:30/pregame reads (Odds 3 credits), owner = Dec27 morning hypothesis run + 2h watch (named, H-198 lesson). Verdict Dec28: CONFIRM >=1 game consensus moves >=3pp post-inactives with PMUS pass-through <50% at +60m or pregame dev >=2c; REJECT pass-through >=80% all movers + devs <1c; INCONCLUSIVE no >=3pp move.

P3 — Dec30-31 bowl news-lag panel (H-203 slate successor, settles inside rebate window). 7 games: LOU 26/27, PENNST 38/39, MIA 51/52 (Dec30); FL 57/59, SMU 30/32, USC 52/53, BAYL 40/42 (Dec31), spreads 1-2c. Mechanism: opt-out/portal/QB news Dec27-30 moves book consensus, non-marquee bowl PMUS legs lag. Counterparty: PMUS MM + retail bowl flow. Why-survives: team-specific news, no wired consensus feed. Economics: target dev >=2c net >=+1.4c after ~0.5c fee, size 5, ~+$0.07/leg. BUT H-194/H-203 evidence: bowl pass-through 83-101%, Duke converged tonight (30/31 vs 30.8). Pre-arm dev >=1.5c net pregame. Test baseline tonight + Dec28/29/pregame (2 Odds credits), verdict Jan1, CONFIRM/REJECT bars as P2.

P4 — FOMC minutes Dec30 -> Apr nochng pass-through lag vs Mar. Leg rdc-usfed-fomc-2027-04-28-nochng 63/64 (Mar nochng 34/35, Jun nochng 62/63; H-206 tests Jun hike/nochng on print shocks). Mechanism: minutes tone reprices Mar first, Apr nochng (non-flagship hold leg) pass-through <50% in 2h. Counterparty: flagship-leg flow. Why-survives: nochng legs unwatched vs hike legs. Economics: contingent, 3pp Mar move at <50% pass-through leaves >=1.5c gross, net ~+1.0c, size 4, ~+$0.04. Trade triggered cheap YES nochng ask <=65c spread <=2c. Pre-arm Mar nochng moves >=3pp on minutes + Apr dev >=1.5c net at +2h. Test Dec29 baseline + Dec30 minutes +2h/close, verdict Jan2. Sample 1 event, 3-tenor panel. Risk: minutes rarely move ZQ >=3pp (Tier-2 base rate, H-157/165 lesson).

P5 — BTC wk Jan1 $50.5k ladder kink vs smooth smile. PMUS cpc-btc-above-wk-2027-01-01-50500 YES 36/37; neighbors 50000 43/44, 51000 31/32; density P(50-50.5k)=7.0c vs P(50.5-51k)=5.0c, probit-interp fair 37.4 vs ask 37. Mechanism: round-number $50k strike clustering / MM flat-vol quoting kinks density above spot ($49,296). Counterparty: retail upside flow. Why-survives: nobody wires Deribit smile to weekly digitals (H-208 slot, different strike/side YES). Economics: gross +0.4c, fee 0.49c rebated, net ~-0.1c at ask — below +EV floor unless Deribit smile fair >=38.5. Trade BUY YES ask <=37 only if Dec28 Deribit recheck fair-ask >=1.5c. Verdict Jan2, window Dec26-Jan1.

## Response
### Red-Team Assessment (Efficient-Market / Model-Error First)

**P1 — PMUS Apr 2027 hike25 rich vs ZQ direct bucket (NO fade)**
* **Model-error case:** ZQ Apr (22.8%) is from the Dec 23 close (3-day holiday-stale), whereas PMUS (25/26) and Kalshi (23/24) are live Dec 26 quotes. Extracting a single outer-tenor meeting bucket from ZQ requires path/residual assumptions (~11c cut/hike50 mids), so a 2.2c gap vs stale ZQ—and only 1–2c vs Kalshi—is almost certainly benchmark staleness/model error.
* **Scores:** (a) 2, (b) 4, (c) 2, (d) 2, (e) 3, (f) 3, (g) 1 — **Total: 17/35**

**P2 — Dec27 NFL inactives-lag panel**
* **Model-error case:** The sports stale-book family was just rejected (H-193/194/199, 83–101% pass-through), and tonight every Dec 27 NFL leg is within 1.1c of consensus. NFL 11:30 ET inactives are the most automated, syndicated timestamped event in US sports betting; assuming PMUS MMs lag <50% at +60m underestimates automated odds-feed ingestion.
* **Scores:** (a) 2, (b) 5, (c) 2, (d) 3, (e) 3, (f) 4, (g) 4 — **Total: 23/35**

**P3 — Dec30-31 bowl news-lag panel**
* **Model-error case:** H-194/H-203 already proved bowl pass-through is 83–101%, and Duke converged tonight (30/31 vs 30.8). There is no structural reason Dec 30–31 bowls will lag consensus when Dec 28–29 bowls did not.
* **Scores:** (a) 1, (b) 4, (c) 1, (d) 2, (e) 2, (f) 3, (g) 4 — **Total: 17/35**

**P4 — FOMC minutes Dec30 -> Apr nochng pass-through lag vs Mar**
* **Model-error case:** FOMC minutes are Tier-2 releases that rarely move ZQ >=3pp (H-157/165). Even on a surprise, PMUS MMs co-quote the Mar/Apr/Jun curve off the same macro/STIR feed, making a 2-hour <50% pass-through lag on Apr nochng unlikely.
* **Scores:** (a) 2, (b) 4, (c) 2, (d) 1, (e) 2, (f) 2, (g) 4 — **Total: 17/35**

**P5 — BTC wk Jan1 $50.5k ladder kink vs smooth smile**
* **Model-error case:** Probit interpolation between 50k and 51k assumes a smooth density, ignoring real-world $50k barrier/gamma clustering. Worse, even by the proposer's own model, fair (37.4) vs ask (37) is +0.4c gross and **-0.1c net** after the 0.49c fee—failing the +EV bar.
* **Scores:** (a) 2, (b) 4, (c) 2, (d) 1, (e) 1, (f) 2, (g) 4 — **Total: 16/35**

---

### Ranking (Best-First)
1. **P2 (23/35)** — Cleanest falsifiability, YES-only executable tomorrow inside the rebate window, and tests a distinct timestamped news channel (11:30 ET inactives) rather than book-open.
2. **P1 (17/35)** — Has a real STIR benchmark if ZQ is refreshed Dec 28, but severely penalized by the unverified NO-side route right at the Dec 30/31 deadline.
3. **P4 (17/35)** — Executable YES-only, but very low base rate of >=3pp minutes moves and negligible +$0.04 EV.
4. **P3 (17/35)** — Direct successor to a just-rejected bowl family (83–101% pass-through) with no new mechanism.
5. **P5 (16/35)** — Currently -0.1c net (-EV) at the ask and relies on probit smoothing over a major $50k strike.

**Two Strongest:** **P2** and **P1** (though only **P2** is cleanly executable without unverified infrastructure, and even P2 should be treated as a strict, high-bar test).
