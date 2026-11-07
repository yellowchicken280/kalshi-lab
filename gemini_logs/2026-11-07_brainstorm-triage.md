Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

CONTEXT (the lab's standing direction, Nov 5): no sum-of-legs or definitional-identity tests — the edge must be a causal component-to-aggregate link (like a specific Senate race feeding the seats total), targeting a high-volatility window, with the test firing when the component moves. Live testing so far: H-067 (Dec hike leg vs FedWatch level gap) REJECTED today — the gap whipsawed -16.2 → +10.1 → +0.2c in three days; H-073 (Kalshi vs FedWatch move correlation) is 0/3 on sign agreement. H-072 (BTC ladder vs Deribit IV) has 1 of 3 needed above-bar days. H-069 (race → seats ladder) is tracking within ~1.5c, no vol window yet. H-063 (Dec hike taker flow) has 0 scored observations in 4 days. H-062 (NBA moneylines) is 60 legs, 0 at ≥3.5c. H-056 (NFL injury) is dead even (injury 0.51c vs clean 0.47c).

PITCHES:
DRAFT PITCHES — 2026-11-07 hypothesis-daily (for Flash triage; P2 pending PMUS existence check)

P1 — COT positioning fade: the Nov 2→4 FedWatch hike move reverses by Nov 13, and Kalshi's H0 leg follows (trade-track)
Mechanism: Speculators (non-commercials) slashed their net LONG in 30-day Fed funds futures by 381,747 contracts in the week to Nov 3 (net long +410,981 → +29,234; OI −25%) — a 93% unwind of the dovish position — while FedWatch's Dec hike prob rose 74.4% → 82.7% (Nov 2→4). The hike-ward move was positioning-driven (S-043 rule), not information-driven. Positioning moves reverse when the unwind completes; information moves persist. So FedWatch's hike prob should retrace ≥5pp toward its pre-move level (66.9–74.4%) by Nov 13 (next COT release), and Kalshi's Dec leg — which never tracked the positioning move up (H-073 sign agreement 0/3) — is the vehicle: if Kalshi follows the retracement down, H0 (the hold leg) rises.
Counterparty: the speculators unwinding dovish futures positions + the retail flow that bought H25 into the positioning move.
Why-it-survives: nobody wires CFTC positioning into a Kalshi Fed-leg screen; the COT report is weekly/lagged, so the classification is only available after the fact — the edge is on the NEXT move, and the unwind's completion (net long near zero) means the positioning fuel is spent.
Economics: H0 at 24.5c (bid 24/ask 25, 1c spread); a 5pp FedWatch retracement (hike 76.3 → ~71%) implies hold 23.7 → ~29%, so H0 should rise ~5c; taker fee ~1.7c at 25c, net ~+1.8c after spread+fee. Probationary cap: ~26 contracts at 25c (max loss $6.50) → ~$0.47 expected if the retracement lands. Mirror observation (not sized): Jan-H25 (23.5c) should rise as Dec-H25 falls (a Dec hold makes a Jan hike more likely — H-071's path effect).
Catalyst: next COT release Nov 13 (positions as of Nov 10); daily FedWatch closes Nov 7–13.
Exact leg/side: BUY YES KXFEDDECISION-26DEC-H0 at ~25c ask, spread 1c, taker fee ~1.7c at 25c, size ~26 contracts, route marketable via CA egress (Economics category).
Hard window: Nov 7–13, verdict Nov 14. Verdict bar: CONFIRM if FedWatch hike retraces ≥5pp from 76.3% by Nov 13 AND H0 rises ≥3c; REJECT if FedWatch holds ≥74% or H0 doesn't move. Sample: 1 weekly positioning observation, tracked daily (5 reads).
First read today: baseline FedWatch 76.3% (Nov 6), H0 24.5c, Jan-H25 23.5c — on file from H-067/H-071.

P2 — Kalshi Dec-H25 vs PMUS Dec decision: a cross-venue Fed gap with no ZQ basis objection (trade-track)
VERIFIED TODAY: the PMUS Dec Fed event exists (usfed-fomc-2026-12-09, "Fed Decision in December", 5 markets: hike25 / nochng / cut25 / hike50 / cut50). PMUS hike25 Yes ≈ 77/78c (mid ~77.5c) vs Kalshi H25 mid 76.5c → gap ~1.0c today; PMUS nochng Yes ≈ 22/23c (mid ~22.5c) vs Kalshi H0 mid 24.5c → gap ~2.0c (opposite direction). Prices from the gateway events endpoint (outcomePrices = Yes bid/ask); the BBO endpoint returned a server error (code 5) — the first read must pull executable BBOs via pmus_client. Settlement-definition check due on day 1 (S-039 lesson): PMUS hike25 settles Yes on a 25bp increase in the upper bound — verify whether Kalshi H25 is exactly-25 or 25-or-more before any panel point counts.
Mechanism: H-073 shows Kalshi's Dec leg does NOT track FedWatch moves (0/3 sign agreement) — but FedWatch is a ZQ-futures mapping with a basis objection (monthly-average futures vs a discrete meeting outcome). PMUS's Dec decision market is a prediction market on the SAME discrete outcome, so a Kalshi-vs-PMUS gap has no basis objection: if Kalshi H25 sits ≥5c from PMUS's Dec hike-implied price, one venue is wrong on the same contract, and PMUS's deeper book (rebate-backed makers) is the likelier fair.
Counterparty: Kalshi's Dec-leg retail flow vs PMUS's rebate-backed makers.
Why-it-survives: nobody wires a PMUS Fed decision price into a daily Kalshi level check (the lab's Fed cluster keys on FedWatch, not PMUS); the two venues' Fed books have different maker sets and different flows.
Economics: H25 at 76.5c (bid 76/ask 77, 1c spread); a 5c gap vs ~2c taker fee nets ~+2c after spread+fee; probationary cap ~9 contracts at 77c → ~$0.18–0.27 if the gap closes. Small but real; the value is the benchmark — a PMUS-based Fed fair with no ZQ basis.
Catalyst: daily PMUS/Kalshi closes Nov 7–13; CPI print Nov 10; FOMC minutes Nov 18 (outside window).
Exact leg/side: BUY YES KXFEDDECISION-26DEC-H25 if Kalshi sits ≥5c BELOW PMUS's Dec hike-implied price (or BUY YES H0 if Kalshi sits ≥5c above), spread 1c, fee ~2c at 77c, size ~9 contracts, route marketable via CA egress (Economics).
Hard window: Nov 7–13, verdict Nov 14. Verdict bar: CONFIRM if mean |Kalshi − PMUS| ≥5c over 5+ reads; REJECT if ≤2c. Sample: 7 daily reads. Free (PMUS gateway keyless).
First read today: pull the PMUS Dec decision BBOs via pmus_client + compare to Kalshi H25 76.5c / H0 24.5c (gap today ~1–2c, so this is a panel test, not a live trade today).

P3 — BTC ladder IV-sensitivity: the ladder's sigma under-responds to Deribit IV moves (trade-track)
Mechanism: Deribit's short-dated IV crushed from ~40–48% (Nov 5 vintage) to 19.43% (8NOV26 ATM) — a ~55% drop in the implied daily move ($1,911 → ~$770) — while the Kalshi ladder's fitted sigma fell only $150 → $100 (−33%). The ladder under-responds to IV moves: it reprices its sigma by about half the options-implied move. When IV jumps, the ladder's tails are underpriced (too tight); when IV crushes, the tails are overpriced (too wide). The component is the Deribit IV move; the aggregate is the Kalshi ladder's fitted sigma; the vol window is an IV-move day (≥5pp). Distinct from H-072 (which tests the LEVEL gap): this tests the SENSITIVITY — the ladder's response function, not its gap.
Counterparty: Kalshi BTC daily retail flow + a thin maker set that doesn't watch the Deribit surface; the other side is the Deribit institutional vol market.
Why-it-survives: nobody wires a Deribit IV surface into a Kalshi daily binary screen (H-072 wires the level; this wires the sensitivity); the two venues price the same underlying from different data and the ladder's makers update on the index, not the vol surface.
Economics: a tail leg ≥5c from its Deribit-implied probability (H-072 day-1: +7.69c at T75599.99) at ~20c, spread 1c, taker fee ~1c at 20c; probationary cap ~32 contracts → ~$0.96 after fees and spread if the dev closes.
Catalyst: daily Deribit IV closes + the 13:00 ET BTC close, Nov 7–13.
Exact leg/side: the tail leg whose implied probability deviates ≥5c from its Deribit-implied probability on an IV-move day, side per the dev direction, spread ≤2c, fee ~1c, size ~32 contracts, route marketable via CA egress (verify crypto category before any order).
Hard window: Nov 7–13, verdict Nov 14. Verdict bar: CONFIRM if the ladder's sigma moves <50% of the IV-implied move on ≥3 IV-move days (≥5pp) AND ≥1 tail leg sits ≥5c off on those days; REJECT if the ladder's sigma tracks IV moves within 80–120% on ≥4 days. Sample: 7 daily reads (IV-move days subset).
First read today: the Nov 6→7 IV crush is the baseline observation (IV −29pp, ladder sigma −33% vs IV-implied −55%) — a partial response, already leaning toward CONFIRM.

P4 — NFL injury-dev decay into kickoff: does the injury signal live only in the early window? (validation-track)
Mechanism: H-056's panel shows injury games no more deviant than clean games at the counted reads (0.51c vs 0.47c) — but the counted reads are all within 24h of kickoff. The 24h-out snapshot today shows injury devs (mean 0.91c, n=5 games) barely above clean (0.83c, n=6) — the "overreaction" is already small 24h out. The decay test: do injury devs shrink from the 24h-out snapshot to the 1h-out snapshot on the SAME 11 games? If the books converge as kickoff approaches, the injury signal (if any) lives only in the early window — and H-056's null result is because it reads too late, not because the effect doesn't exist.
Counterparty: n/a (validation-track) — adjudicates H-056's timing, not a trade.
Why-it-survives: nobody has compared the same games' devs at two distances from kickoff; the 2h watch's snapshots and this cron's morning reads give two natural timestamps.
Economics: n/a (validation-track; if the decay confirms, the trade would be to fade injury devs at the 24h-out snapshot — a 1.9c dev like NYG@PHI's, faded at a 1c spread + ~1.7c fee, nets ~0c, so the trade would need the decay itself as the exit, not the level).
Catalyst: the Nov 8 morning read (08:46 PT, 1.2h before the 18:00Z kickoffs) on the same 11 games.
Exact leg/side: n/a (validation-track) — the comparison is the Nov 7 24h-out devs (in results/h56_injury_news_2026-11-07.json) vs the Nov 8 1h-out devs.
Hard window: Nov 7–8, verdict Nov 9. Verdict bar: CONFIRM if the injury-game mean |dev| falls by ≥0.3c from 24h-out to 1h-out while the clean-game mean moves <0.1c; REJECT if the injury mean moves <0.1c (no decay) or rises. Sample: 11 games (5 injury, 6 clean) × 2 timestamps. Free (uses the H-056 snapshots; 1 Odds credit for the Nov 8 read, already budgeted).
First read today: the 24h-out devs are on file (injury 0.91c, clean 0.83c).

P5 — PPI print → Dec hike leg: H-070's second print (QUEUED to Nov 13; S-045)
Mechanism: H-070 tests whether the Dec hike leg under-reacts to the Oct CPI print (Nov 10). PPI (Nov 13, 8:30am ET) is the last pre-Dec-FOMC inflation print — the same component-to-aggregate link (a data print causally feeds the policy decision) on a second release. If the leg under-reacts to CPI it likely under-reacts to PPI too (two tradeable prints, not one); if it responds fully to PPI but not CPI, the lag is CPI-specific (the CPI ladder's own repricing crowds out the Fed leg's). The component is the PPI print; the aggregate is the Dec hike leg; the vol window is the Nov 13 05:35 PT read.
Counterparty: the Fed-book makers who price the hike leg off the futures consensus, not the live print (same as H-070).
Why-it-survives: same as H-070 — the PPI print and the Fed decision are priced by different books with different makers and different update speeds; nobody wires a PPI print into a Kalshi hike-leg screen.
Economics: a lag of 5c+ on the Dec hike leg (spread 1c, taker fee ~2c at ~77c) nets ~2–3c after fees; probationary cap ~9 contracts → ~$0.20–0.30. The value is the second observation for H-070's mechanism.
Catalyst: Oct PPI, Fri Nov 13, 8:30am ET.
Exact leg/side: BUY YES KXFEDDECISION-26DEC-H25 (if the print is hot and the leg hasn't moved) or BUY YES H0 (if cool), at the executable ask, spread ≤2c, size at the probationary cap, route marketable via CA egress (Economics).
Hard window: Nov 13 (one-time read), verdict Nov 14. Verdict bar: CONFIRM if |ΔKalshi| < 50% of |ΔFedWatch| while |ΔFedWatch| ≥5c, or opposite sign; REJECT if |ΔKalshi| ≥80% of |ΔFedWatch|. Sample: 1 release (the second observation for H-070's mechanism).
First read: Nov 13 (QUEUED; confirmation due Nov 12 — verify the PPI release time + the 05:35 PT read owner).

KILLED AT DRAFTING (do not recycle):
- NBA slate-size dev scaling: the first 4 daily reads already contradict it (7-game slate 1.25c > 9-game slate 0.95c; 2-game slate 0.30c) — the capacity story is dead before drafting.
- YoY/base-effect CPI pitch: learnings already killed it (Oct 2025 CPI never published, so the YoY base is uncomputable).
- H-069 count-anchored successor: H-069 already covers the Nov 9–10 count updates within its window; a separate hypothesis would be a dupe.

---

## Flash response (gemini-3.8-flash, thinking-level low)

### Efficiency-First Red-Team Analysis

#### P1: COT Positioning Fade
* **The Proposer's Error:** Treating a weekly CFTC snapshot as an actionable microstructural edge. The Nov 3 COT report reflects positions through Tuesday, Nov 3; you are reading it on Nov 7. The massive unwind already happened. Speculator positioning is non-stationary and does not have an elastic anchor to 0; they sold because fundamental terminal rate expectations shifted, not purely out of transient balance-sheet distress. Moreover, attributing FedWatch's hike to positioning while Kalshi completely decoupled (H-073 0/3 sign agreement) directly contradicts the thesis that Kalshi will track FedWatch on the way down.
* **Scoring:**
  * (a) Mechanism Plausibility: **1/5** (Lagged report, arbitrary mean-reversion assumption, ignores that positioning drives price discovery rather than just noise).
  * (b) Falsifiability: **4/5** (Clean target numbers: retraces $\ge 5$pp vs holds $\ge 74\%$).
  * (c) Novelty: **4/5** (Novel component, but ignores H-073 failure modes).
  * (d) Expected Edge / Effort: **1/5** (Massive collection/interpretation effort for a sub-$0.50 theoretical expectation).
  * (e) Viability: **1/5** (No edge after taker fees; retail/makers will not hand over 5c on a stale CFTC print).
  * (f) Meatiness: **1/5** (26 contracts probationary cap; zero institutional scale; capacity is miniscule).
  * (g) Executability: **3/5** (Legs exist, but 1c spread + 1.7c taker fee destroys the expected 1.8c edge immediately).

#### P2: Kalshi Dec-H25 vs PMUS Dec Decision
* **The Proposer's Error:** Mistaking book-depth friction and tick rules for a tradeable divergence. The observed gap today is 1.0c on hike and 2.0c on hold—entirely within the 1c bid/ask spread and transaction fees of Kalshi (taker fee $\sim 2\text{c}$) plus PMUS taker fees. Furthermore, assuming PMUS is the "fair" price assumes away PMUS's own maker inventory skew and liquidity constraints. If the gap blows out to $\ge 5\text{c}$, it is almost certainly a contract settlement definition mismatch (e.g., exact 25bp vs $\ge 25\text{bp}$, unverified per S-039) rather than pure un-arbitraged cash on the table.
* **Scoring:**
  * (a) Mechanism Plausibility: **3/5** (Valid cross-venue discrete comparison eliminating ZQ basis, but current delta is noise).
  * (b) Falsifiability: **5/5** (Strict metric: mean gap $\ge 5\text{c}$ confirms, $\le 2\text{c}$ rejects).
  * (c) Novelty: **3/5** (Standard cross-venue mapping; breaks the "no definitional identity/parity tests" spirit, but checks discrete contracts).
  * (d) Expected Edge / Effort: **3/5** (Clean automated pull via API once endpoints are wired).
  * (e) Viability: **2/5** (Net edge after round-trip fees on both sides is non-existent unless mispricing reaches $\ge 6\text{c}$).
  * (f) Meatiness: **2/5** (At 5% portfolio, Kalshi limits and PMUS liquidity will choke out capacity to a few tens of dollars).
  * (g) Executability: **2/5** (Requires simultaneous execution across Kalshi and PMUS; leg-risk is severe; BBO endpoint is already throwing server 500 errors).

#### P3: BTC Ladder IV-Sensitivity
* **The Proposer's Error:** Assuming a linear transfer function between ATM Deribit IV and the tail strikes of a discrete daily binary ladder. Kalshi daily BTC markets settle on a specific CF Benchmarks/BRR index snapshot at 13:00 ET. Binary tails over short horizons (1-day to expiry) do not price off a log-normal Black-Scholes surface with flat IV; they embed jump risk, intraday drift, and sticky local-vol skew. Deribit IV crushing 55% while the Kalshi ladder moves 33% isn't an "under-response"—it is the standard mathematical compression of a discrete jump process where ATM implied vol drops faster than physical tail risk.
* **Scoring:**
  * (a) Mechanism Plausibility: **3/5** (Real vol discrepancy, but conflates ATM IV move with tail binary jump probability).
  * (b) Falsifiability: **4/5** (Quantifiable test: $\Delta\sigma_{\text{ladder}} < 50\%$ of $\Delta\sigma_{\text{Deribit}}$ on $\ge 3$ days).
  * (c) Novelty: **4/5** (Tests second-moment sensitivity rather than static level).
  * (d) Expected Edge / Effort: **3/5** (Moderate effort; math model required to map IV surface to binary strike).
  * (e) Viability: **2/5** (Kalshi crypto taker fees and wide retail tail spreads eat the theoretical 5c mispricing).
  * (f) Meatiness: **3/5** (BTC contracts have reasonable volume; viable at $5\%$ if edge is real).
  * (g) Executability: **3/5** (Execution on deep tail strikes suffers from extreme illiquidity, wide spreads, and quote fades).

#### P4: NFL Injury-Dev Decay into Kickoff
* **The Proposer's Error:** Confirmation bias through timeframe slicing. The initial hypothesis (H-056) failed (0.51c vs 0.47c difference). Now the hypothesis is being retrofitted: "the edge must have already decayed before we looked." The 24h-out delta between injury (0.91c) and clean (0.83c) is 0.08c—which is purely random sampling noise across 11 games. Attempting to measure a decay of $\ge 0.3\text{c}$ on an underlying signal of $0.08\text{c}$ is measuring phantom statistical drift.
* **Scoring:**
  * (a) Mechanism Plausibility: **2/5** (Hypothesis chasing a dead effect; baseline 24h gap is indistinguishable from zero).
  * (b) Falsifiability: **5/5** (Explicit numeric criteria over 11 matched games).
  * (c) Novelty: **2/5** (Epicycle on dead H-056).
  * (d) Expected Edge / Effort: **1/5** (Zero direct trade edge; validation-only).
  * (e) Viability: **1/5** (Explicitly admits trading this nets $\sim 0\text{c}$ after $1\text{c}$ spread and $1.7\text{c}$ fees).
  * (f) Meatiness: **1/5** (Zero capacity, un-tradeable).
  * (g) Executability: **1/5** (Not designed to be executed).

#### P5: PPI Print $\rightarrow$ Dec Hike Leg (Queued to Nov 13)
* **The Proposer's Error:** Double-dipping on an unproven lag mechanism. The proposer assumes that because they queued H-070 (CPI), PPI provides an identical second observation. In reality, PPI rarely shifts FOMC hike probabilities unless CPI was ambiguous. Furthermore, Fed funds futures (ZQ) price PPI algorithmic flow in milliseconds. The idea that Kalshi will sit idle for minutes allowing a manual CA-routed taker order to capture a 5c lag assumes market makers on Kalshi are completely unhedged or dead. If the lag exists, it is within the spread.
* **Scoring:**
  * (a) Mechanism Plausibility: **3/5** (Legitimate causal macro link; aligns with standing component-to-aggregate mandate).
  * (b) Falsifiability: **4/5** (Single-event deterministic test: under-reacts $<50\%$ vs responds $\ge 80\%$).
  * (c) Novelty: **2/5** (Copy-paste of H-070 mechanism on secondary inflation metric).
  * (d) Expected Edge / Effort: **3/5** (Low effort since H-070 harness can be reused).
  * (e) Viability: **2/5** (Latency and taker fees will make execution negative EV in live conditions).
  * (f) Meatiness: **2/5** (Micro position cap: 9 contracts, $\sim \$0.25$ theoretical payout).
  * (g) Executability: **3/5** (Liquid event, but adverse selection will wipe out any manual taker order on the print).

---

### Scorecard Summary Table

| Pitch | (a) Mech | (b) Fals | (c) Nov | (d) Edge/Eff | (e) Viab | (f) Meat | (g) Exec | Total (/35) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **P3: BTC IV-Sensitivity** | 3 | 4 | 4 | 3 | 2 | 3 | 3 | **22** |
| **P5: PPI Macro Lag** | 3 | 4 | 2 | 3 | 2 | 2 | 3 | **19** |
| **P2: Kalshi vs PMUS Fed**| 3 | 5 | 3 | 3 | 2 | 2 | 2 | **20** |
| **P1: COT Positioning** | 1 | 4 | 4 | 1 | 1 | 1 | 3 | **15** |
| **P4: NFL Injury Decay** | 2 | 5 | 2 | 1 | 1 | 1 | 1 | **13** |

---

### Ranked Hypotheses

1. **P3 — BTC ladder IV-sensitivity:** Cleanest causal structural test (vol surface $\rightarrow$ discrete tail aggregate), highly active underlying asset with sufficient daily events, and avoids macro calendar crowding.
2. **P2 — Kalshi Dec-H25 vs PMUS Dec decision:** Direct cross-venue parity test removing the ZQ basis issue, with clear, quantitative rejection criteria.
3. **P5 — PPI print $\rightarrow$ Dec hike leg:** Legitimately satisfies the causal component-to-aggregate directive, though execution risk on macro releases is high and capacity is small.
4. **P1 — COT positioning fade:** Relies on stale weekly reports, weak directional assumptions, and ignores H-073's proven decoupling.
5. **P4 — NFL injury-dev decay into kickoff:** An un-tradeable post-hoc rationalization of a dead hypothesis (H-056) chasing an 8-tick delta that is pure noise.

---

### The Two Strongest Hypotheses

* **P3 (BTC Ladder IV-Sensitivity):** It is the only pitch that models a genuine microstructural mechanism (implied volatility transmission across venues) rather than chasing backward-looking data prints or dead edges. It strictly adheres to the component-to-aggregate rule (Deribit IV surface shift $\rightarrow$ Kalshi distribution parameter update).
* **P2 (Kalshi Dec-H25 vs PMUS Dec Decision):** It isolates the true pricing engine of prediction markets without ZQ-futures basis interference. Even as a tracking study, resolving whether PMUS rebate-backed makers lead Kalshi retail provides an immediate baseline for the entire rates cluster.
