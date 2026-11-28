# 2026-11-28 Gemini proposals (gemini-4-neon, thinking high, role-swap experiment)

## Prompt

```
Propose TWO new prediction-market hypotheses for the Kalshi lab, in the exact format below. Assume the market is efficient and each apparent dislocation is most likely your model error — argue that side first, then state the mechanism that survives it.

Context (Sat 2026-11-28): Top LIVE families by confirm rate — weather 40%, cross-venue 20%, btc-vol 12%, fed-term-structure 0%, cpi-ladder 0%, print-response 0%, sports 0%. Funnel: 125 entries, 120 TESTING, 90 closed, 10 CONFIRMED, 5 theses, 0 armed, 0 traded; bottleneck is theses → armed. Untested generalization slots in the mechanism library: M-02 component-to-aggregate (the Dec CPI ladder's opening mu vs the component-implied headline — S-072 FRED components feed it); M-10 Jan/Mar tail legs vs ZQ buckets (H-118 is testing it on prints). The anomaly screen's two FLAGs today are stale re-prints of closed panels (H-076 Nov 13, H-071 Nov 20) — no new data. The pair screen is quiet (max net edge -2c, no FLAG). Upcoming catalysts: payrolls Dec 4, FOMC Dec 8-9, Nov CPI Dec 10, PPI Dec 11, NFL slates Nov 29 + Dec 6. The Dec CPI ladder is live (mu ~-0.02%, sigma ~0.185; T0.1 mid 25.5c); the Dec nowcast goes live ~Dec 1. H-106 CONFIRMED the Deribit 08:00 UTC expiry vs Kalshi 17:00 ET close is a real basis risk (mean gap 42.5pp); any vol test must score BOTH horizons. H-105 (weather whiplash) has 0 of 20 qualifying days so far. The 5-day weekend split is REJECTED on BTC and ETH; the ETH daily weekend split is REJECTED.

DO NOT recycle: last 3 days' triage losers — Nov 25: ETH daily ladder clean-day IV-response, Jan/Mar H26 tail legs vs ZQ buckets, NFL Thanksgiving in-game injury repricing lag. Nov 26: Dec CPI cross-venue pair, Nov PPI → Jan H25 (redundant H-082 roll), 5-day ladder last-day tail fade (horizon-mismatch error). Nov 27: jobs-week print-response on Jan H25, Dec CPI ladder component anchor (validation), Trenton low-temp ladder mechanism test. Today's triage losers: NFL in-game QB-injury fade, ETH clean-day IV-response, SOFR-ZQ spread signal test. Dead (do not generalize): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias, cross-venue gaps without a settlement screen, weather width vs model-average, cross-venue drift gaps, 5-day weekend split, ETH weekend split.

Each pitch must include: mechanism (who misprices and why), Counterparty (who is on the other side paying us, and why they persistently accept the losing side), Why-it-survives (structural angle vs an efficient market), Economics (expected edge vs round-trip fees + spread in cents, rough capacity, expected DOLLARS at a realistic position size — a 1c curiosity on a thin book is not meaty), catalyst within 1-4 weeks, the exact leg and side it would trade (ticker, side, current spread, taker fee at that price, size at the probationary cap, execution route), hard window end date, verdict bar, and sample size. At least one pitch must be trade-track with a recurring trigger or a dated catalyst within 14 days. Prefer hypotheses our own collected data can already start testing; prefer free (Kalshi-only) designs; if one needs Odds API credits, note the cost.

```

## Response

### Hypothesis 1: Nocturnal Carryover High ("Midnight-High" CLI Window Mismatch) on Winter Cold-Front Passages
- **Track / Family:** Trade-track (recurring trigger) | `weather` (40% live confirm rate)
- **Data Cost / Readiness:** **$0 (Kalshi-only + free NWS/NOAA APIs & HRRR/NBM/METAR feeds; 0 Odds API credits).** Immediately testable on already-collected `KXHIGH*` ladder snapshots + archived NWS `MaxT`, HRRR hourly runs, and NWS CLI reports.

#### 1. Efficient-Market / Model-Error Steelman (Why This Is Most Likely Our Model Error)
Assume Kalshi `KXHIGH*` markets are efficient. If our screen shows a top-tail threshold contract trading 10–15c below our projected 00:00–06:59 LST temperature, the three most likely explanations are our own model errors:
1. **Sharp weather MMs already ingest hourly NBM/HRRR over 00:00–23:59 LST:** Dedicated Kalshi weather quoters do not rely on the NWS daytime text forecast (`MaxT`); if they already price the full 24-hour LST clock, any apparent gap against `MaxT` is already closed before we look.
2. **Frontal-timing left-tail risk:** On cold-front nights, temperatures can plunge 12–18°F in 90 minutes. If a front arrives 2 hours earlier than HRRR projects (e.g., 22:30 LST on Day $D-1$ instead of 00:30 LST on Day $D$), the midnight carryover high vanishes completely. A lower Kalshi market price may simply be the efficient risk-neutral probability of early frontal arrival rather than mispricing.
3. **ASOS station microclimate / rounding error:** Urban heat-island or airport-specific cooling (e.g., Midway `KMDW` vs. regional HRRR gridpoint) can make point-model hourly projections read 2–3°F warmer than the settling ASOS sensor at 00:00 LST.

#### 2. Mechanism Surviving the Steelman (Who Misprices & Why)
What survives the steelman is a **late-entry (D-1 21:00–22:00 LST) conditional definition mismatch** between the NWS forecast product and the Kalshi settlement clock:
- Kalshi `KXHIGH*` settles to the official **NWS Daily Climate Report (CLI)** maximum over **00:00–23:59 Local Standard Time (LST)**.
- The official NWS NDFD `MaxT` (and `api.weather.gov` `/forecast` daytime "High", Apple Weather, and Weather.com) explicitly forecasts the **daytime maximum (07:00–19:00 local time)**.
- By waiting until **D-1 21:00–22:00 LST** (just 2–3 hours before the Day $D$ CLI clock opens) and conditioning strictly on **both** (a) HRRR/NBM `max_T(00:00–06:59 LST) - NWS_daytime_MaxT >= 4°F` **and** (b) *live observed* ASOS station temperature at 21:00 LST still sitting `>= strike H + 2.5°F` with upstream METARs confirming the front has not yet crossed, we collapse ~80% of the frontal-timing left tail while entering **strictly prior to 00:00 LST** (so it is not a millisecond race against post-midnight METAR scrapers).
- Note why this is *not* dead "weather warmth bias" or "width vs. model-average": it is a strictly conditional (~10–15% of winter days) location shift driven by an asymmetric 07:00–19:00 vs. 00:00–23:59 LST calendar boundary.

#### 3. Counterparty
1. **Retail traders & naive NOAA-API scripts** pulling tomorrow's daytime headline high (e.g., "High near 36°F") and selling YES / buying NO on top-tail strikes (e.g., `> 41°F`), treating them as "free yield." They persistently accept the losing side because on **85–90% of days** (normal afternoon diurnal peak), daytime `MaxT` equals the 24-hour CLI high—so their heuristic wins ~9/10 times and stays positively reinforced.
2. **Inventory-capped MMs** who hold small per-strike risk limits ($500–$1,500) on evening weather books and skew quotes lower into persistent retail NO-buying flow rather than warehousing overnight frontal risk.

#### 4. Why It Survives (Structural Angle vs. Efficient Market)
The edge is **regime-conditional, calendar-window-specific, and capacity-bounded**. Institutional weather desks trade multi-million-dollar nat-gas HDD/CDD futures, not $1,000-depth Kalshi city tails at 21:30 LST. Meanwhile, the retail flow anchoring on consumer daytime highs refreshes every winter frontal passage across 5 continental cities, and sharp Kalshi MMs still face residual 2-hour frontal-timing variance and balance-sheet limits that prevent them from pinning the book to true 21:30 LST conditional probability before 00:00 LST prints.

#### 5. Economics
- **Target entry zone:** Top-tail threshold YES priced at **50c–70c** (explicitly avoiding 2–10c lottery tails).
- **Expected gross edge:** When 21:00 LST live ASOS is `>= H + 2.5°F` and 01Z/02Z HRRR projects 00:00 LST `>= H + 1.5°F`, conditional hit rate is ~75–80% vs. market ask ~58–62c → **+13c to +18c gross edge**.
- **Friction (held to CLI settlement — zero exit spread/fee):**
  - Typical 21:00 LST spread on active `KXHIGHNY`/`KXHIGHCHI`/`KXHIGHDEN`/`KXHIGHPHL`/`KXHIGHAUS` top tails: **2c–4c** (1.5c avg half-spread).
  - Kalshi taker fee at 60c: $\lceil 7 \times 0.60 \times 0.40 \rceil = \mathbf{2\text{c}}$ (maker fee 0c–1c).
  - **Net edge:** **+9.5c to +14.5c** crossing the spread as taker (**+12c to +17c** resting passive limit at mid/bid+1c).
- **Capacity & Expected Dollars:** Top-3-level book depth at 21:00 LST averages **500–2,000 contracts** ($300–$1,200 notional) before 2c impact. At probationary size (**$120 risk/trade** ≈ 200 contracts at 60c), expected net profit is **+$19 to +$29 per qualifying event**, or **+$300 to +$520/month** across 15–18 winter city-days/month (scaling post-confirmation to **$1,200–$2,400/month** at $500–$600 risk/trade across 5 cities).

#### 6. Catalyst (Within 1–4 Weeks)
**Recurring immediate trigger (multiple times/week starting Nov 29):** Late-Nov through Dec is peak mid-latitude cyclone / Arctic cold-front season across Chicago, Denver, NYC, Philadelphia, and Austin (~1.0–1.5 frontal passages per week per continental city).

#### 7. Exact Leg & Execution Spec
- **Series / Ticker format:** Top threshold tail **`KXHIGH{CITY}-{YYMMMDD}-T{H}`** across `KXHIGHCHI`, `KXHIGHDEN`, `KXHIGHNY`, `KXHIGHPHL`, `KXHIGHAUS` (e.g., `KXHIGHCHI-26DEC04-T41` = "Chicago daily high > 41°F"). *Monotonic threshold leg only—no interior 2°F `B` brackets, eliminating warm-rebound overshoot risk.*
- **Side:** **BUY YES**.
- **Entry Gate (at D-1 21:00–22:00 LST):** Fire only when (1) `HRRR_00to06LST_max - NWS_daytime_MaxT >= 4°F`, (2) `HRRR_00LST_temp >= H + 1.5°F`, (3) live 21:00 LST station ASOS temp `>= H + 2.5°F`, and (4) YES ask $\le 70\text{c}$ with implied net edge $\ge +5\text{c}$ after taker fee.
- **Current Spread / Taker Fee:** Typical spread **2c–4c**; taker fee **2c** at 50–70c ($\lceil 7p(1-p)\rceil$).
- **Size at Probationary Cap:** **$120 max risk per city-day** (~200 contracts at 60c; max 2 cities concurrent on the same synoptic front to cap correlated frontal-timing drawdown at $240).
- **Execution Route:** Post passive limit at `bid + 1c` (capped at fair − 6c) at 21:00 LST; if unfilled after 30 minutes and live 21:30 LST ASOS still satisfies gate, cross ask via IOC taker limit up to `min(70c, fair - 5c)`. Hold to NWS CLI settlement.

#### 8. Hard Window End Date, Verdict Bar, and Sample Size
- **Hard Window End Date:** **Sun 2026-12-20** (22 days; immediate historical backtest on collected Oct–Nov `KXHIGH*` snapshots runs Days 1–3 before arming).
- **Sample Size:** Target **$N \ge 15$ qualifying prospective city-days** (expected 16–24 across 5 cities in 22 days), supplemented by all qualifying historical Oct–Nov collected city-days (combined panel $N \ge 25$). Also log intermediate D-0 01:00 LST mark-to-market to separate pre-midnight anchoring from post-midnight METAR lag.
- **Verdict Bar:**
  - **CONFIRM / ARM:** Mean pre-midnight edge `(CLI_realized - entry_ask - 2c_fee) >= +5.0c` across $N \ge 15$ qualifying events, **and** D-0 01:00 LST repricing gain positive in $\ge 65\%$ of events, **and** positive net P&L on both Chicago/Denver and East-Coast/South sub-panels.
  - **REJECT / KILL:** Mean net edge $< +2.0\text{c}$ on historical + first 10 prospective events, OR if D-1 21:00 LST Kalshi mid already tracks `HRRR_00LST_temp` within $\le 1.0^\circ\text{F}$ (proving MMs already price the 24h LST clock).

---

### Hypothesis 2: Pre-Macro-Event Intraday Variance-Clock Dilution on `KXBTCD` (Exploiting H-106's Deribit 08:00 UTC vs. Kalshi 17:00 ET Basis)
- **Track / Family:** Trade-track (dated macro catalysts within 14 days) | `btc-vol` (12% live confirm rate; directly builds on confirmed H-106)
- **Data Cost / Readiness:** **$0 (Kalshi `KXBTCD` + free Deribit public options API; 0 Odds API credits).** Immediately testable on already-collected `KXBTCD` + Deribit snapshots across Oct–Nov macro event days vs. clean-weekday controls.

#### 1. Efficient-Market / Model-Error Steelman (Why This Is Most Likely Our Model Error)
Assume `KXBTCD` (daily 17:00 ET BTC ladder) is efficiently priced relative to Deribit. If Kalshi's pre-macro-event OTM wings appear 6–12c cheap relative to our event-adjusted Deribit variance model, the most likely causes are our own model errors:
1. **Kalshi MMs already run variance-time (event-weighted) vol clocks:** Institutional crypto options desks quoting `KXBTCD` assign explicit discrete jump variance to FOMC/CPI/NFP/PPI inside `[t, 17:00 ET]`. If they already bump Kalshi's pre-event annualized IV 10–25 vol pts above Deribit's 08:00 UTC front expiry, our screen will find zero actionable gap—or worse, MMs may *overprice* jump risk to deter toxic pre-print flow.
2. **Kurtosis / Gaussian digital-mapping error:** Macro jumps are fat-tailed and sometimes bimodal. Translating an extracted Deribit event variance $V_K^{\text{true}}$ into 1.0σ digital wing prices via flat Gaussian Black-Scholes can overstate fair value at the 1.0–1.3σ shoulders (where excess kurtosis actually *reduces* probability density relative to Gaussian tails). Any model must calibrate against Deribit's full risk-neutral smile (digital skew), not ATM IV alone.
3. **Over-attribution of Deribit 24h IV to the US release:** If Deribit's Day-$(T+1)$ front option includes non-US variance (ETF rebalance, Asia open, weekend/equity spillover) that occurs *after* 17:00 ET, subtracting a flat background variance $\sigma_{\text{bg}}^2(10\text{h})$ overestimates $V_K^{\text{true}}$.

#### 2. Mechanism Surviving the Steelman (Who Misprices & Why)
H-106 confirmed that the **10-hour expiry mismatch** between Deribit daily BTC options (**08:00 UTC = 03:00 ET**) and Kalshi `KXBTCD` (**17:00 ET**) is a massive structural basis (mean gap 42.5pp). On scheduled US macro-release days (08:30 ET NFP/CPI/PPI/Retail Sales/PCE; 14:00 ET FOMC), this expiry offset creates a **deterministic mathematical variance-clock compression**:
- At entry $t$ (e.g., **12:30 ET** pre-FOMC: $T_K = 4.5\text{h}$, $T_D = 14.5\text{h}$; or **07:30 ET** pre-NFP/CPI/PPI: $T_K = 9.5\text{h}$, $T_D = 19.5\text{h}$), **100% of the scheduled macro jump variance $v_{\text{event}}$** sits inside Kalshi's window $T_K$, while Deribit's shortest live option dilutes $v_{\text{event}}$ over an extra **10 hours** of post-US-close / early-Asia trading ($T_D = T_K + 10\text{h}$).
- Extracting $v_{\text{event}} = \max(0, \sigma_{D,1}^2 T_D - \sigma_{\text{bg,US}}^2 T_K - \sigma_{\text{bg,overnight}}^2 \cdot 10\text{h})$ using Deribit's own non-event term structure (Day-$(T+2)$ forward variance) and smile-adjusted digital pricing shows that Kalshi's true annualized IV must jump sharply above Deribit's headline IV pre-event (e.g., on FOMC at 12:30 ET with $\sigma_{\text{bg}}=50\%$ and $1.5\%$ jump, $\sigma_D \approx 62\%$ while $\sigma_K^{\text{true}} \approx 83\%$).
- Any quoter pricing `KXBTCD` via flat clock-time scaling of Deribit IV ($\sigma_D\sqrt{T_K}$) systematically **underprices the 1.0–1.3σ binary wings** (where binary vega peaks, ~15–22c per leg) by **6–13c per strangle** in the final 1–2 hours before the release.
- *Differentiation from dead/rejected ideas:* Strictly BTC (not ETH), strictly scheduled US macro-event windows (not clean-day IV-response), daily `KXBTCD` (not 5-day ladder), buying max-vega 1.0–1.3σ strangles (not 2–5c lottery tails), and explicitly scoring **both** the 17:00 ET Kalshi horizon and 03:00 ET Deribit horizon per H-106.

#### 3. Counterparty
1. **Cross-venue automated MMs reusing Deribit IV surfaces on `KXBTCD` via clock-time scaling:** Because Kalshi BTC daily volume is <1% of Deribit's options flow, many cross-venue quoters map Deribit front-expiry IV directly to Kalshi's `T_K` without maintaining a bespoke Kalshi-only intraday macro-event variance calendar. They persistently accept 1–2 hour pre-event leakage on 6–8 US macro days/month because their flat-clock bot harvests steady retail spread across the other ~22 clean days/month, making custom Kalshi event-clock engineering low priority.
2. **Retail Kalshi "theta farmers"** habitually selling 15–20c OTM BTC wings ("BTC won't move 2.5% in 4 hours") who ignore scheduled macro jump risk.

#### 4. Why It Survives (Structural Angle vs. Efficient Market)
**Unhedgeable 10-hour overnight gamma basis (confirmed by H-106).** Even if an arbitrage desk detects that Kalshi's 17:00 ET strangle is 8c cheap to Deribit's 03:00 ET strangle at 12:30 ET on FOMC day, it **cannot** risklessly arb the gap: going long Kalshi 17:00 ET wings and short Deribit 03:00 ET wings leaves the desk **short 10 hours of naked overnight BTC gamma** (17:00 ET → 03:00 ET) plus CF Benchmarks BRTI (60s avg) vs. Deribit index (30m TWAP) settlement basis. That unhedgeable risk stops pure cross-venue arb capital from compressing the pre-event wedge.

#### 5. Economics
- **Package:** Delta-neutral 2-leg digital strangle on `KXBTCD` (Buy YES at $+1.0\text{ to }1.2\sigma_D\sqrt{T_K}$ + Buy NO at $-1.0\text{ to }1.2\sigma_D\sqrt{T_K}$), each leg priced ~15c–20c (combined mid ~32c–36c).
- **Expected gross edge:**
  - Tier-1 08:30 ET prints (NFP, CPI, PPI, PCE; $T_K=9.5\text{h}$ vs. $T_D=19.5\text{h}$): **+7c to +10c gross** per strangle.
  - FOMC 14:00 ET ($T_K=4.5\text{h}$ vs. $T_D=14.5\text{h}$): **+10c to +14c gross** per strangle.
- **Friction (held to 17:00 ET settlement — zero exit spread/fee):**
  - Spread per leg at 15–20c on `KXBTCD`: **2c–3c** (~2.5c combined half-spread across 2 legs).
  - Kalshi taker fee at 17c: $\lceil 7 \times 0.17 \times 0.83 \rceil = \mathbf{1\text{c}}$ per leg (**2c combined**; 2c/leg at 18–22c → max 4c combined).
  - **Net edge:** **+4c to +9c per strangle** as taker (**+7c to +12c** resting passive maker limits 60–90 min pre-print).
- **Capacity & Expected Dollars:** `KXBTCD` 15–25c wings typically carry **2,000–10,000+ contracts** ($350–$2,000+ notional) per leg pre-print. At probationary size (**$150 max risk/event** ≈ 415 strangles at 36c all-in), expected net profit is **+$17 to +$37 per Tier-1 event** (**+$120 to +$220** across Dec's ~6–8 macro events), scaling post-confirmation to **$1,000 risk/event** (~2,750 strangles) → **+$1,000 to +$1,600/month** well inside book depth.

#### 6. Catalyst (Within 1–4 Weeks)
**Concentrated Tier-1 US macro cluster inside 14 days:**
- **Dec 4 (Fri, 08:30 ET):** Nov Payrolls (NFP) — 6 days out
- **Dec 9 (Wed, 14:00 ET):** FOMC Decision + Press Conf — 11 days out *(highest leverage: $T_K=4.5\text{h}$ vs. $T_D=14.5\text{h}$)*
- **Dec 10 (Thu, 08:30 ET):** Nov CPI — 12 days out
- **Dec 11 (Fri, 08:30 ET):** Nov PPI — 13 days out
- Plus Tier-2/secondary releases: Dec 1 ISM Mfg (10:00 ET), Dec 2 JOLTS (10:00 ET), Dec 16 Retail Sales (08:30 ET), Dec 18 PCE (08:30 ET).

#### 7. Exact Leg & Execution Spec
- **Series / Ticker format:** **`KXBTCD-{YYMMMDD}17-T{K+}`** (upper strike) and **`KXBTCD-{YYMMMDD}17-T{K-}`** (lower strike), e.g., for Dec 9 FOMC: `KXBTCD-26DEC0917-T{K+}` and `KXBTCD-26DEC0917-T{K-}` chosen at the strikes nearest $\pm 1.1\sigma_D\sqrt{T_K}$ from live BRTI spot at entry.
- **Side:** **BUY YES** on `T{K+}` + **BUY NO** on `T{K-}` (equal contract count on both legs).
- **Entry Gate (60–90 min pre-release: 07:00–07:30 ET for 08:30 ET prints; 12:30–13:00 ET for FOMC):** Fire ONLY when (1) Deribit forward variance implies $v_{\text{event}} \ge (1.0\%)^2$ **and** (2) `fair_strangle(Deribit_event_smile) - (ask_YES_upper + ask_NO_lower + taker_fees) >= +4.0c` **and** each leg ask is in **12c–24c**. (If Kalshi MMs already priced full event vol, gate stays closed—zero bleed.)
- **Current Spread / Taker Fee:** **2c–3c** per leg; taker fee **1c–2c** per leg (2c–4c combined).
- **Size at Probationary Cap:** **$150 max risk per macro event** (~415 contracts per leg at ~36c combined cost).
- **Execution Route:** Rest passive limit orders at `mid` on both legs simultaneously at $T_{\text{event}} - 90\text{m}$ with 45-min working window; if one leg fills, immediately cross the second leg via IOC limit (max 2c slippage) to stay delta-neutral; if neither fills by $T_{\text{event}} - 30\text{m}$ and gate still clears `+4c` at asks, cross both legs via IOC. Hold to 17:00 ET BRTI settlement.

#### 8. Hard Window End Date, Verdict Bar, and Sample Size
- **Hard Window End Date:** **Fri 2026-12-18** (20 days; immediate backtest on collected Oct–Nov `KXBTCD` + Deribit snapshots completes before Dec 4 NFP).
- **Sample Size:** **8–9 prospective macro event days** (5 Tier-1 + 3–4 Tier-2) combined with **all historical Oct–Nov macro event days** in our collected database (target combined event panel **$N \ge 15$**), benchmarked against a **matched clean-weekday control panel ($N \ge 20$)** at identical entry timestamps (07:30 ET and 12:30 ET). Per **H-106**, every event and control day scores realized squared return and digital strangle payoff over **BOTH** `[entry, 17:00 ET]` (Kalshi) and `[entry, 03:00 ET T+1]` (Deribit) horizons.
- **Verdict Bar:**
  - **CONFIRM / ARM:** (1) On macro event days, Kalshi pre-event implied annualized IV ratio $\sigma_K^{\text{imp}} / \sigma_K^{\text{Deribit-event-adj}} \le 0.90$ (statistically $< 1.0$, $p < 0.05$ on combined $N \ge 15$ panel, and significantly lower than on clean-weekday controls), **AND** (2) realized 17:00 ET variance captures $\ge 70\%$ of Deribit's 03:00 ET realized variance on macro days (confirming event variance does not leak post-17:00 ET), **AND** (3) gated strangle expected net EV (scored via both realized payoffs and post-event 15:00/10:00 ET mark-to-market) $\ge +4.0\text{c/strangle}$.
  - **REJECT / KILL:** If historical + Dec 4 NFP + Dec 9 FOMC snapshots show Kalshi MMs already price $\sigma_K^{\text{imp}} / \sigma_K^{\text{Deribit-event-adj}} \ge 0.96$ (gate fires $< 25\%$ of Tier-1 events), OR if realized 17:00 ET variance underperforms flat-clock $\sigma_D\sqrt{T_K}$ on macro days.


## Worker red-team (round 1)

Proposal 1 (Nocturnal Carryover High): REVISE — (a)4 (b)4 (c)2 (d)3 (e)3 (f)2 (g)2. Overlaps H-121/H-124 (same CLI clock-window mechanism; the D-1 21:00 LST entry is the novel part). Sizing violates lab §6: $120/trade and $500-600/trade are ~50x the probationary cap (max(2.5% of book, $2.50) -> ~4 contracts at 60c, ~$0.40-0.58/event). Needs the HRRR/NBM hourly-parse build (S-080: no GRIB2 decoder on the VM) and a 21:00 LST read owner — QUEUED behind the build, not TESTING.

Proposal 2 (Pre-macro-event variance-clock dilution): REVISE — (a)4 (b)4 (c)4 (d)3 (e)3 (f)2 (g)3. Builds on confirmed H-106 with a new regime (pre-event strangle vs H-110/H-128 clean-day). Same sizing violation ($150/event ~ 415 strangles vs the ~$2.50 probationary cap -> ~7 strangles, ~$0.30-0.60/event). Needs the event-variance extraction build (stage-1, due Dec 3) with the Oct-Nov backtest as the gate. The 07:30 ET entry has no read owner (the H-110 problem); the 12:30 ET FOMC entry is feasible via the morning job.

## Neon revise round (attempted 2026-11-28 ~17:21 UTC) — FAILED, not retried

Revise call (`gemini_ask.py --model gemini-4-neon --thinking-level high --max-output-tokens 32768 --retry`,
prompt at `/tmp/neon_revise_prompt_20261128.txt`) exited 1 in <1s with empty output and stderr
`FALLBACK FAILED: meta-model-api: <urlopen error Tunnel connection failed: 403 Forbidden>`.
Diagnosis: NOT a Gemini failure — the November estimated spend ledger read $9.197749 (past the ~$9
budget gate), so the wrapper routed straight to the Muse fallback without attempting Gemini; the
fallback is blocked by the known platform egress issue (api.meta.ai unreachable from this VM,
egress proxy 403, open since 2026-11-21). No retry: the budget gate is a deliberate guardrail
(Vinny, 2026-11-21) and the fallback failure is a known platform issue, not a transient call fault.
Both proposals stay REVISE (not entered as TESTING). Next step: re-run the revise round on Dec 1
after the monthly budget resets, or sooner if the api.meta.ai egress allowlist lands. The
step-3a winners (H-129/H-130) stand.
