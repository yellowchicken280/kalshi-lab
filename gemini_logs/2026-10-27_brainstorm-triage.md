# Flash triage prompt — 2026-10-27 hypothesis cron

Model: gemini-3.8-flash, thinking-level low

## Prompt

Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade.
Rank them best-first with one-line reasons and name the TWO strongest.

Context: this lab trades on Kalshi (US retail prediction market) and Polymarket US (PMUS) plus Polymarket international (Gamma, free public API). Position cap is max(5% of venue portfolio, $5) — about $13.29 on Kalshi. Taker fee is ceil(0.07*C*P*(1-P)) per trade, roughly 1c per contract at small size. The Odds API paid quota is EXHAUSTED (0/500) until the monthly reset, so any candidate needing paid Odds API pulls before November is dead on arrival — all five below are free by design. Standing lab findings you must respect: (1) sum-of-legs / adding-up hypotheses are deprioritized as too elementary — do not reward them; (2) attention mechanisms are 0-3 (primetime, CPI-week spreads, Fed-blackout spreads all died flat); (3) cross-venue moneyline segmentation did NOT show on liquid NFL moneylines (Kalshi vs Gamma agreed within 0.32c over 11 games); (4) Kalshi vs PMUS legs agree closely on most books — a new cross-venue candidate needs a liquidity or timing reason the NFL sample lacked; (5) settlement-rules equivalence must be checked before any cross-venue pair is executed (a past trade died on Kalshi/PMUS settlement divergence).

CANDIDATE A — October CPI ladder vs the Cleveland Fed nowcast (relational model vs market).
Hypothesis: the October CPI monthly ladder's (KXCPI-26OCT) fitted-implied mean persistently deviates from the Cleveland Fed nowcast's October m/m estimate into the Nov 10 print.
Mechanism: the monthly ladder is a thin book (4-6 of 14 legs two-sided on past reads) priced off retail flow, while the nowcast is a mechanical model (core = trailing average, headline driven by gasoline). Nobody wires the nowcast into a daily ladder fair value, so a stale ladder can sit away from the nowcast for days.
Test: daily ~9am PT Oct 28–Nov 9: fit a normal CDF to the October ladder's two-sided interior legs → implied mu (in % points); compare to the Cleveland Fed October nowcast m/m (keyless nowcast_month.json). Metric: mean(mu_ladder − nowcast) over ~10 days. Predicts |mean| ≥ 0.05pp with consistent sign. REJECT if |mean| ≤ 0.02pp. Fit noise from the thin book is the known confound — the bar (0.05pp) sits above the observed fit-noise band (~±0.03pp from the September ladder's fits).
Counterparty: October ladder makers and retail flow. Why-it-survives: thin book, no daily nowcast→ladder screen exists in the lab or (to our knowledge) in retail tooling; the nowcast is public but unmonitored as a ladder fair. Economics: October ladder legs trade at 1c spreads; a 0.05pp mu gap moves at-the-money legs by several cents; at the $13.29 cap on an ATM leg that is roughly $0.50–1.00 per trade, with a Nov 10 print resolving in 14 days (no lockup).
Catalyst: October CPI print, Nov 10, 8:30am ET. Cost: free (Kalshi + Cleveland Fed keyless feed).

CANDIDATE B — World Series games: Kalshi vs Gamma game moneylines, G4–G7 (the learnings-blessed remaining cross-venue test).
Hypothesis: |Kalshi game-leg mid − Gamma main-market mid| ≥ 1.5c (mean) on World Series games G4–G7 (Oct 27–31).
Mechanism: WS game books are thinner and more retail-driven than NFL game books, and games end late (post-11pm ET) when Kalshi's overnight book thins; Gamma's global book prices the same games off a deeper, more international flow. Contracts are not fungible, so a gap persists unarbitraged. This is explicitly NOT a repeat of the rejected NFL test: the lab's own learnings entry says the WS-games sample (less liquid, best-of-7 stakes) is the remaining test of the cross-venue moneyline story.
Test: each game morning (G4 Oct 27 through G7 Oct 31, as played): Kalshi KXMLBGAME leg mids (if listed — Kalshi lists WS game events later in the day, so use the closest pre-game read and state the timing) vs Gamma main-market mids (slug pattern mlb-{away}-{home}-{date}, verified working for MLB). Metric: mean |dev| over games × legs. Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Caveat carried upfront: Gamma outcomePrices are last-trade prices, not BBOs (the S-029 CLOB depth source is proposed but its token-ID mapping is unresolved), so a tight read could partly reflect stale-price mirroring.
Counterparty: the other venue's book. Why-it-survives: non-fungible contracts; WS game moneylines get a fraction of NFL's maker attention; late-night timing thins Kalshi's book. Economics: WS game legs trade at 1–2c spreads; a 1.5c+ mean dev is executable at the $13.29 cap (~$0.20–0.40/trade on a 50c leg), with 1–4 games left in the series (G4 tonight could clinch — sample risk is real and stated).
Catalyst: WS G4 tonight Oct 27 at TB (potential clincher), G5* Oct 28, G6* Oct 30, G7* Oct 31. Cost: free (Kalshi + Gamma keyless).

CANDIDATE C — Senate model recalibration: polling-copula model with market-implied correlation vs Kalshi interior legs (own-model edge).
Hypothesis: a Senate seat model built on polling fundamentals with correlation fixed at the market-implied level (rho ≈ 0.15–0.25, from the lab's Oct 21 finding that imported polling-error rho = 0.65 overstates correlation for market-priced marginals) systematically deviates from Kalshi's interior exact-seat legs (E47–E52) by ≥ 2c (mean, consistent sign) daily into Nov 3.
Mechanism: the ladder's interior legs are priced off retail flow and maker quoting, not off a polling-fundamentals model; nobody runs a polling + recalibrated-rho model against the ladder daily. If the model is right, the market's interior legs are mispriced and fadeable; if the market is right, the model is wrong — the daily panel separates the two because the model is fixed ex ante (rho fixed, polling inputs frozen at each day's release) rather than fit to the market.
Test: daily ~9am PT Oct 28–Nov 2: model-implied probabilities for exact seats 47–52 from the polling copula (rho = 0.2 fixed) vs Kalshi E47–E52 YES mids (order book). Metric: mean(model − market) over legs × days. Predicts |mean| ≥ 2c with consistent sign. REJECT if |mean| ≤ 1c. Different cut from the lab's existing Senate work: H-026 tests tails vs the rho = 0.65 model, H-027 tests control-vs-ladder internal parity, H-035 tests Kalshi-vs-PMUS leg levels — this is the only polling-fundamentals-vs-market test on interior legs.
Counterparty: ladder makers pricing off flow. Why-it-survives: building and running a polling model daily is work nobody in retail does against this ladder; the edge is model accuracy, not a screen. Economics: interior legs are the ladder's most liquid (E48 quoted 20/21, 1c spread); a 2c systematic gap on 2–3 interior legs is ~$0.50/trade at the $13.29 cap, daily into Nov 3 with rapid resolution (election Nov 3, not a lockup).
Catalyst: Nov 3 midterms (7 days out). Cost: free (Kalshi + existing model code + public polling).

CANDIDATE D — Weather ladder width vs Open-Meteo ensemble sigma (volatility test, not level test).
Hypothesis: the Kalshi daily high-temperature ladder's (KXHIGH* cities) implied distribution width systematically differs from the Open-Meteo ensemble forecast distribution width by ≥ 1.0°F (mean, consistent sign).
Mechanism: retail weather money bets on point outcomes ("will it hit 70?"), not on distribution width — the same vol logic as the lab's BTC ATM-vol test, on a market whose settlement is a verifiable NWS station reading. Ladder makers quote leg-by-leg for point flow and never price the width; the ensemble (39 members, icon_seamless model) gives an independent width the lab can measure daily.
Test: daily ~9am PT Oct 28–Nov 3: ladder-implied sigma (normal-CDF fit to the two-sided legs of that morning's KXHIGHNY/CHI/LAX ladders, same completeness gate as the lab's existing warmth-bias read: ≥4 two-sided legs) vs ensemble sigma (std across the 39 icon_seamless members' daily max for the settlement stations: Central Park, Midway, LAX). Metric: mean(ladder sigma − ensemble sigma) in °F over city-days. Predicts |mean| ≥ 1.0°F. REJECT if |mean| ≤ 0.3°F. The ensemble endpoint is validated (today's pull: sigmas 0.76–1.43°F across stations/days) and the source enters trial today.
Counterparty: weather-ladder makers and retail point-bettors. Why-it-survives: nobody prices distribution width on weather ladders; the width is invisible to point bettors. Economics: ladder legs trade at 1c spreads; a systematic 1°F+ width gap misprices ATM-adjacent legs by 1–3c; at the $13.29 cap that is ~$0.20–0.40/trade per city-day, daily, with next-day settlement (no lockup).
Catalyst: daily weather ladders (always upcoming; next reads Oct 28). Cost: free (Kalshi + NWS + Open-Meteo keyless).

CANDIDATE E — NBA game moneylines: Kalshi vs Gamma (liquidity-differentiated from the rejected NFL test).
Hypothesis: |Kalshi KXNBAGAME leg mid − Gamma main-market mid| ≥ 1.5c (mean) on NBA game moneylines, nightly Oct 28–Nov 2.
Mechanism: NBA game moneylines on Kalshi are a newer, thinner book than NFL game moneylines (fewer makers, wider spreads, less attention), while Gamma's NBA coverage is deep and global. The rejected NFL test (0.32c agreement) was on the most liquid US sports market; NBA game moneylines carry the liquidity reason that test lacked. Contracts are not fungible, so a gap persists unarbitraged.
Test: nightly Oct 28–Nov 2: sample ~5 NBA games/night (evening slate), Kalshi game-leg mids vs Gamma main-market mids (slug pattern nba-{away}-{home}-{date}, to be verified at collection; fail cleanly on miss). Metric: mean |dev| over games × legs, with spreads recorded as a control (if Kalshi spreads run ≥3c, the gap must clear the spread to count). Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Caveat carried upfront: Gamma outcomePrices are last-trade prices, not BBOs.
Counterparty: the other venue's book. Why-it-survives: non-fungible contracts; NBA game books get a fraction of NFL's maker attention on Kalshi; nightly slate gives a fresh sample every day. Economics: NBA game legs trade at 1–2c spreads (wider than NFL); a 1.5c+ mean dev clears the spread on the tighter legs and is executable at the $13.29 cap (~$0.20–0.40/trade), nightly through the window.
Catalyst: NBA nightly slates Oct 28–Nov 2. Cost: free (Kalshi + Gamma keyless).

## Response

### Red-Team Analysis of Candidate Hypotheses

---

### Candidate A — October CPI ladder vs Cleveland Fed nowcast

* **The Efficient Market / Modeler's Error Argument:**
  The market is not "forgetting" to look at the Cleveland Fed nowcast; it is deliberately fading it. The Cleveland Fed nowcast is notorious among macro desks for systematic biases heading into prints (especially post-pandemic residual seasonality and energy passthrough lags), often lagging private consensus surveys (Bloomberg, shadow sell-side prints) by 0.05–0.10pp. If the Kalshi ladder's implied $\mu$ sits away from the Cleveland nowcast, the error is yours: you are treating an inferior, rigid public econometric heuristic as ground-truth fair value. Furthermore, fitting a continuous Normal CDF to 4–6 thin interior legs introduces massive interpolation artifacting; your measured "gap" is likely just fit noise and wide quoted spreads.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **3/5** (Retail ladder is thin, but Kalshi macro books are dominated by institutional/semi-pro market makers who peg to consensus/private forecasts, not retail vibes).
  * (b) Falsifiability: **4/5** (Clean mathematical threshold: $|mean| \ge 0.05$ vs $\le 0.02$).
  * (c) Novelty: **4/5** (First relational-model test against Cleveland Fed nowcast on CPI ladders).
  * (d) Expected Edge / Effort: **3/5** (Free APIs, but edge collapses if maker quotes reflect superior private survey consensus).
  * (e) Viability: **2/5** (1c taker fee + 1–2c bid-ask spread on thin interior legs eats the $0.05$ shift; you would be trading directly into informed market maker inventory).
  * (f) Meatiness: **3/5** (Nov 10 print, 14-day turnaround; $13.29 cap yields maybe $0.50 gross edge, barely positive after taker fees).

---

### Candidate B — World Series games: Kalshi vs Gamma game moneylines (G4–G7)

* **The Efficient Market / Modeler's Error Argument:**
  You are deceiving yourself into thinking baseball is "less liquid" enough to dodge the NFL finding. Major cross-venue market makers run automated risk engines that arbitrage sportsbook feeds against both Kalshi and Polymarket simultaneously. Any apparent $\ge 1.5$c dislocation in your test will be an artifact of Gamma’s `outcomePrices` being a **stale last-trade price** rather than the live order book BBO, compounded by the time-lag between scraping Kalshi and Polymarket. Furthermore, G4 tonight could sweep/clinch the series, terminating your sample size at $N=1$ game.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2/5** (Makers do not abandon the World Series; bookmaker syndicates anchor both books to Pinnacle/Betfair within fractions of a cent).
  * (b) Falsifiability: **4/5** (Pre-registered metric $\ge 1.5$c vs $\le 0.5$c).
  * (c) Novelty: **2/5** (Explicitly a re-run of cross-venue moneylines; violates the spirit of standing finding #3 despite the MLB caveat).
  * (d) Expected Edge / Effort: **2/5** (Gamma token ID mapping is unresolved; stale last-trade quotes will produce phantom dislocations you cannot trade).
  * (e) Viability: **1/5** (Non-fungible contracts mean no direct cash-and-carry arb; 1c taker fee per venue on a 1.5c gap kills round-trip profitability).
  * (f) Meatiness: **1/5** (Catastrophic tail risk of the series ending tonight/tomorrow; near-zero sample capacity).

---

### Candidate C — Senate model recalibration: Polling-copula vs Kalshi interior legs

* **The Efficient Market / Modeler's Error Argument:**
  Your model assumes market makers and smart money are pricing individual states independently or using naive flow. In reality, election markets price in **systematic macro shifts** (e.g., national turnout environment, late-deciding independents, polling cross-tab systematic errors) that raw polling copulas completely miss. Setting $\rho = 0.20$ as an exogenous constant because of an isolated Oct 21 observation is blatant curve-fitting. If the market prices E48 at 21c and your model says 25c, it is far more likely your polling model is mis-specifying state elasticity and tail correlation than that the entire Kalshi book is sleeping 7 days out from a general election.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **2/5** (Believing an in-house fixed-rho polling copula beats aggregate retail + syndicate order flow 7 days pre-election is classic quant hubris).
  * (b) Falsifiability: **4/5** (Clean cut: $|mean| \ge 2$c vs $\le 1$c across legs daily).
  * (c) Novelty: **3/5** (Iterates on H-026/027/035, but targets interior legs specifically).
  * (d) Expected Edge / Effort: **3/5** (Code exists, but requires daily polling ingestion and copula re-runs for very dubious real edge).
  * (e) Viability: **2/5** (Adverse selection: market makers with bespoke poll-aggregation machines and order-flow sightlines will pick your pocket).
  * (f) Meatiness: **4/5** (Near-term catalyst: Nov 3/midterms, 7 days out; highly liquid interior legs allow full deployment of the $13.29 cap).

---

### Candidate D — Weather ladder width vs Open-Meteo ensemble sigma

* **The Efficient Market / Modeler's Error Argument:**
  Weather ladders are quoted by retail point-bettors, but the automated market makers providing two-sided quotes use HRRR/GFS/ECMWF numerical weather prediction (NWP) model feeds. Open-Meteo's `icon_seamless` is just one German model (DWD ICON) blended with generic downscaling; Kalshi market makers are likely pricing off high-resolution regional models (like NOAA's HRRR or ECMWF IFS HRES). If your ensemble sigma is narrower or wider by $\ge 1.0^\circ$F, it is not a market mispricing—it is the difference between ICON physics and HRRR local urban heat island adjustments at Central Park/Midway.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **4/5** (Retail genuinely bets directionally; weather ladder spreads are wide, and structural volatility is rarely explicitly traded by retail flow).
  * (b) Falsifiability: **5/5** (Direct metric: $|mean| \ge 1.0^\circ$F vs $\le 0.3^\circ$F against a free, deterministic ensemble feed).
  * (c) Novelty: **5/5** (Completely orthogonal to existing ledger; treats weather as a volatility/dispersion trade rather than directional warmth bias).
  * (d) Expected Edge / Effort: **4/5** (Keyless, free, lightweight daily script; next-day rapid feedback loop).
  * (e) Viability: **4/5** (Survives because weather is deeply neglected by institutional quants relative to macro/politics; daily turnover means compounding small edge without multi-week capital lockup).
  * (f) Meatiness: **4/5** (Infinite capacity runway: trades reset every 24 hours across 3 cities; $13.29 cap turns over daily).

---

### Candidate E — NBA game moneylines: Kalshi vs Gamma

* **The Efficient Market / Modeler's Error Argument:**
  This is a direct re-litigation of Standing Finding #3 wrapped in an NBA jersey. "NBA is less liquid than NFL" is an invalid premise: the NBA regular season is one of the highest-volume algorithmic sports betting markets in the world. Market makers do not manually quote Kalshi; they run automated cross-exchange market-making bots pegged to live bookmaker feeds (Betfair, Pinnacle, Circa). Furthermore, the wide spreads you cite ($\ge 3$c on Kalshi) are not free edge—they represent illiquidity penalties. A 1.5c mid-to-mid dislocation is completely un-executable when the spread is 3c and the taker fee is 1c.
* **Scoring (1–5):**
  * (a) Mechanism Plausibility: **1/5** (Syndicate market makers quote both venues off automated bookmaker API feeds; manual "retail drift" does not exist at scale).
  * (b) Falsifiability: **4/5** (Threshold is clear: $\ge 1.5$c vs $\le 0.5$c).
  * (c) Novelty: **1/5** (Fails Standing Finding #3; cosmetic pivot from NFL to NBA).
  * (d) Expected Edge / Effort: **2/5** (Gamma token-ID mappings remain unverified; last-trade price noise will generate false positives).
  * (e) Viability: **1/5** (Bid-ask friction ($\ge 3$c) + taker fees (1c) > apparent cross-venue dislocation (1.5c)).
  * (f) Meatiness: **3/5** (Daily slates provide consistent opportunities, but negative EV after execution costs).

---

### Summary Ranking & Rationale

1. **Candidate D (Weather Ladder Width vs Open-Meteo Ensemble $\sigma$)**
   * *One-line reason:* The only hypothesis targeting an unmonitored structural parameter (distribution width/volatility) in a genuine retail niche, resolving daily with zero capital lockup.
2. **Candidate A (October CPI Ladder vs Cleveland Fed Nowcast)**
   * *One-line reason:* Legitimate structural model test on a thin retail book, but carries high risk of adverse selection against consensus-pegged market makers.
3. **Candidate C (Senate Polling-Copula Model vs Kalshi Interior Legs)**
   * *One-line reason:* Imminent Nov 3 catalyst, but fixing $\rho = 0.20$ smells like modeler curve-fitting against a market that is pricing broader correlated risk.
4. **Candidate E (NBA Game Moneylines: Kalshi vs Gamma)**
   * *One-line reason:* A transparent rehash of the failed NFL moneyline arb that will be eaten alive by $\ge 3$c spreads and 1c taker fees.
5. **Candidate B (World Series Moneylines: G4–G7)**
   * *One-line reason:* Fatal terminal sample risk (series can end tonight) layered on top of stale Gamma execution-price artifacts and syndicated pricing.

---

### The TWO Strongest Candidates

* **Winner 1: Candidate D (Weather Ladder Width vs Ensemble $\sigma$)** — Best mechanism plausibility, highest novelty (dispersion/volatility rather than direction), clean daily resolution, and zero paid API dependencies.
* **Winner 2: Candidate A (October CPI Ladder vs Cleveland Fed Nowcast)** — Highly falsifiable relational test with clear mathematical gates, trading an identifiable retail ladder ahead of a hard Nov 10 catalyst.
