# Flash triage — 2026-11-20 (run morning-0904)

Model: gemini-3.8-flash, thinking-level low. First attempt failed (service restart wiped /tmp, no output captured); retried once, exit 0.

## Prompt

```
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only. Rank them best-first with one-line reasons and name the TWO strongest.

Daily hypothesis engine — Flash triage, Fri 2026-11-20 (run morning-0904)

Context (do not re-propose these; they are live, queued, blocked, or dead):
- LIVE families by confirm rate (scoreboard 2026-11-20): weather 40% (highest), cross-venue 20%, btc-vol 12%, print-response (0 closed), fed-term-structure 0%, cpi-ladder 0%, sports 0%. DEAD families (no pitch slots): sums, attention.
- Already TESTING (do not duplicate): H-068/H-092 Nov CPI ladder mu/center (verdicts Nov 25/Dec 10); H-089 clean-day IV response (1 of 2 clean days, verdict Nov 29); H-094 ETH daily weekend split (dev +9.3%, verdict Nov 25); H-095 crash-day expansion fade (0 of 3 crash days — today the trigger fired but no tail leg >=5c rich, max +4.6c; verdict Dec 1); H-096 Jan H25 vs ZQ gap (16.7pp, widened today; verdict Dec 12); H-097 5-day IV response (today NULL, spot-crash-gated; verdict Dec 11); H-100 NWS revision lag (3 revision events today, beta 0.50/0.56/0.15; verdict Dec 17); H-101 back-month drift independence (1 scored quiet day; verdict Dec 3); H-102 ETH weekend IV crush (Fri baseline 27NOV26 IV 68.43%; verdict Nov 30).
- VERDICTS TODAY: H-070 INCONCLUSIVE (CPI ratio 81%/75% straddles the >=80% bar; minutes window unscored); H-071 INCONCLUSIVE (CPI Jan beta 2.38 over-move; minutes beta unscorable); H-082 INCONCLUSIVE (zero scored ratios); H-083 REJECTED (H26 tail tracks ZQ bucket within 2c on 5 of 9 reads, sign unstable); H-084 INCONCLUSIVE (ATM richness +3.95/+3.38/+2.46/+1.16/+1.15, sub-threshold and falling); H-087 INCONCLUSIVE (corrected 5-day dev +7.3%/+6.1%/+10.8% — tracks, H-076 artifact gone).
- BLOCKED (kill Nov 23): H-093 5-day BTC weekend split, H-099 ETH 5-day weekend split — the next 5-day ladders are NOT listed yet (direct probe + fresh index both 0 markets for KXBTCD-26NOV2517 / KXETHD-26NOV2517; precedent says a Nov 21 listing for a ~Nov 25 close is expected).
- QUEUED: H-088 Dec CPI ladder mu (opens Dec 1); H-090 payrolls Dec 4 -> Dec hike leg (opens Dec 1); H-098 payrolls Dec 4 -> Mar H25 (confirm Dec 1); H-081 Dec CPI ladder mu (confirm Nov 25).
- Dead (learnings.md / mechanisms.md "Do not generalize"): sums/adding-up, definitional identities, attention 0-3, level gaps as level trades (H-067 whipsaw, H-073 sign 1/4, H-083 sign unstable), lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals/fundraising, weather warmth bias as a trade, cross-venue gaps without a settlement screen, cross-venue drift gaps (H-075: Kalshi vs PMUS agree to the cent). Do not pitch level-gap trades on Dec H25 vs ZQ (90.5c vs 93.5% — H-083 pattern). T-018 Nov CPI T0.1 fade was KILLED Nov 18 on a second Carbon EXIT — do not re-propose the T0.1/T0.0 CPI-ladder fade.
- Last 3 days' triage losers (do not recycle): retail-sales->Dec leg (clone of H-070/H-082); 5-day tail fade (short-gamma, 95c risk for 5c); Jan beta forward-only (H-071 already failed on CPI, beta 2.38); 5-day ATM leg vs Deribit smile (validation, day-1 dev inside reject bar); Dec H0 vs ZQ hold-bucket (tick-floor artifact); Kalshi H26 vs PMUS hike50 (cross-venue, screen says -1c); ETH IV-spike-day sigma response (rare clean-spike trigger); Core PCE->Dec H25 (redundant with H-070/H-082, PCE surprise variance low); Jan H26 tail vs ZQ Jan bucket (dying H-083 roll-forward); Fear & Greed predicts Kalshi sigma dev (sentiment, dead family); ATP Finals CLV successor (underpowered, N<=5); BUY YES Jan-27 H25 on the ZQ gap (clone of H-096).
- Today's market notes: BTC CRASH DAY — index $62,369.83 -> $59,158.25 (-5.15% overnight), Deribit 21NOV26 ATM IV 73.8% (was 53.53%, +20.27pp); ETH $1,756.22 -> $1,626.82 (-7.4%), 21NOV26 ATM IV 94.96%. 5-day BTC ladder sigma $1,250, horizon-corrected dev +20.8% (first above-bar read, but on the crash day, outside H-087's window). Mar H25 collapsed -11.0c to 50.0c (bid 47/ask 53, 6c spread, thin) while Dec H25 fell only -1.0c to 90.5c and Jan -3.0c to 58.5c — on a day with NO Fed news. NWS revision day: 3 revision events, ladder beta 0.50/0.56/0.15 (partial response). PMUS pairs feed is STALE (>24h, no fresh rows) — the cross-venue family's feed is dead until repaired. The Kalshi demo book is ~$260. Probationary cap = max(2.5% of venue book, $2.50) max loss; full-size cap = max(5%, $5). Taker fee = ceil(0.07*C*P*(1-P)) per contract, minimum 1c.

The five pitches:

PITCH 1 — 5-day ladder opening anchor (trade-track; M-06 opening-anchor applied to the 5-day crypto ladder).
Mechanism: M-06. When a new ladder opens, makers seed it via crude templates or stale models and fail to wire the live benchmark to the legs until flow forces price discovery. The Nov CPI ladder opened 0.158pp below the nowcast and never converged (H-068/H-077); the next 5-day BTC ladder (KXBTCD-26NOV2517, expected to list ~Nov 21 for a ~Nov 25 close) opens once, and its opening sigma is set by makers' priors, not by the live Deribit surface. If the opening fit is >=20% from the horizon-corrected Deribit move, the opening-anchor pattern generalizes from CPI to crypto; if it opens within 10%, the 5-day makers wire the benchmark on day 1.
Counterparty: the 5-day ladder's makers, quoting the opening legs off a stale template (the prior ladder's sigma or a flat vol guess). Why-it-survives: a new ladder opens once and its opening quote is set by makers' priors — nobody wires a horizon-corrected Deribit IV into a just-listed 5-day ladder screen. Economics: a 5c opening dev on the tail legs (spread 1-2c, taker fee ~0.3c) at ~80 contracts nets ~$2.00 on a clean move; the opening read is free (Kalshi + S-041 Deribit). Catalyst: the listing itself (~Nov 21). Leg/side: the tail leg >=5c from its horizon-corrected Deribit-implied probability at the opening read, side per the dev, spread <=2c, size ~80 contracts, route marketable via CA egress. Hard window: listing day to Nov 25, verdict Nov 26. Verdict bar: CONFIRM if the opening sigma dev is >=20% AND >=1 tail leg is >=5c from Deribit-implied; REJECT if the opening dev is <=10%. Sample: opening read + 3 daily reads. Free.

PITCH 2 — Mar H25 crash-day beta (validation-track; M-05 term-structure, crash-day regime).
Mechanism: M-05. Today (no Fed news) the Mar H25 leg collapsed -11.0c (61.0 -> 50.0c) while Dec fell only -1.0c and Jan -3.0c — on a BTC crash day (-5.15%) with no macro release. Either the back months genuinely reprice 3-11x the front on risk-off days (a term-structure repricing the H-101 drift test excludes, because it scores quiet days only), or the Mar move is spread noise on a 6c-spread leg (bid 47/ask 53 — the mid is a 6c-spread midpoint). Score the move on the bid and the ask separately, and score whether it mean-reverts within 2 days.
Counterparty: n/a (validation-track). Why-it-survives: adjudicates whether the back months' crash-day moves are signal or spread artifact — the question H-101 cannot answer (it excludes non-quiet days) and H-098 cannot answer (it scores only the payrolls print). Economics: n/a validation-track; its value is deciding whether the Mar leg's crash-day beta is tradeable (a real repricing would justify a crash-day Mar fade) or a spread artifact to ignore. Catalyst: the next risk-off day (BTC -3%+ overnight or SPX -2%+) within 14 days. Leg: KXFEDDECISION-27MAR-H25 bid/ask vs KXFEDDECISION-26DEC-H25 bid/ask, same construction as H-101 but on crash days. Hard window: Nov 20-Dec 4, verdict Dec 5. Verdict bar: CONFIRM (spread artifact) if the Mar move mean-reverts >=80% within 2 days on >=2 of 3 crash days; REJECT (real repricing) if it persists (>=50% of the move still there after 2 days) on >=2 of 3. Sample: 3 crash days. Free.

PITCH 3 — Low-temp revision lag (validation-track; H-100 construction on lows, S-066 consumer).
Mechanism: M-06 low-temp generalization slot (S-066 PROPOSED). H-100's first revision day scored beta 0.50/0.56/0.15 on high-temp ladders — the ladder moves only ~50% of the NWS forecast revision on the day. The low-temp ladders (KXLOW*) are the symmetric test: if the low ladders also lag NWS low revisions, the revision lag is a weather-family mechanism, not a high-temp quirk; if they track, the lag is high-temp-specific. Winter lows move fast in December polar outbreaks, so the catalyst is live.
Counterparty: n/a (validation-track). Why-it-survives: the same reason H-100's does (nobody wires NWS revisions into a Kalshi temp screen), on the cold side where December produces the largest overnight revisions. Economics: n/a validation-track; a confirm justifies a low-temp trade-track follow-up (the P5 construction on lows). Catalyst: the next NWS low revision >=2F at any of the 4 stations. Leg: KXLOW* daily ladders (series to verify via market_find.py first — never conclude "not listed" from a series_ticker probe) + api.weather.gov 7-day forecast lows (S-066, same client as S-064). Hard window: Nov 21-Dec 17, verdict Dec 18. Verdict bar: CONFIRM if the low-temp beta panel mean is 0.25-0.75 on >=5 revision events (the same partial-response band as H-100); REJECT if beta >=0.9 or <=0.1. Sample: 5+ revision events. Free.

PITCH 4 — D+1 high-temp revision lag (validation-track; H-100 generalization to tomorrow's ladder).
Mechanism: H-100's beta is scored on the same-day high ladder. The D+1 high ladder (tomorrow's event) is a thinner book whose makers update less often, so its revision beta should be SMALLER than the same-day beta — the lag should be larger on the book nobody watches. If the D+1 beta is >=0.2 below the same-day beta on the same revision events, the lag scales with book thinness (a structural property, not a same-day artifact); if it matches, the lag is a same-day repricing rule that applies uniformly.
Counterparty: n/a (validation-track). Why-it-survives: adjudicates whether the revision lag is a book-thinness effect — the question H-100 cannot answer on the same-day ladder alone; reuses the S-064 NWS feed and adds one ladder read per day. Economics: n/a validation-track; a confirm points the trade-track follow-up at the D+1 book (thinner = larger lag = larger edge). Catalyst: the next NWS high revision >=2F at any of the 4 stations. Leg: the D+1 KXTEMPNYCH* high ladders + api.weather.gov 7-day forecasts (S-064). Hard window: Nov 21-Dec 17, verdict Dec 18. Verdict bar: CONFIRM if the D+1 beta panel mean is < the same-day beta mean by >=0.2 on >=5 shared revision events; REJECT if within 0.1. Sample: 5+ shared events. Free.

PITCH 5 — Revision-residual convergence trade (trade-track; converts H-100's validation finding into a trade).
Mechanism: H-100's first revision day shows the ladder moves only ~50% of the NWS forecast revision on the day (beta 0.50/0.56/0.15) — the other ~50% is a residual the ladder has not yet priced. If the ladder converges toward the forecast by the next morning read, buying the center rung after a revision event captures the residual as mu converges up; if the ladder never converges (the H-077 pattern — the benchmark moves, not the market), the residual is not a trade. This is the trade form of the H-100 mechanism, on the highest-confirming family (weather, 40%).
Counterparty: the temp ladder's makers, who reprice the distribution only halfway on a forecast revision and finish the move overnight. Why-it-survives: the same reason H-100's does (nobody wires NWS revisions into a Kalshi temp screen), and the residual is a one-day convergence, not a standing level gap — it fires only on revision days. Economics: the center rung (at the current mu, ~50c; spread 1c, taker fee ~1.7c at 50c) — if mu converges up by the full residual (~2F = ~2.5 sigma at sigma 0.8F), the center rung rises from ~50c to ~85-90c; at the probationary cap (~5 contracts at 50c, $2.50 max loss) that's ~$1.75 per event, and revision events fire ~3 per week across 4 stations. (The rung AT F_NWS is a ~1c tail leg, not the trade — the trade is the center rung, which reprices as mu converges.) Catalyst: the next NWS high revision >=2F at any station (3 fired today). Leg/side: BUY YES on the center rung (at the current mu, ~50c) when the ladder's mu sits >=2F below F_NWS after a revision event, spread <=2c, size ~5 contracts, route marketable via CA egress. Hard window: Nov 21-Dec 17, verdict Dec 18. Verdict bar: CONFIRM if the next-morning mu moves >=50% of the residual revision on >=3 of 5 events; REJECT if <=20% on >=3 of 5. Sample: 5 revision events. Free (S-064 NWS + Kalshi ladders).
```

## Response

### Red-Team Triage & Scoring

---

### Pitch 1: 5-Day Ladder Opening Anchor
* **Efficient Market Defense (Proposer's Error):** The proposer conflates low-frequency macro data (monthly CPI) with liquid crypto vol. Deribit runs an active, automated options market 24/7. Makers setting up the 5-day Kalshi ladder (often automated systematic prop shops) do not use a static "stale prior"—they run multi-asset vol engines that ingest Deribit surfaces natively or index directly to live spot/vol. In addition, sizing 80 contracts on an illiquid opening tail leg with a 2c bid/ask spread and taker fees will trigger massive adverse selection: if the leg fills, it is because spot/vol moved against you before the fill cleared.
* **Scoring:**
  * (a) Mechanism Plausibility: **2/5** (CPI anchoring does not mechanically port to Deribit-anchored crypto).
  * (b) Falsifiability: **4/5** (Opening read cleanly accepts or kills the 20% dev / 5c tail boundary).
  * (c) Novelty: **3/5** (Derivative of dead/blocked 5-day split series, applied to opening ticks).
  * (d) Edge per Effort: **3/5** (Opening takes zero effort to read, but edge is likely zero).
  * (e) Viability: **2/5** (Taking liquidity on newly opened tails gets adversely picked off).
  * (f) Meatiness: **2/5** (Micro-dollars; 80 contracts at 5c is $4.00 gross, net ~$2.00 minus adverse selection).
  * (g) Executability: **3/5** (Thin opening books rarely allow marketable fills inside a 2c spread).

---

### Pitch 2: Mar H25 Crash-Day Beta
* **Efficient Market Defense (Proposer's Error):** The proposer is confusing pure liquidity evaporation with a directional dislocation. On a violent BTC crash day, Fed fund market makers simply widen quotes on wide back-month markets (Mar is 4 months out). An 11c move on a 6c spread (47/53) represents an effective mid-shift caused by a single 5-lot retail panic sell or maker quote pull, not an institutional macro re-pricing. Trying to isolate "mean reversion" over 2 days ignores that SOFR/Fed Funds futures carry (ZQ) barely moved, and Kalshi March options have zero structural volume to support a trade.
* **Scoring:**
  * (a) Mechanism Plausibility: **3/5** (Mid-quote spread artifact on low liquidity is well known).
  * (b) Falsifiability: **4/5** (Testing 2-day reversion on bid/ask separately cleanly tests spread vs. persistent drift).
  * (c) Novelty: **4/5** (Addresses the crash-day carve-out omitted by H-101 and payroll-specific H-098).
  * (d) Edge per Effort: **3/5** (Zero capital, automated scrape).
  * (e) Viability: **1/5** (Validation only; even if confirmed, crossing a 6c spread on March eliminates any exploitable alpha).
  * (f) Meatiness: **1/5** (Zero trade capacity; purely academic validation).
  * (g) Executability: **2/5** (Cannot trade midpoints in a 6c-wide book).

---

### Pitch 3: Low-Temp Revision Lag
* **Efficient Market Defense (Proposer's Error):** High-temp and low-temp market microstructure on Kalshi are not symmetric. Low-temp markets resolve off nocturnal minimums, which carry higher forecast variance (radiational cooling, cloud cover shifts). The apparent "beta 0.50 lag" observed in H-100 on high-temps is not maker inattention; it is a Bayesian discount for NWS model forecast errors. Makers shade low-temp forecasts because raw NWS grids routinely over/under-predict localized boundary-layer inversions by 2–4°F. What the proposer calls "lag" is the market pricing in raw NWS forecast error variance.
* **Scoring:**
  * (a) Mechanism Plausibility: **4/5** (Weather family confirm rate is 40%; maker update inertia is documented).
  * (b) Falsifiability: **5/5** (Crisp statistical acceptance criteria: mean panel beta 0.25–0.75 vs. boundary stops).
  * (c) Novelty: **4/5** (First systematic check on KXLOW series using S-066).
  * (d) Edge per Effort: **4/5** (Zero capital risk; pure automated validation using existing NWS scrapers).
  * (e) Viability: **3/5** (Validation track; directly determines if weather edge generalizes).
  * (f) Meatiness: **3/5** (Unlocks expansion into winter cold-snap volatility).
  * (g) Executability: **4/5** (Validation only; data is readily accessible).

---

### Pitch 4: D+1 High-Temp Revision Lag
* **Efficient Market Defense (Proposer's Error):** The proposer's core premise—that thinner D+1 books lag *more*—contradicts standard market-making theory. On illiquid forward books (D+1), makers widen quotes and sit on wide resting spreads, or algorithmic market makers post purely derivative prices linked dynamically to the D+0 shifts. Furthermore, D+1 NWS forecasts carry significantly wider error bands (sigma is 2x larger 36 hours out). The market does not update D+1 by 100% of an NWS adjustment because the marginal predictive power of an intraday NWS update 36 hours out is empirically low. 
* **Scoring:**
  * (a) Mechanism Plausibility: **2/5** (Confuses higher forward forecast variance with maker execution lag).
  * (b) Falsifiability: **4/5** (Delta beta >= 0.2 bar is unambiguous).
  * (c) Novelty: **3/5** (Incremental variation of H-100).
  * (d) Edge per Effort: **3/5** (Low effort, but addresses a weak underlying mechanism).
  * (e) Viability: **2/5** (Validation track; D+1 spreads are far wider, eating theoretical edge).
  * (f) Meatiness: **2/5** (Low capacity; D+1 books have negligible volume).
  * (g) Executability: **3/5** (Scoring D+1 midpoints is noisy due to sparse quotes).

---

### Pitch 5: Revision-Residual Convergence Trade
* **Efficient Market Defense (Proposer's Error):** This pitch commits a fatal execution error. The center rung is priced around ~50c. At 50c, the Kalshi taker fee is maximized at `ceil(0.07 * 1 * 0.50 * 0.50) = 2c` per contract (or ~1.75c unrounded, rounded up to 2c). Entering and exiting across a 1–2c spread while paying 2c taker fees round-trip consumes 3–4c per share. More crucially, the proposer assumes $\mu$ converges overnight, but the H-077 post-mortem proved the exact opposite: **the benchmark moves to the market, not the market to the benchmark**. NWS forecasts routinely revise back toward climatology or experience midday whipsaws. If the ladder does not adjust overnight, you hold a decaying contract against an intraday forecast variance.
* **Scoring:**
  * (a) Mechanism Plausibility: **3/5** (Assumes deterministic overnight convergence when H-077 showed persistent stickiness).
  * (b) Falsifiability: **4/5** (Clear stop: $\ge 50\%$ residual movement on $\ge 3$ of 5 events).
  * (c) Novelty: **4/5** (Direct attempt to monetize H-100's initial validation findings).
  * (d) Edge per Effort: **3/5** (Requires precise intra-day execution timing on Kalshi demo accounts).
  * (e) Viability: **2/5** (Maximized taker fees at 50c plus two-way spreads severely erode edge).
  * (f) Meatiness: **3/5** (Probationary size max $2.50 loss, limited dollar scale per event).
  * (g) Executability: **2/5** (Crossing wide markets at the 50c center rung incurs prohibitive taker drag).

---

### Ranked Hypotheses

1. **PITCH 3: Low-Temp Revision Lag**  
   *Reason:* Expands our highest-performing family (weather, 40% confirm rate) into the winter season via a clean, zero-risk validation track that avoids execution/fee traps.
2. **PITCH 2: Mar H25 Crash-Day Beta**  
   *Reason:* Formally resolves whether wild risk-off back-month Fed moves are exploitable term-structure anomalies or untradeable midpoint noise on wide spreads.
3. **PITCH 1: 5-Day Ladder Opening Anchor**  
   *Reason:* Falsifiable test of the M-06 anchor mechanism, though likely crushed by Deribit-linked automated pricing.
4. **PITCH 4: D+1 High-Temp Revision Lag**  
   *Reason:* Weaker variant of Pitch 3 that mistakenly treats natural multi-day forecast variance discount as maker lag.
5. **PITCH 5: Revision-Residual Convergence Trade**  
   *Reason:* Premature trade implementation that ignores fee drag (maximized at 50c) and the documented risk that markets do not converge overnight (H-077).

---

### The TWO Strongest Hypotheses
* **Pitch 3 (Low-Temp Revision Lag):** The weather desk is the only venue demonstrating a statistically robust win rate (40%). Testing whether low-temp contracts reproduce the partial beta (0.50) found in H-100 creates the empirical base needed before risking capital on winter temperature ladders.
* **Pitch 2 (Mar H25 Crash-Day Beta):** A necessary diagnostic to sanitize back-month Fed structure data, directly testing whether crash-day back-month collapses mean-revert (spread artifact) or persist, without committing portfolio cash to 6c-wide bid/ask books.
