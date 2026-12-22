# 2026-12-22 gemini proposals (gemini-4-neon, high, role-swap)

## Prompt

You are the proposer in a role-swap experiment for a prediction-market research lab (Kalshi + Polymarket US). Propose TWO new hypotheses. Assume the market is efficient and any apparent dislocation is most likely model error — your pitches must separate the two. Each pitch must include: mechanism (who misprices and why), Counterparty (who persistently pays), Why-it-survives (structural angle, not "nobody noticed"), Economics (expected edge vs fees+spread in cents, dollars at probationary size ~$2.50-6.70 max loss), catalyst within 1-4 weeks (prefer before Dec 31, 2026 — PMUS 70% API taker rebate ends Dec 31, net fee coefficient 0.02085 vs Kalshi 0.07; PMUS-routable preferred), exact leg and side with current spread/fee if known from context, hard window end date, verdict bar, sample size, and pre-arm bar. Trade-track only: name exact leg ticker/slug and side, or it dies.

Context 2026-12-22: Live reads: Kalshi Fed Jan H25 83/84, Mar 62/63, Apr 23/24, Jan H0 15/16, Mar H26 no-bid/1, Apr H26 no-bid/2; PMUS Jan hike25 84/85, Mar 60/61 (frozen since Dec 19), Apr 25/26, nochng Jan 14/15 Mar 35/36 Apr 63/64. ZQ Dec 21 close: Jan hike 82.7%, Mar direct 71.7%, Apr bucket 20.3%. Kalshi Dec CPI headline T-0.1 54/55 T0.0 12/13 T0.1 4/5, core T0.1 62/63 T0.2 25/26 T0.3 4/5; nowcast headline 0.0526 core 0.2407 unchanged. CPI legs settle on BLS 1-decimal prints (cutoffs offset 0.05pp). PMUS Christmas-snow city legs quote placeholder books (NYC 2/83) vs Kalshi NYC 16/20.

Family scoreboard (live families ranked): cross-venue (17% confirm, 30 entries), cpi-ladder (8%, 17), btc-vol (6%, 34), fed-term-structure (0%, 11), weather (19%, 18), print-response (17%, 9), level-gap (5%, 28), component-to-aggregate (0%, 4). Dead families (no pitch without reviving evidence): sums, attention. Sports 0/8 confirms, consensus-priced — dead in practice.

Untested generalization slots: CPI component -> headline ladder (needs component market, may not exist); state result -> national aggregate; BTC IV-rise days without index move (clean test); Jan/Mar Fed tail legs vs ZQ buckets (Mar H26 already QUEUED H-185 behind CME options benchmark — do not duplicate); weather ensemble-spread -> ladder width.

Anomaly screen today: FLAG BTC 5-day sigma -73.7% (known construction artifact, horizon-unscaled — do not pitch), FLAG Jan-on-Dec beta 0.67 (Dec leg settled, stale); NOTE BTC daily tail richness 6.93c, BTC weekend compression 10.42% (H-160 TESTING owns), race-seats dev -4.91c (election settled).

Already covered / do not duplicate: Dec 23 quadruple print lag all tenors both venues + nochng mirror; minutes Dec 30 lag; claims Dec 31; JOLTS Jan 5; payrolls Jan 8 Kalshi+PMUS Mar; Dec CPI Jan 13 ladder convergence T-0.1/T0.0/core T0.2/T0.3; PMUS Apr rich fade; PMUS Mar Monday lag; BTC weekend compression; Christmas NFL cross-venue (killed 5 straight days).

Last 3 days triage losers (do not recycle): consumer confidence -> PMUS Apr lag; new home sales second-wave lag; quadruple-print claims attribution (validation); PMUS Jan overshoot fade NO 16c; Dec CPI -> PMUS Jan lag; PMUS Christmas-snow resting bid; minutes -> PMUS Jan nochng mirror; headline CPI T0.1 tail; PMUS Apr/Mar nochng fades; BTC IV-rise vega lag (killed: no PMUS BTC binaries, unread spreads).

Catalysts next 14 days: Dec 23 quadruple print + new home sales 10:00 ET; Dec 25 Christmas NFL + snow markets settle; Dec 26-28 NFL slate; Dec 30 FOMC minutes; Dec 31 jobless claims + PMUS rebate ends; Jan 5 JOLTS + ISM services (verify); Jan 8 payrolls; Jan 13 Dec CPI.

Propose two pitches that are NOT in the covered list. Be honest about weaknesses. Keep each pitch under 250 words.

## Response

*Routing note: Neither pitch routes to PMUS despite the Dec 31 taker-rebate cliff—all viable pre-Dec-31 PMUS Fed catalysts are covered/killed, PMUS sports/snow books are dead/placeholder, and PMUS lacks BTC and daily temperature binaries.*

---

### Pitch 1: Kalshi `KXBTCD` Weekday Daily Tail Richness (BTC-Vol)
* **Leg/Side**: Kalshi `KXBTCD-26DEC2317-T{K_12c}` (rolling weekday 17:00 ET dailies; weekends excluded to avoid H-160), **BUY NO** on the nearest OTM strike at 85–90c NO (10–15c YES). Spread unread in context; Kalshi fee 0.74c at 88c NO.
* **Mechanism & Model-Error Split**: Today’s anomaly screen flags 6.93c BTC daily tail richness. *Efficient null*: 6.93c is lognormal model error ignoring BTC jump kurtosis and 1DTE skew. *Dislocation*: benchmark against Deribit 1DTE smile-adjusted call-spread digitals (`[C(K−Δ)−C(K+Δ)]/2Δ`). Retail overpays for lottery YES payouts; MMs skew quotes up for digital pin risk.
* **Counterparty & Why-It-Survives**: Retail lottery takers and unhedged MMs. Survives via CFTC/non-US segmentation: zero cross-margining between Kalshi (100% USD collateral; 9× capital drag on NO) and Deribit options.
* **Economics**: Assuming smile absorbs ~3c of the 6.93c screen, gross mid-edge ~4.0c vs. 0.74c fee + ~1.5c spread cost = **+1.8c net**. At 6 contracts ($5.28 max loss), EV ≈ **+$0.11/day** (+$1.08 over N=10).
* **Catalyst & Window**: Daily 17:00 ET BRTI settlements starting Dec 23 (6 pre-Dec-31 weekdays); hard end **2027-01-08**.
* **Sample / Pre-Arm / Verdict**: N=10 weekday sessions. *Pre-arm*: live spread ≤2c, depth ≥$25, and Kalshi YES bid ≥3.5c above Deribit 1DTE digital fair. *Verdict*: mean net CLV vs. Deribit digital ≥+1.5c and positive Brier skill vs. Kalshi mid.
* **Weaknesses**: Kalshi-only (no PMUS rebate); severe negative skew (1 loss = −$5.28); unread spreads; 6.93c screen could collapse to ~0c under smile-adjusted Deribit pricing.

---

### Pitch 2: Ensemble-Spread Modal Fade on Kalshi Temp Ladders (Weather)
* **Leg/Side**: Kalshi `KXHIGHNY-26DEC24-B{modal}` (plus `KXHIGHCHI` on qualifying frontal days), **BUY NO** on the highest-priced interior 2°F modal bucket (~55–70c NO) 18–24h pre-settlement. Spread unread; Kalshi fee 1.59c at 65c NO.
* **Mechanism & Model-Error Split**: Untested weather slot (ensemble-spread → ladder width; top family, 19% confirm). *Efficient null*: raw GEFS/ECMWF spread overstates KNYC/KMDW variance via urban/marine damping, so tight ladders match true MOS error. *Dislocation*: benchmark against NBM/MOS-calibrated ensemble distributions. On frontal days (`σ_ens ≥ 4.0°F`, e.g., Dec 24–25 storm corridor), point-forecast traders keep modal buckets priced to static seasonal RMSE (~2.5°F).
* **Counterparty & Why-It-Survives**: Retail and simple bots anchored to NWS headline point highs. Survives via low per-city capacity ($100s–$1k), deterring institutional weather desks from running calibrated multi-model pricers.
* **Economics**: Conditional gross edge ~6.5c vs. 1.59c fee + ~2.0c est. spread = **+2.9c net**. At 8 contracts ($5.20 max loss at 65c NO), EV ≈ **+$0.23/day** (+$1.84 over N=8).
* **Catalyst & Window**: Dec 23–31 winter frontal/storm daily settlements; hard end **2027-01-12**.
* **Sample / Pre-Arm / Verdict**: N=8 qualifying city-days (`σ_ens ≥ 4.0°F`). *Pre-arm*: live spread ≤2c, `σ_mkt ≤ 0.70×σ_ens`, and modal YES ≥6c above NBM-calibrated probability. *Verdict*: mean net edge ≥+1.5c vs. closing NBM/HRRR benchmark and positive Brier skill vs. Kalshi mid.
* **Weaknesses**: Kalshi-only (no PMUS temp ladders/rebate); MMs may widen storm-day spreads >3c, erasing EV; benign weather could starve N; NBM calibration risk on sharp fronts.

## Red-team (Muse) + REVISE prompt

Your Pitch 2 (ensemble-spread modal fade, weather) got REVISE from Muse's red-team: scores (a)3 (b)3 (c)4 (d)3 (e)3 (f)2 (g)2. Pitch 1 (BTC weekday tail) was KILLED: novelty 2 — tail-richness fade is H-095/H-126/H-147's family and was triaged out Dec 18/19 (Deribit skew explains); do not re-propose it.

Revise Pitch 2 ONCE against these repairs. Grounding reads from the lab today (2026-12-22): KXHIGHNY-26DEC23 ladder exists (Dec 24 event not yet listed): T58 1/2, B58.5 4/5, B60.5 28/29, B62.5 49/52 (modal, spread 3c), B64.5 16/17, T65 no-bid/1. NYC Dec 23 forecast high ~62-63F, warm sector, no frontal storm in the book. S-115 (NOAA HRRR ensemble spread feed) is PROPOSED, disposition Dec 23, not built. Weather family history: modal-bracket and point-residual trigger designs mostly INCONCLUSIVE/REJECTED Dec 16 (H-100/H-105/H-117/H-119/H-122/H-129/H-131), rung spacing killed executability; H-111 CONFIRMED is a beta, not a trade.

Repairs:
1. PROBLEM: leg is a placeholder (KXHIGHNY-26DEC24-B{modal}), spread unread, executability gate unfilled. FIX: name the exact leg/side from today's real ladder (or a rule that selects it mechanically at read time with the Dec 23 exemplar priced: modal B62.5 49/52, NO ask 51c, spread 3c, fee at 51c), and state spread/depth conditions as numbers. VERIFY: revised pitch carries ticker, side, ask/bid, spread, fee, size, net edge.
2. PROBLEM: ensemble-spread benchmark does not exist (S-115 unbuilt, disposition Dec 23); sigma_ens >= 4F trigger has no data source or read owner, and Dec 23-25 NYC is warm-sector, not frontal. FIX: name the exact free ensemble source route (e.g. Open-Meteo ensemble API) with the variable/station mapping, who reads it at what time, and either evidence a qualifying frontal day exists in the window or widen stations/window honestly with a sample-size consequence. If the feed must be built first, say QUEUED behind the build with owner+date instead of TESTING. VERIFY: source + read owner + trigger frequency estimate stated.
3. PROBLEM: modal-fade economics assume modal YES >=6c rich vs NBM-calibrated prob, but today's modal mid 50.5c on a 2F bucket implies ladder sigma ~2.9F already (not static 2.5F), and weather rung-spacing deaths say spreads widen exactly on volatile days. FIX: recompute today's ladder-implied sigma from the Dec 23 mids, state the sigma_ens threshold at which modal fade edge survives spread 3c + fee, and add a spread kill-switch to the trade shape. VERIFY: numbers in revised pitch, net edge >0c at stated spread.

Keep the revised pitch under 300 words, same format: mechanism, Counterparty, Why-it-survives, Economics, catalyst, exact leg/side, hard window, verdict bar, sample, pre-arm bar.

## Revision response

**Pitch 2 (Revised) — Ensemble-Spread Modal Fade [QUEUED]**

**Mechanism:** On frontal days, KXHIGH ladders under-widen vs NWP ensemble dispersion, leaving the 2°F modal bucket rich. Fade modal YES via NO when `sigma_ens` beats `sigma_ladder` net of spread+fees.

**Counterparty:** Deterministic-forecast retail anchoring on point highs and passive MMs using static width priors.

**Why-it-survives:** Dec 16 rejections (H-100–H-131) died on point-residual noise and wide rung spreads; gating on `sigma_ens/sigma_ladder` plus a spread kill-switch targets executable vol mispricing.

**Economics:** Recomputed Dec 23 KXHIGHNY mids (1.5/4.5/28.5/50.5/16.5/0.5c) give mean 62.0°F, discrete `sigma_ladder=1.69°F` (Gaussian 1°F half-width=1.50°F; ~2.9°F double-counts bucket width). Warm-sector Dec 23 fails trigger. Rule: `sigma_ens >= max(3.0°F, 1.4*sigma_ladder)`. At `sigma_ladder=2.5°F` (YES 30/33, NO ask 70c, spread 3c, fee 1.5c), `sigma_ens=3.5°F` yields modal fair 22.5c (NO fair 77.5c) = **+6.0c net edge** (breakeven 2.74°F; +9.3c at 2.0°F/3.0°F). Kill-switch: skip if spread >4c, top NO depth <100 cts, or net edge <+3c.

**Catalyst:** 12Z ensemble via free Open-Meteo API (`ensemble-api.open-meteo.com/v1/ensemble`, `gfs_seamless` 31m + `ecmwf_ifs025` 51m, `temperature_2m_max` °F) for KNYC/KMDW/KDEN/KAUS, read 15:30Z D-1 by Quant cron.

**Exact leg/side:** BUY NO on `KXHIGH{CITY}-{DATE}-B{modal}` (size 100 cts). Dec 23 exemplar (no-trade): `KXHIGHNY-26DEC23-B62.5` NO @ 51c ask (YES 49/52, spread 3c, fee 1.75c, 100 cts/$51, net edge <=0c).

**Hard window:** QUEUED behind Open-Meteo + quote logger build (owner: Eng/Quant, ETA Dec 24; bypasses S-115 HRRR). Window: Dec 26–Feb 24 (60d, 4 cities; NYC Dec 23–25 warm-sector).

**Verdict bar:** Realized net edge >= +2.5c/ct and fill rate >= 60% over 20 triggers; else KILL.

**Sample:** ~10–15% winter station-days qualify (~15–25 trades/60d across 4 cities; NYC-only too thin).

**Pre-arm bar:** Logger live Dec 24 + 30d backcheck showing modal YES >= 5c rich when trigger fires at spread <= 4c.
