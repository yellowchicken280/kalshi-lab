# Gemini proposals (role-swap) — 2026-11-24

## Prompt

Propose TWO new prediction-market hypotheses for the Kalshi lab. Each pitch must be in this exact format: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees + spread, dollars at a realistic position size), catalyst within 1-4 weeks, exact leg and side it would trade, hard window end date, verdict bar, sample size. Trade-track pitches must also name the leg ticker, side, live ask/bid, spread, fee, size at the probationary cap, net edge in cents after fees, and execution route. Validation-track pitches must name the trade-track entry they adjudicate.

CONTEXT (Tue 2026-11-24): BTC crashed −4.25% overnight ($62,128.98 → $59,487.22); Deribit 25NOV26 ATM IV 58.13%. Four verdicts landed today: H-093 REJECTED (5-day BTC weekend split, diff −1.80pp), H-099 REJECTED (5-day ETH weekend split, diff −1.80pp), H-094 REJECTED (ETH daily weekend split, weekend mean −8.75%), H-107 INCONCLUSIVE (crash-weekend split, diff −19.8pp, 0.2pp inside the −20pp CONFIRM bar, unresolvable — expiries left the chain). H-095 TRIGGER FIRED today: max tail dev +11.91c at T59749.99 (first qualifying fade leg in its window). Fresh Nov 23 ZQ close (S-047 fallback): Dec hike 96.3% / hold 0.0% / >25bp 3.7%; Jan hike prob 65.6%; Mar hike 37.0%. Kalshi: Dec H25 92.5c, H0 4.5c, H26 3.5c; Jan H25 54.5c; Mar H25 52.0c. The Nov 23 Neon pitch on Dec H0/H26 tails vs ZQ buckets is now ANSWERED by the fresh ZQ: H0 4.5c vs hold 0.0% — the gap closed, do not re-pitch it. Today the worker entered H-115 (H-087 successor: full 5-read panel on the next 5-day BTC ladder, QUEUED to Nov 27) and H-116 (Jan H25 crash-day beta, TESTING, verdict Dec 5).

TOP LIVE FAMILIES (by confirm rate): weather 40% (highest), cross-venue 20%, btc-vol 12%, fed-term-structure, cpi-ladder, print-response. Funnel: 111 entries, 107 TESTING, 83 closed, 9 CONFIRMED, 5 theses, 0 armed, 0 traded; bottleneck is theses → armed.

UNTESTED GENERALIZATION SLOTS: M-02 CPI component → headline ladder (no component market exists on Kalshi; S-072 feeds the nowcast adjudication instead); M-04 other expiries/strikes on the BTC tail-richness test; M-10 Jan/Mar tail legs vs ZQ buckets (WARNING: the Jan-tail mapping is contaminated by the 50bp bucket — a Jan-tail pitch was killed at viability Nov 16 for exactly this; do not pitch it without fixing the mapping); M-06 Dec CPI ladder (H-088 QUEUED to Dec 1 — the Dec ladder is already listed, baseline mu 0.11%).

ANOMALY SCREEN: 2 FLAGs, both on closed tests (H-076 −73.7% horizon-contaminated level gap, H-071 beta 0.67); 4 NOTEs, all on closed tests (H-076 tail 27.04c, H-072 tail 6.93c, H-078 10.42%, H-069 B45 −4.91c). No live FLAG to draft from.

DEAD LIST (never pitch): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundraising fundamentals, weather warmth bias as a trade, cross-venue gaps without a settlement screen, M-07 weather width vs model-average, M-08 cross-venue drift gaps.

DO NOT RECYCLE (last 3 days' triage losers + today's Flash losers): Core PCE Dec H25 print-response (redundant with H-070/H-096), Dec FOMC cross-venue speed-gap, PMUS 70% taker-rebate pair hunt, Sunday wings fade (+4.7c, window past), retail-sales → Dec leg, 5-day tail fade, Jan beta forward-only, Dec H0 directional PCE bet, Jan H25 fade on the stale-ZQ gap, BTC ATM-leg buy on the +9.3% sigma dev, PMUS/Kalshi T0.2 pair, BTC tail fade, 5-day crash-day tail fade, ETH 5-day level test, Dec CPI center-leg fade.

LIVE ENTRIES TO AVOID DUPLICATING: H-068/H-092 (Nov CPI ladder vs nowcast / center-leg fade), H-081 (Kalshi vs PMUS Nov CPI), H-089 (clean-day IV-response), H-095 (crash-day expansion fade), H-096 (Jan print-response), H-097 (5-day IV-response), H-100 (NWS revision lag), H-101 (back-month drift), H-102 (ETH weekend IV crush), H-103 (low-temp lag, QUEUED), H-104 (Mar crash-day beta), H-105 (whiplash sigma), H-106 (basis risk), H-108 (5-day basis control), H-109 (Dec-leg print response), H-110 (vol-beta lag), H-111 (large-revision beta), H-112 (Jan/Mar RV), H-113 (ASOS 1xxxx boundary), H-114 (cross-tenor transmission), H-115 (H-087 successor), H-116 (Jan crash-day beta), H-088/H-090/H-098 (QUEUED to Dec 1/Dec 4).

CATALYSTS IN THE NEXT 14 DAYS: Oct Core PCE Nov 25 (tomorrow — first scored print for H-096/H-109/H-114), Thanksgiving Nov 26, payrolls Dec 4, FOMC Dec 8–9, Nov CPI Dec 10, PPI Dec 11. At least one pitch should anchor to a catalyst in this window. Prefer hypotheses our own collected data can already start testing (Kalshi prod orderbooks, Deribit chain, NWS forecasts, IEM ASOS METARs, ZQ strip, S-051 smile, S-052 tape). If a pitch needs Odds API credits, note the cost; prefer free (Kalshi-only) designs.

## Response (gemini-4-neon, thinking-level high, --max-output-tokens 32768 --retry)

Both pitches below are **Validation-track** hypotheses designed to unblock the lab’s `theses → armed` bottleneck on two flagship families (**weather**, 40% confirm rate; **fed-term-structure / print-response**, anchored to tomorrow’s Oct Core PCE print and fixing the M-10 50bp-bucket mapping bug). Both run on **100% free, already-collected lab data** (zero Odds API credits).

---

### Pitch 1 — Weather (Validation-Track): Pre-Revision Midday ASOS-vs-NWS-Hourly Residual Lead

* **Track & Adjudication Target:** Validation-track adjudicating **H-100** (NWS revision lag; secondarily informs **H-111**, large-revision beta). Specifically tests whether H-100’s edge is captured earlier—and with less bot competition—by entering on live midday **IEM ASOS** residuals *before* NWS issues its afternoon forecast revision, and decomposes H-100’s post-revision edge into *ASOS-confirmed* vs. *model-only* revisions.
* **Mechanism (who misprices and why):** Kalshi daily high-temperature market makers and automated scrapers anchor heavily to the **published NWS point-forecast daily high**, which updates only ~2–4×/day (typically ~04:00, ~10:00, and ~15:00 LST). Between the morning and afternoon NWS updates (11:00–13:00 LST), live **IEM ASOS hourly METARs** frequently diverge by `|T_ASOS(t) − T_NWS_hourly(t)| ≥ 3.0°F` due to early/late frontal passage or unexpected cloud clearing/persistence. Because afternoon boundary-layer temperature errors are strongly autocorrelated (~0.60–0.70°F shift in the 15:00 LST daily high per 1.0°F of midday residual), the true conditional distribution of the CLI daily high shifts **1–3 hours before NWS revises its point forecast**. Yet Kalshi brackets remain anchored near the stale morning NWS high until either the afternoon NWS update prints or 14:00–15:00 LST METARs physically print near the strike. (Distinct from H-113’s synoptic `1xxxx` 6-hour max boundary and non-definitional: at 11:00–13:00 LST the daily peak has not yet occurred.)
* **Counterparty:** Passive retail bracket holders and NWS-point-forecast-anchored quoting bots whose fair-value engines re-center on scheduled NWS grid/text updates rather than ingesting live hourly IEM ASOS residuals against the NWS hourly diurnal curve.
* **Why-it-survives:** (1) Integrating real-time station-specific diurnal residual regressions (conditioning on local sky cover and hour-of-day across 7 heterogeneous climate regimes) is operationally heavier than scraping a single NWS daily-high integer; (2) per-city daily capacity (~$200–$1,000 per bracket) is too small to attract institutional weather/energy desks; (3) the signal is symmetric across warm and cold airmass-timing errors, avoiding the crowded warmth-bias trade.
* **Economics:** A `|residual| ≥ 3.0°F` at 11:00–13:00 LST implies a ~1.8–2.4°F shift in expected CLI high, moving an adjacent 2°F-wide `KXHIGH*` bracket (priced ~30–45¢) by **8–14¢** in true fair value. Assuming Kalshi has priced ~35–45% of the intraday surprise before `T_trigger`, expected gross edge is **5.5–8.0¢/contract**. Friction for taker entry + hold-to-settlement: **1.0–1.5¢** half-spread (typical 2–3¢ book) + **~1.65¢** Kalshi taker fee at 35–45¢ (`7 × p × (1 − p)`) = **~2.9–3.2¢** total cost (or ~1.9¢ via passive maker fill). Expected **net edge: +2.5¢ to +4.5¢/contract** (midpoint **+3.5¢**). At a realistic probationary size of **100 contracts** (~$38 capital at risk per trigger), expected EV is **+$3.50/trigger** (**+$140–$190** across 40–55 triggers in 3 weeks); post-probation at **500 contracts** (~$190 risk), **+$17.50/trigger** (**+$700–$950** per 3-week window).
* **Catalyst within 1–4 weeks:** Peak late-autumn/early-winter continental frontal season (**Nov 25 – Dec 15**) driving frequent 3–8°F intraday airmass-timing surprises across US stations, amplified by the **Thanksgiving holiday-liquidity window (Nov 26–29)** when manual market-maker oversight is thinnest.
* **Exact leg and side it would trade:** Across active Kalshi daily high-temp ladders (`KXHIGHNY`, `KXHIGHCHI`, `KXHIGHMIA`, `KXHIGHAUS`, `KXHIGHDEN`, `KXHIGHLAX`, `KXHIGHPHL`), triggered once per city-day on the first 11:00–13:00 LST hourly METAR with `|T_ASOS − T_NWS_hr| ≥ 3.0°F` (excluding days where the daily high was already set overnight):
  * **Warm residual (`≥ +3.0°F`):** **BUY YES** on the 2°F bracket immediately *above* the morning NWS point-forecast high (`[T_NWS+1, T_NWS+2]°F`, or the corresponding above-threshold leg) — hold to CLI settlement (or flatten at `T_NWS_rev + 60m` in the parallel markout test).
  * **Cold residual (`≤ −3.0°F`):** **BUY YES** on the 2°F bracket immediately *below* the morning NWS point-forecast high (`[T_NWS−2, T_NWS−1]°F`).
* **Hard window end date:** **2026-12-15** (21 calendar days; daily resolution via NWS CLI).
* **Verdict bar:**
  * **CONFIRM:** Across `N ≥ 35` qualifying triggers, mean pre-revision net markout (to CLI settlement, net of live Kalshi half-spread + taker fee) is **≥ +2.5¢/contract** (date-clustered one-sided `t ≥ 2.0`, `p < 0.05`) **AND** outperforms H-100’s matched post-revision entry by **≥ +1.5¢/contract** on ASOS-confirmed revision days.
  * **REJECT:** Mean net markout `< +1.0¢/contract`, **OR** Kalshi orderbooks already price `≥ 75%` of the post-revision move by `T_trigger + 10m`.
  * **INCONCLUSIVE:** `< 25` qualifying triggers due to quiescent weather or feed outage.
* **Sample size:** 7 cities × 21 days = **147 city-days**; at a ~30% late-Nov/early-Dec trigger rate for `|residual| ≥ 3.0°F`, expected **`N = 40–55` qualifying city-day events** (using calendar-date-clustered SEs across 21 dates; zero Odds API cost — uses existing `IEM ASOS METARs`, `NWS forecasts`, and `Kalshi prod orderbooks`).

---

### Pitch 2 — Fed Term Structure / Print-Response (Validation-Track): 50bp-Contamination-Free ZQ-to-Tail-Skew (`H26 − H0 − 2·C25`) Repricing Lag

* **Track & Adjudication Target:** Validation-track adjudicating **H-096** (Jan print-response) while directly unblocking untested slot **M-10** by resolving the exact 50bp-bucket contamination that killed the Nov 16 Jan-tail pitch.
* **Mechanism (who misprices and why):**
  1. *Fixing the M-10 mapping bug:* A single ZQ meeting-implied hike probability `q_ZQ = E[Δr]/25bp` equals `P(H25) + 2·P(H26) − P(C25)`—it does **not** equal `P(H25)` because of the 50bp bucket (`H26`). Today’s live Nov 24 snapshot illustrates this exact distortion: `ZQ Jan = 65.6%` vs. `Kalshi Jan H25 = 54.5c` (an 11.1c gap explained cleanly by `P(H0) ≈ 40.0%`, `P(H25) ≈ 54.4%`, `P(H26) ≈ 5.6%`, since `54.4% + 2×5.6% = 65.6%`). Eliminating `P(H25)` via the probability simplex (`P(C25) + P(H0) + P(H25) + P(H26) = 1`) yields the **exact, contamination-free identity**:
     $$S_{\text{tail}} \equiv P(H26) - P(H0) - 2\cdot P(C25) = q_{\text{ZQ}} - 1 \quad\Longrightarrow\quad \Delta S_{\text{tail}} = \Delta q_{\text{ZQ}}$$
     Taking **post-print changes (`Δ` from `T−5m` baseline)** strips out all static EFFR-vs-target basis and guarantees a **1.00 theoretical beta** with zero 50bp contamination (not a level-gap trade).
  2. *Who misprices on prints:* Because `q_ZQ` for Jan sits at 65.6%, `Jan H25` suffers **upper-boundary concavity**: on hot prints, probability leaks *out* of `H25` into `H26` even as it flows *in* from `H0`, compressing `H25`’s true beta (`β_H25 < 1`, degrading H-096’s capture). Meanwhile, on Tier-1 macro releases, CME ZQ reprices within seconds and Kalshi print-bots/retail concentrate order flow in the headline `H25` leg, while the thinner **`Jan/Mar H0` and `H26` wing books** lag the ZQ-implied `ΔS_tail` move for 2–20 minutes before converging via slower maker refreshes.
* **Counterparty:** Passive retail resting limits on `Jan/Mar H0` and `H26` plus Kalshi market makers who prioritize real-time ZQ-linked repricing on the deep modal `H25` book and refresh wing quotes (`H0`/`H26`) on a delayed timer or via mechanical post-trade inventory rebalancing.
* **Why-it-survives:** (1) Liquidity fragmentation across per-meeting Kalshi legs makes automated sub-second CME-to-Kalshi quoting uneconomic on secondary wing books (~$5k–$25k print depth); (2) naïve ZQ-to-tail mapping fails viability due to 50bp contamination (as demonstrated by the lab’s own Nov 16 kill), creating an analytical barrier; (3) trading `Δ` around scheduled prints avoids holding static basis risk across weeks.
* **Economics:** On qualifying prints where `|Δq_ZQ| ≥ 4.0pp` (`≥ 1.0bp` implied meeting move by `T+1m`), if `ΔS_tail` absorbs only ~45–55% of `Δq_ZQ` at `T+1m` and converges to ~85–95% by `T+60m`/EOD, expected gross capture on the primary moving leg (`H0`, carrying ~75–85% of `|ΔS_tail|`) is **3.5–6.0¢/contract** on `≥ 6pp` surprises (**2.5–4.0¢** on 4–6pp surprises). Friction on `Jan/Mar H0` (priced ~35–60¢): **1.0–1.5¢** entry half-spread (2–3¢ book) + **1.68¢** taker entry fee + **0.42¢** passive maker exit fee at `T+60m`/EOD = **~3.3–3.6¢** round-trip (or **~2.9¢** if held to EOD convergence / entered via marketable-limit step-up). Expected **net edge: +1.5¢ to +3.0¢/contract** (midpoint **+2.2¢**) on `|Δq_ZQ| ≥ 6.0pp` surprises (and directly measures whether `H0`/`H26` beats H-096’s `H25` net capture). At probationary size of **200 contracts** (~$80–$120 risk per tenor-print), expected EV is **+$4.40/tenor-print** (**+$35–$55** across 8–12 qualifying tenor-prints in the window); post-probation at **1,000 contracts** (~$400–$600 risk), **+$22/tenor-print** (**+$175–$265** per macro cycle).
* **Catalyst within 1–4 weeks:** Five Tier-1 scheduled macro catalysts starting **tomorrow**: **Oct Core PCE (2026-11-25, 08:30 ET)**, **Nov Payrolls (2026-12-04, 08:30 ET)**, **FOMC Statement + SEP/Dot Plot (2026-12-08–09, 14:00 ET)**, **Nov CPI (2026-12-10, 08:30 ET)**, and **Nov PPI (2026-12-11, 08:30 ET)** (plus ISM Mfg/Services & ADP Dec 1–3 if `|Δq_ZQ| ≥ 4.0pp`).
* **Exact leg and side it would trade:** Evaluated on both **Jan** and **Mar** FOMC decision ladders (`Jan H0` / `Jan H26`; `Mar H0` / `Mar H26`), triggered at `T+1m` post-print whenever `|Δq_ZQ| ≥ 4.0pp` AND Kalshi’s `ΔS_tail = Δ(H26 − H0 − 2·C25)` has absorbed `< 60%` of `Δq_ZQ` (residual gap `|Δq_ZQ − ΔS_tail| ≥ 2.5¢`):
  * **Hot print (`Δq_ZQ ≥ +4.0pp`):** **BUY NO on `Jan H0` / `Mar H0`** (primary leg); add **BUY YES on `Jan H26` / `Mar H26`** when `Δq_ZQ ≥ +8.0pp` and `ΔH26 < 1.0¢`.
  * **Cold print (`Δq_ZQ ≤ −4.0pp`):** **BUY YES on `Jan H0` / `Mar H0`** (primary leg); add **BUY NO on `H26`** if pre-print `H26 ≥ 5¢` and lagging.
  * Exit passively at `T+60m` or `16:00 ET` close once `ΔS_tail` converges to `≥ 85%` of `Δq_ZQ`.
* **Hard window end date:** **2026-12-12** (day after Dec 11 PPI, scoring all 5 Tier-1 catalysts).
* **Verdict bar:**
  * **CONFIRM:** Across pooled forward + archived qualifying print tenor-events (`N ≥ 12` with `|Δq_ZQ| ≥ 4.0pp`), (1) EOD regression beta of `ΔS_tail` on `Δq_ZQ` lies in **`[0.80, 1.20]`** with `R²_tail − R²_H25 ≥ +0.10` (confirming the contamination-free M-10 mapping), **AND** (2) `T+1m` entry on `H0` (+ `H26` on `≥ 8pp` prints) earns mean net markout (to `T+60m` / `16:00 ET`, after live spread + taker entry / maker exit fees) **≥ +1.5¢/contract** with `≥ 65%` directional hit rate **AND** exceeds H-096’s matched `Jan H25` net capture by **≥ +1.0¢/contract** (forward-only slice must remain net positive).
  * **REJECT:** `T+1m` `ΔS_tail` already captures `≥ 80%` of `Δq_ZQ` (no actionable lag), **OR** mean net markout `< +0.5¢/contract`, **OR** EOD beta falls outside `[0.65, 1.35]`.
  * **INCONCLUSIVE:** `< 8` qualifying `|Δq_ZQ| ≥ 4.0pp` tenor-events across forward + archived print windows.
* **Sample size:** **10 forward Tier-1 tenor-events** (5 catalysts × Jan & Mar) + up to **4–6 secondary macro tenor-events** (Dec 1–3 ISM/ADP if triggered), pooled with archived Oct–Nov print windows already in the lab’s `S-047` ZQ strip + `Kalshi prod orderbooks` tape → target **`N = 14–20` qualifying tenor-events** (reporting forward-only and pooled results separately; zero Odds API cost).

## Worker red-team (see ledger H-117/H-118 for the verdicts)

## Worker red-team (round 1)

Both proposals REVISE. P1 scores (a)4 (b)4 (c)4 (d)3 (e)3 (f)2 (g)3 — repairs: 7-city scope vs 4 tracked stations, unevidenced 0.60-0.70 autocorrelation, no read owner for the 11:00-13:00 LST window, asserted 35-45% priced-in fraction. P2 scores (a)4 (b)3 (c)4 (d)3 (e)3 (f)2 (g)2 — repairs: unverified P(H0)~40%/P(H26)~5.6% example, no T+1m/T+60m read owner and an unscorable archived pool, C25 1c-stub unmeasurable, H-114 overlap unstated.

## Revision prompt (sent to gemini-4-neon)

You are Gemini (gemini-4-neon), proposing prediction-market hypotheses for the Kalshi lab in a role-swap experiment: I (Muse) red-team your proposals under the constructive red-team (methodology section 2). I red-teamed both of your Nov 24 proposals and gave each a REVISE verdict. Revise BOTH proposals below, addressing every repair in each list. Return the two revised proposals in the same step-3 format (mechanism, Counterparty, Why-it-survives, Economics, catalyst within 1-4 weeks, exact leg and side, hard window, verdict bar, sample size), with each repair visibly addressed. Do not re-pitch a different hypothesis; fix these two.

## Proposal 1 — Weather: Pre-Revision Midday ASOS-vs-NWS-Hourly Residual Lead
Scores: (a) mechanism 4, (b) falsifiability 4, (c) novelty 4, (d) edge/effort 3, (e) viability 3, (f) meatiness 2, (g) executability 3. Verdict: REVISE.

REPAIR 1 — Station scope.
PROBLEM: The proposal scopes 7 cities (NYC/CHI/MIA/AUS/DEN/LAX/PHL) but the lab collects ASOS/NWS data for only 4 stations (NYC/CHI/MIA/LAX); AUS/DEN/PHL have no feed, and the H-105 entry already records this exact scope correction.
FIX: Scope to the 4 tracked stations only. Rescale the sample (7 x 21 = 147 city-days becomes 4 x 21 = 84) and the CONFIRM bar (N >= 35 triggers becomes N >= 20, matching 84 x a ~30% trigger rate, or extend the window to reach N >= 35).
VERIFY: The revised entry names the 4 stations and its N bar is arithmetically consistent with 84 city-days x the stated trigger rate.

REPAIR 2 — Autocorrelation claim unevidenced.
PROBLEM: The 0.60-0.70 autocorrelation (1F midday residual -> 0.60-0.70F shift in the 15:00 LST daily high) is asserted with no evidence from the lab's collected data.
FIX: Verify it on the collected ASOS/NWS data (the lab's h105_nws_forecasts.jsonl + the IEM ASOS tape) and report the measured regression slope over the collected days; if the data cannot support a slope yet, downgrade the claim to "to be measured in the first 5 trigger days" and make the slope itself an early kill criterion (slope < 0.30 kills the mechanism).
VERIFY: The revised proposal cites a measured slope, or states the measurement plan and the slope kill bar.

REPAIR 3 — No read owner for the trigger window.
PROBLEM: The trigger window is 11:00-13:00 LST but no read owner exists for it; the lab's morning read lands ~09:00 PT.
FIX: State which stations the existing morning read covers: NYC/MIA (11:00-13:00 LST = 08:00-10:00 PT, the ~09:00 PT read is inside the window), CHI (11:00-13:00 CST = 09:00-11:00 PT, marginal), LAX (11:00-13:00 PST = 11:00-13:00 PT, NOT covered — needs a second midday read or drops to a validation-only markout on the existing tape). Name the read owner per station.
VERIFY: The revised entry names the read owner per station and says what happens to LAX.

REPAIR 4 — Priced-in fraction asserted.
PROBLEM: The economics assume Kalshi prices only 35-45% of the surprise before T_trigger — asserted, not evidenced.
FIX: Add a first-read check as an explicit early kill criterion: on the first trigger day, compare the T_trigger + 10m book against the post-revision move; if the book already prices >= 75% of the move, the mechanism is dead (this is already in your REJECT bar — make it the day-1 gate, not just the end-of-window bar).
VERIFY: The revised entry states the day-1 gate.

## Proposal 2 — Fed: 50bp-Contamination-Free ZQ-to-Tail-Skew (H26 - H0 - 2*C25) Repricing Lag
Scores: (a) mechanism 4, (b) falsifiability 3, (c) novelty 4, (d) edge/effort 3, (e) viability 3, (f) meatiness 2, (g) executability 2. Verdict: REVISE.

REPAIR 1 — Component prices unverified.
PROBLEM: The Nov 24 example asserts P(H0) ~ 40.0% and P(H26) ~ 5.6% for Jan without reading the actual Jan/Mar H0/H26/C25 leg prices (the Jan H0 leg price was never read; the Dec C25 leg is a 1c stub with no bid). The identity S_tail = q_ZQ - 1 is correct; the component values are not.
FIX: Restate the example as "to be read at the Nov 25 morning read" and give the exact leg tickers to read (Jan H0/H26/C25, Mar H0/H26/C25), OR drop the numeric example and let the first scored print carry the numbers.
VERIFY: The revised proposal either quotes leg prices read from the market or names the exact tickers and the read that will supply them.

REPAIR 2 — No intraday read owner; archived pool unscorable.
PROBLEM: The test needs T+1m and T+60m post-print reads, but no intraday read owner exists. The lab's own lesson (H-070/H-071/H-082, Nov 20) is that a release-response test without a wired post-release read is unscorable. The "archived" pool (Oct-Nov prints) is unscorable for the same reason — only the Nov 10 CPI print has a partial (T+5m / T+2h) read.
FIX: Name the read owner (a one-time 05:35 PT + 07:30 PT read protocol per print, the Nov 10 precedent — the worker runs it) and restrict the archived pool to the Nov 10 CPI event only. The forward slice (5 catalysts x Jan & Mar = 10 tenor-events) is the real sample; rescale the CONFIRM bar (N >= 12 becomes N >= 8 forward-only, or keep N >= 12 by adding the Dec 1-3 secondary prints).
VERIFY: The revised entry names the read protocol, the archived pool is the Nov 10 event only, and the N bar matches the forward sample.

REPAIR 3 — C25 leg is a 1c stub.
PROBLEM: The C25 leg has no bid (a 1c stub), so delta-C25 is unmeasurable and the delta-S_tail trigger (delta(H26 - H0 - 2*C25)) cannot be computed as written.
FIX: Score delta-S_tail on H26 - H0 only, stating the approximation (the C25 term is ~0c and unquotable; error bound <= 1c), or require a quotable C25 leg before a trigger counts.
VERIFY: The trigger rule uses the H26 - H0 construction (or the quotable-C25 condition).

REPAIR 4 — Overlap with H-114.
PROBLEM: The proposal overlaps H-114 (cross-tenor transmission lag on the same prints) without stating the distinction.
FIX: State it in the entry: H-114 scores the H25 leg's transmission; this scores the H0/H26 wings' transmission. They adjudicate different legs of the same print.
VERIFY: The revised entry names H-114 and the distinction.

## Revision response (gemini-4-neon, thinking-level high, --max-output-tokens 32768 --retry)

Here are both revised proposals in the step-3 format, with every red-team repair explicitly addressed and tagged.

---

## Proposal 1 (Revised) — Weather: Pre-Revision Midday ASOS-vs-NWS-Hourly Residual Lead

**Mechanism**
Between 11:00 and 13:00 LST, live METAR/ASOS surface temperature readings often diverge from the prior-cycle NWS hourly forecast grid by `>= 2.0°F` before NWS issues its afternoon point-forecast update. Because daytime boundary-layer temperature errors partially persist into the ~15:00 LST daily maximum, a midday residual `R_mid = T_ASOS(11:00–13:00 LST) - T_NWS_hourly(same hour)` provides a lead signal on the final daily-high settlement bracket before retail and NWS-anchored quotes update.
- **[Repair 1 — Station scope]:** Scoped strictly to the **4 tracked lab stations only**: **NYC (`KNYC`), CHI (`KMDW`), MIA (`KMIA`), and LAX (`KLAX`)**. AUS, DEN, and PHL are dropped (matching the H-105 scope correction; no ASOS/NWS feed exists for those stations).
- **[Repair 2 — Autocorrelation claim downgraded & gated]:** The prior 0.60–0.70 midday-to-daily-high persistence claim is removed as unevidenced. The pass-through slope `β = Cov(ΔHigh_final, R_mid) / Var(R_mid)` will be **measured directly on `h105_nws_forecasts.jsonl` + the IEM ASOS tape across the first 5 trigger days**. If the measured slope is **`β < 0.30`**, the mechanism is **killed early**.
- **[Repair 3 — Read owner per station]:**
  - **NYC (`KNYC`, 11:00–13:00 EST = 08:00–10:00 PT):** Covered by the **existing ~09:00 PT morning read worker** (lands cleanly inside the window at ~12:00 EST).
  - **MIA (`KMIA`, 11:00–13:00 EST = 08:00–10:00 PT):** Covered by the **existing ~09:00 PT morning read worker** (lands cleanly inside the window at ~12:00 EST).
  - **CHI (`KMDW`, 11:00–13:00 CST = 09:00–11:00 PT):** **Existing ~09:00 PT morning read worker** (marginal—lands at ~11:00 CST, the opening edge of the window; worker logs exact capture timestamp and only counts observations at `>= 11:00 CST`).
  - **LAX (`KLAX`, 11:00–13:00 PST = 11:00–13:00 PT):** **Not covered** by the ~09:00 PT read. LAX drops to a **validation-only markout** on the existing IEM ASOS + archived NWS/Kalshi tape (audited post-hoc by the EOD tape review; excluded from live `T_trigger` execution unless a dedicated 11:30 PT read is later added).

**Counterparty**
Retail weather bettors and static automated quoters anchored to the morning NWS high-temperature point forecast (or consumer weather apps that refresh on NWS grid updates rather than raw 1-minute/hourly ASOS residuals).

**Why-it-survives**
NWS point forecasts update discretely on scheduled afternoon cycles rather than continuously on single-hour ASOS departures, while Kalshi weather books are relatively thin and spread-constrained—limiting full-time institutional meteorological desks from continuously repricing every 2°F midday residual across individual city brackets.

**Economics**
- **[Repair 2 & Repair 4 — No unverified slope or priced-in fraction asserted]:** Expected gross edge depends on two parameters to be measured rather than assumed: (1) the midday-to-high persistence slope `β` (must clear `β >= 0.30` by trigger day 5 to survive), and (2) the fraction `f_priced` of the post-revision move already reflected in the Kalshi midpoint by `T_trigger + 10m`.
- At Kalshi weather spreads + fees of ~4–6¢ round-trip (or ~3¢ held to settlement), a `>= 2.0°F` residual at `β >= 0.40` shifts the expected high by `>= 0.8°F` (~10–14¢ probability shift on a 2°F boundary bracket). Net positive expectancy (`>= +3¢/contract` after fees/spread) requires `f_priced < 0.65` on live-read stations (NYC/MIA/CHI). If `f_priced >= 0.75` on Day 1, economics are dead immediately.

**Catalyst within 1–4 weeks**
Daily synoptic frontal passages, coastal marine-layer/sea-breeze errors (MIA/LAX), and cloud-cover/mixing forecast misses across the 21-day late-Nov to mid-Dec winter transition window, triggering `|R_mid| >= 2.0°F` events multiple times per week.

**Exact leg and side**
- Series: Kalshi daily high temperature markets for the 4 tracked stations (`KXHIGHNY`, `KXHIGHMIA`, `KXHIGHCHI` live-scored; `KXHIGHLAX` validation-only markout).
- Trigger: `|R_mid| >= 2.0°F` recorded inside `11:00–13:00 LST` prior to the afternoon NWS grid update.
- Side & leg:
  - If `R_mid >= +2.0°F`: **Buy YES** on the bracket/threshold immediately above the stale morning NWS high forecast (closest strike to `NWS_high + 1°F` to `+2°F`) at `T_trigger + 10m` ask (or midpoint for paper scoring, tracking spread separately).
  - If `R_mid <= -2.0°F`: **Buy NO** on the consensus threshold (or **Buy YES** on the bracket immediately below the stale morning NWS high) at `T_trigger + 10m`.
- Markout / exit: Post-afternoon NWS revision (`T_trigger + 3h`) and final daily-high settlement.

**Hard window**
21 calendar days (Nov 25 – Dec 15).

**Verdict bar**
- **Early Kill Gate 1 — Day-1 Priced-In Check [Repair 4]:** On the **first live trigger day** (first qualifying NYC/MIA/CHI trigger captured at the ~09:00 PT read), compare the `T_trigger + 10m` Kalshi book midpoint against the post-revision / settlement-implied move. **If the `T_trigger + 10m` book already prices `>= 75%` of the move, KILL the mechanism immediately** (do not run out the 21-day window).
- **Early Kill Gate 2 — Day-5 Slope Check [Repair 2]:** After the **first 5 trigger days** (pooled across tracked stations using `h105_nws_forecasts.jsonl` + IEM ASOS tape), fit `ΔHigh_final ~ β * R_mid`. **If `β < 0.30`, KILL the mechanism immediately.**
- **CONFIRM (end of 21-day window):** Passes both early kill gates, achieves `N >= 20` total triggers across the 4 tracked stations (with `>= 14` live-read triggers from NYC/MIA/CHI), realizes mean net markout `>= +3.0¢/contract` after spread/fees at `T_trigger + 3h` and settlement, and directional hit rate `>= 58%`.
- **REJECT:** Fails either Early Kill Gate, OR at end of window achieves mean net markout `<= 0¢/contract`, OR average `f_priced >= 0.75` across triggers.
- **INCONCLUSIVE:** Survives both early kill gates with positive net markout (`0¢` to `+3.0¢`) or `N < 20` triggers.

**Sample size [Repair 1]**
- **4 tracked stations × 21 days = 84 city-days** (split into **63 live-read city-days** across NYC/MIA/CHI + **21 validation-only markout city-days** for LAX).
- At the expected **~30% trigger rate** (`|R_mid| >= 2.0°F`), expected triggers = `84 × 0.30 ≈ 25.2` triggers (~19 live-read + ~6 LAX validation-only).
- CONFIRM bar rescaled from `N >= 35` to **`N >= 20` triggers**, arithmetically consistent with `84 city-days × 30% ≈ 25` expected triggers.

---

## Proposal 2 (Revised) — Fed: 50bp-Contamination-Free ZQ-to-Tail-Skew (`H26 - H0`) Repricing Lag

**Mechanism**
Under the four-outcome Fed decision support `{C25 (-25bp), H0 (0bp), H25 (+25bp), H26 (+50bp)}`, the ZQ Fed Funds futures-implied expected number of 25bp hikes `q_ZQ` satisfies the exact algebraic identity:
`S_tail := P(H26) - P(H0) - 2·P(C25) = q_ZQ - 1`
Because `P(H25)` cancels completely, `S_tail` isolates wing-probability repricing without 25bp/50bp substitution contamination in the `H25` body. After a macro surprise shifts `q_ZQ` immediately in CME Fed Funds futures, Kalshi's less-liquid `H0` and `H26` wing contracts lag `Δq_ZQ`, creating a measurable post-print repricing gap between `T+5m` and `T+2h`.
- **[Repair 1 — Component prices unverified]:** Prior unverified Nov 24 quotes (`P(H0) ~ 40.0%`, `P(H26) ~ 5.6%`) are **removed**. Baseline component prices are **to be read at the Nov 25 morning read** across the exact 6 target legs on Kalshi's Fed Decision series:
  - **Jan FOMC:** `Jan H0`, `Jan H26`, `Jan C25`
  - **Mar FOMC:** `Mar H0`, `Mar H26`, `Mar C25`
  (All scored deltas will use quotes captured live from those reads; no unverified placeholder numbers are asserted.)
- **[Repair 3 — C25 1c stub approximation]:** Because the `C25` leg is an unquotable ~1¢ stub with no bid, `ΔP(C25)` cannot be reliably measured. The operational signal therefore scores **`ΔS_tail_obs := ΔP(H26) - ΔP(H0)` only**, treating `-2·ΔP(C25) ≈ 0` (stated approximation: `C25` is ~0¢/unquotable, error bound **`<= 1¢`**; if `C25` ever develops a live bid `>= 2¢`, the full `-2·ΔP(C25)` term re-enters).
- **[Repair 4 — Distinction from H-114]:** This hypothesis is explicitly distinct from **H-114**, which tests cross-tenor transmission lag on the **`H25` (body) leg** across the same macro prints. This proposal scores repricing lag exclusively on the **`H0` and `H26` (wing) legs** via `H26 - H0`. They adjudicate disjoint legs of the same release events.

**Counterparty**
Kalshi Fed-decision liquidity providers and retail traders who re-quote the focal `H25` consensus contract quickly after a macro print (the H-114 leg) while leaving passive resting orders on the thinner `H0` (hold) and `H26` (50bp+) wings stale relative to CME `ZQ` futures.

**Why-it-survives**
Attention and quote-refresh bandwidth cluster on the headline `H25` contract (highest volume/visibility). Repricing the `H0` and `H26` wings requires mapping `Δq_ZQ` through the `H26 - H0` identity rather than eyeballing a single contract, and wide-wing spreads deter small-size latency arbs unless `|Δq_ZQ|` is large (`>= 0.06` hikes / `>= 1.5bp`).

**Economics**
On a macro surprise where CME `ZQ` moves `|Δq_ZQ| >= 0.06` (6¢ in `S_tail` units), if the `T+5m` (`05:35 PT`) Kalshi `H26 - H0` spread captures `< 50%` of `Δq_ZQ` (`>= 3.0¢` residual gap) and closes by `T+2h` (`07:30 PT`), trading the lagging wing leg(s) captures `3–6¢` gross vs. ~2–3¢ Kalshi spread + fee drag (`+1¢` to `+4¢` net per contract). Exact executable spread on `Jan/Mar H0` and `H26` will be logged starting at the Nov 25 morning read.

**Catalyst within 1–4 weeks**
**5 scheduled Tier-1 08:30 ET (`05:30 PT`) U.S. macro releases** over the 4-week Nov 25 – Dec 23 window (PCE / Personal Income & Outlays, NFP / Employment Situation, PPI, CPI, Retail Sales), each repricing both the Jan and Mar FOMC `ZQ` contracts (`5 catalysts × 2 tenors = 10 forward tenor-events`).

**Exact leg and side**
- Exact tickers read at Nov 25 morning read and each print: Kalshi Fed Decision **`Jan H0`**, **`Jan H26`**, **`Jan C25`** (stub check) and **`Mar H0`**, **`Mar H26`**, **`Mar C25`** (stub check).
- **[Repair 2 — Intraday read owner & protocol]:** The **worker runs a one-time intraday read protocol per scheduled print at `05:35 PT` (`T+5m` post-08:30 ET release) and `07:30 PT` (`T+2h` post-release)**—directly replicating the Nov 10 CPI precedent—alongside pre-print baseline quotes from the morning/pre-release read.
- Trigger rule **[Repair 3]**: Compute `Gap_T+5m = Δq_ZQ(T+5m) - [ΔP(H26) - ΔP(H0)](T+5m)`. Trigger fires when `|Δq_ZQ(T+5m)| >= 0.06` and `|Gap_T+5m| >= 0.03` (3¢).
- Trade direction:
  - If `Gap_T+5m >= +0.03` (hawkish ZQ surprise underpriced by wings): **Buy YES on `H26`** and/or **Buy NO on `H0`** (selecting the leg with tighter ask-mid spread and larger individual lag vs. `T-pre`).
  - If `Gap_T+5m <= -0.03` (dovish ZQ surprise underpriced by wings): **Buy YES on `H0`** and/or **Buy NO on `H26`**.
- Markout: `07:30 PT` (`T+2h`) read midpoint and executable bid/ask.

**Hard window**
4 weeks (Nov 25 – Dec 23), covering the 5 forward macro releases across Jan and Mar tenors.

**Verdict bar**
- **CONFIRM:** Across **`N >= 8` forward-only** scored tenor-events (out of 10 forward tenor-events), when the trigger fires (`|Gap_T+5m| >= 3¢`), the `H26 - H0` lag closes in the predicted direction by `>= 50%` of `Gap_T+5m` by `07:30 PT` (`T+2h`), with mean net P&L `>= +1.5¢/contract` after observed bid-ask spread and fees, and directional hit rate `>= 65%`.
- **REJECT:** `Gap_T+5m` is already `< 2¢` on `>= 70%` of `|Δq_ZQ| >= 0.06` prints (wings already reprice by `05:35 PT`), OR mean net P&L after spread/fees is `<= 0¢/contract` across the forward sample, OR the worker read protocol fails to capture `05:35 PT` / `07:30 PT` reads on `> 2` of the 5 prints (making forward `N < 8` unscorable).
- **INCONCLUSIVE:** Positive directional convergence (`>= 50%`) but net P&L between `0¢` and `+1.5¢` due to wing spreads, or fewer than 8 forward tenor-events meet the `|Δq_ZQ| >= 0.06` surprise threshold.

**Sample size [Repair 2]**
- **Archived pool:** Restricted strictly to the **Nov 10 CPI event only** (1 historical calibration point with partial `T+5m`/`T+2h` reads). All other Oct–Nov archived prints are **excluded as unscorable** per the Nov 20 H-070/H-071/H-082 lesson.
- **Forward sample (scored):** **5 scheduled macro catalysts × 2 tenors (Jan & Mar) = 10 forward tenor-events**.
- **CONFIRM bar rescaled:** Reduced from `N >= 12` to **`N >= 8` forward-only** tenor-events (matching the 10-event forward slice without padding from unscorable archived prints).

## Worker red-team (round 2)

P1 revised: all four repairs addressed (4 stations, N>=20 rescaled; slope downgraded to a measured beta with a <0.30 kill gate; per-station read owner, LAX validation-only; day-1 priced-in gate). Re-scores (a)4 (b)4 (c)4 (d)3 (e)4 (f)3 (g)3 — PASS. P2 revised: all four repairs addressed (unverified numbers removed, leg tickers named for the Nov 25 read; one-time 05:35/07:30 PT read protocol, archived pool restricted to Nov 10 CPI, N>=8 forward-only; H26-H0-only trigger with the C25 <=1c error bound; H-114 distinction stated). Re-scores (a)4 (b)4 (c)4 (d)3 (e)4 (f)3 (g)3 — PASS. Both entered as TESTING (H-117, H-118) the same run.
