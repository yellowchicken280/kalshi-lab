# 2026-11-26 Neon proposals (role-swap experiment)

## Prompt

Propose TWO new prediction-market hypotheses for the Kalshi lab, in the exact format below. You are the proposer; a separate red-team will score them.

Context (today, Thu 2026-11-26, Thanksgiving; CME closed, no Nov 26 ZQ close — the Nov 25 close is the live benchmark: Dec hike 97.0%, Jan fair 60.4%, Mar fair 60.2%):
- Live levels: Dec H25 92/93 mid 92.5, H0 4/5 mid 4.5; Jan H25 56/57 mid 56.5, H0 41/42 mid 41.5, H26 1/2 mid 1.5; Mar H25 52/53 mid 52.5, H0 44/45 mid 44.5, H26 ask-only 3 (stub). BTC index $60,468.81 (+3.67% overnight); Deribit 27NOV26 ATM IV 38.08% (roll-confounded).
- Top LIVE families by confirm rate: weather (40%), cross-venue (20%), btc-vol (13%). Fed-term-structure, cpi-ladder, print-response, component-to-aggregate all at 0%.
- Untested generalization slots in the mechanism library: M-01 FOMC minutes → Dec/Jan legs (H-041 QUEUED, needs a read owner); M-02 component → headline (CPI components → headline print; the S-072 shelter/energy feed exists but is monthly, so it cannot move daily); M-10 Jan/Mar tail legs vs ZQ buckets (untested).
- Anomaly screen today: 2 FLAGs, both STALE (9–14 days old, on closed tests — c_btc_5day −73.7% on H-076, d_fed_beta 0.67 on H-071; the live 5-day read killed the −73.7% FLAG on Nov 25). 4 NOTEs, all stale: e_btc_tail_5day 27.04c (H-076), e_btc_tail_daily 6.93c (H-072), c_btc_weekend 10.42% (H-078), f_race_seats −4.91c (H-069).
- Live ledger (do not duplicate): H-101 back-month drift (verdict Dec 3), H-112 Jan-vs-Mar RV (verdict Dec 4), H-109 Dec-leg print-response (verdict Dec 5), H-114 cross-tenor lag (verdict Dec 10), H-118 ZQ tail-skew lag (verdict Dec 24), H-096 Jan print-response (verdict Dec 12), H-081 Nov CPI pair (verdict Dec 10, gap 0.0c on 3 scored reads), H-092 Nov CPI center-leg fade (verdict Dec 10), H-105 whiplash (verdict Dec 18, 1 qualifying day of 20), H-117 ASOS residual lead (verdict Dec 16), H-119 modal-bracket fade (QUEUED behind a 09:00 PT read build due Nov 27), H-120 clean-weekend BTC compression (QUEUED to Nov 28), H-115 5-day BTC level (QUEUED, KXBTCD-26DEC0217 not listed yet, deadline Nov 27), H-103 low-temp revision lag (QUEUED, KXLOW* no events listed, deadline Nov 27), H-122 LAX ASOS residual lead (entered today — the LAX station arm of H-117), H-123 FOMC decision-day Jan-leg lag (entered today — contingent thesis, decision Dec 9).
- Dead (do not re-pitch without new reviving evidence): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals, weather warmth bias as a trade, cross-venue gaps without a settlement screen, M-07 weather width, M-08 cross-venue drift gaps, H-083 Dec H26 vs ZQ bucket (REJECTED Nov 20), H-093/H-099 5-day weekend splits (REJECTED Nov 24), H-094 ETH daily weekend split (REJECTED Nov 24), H-085 IV-crush fade (REJECTED Nov 17).
- Last 3 days' triage losers (do NOT recycle): Nov 25 — ETH clean-day IV-response (3rd), Jan/Mar H26 vs ZQ (4th), NFL Thanksgiving injury lag (5th, latency fantasy); Nov 26 (today) — Nov PPI → Jan H25 print-response successor (a roll of inconclusive H-082 onto a leg that over-moved on PCE), 5-day ladder last-day tail fade (a horizon-mismatch model error — the ladder settles at the 29h close, not the 15h expiry), Dec CPI cross-venue pair (H-081's successor; H-081 scored 0.0c on Nov CPI, so no dislocation is expected).
- Upcoming catalysts: Nov 28–29 weekend (H-120/H-102), Dec 1 Dec nowcast go-live (H-088), Dec 4 payrolls print (H-090/H-098/H-096/H-109/H-114/H-118), Dec 8–9 FOMC (H-123), Dec 10 Nov CPI (H-081/H-092), Dec 11 Nov PPI.

For each of the TWO pitches, give: mechanism (who misprices and why), Counterparty (who is on the other side paying us, and why they persistently accept the losing side), Why-it-survives (our structural angle vs an efficient market), Economics (expected edge vs round-trip fees + spread in cents, rough capacity, expected DOLLARS at a realistic position size — a 1c curiosity on a thin book is not meaty), catalyst within 1–4 weeks, the exact leg and side it would trade (with current spread, taker fee at that price, size at the probationary cap, execution route), hard window end date, verdict bar, and sample size. At least one of the two must be trade-track with a recurring trigger or a dated catalyst within 14 days. Presume the market is right and any apparent dislocation is our model error until the design separates the two.

## Response (gemini-4-neon, thinking high, --max-output-tokens 32768 --retry)

**TRUNCATED — finishReasons=['MAX_TOKENS'], usage: prompt 1631 tokens, candidates 1830, thoughts 30938 (of the 32768 cap). Hypothesis 1 arrives cut off mid-verdict-bar; Hypothesis 2 never arrived. This is the same failure mode as the Nov 19–21 Carbon proposer failures (thinking exhausting the output budget) — now on Neon. Per the role-swap rules the truncated response is partial data, not empty: it is red-teamed as received, not retried as if empty.**

### Hypothesis 1: Weather — Nocturnal-Max / 12-Hour Daytime `MaxT` vs. 24-Hour LST CLI Wedge (Trade-Track)

- **Mechanism (who misprices and why):** Kalshi daily high-temperature contracts (`KXHIGH*`) settle on the official **NWS Daily Climate Report (CLI)**, which measures the maximum temperature across the **24-hour Local Standard Time calendar day (00:00–23:59 LST; identical to local clock time through winter)**. By contrast, the NWS National Digital Forecast Database (`NDFD MaxT`) and nearly all consumer weather apps (Apple Weather, Weather.com, AccuWeather) display the **12-hour daytime maximum (~07:00–19:00 local)**. On winter frontal-passage days when either (a) an overnight cold front drops temperatures steadily after midnight (00:00–05:59 LST is ≥3°F warmer than the afternoon high) or (b) a late-evening warm front spikes temperatures between 20:00 and 23:59 LST, retail traders and forecast-API quoting scripts anchored to daytime `MaxT` systematically under-price the upper brackets on **T-1 evening (20:00–22:00 local)**—after 00Z HRRR/NBM hourly profiles and live upstream ASOS readings confirm the warm sector, yet hours before midnight LST when ASOS-scraping bots have no T-0 observation to lock onto.
- **Counterparty:** Two persistent groups on T-1 evening: (1) retail weather bettors checking consumer weather apps ("Tomorrow's high is 38°F") who sell the `>42°F` upper threshold as "free money" without realizing 00:30 LST will already print 43°F, and (2) mid-tier automated quoting bots ingesting standard daily-high forecast API endpoints (`MaxT` / `temperature_2m_max` daytime schema) rather than computing the `00:00–23:59 LST` ensemble distribution from hourly NBM/HRRR grids. Both accept the losing side persistently because daytime `MaxT` equals 24-hour CLI high on ~85% of days, masking the regime-conditional error in aggregate P&L.
- **Why-it-survives:** This is not a latency trade (the schema wedge sits open on the T-1 evening book for 2–4 hours prior to midnight LST) and not an unconditional warmth bias (which markets learn and price out). Extracting the conditional `MaxT_24h - MaxT_daytime >= 3.0°F` distribution requires parsing hourly NBM/HRRR ensembles aligned strictly to each station's LST calendar boundary AND verifying front-arrival timing against live 20:00–21:00 local ASOS temps to avoid early-front-arrival traps. Institutional weather desks focus capital on T-0 daytime liquidity and intraday ASOS lock-ins rather than policing thin-to-moderate T-1 night books across four cities on frontal regimes.
- **Economics:**
  - **Gross edge:** On gated frontal nights (`MaxT_24h - MaxT_daytime >= 3.0°F` and hourly ensemble `P_24h(> U) - Ask_Kalshi >= +8.0c`), conservative expected gross dislocation is **+10c to +15c** (e.g., upper threshold priced at 26c anchored to daytime `MaxT` vs. 38c–42c fair under the 24h LST ensemble).
  - **Round-trip friction:** Held to NWS CLI settlement next morning (**0c exit spread, 0c exit fee**). One-way entry drag at ~26c ask: **1.35c/ct** taker fee (`0.07 × 0.26 × 0.74`) + **~1.5c–2.0c** half-spread = **~2.9c–3.35c** worst-case full-taker; **~1.5c–2.5c** passive-first (posting bid+1c for 45 min before crossing).
  - **Net edge:** **+6.5c to +11.5c/ct** full-taker (**+7.5c to +12.5c/ct** passive-first).
  - **Rough capacity:** ~$250–$650 per station-day trigger within 3c of top-of-book on T-1 evening (`KXHIGHNY` / `KXHIGHCHI` deepest; `KXHIGHDEN` / `KXHIGHAUS` moderate).
  - **Expected DOLLARS (at probationary cap):** At **$150 capital at risk per trigger** (~600 contracts at 25c avg, capped at $300/night if two stations share a synoptic front), across **10 expected triggers** in the 3-week window at a conservative **+8.0c** net edge = **+$480 expected P&L** (range +$300 to +$650; single-trade SD ≈ $260 at ~40% win rate).
- **Catalyst (1–4 weeks):** Recurring winter synoptic frontal passages across the four mid-latitude stations starting immediately (**Nov 27 – Dec 17, 2026**, with multiple cold/warm-front triggers expected within the next 14 days).
- **Exact Leg and Side:**
  - **Target series:** `KXHIGHNY` (KNYC), `KXHIGHCHI` (KMDW), `KXHIGHDEN` (KDEN), `KXHIGHAUS` (KAUS).
  - **Leg & side:** **Buy YES** on the monotonic upper open threshold leg `KXHIGH<CITY>-26<DDMMM>-T<U>` (`> U°F`, avoiding interior 2°F bucket overshoot risk) when `MaxT_24h - MaxT_daytime >= 3.0°F`, `MaxT_24h >= U - 1.0°F`, live 21:00 local ASOS confirms the warm sector has not already exited (`T_ASOS >= U - 1.5°F` for Case A midnight highs), and `P_24h(> U) - Ask >= +8.0c`.
  - **Typical spread:** 3c–4c wide on T-1 20:00–22:00 local (e.g., 22c/26c on `KXHIGHNY`/`KXHIGHCHI`; 3c–5c on `KXHIGHDEN`/`KXHIGHAUS`).
  - **Taker fee at 26c:** **1.35c/contract** (`0.07 × 0.26 × 0.74`).
  - **Size at probationary cap:** **600 contracts** (~$150 cost at 25c avg) per station-day trigger; max 2 correlated stations ($300) per synoptic front.
  - **Execution route:** Passive limit order at `bid + 1c` (capped at `P_24h - 8.0c`) posted at 20:30 local for 45 minutes; sweep resting ask up to cap only if net edge remains ≥+6.0c; hold to NWS CLI settlement.
- **Hard Window End Date:** **Fri 2026-12-18** (final T-1 entries Thu 2026-12-17 evening, settling Fri 2026-12-18 CLI).
- **Verdict Bar (separating model error from market mispricing):** Every evening across all 4 stations (84 station-days), log Kalshi's 21:00 local implied mean (`μ_Kalshi`), `MaxT_daytime`, `MaxT_24h`, and realized `CLI`.
  - **Model-error gate (control arm, `MaxT_24h - MaxT_daytime <= 0.5°F`, ~65–70 station-days):** Our `MaxT

## Stderr / call metadata

truncated response: finishReasons=['MAX_TOKENS'] usage={'promptTokenCount': 1631, 'candidatesTokenCount': 1830, 'totalTokenCount': 34399, 'promptTokensDetails': [{'modality': 'TEXT', 'tokenCount': 1631}], 'candidatesTokensDetails': [{'modality': 'TEXT', 'tokenCount': 1830}], 'thoughtsTokenCount': 30938, 'serviceTier': 'standard'} extras={}

## REVISE round (constructive red-team, methodology §2)

Red-team scores on the original (partial) Hypothesis 1 — (a) mechanism 3/5 (the 24h CLI vs daytime wedge is real and is H-121's premise, but the T-1 entry prices a forecast ensemble, not an observation); (b) falsifiability 2/5 (verdict bar truncated mid-sentence — incomplete as received); (c) novelty 2/5 (restates H-121's mechanism; the T-1 entry window / threshold leg / ensemble trigger are differences, but the wedge is the same); (d) edge/effort 2/5; (e) viability 1/5 (FATAL as received: 600 contracts / ~$150 max loss is 60x the probationary cap of $2.50 — the $480 expected P&L is invalid under the lab's hard risk limits); (f) meatiness 1/5 (at the correct size the economics were unstated); (g) executability 3/5 (the leg exists, but the hourly NBM ensemble trigger feed does not exist yet). Verdict: REVISE (the mechanism is the lab's best family and the three problems are fixable). Repair list: (1) recompute Economics at the probationary cap; (2) restate the full verdict bar; (3) distinguish from H-121 explicitly or withdraw.

### Repair-list prompt

Revise ONE hypothesis proposal (your Hypothesis 1 from the previous call: the weather "Nocturnal-Max / 12-Hour Daytime MaxT vs 24-Hour LST CLI Wedge", trade-track, T-1 evening entry buying the upper threshold leg KXHIGH<CITY>-T<U> when MaxT_24h - MaxT_daytime >= 3.0F). Your previous response was TRUNCATED mid-verdict-bar (the output-token cap cut it off), so the proposal as received is incomplete. Fix the three problems below and return the FULL revised proposal in the step-3 format (mechanism, Counterparty, Why-it-survives, Economics, catalyst, exact leg and side, hard window, verdict bar, sample size) — keep it BRIEF, under 800 words.

REPAIR 1 — Sizing violates the lab's hard risk limits.
PROBLEM: The proposal sizes 600 contracts (~$150 max loss) per trigger. The lab's probationary cap is max loss max(2.5% of venue book, $2.50) — about $2.50, i.e. ~10 contracts at 25c. The "$480 expected P&L" is computed at a position 60x the cap and is invalid.
FIX: Recompute the Economics at the probationary cap (max loss $2.50, ~10 contracts at 25c, ~$0.80-$1.25 expected per trigger at +8c net). State the contract count, the max loss in dollars, and the expected dollars at that size.
VERIFY: The revised Economics line states the contract count, the max loss, and the expected dollars at probationary size.

REPAIR 2 — Verdict bar truncated.
PROBLEM: The verdict bar arrived cut off mid-sentence ("Model-error gate (control arm...): Our MaxT") — no complete verdict bar, sample size, or CONFIRM/REJECT/INCONCLUSIVE bars.
FIX: Restate the FULL verdict bar (control arm + trigger arm, CONFIRM/REJECT/INCONCLUSIVE, sample size in station-days/triggers).
VERIFY: The verdict bar is complete and self-contained.

REPAIR 3 — Overlap with the live H-121.
PROBLEM: The mechanism overlaps the live H-121 (nocturnal-high cold-front framing, entered Nov 25, TESTING) — both trade the NWS CLI 24h-high vs daytime-forecast wedge.
FIX: State explicitly how this is a distinct test — the entry window (T-1 20:00-22:00 local vs H-121's T+0 08:30-09:30 ET read), the leg (upper threshold T<U> vs H-121's bracket containing round(T_max)), and the trigger (24h ensemble forecast vs H-121's observed ASOS overnight max) — or concede it is a variant of H-121 and withdraw it.
VERIFY: The revised proposal names the three differences and the test does not double-count H-121's triggers.

Context for the revision: the lab's live weather entries are H-105 whiplash (1 qualifying day of 20), H-117 ASOS residual lead (2 cold triggers Nov 25, both unquotable), H-121 nocturnal-high (0 qualifying city-days Nov 25-26), H-122 LAX ASOS residual lead (entered today, trigger 1 warm R +7.0F, above-bracket B82.5 quotable 35/36). The LAX brackets are 2F wide (78-79, 80-81, 82-83, 84-85). The NWS CLI high is the settlement for KXHIGH ladders.

### Revision response (gemini-4-neon, thinking high, --max-output-tokens 32768 --retry)

### Revised Hypothesis Proposal: T-1 Nocturnal-Max / 12h Daytime MaxT vs. 24h LST CLI Wedge (Trade-Track)

**Mechanism:**  
Kalshi `KXHIGH` contracts settle on the NWS Daily Climate Report (CLI) maximum temperature over the full 24-hour Local Standard Time (LST) day (00:00–23:59 LST; 01:00–00:59 LDT). Ahead of sharp overnight cold fronts, the calendar-day high occurs between 00:00 and 06:00 LST, exceeding the headline 12-hour daytime MaxT (07:00–19:00 local) by `>=3.0°F`. When T-1 evening hourly NWP/ensemble guidance (18z–00z HRRR/NBM) forecasts `MaxT_24h_LST - MaxT_daytime >= 3.0°F`, the `KXHIGH` upper tail is underpriced relative to true 24h CLI exceedance probability.

*Explicit distinction from live H-121:* This is an ex-ante forecast-pricing test, distinct from H-121 on three dimensions: (1) **Entry window** is T-1 evening (20:00–22:00 local) vs. H-121's T+0 morning read (08:30–09:30 ET); (2) **Exact leg** is the upper cumulative threshold `KXHIGH<CITY>-T<U>` vs. H-121's 2°F interior bracket containing `round(T_max)`; (3) **Trigger** is the T-1 24h LST ensemble forecast wedge (`>=3.0°F`) vs. H-121's observed T+0 ASOS overnight maximum. Triggers are tracked in an isolated T-1 ledger; any city-day triggered here is excluded from H-121's morning P&L/trigger count so the lab never double-counts overlapping events or risk.

**Counterparty:**  
Retail Kalshi traders anchoring T-1 bids/asks to consumer 12-hour daytime highs (Apple/Weather.com/NWS point text) and market makers seeding T-1 evening `KXHIGH` ladders from standard daytime MOS/NDFD MaxT grids rather than 24h LST hourly maxima.

**Why-it-survives:**  
Nocturnal-max cold fronts occur on only ~6–10% of cool-season station-days, creating low aggregate drag for generic MM models. Meanwhile, thin T-1 evening liquidity deters sharper weather desks, which wait for T+0 morning ASOS confirmation (as in H-121) rather than warehousing overnight frontal-timing variance.

**Economics:**  
Sized strictly to the lab's probationary cap of `max(2.5% of venue book, $2.50)` = **$2.50 max loss per trigger**. Buying an OTM upper threshold leg at a typical **25¢** entry (allowed range 15¢–35¢) yields **10 contracts** per trigger (**$2.50 max loss**). At ~35% modeled exceedance probability vs. 25¢ entry (+10¢ gross), subtracting ~1.5¢–2.0¢ Kalshi fees and spread leaves **+8¢ net edge per contract**, or **$0.80 expected P&L per trigger** (range **$0.80–$1.20** for +8¢ to +12¢ net edge; ~$16–$24 expected across a 20-trigger test). If entry price differs from 25¢, contract count scales to `floor($2.50 / entry_price)` to hold max loss <=$2.50.

**Catalyst:**  
Overnight pre-frontal warmth (00:00–06:00 LST) printing on ASOS by T+0 morning (repricing the ladder) and locking in the official NWS CLI high at T+1 settlement.

**Exact leg and side:**  
**BUY YES** on the upper cumulative threshold `KXHIGH<CITY>-T<U>` where `U` falls between `MaxT_daytime + 1°F` and `MaxT_24h_LST`, selecting the closest quotable `T<U>` priced 15¢–35¢ with >=+8¢ modeled net edge after fees. Post limit at midpoint/touch; cross the ask only if ask <=35¢ and net edge >=+8¢.

**Hard window:**  
**45 calendar days** (or 25 executed/quotable triggers, whichever comes first), scanning 6 core Kalshi cities (NYC, CHI, DEN, AUS, MIA, LAX) nightly at **T-1 20:00–22:00 local time**.

**Verdict bar:**  
* **Control arm (model-error & baseline gate):** Monitor non-wedge station-days (`MaxT_24h_LST - MaxT_daytime < 1.0°F`) on matched `T<U>` legs priced 15¢–35¢. Pass requires 24h NWP forecast mean bias `<= +1.0°F` vs. CLI actuals and control-leg realized EV within `[-4¢, +4¢]`/contract, confirming edge stems from the nocturnal wedge rather than warm-model bias or generic tail cheapness.  
* **CONFIRM (trigger arm):** `>=20` quotable triggers across `>=12` distinct calendar days; realized net P&L `>= +5¢`/contract (`>= +$10.00` at 10-contract probationary size) after fees/slippage; realized win rate exceeds mean entry price by `>= +6` percentage points; control-arm gate passes.  
* **REJECT (trigger arm):** Realized net P&L `<= 0¢`/contract at `N >= 20` triggers; OR `>=70%` of qualifying forecast-wedge days are unquotable or already priced within 3¢ of 24h-model fair value at T-1 evening (evaluated after `>=15` qualifying forecast days); OR control-arm warm bias `> +1.5°F` accounts for the wedge.  
* **INCONCLUSIVE:** `<20` quotable triggers within 45 days (sparse frontal regime), or realized net P&L strictly between `0¢` and `+5¢`/contract at `N = 20–25`.

**Sample size:**  
**20–25 quotable triggers** from **~270 scanned station-days** (6 cities × 45 days; ~8–10% expected nocturnal-wedge frequency) plus **`>=60` control station-days**, with zero double-counting of H-121 triggers.

### Red-team scores on the revision — (a) 4/5, (b) 4/5, (c) 3/5, (d) 3/5, (e) 3/5, (f) 2/5, (g) 3/5. Hard gates: falsifiability 4≥3 PASS, novelty 3≥3 PASS, viability 3≥3 PASS, no fatal flaw. Verdict: PASS — entered as H-124, QUEUED behind the T-1 24h-ensemble parse build (the hourly NBM/HRRR ensemble trigger feed does not exist yet; owner hypothesis job, build by Dec 5, 2026). Hypothesis 2 from the original call was never received (the response truncated before it) — recorded as not received, not retried.
