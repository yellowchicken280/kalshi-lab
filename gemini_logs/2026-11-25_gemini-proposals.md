# Role-swap proposals — 2026-11-25 hypothesis job

Model: gemini-4-neon, thinking-level high, --max-output-tokens 32768 --retry. Call exit 0, ~331s (backgrounded, delivered on completion).

## Prompt

# Role-swap proposals — 2026-11-25 hypothesis job (Gemini proposes, Muse red-teams)

Propose TWO new prediction-market hypotheses for the Kalshi lab, in the step-3 format (mechanism, Counterparty, Why-it-survives, Economics with the expected dollar value at a realistic position size, catalyst within 1–4 weeks, exact leg and side, hard window end date, verdict bar, sample size; trade-track pitches must also name the pre-arm bar and the trade shape: leg ticker, side, live ask/bid, spread, fee, size at the probationary cap, net edge in cents, execution route).

Context for this run (Wed 2026-11-25):
- Top LIVE families by confirm rate: weather 40%, cross-venue 20%, btc-vol 7%, fed-term-structure 0%, cpi-ladder 0%, print-response 0%. Favor weather, cross-venue, btc-vol.
- Untested mechanism slots: M-05 Dec→Jan on payrolls Dec 4 (H-114 covers prints generally); M-09 clean IV-rise days (H-110 is testing it on BTC); M-10 Jan/Mar tail legs vs ZQ buckets (pitched today, triaged 4th — do NOT recycle); M-02 CPI component → headline ladder (no component market exists on Kalshi — dead at drafting); M-01 FOMC minutes window (passed Nov 18).
- Anomaly screen: BOTH FLAGs are STALE and dead — c_btc_5day −73.7% (src Nov 13) was KILLED today by a fresh read (live 5-day ladder KXBTCD-26NOV2717 tracks at +0.3% sigma dev, max tail dev +3.87c); d_fed_beta 0.67 (src Nov 16) is stale, superseded by live panels (Jan beta 3.0 on today's PCE print). All NOTEs are also 9–14 days old. Do NOT pitch on any screen row without a fresh read.
- Dead list (do not revive without new evidence the regime changed): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias, cross-venue gaps without a settlement screen, weather ladder width vs model-average, cross-venue drift gaps.
- Last 3 days' triage losers — DO NOT RECYCLE: Nov 24 — ETH 5-day level test, 5-day crash-day tail fade, Dec CPI center-leg fade; Nov 23 — Dec H0/H26 tails vs ZQ buckets, BTC Thanksgiving thin-book widening; Nov 22 — Sunday wings fade, Mar H25 crash-day persistence follow, H-089 sentiment-gated clean-day ratio. Today's losers (just triaged out): NFL Thanksgiving in-game injury → Kalshi moneyline lag, Jan/Mar H26 tail legs vs ZQ buckets, ETH daily clean-day IV-response.
- Today's Flash winners (already entered, do NOT duplicate): H-119 modal-bracket fade on H-117 cold-trigger days; H-120 clean-weekend daily BTC compression successor.
- Today's fresh data: Core PCE +0.3% m/m (in line), core y/y 3.3% (+0.1pp hot); post-print Dec H25 91.5c (−1.0c), Jan H25 51.5c (−3.0c — Jan OVER-moved vs Dec); ZQ Nov 24 close Dec hike 97.6%, Jan 65.8% in 4.25–4.50%, Mar hike 41.4%; H-106 CONFIRMED today (Deribit 08:00 UTC expiry vs Kalshi 17:00 ET close basis dominates the measurement — mean gap 42.5pp; T-017 stays DRAFT); H-068 REJECTED today (Nov CPI ladder opening mu did NOT anchor on the Oct frozen mu); H-095 crash-day fade lost −50.6c on crash day 1; BTC index $58,334, Deribit ATM IV 63.07%; live 5-day ladder tracks Deribit (+0.3%); ETH daily sigma dev +21.4% (noisy, 4.48h to close).
- Live tests already covering nearby ground (do not duplicate): H-089 clean-day BTC IV-response, H-092 Nov CPI center-leg fade, H-096 Jan print-response, H-101 back-month drift, H-110 BTC vol-beta lag on clean IV-rise days, H-112 Jan vs Mar relative value, H-114 Dec→Jan/Mar transmission lag, H-117 ASOS residual lead, H-118 ZQ tail-skew, H-105 NWS whiplash, H-100 NWS revision lag, H-111 large-revision beta, H-113 ASOS boundary lag.
- Catalysts in the next 14 days: Thanksgiving Nov 26 (markets closed; NFL slate Nov 26–30), Dec CPI ladder opens Dec 1 (H-088 QUEUED), payrolls Dec 4, FOMC Dec 8–9, Nov CPI Dec 10 (day 15, just outside).
- Rules: taker fee = ceil(0.07*C*P*(1-P)) per contract; probationary cap = max loss max(2.5% of venue book, $2.50); trade-track requires net edge >0c at execution (+EV after fees). Assume the market is efficient and any apparent dislocation is most likely the proposer's model error — argue that side first in each pitch's mechanism. Prefer hypotheses our own collected data can already start testing; prefer free (Kalshi-only) designs; if a pitch needs Odds API credits, note the cost.

Return exactly two pitches, numbered, each self-contained in the format above.

## Response

Here are two new **Research-track** hypotheses for the Kalshi lab, targeting our top two live families by confirm rate (**weather 40%**, **cross-venue 20%**), with **$0 external data / Odds API credit cost**. Both are pitched as Research-track (validation/measurement first) rather than Trade-track because live L1 executable asks/spreads on specific upcoming contracts are not supplied in today's snapshot; each includes a strict graduation gate for trade-track pre-arming.

---

### 1. Nocturnal-High Cold-Front Framing Mismatch on T+0 Weather Ladders (`weather` — Research-track)

* **Mechanism:**
  * **Efficient-market / model-error null (argue first):** The baseline expectation is that Kalshi's automated weather market makers already ingest continuous 5-minute ASOS observations from 00:00 Local Standard Time (LST) and reprice the T+0 daily high ladder instantaneously. Any apparent morning discount on the bracket containing an overnight temperature peak is most likely **our model error**, specifically: (1) misreading the NWS 06Z `1sTTT` 6-hour max group (which spans 00Z–06Z, i.e., 19:00–23:59 LST of the *prior* CLI day in EST/CST, contaminating today's max with yesterday evening's warm air), (2) underestimating post-frontal midday insolation that rebounds afternoon highs above the pre-dawn peak, (3) an un-QC'd 5-minute ASOS sensor spike that NWS CLI later adjusts down by 1°F, or (4) rounding-edge noise near a bracket's `.5°F` boundary.
  * **Testable dislocation:** On late-autumn/winter **nocturnal-high cold-front passages**, the official 00:00–23:59 LST NWS Daily Climate Report (CLI) maximum temperature is already realized between 00:00 and 06:59 LST, after which cold-air advection drives temperatures steadily lower through the afternoon. However, consumer weather apps and NWS daytime text headlines (*"Today: High near 41, temperatures falling to 34 by 4 PM"*) anchor retail traders and naive NWS-headline bots on the lower *daytime* temperature rather than the full 00:00–23:59 LST CLI window—while hourly-METAR scrapers (`:51`/`:53` obs) also miss rapid 00:00–00:50 LST midnight cooling cliffs. Filtering strictly on **free 5-minute ASOS observations inside `[00:00, 06:59]` LST** (avoiding `06Z 1sTTT` prior-day bleed), requiring `T_00_07_5min_max >= T_NWS_daytime_fcst + 3°F` AND `T_0700_LST <= T_00_07_5min_max - 3°F` (confirmed falling-temp advection), and **excluding boundary readings** (requiring `T_00_07_5min_max` to sit `≥ 0.4°F` away from the `.5°F` integer rounding cutoffs, i.e., cleanly inside `[low_int - 0.1°F, high_int + 0.1°F]` to stay strictly orthogonal to H-113 ASOS boundary lag), we test whether Kalshi underprices **YES on the bracket containing `round(T_00_07_5min_max)`** at the 08:30–09:30 ET morning window whenever it trades in the mid-priced `[20c, 75c]` band (avoiding longshot/near-100c NO legs).
  * **Differentiation from live tests:** Distinct from H-100/H-105/H-111 (intraday NWS forecast revisions), H-117/H-119 (daytime afternoon ASOS-vs-NWS residual heating/cooling), and H-113 (bracket integer-boundary rounding lag).
* **Counterparty:** Retail weather traders and simplified NWS-forecast-scraping bots pricing the T+0 morning ladder off the displayed NWS daytime high ("Today's High") rather than integrating realized 00:00–06:59 LST 5-minute ASOS peaks as a hard distribution floor/anchor.
* **Why-it-survives:** Nocturnal-high cold fronts are episodic (only ~8–12% of days per city, concentrated in Nov–Mar), so generic forecast-centric bots often do not maintain separate calendar-day midnight-floor logic or 5-minute ASOS ingestion (which requires pulling non-standard 5-min feeds rather than hourly METARs or NWS point-forecast JSONs). Meanwhile, small per-bracket retail capacity ($100–$500 top-of-book depth) limits institutional engineering spend on niche CLI clock-window edge cases.
* **Economics:**
  * **Data cost:** **$0** (uses our already-collected Kalshi weather snapshots + free public Iowa Environmental Mesonet 5-minute ASOS & NWS CLI archives; immediately testable on Nov 2026 history plus prospective days).
  * **Fee & execution math:** At an illustrative mid `P = 0.50`, 2.0c half-spread -> taker ask `52c`. Kalshi taker fee `ceil(0.07 * C * P * (1 - P))` is `1.75c/contract` at scale (conservatively budgeted at `2.0c/contract`) -> all-in cost `54c`. If qualifying nocturnal-high brackets settle YES at `62%` vs `50c` mid (`+12c` gross edge), net edge after spread and fee is **`+8.0c/contract`**.
  * **Probationary cap (`$2.50` max-loss floor):** `C = floor($2.50 / $0.54) = 4` contracts (`$2.16` max loss; exact total fee `ceil(7 * 4 * 0.52 * 0.48) = 7c`), expected value **`+$0.32/trade`** (`+$4.80/month` at 15 signals).
  * **Realistic post-graduation size (`$50` max loss/signal, well within typical 100–300 contract top-of-book depth):** `C = 92` contracts (`$49.68` max loss; exact fee `161c = 1.75c/contract`), expected value **`+$7.36/trade`** (**`+$110.40/month`** across ~15 winter frontal city-days; `14.8%` expected ROI on risk capital per event).
* **Catalyst within 1–4 weeks:** Peak late-November through December mid-latitude frontal season across the continental US (3–5 major synoptic cold-front passages between Nov 26 and Dec 23 across NYC, Chicago, Denver, Austin, Philadelphia, and Miami, beginning with the late-Nov Thanksgiving trough).
* **Exact leg and side:** **Buy YES** on the single 2°F T+0 daily high-temperature bracket (`KXHIGHNY`, `KXHIGHCHI`, `KXHIGHDEN`, `KXHIGHAUS`, `KXHIGHPHI`, `KXHIGHMIA`; ticker `KXHIGH{CITY}-{YYMMMDD}-B{mid}` or tail `T{edge}`) containing `round(T_00_07_5min_max)`, evaluated at **08:30 ET** (sensitivity check at 09:00 and 09:30 ET), gated strictly on ask/mid ∈ `[20c, 75c]` and `T_00_07_5min_max ∈ [low_int - 0.1°F, high_int + 0.1°F]`.
* **Hard window end date:** **2026-12-23** (28 days).
* **Verdict bar:**
  * **CONFIRM (eligible for Trade-track pre-arm):** Realized CLI settlement rate minus 08:30 ET Kalshi **ask** price minus exact Kalshi taker fee **> +4.0c/contract**, with gross mid-to-settlement edge **≥ +8.0c** and positive net edge on **≥ 60%** of qualifying city-days (or one-sided bootstrap `p < 0.05`).
  * **REJECT:** Ask+fee-adjusted net edge **≤ 0.0c/contract**, OR fewer than 5 qualifying frontal city-days price inside `[20c, 75c]` at 08:30 ET (confirming MMs already efficiently lock nocturnal peaks above 75c).
  * **INCONCLUSIVE:** Fewer than 10 total qualifying frontal city-days occur across the 6 cities by 2026-12-23.
* **Sample size:** **Target N ≥ 15 qualifying city-days** across 6 cities (pooling any available Nov 2026 historical collected weather days with prospective Nov 26 – Dec 23 cold-front passages; typical winter rate is 2–3 nocturnal-high frontal days per city per month).

---

### 2. Pre-Game NBA Lineup/Scratch Impulse Lag: Polymarket CLOB → Kalshi Moneyline (`cross-venue` — Research-track)

* **Mechanism:**
  * **Efficient-market / model-error null (argue first):** Two public binary CLOBs listing the exact same NBA game winner are prime targets for sub-second cross-venue arbitrage bots. The default assumption is that any ≥ 7c pre-game price jump on Polymarket is transmitted to Kalshi in **< 2 seconds**, and any apparent lag seen in coarser polling is **our model error**: (1) unsynchronized clocks or stale resting-quote snapshots across the two APIs, (2) thin-book Polymarket spoofing/fat-finger prints that revert on Polymarket rather than pulling Kalshi, or (3) Kalshi's bid-ask spread widening defensively during official lineup releases so the mid looks lagged while the executable ask has already jumped.
  * **Settlement-equivalence screen (mandatory for cross-venue):** NBA games cannot end in a tie (mandatory overtime until a winner is decided). Both Kalshi (`KXNBAGAME`) and Polymarket NBA Game Winner markets settle 100% identically on the official NBA final box-score winner, with identical void/refund treatment for postponed games—eliminating settlement-basis risk (no draw ambiguity like NFL/soccer, and no expiry-clock mismatch like H-106).
  * **Testable dislocation:** The NBA mandates official injury updates (notably 17:30 ET) and official starting lineups 30 minutes before tipoff, creating frequent discrete pre-game information shocks ("Questionable → Out/Active" star status flips). Unlike in-game trading (chaotic 5–15c spreads and live delay timers, triaged out today), pre-game NBA moneylines have tight 1–3c spreads, yet non-marquee / small-market NBA games on Kalshi rely heavily on slower US retail order flow and periodic odds-feed-refreshing MMs compared to Polymarket's sharp global crypto orderbook. We test whether a **volume-gated Polymarket pre-game shock** (`|ΔP_Poly| >= 7.0c` within a `≤ 3-minute` window between `T-180 min` and `T-5 min` pre-tip, confirmed by `≥ $2,500` Polymarket traded volume in that 3-minute burst to reject thin prints) leaves Kalshi's **executable ask** (for upward shocks; or NO ask for downward shocks) lagging by `≥ 4.5c` at `t + 15 seconds`, and whether buying the lagging Kalshi side at `t + 15s` (holding to game settlement to avoid paying exit spread+fee) captures positive net EV. We log both venues symmetrically at 5-second cadence to test bidirectional lead-lag and verify whether Polymarket genuinely leads or both move synchronously.
  * **Differentiation from dead list & triage losers:** Strictly NOT a static sportsbook-consensus level gap or cross-venue drift gap (triggered exclusively by fast `≤ 3-min`, `≥ 7c` pre-game volume-confirmed impulses), and strictly distinct from today's triaged-out *NFL Thanksgiving in-game injury* pitch (pre-game tight spreads, automated cross-venue CLOB trigger, N ≈ 25 across ~200 NBA games vs N = 3 Thanksgiving games).
* **Counterparty:** Kalshi pre-game NBA liquidity providers refreshing off slower retail-sportsbook consensus aggregators (which themselves lag sharp action by 15–90 seconds during sudden NBA lineup drops) and resting retail limit orders on Kalshi that are not automatically canceled when late injury news breaks.
* **Why-it-survives:** Cross-venue capital fragmentation (Polymarket requires offshore USDC/Polygon execution; Kalshi requires US-regulated USD CFTC accounts with non-zero taker fees of up to `1.75c/contract`) raises the round-trip breakeven hurdle for pure two-leg arb desks to ~4–6c, leaving moderate 5–10c pre-game impulses on secondary NBA games (e.g., weekday small-market slates) under-arbed for 15–90 seconds—long enough for a single-leg directional buyer holding to settlement to clear Kalshi's one-way fee.
* **Economics:**
  * **Data cost:** **$0** (zero Odds API credits; both Polymarket CLOB REST/WebSocket API and Kalshi market API are free public endpoints; requires running a lightweight 5-second dual-venue L1/trade logger during 16:30–22:30 ET NBA pre-game windows).
  * **Fee & execution math:** On a qualifying `8.5c` Polymarket pre-game jump (e.g., `50c → 58.5c`) where Kalshi's executable ask lags at `53c` (`+1.5c` half-spread above `51.5c` mid): Kalshi taker fee at `P = 0.53` is `0.07 * 0.53 * 0.47 = 1.74c/contract` (`1.75c` at scale, `2.0c` conservative ceiling) -> all-in cost `54.75c–55.0c`. Assuming `80%` fair-value convergence (`+6.8c` true probability shift to `56.8c`? Wait: starting from `50c` pre-shock equilibrium, `80%` of an `8.5c` move implies `56.8c` fair win prob; if Kalshi only moved `1.5c` to `51.5c` mid / `53c` ask, fair value `56.8c` minus `54.75c` all-in = **`+2.05c`**, rising to **`+3.55c/contract`** when Kalshi lags at `50c` mid / `51.5c` ask -> `53.25c` all-in; we model **`+3.5c/contract`** net edge conditioned on requiring `≥ 4.5c` unclosed Polymarket-to-Kalshi-ask gap at `t + 15s`).
  * **Probationary cap (`$2.50` max-loss floor):** At `55c` all-in cost, `C = floor($2.50 / $0.55) = 4` contracts (`$2.20` max loss; exact fee `7c`), expected value **`+$0.14/trade`** (`+$3.50/month` at 25 shocks).
  * **Realistic post-graduation size (`$100` max loss/game, sized conservatively below typical `$200–$1,000+` NBA pre-game top-of-book depth):** `C = 181` contracts (`$99.55` max loss; exact fee `ceil(7 * 181 * 0.53 * 0.47) = 316c = 1.75c/contract`), expected value **`+$6.34/trade`** (**`+$158.50/month`** across ~25 qualifying pre-game shocks; `6.4%` expected ROI per game, realized same night).
* **Catalyst within 1–4 weeks:** Dense NBA regular-season schedule plus Emirates NBA Cup group/knockout games—roughly **190–210 NBA games** between Nov 26 and Dec 23, 2026, with mandatory daily injury/lineup releases every game night.
* **Exact leg and side:** On Kalshi's pre-game NBA moneyline (`KXNBAGAME-{YYMMMDD}{AWAY}{HOME}-{TEAM}`), **Buy YES** on the team whose Polymarket probability jumped `≥ +7.0c` in `≤ 3 min` on `≥ $2,500` Poly burst volume (or **Buy NO** on a `≤ -7.0c` drop), evaluated at **`t + 15 seconds`** post-trigger strictly when `(P_Poly_mid_post - P_Kalshi_ask_t15) >= 4.5c` (for YES; symmetric for NO) and `t` is inside `[T-180 min, T-5 min]` pre-tip. Hold to settlement (also log tipoff mark-to-market convergence as a low-variance secondary diagnostic).
* **Hard window end date:** **2026-12-23** (28 days).
* **Verdict bar:**
  * **CONFIRM (eligible for Trade-track pre-arm):** Mean **tipoff closing-line value (CLV)** (`P_Kalshi_mid_tipoff - P_Kalshi_ask_t15 - taker_fee`) **> +2.5c/contract** (`p < 0.05` via paired t-test/bootstrap) AND Kalshi moves in the Polymarket shock direction on **≥ 75%** of qualifying triggers, WITH non-negative realized settlement P&L (CLV is the primary low-variance statistical bar over N = 20–30 binary games, backed by realized P&L sanity check).
  * **REJECT:** Fewer than 10 qualifying triggers retain `≥ 4.5c` unclosed Polymarket-to-Kalshi-ask gap at `t + 15s` (proving cross-venue HFTs close gaps faster than 15s), OR mean fee-adjusted tipoff CLV **≤ 0.0c/contract**.
  * **INCONCLUSIVE:** Fewer than 15 total `≥ 7.0c` volume-gated Polymarket pre-game shocks occur during logged windows by 2026-12-23.
* **Sample size:** **Target N ≥ 20–30 qualifying pre-game shocks** drawn from ~200 NBA games over Nov 26 – Dec 23 (historical late-scratch rate of ~10–15% of NBA games producing `≥ 7c` pre-tip line moves).

---

## Revision round (proposal 2 — REVISE → KILL)

My red-team scores on the original proposal 2: (a)3 (b)5 (c)3 (d)2 (e)2 (f)3 (g)1 — viability and executability below the ≥3 gates. Repair list sent (3 repairs: CLOB feed, H-062 prior/conditional EV, logger build owner).

### Revision prompt

# Role-swap revision round — 2026-11-25 hypothesis job (proposal 2)

You proposed two hypotheses; proposal 1 (nocturnal-high cold-front framing mismatch) PASSED the red-team and enters TESTING as H-121. Proposal 2 (Pre-Game NBA Lineup/Scratch Impulse Lag: Polymarket CLOB → Kalshi Moneyline) is REVISED, not killed. My red-team scores for proposal 2: (a) mechanism 3, (b) falsifiability 5, (c) novelty 3, (d) edge per effort 2, (e) viability 2, (f) meatiness 3, (g) executability 1. The hard gates are falsifiability ≥3, novelty ≥3, viability ≥3, no fatal flaw — viability (2) and executability (1) fail. Revise the proposal ONCE against the repair list below; return the full revised pitch in the same step-3 format (mechanism, Counterparty, Why-it-survives, Economics with dollar value at a realistic position size, catalyst within 1–4 weeks, exact leg and side, hard window, verdict bar, sample size, pre-arm bar, trade shape with leg ticker/side/live ask-bid/spread/fee/size/net edge/execution route).

Original proposal 2 (condensed): volume-gated Polymarket pre-game shocks (|ΔP_Poly| ≥ 7c in ≤3 min, ≥$2,500 burst volume, T-180 to T-5 min pre-tip) leave Kalshi's executable ask lagging ≥4.5c at t+15s; buy the lagging Kalshi side (KXNBAGAME), hold to settlement; log both venues at 5-second cadence 16:30–22:30 ET; verdict bar mean tipoff CLV >+2.5c (p<0.05) and ≥75% directional; hard window Nov 26–Dec 23; target N 20–30 shocks over ~200 NBA games; net edge modeled +2.05–3.55c assuming 80% convergence.

REPAIR LIST — fix each, and state how the fix is verified:

1. PROBLEM: the pitch requires the Polymarket CLOB book (5-second L1 + burst volume), but the lab's Polymarket CLOB source (S-053) has an UNRESOLVED token-ID mapping since Oct 26 — the /book endpoint rejects Gamma's clobTokenIds as "Invalid token id", and no book pull has ever succeeded. The required feed does not exist today. FIX: re-scope the trigger to the Gamma API, which is public and working (S-021 ACTIVE): use Gamma last-trade price jumps (≥7c in ≤3 min) plus Gamma's per-market volume as the burst gate, and name the CLOB book as a stretch goal contingent on S-053's Nov 29 disposition; OR keep the CLOB trigger but enter the test QUEUED behind S-053 with the Nov 29 date as the named dependency. VERIFY: cite the Gamma endpoint used, and a live Gamma pull showing a ≥7c jump with volume on a recent NBA game — or cite the S-053 disposition as the dependency with its date.

2. PROBLEM: viability 2/5 — the +2.05–3.55c net edge assumes 80% convergence and a ≥4.5c gap, but the lab's own H-062 panel (90 NBA legs) shows the Kalshi NBA book tracks the consensus within ~1c on average and NEVER ≥3.5c. The economics are conditional on the very lag being tested. FIX: add the H-062 prior as the explicit null (the test must beat the ~1c tracking band, not just 0c) and restate the Economics as conditional: the unconditional expected value is ≈0 until the trigger rate is measured, and the modeled +2–3.5c applies only on the subset of triggers where the ≥4.5c gap fires. VERIFY: the revised Economics section carries the H-062 prior (90 legs, mean |dev| ~1c, 0 legs ≥3.5c) and the conditional EV statement.

3. PROBLEM: executability 1/5 — no 5-second dual-venue logger exists; the lab has never run sub-minute polling (its fastest cadence is the 2-hour watch). FIX: name the logger build as the QUEUED dependency (owner, date, cadence) — or re-scope the measurement to a 60-second cadence runnable from the existing scan infrastructure (a 1-minute cron during 16:30–22:30 ET is the minimal build; state which cron runs it). VERIFY: the revised pitch names the build + owner + date, or the 60-second re-scope with the cron that runs it.

If any repair cannot be met, say so plainly in the revised pitch rather than asserting it — a second failure on any hard gate is a KILL, not a second revision.

### Revision response

# Revised Proposal 2 (QUEUED): Pre-Game NBA Lineup/Scratch Impulse Lag (Polymarket CLOB → Kalshi Moneyline)

## Repair & Verification Ledger

| # | Red-Team Problem | Revision Applied | Verification Status |
|---|---|---|---|
| **1** | Polymarket CLOB (S-053) has an unresolved token-ID mapping since Oct 26 (`/book` rejects Gamma `clobTokenIds`); required feed does not exist today. | **Option B selected:** Keep the CLOB trigger and enter the test **QUEUED behind S-053**, with **Nov 29, 2026** as the named disposition gate (auto-KILL if S-053 fails Nov 29). *Why not Option A (Gamma S-021)?* Option A requires a live Gamma pull showing a ≥7c jump with volume on a recent NBA game, which cannot be executed in this text-only revision round; Gamma S-021 is noted only as a non-verified fallback. | **MET** — S-053 named as blocking dependency with its **Nov 29, 2026** disposition date. |
| **2** | Viability 2/5: modeled +2.05–3.55c net edge ignores H-062 (90 NBA legs, mean \|dev\| ~1c, 0 legs ≥3.5c) and assumes the lag being tested. | Embedded the **H-062 prior** (`N=90`, mean `\|dev\| ~1.0c`, `0/90 ≥ 3.5c`) as the explicit null; restated Economics into **Unconditional EV ≈ $0** (until trigger rate `p_fire` is measured) vs. **Conditional EV (+2.05–3.55c net)** strictly on fired `≥4.5c` triggers; tightened Verdict Bar to beat the `+1.0c` H-062 tracking band (not `0c`). | **MET** — H-062 prior and conditional EV statement added in Economics and Verdict Bar. |
| **3** | Executability 1/5: no 5-second dual-venue logger exists; lab's fastest cadence is the 2-hour watch. | Scoped the 5-second dual-venue logger (`16:30–22:30 ET`) as a second **QUEUED dependency** with target completion **Dec 2, 2026** (3 days post-S-053), and documented the 60-second fallback trade-off (`t+60s` risks missing sub-minute repricing). | **UNMET GAP — STATED PLAINLY:** Neither an assigned **owner** for the 5-second logger build nor an existing **1-minute cron** name in the lab's scan infrastructure exists or can be confirmed in this session (fastest existing cadence is the 2-hour watch). **Per red-team rules, unless a lab owner explicitly claims the build dependency at review, executability remains below gate and Proposal 2 should be KILLED rather than waved through on an unowned dependency.** |

*(Additional transparency note: Live Kalshi `KXNBAGAME` bid/ask quotes are unavailable in this session; the Trade Shape below uses an illustrative ticker/quote template clearly marked as non-live.)*

---

## Full Revised Step-3 Pitch

### 1. Mechanism
During the pre-game NBA injury and starting-lineup window (`T-180` to `T-5` min pre-tip, concentrated around the 17:30/18:30 ET NBA injury reports and `T-30` min lineup locks, logged `16:30–22:30 ET`), unexpected star scratches or late availability upgrades reprice first on Polymarket's crypto-native CLOB before Kalshi's US-regulated `KXNBAGAME` moneyline book fully refreshes.

- **Signal trigger (QUEUED behind S-053):** Polymarket NBA moneyline CLOB moves `|ΔP_Poly| ≥ 7c` within `≤ 3 min` on `≥ $2,500` burst volume during `T-180` to `T-5` min pre-tip.
- **Executable lag filter:** At `t + 15s` after the trigger threshold is crossed, Kalshi's executable ask on the corresponding `KXNBAGAME` side still lags Polymarket's new mid/last by `≥ 4.5c` (`P_Poly_new − Ask_Kalshi ≥ 4.5c`).
- **Explicit Null (H-062 Prior):** The lab's H-062 panel (`N = 90` NBA legs) showed Kalshi tracks consensus within `~1.0c` mean `|dev|` and recorded `0/90` legs `≥ 3.5c`. This hypothesis tests whether acute `≥7c/3-min` scratch impulses represent a transient regime break outside H-062's steady-state tracking band, or whether Kalshi MMs auto-cancel within `<15s` so the `≥4.5c` gap rarely or never materializes (`p_fire ≈ 0`).

### 2. Counterparty
Resting retail limit orders placed earlier in the afternoon without cancel-on-news automation, plus slower/batch-refreshing Kalshi market makers whose quote-update loop lags Polymarket's sharpest sports takers during breaking beat-writer scratch tweets.

*Adverse selection risk:* If a `≥7c` Polymarket burst reflects thin-book manipulation or a false/retracted rumor rather than a genuine lineup scratch, lifting Kalshi's ask buys stale/overpriced inventory against better-informed Kalshi MMs. The `≥$2,500` burst-volume gate and `T-180` to `T-5` pre-tip window mitigate—but do not eliminate—Polymarket-only noise shocks.

### 3. Why-it-survives
Polymarket (offshore USDC, non-US) and Kalshi (CFTC-regulated USD DCM, taker fees up to `1.75c` at 50c) sit on segmented capital rails with no cross-margining. Building low-latency cross-venue arb specifically to sweep modest pre-game `KXNBAGAME` L1 depth is economically thin for small/medium arb desks once Kalshi taker fees are included.

*Honest survival caveat:* Institutional Kalshi MMs likely ingest global sportsbook feeds (Pinnacle/Circa/Betfair) directly rather than watching Polymarket—which is why H-062 found `~1c` average tracking and `0/90` lags `≥3.5c`. This edge survives **only** in the narrow subset of shocks where Polymarket's crowd prices a breaking injury tweet faster than institutional sportsbook lines propagate into Kalshi's resting book.

### 4. Economics (with H-062 Prior & Conditional EV)
- **H-062 Prior (Explicit Null):** The lab's H-062 NBA panel (`90` legs) recorded **mean `|dev| ~1.0c`** and **`0/90` legs `≥ 3.5c`** (two-sided 95% Clopper-Pearson upper bound: `≤ 4.0%`).
- **Unconditional Expected Value:** **`≈ $0.00` per NBA game / per Polymarket shock** until the empirical firing rate `p_fire` (fraction of shocks producing a `≥4.5c` Kalshi ask lag at `t+15s`) is measured:
  $$\text{EV}_{\text{uncond}} = p_{\text{fire}} \times \text{EV}_{\text{cond}} \approx \$0 \quad \text{(under H-062 prior where } 0/90 \ge 3.5\text{c)}$$
  If Kalshi lags only `1.0c–3.0c` during scratch impulses, Kalshi taker fees (`~1.55–1.75c`) erase the gap and any trade taken below the `4.5c` gate has **negative EV**.
- **Conditional Expected Value (ONLY on the subset of shocks where the `≥4.5c` ask-lag trigger actually fires):**
  - Gross CLV assuming `80%` convergence of Kalshi closing/fair probability toward `P_Poly_new`: **`+3.60c`** (at `4.5c` lag) to **`+5.12c`** (at `6.4c` lag) per contract.
  - Less Kalshi taker fee (`ceil(0.07 × C × P × (1−P))` ≈ `1.55c` midpoint across `P ∈ [0.30, 0.70]`; `1.75c` max at `P = 0.50`), assuming L1 ask depth covers size with `0c` extra sweep slippage:
  - **Conditional Net Edge:** **`+2.05c` to `+3.55c` / contract** (or `+1.85c` to `+3.37c` at worst-case `1.75c` fee; break-even convergence at a `4.5c` lag and `1.75c` fee is `38.9%`).
- **Dollar Value at Realistic Position Size:**
  - Realistic live size (constrained by pre-game `KXNBAGAME` top-of-book depth): **`500` contracts** (`~$250` capital outlay at `50c` average price; range `$150–$350` across `30c–70c`).
  - **Conditional EV per fired trigger (500 contracts):** **`+$10.25` to `+$17.75`** net of fees (at `1,000` contracts / `~$500` outlay if depth supports it: `+$20.50` to `+$35.50`).
  - **Conditional EV across target `N = 20–30` fired shocks (4-week window, 500 contracts):** **`+$205` to `+$533`** total—or **`$0`** if H-062 holds during acute shocks and triggers fail to fire.

### 5. Catalyst within 1–4 weeks
1. **Dependency Gate (Nov 29, 2026):** S-053 Polymarket CLOB token-ID disposition.
2. **Build Gate (Proposed Dec 2, 2026 — UNOWNED):** 5-second dual-venue logger deployment (`16:30–22:30 ET`). *(Alternative minimal build: 1-minute polling cron during `16:30–22:30 ET`, shifting lag check from `t+15s` to `t+60s` and accepting false-negative risk on sub-minute repricing; also lacks an existing cron slot/owner today.)*
3. **Market Catalyst (Dec 3–Dec 30, 2026):** High-density NBA regular-season schedule (`~200` games over 4 weeks), including mid-December NBA Cup knockout games and heavy back-to-back load-management/injury slates generating frequent `17:30 ET`–`T-30` min scratch shocks.

### 6. Exact leg and side
- **Trigger feed (no execution):** Polymarket NBA game moneyline CLOB contract via S-053.
- **Executed leg:** Kalshi `KXNBAGAME` single-game moneyline market — **BUY YES** on the team whose Polymarket probability spiked `≥ +7c` (if Polymarket dropped `≥ 7c` on Team A, **BUY YES** on opponent Team B's `KXNBAGAME` contract or **BUY NO** on Team A, whichever offers the lower effective ask + fee). Hold to official game settlement (no pre-tip exit, avoiding a second spread/fee crossing).

### 7. Hard window
- **QUEUED Dependency Gate 1:** **Nov 29, 2026** — S-053 disposition (auto-KILL if unresolved).
- **QUEUED Dependency Gate 2:** **Dec 2, 2026** — 5-second dual-venue logger live and verified (requires named owner assigned at red-team review; if unowned, KILL immediately).
- **4-Week Shadow-Test & Falsification Window:** **Dec 3, 2026 – Dec 30, 2026** (shifted 7 days from Nov 26–Dec 23 to sit cleanly behind S-053's Nov 29 disposition + 3-day build; daily capture `16:30–22:30 ET` across `~200` NBA games).

### 8. Verdict bar
Must beat the **H-062 tracking band (`~1.0c` mean `|dev|`, `0/90 ≥ 3.5c`)**, not `0c`:
1. **Firing rate (beats H-062 `0/90 ≥ 3.5c`):** At least **`N ≥ 15`** distinct fired events (`|ΔP_Poly| ≥ 7c` in `≤3 min`, `≥$2,500` burst, AND Kalshi executable ask lag `≥ 4.5c` at `t+15s`) over the 4-week window (`<10` fired triggers across `~200` games = immediate KILL on edge-per-effort).
2. **Tipoff CLV (beats H-062 `+1.0c` null band + fees):** Mean gross tipoff CLV (`Kalshi_tipoff_mid − Ask_Kalshi_t+15s`) **`> +2.5c`** AND statistically greater than the **`+1.0c` H-062 null** (`H0: μ_CLV ≤ +1.0c`, one-sided `p < 0.05`).
3. **Directional consistency:** **`≥ 75%`** of fired triggers have positive tipoff CLV.
4. **Executable depth:** Median displayed Kalshi ask depth within `0.5c` of trigger ask at `t+15s` is **`≥ 250` contracts** (`~$125+`).

Failure on any criterion at Dec 30 = **KILL**.

### 9. Sample size
- Target **`N = 20–30`** fired shock-lag triggers (`min N = 15`) across **`~200` NBA games** (`Dec 3–Dec 30`, ~7 games/day).
- *Statistical power:* At `N = 20` and assumed tipoff-CLV dispersion `σ ≈ 2.5c`, testing `H0: μ ≤ +1.0c` (H-062 band) vs. `H1: μ = +2.8c` (`+1.8c` above null) yields **`~91%` power** at one-sided `α = 0.05`. Measuring continuous tipoff CLV rather than binary settlement outcomes avoids outcome-variance noise.

### 10. Pre-arm bar
No live dollars until all four gates pass:
1. **S-053 resolved** on or before Nov 29, 2026 with verified `/book` L1 + trade-burst ingestion on live NBA markets.
2. **Dual-venue 5s logger built and owned** (`<1%` dropped ticks, `<500ms` NTP/UTC skew between Polymarket and Kalshi timestamps across 3 consecutive NBA slates).
3. **Shadow-logging checkpoint:** First **`N ≥ 10`** fired triggers show mean tipoff CLV `> +2.5c` (above the `+1.0c` H-062 band), `≥ 70%` directional hit rate, and median fillable depth `≥ 250` contracts.
4. **Execution dry-run:** Verified Kalshi IOC limit-order submission path with `<2s` signal-to-ack latency. Initial live risk capped at `500` contracts (`~$250` outlay) per trigger, `$1,000` daily max.

### 11. Trade shape
*(Plain disclosure: Live Kalshi `KXNBAGAME` quotes cannot be pulled in this text-only revision round; ticker and quote levels below are an **illustrative template**, not a live snapshot.)*

- **Leg ticker:** `KXNBAGAME-{YYMMMDD}{AWAY}{HOME}-{TEAM}` *(illustrative: `KXNBAGAME-26DEC04BOSNYK-BOS`)*
- **Side:** `BUY YES` on the positively shocked team (or `BUY YES` on the opponent / `BUY NO` on the negatively shocked team)
- **Live ask / bid:** *UNAVAILABLE IN THIS SESSION* *(illustrative post-shock `t+15s` template: `52c` ask / `50c` bid after Polymarket jumps `51c → 58c`, leaving a `6.0c` executable ask lag)*
- **Spread:** Illustrative `1c–2c` top-of-book pre-game spread *(already reflected in `Ask_Kalshi`; modeled `0c–0.5c` extra sweep slippage if order clips L2)*
- **Fee:** Kalshi taker fee `ceil(0.07 × C × P × (1 − P))` → `1.55c–1.75c/contract` across `P ∈ [0.30, 0.70]` *(illustrative at `52c`, 500 contracts: `$8.74` total = `1.75c/contract`)*
- **Size:** **`500` contracts** (`~$260` outlay at `52c`; capped at available ask depth within `0.5c` of trigger ask, hard max `$500` risk)
- **Net edge:**
  - *Unconditional (H-062 prior):* **`≈ 0c / $0.00`**
  - *Conditional (given fired `≥4.5c` lag & `80%` convergence):* **`+2.05c` to `+3.55c` / contract** (`+$10.25` to `+$17.75` per 500-contract leg; *illustrative `6.0c` lag × 80% = `+4.80c` gross − `1.75c` fee = `+3.05c` net = `+$15.25`*)
- **Execution route:** Automated Kalshi REST API (`POST /trade-api/v2/portfolio/orders`) sending an **`IOC` limit buy** priced at `min(Ask_Kalshi_t+15s + 0.5c, P_Poly_new − 4.0c)` so fills strictly preserve a `≥4.0c` lag floor; unfilled remainder cancels immediately; filled position held to official settlement.

---

### Disposition Recommendation to Red-Team
Repairs #1 and #2 are met cleanly (QUEUED behind S-053's Nov 29 disposition; H-062 null and conditional EV fully incorporated). **Repair #3 has an open verification gap:** there is no assigned owner for the 5-second dual-venue logger and no existing 1-minute cron to cite. If an engineering owner claims the Dec 2 logger build now, Proposal 2 enters **QUEUED** behind S-053 (Nov 29) + Logger (Dec 2); **if no owner is assigned at this review, KILL Proposal 2 on executability.**

### Re-score (worker, 2026-11-25)
Revised scores: (a)3 (b)5 (c)3 (d)2 (e)3 (f)3 (g)1. Repairs 1–2 MET; repair 3 UNMET (no owner for the 5-second logger, no existing 1-minute cron — Neon itself recommends KILL if unowned). The hypothesis job cannot claim a 6-hour/night sub-minute poller + IOC order path by Dec 2 as a bounded build. Verdict: KILL on executability. Dead for this run, not re-proposed with a friendlier framing; a fresh proposal is possible only if S-053 resolves Nov 29 AND an owner claims the logger build.
