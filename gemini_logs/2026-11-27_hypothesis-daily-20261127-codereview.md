# Code review — hypothesis-daily-20261127 (2026-11-27)

- model: gemini-4-hydrogen
- thinking: low

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest
   solution that works wins; less code is the feature):
   - Does every added function, class, parameter, or abstraction earn its
     existence? Flag speculative generality: options/config/wrappers built
     for a single use site, or for a future that has not arrived.
   - Is anything re-implemented that this codebase or the Python stdlib
     already provides? Name the existing helper to call instead.
   - Dead code, unused imports/params, unreachable branches, debug
     leftovers: flag for deletion, not improvement.
   - Could the same behavior be a smaller diff? Say how, concretely
     (which lines collapse into what).
   Report these as PONYTAIL items, each with the simpler alternative.
   They count as MINOR-class unless the excess complexity sits on the
   money path (order placement, sizing, P&L, kill switch) or hides a
   correctness risk — then say so explicitly and treat as a BLOCKER.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/gemini_logs/2026-11-27_brainstorm-triage.md b/gemini_logs/2026-11-27_brainstorm-triage.md
new file mode 100644
index 0000000..d62de38
--- /dev/null
+++ b/gemini_logs/2026-11-27_brainstorm-triage.md
@@ -0,0 +1,61 @@
+===== PROMPT (2026-11-27 Hydrogen triage) =====
+Red-team these candidate prediction-market hypotheses for the Kalshi lab. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only. Rank them best-first with one-line reasons and name the TWO strongest.
+
+CONTEXT (today, Fri 2026-11-27): Funnel 121 entries → 113 TESTING → 89 closed → 10 CONFIRMED → 5 theses → 0 armed → 0 traded; bottleneck theses → armed. Live families by confirm rate: weather 40%, cross-venue 20%, btc-vol 13%, fed-term-structure 0%, cpi-ladder 0%, print-response 0%. Dead (do not revive without new regime evidence): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias as a trade, cross-venue gaps without a settlement screen, weather ladder width vs model-average, cross-venue drift gaps. Taker fee = ceil(0.07*C*P*(1-P)) per contract; probationary cap = max loss max(2.5% of venue book, $2.50). ZQ benchmark = Nov 25 last_good close (Thanksgiving, no Nov 26 session): Dec hike 97.0%, Jan fair 60.4%, Mar fair 60.2%. Fed legs today: Dec H25 93/94 mid 93.5, Jan H25 56/57 mid 56.5, Mar H25 52/53 mid 52.5.
+
+TODAY'S VERDICTS/STATUS: H-108 INCONCLUSIVE (5-day basis-risk control — mean |gap| 23.5pp over 10 obs crossed the ≥20pp bar arithmetically, but the control's horizon ratio drifted to 2.96x and the gap tracked the ratio, so the bar's stated condition failed; T-017 stays DRAFT). H-103 and H-115 went BLOCKED (kill Nov 30) — no KXLOW* ladder for the 4 stations, no KXBTCD-26DEC0217 listed. H-119 build DONE (h119_morning_read.py, first run today). H-117 day-3: NYC warm +6.0F, CHI cold -4.0F triggers; CHI below-bracket B43.5 quotes 7/8 at the late read. H-122 trigger 1 scored MISS (LAX Nov 26 high 80.0F vs B82.5 mid 35.5c). H-092: Nov CPI ladder mu -0.14%, T0.1 2.0c vs fair 6.6c, T0.0 7.5c vs fair 30.5c, gap persists. H-081: cross-venue CPI gap 0.0c, 4 of 6 scored reads at 0.0c. H-095: not a crash day; max tail dev +5.28c at T60499.99 on a quiet day. H-096: Jan gap -3.9pp, pre-arm bar still unscorable (Nov 25 T+2m protocol missed); next print payrolls Dec 4. H-105: 1 qualifying day of 20. H-089 verdict Nov 29 (clean days 1 of 2).
+
+LIVE TESTS COVERING NEARBY GROUND (do not duplicate): H-119 modal-bracket fade on H-117 cold-trigger days (TESTING, build done today — fades the MODAL with NO); H-117 ASOS residual lead (TESTING); H-122 LAX arm (TESTING, 0 of 1 scored); H-095 crash-day fade (TESTING); H-096 Jan print-response (TESTING); H-088 Dec CPI ladder opening anchor vs nowcast (QUEUED, opens Dec 1); H-103 low-temp lag (BLOCKED, kill Nov 30); H-120 clean-weekend BTC compression (QUEUED, Nov 28-29); H-123 FOMC decision-day Jan-leg lag (contingent, Dec 9); H-090/H-098 payrolls Dec 4 contingent (draft by Dec 3); H-118 ZQ tail skew (TESTING).
+
+LAST 3 DAYS' TRIAGE LOSERS (do not recycle): Nov 24 — ETH 5-day level test; 5-day crash-day tail fade; Dec CPI center-leg fade (T-018-tainted). Nov 25 — ETH daily ladder clean-day IV-response; Jan/Mar H26 tail legs vs ZQ buckets; NFL Thanksgiving in-game injury repricing lag. Nov 26 — Dec CPI cross-venue pair; Nov PPI → Jan H25 (redundant H-082 roll); 5-day ladder last-day tail fade (horizon-mismatch error). NFL slate Nov 27-Dec 8 is uncovered by any live entry, but the sports family is dead (H-006/H-056 REJECTED) and the daily odds-compare finds 0 flags ≥6c — no sports pitch today.
+
+PITCH 1 — Cold-trigger below-bracket YES (weather, trade-track; sibling of H-119, distinct leg).
+Mechanism: H-117's ASOS-vs-NWS residual lead — on cold-trigger days (residual ≤ -2F) the temp ladder does not reprice to the live residual within the hour; the below-bracket (not the modal) is where the mispricing sits, and today it DOES quote (unlike H-117 day-1): CHI B43.5 YES 7/8 (mid 7.5c, spread 1c) at the H-119 late read, and 8/12 at a midday re-read. Counterparty: temp-ladder makers quoting off the NWS forecast grid, not live ASOS obs. Why-it-survives: the ASOS METAR and the NWS hourly grid are different feeds; the residual is only visible by comparing them, and the below-bracket is a thin 7-8c leg nobody's screen watches (H-119 watches the modal). Economics: BUY YES CHI B43.5 at 8c ask; modeled true P(high in 43-44F) ≈ 25-30% given the -4.0F midday residual vs a 47F forecast high → gross edge +17-22c, net +15-20c after 1c spread + ~1c taker fee; at the probationary cap (~20 contracts, $1.60 max loss) ≈ +$3.00-4.00 EV per trigger day; ~3 cold triggers in 3 days so far. Honest: the true P is the test's question — solar-heating reversion (H-119's red-team flag) is the falsifier, and the modeled +17-22c assumes the residual persists to the close. Catalyst: recurring H-117 cold triggers (3 in 3 days). Exact leg + side: BUY YES KXHIGH<STATION>-<DATE>-B<below> at the H-119 T+10m read (today: KXHIGHCHI-26NOV27-B43.5, YES ask 8c, spread 1c, fee ~1c, size ~20 contracts, route marketable via CA egress). Hard window Nov 28-Dec 16, verdict Dec 16. Verdict bar: CONFIRM if the below-bracket YES gains ≥+5c mean by close/settlement on ≥2 of 3 trigger days; REJECT if ≤0c mean. Sample ≥3 trigger days. Pre-arm bar: 2 trigger days with the below-bracket YES settling in the money or gaining ≥+10c by close → same-day thesis draft + bayes_arm + red-team. First read: today's CHI trigger (B43.5 7/8 captured by the H-119 build; settlement tonight).
+
+PITCH 2 — Jobs-week print-response on Jan H25 (M-01, trade-track, contingent).
+Mechanism: M-01 print-response — the Jan H25 leg under-moves the ZQ-implied move in the print window (H-096: pass-through 0.58 on the Nov 25 PCE daily window; the T+2m pre-arm bar is unscorable because the protocol missed). The jobs week (ISM manufacturing Dec 1, ADP Dec 2, ISM services Dec 3) gives three Tier-2 prints before payrolls Dec 4, each a fresh print-response observation on the same leg. Counterparty: Fed-leg makers who reprice on the headline, not the ZQ strip's same-window move. Why-it-survives: the same-window ZQ move (S-076 intraday ZQ, landed Nov 26) is the correct benchmark and nobody wires it into a Kalshi Fed-leg screen; the Dec 4 payrolls protocol fix is being built for H-096, and these three prints are the rehearsal + extra sample. Economics: leg KXFEDDECISION-27JAN-H25, BUY YES at ask 57c (56/57, spread 1c) if hot / BUY YES H0 at ask ~41c if cool; taker fee ~1.7c/contract at 57c; size 4 contracts at the probationary cap ($2.28 max loss); if the Jan leg lags the ZQ move by ≥3c (the PCE read: Jan -3.0c vs ZQ -5.2pp), gross edge ~+3c, net ~+0-1c after fee + spread — thin, recurring across 3 prints (~+$0.05-0.15 EV per print at cap; the value is the pre-arm evidence for the Dec 4 payrolls trade, not the dollars). Honest: thin per-print dollars; the pitch is the sample + the rehearsal, and a print with |ΔZQ Jan| <3pp scores NULL. Catalyst: ISM mfg Dec 1 10:00 ET, ADP Dec 2 08:15 ET, ISM services Dec 3 10:00 ET (all uncovered by any ledger entry). Hard window Dec 1-4, verdict Dec 5. Verdict bar: CONFIRM if the Jan leg's T+2m pass-through is <0.50 on ≥2 of 3 qualifying prints (|ΔZQ Jan| ≥3pp); REJECT if ≥0.80 on ≥2. Sample: 3 prints. Pre-arm bar: 1 qualifying print with pass-through <0.50 on |ΔZQ Jan| ≥3pp → same-day contingent thesis draft for Dec 4 payrolls + bayes_arm + red-team. Distinct from the Nov 26 triage loser "Nov PPI → Jan H25" (killed as a redundant H-082 roll): ISM/ADP are labor-market prints that move the Jan hike prob directly ahead of payrolls + FOMC, and the design uses S-076 intraday ZQ, which the PPI pitch lacked.
+
+PITCH 3 — Quiet-day tail-dev fade panel (btc-vol, validation, adjudicates H-095).
+Mechanism: H-095's crash-day fade assumes the tail richness is a crash-day phenomenon; today the max tail dev hit +5.28c at T60499.99 on a QUIET day (index -0.57%), above the 5c bar, and the leg faded intraday (mid 17.5c at the 17:03Z scan → YES 8/9, mid 8.5c, at midday) — so the richness exists and mean-reverts without a crash. Counterparty: n/a (validation). Why-it-survives: n/a. Economics: n/a — adjudicates whether H-095's fade generalizes to quiet days or is crash-specific; a confirm would justify a quiet-day fade trade-track follow-up. Test: on each quiet day (index move <2.5%) with max tail dev ≥5c, record the rich leg's mid at the morning scan and at the close; verdict bar CONFIRM if the rich leg's NO gains ≥+5c by close on ≥3 of 5 qualifying days; REJECT if ≤0c mean. Sample: 5 qualifying quiet days. Hard window Nov 28-Dec 11, verdict Dec 11. Free (btc_daily_read.py already captures max tail dev daily). Distinct from the Nov 26 loser "5-day ladder last-day tail fade" (different ladder, different horizon, and a horizon-mismatch error) and the Nov 24 loser "5-day crash-day tail fade" (different regime).
+
+PITCH 4 — Dec CPI ladder component anchor (M-02, validation, adjudicates H-088).
+Mechanism: M-02 component-to-aggregate, untested slot — the Dec CPI ladder's opening mu (Dec 1) may anchor on the component-implied headline (shelter + core goods, S-072 FRED) rather than the Cleveland nowcast (H-088's anchor). Counterparty: n/a (validation). Why-it-survives: n/a. Economics: n/a — adjudicates H-088's anchor choice before its Dec 1-10 test runs; a confirm (components beat the nowcast as the anchor) would promote a component-anchored center-leg variant. Test: at the Dec 1 opening read, record the Dec ladder's fitted mu, the Cleveland Dec nowcast, and the component-implied headline (shelter + core goods weights from S-072); verdict bar CONFIRM if the opening mu sits within 0.03pp of the component-implied headline while ≥0.05pp from the nowcast; REJECT if within 0.03pp of the nowcast. Sample: 1 opening read + the Dec 1-9 daily panel. Hard window Dec 1-10, verdict Dec 11. Free (S-072 + the H-088 reads). Distinct from the Nov 24 loser "Dec CPI Center-Leg Fade" (a trade tainted by T-018): this is a validation test of the ANCHOR, not a center-leg trade, and it does not buy anything.
+
+PITCH 5 — Trenton low-ladder mechanism test (weather, validation, unblocks H-103's question).
+Mechanism: H-103's low-temp revision lag — the KXLOW* series is activating city by city (Trenton KXLOWTTTN-26NOV28 listed, its 2nd event; no ladder for the 4 tracked stations, so H-103 went BLOCKED with kill Nov 30). The mechanism question (do low ladders lag NWS low revisions like high ladders lag highs?) can be tested on the only listed low ladder instead of waiting. Counterparty: n/a (validation). Why-it-survives: n/a. Economics: n/a — unblocks the low-temp question while H-103 waits; a confirm justifies a low-temp trade-track follow-up on whichever city lists next. Test: pull the NWS forecast low for Trenton (S-066 extended with a PHI-office gridpoint, SELF) and the Trenton ladder's fitted mu on each low revision ≥2F; verdict bar CONFIRM if the Trenton beta panel mean is 0.25-0.75 on ≥2 revision events (H-100's band); REJECT if ≥0.9. Sample: ≥2 revision events on the Nov 28 ladder + next Trenton listing. Hard window Nov 28-Dec 9, verdict Dec 10. Free (S-066 + Kalshi prod reads).
+
+===== RESPONSE =====
+### Red-Team & Scoring
+
+#### PITCH 1 — Cold-trigger below-bracket YES (weather, trade-track)
+* **Efficient-Market / Model-Error Case:** A `-4.0F` midday ASOS residual vs. the NWS hourly grid is normal diurnal noise (cloud timing, lake breeze, or solar-heating reversion) rather than a persistent shift in the daily high. Modeling a `25–30%` true probability assumes the residual holds to the close, ignoring intraday mean reversion. Moreover, the midday re-read spread widened to `8/12` (`4c`), suggesting thin-book adverse selection where liquidity vanishes when you try to trade.
+* **Scores:** (a) Mechanism **3** | (b) Falsifiability **4** | (c) Novelty **3** | (d) Edge/Effort **4** | (e) Viability **3** | (f) Meatiness **3** | (g) Executability **4** *(Total: 24/35)*
+
+#### PITCH 2 — Jobs-week print-response on Jan H25 (M-01, trade-track, contingent)
+* **Efficient-Market / Model-Error Case:** Print-response has a `0%` confirm rate. The `0.58` pass-through on Nov 25 PCE is likely a timing/liquidity lag rather than an exploitable edge. Tier-2 prints (ISM, ADP) rarely move ZQ Jan by `≥3pp` (high NULL risk), and even a `3c` gross lag on a `57c` contract leaves `+0–1c` net after `1c` spread and `1.7c` taker fee—well inside slippage and adverse selection at `T+2m`.
+* **Scores:** (a) Mechanism **2** | (b) Falsifiability **4** | (c) Novelty **3** | (d) Edge/Effort **2** | (e) Viability **1** | (f) Meatiness **1** | (g) Executability **3** *(Total: 16/35)*
+
+#### PITCH 3 — Quiet-day tail-dev fade panel (btc-vol, validation)
+* **Efficient-Market / Model-Error Case:** A single quiet-day observation (`+5.28c` at `T60499.99` fading from `17.5c` to `8.5c`) is almost certainly normal intraday theta decay on a short-dated OTM binary option when spot doesn't move, not "tail richness mean-reverting." `btc_daily_read.py` is likely flagging normal OTM time value as "+5.28c tail dev" due to a miscalibrated vol surface.
+* **Scores:** (a) Mechanism **2** | (b) Falsifiability **4** | (c) Novelty **4** | (d) Edge/Effort **4** | (e) Viability **2** | (f) Meatiness **2** | (g) Executability **2** *(Total: 20/35)*
+
+#### PITCH 4 — Dec CPI ladder component anchor (M-02, validation)
+* **Efficient-Market / Model-Error Case:** CPI-ladder has a `0%` confirm rate. The Cleveland Fed nowcast already incorporates shelter and core goods trends, so any gap between the S-072 component-implied headline and the nowcast is likely stale data or weighting error in the proposer's calculation. Makers on Dec 1 opening are almost certainly anchoring on the consensus/Cleveland nowcast, not a custom FRED sum.
+* **Scores:** (a) Mechanism **2** | (b) Falsifiability **4** | (c) Novelty **4** | (d) Edge/Effort **3** | (e) Viability **2** | (f) Meatiness **2** | (g) Executability **2** *(Total: 19/35)*
+
+#### PITCH 5 — Trenton low-ladder mechanism test (weather, validation)
+* **Efficient-Market / Model-Error Case:** `KXLOWTTTN-26NOV28` is only on its 2nd event ever. Any apparent lag in `mu` vs. NWS low revisions `≥2F` is likely wide spreads, stale quotes in a brand-new illiquid market, or a gridpoint-mapping mismatch (PHI-office gridpoint vs. ASOS station) rather than a systematic maker lag.
+* **Scores:** (a) Mechanism **3** | (b) Falsifiability **3** | (c) Novelty **3** | (d) Edge/Effort **2** | (e) Viability **2** | (f) Meatiness **2** | (g) Executability **2** *(Total: 17/35)*
+
+---
+
+### Ranking (Best-First)
+1. **PITCH 1 — Cold-trigger below-bracket YES:** Trade-track in the highest-confirming family (weather 40%), zero incremental collection effort (H-119 build), and `+15–20c` net EV per trigger day with immediate catalysts.
+2. **PITCH 3 — Quiet-day tail-dev fade panel:** Free validation on an existing daily script that directly adjudicates H-095's core regime assumption, despite theta-decay confounding risk.
+3. **PITCH 4 — Dec CPI ladder component anchor:** Crisp, free validation that adjudicates H-088's anchor on Dec 1, though CPI-ladder has a `0%` confirm rate.
+4. **PITCH 5 — Trenton low-ladder mechanism test:** Unblocks H-103's question, but requires custom S-066 gridpoint work on a brand-new, likely illiquid 2nd-event market.
+5. **PITCH 2 — Jobs-week print-response on Jan H25:** `0%` confirm family, `+0–1c` net edge after fees/spread, and high risk of NULLs on Tier-2 prints.
+
+**TWO STRONGEST:** **Pitch 1** (Cold-trigger below-bracket YES) and **Pitch 3** (Quiet-day tail-dev fade panel).
+---EXIT:0---
+===== STDERR =====
diff --git a/gemini_logs/2026-11-27_gemini-proposals.md b/gemini_logs/2026-11-27_gemini-proposals.md
new file mode 100644
index 0000000..2d27eb6
--- /dev/null
+++ b/gemini_logs/2026-11-27_gemini-proposals.md
@@ -0,0 +1,158 @@
+===== PROMPT (2026-11-27 Neon role-swap proposals) =====
+You are proposing two new prediction-market hypotheses for the Kalshi lab (role-swap experiment: Gemini proposes, Muse red-teams). Propose TWO hypotheses in the step-3 format — each with: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees + spread, dollars at a realistic position size), catalyst within 1-4 weeks, exact leg and side it would trade, hard window end date, verdict bar, sample size. For trade-track pitches also name the pre-arm bar (evidence threshold triggering a same-day thesis draft) and the executability numbers (leg ticker, side, live ask/bid, spread, fee, size at the probationary cap, net edge in cents, execution route). Taker fee = ceil(0.07*C*P*(1-P)) per contract; probationary cap = max loss max(2.5% of venue book, $2.50).
+
+CONTEXT (today, Fri 2026-11-27): Funnel 121 entries → 113 TESTING → 89 closed → 10 CONFIRMED → 5 theses → 0 armed → 0 traded; bottleneck theses → armed. Top LIVE families by confirm rate: weather 40%, cross-venue 20%, btc-vol 13%, fed-term-structure 0%, cpi-ladder 0%, print-response 0%. Dead families (do not revive without new regime evidence): sums/adding-up, definitional identities, attention, level gaps as a level trade, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias as a trade, cross-venue gaps without a settlement screen, weather ladder width vs model-average, cross-venue drift gaps.
+
+UNTESTED GENERALIZATION SLOTS (mechanisms.md — pitch from these before inventing a new mechanism): M-05 Fed term-structure lag — Dec→Jan on the Nov 13 PPI print and Dec→Jan-Mar on the Nov 18 FOMC minutes (both untested; H-114 covers the Nov 25 PCE + Dec 4 payrolls prints, not these two events — a RETROSPECTIVE backfill is possible via the intraday-ZQ source S-076 and the Fed trade tape S-063); M-09 BTC IV-sensitivity — clean IV-rise days WITHOUT a spot move (H-110 covers IV rises with |spot| <2.5%, but the pure no-move case |spot| <0.5% is untested); M-03 BTC weekend compression — other expiries (the 5-day ladder weekend split was REJECTED Nov 24 on both assets; the daily-ladder weekend question is H-078 INCONCLUSIVE / H-120 QUEUED for Nov 28-29 — do not duplicate either); M-02 CPI component→headline — TODAY'S triage already entered a validation test of the Dec-opening component anchor (H-125/H-126 are today's winners; do not duplicate the Dec-opening component pitch).
+
+ANOMALY SCREEN (today): 2 FLAGs, both already adjudicated — c_btc_5day -73.7% vs bar -20% (H-076, adjudicated by H-087 INCONCLUSIVE) and d_fed_beta 0.67 vs bar 1.0 (H-071, closed). 4 NOTEs: e_btc_tail_5day 27.04c (H-076), e_btc_tail_daily 6.93c (H-072), c_btc_weekend 10.42% (H-078), f_race_seats -4.91c (H-069). Cross-venue quiet — max net edge -2c, no FLAG ≥5c. Do not draft from the adjudicated FLAGs; a NOTE is a watch item only if it moves.
+
+TODAY'S NEW ENTRIES (do not duplicate): H-125 cold-trigger below-bracket YES (weather trade-track — BUY YES the below-bracket on H-117 cold-trigger days; CHI B43.5 7/8 today); H-126 quiet-day tail-dev fade panel (btc-vol validation — adjudicates H-095). Live coverage: payrolls Dec 4 (H-090/H-098/H-096/H-109/H-114/H-118), FOMC Dec 8-9 (H-123), Nov CPI Dec 10 (H-081/H-088/H-092), H-120 weekend Nov 28-29, H-105 whiplash (1 qualifying day of 20), H-119 modal fade (build done today).
+
+LAST 3 DAYS' TRIAGE LOSERS (do not recycle): Nov 24 — ETH 5-day level test; 5-day crash-day tail fade; Dec CPI center-leg fade (T-018-tainted). Nov 25 — ETH daily ladder clean-day IV-response; Jan/Mar H26 tail legs vs ZQ buckets; NFL Thanksgiving in-game injury repricing lag. Nov 26 — Dec CPI cross-venue pair; Nov PPI → Jan H25 (redundant H-082 roll); 5-day ladder last-day tail fade (horizon-mismatch error). Today — jobs-week ISM/ADP print-response on Jan H25 (ranked 5th, not entered); Dec CPI component anchor (ranked 3rd, not entered); Trenton low-ladder mechanism test (ranked 4th, not entered).
+
+ZQ benchmark = Nov 25 last_good close (Thanksgiving, no Nov 26 session): Dec hike 97.0%, Jan fair 60.4%, Mar fair 60.2%. Fed legs today: Dec H25 93/94 mid 93.5, Jan H25 56/57 mid 56.5, Mar H25 52/53 mid 52.5, Jan H0 40/41, Jan H26 2/3, Mar H0 44/45, Mar H26 stub (ask-only 3). BTC index $60,123, Deribit ATM IV 40.39%. Nov CPI ladder mu -0.14%, T0.1 2.0c vs fair 6.6c, T0.0 7.5c vs fair 30.5c.
+
+Propose TWO hypotheses. Prefer trade-track with a recurring trigger or a dated catalyst within 14 days. Presume the market is right and any apparent dislocation is our model error until the design separates the two. Do not propose anything in the dead list, and do not restate a live or dead ledger entry.
+
+===== RESPONSE =====
+Here are two **backfill-gated trade-track** proposals drawn directly from the two open generalization slots in `mechanisms.md` (**M-05** and **M-09**). Both are designed to break the `5 theses → 0 armed` bottleneck with dated catalysts inside 14 days, while closing cleanly on Dec 1 (at zero capital risk) if their immediate retrospective backfills fail to separate true repricing lag from model error.
+
+---
+
+### Proposal 1: Fed Term-Structure Lag — Nov 13 PPI & Nov 18 FOMC Minutes Backfill → Dec 10 CPI `Jan → Mar` Trade-Track (`M-05`, trade-track)
+
+* **Mechanism (who misprices and why — and separation from model error):**
+  * On Tier-1 macro releases and FOMC minutes, CME Fed Funds futures (`ZQ`) reprice the full rate path within seconds. On Kalshi, generalist event-market makers and retail participants focus updates on the **front meeting** (`Dec` before Dec 9; `Jan` once Dec resolves on Dec 9) while updating the **adjacent back-month hike contract** (`Jan H25` pre-Dec 9; `Mar H25` post-Dec 9) with a 10-minute to 4-hour lag.
+  * **Separating lag from model error & `H-071` (`d_fed_beta = 0.67`):** Today's static level wedges (`Dec H25` 93.5 vs ZQ 97.0; `Jan H25` 56.5 vs 60.4; `Mar H25` 52.5 vs 60.2) are presumed to be **model error / structural basis** (ZQ month-averaging, `H26` tail mass of 2–3c, path-reversal optionality) and are **never traded as a level gap**. Instead, we test **two-window intraday first-differences**:
+    1. *Shock window (`T-5m → T+10m`):* $\Delta P_{\text{ZQ,back}}$ vs $\Delta P_{\text{Kalshi,back}}$.
+    2. *Convergence window (`T+10m → T+4h`):* Excess catch-up $C_{\text{lag}} = \text{sign}(\Delta P_{\text{ZQ,back}}^{\text{shock}})\cdot\big[\Delta P_{\text{Kalshi,back}}(10\text{m}\to 4\text{h}) - \hat{\beta}\cdot\Delta P_{\text{ZQ,back}}(10\text{m}\to 4\text{h})\big]$.
+    * A permanent low beta (`H-071`) yields $C_{\text{lag}} \approx 0$ (no catch-up). Only genuine `M-05` lag produces $C_{\text{lag}} > 0$ alongside actual stale-price tape prints in `S-063` (ruling out empty/ghost books).
+* **Counterparty:** Slow-updating Kalshi Fed-series market makers and resting retail limit orders left stale on out-month cumulative hike books while attention concentrates on the front meeting and headline release.
+* **Why it survives:** Kalshi Fed books have modest retail notional and ~1.75c/contract taker fees near 50c; CME rates HFTs cannot justify dedicated cross-venue latency infrastructure for capped retail binary books, leaving a recurring multi-minute-to-multi-hour repricing gap on back-end meetings after large macro shocks.
+* **Catalyst (within 1–4 weeks):**
+  * *Stage 1 (Backfill gate, Nov 27 – Dec 1):* Immediate retrospective test of the two untested `M-05` events — **Nov 13 PPI** (`Dec→Jan`) and **Nov 18 FOMC minutes** (`Dec→Jan`, `Dec→Mar`) — using `S-076` (intraday ZQ) and `S-063` (Kalshi Fed trade tape). Zero overlap with `H-114` (Nov 25 PCE / Dec 4 payrolls).
+  * *Stage 2 (Live dated catalyst, 13 days out):* **Thu 2026-12-10, 8:30 AM ET — Nov CPI**, the first Tier-1 macro print after the Dec 8–9 FOMC resolves the Dec contract, promoting `Jan H25` to front month and `Mar H25` to the adjacent back leg (distinct from `H-123` FOMC, `H-081/H-088/H-092` CPI-ladder legs, and the Nov 26 PPI→Jan `H-082` loser).
+* **Exact leg and side:**
+  * Primary live leg: **Mar H25** (currently `52/53`, mid `52.5`).
+  * Conditional directional entry at `T+10m` post-Dec 10 CPI **only if** `|ΔP_ZQ_Mar(T-5m → T+10m)| ≥ 6.0c`, `Mar H25` has captured `≤ 40%` of its ZQ-implied shift (leaving residual lag `≥ 6.0c`), and live spread `≤ 2c`:
+    * **BUY YES `Mar H25`** on a hawkish shock (`ΔP_ZQ_Mar ≥ +6.0c`).
+    * **BUY NO `Mar H25`** on a dovish shock (`ΔP_ZQ_Mar ≤ -6.0c`).
+    * *(Stand-down guard: if Dec 8–9 FOMC pushes `Mar H25` outside `[20c, 80c]`, switch to the active near-50c Mar hike/hold leg or stand down.)*
+* **Economics (expected edge vs fees + spread; realistic sizing):**
+  * Conditional on trigger firing (expected residual lag `~7.5c`, capturing `70–80%` convergence = **+5.5c to +6.0c** mid move by `T+4h`):
+    * *Primary route (taker entry at ask, resting-limit maker exit at target within `T+4h`):* Entry taker fee = **1.75c**, spread cost = **0–1.0c** (entering at ask, exiting passively at converged offer/target; 0c maker fee, or 0.5c if maker-fee tier applies) → total friction **1.75c–2.75c**. On +6.0c convergence (`53c → 59c` offer fill): **+3.25c to +4.25c net/contract**.
+    * *Stress-test route (taker entry + forced taker exit at `T+4h` if unfilled):* Entry fee `1.75c` + exit fee `1.75c` + `1.0c` spread = **4.50c round-trip friction**. Requires `≥ 6.0c` mid shift (`53c → 59/60`, sell at `59c`) for **+1.50c net/contract**; hence the strict `≥ 6.0c` residual-lag trigger.
+  * *Dollar P&L:* At probationary cap (`4` contracts YES / `$2.19` risk): **+$0.13 to +$0.17** expected per trigger (taker-maker). At realistic scaled post-probation size (`200` contracts / `~$109.50` risk): **+$6.50 to +$8.50** per trigger (`+$3.00` under worst-case taker-taker).
+* **Executability numbers (live quotes as of Fri 2026-11-27):**
+  * **Leg ticker:** `Mar H25` (Fed March 2027/2026 +25bp cumulative hike contract — exact live Mar H25 book; front reference `Jan H25` `56/57`)
+  * **Side:** Conditional `BUY YES` (hawkish) or `BUY NO` (dovish); numbers below shown for `BUY YES` (`BUY NO` at `48c` ask = `5` contracts, `$2.40` + `$0.09` fee = `$2.49 ≤ $2.50`)
+  * **Live bid / ask:** `52c / 53c` (mid `52.5c`)
+  * **Spread:** `1c` (live entry gate: `≤ 2c` at `T+10m`)
+  * **Taker fee:** `ceil(0.07 × 4 × 0.53 × 0.47) = $0.07` = **1.75c/contract** entry (`$0.07` exit if forced taker)
+  * **Size at probationary cap (`max(2.5% book, $2.50)` = `$2.50` floor):** **4 contracts** (`4 × $0.53 = $2.12` max loss + `$0.07` entry fee = **$2.19 ≤ $2.50**; 5 contracts = `$2.65`, exceeds cap)
+  * **Net edge:** **+3.25c to +4.25c/contract** (primary taker-in / passive-exit route); **+1.50c/contract** (taker-taker stress case on +6.0c shift)
+  * **Execution route:** Taker limit order at live ask (`T+10m`, spread `≤ 2c`) → immediately post resting exit offer at `entry + 6c` (or `entry + 0.75 × residual_lag`) → cancel/cross at `T+4h` time-stop if unfilled.
+* **Pre-arm bar (triggers same-day thesis draft by Tue 2026-12-01):**
+  * Across the 3 untested backfill event-legs (`Nov 13 PPI Dec→Jan`, `Nov 18 Minutes Dec→Jan`, `Nov 18 Minutes Dec→Mar`):
+    1. `≥ 2 of 3` legs exhibit `|ΔP_ZQ| ≥ 4.0c` by `T+10m` with Kalshi pass-through `≤ 50%`;
+    2. Excess convergence `C_lag ≥ +4.0c` (`T+10m → T+4h`) on `≥ 2 of 3` legs with mean `C_lag ≥ +4.5c` (separating lag from `H-071` static low-beta);
+    3. `S-063` trade-tape confirms executable prints/quotes in `T+5m → T+15m` at effective spread `≤ 2c`.
+* **Sample size:** `N = 3` targeted backfill event-legs (plus any additional `|ΔZQ| ≥ 4c` Nov intraday shocks in `S-076`/`S-063` reported separately) + `N = 1` live forward catalyst (Dec 10 CPI `Jan→Mar`).
+* **Hard window end date:** **Tue 2026-12-01** (Stage 1 backfill gate; auto-reject if failed) / **Fri 2026-12-11** (Stage 2 live 24h post-CPI window).
+* **Verdict bar:**
+  * *CONFIRM:* Stage 1 pre-arm bar passes AND Dec 10 CPI triggers with realized net edge `≥ +2.0c/contract` (`C_lag ≥ +4.5c`).
+  * *INCONCLUSIVE:* Stage 1 passes, but Dec 10 CPI produces `|ΔP_ZQ_Mar| < 6.0c` (no qualifying shock — roll armed thesis to next Tier-1 macro print).
+  * *REJECT:* Stage 1 fails pre-arm bar (closes Dec 1, $0 risked), OR Dec 10 triggers and fails spread gate (`> 2c`) or yields `C_lag < +2.0c` / negative net P&L.
+
+---
+
+### Proposal 2: BTC Daily Ladder Pure-Vega IV-Rise — Delta-Neutral `±1σ` Wing Pair on Clean No-Move Windows (`|Δspot| < 0.5%`) (`M-09`, trade-track)
+
+* **Mechanism (who misprices and why — and separation from model error):**
+  * Digital option vega ($\partial \Phi(d_2)/\partial \sigma = -\phi(d_2)d_1/\sigma$) is maximized at `|z| = 1.0` (`±1σ` OTM strikes). At today's BTC `$60,123` and Deribit ATM IV `40.39%` (`1-day 1σ = 2.114% = $1,271`), a **+6 to +8 vol pt** jump in short-dated (1D–2D) Deribit IV increases the combined fair probability of finishing outside `±1σ` by **+6.5c to +8.7c** (+3.25c to +4.35c per wing).
+  * Why `|Δspot| < 0.5%` is structurally untested vs `H-110` (`|Δspot| < 2.5%`): At `40.4%` IV, a `2.5%` spot move is **1.18σ**, injecting 25–35c of delta noise that overwhelms a 3–4c vega signal. Restricting to `|Δspot| < 0.5%` (`≤ 0.24σ`) **and** trading a symmetric **`+1σ YES` + `-1σ NO`** binary strangle cancels first-order delta to **zero** (with positive gamma!), cleanly isolating pure vega.
+  * **Separating lag from model error & `e_btc_tail_daily = 6.93c` (`H-072`/`H-126`):** Because Kalshi daily tails can trade structurally rich to flat-vol Gaussian BS (due to retail longshot demand or Gaussian kurtosis error), we enforce **three guards**:
+    1. *Smile- and horizon-matched benchmark:* Price `±1σ` wings off **Deribit 1D–2D strike-matched IV / tight call-put digital spreads** (avoiding both flat-BS kurtosis bias and the Nov 26 horizon-mismatch error).
+    2. *Vega pass-through ratio:* Measure $\beta_{\text{IV}} = \Delta\sigma_{\text{Kalshi,}\pm 1\sigma} / \Delta\sigma_{\text{Deribit,1D}}$ on clean `|Δspot| < 0.5%` windows (excluding Sun→Mon weekend rolls so `M-09` never confounds `M-03`/`H-078`/`H-120`).
+    3. *Strict post-shock level gate:* Trade **only** if combined post-shock Kalshi asks sit **≥ 5.0c below** Deribit smile-adjusted combined fair (`Fair_pair - Ask_pair ≥ 5.0c`), ensuring we never buy into `e_btc_tail_daily` baseline richness.
+* **Counterparty:** Spot-anchored Kalshi `KXBTCD` retail sellers and passive ladder market makers who update quotes on spot ticks (`ΔS`) rather than live 1D Deribit options surface shifts (`Δσ_1D`), especially when scheduled macro event-variance rolls into the 24-hour expiry window while spot sits quiet.
+* **Why it survives:** Pricing 1D digital wings accurately requires real-time Deribit short-dated vol-surface ingestion, butterfly/smile adjustment, and event-variance calendar modeling — infrastructure that marginal Kalshi daily-ladder MMs do not run on low-cap retail strikes, while retail traders rarely check 1D Deribit IV when BTC spot is unchanged.
+* **Catalyst (within 1–4 weeks — dated + recurring):**
+  * *Stage 1 (Backfill gate, Nov 27 – Dec 1):* Re-slice the existing BTC daily ladder + Deribit 1D/nearest-expiry IV archive (from `H-110`) to `|Δspot| < 0.5%`, `ΔIV_1D ≥ +5.0 vol pts` (excluding Sun→Mon rolls).
+  * *Stage 2 (Live dated + recurring triggers, Dec 2 – Dec 15):* **Three scheduled Tier-1 macro event-vol roll-ins into the 24h expiry window inside 14 days** — **Dec 3→4 (Payrolls)**, **Dec 8→9 (FOMC)**, and **Dec 9→10 (Nov CPI)** — when 1D Deribit IV routinely steps up +6 to +12 vol pts independent of spot direction, plus any spontaneous weekday 6h–24h clean IV jump (`ΔIV_1D ≥ +5.0 vol pts`, `|Δspot| < 0.5%`).
+* **Exact leg and side:**
+  * **Symmetric `±1σ` binary strangle on `KXBTCD` (next-day 5:00 PM ET expiry), held to expiry** (zero exit spread, zero exit fee):
+    * Leg A: **BUY YES** on the nearest `+1σ` strike (at `$60,123` / `40.39%` IV → `$61,250` or `$61,500`, e.g., `KXBTCD-[YYMMDD]17-T61250`).
+    * Leg B: **BUY NO** on the nearest `-1σ` strike (`$58,750` or `$59,000`, e.g., `KXBTCD-[YYMMDD]17-T58750`, paying $1 if BTC finishes `< $58,750`).
+* **Economics (expected edge vs fees + spread; realistic sizing):**
+  * Pre-shock BS fair at `40.39%` IV: `15.7c` per wing (`31.5c` pair). After a `+7 vol pt` clean 1D IV jump (`47.4%` IV): fair rises to `19.55c` per wing (`39.1c` pair, `+7.6c` shift).
+  * Entering stale `15/17` wing books (combined ask `34.0c`, already absorbing full ask prices) and **holding ≤24h to 5:00 PM ET settlement** eliminates exit spread and exit fees entirely:
+    * Gross edge above asks = `39.1c - 34.0c` = **+5.1c/pair**.
+    * Total taker fees = `1.0c` per leg = **2.0c/pair** (`0c` settlement fee).
+    * **Net EV = +3.1c/pair** (`+1.55c/contract`, **+8.6% EV on risk in ≤24h**).
+  * *Dollar P&L:* At probationary cap (`6` pairs / `12` contracts / `$2.16` risk): **+$0.19** expected per trigger. At realistic post-probation size (`250` pairs / `$90` max loss): **+$7.75** per trigger (`+$23` to `+$39` across 3–5 monthly triggers).
+* **Executability numbers (illustrative BS-anchored book — live `KXBTCD` quotes not in today's briefing; `[LIVE BOOK PULL REQUIRED AT PRE-ARM]`):**
+  * **Leg tickers:** `KXBTCD-[YYMMDD]17-T61250` (`+1σ` YES) + `KXBTCD-[YYMMDD]17-T58750` (`-1σ` NO) — dynamically rolled to nearest `±1σ` (`S × e^{±σ_1d}`) on trigger day
+  * **Side:** `BUY YES` (`+1σ`) + `BUY NO` (`-1σ`)
+  * **Live bid / ask:** `[LIVE BOOK PULL REQUIRED]` — BS-anchored reference: `15c / 17c` per wing (`34c` combined ask; hard entry gate: wing spread `≤ 3c` and `Deribit_smile_fair_pair - Ask_pair ≥ 5.0c`)
+  * **Spread:** Assumed `2c` per wing (absorbed directly in ask price; `0c` exit spread via hold-to-expiry)
+  * **Taker fee:** `ceil(0.07 × 6 × 0.17 × 0.83) = $0.06` per leg = **1.00c/contract** (**2.00c/pair** total; `0c` exit fee)
+  * **Size at probationary cap (`
+---EXIT:0---
+===== STDERR =====
+truncated response: finishReasons=['MAX_TOKENS'] usage={'promptTokenCount': 1607, 'candidatesTokenCount': 4787, 'totalTokenCount': 34375, 'promptTokensDetails': [{'modality': 'TEXT', 'tokenCount': 1607}], 'candidatesTokensDetails': [{'modality': 'TEXT', 'tokenCount': 4787}], 'thoughtsTokenCount': 27981, 'serviceTier': 'standard'} extras={}
+
+===== REVISE PROMPT (Proposal 2 completion) =====
+REVISE the proposal below (it arrived TRUNCATED mid-sentence in its executability section — finishReason MAX_TOKENS). Complete ONLY the missing parts; do not rewrite what already arrived. Keep your answer SHORT (under 800 words) so it fits.
+
+PROPOSAL AS RECEIVED (Proposal 2: BTC Daily Ladder Pure-Vega IV-Rise — Delta-Neutral ±1σ Wing Pair on Clean No-Move Windows, |Δspot| < 0.5%, M-09, trade-track):
+- Mechanism: digital vega maximized at |z|=1.0 (±1σ OTM strikes). At BTC $60,123 / Deribit ATM IV 40.39% (1-day 1σ = 2.114% = $1,271), a +6 to +8 vol pt jump in 1D-2D Deribit IV lifts the combined fair probability of finishing outside ±1σ by +6.5c to +8.7c (+3.25c to +4.35c per wing). Restricting to |Δspot| < 0.5% (≤0.24σ) AND trading a symmetric +1σ YES + -1σ NO binary strangle cancels first-order delta to zero, isolating pure vega. Guards: (1) smile- and horizon-matched benchmark (Deribit 1D-2D strike-matched IV / tight call-put digital spreads); (2) vega pass-through ratio β_IV = Δσ_Kalshi,±1σ / Δσ_Deribit,1D on clean |Δspot| < 0.5% windows (excluding Sun→Mon rolls); (3) strict post-shock level gate: trade only if combined post-shock Kalshi asks sit ≥5.0c below Deribit smile-adjusted combined fair. Counterparty: spot-anchored Kalshi KXBTCD retail sellers and passive ladder MMs who update on spot ticks, not live 1D Deribit IV shifts. Why it survives: pricing 1D digital wings needs real-time Deribit short-dated vol-surface ingestion + smile adjustment + event-variance calendar modeling — infrastructure marginal Kalshi MMs do not run. Catalyst: Stage 1 backfill gate Nov 27-Dec 1 (re-slice H-110 archive to |Δspot| < 0.5%, ΔIV_1D ≥ +5.0 vol pts, excluding Sun→Mon rolls); Stage 2 live triggers Dec 2-15: three scheduled Tier-1 macro event-vol roll-ins (Dec 3→4 Payrolls, Dec 8→9 FOMC, Dec 9→10 Nov CPI) + any spontaneous weekday 6h-24h clean IV jump (ΔIV_1D ≥ +5.0 vol pts, |Δspot| < 0.5%). Exact legs: BUY YES nearest +1σ strike (e.g. KXBTCD-[YYMMDD]17-T61250) + BUY NO nearest -1σ strike (e.g. T58750), held to 5:00 PM ET expiry. Economics: pre-shock BS fair 15.7c/wing (31.5c pair); after +7 vol pt IV jump fair 19.55c/wing (39.1c pair, +7.6c shift). Entering stale 15/17 wing books (combined ask 34.0c), holding to settlement: gross edge +5.1c/pair, taker fees 2.0c/pair, net EV +3.1c/pair (+1.55c/contract). At probationary cap (6 pairs / 12 contracts / $2.16 risk): +$0.19 expected per trigger. Executability (BS-anchored, live book pull required at pre-arm): legs as above; live bid/ask NOT YET PULLED — reference 15c/17c per wing (34c combined ask; hard entry gate: wing spread ≤3c and Deribit_smile_fair_pair - Ask_pair ≥ 5.0c); spread assumed 2c/wing; taker fee 1.00c/contract (2.00c/pair); size at probationary cap: [TRUNCATED HERE].
+
+REPAIR LIST (each repair: PROBLEM / FIX / VERIFY):
+1. PROBLEM: Executability numbers are BS-anchored illustrations, not live quotes — the entry cannot pass the executability-first gates without a live book. FIX: state the exact live-book pull that must run before any entry (which tickers, which read time) and restate the size/net-edge numbers as CONDITIONAL on that pull (do not present 15/17 as executable). VERIFY: name the script/read that produces the live quotes.
+2. PROBLEM: The event-vol roll-in triggers (Dec 3→4, Dec 8→9, Dec 9→10) happen OVERNIGHT, but the KXBTCD daily ladder lists in the morning — the proposal never says WHEN the strangle is entered relative to the roll-in. FIX: state the entry timing precisely (e.g. at the morning listing read if the overnight IV step-up is already in the ladder's opening sigma, or intraday if the jump happens during the session) and which case each of the three dated triggers falls into. VERIFY: the backfill gate must score the roll-in case separately from the intraday-jump case.
+3. PROBLEM: Missing required pitch elements — no pre-arm bar, no sample size, no hard window end date, no verdict bar. FIX: add all four, with numbers (pre-arm bar: the evidence threshold triggering a same-day thesis draft; sample size: number of triggers; hard window end date; verdict bar: CONFIRM/REJECT thresholds on β_IV and realized net edge). VERIFY: each element is present with a number.
+
+Return ONLY the completed executability section (with the live-book pull specified), the entry-timing clarification, and the four missing elements. Do not restate the mechanism or economics.
+
+===== REVISE RESPONSE =====
+### Completed Executability Section (Continuation from Truncation)
+
+...size at probationary cap: **6 pairs (12 contracts total)** — **STRICTLY CONDITIONAL** on passing the pre-entry live-book pull below. The 15c/17c wing quotes (34c combined ask, $2.16 max risk, +3.1c/pair net EV) in the economics block are BS-anchored illustrations only and are **not executable quotes**.
+
+* **Required Pre-Entry Live-Book Pull (Executable Gate):** Before any order is placed, run `scripts/kxbtcd_vega_book_pull.py` (calling Kalshi `GET /trade-api/v2/markets/{ticker}/orderbook` + Deribit `public/get_book_summary_by_currency` and `public/get_ticker` for spot and 1D–2D strike-matched IV).
+  * **Tickers pulled:** The two `KXBTCD-[YYMMDD]17-T[strike]` contracts nearest `+1σ` (YES leg) and `-1σ` (NO leg) computed from live Deribit spot and 1D IV at read time.
+  * **Read times:** `09:05–09:15 ET` for scheduled morning-open roll-ins (or `07:45–08:10 ET` for pre-08:30 ET prints if the ladder is already listed); `T+0 to T+5 min` immediately upon alert firing for intraday IV jumps.
+* **Conditional Size & Net-Edge Gates:** Entry at 6 pairs (12 contracts; conditional max outlay `≤ $2.70` including `2.00c/pair` taker fees) is authorized **only if** the live pull confirms all four conditions simultaneously:
+  1. `Deribit_smile_fair_pair - Live_Combined_Ask ≥ 5.0c` (implying conditional net EV `≥ +3.0c/pair` / `≥ +1.5c/contract` after `2.00c/pair` taker fees);
+  2. Live bid-ask spread `≤ 3.0c` on each wing individually;
+  3. Resting ask depth `≥ 6 contracts` within `1.0c` of top-of-book ask on both legs;
+  4. Realized `|Δspot| < 0.5%` over the trigger lookback window.
+
+---
+
+### Entry-Timing Clarification (Roll-In vs. Intraday Triggers)
+
+Because `KXBTCD` daily ladders expire at 17:00 ET and open liquidity builds in the morning, triggers split into two distinct entry regimes:
+
+1. **Case A — Overnight Event-Vol Roll-Ins (Listing-Open Entry):** Entered at the **first liquid listing read** after the overnight Deribit 1D IV step-up, provided the opening Kalshi ladder still anchors to pre-event IV and clears the `≥ 5.0c` live-book gate.
+   * **Dec 8→9 (FOMC, 14:00 ET release on Dec 9):** **Case A — Morning Listing Read (`09:05–09:30 ET` on Dec 9).** FOMC sits ~5 hours ahead inside the same-day ladder, so the overnight 1D IV jump is already live in Deribit at the morning open.
+   * **Dec 3→4 (Payrolls, 08:30 ET on Dec 4) & Dec 9→10 (Nov CPI, 08:30 ET on Dec 10):** **Case A-Pre — Pre-Print Listing Read (`07:45–08:15 ET` on Day T, or Day T-1 post-listing read if the T+1 ladder opens prior afternoon).** Hard cutoff at **`08:20 ET`**; if the target expiry ladder does not list with live two-sided quotes before `08:20 ET`, **skip** (never enter after an 08:30 ET print into post-event vol crush).
+2. **Case B — Spontaneous Weekday Clean IV Jumps (Intraday Entry):** Entered **intraday** within `15 min` of a qualifying 6h–24h alert (`ΔIV_1D ≥ +5.0 vol pts`, `|Δspot| < 0.5%`) between **`09:30–15:30 ET`** (hard cutoff `15:30 ET` to preserve `≥ 90 min` to 17:00 ET settlement).
+
+* **Backfill Stratification (Verify):** The Stage 1 backfill gate (Nov 27–Dec 1) must score **Case A (overnight roll-ins at listing open)** and **Case B (intraday IV jumps)** as **separate strata** with independent `β_IV` and net-edge metrics. Only strata passing the pre-arm bar below advance to Stage 2.
+
+---
+
+### Missing Pitch Elements
+
+* **Pre-Arm Bar (Stage 1 → Same-Day Thesis Draft Trigger):** In the Nov 27–Dec 1 H-110 backfill re-slice (`|Δspot| < 0.5%`, `ΔIV_1D ≥ +5.0 vol pts`, excl. Sun→Mon), a stratum arms for Stage 2 only if it shows **`N ≥ 4` historical windows**, median pass-through **`β_IV ≤ 0.65`**, and stale-book edge **`Deribit_smile_fair_pair - Ask_pair ≥ +5.0c`** on **`≥ 60%`** of qualifying windows.
+* **Sample Size:** Minimum **`N = 5` live triggers** across Stage 2 (target `5–8` triggers: up to `3` scheduled Tier-1 macro roll-ins + `2–5` spontaneous intraday clean IV jumps; cap `1` strangle entry per expiry date).
+* **Hard Window End Date:** **December 15, 17:00 ET** (Stage 1 closes Dec 1 23:59 ET; Stage 2 live window runs Dec 2–Dec 15 and terminates automatically on Dec 15 regardless of trigger count).
+* **Verdict Bar:**
+  * **CONFIRM:** Across `N ≥ 5` live triggers, median **`β_IV ≤ 0.60`** AND realized mean net edge **`≥ +2.0c/pair`** (`≥ +1.0c/contract` after `2.00c/pair` taker fees) AND live entry edge `≥ +5.0c/pair` on `≥ 70%` of triggers.
+  * **REJECT:** Median **`β_IV > 0.75`**, OR realized mean net edge **`< +1.0c/pair`** after fees, OR **`< 3` executable live triggers** pass the live-book gate by Dec 15.
+  * *(Intermediate results — `0.60 < β_IV ≤ 0.75`, `+1.0c ≤ net edge < +2.0c/pair`, or `N = 3–4` — score INCONCLUSIVE and hold at probationary cap without scaling.)*
+---EXIT:0---
+===== STDERR =====
diff --git a/scanner/catalysts.md b/scanner/catalysts.md
index 7937bc2..41d3231 100644
--- a/scanner/catalysts.md
+++ b/scanner/catalysts.md
@@ -7,12 +7,12 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 
 ## Sports (auto)
 
-`catalysts.py` ran Nov 26 (sports section below from the Nov 26 pull — the /events feed reports 29 upcoming but lists 25; the tail is truncated).
+`catalysts.py` ran Nov 27 (sports section below from the Nov 27 pull — first run printed the NFL section; a re-run hit the known urllib IncompleteRead on /sports, so the operator pattern is curl + paste; the script still has no curl fallback).
 
-- NFL: Thanksgiving Thu Nov 26 (CHI@DET 18:00Z, PHI@DAL 21:30Z — GB@LAR 01:00Z already played); KC@BUF Fri Nov 27 01:20Z; DEN@PIT Fri Nov 27 20:00Z; Nov 29 slate (ATL@MIN, BAL@HOU, NO@CIN, NYG@IND, TEN@JAX, NYJ@MIA 18:00Z; NE@LAC 21:05Z; WAS@ARI, SEA@SF 21:25Z); LV@CLE Mon Nov 30 01:20Z; CAR@TB Tue Dec 1 01:15Z; KC@LAC Thu Dec 4 01:15Z; Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, MIA@DEN, GB@NO, LAC@TB, SF@NYG, WAS@TEN 18:00Z; PHI@ARI 21:05Z). Past games dropped (Nov 22 slate, MIN@SF Nov 23, CIN@WAS Nov 24, GB@LAR Nov 26 01:00Z).
+- NFL: DEN@PIT Fri Nov 27 20:00Z; Nov 29 slate (ATL@MIN, BAL@HOU, NO@CIN, NYG@IND, TEN@JAX, NYJ@MIA 18:00Z; NE@LAC 21:05Z; WAS@ARI, SEA@SF 21:25Z); LV@CLE Mon Nov 30 01:20Z; CAR@TB Tue Dec 1 01:15Z; KC@LAC Thu Dec 4 01:15Z; Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, MIA@DEN, GB@NO, LAC@TB, SF@NYG, WAS@TEN 18:00Z; PHI@ARI 21:05Z; BUF@NE, CAR@MIN 21:25Z); HOU@PIT Mon Dec 7 01:20Z; DAL@SEA Tue Dec 8 01:15Z. Past games dropped (Thanksgiving slate Nov 26, KC@BUF Nov 27 01:20Z).
   H-006 VERDICT LANDED Oct 27 (REJECTED). H-056 VERDICT LANDED Nov 10 (REJECTED — final panel injury n=24 mean |dev| 0.78c vs clean n=30 0.38c, gap 0.40c; both bars missed, sample bars met).
 - ATP Finals (Turin): 0 upcoming in the /events feed (final played Nov 22 — tournament over; tennis_clv.py ran Nov 24: no open KXATPMATCH/KXWTAMATCH markets, 0 credits). CORRECTION (carried): the Nov 7 note's "TB@CHI Mon Nov 9 17:20 PT" was WRONG — TB@CHI is not in the live /events feed at all; the game was BUF@MIN Mon Nov 9 17:15 PT. Note: catalysts.py only PRINTS the sports section — the operator pastes it into this file (it does not write catalysts.md itself). The urllib-vs-curl discrepancy persists (Odds API /odds 400s via urllib, 200 via curl) — drivers must use curl.
-- Tennis feed: H-001 VERDICT LANDED Nov 4: INCONCLUSIVE. tennis_clv.py NOT run Nov 25–26 — H-001 is closed and no live hypothesis consumes the tennis feed; the body's daily-run instruction is stale (saves 1 Odds API credit). No open KXATPMATCH/KXWTAMATCH markets per the Nov 24 check.
+- Tennis feed: H-001 VERDICT LANDED Nov 4: INCONCLUSIVE. tennis_clv.py ran Nov 27: no open KXATPMATCH/KXWTAMATCH markets, 0 credits spent — H-001 is closed and no live hypothesis consumes the tennis feed; the body's daily-run instruction is stale (saves 1 Odds API credit).
 - MLB postseason: SEASON OVER — Brewers beat Rays 4-1 in WS Game 5 Oct 28, winning the first World Series title in franchise history (series 4-1; G6/G7 not played). All WS windows closed — verdicts in the Oct 29 run (H-014 REJECTED; H-015/H-019/H-043 INCONCLUSIVE; H-032 REJECTED; H-038 REJECTED).
 - NBA 2026-27: regular season underway. 9-game slate Sat Nov 7 per the free /events feed (feed lists near-term games only — no full 4-week slate available from it). H-017 VERDICT LANDED Oct 27 (CONFIRMED on the metric, structural observation only). H-062 VERDICT LANDED Nov 10 (INCONCLUSIVE — final panel 90 legs, weighted mean |dev| 1.02c, 0 legs at ≥3.5c; the mean clears the ≥1.0c leg but the ≥3-legs-at-≥3.5c leg never fired in 90 legs, so no trade). H-065 VERDICT LANDED Nov 5 (REJECTED — Vinny direction: definitional identity, not a component-to-aggregate edge; 2 reads, 0 violations, identity held with margin on all 5 teams).
 
diff --git a/scanner/family_scoreboard.md b/scanner/family_scoreboard.md
index cb856cb..df0e0a1 100644
--- a/scanner/family_scoreboard.md
+++ b/scanner/family_scoreboard.md
@@ -17,9 +17,9 @@ Definitions, all from this same parse: TESTING = entries that entered TESTING (c
 | 1 | sums | 10 | 3 | 5 | 1 | 0 | 1 | 0 | 0 | 1 | 33% | dead |
 | 2 | cross-venue | 17 | 3 | 5 | 7 | 1 | 1 | 0 | 0 | 1 | 20% | live |
 | 3 | btc-vol | 24 | 2 | 5 | 8 | 0 | 7 | 2 | 0 | 1 | 13% | live |
-| 4 | fed-term-structure | 7 | 0 | 1 | 3 | 0 | 3 | 0 | 0 | 1 | 0% | live |
+| 4 | fed-term-structure | 9 | 0 | 1 | 3 | 0 | 5 | 0 | 0 | 1 | 0% | live |
 | 5 | cpi-ladder | 10 | 0 | 6 | 2 | 0 | 1 | 1 | 0 | 1 | 0% | live |
-| 6 | weather | 11 | 2 | 3 | 0 | 0 | 5 | 1 | 0 | 0 | 40% | live |
+| 6 | weather | 15 | 2 | 3 | 0 | 0 | 7 | 3 | 0 | 0 | 40% | live |
 | 7 | print-response | 8 | 0 | 0 | 2 | 2 | 2 | 2 | 0 | 0 | 0% | live |
 | 8 | component-to-aggregate | 4 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0% | live |
 | 9 | awards | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0% | live |
@@ -51,7 +51,7 @@ Mixed, live. H-072 CONFIRMED on the literal bar but sign-split (2 weekend compre
 
 Graduated theses: T-017.
 
-### fed-term-structure (7 entries; members: H-020, H-033, H-071, H-080, H-101, H-112, H-114)
+### fed-term-structure (9 entries; members: H-020, H-033, H-071, H-080, H-101, H-112, H-114, H-116, H-123)
 
 Jan over-moved on the print (H-071 beta 2.38, reject direction); the H0 tail leg was fairly priced once the fresh ZQ close landed (H-080 gate). The Dec legs' tail (H26) absorbs the missing 10c. Term-structure tests need fresh ZQ closes, not stale FedWatch rows.
 
@@ -63,7 +63,7 @@ The ladder tracks the nowcast within noise (H-045/H-052: between bars, and the p
 
 Graduated theses: T-018.
 
-### weather (11 entries; members: H-004, H-044, H-046, H-060, H-079, H-100, H-103, H-105, H-111, H-113, H-121)
+### weather (15 entries; members: H-004, H-044, H-046, H-060, H-079, H-100, H-103, H-105, H-111, H-113, H-117, H-119, H-121, H-122, H-124)
 
 Model-sensitive, not tradeable as a bias. H-004's +1.66F warmth gap is mostly NWS underforecasting (H-046: the ladder beats NWS by 1.05F MAE); width tracks the ensemble (H-044/H-079). Any weather trade needs a skill read against actuals first.
 
@@ -107,12 +107,6 @@ Kalshi tracks the sportsbook consensus within ~1c on average (H-062: mean 1.02c,
 
 Dead as a level trade. Gaps whipsaw (H-067: -16.2c to +10.1c to +0.2c) and the venues move in opposite directions (H-073 sign agreement 1/4); the futures moves were positioning unwinds (S-043 COT), not information. A gap needs a persistence bar AND a sign-agreement check, and must never be scored against a stale benchmark (H-053).
 
-## Unclassified entries
-
-These entries matched no keyword rule and no override — add an override in `family_scoreboard.py` OVERRIDES:
-
-H-116, H-117, H-119, H-122, H-123, H-124
-
 ## Method
 
 Classification: keyword rules in `family_scoreboard.py` RULES (checked in order against the entry title plus its Hypothesis line), OVERRIDES for entries the rules miss. A thesis counts as graduated only on an explicit 'Tracking hypothesis' or 'Graduation package' line in `scanner/theses.md` — T-016 does not count for H-069 (the thesis came first; H-069 is its standing test). Graduated theses: H-033→T-013, H-039→T-015, H-042→T-014, H-072→T-017, H-092→T-018. Graduation measures the pipeline reaching a draft, not a trade — arm status lives in theses.md, not here.
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index e161735..0db7aed 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -111,6 +111,18 @@ OVERRIDES = {
                               # text has no "weather" keyword (temp ladders)
     "H-114": "fed-term-structure",  # M-05 cross-tenor transmission lag;
                               # keyword rule would catch "zq" -> level-gap
+    "H-116": "fed-term-structure",  # Jan H25 crash-day beta; title has no
+                              # term-structure keyword (Jan vs Dec legs)
+    "H-117": "weather",       # ASOS-vs-NWS residual lead; title/hypothesis
+                              # text has no "weather" keyword (temp ladders)
+    "H-119": "weather",       # Modal-bracket fade on H-117 cold-trigger
+                              # days; temp-ladder trade, no "weather" keyword
+    "H-122": "weather",       # LAX ASOS residual lead; temp-ladder trade,
+                              # no "weather" keyword in title/hypothesis
+    "H-123": "fed-term-structure",  # FOMC decision-day Jan-leg lag;
+                              # term-structure lag on the decision itself
+    "H-124": "weather",       # T-1 nocturnal-max / 24h CLI wedge;
+                              # temp-ladder trade, no "weather" keyword
 }
 
 # Families closed by Vinny's direction regardless of their mechanical
diff --git a/scanner/h119_morning_read.py b/scanner/h119_morning_read.py
new file mode 100644
index 0000000..1f6eedb
--- /dev/null
+++ b/scanner/h119_morning_read.py
@@ -0,0 +1,296 @@
+#!/usr/bin/env python3
+"""h119_morning_read.py — 09:00 PT T+10m read for H-119 (modal-bracket fade).
+
+(a) pulls the 16:51Z METARs (KLGA/KMIA :51, KMDW :53) + NWS hourly 16:00Z
+    grids and computes R_mid = T_ASOS - T_NWS_hourly per station (the H-117
+    construction); (b) on a cold trigger (R <= -2F) reads the modal bracket's
+    NO ask from the Kalshi prod client at T+10m (NO ask = 100 - YES bid; the
+    modal bracket is the bracket containing the NWS 16:00Z hourly temp,
+    e.g. NWS 76F -> B75.5); (c) appends to results/h119_modal_fade.jsonl.
+
+Shared helpers (fetch_asos_day, nws_hourly_temp_f, r_mid, modal_bracket,
+morning_max_f, parse_1xxxx_f) are the H-117/H-100/H-113/H-121 code path —
+the daily panel reads import them from here.
+
+Run at ~09:00 PT (16:51Z METARs exist from 08:51 PT). A late run still
+records the actual read time and flags how late vs the T+10m target it is.
+Kalshi reads via live_trade.client() (PROD), paced >=2s; any HTTP 429 aborts
+remaining Kalshi calls immediately. Never places orders.
+"""
+import csv
+import io
+import json
+import math
+import re
+import sys
+import time
+import urllib.request
+from datetime import datetime, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+BASE = Path(__file__).resolve().parent
+sys.path.insert(0, str(BASE))
+from live_trade import client as prod_client  # noqa: E402
+
+ET = ZoneInfo("America/New_York")
+PT = ZoneInfo("America/Los_Angeles")
+NWS = "https://api.weather.gov"
+IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
+
+# station -> (ASOS id, NWS grid, UTC offset hours in Nov, hourly METAR minute)
+STATIONS = {
+    "NYC": ("KLGA", "OKX/34,45", -5, 51),
+    "CHI": ("KMDW", "LOT/72,69", -6, 53),
+    "MIA": ("KMIA", "MFL/106,51", -5, 53),
+    "LAX": ("KLAX", "LOX/148,41", -8, 53),
+}
+# H-119 trades NYC / MIA / CHI only (LAX is validation-only in H-117).
+H119_STATIONS = ("NYC", "CHI", "MIA")
+TRIGGER_F = -2.0
+PACE_S = 2.0
+
+
+def get_json(url, timeout=30, attempts=3):
+    last = None
+    for i in range(attempts):
+        try:
+            req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
+            with urllib.request.urlopen(req, timeout=timeout) as r:
+                return json.loads(r.read().decode())
+        except Exception as e:  # noqa: BLE001
+            last = e
+            time.sleep(1.0 * (i + 1))
+    raise RuntimeError(f"GET {url} failed after {attempts} attempts ({type(last).__name__}: {last})")
+
+
+def fetch_asos_day(station, date_iso):
+    """All ASOS obs (tmpf + raw METAR) for a UTC date. Returns a list of dicts
+    with keys valid (datetime UTC), tmpf (float|None), metar (str)."""
+    y, m, d = (int(x) for x in date_iso.split("-"))
+    q = ("station=%s&data=tmpf&data=metar&year1=%d&month1=%d&day1=%d"
+         "&year2=%d&month2=%d&day2=%d&tz=Etc%%2FUTC&format=onlycomma"
+         "&latlon=no&elev=no&missing=empty&trace=empty&direct=no"
+         "&report_type=3&report_type=4" % (station, y, m, d, y, m, d))
+    req = urllib.request.Request(IEM + "?" + q, headers={"User-Agent": "kalshi-lab/1.0"})
+    with urllib.request.urlopen(req, timeout=60) as r:
+        text = r.read().decode()
+    rows = []
+    for row in csv.DictReader(io.StringIO(text)):
+        valid = row.get("valid", "")
+        try:
+            dt = datetime.strptime(valid, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
+        except ValueError:
+            continue
+        tmpf = row.get("tmpf", "")
+        rows.append({"valid": dt, "tmpf": float(tmpf) if tmpf not in ("", "M") else None,
+                     "metar": row.get("metar", "")})
+    rows.sort(key=lambda r: r["valid"])
+    return rows
+
+
+def hourly_obs(rows, minute):
+    """Hourly METARs only (the :51/:53 proxy used by H-100/H-121)."""
+    return [r for r in rows if r["valid"].minute == minute and r["tmpf"] is not None]
+
+
+def obs_at(rows, date_iso, hhmm_utc, minute=None):
+    """The hourly METAR valid at HH:MM UTC on date_iso (hourly obs are issued
+    at :51/:53 of the previous hour, so take the latest hourly obs at or
+    before HH:MM). Falls back to any obs if no hourly obs exists."""
+    y, mo, d = (int(x) for x in date_iso.split("-"))
+    h, m = (int(x) for x in hhmm_utc.split(":"))
+    target = datetime(y, mo, d, h, m, tzinfo=timezone.utc)
+    pool = [r for r in rows if r["valid"] <= target and r["tmpf"] is not None]
+    if minute is not None:
+        hourly = [r for r in pool if r["valid"].minute == minute]
+        if hourly:
+            return hourly[-1]
+    return pool[-1] if pool else None
+
+
+def nws_hourly_temp_f(grid, date_iso, hour_utc=16):
+    """NWS hourly-grid temperature (F) for the period starting hour_utc UTC."""
+    fc = get_json(f"{NWS}/gridpoints/{grid}/forecast/hourly")
+    for p in fc.get("properties", {}).get("periods", []):
+        start = p.get("startTime", "")
+        if start.startswith(f"{date_iso}T{hour_utc:02d}:00"):
+            return p.get("temperature")
+    return None
+
+
+def modal_bracket(nws_temp_f):
+    """Bracket containing the NWS hourly temp, e.g. 76F -> 'B75.5'."""
+    return f"B{int(math.floor(nws_temp_f)) - 0.5:.1f}"
+
+
+def below_bracket(modal):
+    n = float(modal[1:]) - 1.0
+    return f"B{n:.1f}"
+
+
+def r_mid(asos_f, nws_f):
+    return None if asos_f is None or nws_f is None else round(asos_f - nws_f, 1)
+
+
+def fetch_hfmetar_5min(station, date_iso):
+    """5-minute HFMETAR obs (IEM report_type=1) for a UTC date.
+
+    Returns [(valid_utc, temp_f)] parsed from the RMK T-group — the tmpf
+    column is blank on HFMETAR rows, so the temperature comes from the
+    METAR text (T-group tenths of deg C, e.g. T02100010 = +21.0C).
+    Proven fetchable 2026-11-27 for KLGA/KMDW/KMIA/KLAX (~200 obs/day each).
+    CAVEAT (verified same day): the raw 5-min max is noise-inflated — KLAX
+    read 21.0C (69.8F) at 08:00-08:35Z while the bracketing routine METARs
+    read 17C (63F); a 4C drop in 53 min is a sensor-artifact window, not
+    weather. Do NOT take a bare 5-min max as the overnight max: cross-check
+    against the routine hourly METARs and flag windows where HF deviates
+    >2F from the bracketing routine obs before trusting a 5-min extreme.
+    """
+    y, m, d = (int(x) for x in date_is
```


## Review

1. **BLOCKERs:** None in the visible diff.

2. **MINORs:**
   - `scanner/h119_morning_read.py`: `fetch_asos_day` calls `urllib.request.urlopen` directly without the retry/backoff loop used in `get_json`, so transient IEM timeouts will fail immediately.
   - **PONYTAIL:** None in the visible diff.

3. **Cannot judge from the diff alone:**
   - `scanner/h119_morning_read.py` is truncated at line 150 (`y, m, d = (int(x) for x in date_is`), leaving lines 151–296 unreviewed—including `morning_max_f`, `parse_1xxxx_f`, Kalshi prod client calls, 429 abort handling, `NO ask = 100 - YES bid` calculation, and JSONL output.

VERDICT: MINOR
