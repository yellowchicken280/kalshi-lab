# 2026-11-28 brainstorm triage (gemini-4-hydrogen, thinking low)

## Prompt

```
Red-team these candidate prediction-market hypotheses. Assume the market is efficient and each apparent dislocation is most likely the proposer's model error — argue that side first. For each, score 1-5 on: (a) mechanism plausibility — is the mispricing story real, who is on the wrong side and why; (b) falsifiability — can the proposed test actually kill it; (c) novelty vs the existing ledger (no dupes); (d) expected edge per unit of collection effort; (e) viability — is this a real edge we could profit from after fees, with a counterparty who persistently pays and a reason the edge survives; (f) meatiness — capacity and expected dollars at a 5%-of-portfolio position, and a catalyst close enough to trade; (g) executability — can this actually be traded at the named leg, spread, and fee, or is it a structural observation only.
Rank them best-first with one-line reasons and name the TWO strongest.

Context (2026-11-28): top LIVE families — cross-venue (20% confirm), btc-vol (12%), weather (40%), fed-term-structure, cpi-ladder, print-response, sports. Dead families (no pitch slots): sums, definitional identities, attention, level gaps as a level trade, lottery tails, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, fundamentals (fundraising), weather warmth bias, cross-venue gaps without a settlement screen, weather width vs model-average (M-07), cross-venue drift gaps (M-08). The 5-day weekend split is REJECTED on BTC and ETH (H-093/H-099, Nov 24); the ETH daily weekend split is REJECTED (H-094). H-106 CONFIRMED the Deribit 08:00 UTC expiry vs Kalshi 17:00 ET close is a real basis risk (mean gap 42.5pp); H-108 INCONCLUSIVE as a control (horizon ratio drifted). The anomaly screen's two FLAGs today are re-prints of closed panels (H-076 -73.7% Nov 13, H-071 beta 0.67 Nov 20) — stale, not new data. The pair screen is quiet (max net edge -2c, no FLAG). Dec CPI ladder live today: T0.0 45.5c, T0.1 25.5c, T0.2 13.5c, T0.3 7.5c (mu ~-0.02%, sigma ~0.185); the Dec nowcast is not live until ~Dec 1.

PITCH 1 — Friday noon-close BTC ladder vol read (trade-track, btc-vol / M-09).
Mechanism: the lab's daily-fit driver fits the Friday 17:00 slot, which is the coarse 5-day ladder ($500 steps); the fine-step Friday ladder closes at NOON ($100 steps, 188 markets — learnings 2026-11-20). Its sigma vs the Deribit IV time-scaled to the noon close is a clean Friday read the lab has never taken — every Friday "daily" read so far was a 5-day-ladder fit. If the noon ladder compresses on Fridays like the daily ladder compresses on weekends (M-03), the T-017 construction applies at noon.
Counterparty: Friday-morning makers quoting the noon ladder off Thursday's close/realized vol, not the live Deribit IV. Why-it-survives: nobody fits the noon-close ladder separately — the lab's own driver conflated it with the 5-day ladder for weeks; the noon expiry is a different book from the 17:00 close.
Economics: upper near-strike NO leg ~13c (Nov 8 T-017 precedent), spread ~1c, fee ~1c → net ~+5c if compression ≥20% with a tail leg ≥5c rich; ~19 contracts at the probationary cap (~$2.47 max loss) ≈ +$0.95 per qualifying Friday; 3 Fridays in window.
Trade shape: leg KXBTCD-26DEC0412 / 26DEC1112 / 26DEC1812 upper near-strike NO (ticker at the read); BUY NO; spread ~1c; fee ~1c; size ~19; route marketable via CA egress.
Catalyst: Fri Dec 4 noon close (payrolls day — scored as a print-day read, separate regime), Dec 11, Dec 18 noon closes. Hard window Dec 4–18, verdict Dec 19. Verdict bar: CONFIRM if ≥2 of 3 noon closes compress ≥20% with a tail leg ≥5c rich; REJECT if all 3 track within ±10%. Sample: 3 noon closes. Pre-arm bar: 2 noon closes compressing ≥20% → same-day thesis draft + bayes_arm + red-team.

PITCH 2 — Warm-trigger above-bracket YES (trade-track, weather / H-117 generalization).
Mechanism: H-117's residual lead, warm side — on warm-trigger days (ASOS ≥2°F above the NWS hourly grid at 11:00–13:00 LST), the ladder's "above" bracket stays anchored to the stale morning NWS high; H-122 showed the LAX warm trigger's above-bracket B82.5 quotable at 35/36 (1c spread, Nov 26). H-125 covers only the cold side; the warm side is the untested mirror.
Counterparty: temp-ladder makers quoting off the NWS forecast grid, not live ASOS obs (same as H-117/H-125). Why-it-survives: same as H-117 — two feeds, makers key off the forecast.
Economics: BUY YES on the above-bracket at ~36c ask (LAX Nov 26 precedent: 35/36, 1c spread); fee ~1.6c; if the warm residual (+7.0°F at LAX) shifts the true prob to ~50%+, gross edge ~+10–14c, net ~+8–12c; ~6 contracts at the probationary cap (~$2.16 max loss) ≈ +$0.50–0.70 per trigger day; ~2–3 warm-trigger days expected in the window.
Trade shape: the above-bracket at T+10m (ticker = the day's above-bracket, e.g. KXHIGHLAX-...-B82.5); BUY YES; spread ~1c (LAX) to 6c (thin stations — enter only if spread ≤3c); fee ~1.6c; size ~6; route marketable via CA egress.
Catalyst: recurring H-117 warm-trigger days. Hard window Nov 29–Dec 16, verdict Dec 16. Verdict bar: CONFIRM if the above-bracket YES markout at T+3h is ≥+5c on ≥2 of 3 warm-trigger days; REJECT if ≤0c mean. Sample: ≥3 warm-trigger days. Pre-arm bar: 2 warm-trigger days marking out ≥+5c → same-day thesis draft + bayes_arm + red-team.

PITCH 3 — NFL in-game QB-injury fade (trade-track, sports; covers the uncovered Nov 29 / Dec 6 NFL slate catalyst).
Mechanism: when a starting QB exits mid-game, the sportsbook consensus reprices within seconds on the injury news (ESPN API, keyless, S-008/S-018 ACTIVE), while Kalshi's in-game game-winner book reprices on the scoreboard/slow retail flow — a 60–120s window where the injured team's YES is stale-high. The lab's sports rule (learnings): an edge needs a trigger the books do not price (in-game injury) — pre-game injury headlines are already priced (H-056 REJECTED, 0.40c gap); the in-game exit is the untested slot.
Counterparty: recreational in-game bettors on Kalshi pricing the pre-injury line + the score. Why-it-survives: the consensus and the Kalshi book are different systems; Kalshi's in-game book is thin and retail; nobody wires the ESPN injury feed into a Kalshi in-game screen.
Economics: game legs ~40–60c pre-game, 1c spread (Dec 7 DAL@SEA: SEA YES 71/72 today); in-game spread assumed 2–4c (verify on first trigger — flagged assumption). A QB exit typically moves the consensus 8–15c; capturing half = ~5–7c gross, net ~+2–4c after ~1.7c fee + spread; ~5 contracts at the probationary cap (~$2.50 max loss) ≈ +$0.10–0.20 per injury game. Honest: thin dollars; the edge is the recurring trigger rate across the season. Cost: Odds API live odds cost credits (~1 credit per /odds call — only on injury news, not polled).
Trade shape: the injured team's opponent YES (ticker KXNFLGAME-YYMMMDDXXX-OPP); BUY YES at the pre-injury ask within 60s of the ESPN injury flag; spread 2–4c (verify); fee ~1.7c; size ~5; route marketable via CA egress.
Catalyst: Nov 29 + Dec 6 slates. Hard window Nov 29–Dec 7, verdict Dec 8. Verdict bar: CONFIRM if ≥2 injury games show ≥5c executable edge at the 60s read; REJECT if 0 injury games occur or the edge is ≤0c on all triggers. Sample: ≥2 QB-injury games (base-rate risk: if <2 occur, INCONCLUSIVE on sample, not on mechanism). Pre-arm bar: 1 injury game with ≥5c executable edge → thesis draft + bayes_arm + red-team.

PITCH 4 — ETH clean-day IV-response (validation-track, adjudicates H-089/H-110; M-09 ETH generalization).
Mechanism: H-089/H-110 test whether the BTC daily ladder under-responds to IV moves on clean days; H-094 showed the ETH daily ladder tracks Deribit on weekdays (weekend split rejected), so the ETH book may track IV moves too — or it may share BTC's sticky quoting. The test decides whether the IV-response lag generalizes across assets. (Not the weekend split — that is REJECTED for ETH.)
Counterparty: n/a (validation-track). Why-it-survives: n/a.
Economics: n/a — promotion bar is the trade path: on promotion, BUY YES on the 1.0–1.5σ OTM wing at the 10:00 ET read, same shape as H-110 (~+5c net floor).
Catalyst: clean IV-move days Nov 29–Dec 13. Hard window Nov 29–Dec 13, verdict Dec 14. Verdict bar: CONFIRM (promote to trade-track) if across n ≥ 5 clean IV-move days (ETH Deribit IV moves ≥5pp or ≥4% rel with |spot| <1%): mean R = Δσ_Kalshi/Δσ_Deribit < 0.70 AND simulated wing execution ≥ +5.0c net; REJECT if R ≥ 0.85 or mean net edge < +5.0c. Sample: n ≥ 5 clean days. Pre-arm bar: on promotion criteria met → thesis draft + bayes_arm + red-team (same as H-110).

PITCH 5 — SOFR-ZQ spread signal test (validation-track, adjudicates H-096/H-127).
Mechanism: S-081 (trial day-1 today) found SOFR futures imply a Dec post-meeting rate 5.6bp above ZQ (the SOFR-EFFR spread) and the naive Jan construction breaks (225% vs 85% — the 4-day post window + spread). If the SOFR-ZQ spread is a stable term premium, the Kalshi legs should track ZQ, not SOFR; if the spread moves on prints, the legs may follow the SOFR move. The test scores the Dec/Jan legs' print-window moves against BOTH benchmarks on the Dec 4 payrolls + Dec 10 CPI prints.
Counterparty: n/a (validation-track). Why-it-survives: n/a.
Economics: n/a — decides whether S-081 is a usable cross-check for H-096's pre-arm bar (which fires on |Δp_ZQ,Jan| ≥8pp).
Catalyst: payrolls Dec 4, CPI Dec 10. Hard window Nov 29–Dec 11, verdict Dec 12. Verdict bar: CONFIRM (SOFR is a usable cross-check) if the spread-adjusted SOFR construction reproduces the ZQ-implied Jan move within 2pp on both prints AND the leg tracks the ZQ move within 2c; REJECT if the SOFR construction cannot be stabilized (spread moves >5bp print-to-print) or the leg follows SOFR, not ZQ. Sample: 2 prints × 2 tenors. Stage-1 (due Dec 3): the spread-adjusted construction — if it cannot be built, the entry closes INCONCLUSIVE on method, not on the signal. Pre-arm bar: n/a (validation-track; adjudicates H-096/H-127).

```

## Response

### Red-Team Evaluation

#### PITCH 2 — Warm-trigger above-bracket YES (trade-track, weather / H-117 generalization)
* **Efficient-Market / Model-Error Case:** Extrapolating a single-station, single-day anecdote (LAX Nov 26, B82.5 at 35/36) to a general warm-side mirror assumes 11:00–13:00 LST ASOS readings ≥2°F above the NWS hourly grid linearly raise the daily max. In reality, afternoon sea breezes (especially at LAX), cloud cover, or frontal passages can cap the high, and the NWS daily-high forecast may already price afternoon heating while the hourly curve is noisy. Furthermore, thin-station spreads (up to 6c) and adverse selection at T+10m could erase the theoretical +8–12c net edge.
* **Scores:**
  * (a) Mechanism plausibility: **4/5** — Weather is a 40%-confirming LIVE family; the NWS-forecast vs. live-ASOS lag is already proven on the cold side (H-117/H-125).
  * (b) Falsifiability: **4/5** — Clear verdict bar (T+3h markout ≥+5c on ≥2 of 3 warm-trigger days vs. ≤0c mean).
  * (c) Novelty: **3/5** — Incremental warm-side mirror of H-117/H-125, not a dupe, but low conceptual novelty.
  * (d) Edge / collection effort: **4/5** — Reuses existing H-117/H-125 pipeline for +8–12c net edge.
  * (e) Viability: **4/5** — Persistent two-feed counterparty (makers keying off NWS grid); survives fees (1.6c) if spread ≤3c.
  * (f) Meatiness: **3/5** — 2–3 triggers in Nov 29–Dec 16 window; ~$0.50–0.70 at probationary cap; capacity limited on non-LAX stations.
  * (g) Executability: **4/5** — Named leg, spread ≤3c filter, 1.6c fee, marketable via CA egress.

---

#### PITCH 1 — Friday noon-close BTC ladder vol read (trade-track, btc-vol / M-09)
* **Efficient-Market / Model-Error Case:** Assuming makers conflate the Friday 12:00 ET ($100-step) ladder with the 17:00 ET 5-day ($500-step) ladder just because the lab's driver did is a classic projection error. Efficient makers likely quote the noon book off live Deribit IV plus intraday-vol weighting (excluding US afternoon hours). Scaling Deribit's 08:00 UTC expiry to 12:00 ET also introduces unmodeled basis risk (H-106), and Dec 4 is payrolls day—contaminating 1 of the 3 Fridays.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Plausible that the noon book is quoted differently, and M-03 showed weekend compression, though "quoting off Thursday's realized vol" is a strong assumption.
  * (b) Falsifiability: **4/5** — Clear bar (≥2 of 3 noon closes compress ≥20% with tail ≥5c rich vs. ±10%), though Dec 4 payrolls leaves only 2 clean Fridays.
  * (c) Novelty: **4/5** — Cleanly isolates a 188-market book the lab never tested separately.
  * (d) Edge / collection effort: **3/5** — Low effort on existing BTC-vol pipeline, but only 3 events in window.
  * (e) Viability: **3/5** — +5c net after 1c spread + 1c fee is viable if compression holds, subject to H-106 basis risk.
  * (f) Meatiness: **2/5** — ~$0.95/Friday at probationary cap; once-a-week frequency limits 5%-of-portfolio dollars.
  * (g) Executability: **4/5** — Named leg (`KXBTCD-...12` upper near-strike NO), ~1c spread, ~1c fee, marketable via CA egress.

---

#### PITCH 4 — ETH clean-day IV-response (validation-track, adjudicates H-089/H-110)
* **Efficient-Market / Model-Error Case:** Kalshi's ETH daily ladder is thinner than BTC's. An apparent `R = Δσ_Kalshi/Δσ_Deribit < 0.70` can easily arise from midpoint-fit noise across wide spreads or Kalshi makers pricing realized intraday vol rather than Deribit's 08:00 UTC IV. Since H-094 already showed ETH daily ladders track Deribit on weekdays, the null (`R ≥ 0.85`) is the strong prior.
* **Scores:**
  * (a) Mechanism plausibility: **3/5** — Logical cross-asset check of H-089/H-110, though H-094 weekday tracking argues against a lag.
  * (b) Falsifiability: **4/5** — Quantitative bar (`n ≥ 5` clean days, `R < 0.70` AND simulated wing ≥+5.0c net).
  * (c) Novelty: **3/5** — Asset generalization (BTC → ETH).
  * (d) Edge / collection effort: **2/5** — Validation-track only; waiting for 5 clean IV-move days (IV ≥5pp, |spot| <1%) may drag.
  * (e) Viability: **2/5** — Unproven; thinner ETH books make simulated +5.0c wing execution harder to realize live.
  * (f) Meatiness: **2/5** — Validation-track, no immediate tradeable dollars.
  * (g) Executability: **3/5** — Promotion path (1.0–1.5σ OTM wing) is defined, but ETH wing spreads are unverified.

---

#### PITCH 5 — SOFR-ZQ spread signal test (validation-track, adjudicates H-096/H-127)
* **Efficient-Market / Model-Error Case:** Treating the SOFR-ZQ spread as a stable term premium across the Dec/Jan turn is likely a model error. Year-end/quarter-end repo and liquidity effects routinely cause SOFR-EFFR spreads to jump, meaning SOFR adds basis noise rather than signal. Because Kalshi's Fed-term-structure legs settle on EFFR/FOMC target, they *should* track ZQ, making SOFR an inferior proxy.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** — Using noisy year-end SOFR to cross-check ZQ (the direct EFFR benchmark) is backwards.
  * (b) Falsifiability: **4/5** — Clear Stage-1 gate (Dec 3) and Dec 4 / Dec 10 print tests.
  * (c) Novelty: **3/5** — Plumbing/benchmark check for S-081, not an alpha hypothesis.
  * (d) Edge / collection effort: **2/5** — Validation-track only; no standalone edge.
  * (e) Viability: **2/5** — High risk of closing INCONCLUSIVE at Stage-1 due to year-end SOFR turn noise.
  * (f) Meatiness: **2/5** — Validation-track, no direct trade.
  * (g) Executability: **3/5** — Straightforward data collection on Dec 4 / Dec 10 prints.

---

#### PITCH 3 — NFL in-game QB-injury fade (trade-track, sports)
* **Efficient-Market / Model-Error Case:** Automated sports makers quote in-game Kalshi books off live play-by-play and sportsbook APIs faster than an ESPN injury-API polling loop. By the time a 60s order hits, sharp makers have pulled quotes—leaving either empty books, blown-out spreads (far wider than the *assumed* 2–4c), or adverse selection on minor injuries where the QB returns.
* **Scores:**
  * (a) Mechanism plausibility: **2/5** — Pre-game injury edge is already rejected (H-056); in-game makers are faster than ESPN API polling.
  * (b) Falsifiability: **2/5** — High base-rate risk of 0–1 starting QB injuries across two slates (defaults to INCONCLUSIVE).
  * (c) Novelty: **4/5** — Distinct from pre-game H-056.
  * (d) Edge / collection effort: **1/5** — High engineering/API effort for ~$0.10–0.20 per trigger.
  * (e) Viability: **2/5** — +2–4c net vanishes if in-game spreads widen >4c on injury news.
  * (f) Meatiness: **1/5** — Tiny expected dollars, rare catalyst, thin in-game retail capacity.
  * (g) Executability: **2/5** — Unverified in-game spread during injury halts; high stale-quote mirage risk.

---

### Ranking (Best-First)
1. **PITCH 2 (Warm-trigger above-bracket YES)** — Highest edge-per-effort in a 40%-confirming LIVE family, leveraging a proven two-feed NWS-vs-ASOS lag.
2. **PITCH 1 (Friday noon-close BTC ladder vol read)** — Cleanest novel structural discovery ($100-step noon book vs. 5-day $500-step book) with tight 1c spreads and immediate Dec 4–18 catalysts.
3. **PITCH 4 (ETH clean-day IV-response)** — Clean falsifiable validation test for H-089/H-110, but no immediate trade and thinner ETH books.
4. **PITCH 5 (SOFR-ZQ spread signal test)** — Useful plumbing check for H-096/H-127, but Dec/Jan SOFR turn-effect noise risks a Stage-1 inconclusive close.
5. **PITCH 3 (NFL in-game QB-injury fade)** — Weakest: tiny expected dollars (~$0.10–0.20/trigger), high base-rate risk of 0–1 triggers, and unverified in-game spreads.

**TWO STRONGEST:** **Pitch 2** and **Pitch 1**.
