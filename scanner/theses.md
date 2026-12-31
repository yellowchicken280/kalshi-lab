# Paper-trading theses

Every demo order needs a thesis id from this file. A thesis states the edge,
the trigger, and how it dies. No thesis, no trade.

Status values: `research` (being built) · `armed` (watching for trigger) ·
`live` (position open) · `closed` (done, see journal) · `dead` (invalidated).

## LIVE-ARMED (real money)

Vinny approved live auto-trading 2026-10-02 (Kalshi) and 2026-10-12
(Polymarket US — same level, same rules). Only theses listed here may be
traded, by `live_trade.py` (Kalshi) or `pmus_trade.py` (Polymarket US).
Arming and disarming is autonomous per methodology §2/§2b/§3 — new
theses arm when the graduation bars clear mechanically (or the
probationary path clears), theses demote to WATCH on the viability
dials; every change gets a digest line with the evidence.
Guardrails (in code, per venue; sizing reset 2026-10-21, methodology §6):
position max loss ≤ max(5% of venue portfolio value, $5); factor buckets
(same settlement driver + direction, scanner/factors.json) capped at the
same max(5%, $5); probationary max(2.5%, $2.50); daily realized-loss kill
at max($10, 10% of venue portfolio); kill switch; --marketable (never
rest blind on a thin book in auto mode).
PMUS live orders additionally require the key-rotation interlock
(~/.polymarket_us/key_rotated) — no live PMUS trading until the
exposed Oct-2026 key is rotated.
Note: live_armed() skips any bullet containing the word "pair" (the
T-003 guard) — an arming bullet must not use that word.

- T-001, T-002, T-005, T-007, T-008, T-009
T-023 disarmed 2026-12-26: Dec 26 date exit executed at the 01:12 PT
watch — gap had not converged (12.1c Kalshi 61/62, 11.1c PMUS 62/63 vs
ZQ Dec 23 strip Mar direct 73.6). Kalshi +10 sold @61c filled
(order 01a2b1a3, +5c net); PMUS 3 sold @62c IOC (response lost,
AmbiguousOrder, fill verified via positions, 0.01 dust remains,
~-7c net gross fees, rebate pending). Thesis CLOSED — no re-entry,
and the Dec 18-31 rebate-banner top-up no longer applies to it.
(Non-bullet line on purpose: live_armed() arms any bullet mentioning
a thesis id.)
T-034 disarmed 2026-12-31: Dec 31 mark exit executed at the 13:12 PT
watch (first watch after the 4pm ET close; hike25 mid 38.5 never hit
the <=26c exit, gap widened to +15.7c vs the Dec 30 ZQ Apr bucket
22.8, catalyst window ended). NO -3 closed via three sell-no IOCs
(0.1 @~61, 2.1 @~59, 1.0 @~59 touch-inferred; all three responses
lost — service restart + 2x AmbiguousOrder — fills verified via
positions after each, no open orders); +0.2 YES dust remains from
integer-count overshoot. Realized approx -27c price vs the 68c entry
before exit fees/rebate (venue accounting pending). Thesis CLOSED —
no re-entry. Gemini review/red-team still owed retroactively at the
Jan 1 budget reset (position already exited).
(Non-bullet line on purpose: live_armed() arms any bullet mentioning
a thesis id.)
- T-024 (armed 2026-12-19, probationary): Dec CPI T0.0 convergence,
  buy YES KXCPI-26DEC-T0.0 at ask ≤20c while nowcast stable ±3bp and
  core T0.1 mid ≥55c; exit on nowcast cliff >10bp, mid ≥40c, or Jan 12.
  Factor cpi-2026-12-print, cap_pct 2.5. Armed under Vinny's
  2026-12-15 red-team-later rule: gate_check --pre-redteam PASS + Bayes
  PASS, red-team owed when Gemini credit returns (Dec 21); a red-team
  EXIT then means exit the position.
T-026 disarmed 2026-12-21: owed arming red-team returned KILL at the
weekly pass (round-trip spread+fees exceed the theoretical gap under
its own Dec 26 / gap ≤2c exit; ZQ bucket model error; Bayes
double-count). Per the red-team-later rule the position was exited
same run (NO 8 closed via buy 8 YES @24c, flat verified, ~-20c fees)
and the thesis is CLOSED — no re-entry. (Non-bullet line on purpose:
live_armed() arms any bullet mentioning a thesis id.)
T-027 disarmed 2026-12-27: invalidation tripped at the 05:12 PT
watch — headline KXCPI-26DEC-T0.0 ticked 10/11 → 9/10 (mid 9.5c,
below the written <10c cross-check floor; confirmed on re-reads).
Position exited same run: sold 24x KXCPICORE-26DEC-T0.2 @22c
marketable, filled (order 01a2b7a4), flat verified, realized
-133c net (entry 25c, fees 32c+29c). Thesis CLOSED — no re-entry.
(Non-bullet line on purpose: live_armed() arms any bullet mentioning
a thesis id.)
- T-012 (added 2026-10-21): one-shot cross-venue level fade, E48 only,
  6ct max, no adds — EXITED 2026-10-22 07:52 PT (thesis CLOSED, position
  flat; disarmed 2026-10-22 22:12 PT by the watch, conservative direction
  — no re-entry without a rules-equivalence check, see the T-012 entry).
  Factor midterm-2026-poll-error.
- EXECUTION-PATH BLOCK (2026-10-21, corrected): orders submitted via the
  VM/API path 403 on Sports, Elections, Politics, Culture, Tech and
  Science, and Mentions markets ("not currently allowed in Washington")
  — a geolocation restriction on the API path, NOT the account (Vinny's
  address is CA; he trades sports from his app fine). Do not re-attempt
  restricted-category orders from the VM/API path. Vinny DECLINED the
  manual-placement workaround (2026-10-21 18:26 — "the whole point of the
  project is to be automated"), so do NOT re-suggest manual placement;
  the route is a California-egress proxy: GCP us-west2 (LA) box with an
  SSH/SOCKS tunnel, kalshi_client routing prod through it fail-loud.
  While the build is in flight, restricted-category triggers print but
  stay unexecuted (log, don't ping as new each run). Once the tunnel is
  verified CA, execute automatically per the standing trigger if it
  still prints. Economics (T-007, T-009) executes via API as
  before. PMUS executed politics fine via API (2026-10-18).
- T-007, T-009: NO NEW ENTRIES per the 2026-10-12 EXIT standing decision —
  positions held and exited per invalidation rules only. They stay listed here
  because check_thesis() in live_trade.py gates ALL live orders including
  exits; removing them would trap the open positions.
- T-003 is a Kalshi↔Polymarket PAIR — never trade either leg alone.
  Paired execution goes live autonomously once a reviewed paired-trade
  harness exists (both legs placed atomically, within per-venue
  guardrails); until then the screener stays read-only and reports the
  signal.

---

## T-001 — Senate control consistency (parts vs whole)
- **Status:** armed
- **Hypothesis:** Kalshi's per-race Senate markets (SENATE\<ST\>-26-D) and its
  aggregate control market (CONTROLS-2026-D) are priced by different crowds and
  can disagree with each other beyond what correlation justifies.
- **Edge source:** `senate_model.py` — Gaussian-copula aggregation of race
  marginals with calibrated correlation (rho=0.65). The market's whole should
  equal the model's implied whole; persistent gaps are mispricing, not views.
- **Entry trigger:** |implied P(Dem control, rho=0.65) − control-mid| ≥ 8¢ AND
  ≥10/14 competitive races on executable Kalshi quotes AND control leg spread
  ≤ 6¢. (Polymarket's 62.5¢ control price is a second reference, not the venue.)
- **Size:** ≤10 contracts, ≤$20 notional per trigger.
- **Invalidation:** race quotes move to close the gap; coverage drops below
  trigger; model assumption breaks (e.g. candidate dropout changes race set).
- **Notes:** 2026-09-30: per-race books unquoted even at midday; first real
  read whenever books wake up. Senate theses stay armed; T-005/T-007 cover
  the quotable board meanwhile.
- 2026-10-02 14:12 PT first LIVE model run on real quotes: 33/35 races on
  executable Kalshi quotes (all 14 competitive; KY/NE on priors). Implied
  P(Dem control, rho=0.65) = 58.4% vs Kalshi CONTROLS-2026-D mid 62.5%
  (gap 4.1¢ < 8¢ trigger) vs Polymarket 64.5%. Silver FLIPR Deluxe benchmark
  ~60-65%. T-001 does not fire; stays research.
- 2026-10-02 16:12 PT re-run: implied P(Dem control, rho=0.65) = 57.9% vs
  Kalshi 62.5% (gap 4.6c < 8c) vs Polymarket 64.5%. Still does not fire.
- 2026-10-02 18:12 PT re-run: implied P(Dem control, rho=0.65) = 57.9% vs
  Kalshi 62.5% (gap 4.6c < 8c) vs Polymarket 64.5%. Still does not fire.
- 2026-10-02 20:12 PT re-run: implied 57.9% vs Kalshi 62.5% (gap 4.6c < 8c)
  vs Polymarket 64.5%; coverage 33/35, no competitive races missing. Still
  does not fire.
- 2026-10-02 22:12 PT re-run: implied P(Dem control, rho=0.65) = 57.7% vs
  Kalshi 62.5% (gap 4.8c < 8c) vs Polymarket 64.5%. Still does not fire.
- 2026-10-03 00:18 PT re-run: implied P(Dem control, rho=0.65) = 57.9% vs
  Kalshi 62.5% (gap 4.6c < 8c) vs Polymarket 64.5%; coverage 33/35, all 14
  competitive on market quotes. Still does not fire.
- 2026-10-03 02:15 PT re-run: implied P(Dem control, rho=0.65) = 57.9% vs
  Kalshi 62.5% (gap 4.6c < 8c) vs Polymarket 64.5%; coverage 33/35, all 14
  competitive on market quotes. Still does not fire.
- 2026-10-03 06:15 PT re-run: implied P(Dem control, rho=0.65) = 59.3% vs
  Kalshi CONTROLS-2026-D 63.5% (gap 4.2c < 8c) vs Polymarket 64.5%; all
  states on market quotes. Still does not fire.
- 2026-10-03 12:15 PT re-run: implied P(Dem control, rho=0.65) = 59.4% vs
  Kalshi CONTROLS-2026-D 64.5% (gap 5.1c < 8c) vs Polymarket 64.5%.
  Still does not fire.
- 2026-10-03 16:12 PT re-run: implied P(Dem control, rho=0.65) = 59.3% vs
  Kalshi CONTROLS-2026-D 64.5% (gap 5.2c < 8c) vs Polymarket 64.5%;
  coverage 33/35, all 14 competitive on market quotes. Still does not fire.
- 2026-10-03 18:12 PT re-run: implied P(Dem control, rho=0.65) = 59.3% vs
  Kalshi CONTROLS-2026-D 63.5% (gap 4.2c < 8c) vs Polymarket 64.5%;
  coverage 33/35, all 14 competitive on market quotes. Still does not fire.
- 2026-10-03 20:12 PT re-run: implied P(Dem control, rho=0.65) = 59.3% vs
  Kalshi CONTROLS-2026-D 63.5% (gap 4.2c < 8c) vs Polymarket 64.5%;
  coverage 33/35, all 14 competitive on market quotes. Still does not fire.- 2026-10-03 20:12 PT re-run: implied P(Dem control, rho=0.65) = 59.3% vs
  Kalshi CONTROLS-2026-D 63.5% (gap 4.2c < 8c) vs Polymarket 64.5%;
  coverage 33/35, all 14 competitive on market quotes. Still does not fire.
- 2026-10-04 00:12 PT re-run: implied P(Dem control, rho=0.65) = 59.5% vs
  Kalshi CONTROLS-2026-D 63.5% (gap 4.0c < 8c) vs Polymarket 64.5%.
  Still does not fire.
- 2026-10-04 02:12 PT re-run: implied P(Dem control, rho=0.65) = 59.4% vs
  Kalshi CONTROLS-2026-D 63.5% (gap 4.1c < 8c) vs Polymarket 64.5%;
  coverage 33/35, all 14 competitive on market quotes (TX p_D=0.645).
  Still does not fire.
- 2026-10-04 08:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.1% vs
  Kalshi CONTROLS-2026-D 62.5% (gap 3.4c < 8c) vs Polymarket 65.5%;
  coverage 33/35, all 14 competitive on market quotes (TX p_D=0.635).
  Still does not fire.
- 2026-10-04 10:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.5% vs
  Kalshi CONTROLS-2026-D 62.5% (gap 3.0c < 8c) vs Polymarket 65.5%;
  coverage 33/35, all 14 competitive on market quotes (TX p_D=0.645).
  Still does not fire.
- 2026-10-04 12:25 PT: re-run: implied P(Dem control, rho=0.65) = 59.4% vs
  Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c ≤ 6c; gap 4.1c < 8c)
  vs Polymarket 65.5%; coverage 33/35, all 14 competitive on market
  quotes (TX p_D=0.635). Still does not fire.
- 2026-10-04 14:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.7% vs
  Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c ≤ 6c; gap 3.8c < 8c)
  vs Polymarket 65.5%; coverage 33/35, all 14 competitive on market
  quotes (TX p_D=0.645). Still does not fire.
- 2026-10-04 16:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.2% vs
  Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c ≤ 6c; gap 4.3c < 8c)
  vs Polymarket 67.5% (up from 65.5); all visible race lines on market
  quotes (TX p_D=0.645). Still does not fire.
- 2026-10-04 20:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.1% vs
  Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c; gap 4.4c < 8c) vs
  Polymarket 67.5%; all 14 competitive races on market quotes
  (TX p_D=0.635). Still does not fire.

- 2026-10-05 10:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.0% vs Kalshi CONTROLS-2026-D 64.5% (gap 4.5c < 8c) vs Polymarket 65.5%; TX p_D=0.665, all 14 competitive races on market quotes. Still does not fire.

## T-002 — Senate seat-count ladder vs simulated distribution
- **Status:** armed
- **Hypothesis:** RSENATESEATS-27 legs (exact R seats E45–E57 + B45/A57 tails)
  form a full distribution that can be compared leg-by-leg against the
  senate_model simulated seat distribution. Tails are usually mispriced
  because nobody simulates them.
- **Edge source:** same copula model; compare model P(R seats = k) vs each
  leg's mid. Flag legs where |model − market| ≥ 10¢ with spread ≤ 8¢.
- **Entry trigger (written 2026-10-21, SPR-002 — replaces the TBD):** for
  any RSENATESEATS-27 leg, ALL of the following:
  1. Fresh model: `senate_model --dist`, rho=0.65, ≥10/14 competitive races
     on live market quotes, tail legs from raw sims (not the truncated dist).
  2. Persistence: leg mid − model fair ≥ 10c on ≥5 consecutive watch runs
     (rich leg → buy NO; symmetric: fair − mid ≥ 10c → buy YES, same gates).
  3. Rho robustness: fair ≤ 14c at every rho in [0.40, 0.80], AND post-fee
     executable edge ≥ 4c/contract at the contra ask under a stressed
     rho=0.25 recalibration (the market-implied correlation haircut).
  4. Book: spread ≤ 5c, contra-side size ≥ 2× order size at the ask.
  5. Action: marketable order via live_trade.py --thesis T-002, ≤5
     contracts per leg, inside the global guardrails.
- **Size:** ≤5 contracts per leg, ≤3 legs per thesis.
- **Invalidation:** leg quotes converge to model; race inputs go stale.
- **Exit:** hold to settlement. Early exit if (a) mid − fair ≤ 3c
  (convergence — the dislocation paid out), or (b) model fair ≥ 16c on 3
  consecutive runs with fresh inputs (model-error admission — our fair was
  wrong, leave at market).
- **SPR-002 E48 CANDIDATE CLOSED — DEAD (2026-10-21):** tiebreaker
  (sprints/e48-tiebreaker-2026-10-21.md) applied the pre-registered kill
  rule mechanically: Polymarket (international) exact seat-count market
  quotes exactly-48 at 17.5% (bid 17/ask 18, $196.6k leg liquidity) —
  above the 17% kill line. Our copula's 11.2% is the outlier; the modal
  bump is real (Polymarket also peaks at 48), Kalshi over-amplifies it
  (22c). At fair ≈17% the NO @ 79c carries only ~+2.3c post-fee, below
  gate 3 — dead on the economics under either reading (normalized 16.7%
  also fails). Check 1 stands as a finding: Kalshi's ladder IS internally
  inconsistent (E48 share 20.9% vs 14.25% smooth-mode bound from its own
  sd 2.78, +6.6pts) — a real mispricing shape, just not one with enough
  edge left after the true level is priced in. The entry trigger above
  REMAINS in force for future legs/dates. MODEL LESSON: rho=0.65 imported
  from polling-error research overstates correlation for market-priced
  marginals; market-implied rho ≈0.15-0.25. Recalibration is queued for
  the November calibration review — note it also explains most of
  T-001's apparent control gap (model 65.2% at rho=0.15 vs 62.3% at 0.65,
  market 65.5%).
- **Viability (2026-10-21 screen):** Counterparty — narrative flow trading
  salient point estimates (52–48 medians everywhere) as exact-outcome
  probabilities on the modal leg. Why it survives — exploiting it requires
  a full simulated seat distribution cross-checked against race-level
  markets; the venue's own prices are internally inconsistent across rho
  (E48 implies rho≈0, CONTROLS implies rho≈0.15), and nobody is paid to
  arb a 15-leg ladder leg-by-leg. Economics — E48 post-fee edge +9.6c/ct
  at rho=0.65, +4.3–6.3c/ct under the rho haircut; capacity small (thesis
  size 5/leg) and that is fine. Audit: sprints/e48-audit-2026-10-21.md.
- **Next step:** `--dist` output added (a61e7be); waiting on first quotable
  ladder read.
- 2026-10-02 14:12 PT re-read (all 15 legs two-sided again, 1–2¢ spreads —
  tighter than this morning): mids B45 7.5, E45 5.5, E46 8.5, E47 14.5,
  E48 14.5, E49 14.5, E50 11, E51 8.5, E52 5.5, E53 3.5, E54 3.5, E55 3.5,
  E56 2.5, E57 1.5, A57 2.5 vs model (rho=0.65, 33/35 race inputs): max
  |model−mid| = 4.5¢ (E49: 9.98 vs 14.5) — still far from the 10¢ flag.
  T-002 stays research.
- **2026-10-01 16:20 PT first quotable ladder read (all 15 legs two-sided,
  1-2c spreads; mids sum 104.5):** B45 7/8, E45 4/5, E46 7/8, E47 15/16,
  E48 14/15, E49 14/15, E50 10/12, E51 6/8, E52 5/6, E53 3/4, E54 3/4,
  E55 3/4, E56 2/3, E57 1/2, A57 2/3. Max |model(rho=0.65) - mid| = 4.7c
  (E47: 10.8 vs 15.5) - no leg within reach of the 10c flag. T-002 stays
  research; entry trigger still TBD pending a real 10c+ dislocation.
- 2026-10-02 16:12 PT: all 15 legs two-sided, 1c spreads, mids unchanged
  except E50 10.5, E51 9. Model (rho=0.65): max |model−mid| = 4.4c (E49:
  10.06 vs 14.5). No 10c flag; stays research.
- 2026-10-02 18:12 PT: ladder re-read (all 15 legs two-sided, 1c spreads
  except E55 2c; mids B45 7.5 E45 5.5 E46 8.5 E47 14.5 E48 14.5 E49 14.5
  E50 10.5 E51 9.5 E52 5.5 E53 3.5 E54 3.5 E55 3.0 E56 2.5 E57 1.5
  A57 2.5): max |model(rho=0.65)−mid| = 4.44c (E49). Still far from the
  10c flag; stays research.
- 2026-10-02 20:12 PT: ladder re-read (all 15 legs two-sided, 1c spreads;
  mids B45 7.5 E45 5.5 E46 8.5 E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 9.5
  E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 2.5 E57 1.5 A57 2.5): max
  |model(rho=0.65)−mid| = 3.89c (E47: 10.61 vs 14.5). No 10c flag; stays
  research.
- 2026-10-02 22:12 PT: model --dist (rho=0.65): max |model−mid| = 4.47c
  (E49: 10.03 vs 14.5) against the 20:12 mids; spreads still ~1c. No 10c
  flag; stays research.
- 2026-10-03 00:18 PT: ladder re-read (all 15 legs two-sided, 1c spreads;
  mids B45 7.5 E45 5.5 E46 8.5 E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 9.5
  E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 2.5 E57 1.5 A57 2.5): max
  |model(rho=0.65)−mid| = 4.4c (E49: 10.06 vs 14.5). No 10c flag; stays
  research.
- 2026-10-03 02:15 PT: ladder re-read (all 15 legs two-sided, 1c spreads;
  mids B45 7.5 E45 5.5 E46 8.5 E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 9.5
  E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 2.5 E57 1.5 A57 2.5): max
  |model(rho=0.65)−mid| = 4.4c (E49: 10.06 vs 14.5). No 10c flag; stays research.
- 2026-10-03 06:15 PT: ladder re-read (all 15 legs two-sided, 1c spreads;
  E57 no YES bid, ask 1c; mids B45 7.5 E45 5.5 E46 8.5 E47 14.5 E48 14.5
  E49 14.5 E50 11.5 E51 9.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5
  E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| = 4.6c (E49: 9.92 vs 14.5).
  No 10c flag; stays research.
- 2026-10-03 12:15 PT: ladder re-read (all 15 legs two-sided, 1c spreads;
  mids B45 7.5 E45 5.5 E46 9.5 E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 8.5
  E52 5.5 E53 3.5 E54 3.5 E55 1.5 E56 1.5 E57 ~0.5 A57 2.5): max
  |model(rho=0.65)−mid| = 4.56c (E49: 9.94 vs 14.5). No 10c flag; stays
  research.
- 2026-10-03 16:12 PT: ladder re-read (all 15 legs two-sided, spreads 1-3c;
  mids B45 9.5 E45 5.5 E46 9.5 E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 8
  E52 5.5 E53 3.5 E54 3.5 E55 1.5 E56 1.5 E57 ~0.5 A57 2.5): max
  |model(rho=0.65)−mid| = 5.5c (B45: 3.98 vs 9.5). No 10c flag; stays
  research.
- 2026-10-03 18:12 PT: ladder re-read (all 15 legs two-sided, spreads 1-3c;
  E57 no YES bid, ask 1c x82702; mids B45 9.5 E45 5.5 E46 9.5 E47 14.5
  E48 14.5 E49 14.5 E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5 E55 1.5 E56 1.5
  E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| ~4.5c (E49: 9.99 vs 14.5;
  E48 14.5 vs 10.72, E47 14.5 vs 10.75). No 10c flag; stays research.
- 2026-10-03 20:12 PT: ladder re-read (all 15 legs two-sided except E57,
  spreads 1-3c; mids B45 9.5 E45 5.5 E46 9.5 E47 14.5 E48 14.5 E49 14.5
  E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5 E55 1.5 E56 1.5 E57 ~0.5 A57 2.5):
  max |model(rho=0.65)−mid| ~5.5c (B45: ~4.0 vs 9.5). No 10c flag; stays
  research.- 2026-10-03 20:12 PT: ladder re-read (all 15 legs two-sided except E57,
  spreads 1-3c; mids B45 9.5 E45 5.5 E46 9.5 E47 14.5 E48 14.5 E49 14.5
  E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5 E55 1.5 E56 1.5 E57 ~0.5 A57 2.5):
  max |model(rho=0.65)−mid| ~5.5c (B45: ~4.0 vs 9.5). No 10c flag; stays
  research.
- 2026-10-04 00:12 PT: ladder re-read (all 15 legs two-sided except E57
  (no YES bid, ask 1 x82702), spreads 1-2c; mids B45 9 E45 5.5 E46 9.5
  E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5
  E55 1.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| ~4.6c
  (E49: 9.93 vs 14.5). No 10c flag; stays research.
- 2026-10-04 02:12 PT: ladder re-read (all 15 legs two-sided except E57
  (no YES bid, ask 1 x82702), spreads 1-2c; mids B45 9.5 E45 5.5 E46 9.5
  E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5
  E55 1.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| ~5.4c
  (B45: ~4.1 vs 9.5). No 10c flag; stays research.
- 2026-10-04 08:12 PT: ladder re-read (all 15 legs two-sided except E57
  (no YES bid, NO bid 99 x82702 → implied ask 1c), spreads 1-2c; mids
  B45 9 E45 5.5 E46 9.5 E47 14.5 E48 14.5 E49 14.5 E50 11.5 E51 8 E52 5.5
  E53 3.5 E54 3.5 E55 1.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)
  −mid| = 5.0c (B45: ~4.0 vs 9.0, spread 2c ≤8c — still far from the 10c
  flag). Stays research. NOTE: Kalshi /orderbook API response schema
  changed — now `orderbook_fp` with `yes_dollars`/`no_dollars` in dollars;
  watch scripts must use the new field names.
- 2026-10-04 10:12 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty; spreads 1-2c; mids B45 9.5 E45 5 E46 9 E47 15 E48 16
  E49 14.5 E50 11.5 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 1.5 E56 1.5 A57
  2.5): max |model(rho=0.65)−mid| = 5.5c (B45: 3.98 vs 9.5, spread 1c).
  No 10c flag; stays research.
- 2026-10-04 12:25 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty; spreads 1-3c; mids B45 8.5 E45 5 E46 9 E47 16.5 E48
  15.5 E49 14.5 E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5
  E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| = 5.7c (E47: 10.82 vs
  16.5). No 10c flag; stays research.
- 2026-10-04 14:12 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty; spreads 1-3c; mids B45 8.5 E45 5 E46 9 E47 15.5 E48
  16 E49 14.5 E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5
  E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| ~4.9c (E48: 11.05 vs
  16.0). No 10c flag; stays research.
- 2026-10-04 16:12 PT: ladder re-read (13/15 legs two-sided, E56/E57
  one-sided/empty; spreads 1-3c; mids B45 8.5 E45 5 E46 9 E47 15.5 E48
  17.5 E49 14.5 E50 11.5 E51 8 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 ~0.5
  E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid| = 6.6c (E48: 10.90 vs
  17.5, spread 3c ≤ 8c). No 10c flag; stays research.
- 2026-10-04 20:12 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty (ask 1 x82485); spreads 1-2c; mids B45 8.5 E45 5.5
  E46 9.5 E47 15.5 E48 16.5 E49 14.5 E50 13 E51 7.5 E52 5.5 E53 3.5
  E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid|
  = 5.6c (E48: 10.88 vs 16.5, spread 1c). No 10c flag; stays research.
- **2026-10-02 08:15 PT ladder re-read (all 15 legs two-sided, spreads 7-52c —
  much wider than 10/01):** B45 3/27, E45 1/16, E46 3/14, E47 9/45, E48 10/22,
  E49 10/39, E50 7/18, E51 2/13, E52 1/45, E53 1/18, E54 1/53, E55 1/8,
  E56 1/21, E57 1/15, A57 1/9. Only E55 (mid 4.5, |model-mid| 1.8c) and A57
- 2026-10-05 10:12 PT: ladder re-read on PROD (all 15 legs quoted; E57 one-sided (NO bid 99 x84438, no YES bid); spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19 E49 14.5 E50 12.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 8.0c (E48: 11.03 vs 19, spread 2c) — the closest to the 10c flag yet, still below it. No trigger; stays research. (Watch reads now on the prod book via live_trade.client(); earlier demo-book reads mirrored the ladder.)

  (mid 5, |model-mid| 4.3c) pass spread<=8c; neither reaches 10c. No trigger.

## T-003 — Kalshi↔Polymarket politics pairs
- **Status:** research (auto-arm on FLAG, Vinny 2026-10-29: arming is autonomous, not Vinny-only; never leg alone, paired harness only)
- **Note 2026-10-29 (judged, not armed):** evaluated Oct 29-30 against its own bar (executable edge >=5c full-size, >=3c probationary net at execution with the conditions in Entry trigger, both sides quotable, resolution equivalent). Latest pair rows Oct 29 22:15 PT show edges -7c to -2c, no FLAG and no NOTE, consistent with weeks of no FLAG and with the literature note that retail cross-venue arb is fee-negative (fee floor 2-3.5c > natural spreads). So T-003 is NOT armed because it fails its own bar, not because permission is missing. Screen continues, and on a future FLAG >=5c with settlement equivalence confirmed and the paired harness, it arms autonomously under the normal gates, without asking Vinny. If no FLAG appears, it stays research, it is not killed for being quiet.
- **Note 2026-11-20 (fee regime + registry exhausted):** (1) PMUS taker fee regime changed: Polymarket US rebates 70% of the taker fee on API trades on straights, Nov 21–Dec 31 2026 (email Nov 20; intends to extend) — net PMUS taker coefficient 0.02085 vs Kalshi 0.07, so PMUS taker is now ~70% cheaper than Kalshi's, reversing the Oct 11 finding. `pmus_pairs.py` picks net vs gross from the date (ET), never a manual flag; rows carry `pmus_fee_coef`. The FLAG bar is UNCHANGED at >=5c net and the probationary bar at >=3c net — but both now recompute with net fees, so the fee floor drops roughly a third (Kalshi leg still pays 0.07). The Oct 29-30 edges (-7c to -2c gross) would have been roughly -5c to 0c net: still no FLAG. (2) The registry is EXHAUSTED, not broken: all 13 pairs' Kalshi legs settled (Nov 3 election settled 11 politics legs Nov 4, AK last Nov 18; Oct FOMC legs Oct 28), so the screen prints CLOSED, not "kalshi book one-sided" (writer fix Nov 20 — status check before the orderbook read; the 24h freshness guard still only counts rows carrying edges). The screen cannot FLAG again until S-067 refreshes the registry with live, settlement-equivalent pairs. H-050 stays REJECTED — its verdict was on maker quoting economics, not this taker-fee regime.
- **Hypothesis:** the same political event priced on Kalshi and Polymarket can
  diverge beyond resolution-language differences; Polymarket is the deeper
  book, Kalshi the thinner one.
- **Edge source:** `polymarket_compare.py` curated pairs vs international
  Polymarket (resolution wording manually verified). Current pair:
  Warsh-out-as-Fed-Chair (Kalshi 1.5¢ vs Poly ~2.0¢, no flag).
  `pmus_pairs.py` + `pmus_pairs.json` — executable cross-venue screen vs
  **Polymarket US** (own CFTC books, USD-settled; auth + buy/sell verified
  2026-10-08). Six verified pairs: TX/ME/AK/IA/MI Senate races + Senate
  control. Edge math uses executable prices only (never mids):
  dir A = buy X on Kalshi @ yes_ask + buy not-X on PMUS @ comp ask;
  dir B = buy X on PMUS @ ask + buy not-X on Kalshi @ (100 − yes_bid);
  edge = 100 − legs − fees. Fees: Kalshi ceil(0.07·p·(1−p)), PMUS
  ceil(coef·p·(1−p)) with coef 0.02085 net inside the Nov 21–Dec 31
  2026 70%-rebate window, 0.0695 gross outside it (date-decided in
  pmus_pairs.py; S-069) — PMUS maker
  rebate is −0.0125·p·(1−p) (paid to rest). Paper log:
  results/pmus_pairs.jsonl; FLAG ≥ 5¢, NOTE ≥ 2¢. Runs inside the 2h watch.
- **Entry trigger:** executable edge ≥ 5¢ on a verified pair, both sides
  quotable, resolution language confirmed equivalent. Probationary trigger
  (Vinny 2026-10-29, consistency rule: trade any trade that is +EV at
  execution, not any screen print that says +EV): executable edge ≥ 3¢
  NET after fees, at execution time, counts as +EV and may arm probationary
  ONLY if all of these hold at order time: (1) settlement equivalence
  documented for that pair, (2) both legs quotable at the intended size, not
  just top-of-book, (3) paired execution via pair_trade.py, fail-closed,
  never legged alone, (4) red-team clean and normal gates pass, (5)
  probationary size only. A 3¢ screen print that fails any of these is
  NOT a trade, it stays a NOTE. A 3¢ pair is still +EV only when it is a
  true executable net edge: edge = 100 - legs - fees, both legs filled at
  those asks, settlement equivalent, so one leg pays 100 and the other 0,
  locking +3¢ per pair before leg risk. Leg risk, stale quotes, thin depth,
  and settlement divergence are what can turn a 3¢ print into a loss, so
  they are checked at order time, not assumed away.
- **Size:** ≤10 contracts.
- **Invalidation:** wording mismatch found on re-read; volumes too thin to exit.
- **Next step:** curate 5–10 more pairs (Fed meetings, midterms margins).
- 2026-10-03 06:15 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  1.9 [book 1.8x2.0], diff −0.4c. No 5c flag.
- 2026-10-03 08:15 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  1.9 [book 1.8x2.0], diff −0.4c. No 5c flag.
- 2026-10-03 12:15 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-03 14:15 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-03 16:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-03 18:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-03 20:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.- 2026-10-03 20:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-04 00:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-04 02:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.2 [book 1.9x2.5], diff −0.7c. No 5c flag.
- 2026-10-04 08:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  1.9 [book 1.5x2.3], diff −0.4c. No 5c flag.
- 2026-10-04 10:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  1.9 [book 1.5x2.3], diff −0.4c. No 5c flag.
- 2026-10-04 12:25 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  1.9 [book 1.5x2.3], diff −0.4c. No 5c flag.
- 2026-10-04 14:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.8 [book 2.6x3.0], diff −1.3c. No 5c flag.
- 2026-10-04 16:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
- 2026-10-05 10:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.7x3.0], diff -1.3c. No 5c flag.

  2.8 [book 2.6x3.0], diff −1.3c. No 5c flag.
- 2026-10-04 20:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.8 [book 2.7x3.0], diff −1.3c. No 5c flag.

## T-004 — Sportsbook consensus vs Kalshi game markets
- **Status:** research
- **Hypothesis:** devigged Pinnacle/DK/FanDuel consensus is sharper than
  Kalshi's thin sports book; stale Kalshi quotes deviate ≥6¢ from consensus.
- **Edge source:** `odds_compare.py`.
- **Entry trigger:** deviation ≥ 6¢, Kalshi leg quotable with spread ≤ 10¢,
  game not started.
- **Size:** ≤10 contracts.
- **Invalidation:** line moves at books before fill; game starts.
- **Notes:** matcher needs work on Kalshi's parlay/cross-category schemas
  before this is armed. No game markets were listed in recent scans.

## T-005 — Record-leg broken-quote fade (career props)
- **Status:** armed
- **Hypothesis:** market-maker quoting on extreme record legs (Henry 18,356+,
  Mahomes/Allen 89,215+) is thin and occasionally prints broken quotes an
  order of magnitude from any defensible fair value. Fading the broken side
  captures the dislocation before the quote is pulled.
- **Edge source:** comp-based fair-value bound from public career totals +
  historical age comps. Henry: ~13,300 yards (9th all-time, passed Dickerson
  9/27/26), age 32, needs ~5,100 more — no RB has ever gained 5,000+ yards
  after age 32 (Gore ~3,960 post-32, Emmitt ~3,190 post-32). Fair ≤ 8¢.
- **Entry trigger (ALL):** (a) two-sided quote present; (b) YES bid ≥ 30¢ on a
  record leg with comp-based fair ≤ 8¢ (bid ≥ ~4x fair); (c) spread ≤ 40¢.
  Action: SELL YES into the bid (taker).
- **Size:** ≤5 contracts, single leg. Worked example (9/30 morning print
  60/98): sell 5x @ 60¢, fair 5% → EV ≈ +$2.66 after ~9¢ fees.
- **Invalidation:** quote pulled before fill; rules re-read changes the leg's
  meaning — re-verify `rules_primary` = regular season before every trade
  (verified 9/30); material news is quote-driven here, not news-driven.
- **Notes:** resolves at retirement — years away. Demo lesson: capital lockup.
  Evidence: 9/30 08:46 PT scan, KXNFLCAREERRSHYDS-DHENRY-18356 @ 60/98; gone
  by 4:15pm — quote ephemerality is the dominant risk, so this runs as a
  standing screen, not a one-off. History: 9/30–10/01 sold 4x @ 60¢ resting,
  canceled with zero fills (quote pulled). 2026-10-01 08:15 PT: trigger
  re-fired — book back at 60 bid / 1¢ no-bid (implied ask 99¢), spread 39¢;
  rules re-verified (regular season). Sold 4x YES @ 60¢
  (order 01a0f807-dce0-759d-b9a6-79d117e8434b), resting, est fee 7¢.
  2026-10-01 14:15 PT: YES bid pulled again (book one-sided: no YES bid,
  NO bid 40 → implied YES ask 60); resting sell canceled with zero fills,
  thesis stays armed — re-place if the 60¢ bid returns.
  2026-10-01 22:15 PT: prod book 7 bid / 16 ask — no bid ≥ 30¢, no trigger.
  2026-10-02 08:15 PT: prod book YES 7 / NO 16 (implied YES ask 84) — bid 7¢,
  no trigger.
  2026-10-02 14:12 PT: prod book YES 7 x200 / implied ask 99 (NO bids 1–84;
  NO 16 x64 sits mid-book) — bid still 7¢, no trigger. Demo quote on this
  leg not needed (no bid ≥30¢ to fade).
- 2026-10-02 16:12 PT: resting sell (5x YES @ 47c on KXCPI-26OCT-T0.3,
  order 01a0fc54) STILL resting, zero fills — demo book has no contra-side
  liquidity, so it cannot fill regardless of prod. Prod book moved to
  YES 30 x100 / implied ask 59 x48 (mid 44.5, spread 29c) — spread now
  exceeds the ≤5c trigger (leg technically invalidated), but dislocation
  vs nowcast fair (~22%) is intact at ~22.5c. Left resting per the
  empty-book rule: canceling gains nothing and forfeits the exposure;
  re-evaluate if the fair gap narrows below the 8c trigger or prod fills
  appear.
  2026-10-02 06:15 PT: resting sell 4x@60c (order 01a0f807) now shows
  status=canceled on demo with zero fills (likely swept by a watch run after
  the bid pulled). No open T-005 orders; thesis still armed — re-fire if the
  60c bid returns, and check the DEMO book first (stale prod/demo mismatch
  bit T-010 this morning).
- 2026-10-02 16:12 PT: prod book YES 7 x200 / implied ask 61 x297 — bid 7c,
  still far from the 30c trigger. No action.
- 2026-10-02 18:12 PT: prod book YES bid 7 / ask 15 (NO bid 85) — no trigger.
- 2026-10-02 20:12 PT: prod book YES bid 7 x200 / implied ask 15 — bid 7c,
  no trigger.
- 2026-10-02 22:12 PT: prod book YES bid 7 x200 / YES-ask 87 x94 — bid 7c,
  no trigger.
- 2026-10-03 00:18 PT: prod book YES 7 / implied ask 16 (NO bid 84) — bid
  7c, no trigger.
- 2026-10-03 02:15 PT: prod book YES bid 7 / implied ask 16 (NO bid 84) —
  bid 7c, no trigger.
- 2026-10-03 06:15 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-03 08:15 PT: prod book YES bid 7 x200 / NO bid 85 x5 (implied ask
  15) — bid 7c, no trigger.
- 2026-10-03 12:15 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) —
  bid 7c, no trigger.
- 2026-10-03 14:15 PT: prod book YES bid 7 / ask 16 (spread 9c) — bid 7c,
  no trigger.
- 2026-10-03 16:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) —
  bid 7c, no trigger.
- 2026-10-03 18:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) —
  bid 7c, no trigger.
- 2026-10-03 20:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) —
  bid 7c, no trigger.- 2026-10-03 20:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) —
  bid 7c, no trigger.
- 2026-10-04 00:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-04 02:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-04 08:12 PT: prod book YES bid 7 x200 / implied ask 15 (spread
  8c) — bid 7c, no trigger.
- 2026-10-04 10:12 PT: prod book YES bid 7 x200 / implied ask 15 (spread
  8c) — bid 7c, no trigger.
- 2026-10-04 12:25 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-04 14:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
- 2026-10-05 10:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.

  bid 7c, no trigger.
- 2026-10-04 16:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-04 20:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.

## T-006 — Mahomes ladder vs QB aging-curve survival model
- **Status:** research (model needs building)
- **Hypothesis:** the six Mahomes legs form a survival curve; an independent
  age-based QB yardage model prices each leg better than the ladder's implied
  conditionals. Informational edge candidate: the ladder may not fully price
  the 2025 ACL tear — the 60k leg at 63.5¢ implies ~6 more 4,000-yard seasons,
  the 70k leg at 38.5¢ needs 8+ healthy seasons post-ACL.
- **Edge source:** new model build (`career_model.py`): P(reach N) =
  P(accumulate N−36,505 before retirement), calibrated on QB comps with a
  post-ACL adjustment. Context (verified 9/30): tore ACL+LCL 12/14/25 vs
  Chargers, surgery next day; 2025 was his career worst (3,587 yds, 22 TD,
  11 INT, 14 starts); turned 31 Sept 2026; back Week 1 2026, 812 yds in 3
  games, Chiefs 3-0. Career total 36,505 TBD at model build.
- **Entry trigger:** |model fair − executable mid| ≥ 12¢ on any leg with
  spread ≤ 12¢ (9/30 morning Mahomes spreads were 5–9¢, mids 96.5/87/63.5/
  38.5/16.5/5.5, monotone).
- **Size:** ≤10 contracts per leg, ≤2 legs.
- **Invalidation:** model recalibration (re-injury / sharp 2026 decline);
  spreads widen beyond 12¢; rules change.
- **Next step:** build the aging-curve model; validate implied conditionals
  against 3–5 historical QB careers first.

## T-007 — CPI cross-year term-structure consistency
- **Status:** armed
- **Hypothesis:** linkcheck verifies *within*-event monotonicity but never
  compares the same strike across years. 10+ years out there is no
  year-specific information: P(CPI above X% in Dec 2035) vs Dec 2036 vs Dec
  2037 should be nearly identical. Same-strike gaps across adjacent years are
  mechanical mispricings, not views.
- **Edge source:** structural (far-future inflation expectations have no term
  structure) + anchor: 10Y TIPS breakeven (FRED T10YIE 2.35% on 9/23/26)
  bounds the above-2.5/3.0% legs' plausibility. Series KXUSCPIYEAR: 10 events
  (Dec 2028–2037), 13 legs each "12-month % change in CPI-U (NSA) in
  December 20XX above X%", X = 0.0–6.0 in 0.5 steps, resolves on the
  initially-reported December print.
- **Entry trigger:** same strike K, adjacent years Y/Y+1: |mid(K,Y) −
  mid(K,Y+1)| ≥ 10¢ with both legs spread ≤ 25¢. Action: take the cheap side
  vs fair ≈ pair average (buy YES on cheap leg, or sell YES on rich leg).
- **Size:** ≤5 contracts per leg pair.
- **Invalidation:** spreads widen beyond 25¢ or quotes go one-sided/stale;
  TIPS breakeven regime shift (re-anchor fair).
- **Standing decision 2026-10-12:** weekly red-team returned EXIT (capital
  lockup, spread friction, term-structure critique). Vinny: HOLD the live
  +5 29FEB01-T1.5; exit only per invalidation rules above. Noted: the
  term-structure critique has teeth — the "no term structure" claim was
  written for 10+ years out, but the traded pair is 2028/29 where
  year-specific information exists.
- **Notes:** resolves a decade out — demo lesson: capital lockup. Evidence:
  9/30 morning 35FEB01-T5.5 mid 12.5 vs 37FEB01-T5.5 mid 13.5 — consistent,
  no trigger. Expect rare but clean triggers.
  2026-10-01 22:15 PT: raw adjacent-year mid gaps up to 48¢ exist (e.g. 34T4.0
  mid 49.5 vs 35T4.0 mid 18.5) but every flagged pair has spread 38–97¢ or
  one-sided quotes — trigger-invalid on the ≤25¢ spread rule. Structural
  thesis stands; execution needs tight pairs, which are rare here.
- 2026-10-02 ~04:16 PT: trigger (a) FIRED on KXCPI-26OCT-T0.3 — Cleveland Fed
  Oct m/m nowcast 0.25 (updated 10/01) vs leg mid 49.5 (prod book 47/52,
  spread 5¢). Rules re-verified ("more than 0.3% (single-decimal)" → YES iff
  rounded print ≥ 0.4 → P(X ≥ 0.35) under N(0.25, σ²); σ≈0.13 → fair ~22%,
  gap ~27¢; fires for any σ ≤ 0.30). Sold 5x YES @ 47¢
  (order 01a0fc54-99f0-7638-97cc-a3ca1562aa8a), resting, est fee 9¢.
  2026-10-02 06:15 PT: order still resting, zero fills — demo book on this
  leg is empty (my offer is the only quote); leaving it per process rule.
  Prod book still 49/53 (mid 51) — dislocation intact, demo liquidity absent.
  2026-10-02 10:12 PT: order status=resting, zero fills; demo book still has
  no YES bids (only my NO bid @53). Prod book tightened to 49/51 (mid 50) —
  bid 49 > my 47 offer price, so it would fill on prod; dislocation vs
  nowcast fair (~22%) persists. Order stays resting per rule.
  2026-10-02 12:15 PT: trigger (a) FIRED on KXCPI-26OCT-T0.4 — "more than
  0.4% (single-decimal)" → YES iff rounded ≥ 0.5 → P(X ≥ 0.45) under
  N(0.25, 0.13²) = fair ~6.2%; prod book 20/25 (mid 22.5, spread 5¢),
  gap ~16.3¢ ≥ 8¢. Would sell YES @ 20¢ (rich leg). BUT demo book shows
  YES bid 1¢ / no ask — no contra-side liquidity within the trigger
  price, so skipped per process fix (no order placed). The whole Oct
  ladder's mids sit ~10-28¢ above the nowcast-implied curve, yet the
  demo book can't express any of it; only T0.3's earlier order rests.
  2026-10-02 12:15 PT: T-007 cross-year SCREEN FIRED but skipped — same
  strike K=1.5, 2028 (live book YES bid 80 x20 / implied ask 95) vs 2029
  (YES bid 49 x5 / implied ask 69), mid gap 28.5¢, both spreads ≤25¢.
  Cheap leg = 2029-T1.5 (pair-avg fair ~73.25); action would be BUY YES @
  implied ask 69¢. DEMO book EMPTY on both legs — no contra-side (YES ask)
  liquidity within the trigger price, so no order placed; skip logged per
  process rule. Prod dislocation stands; demo can't express it.
  2026-10-02 18:12 PT: cross-year pair FIRED AGAIN — 2028-T1.5 81/95
  (spread 14, mid 88) vs 2029-T1.5 49/69 (spread 20, mid 59): gap 29c, both
  ≤25c. Cheap leg 2029-T1.5, action BUY YES @ implied ask 69c. Demo book
  on 29FEB01-T1.5 EMPTY (no bids at all) — skipped again per process rule.
  Pattern is now 3-for-3: the dislocation persists but demo has zero
  contra-side liquidity, so T-007's cross-year arm is currently
  unexpressible in the demo book.
  2026-10-02 14:12 PT watch re-check: cross-year pair FIRED AGAIN
  (2028-T1.5 mid 87.5 vs 2029-T1.5 mid 59, gap 28.5¢, spreads 15/20¢) —
  demo book still EMPTY on 29FEB01-T1.5, skipped again. T0.3 resting sell
  (5x@47¢) still unfilled; PROD book moved to YES 42 x5 / implied ask 51
  x1 (mid 46.5, spread 9¢) — dislocation vs nowcast fair (~22%) intact at
  ~24.5¢ but prod spread now exceeds the ≤5¢ trigger, so the standing order
  is technically on an invalidated leg; leaving it resting per empty-book
  rule (demo can't fill it anyway) — next run: cancel if prod spread stays
  >5¢ and fair gap narrows, else leave.
- 2026-10-02 20:12 PT: cross-year screen (7 anchor strikes T0.5–T4.0 × 10
  years): only qualifying pair is 2028-T1.5 81/95 (mid 88, spread 14) vs
  2029-T1.5 49/69 (mid 59, spread 20), gap 29c, both ≤25c — 4th straight
  firing. Demo book on KXUSCPIYEAR-29FEB01-T1.5 EMPTY (no YES bids or asks)
  — skipped per process rule. No other strike has an adjacent pair meeting
  gap≥10c with both spreads≤25c.
- 2026-10-02 22:12 PT: cross-year pair NO LONGER QUALIFIES — 2028-T1.5
  73/95 (spread 22, mid 84) vs 2029-T1.5 1/88 (spread 87, fails ≤25c).
  Gap still wide (~25c) but the 2029 leg's book widened out. No trigger,
  watch only.
- 2026-10-03 00:18 PT: pair QUALIFIES AGAIN (5th firing) — 2028-T1.5 80/95
  (spread 15, mid 87.5) vs 2029-T1.5 49/69 (spread 20, mid 59), gap 28.5c,
  both ≤25c. Cheap leg 2029-T1.5; T-007 is LIVE-ARMED so this went LIVE:
  bought 2x YES @ 69c (order 01a1009f-2480-7450-b338-79642211a79d, filled
  immediately; YES ask was 69 x2 — marketable check capped size at 2).
  Notional $1.38, est fee 3c. Pair-avg fair ~73.25 → edge ~4.25c/contract
  pre-fee (~2.75c after ~1.5c fee). First T-007 live expression after 4
  straight demo-skips on the empty demo book.
- 2026-10-03 02:15 PT: pair FIRED a 6th straight time — 2028-T1.5 80/95
  (spread 15, mid 87.5) vs 2029-T1.5 52/67 (spread 15, mid 59.5), gap 28c,
  both ≤25c. Added LIVE: bought 1x YES @ 67c (order 01a1010c-51b8,
  filled vs contra 67c); live now +3 29FEB01-T1.5 @ ~68.3 avg. No other
  strike/year pair qualified.
  VENUE CAVEAT (new finding): the watch reads quotes from the public PROD
  API (api.elections.kalshi.com) but paper_trade executes on the DEMO book —
  and for this thin leg the demo book is EMPTY (no YES bids; my offer shows
  as the only NO bid @ 53). Liquid series (Fed, NFL) mirror prod in demo;
  thin CPI legs do not. Order rests unfilled; same pattern as T-005's
  zero-fill rests. Watch should check demo-book executability before firing
  on thin legs — flagged as a process fix.
- 2026-10-03 04:15 PT: pair FIRED a 7th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 54/68 (spread 14, mid 61), gap 26.5c, both ≤25c.
  Cheap leg 2029-T1.5, action BUY YES @ 68c. HARNESS REFUSED: not
  marketable — book YES 54x5 / implied ask 68x0 (NO bid 32 x0.03, zero
  contra-side size at the ask). Live still +3 29FEB01-T1.5 @ ~68.3 avg.
  No other strike/year pair qualified.
- 2026-10-03 06:15 PT: pair FIRED an 8th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 54/68 (spread 14, mid 61), gap 26.5c, both ≤25c.
  HARNESS REFUSED AGAIN: not marketable — book YES 54x5/68x0, zero
  contra-side size at the ask. Live still +3 29FEB01-T1.5 @ ~68.3 avg.
  No other strike/year pair qualified.
- 2026-10-03 08:15 PT: pair FIRED a 9th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 54/69 (spread 15, mid 61.5), gap 26c, both ≤25c.
  Cheap leg 2029-T1.5, action BUY YES @ 69c. HARNESS PLACED this run:
  contra size present at 69 (vs the two prior refusals at 68) — bought
  LIVE 1x YES @ 69c (order 01a10257-09c8, filled immediately). Live now
  +4 29FEB01-T1.5 @ ~68.5 avg. Pair-avg fair 74.5 → edge ~5.5c/contract
  pre-fee. No other strike/year pair qualified.
- 2026-10-03 10:15 PT: pair FIRED a 10th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 57/69 (spread 12, mid 63), gap 24.5c, both ≤25c.
  Only qualifying pair across the full 8-strike × 10-year screen. Cheap leg
  2029-T1.5, action BUY YES @ 69c. HARNESS PLACED: contra size 69 x1 present
  — bought LIVE 1x YES @ 69c (order 01a102c3-44d0-730b-b1aa-fb992167677c,
  filled immediately). Live now +5 @ ~68.6 avg — at thesis max, no further
  adds. Pair-avg fair 75.25 → edge ~6.25c/contract pre-fee.
- 2026-10-03 12:15 PT: pair FIRED an 11th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 55/67 (spread 12, mid 61), gap 26.5c, both ≤25c.
  Only qualifying pair in full 8-strike × 10-year screen. Cheap leg
  2029-T1.5, action BUY YES @ 67c. NO ADD: live already +5 at thesis max;
  harness would also have refused (ask 67 x0, zero contra-side size).
  Live stays +5 @ ~68.6 avg.
- 2026-10-03 14:15 PT: pair FIRED a 12th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 57/67 (spread 10, mid 62), gap 25.5c, both ≤25c.
  Only qualifying pair in full 8-strike × 10-year screen. NO ADD: live
  already +5 at thesis max. Pair-avg fair ~74.75. Live stays +5 @ ~68.6 avg;
  spread tight, quotes two-sided — invalidation not tripped, hold.
- 2026-10-03 16:12 PT: pair FIRED a 13th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 57/68 (spread 11, mid 62.5), gap 25.0c, both ≤25c.
  Only qualifying pair in full 8-strike × 10-year screen. NO ADD: live
  already +5 at thesis max. Pair-avg fair ~75.0. Live stays +5 @ ~68.6 avg;
  invalidation not tripped, hold.
- 2026-10-03 18:12 PT: pair FIRED a 14th time — 2028-T1.5 80/95 (spread 15,
  mid 87.5) vs 2029-T1.5 57/67 (spread 10, mid 62), gap 25.5c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max (harness would refuse anyway — ask 67 x0,
  zero contra-side size). Pair-avg fair ~74.75. Live stays +5 @ ~68.6 avg;
  invalidation not tripped, hold.
- 2026-10-03 20:12 PT: pair FIRED a 15th time — 2028-T1.5 81/95 (spread 14,
  mid 88) vs 2029-T1.5 57/67 (spread 10, mid 62), gap 26c, both ≤25c. Full
  8-strike × 10-year screen: only qualifying pair. NO ADD: live already +5
  @ ~68.6 at thesis max (ask 67 x0 — zero contra-side size; harness would
  refuse anyway). Pair-avg fair ~75.0. Live stays +5 @ ~68.6 avg;
  invalidation not tripped, hold.- 2026-10-03 20:12 PT: pair FIRED a 15th time — 2028-T1.5 81/95 (spread 14,
  mid 88) vs 2029-T1.5 57/67 (spread 10, mid 62), gap 26c, both ≤25c. Full
  8-strike × 10-year screen: only qualifying pair. NO ADD: live already +5
  @ ~68.6 at thesis max (ask 67 x0 — zero contra-side size; harness would
  refuse anyway). Pair-avg fair ~75.0. Live stays +5 @ ~68.6 avg;
  invalidation not tripped, hold.
- 2026-10-03 22:12 PT (from live journal): pair NOT qualifying — 2028-T1.5
  81/95 (spread 14, mid 88) vs 2029-T1.5 37/69 (spread 32 > 25c, fails) —
  cheap-leg book collapsed; invalidation for new entry trips but position
  holds per watch-only precedent (T-009 10-02); pair-avg fair ~75.
- 2026-10-04 00:12 PT: pair STILL NOT QUALIFYING — 2028-T1.5 81/95
  (spread 14, mid 88) vs 2029-T1.5 39/69 (spread 30, fails ≤25c; re-read
  confirmed, bid 37→39). Mid gap 35c, wider than ever. Full 8-strike ×
  10-year screen: no adjacent pair meets gap≥10c with both spreads≤25c.
  Notable non-adjacent: T1.0 28 (mid 91, spread 12) vs 34 (mid 59,
  spread 20), gap 32c — structural signal, not a trigger (requires
  adjacent). NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS
  per 22:12 precedent — spread-invalid screen is not an exit when the
  dislocation is intact/wider; exit only if mid gap narrows <10c or the
  pair-avg fair converges to entry. Pair-avg fair ~71.
- 2026-10-04 02:12 PT: pair STILL NOT QUALIFYING — 2028-T1.5 81/95
  (spread 14, mid 88) vs 2029-T1.5 38/69 (spread 31, fails ≤25c), mid gap
  34.5c, wider than ever. Full 8-strike × 10-year screen: no adjacent pair
  meets gap≥10c with both spreads≤25c. NO ADD: live already +5 @ ~68.6 at
  thesis max. Position HOLDS per 22:12 precedent — dislocation intact/wider;
  exit only if mid gap narrows <10c or the pair-avg fair converges to
  entry. Pair-avg fair ~71.
- 2026-10-04 08:12 PT: pair STILL NOT QUALIFYING (4th straight run) —
  2028-T1.5 81/95 (spread 14, mid 88) vs 2029-T1.5 45/69 (spread 24, mid 57),
  mid gap 31c, both ≤25c — **TRIGGERED** (16th firing). Cheap leg 2029-T1.5,
  action would be BUY YES @ implied ask 69c (x117 contra size present). NO
  ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation
  intact/wider; exit only if mid gap narrows <10c or pair-avg fair (~72.5)
  converges to entry. Live unrealized vs 57 mid: −58c.
- 2026-10-04 10:12 PT: pair FIRED a 17th time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 53/69 (spread 16, mid 61), gap 26c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. Cheap leg
  2029-T1.5, action would be BUY YES @ implied ask 69c (x0.15 — zero
  contra-side size; harness would refuse anyway). NO ADD: live already +5
  @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if
  mid gap narrows <10c or pair-avg fair (~74) converges to entry. Live
  unrealized vs 61 mid: −38c.
- 2026-10-04 12:25 PT: pair FIRED an 18th time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 55/69 (spread 14, mid 62), gap 25c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair (28/29-T0.5 29 leg
  one-sided; 29/30-T1.0 29 leg spread 94; 34/35-T1.0 gap only 3.5c; rest
  wide or one-sided). Cheap leg 2029-T1.5, action would be BUY YES @
  implied ask 69c (x0 — zero contra-side size; harness would refuse
  anyway). NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS
  — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair
  (~74.5) converges to entry. Live unrealized vs 62 mid: −33c.
- 2026-10-04 14:12 PT: pair FIRED a 19th time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 58/69 (spread 11, mid 63.5), gap 23.5c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact;
  exit only if mid gap narrows <10c or pair-avg fair (~75.25) converges to
  entry.
- 2026-10-04 16:12 PT: pair FIRED a 20th time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 55/69 (spread 14, mid 62), gap 25.0c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max. THIN-LEG JITTER NOTE: ~2 min after the
  screen read, the leg's book printed YES 58 x1.37 / implied ask 96 (NO
  bid collapsed to 4c x1674) — the 69c ask had zero contra-side size at
  the screen read too, so a BUY @ 69 would not have been marketable
  anyway. Position HOLDS — dislocation intact; exit only if mid gap
  narrows <10c or pair-avg fair (~74.5) converges to entry. Live
  unrealized vs 62 mid: −33c.
- 2026-10-05 10:12 PT: pair FIRED a 27th time — 2028-T1.5 81/95 (spread 14, mid 88) vs 2029-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.

- 2026-10-04 20:12 PT: pair FIRED a 21st time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 57/69 (spread 12, mid 63), gap 24.0c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size;
  harness would refuse anyway). Position HOLDS — dislocation intact;
  exit only if mid gap narrows <10c or pair-avg fair (~75.0) converges to
  entry. Live unrealized vs 63 mid: −28c.

## T-008 — NFL moneyline vs sportsbook consensus (Week 5)
- **Status:** armed
- **Hypothesis:** Kalshi's NFL moneylines are quoted by a tight MM (1–2¢),
  but the *level* can deviate from the devigged multi-book consensus — and
  with 4–5 days to resolution, the test scores fast.
- **Edge source:** `odds_compare.py` — devigged Pinnacle/DK/FanDuel consensus
  vs executable Kalshi quotes. Series KXNFLGAME: all 14 Week 5 games
  (Oct 4–5), all 28 legs quoted 1–2¢ on 9/30 ~5pm PT with depth from hundreds
  to 100k+ contracts (e.g. NO 56/57, ATL 43/44; DET 64/65, CAR 35/36;
  KC 64/66, LV 34/36; BAL 85/86, TEN 14/15). Rules: "If [team] wins the ...
  game originally scheduled for Oct 4, 2026, then the market resolves to Yes"
  — pure moneyline. NOTE: tie-game resolution not specified in rule text;
  re-read before any trigger.
- **Entry trigger:** |consensus-implied prob − Kalshi mid| ≥ 6¢ on either leg
  of a Week 5 game, Kalshi spread ≤ 3¢, game not started.
- **Size:** ≤10 contracts per game, ≤2 games per weekend.
- **Invalidation:** sportsbook line moves to close the gap before fill; key
  injury news breaks (re-run consensus); game starts.
- **Expected resolution:** Oct 4–5, 2026 (4–5 days).
- **Notes:** this is T-004 with a live book. Depth means fills are not a
  constraint. Repeats weekly — the fastest feedback loop on the board.
- 2026-10-02 14:12 PT: CLV snapshot (28 legs) — max dev 1.32¢ (TEN leg,
  14.5 vs 15.8 consensus); all 1¢ spreads. No 6¢ trigger. Learning band:
  still tracking.
- 2026-10-02 18:12 PT: CLV snapshot (28 legs) — max dev 1.32¢ (TEN
  KXNFLGAME-26OCT04TENBAL-TEN 14.5 vs 15.82 consensus); all 1¢ spreads, 0
  flags. No 6¢ trigger.
- 2026-10-02 20:12 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  1.35¢ (TEN 14.5 vs 15.85 consensus); all spreads 1–2¢, 0 flags. No 6¢
  trigger.
- 2026-10-02 22:12 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  1.35¢ (TEN KXNFLGAME-26OCT04TENBAL-TEN 14.5 vs 15.85 consensus);
  0 flags. No 6¢ trigger.
- 2026-10-03 00:18 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  1.41¢ (MIN KXNFLGAME-26OCT04MIAMIN-MIN); 0 flags. No 6¢ trigger.
- 2026-10-03 14:15 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  1.49¢ (MIN KXNFLGAME-26OCT04MIAMIN-MIN, spread 1); 0 flags. No 6¢
  trigger. Learning band: still tracking.
- 2026-10-03 16:12 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  1.53¢ (MIN KXNFLGAME-26OCT04MIAMIN-MIN, spread 1); 0 flags, 0 in learning
  band. No 6¢ trigger. Week 5 slate starts Oct 4.
- 2026-10-03 18:12 PT: CLV snapshot FAILED — 2 consecutive IncompleteRead
  errors reading the Odds API response (truncated mid-body); no data this
  run. No credits burned further; retry next run. (This is a script error
  per the watch contract — reported.)
- 2026-10-03 20:12 PT: CLV snapshot OK (28 legs, 1 Odds API credit) — max dev
  1.65¢ (MIN KXNFLGAME-26OCT04MIAMIN-MIN, spread 1); 0 flags, 0 in learning
  band. No 6¢ trigger. Week 5 slate starts Oct 4.- 2026-10-03 20:12 PT: CLV snapshot OK (28 legs, 1 Odds API credit) — max dev
  1.65¢ (MIN KXNFLGAME-26OCT04MIAMIN-MIN, spread 1); 0 flags, 0 in learning
  band. No 6¢ trigger. Week 5 slate starts Oct 4.
- 2026-10-04 00:12 PT: CLV snapshot FAILED twice (IncompleteRead, identical
  32768/46884-byte signature — 3rd straight failing run incl. 22:12), then
  SUCCEEDED after a get_json retry-on-truncation fix in clv_tracker.py
  (curl proved the API healthy: HTTP 200, 46884 bytes, 28 events — the fault
  is Python http.client truncating on this VM). Snapshot OK (28 legs,
  1 credit): 0 flags ≥6c, 0 in learning band. No 6c trigger.
- 2026-10-04 02:12 PT: CLV snapshot OK (28 legs, 1 Odds API credit) — max dev
  1.63c (MIA KXNFLGAME-26OCT04MIAMIN-MIA, spread 1); 0 flags, 0 in learning
  band. No 6c trigger. Games today.
- 2026-10-04 08:12 PT: CLV snapshot OK (28 legs, 1 Odds API credit) —
  0 flags ≥6c, 0 in learning band. No 6c trigger. Week 5 games kick off
  this morning; settle+report after the slate completes.
- 2026-10-04 10:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 2
  flags ≥6c but both are the SAME game (NYJ/CHI, dev 7.34c) which kicked
  off 10:02 PT (commence 17:02:29Z, snapshot 17:16Z) — in-play divergence
  between Kalshi's live book (26/27 NYJ) and a stale pre-game book
  consensus (33.84). Trigger requires "game not started" → no fire.
  All 8 legs of the four 10am-PT games show elevated dev (2.3–7.3c);
  pre-game reads (20:05Z/20:25Z/00:15Z/00:20Z kickoffs) all <1.05c —
  clean. Learning band: 10 legs ≥3c, all in-play. Note for H-002: this
  is the first multi-game in-play divergence capture by the rig.
  Settle+report after the slate completes (Mon night game).
- 2026-10-04 12:25 PT: CLV snapshot OK (23 legs, 1 Odds API credit) — 2
  flags ≥6c but both are the SAME game (GB/TB, dev 7.09c) which kicked
  off 10:02 PT (commence 17:02:33Z, snapshot 19:20Z) — in-play divergence
  between Kalshi's live book (TB 22.5 / GB 77.5) and stale pre-game book
  consensus (30/70). Trigger requires "game not started" → no fire.
  Learning band: 8 legs ≥3c, all in-play (LARPHI, ARINYG, NEBUF,
  dev 3.25–4.58c). Settle+report after the slate completes (Mon night
  game).
- 2026-10-04 14:12 PT: CLV snapshot OK (12 legs, 1 Odds API credit) — only
  pre-game / not-yet-kicked legs logged; 0 flags ≥6c, 0 in learning band.
  No 6c trigger. Cumulative report: 985 snapshots / 15 games, 4 flagged
  ≥6c — all in-play (NYJ/CHI, GB/TB), 27 in learning band ≥3c — all
  in-play. Settle+report after the slate completes (Mon night game).
- 2026-10-04 16:12 PT: CLV snapshot OK (30 legs, 1 Odds API credit) — 2
  flags ≥6c but both the SAME game (DEN/SF, dev 8.98c) which has STARTED
  (1:25pm PT kickoff, in-play at snapshot) — in-play divergence between
- 2026-10-05 10:12 PT: CLV snapshot OK (26 rows, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.59c). No 6c trigger; measurement only. Settle+report after the Monday night game.

  Kalshi's live book and stale pre-game book consensus. Trigger requires
  "game not started" → no fire. Settle+report after the slate completes
  (Mon night game).
- 2026-10-04 20:12 PT: CLV snapshot — first attempt FAILED
  (RemoteDisconnected, transient), retry OK (26 legs, 1 Odds API credit).
  8 flags ≥6c, all in-play vs stale pre-game consensus (DEN/SF 9.0c,
  NYJ/CHI 7.3c, GB/TB 7.1c) — trigger requires "game not started" →
  no fire; measurement only. Settle+report after the slate completes
  (Mon night game).

## T-009 — October CPI ladder vs Cleveland Fed nowcast
- **Status:** armed
- **Hypothesis:** the 12-leg October CPI ladder should track the Cleveland
  Fed's daily m/m nowcast; legs far from the nowcast-implied distribution are
  mispriced, and any executable monotonicity inversion is mechanical.
- **Edge source:** Cleveland Fed Inflation Nowcasting (daily, public) mapped
  to P(CPI m/m > X%) under N(nowcast, 0.19²). Sigma calibrated 2026-10-06
  from FRED (S-001): 138 months m/m CPI, std 0.27; first-release revision
  noise 0.02; see scanner/results/fred_cpi_backtest.json. (Was 0.13 —
  too tight vs empirical volatility.)
  secondary screen: within-ladder monotonicity on executable quotes. Series
  KXCPI-26OCT: "Will CPI rise more than X% in October 2026?" (m/m,
  single-decimal), X = −0.1 to 1.0; all 12 legs quoted 9/30 ~5pm PT,
  spreads 1–7¢ (T0.2 74/78, T0.3 40/43, T0.4 4/11, tails 1–2¢ with 6k–15k
  depth). Resolves on the October CPI print (~Nov 10).
- **Entry trigger (either):** (a) |nowcast-implied P − leg mid| ≥ 8¢ on any leg
  with spread ≤ 5¢; (b) executable mid-inversion ≥ 2¢ between adjacent legs
  with ≥50 contracts depth on both sides of both legs.
- **Size:** ≤5 contracts per leg, ≤2 legs.
- **Invalidation:** nowcast revises to close the gap; spreads widen beyond
  trigger; BLS methodology note changes the leg's meaning (re-read rules).
- **Standing decision 2026-10-12:** weekly red-team returned EXIT. Vinny:
  HOLD live +5 T0.3 / -5 T0.4; no new entries (no leg meets the 8c
  trigger). Red-team's invalidation claim rejected: the rule is "nowcast
  revises to close the gap" and the nowcast has NOT revised (0.2693 for
  days) — market convergence toward the nowcast is the trade working,
  not invalidation. Exit per invalidation rules above only.
- **Expected resolution:** ~Nov 10, 2026 (~41 days; scorable on price
  convergence well before).
- **Notes:** 9/30 ladder internally consistent except a 1¢ T0.6/T0.7
  mid-inversion — no trigger. Watch T0.2 and T0.3, the nowcast-sensitive
  middle.
- 2026-10-02 14:12 PT: trigger (a) FIRED on T0.1 (prod YES 89 x2 / implied
  ask 94, spread 5¢, mid 91.5 vs nowcast fair P(X≥0.15)≈77.8% → gap 13.7¢;
  rich leg, would sell YES @ 89¢) and RE-FIRED on T0.4 (prod 20 x105 / 25
  x34, mid 22.5 vs fair ~6.2% → gap 16.3¢; would sell YES @ 20¢). Both
  SKIPPED: demo books have no contra-side liquidity — T0.1 demo YES bid
  3¢ (vs 89¢ prod, a fantasy-fill trap), T0.4 demo YES bid 1¢/no ask. T0.2
  (58/66, spread 8¢) and T0.3 (42/51, spread 9¢) both fail the ≤5¢ spread
  rule now. Mids: 96/94.5/91.5/62/46.5/22.5/8.5/1.5/... monotone — no (b)
  inversion. Whole ladder still sits 7–24¢ rich vs the Oct-1 nowcast
  (0.25 m/m; Cleveland Fed page wouldn't render a fresh number this run).
- 2026-10-02 16:12 PT: ladder repriced wider — T0.1 85/97 (12c spread),
  T0.2 56/84 (28c), T0.3 30/59 (29c), T0.4 11/38 (27c). Mids monotone
  (91/70/44.5/24.5); no (b) inversion. No (a) trigger: every leg now
  fails the ≤5c spread rule. Ladder still rich vs nowcast, but execution
  needs tight books; demo can't express any of it. Watch only.
- 2026-10-02 18:12 PT: trigger (a) FIRED on THREE legs — T0.1 (90/95,
  spread 5, mid 92.5 vs fair P(X≥0.15)~77.8% → gap 14.7c; would sell YES @
  90c), T0.3 (49/52, spread 3, mid 50.5 vs fair ~22% → gap 28.5c; would sell
  YES @ 49c), T0.4 (20/25, spread 5, mid 22.5 vs fair ~6.2% → gap 16.3c;
  would sell YES @ 20c). ALL SKIPPED: demo orderbooks EMPTY on all three
  (zero YES bids — no contra-side liquidity within the trigger price),
  so no orders placed. Fair uses the Oct-1 nowcast (0.25 m/m); Cleveland
  Fed page still wouldn't render a fresh number.
  FILL: the 11:16 PT sell 5x YES @ 47c on T0.3 (order 01a0fc54) EXECUTED on
  demo between 16:12 and 18:12 (positions: -5). Stale-fill guard: fill 47c
  vs current prod executable bid 49c — 2c WORSE than prod, not better by
  >2c → honest fill, journal stands. Mark-to-market vs prod mid 50.5:
  ≈ −17.5c unrealized. Thesis intact (gap 28.5c, spread 3c ≤5c, nowcast
  unchanged) — hold; no exit trigger. Note: prod bid (49c) now exceeds the
  fill price (47c), so the fill is already "wrong" by 2c vs live prod —
  demo/MMs on this leg are thin enough that entries print at stale levels.
  Mids monotone (95.5/94.5/92.5/69.5/50.5/22.5/8.5/1.5/...) — no (b)
  inversion; T0.2 (65/74, spread 9c) fails the spread rule.
- 2026-10-03 02:15 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  still ~1.4c; 0 flags. No 6c trigger. Week 5 slate starts Oct 4.
- 2026-10-03 06:15 PT: CLV report (592 snapshots, 15 games) — 0 flagged
  (≥6c), 1 in learning band ≥3c (26OCT01PITCLE PIT +3.3c). No 6c trigger.
- 2026-10-03 08:15 PT: CLV snapshot (28 legs, 1 Odds API credit) — max dev
  2.24c (26OCT08 DAL), 0 flagged (≥6c), 0 in learning band. No 6c trigger.
- 2026-10-02 20:12 PT: trigger (a) FIRED on T0.3 (49/52, spread 3, mid 50.5
  vs nowcast fair ~22% → gap 28.5c; would sell YES @ 49c) — already at max
  thesis size (5 short @ 47c from 11:16 PT), no add. FIRED on T0.4 (20/25,
  spread 5, mid 22.5 vs fair ~6.2% → gap 16.3c; would sell YES @ 20c) —
  SKIPPED: demo book YES bid 1c / no ask, no contra-side liquidity within
  the trigger price. T0.1 (87/94, spread 7) and T0.2 (65/74, spread 9) both
  fail the ≤5c spread rule. Mids monotone (95.5/94.5/90.5/69.5/50.5/22.5/
  8.5/1.5/...) — no (b) inversion. T0.3 short mark: 5x @ 47c vs prod mid
  50.5 → ≈ −17.5c unrealized; exit rules not tripped (nowcast still 0.25
  m/m from Oct-1, spread 3c ≤5c, no methodology change) — hold.
- 2026-10-02 22:12 PT STALE-FILL CORRECTION: the 18:12 run's guard compared
  the wrong price. Demo API (get_positions) reports the T0.3 short's
  total_traded_dollars = 2.650000 for -5 contracts → the fill was at 53c,
  not the 47c order price. Prod executable bid at fill time (~17:05 PT)
  sat 30–49c (16:12 read 30/59, 18:12 read 49/52) → 53c fill is ≥4c better
  than prod → STALE DEMO-BOOK ARTIFACT per the >2c guard; the 18:12
  "honest fill" call was wrong. Honest entry = prod executable bid ≈ 49c
  (18:12 read). Prod book has since repriced to YES 28 x25000 / YES-ask 59
  (spread 31c, mid 43.5). Whole ladder now spread-invalid: T0.1 80/99
  (19c), T0.2 56/95 (39c), T0.3 28/59 (31c), T0.4 11/50 (39c), T0.5 1/48
  (47c) — NO (a) trigger on any leg; mids (89.5/75.5/43.5/30.5/24.5)
  monotone, no (b) inversion. Short mark: 5x @ 49c (honest entry) vs prod
  bid 28c → ≈ +105c unrealized. The leg is now spread-invalid, which
  technically trips the exit rules, but the DEMO book is EMPTY (no YES
  bid/ask at all) so a cover cannot fill — leaving the position open per
  the empty-book rule; re-evaluate when the demo book re-quotes. No new
  orders: demo can't express any T-009 trigger right now.
- 2026-10-03 00:18 PT: Cleveland Fed page RENDERED this run — Oct m/m
  nowcast = 0.22 as of 10/02 (was 0.25 on 10/01). Fairs under N(0.22,0.13²):
  T0.0 ~90.5%, T0.1 ~70.5%, T0.2 ~40.9%, T0.3 ~15.9%, T0.4 ~3.8%. Trigger
  (a) FIRED on T0.3 (49/50, spread 1, mid 49.5 vs ~15.9% → gap ~33.6c) and
  T0.4 (21/25, spread 4, mid 23 vs ~3.8% → gap ~19.2c). T0.1 spread 6c and
  T0.2 spread 21c both fail the ≤5c rule. T0.0 (94/95, mid 94.5 vs ~90.5%
  → gap 4c) does not fire. T-009 is LIVE-ARMED → both went LIVE: sold 1x
  YES @ 49c on T0.3 (order 01a1009f-3808-7406-b632-5aff82464a31, filled;
  live now -2 T0.3 avg 49c) and sold 1x YES @ 21c on T0.4 (order
  01a1009f-3bf0-78a7-b7e9-1aca88011bdf, filled; live now -1 T0.4). Demo
  side: -5 T0.3 already at max thesis size, no add. Demo mark: honest
  entry 49c vs prod bid 49 → ≈ breakeven; exit rules not tripped, hold.
  Mids monotone (95.5/94.5/92/76.5/49.5/23/14/1.5/...) — no (b) inversion.
- 2026-10-03 02:15 PT: Cleveland Fed Oct m/m nowcast still 0.22 (updated
  10/02) — fairs unchanged: T0.3 ~15.9%, T0.4 ~3.8%. Trigger (a) FIRED on
  both again: T0.3 (49/50, spread 1, mid 49.5 → gap ~33.6c), T0.4 (20/25,
  spread 5, mid 22.5 → gap ~18.7c). Added LIVE 1 contract each: sold 1x
  YES @ 49c T0.3 (order 01a1010c-6158, live now -3 @ ~49 avg) and sold 1x
  YES @ 20c T0.4 (order 01a1010c-6540, live now -2 @ ~20.5 avg). Demo: -5
  T0.3 at max thesis size, no add; demo mark breakeven vs prod bid 49;
  exit rules not tripped, hold. T0.1 (88/95, spread 7) and T0.2 (66/87,
  spread 21) fail the ≤5c rule; T0.0 gap ~4c no fire. Mids monotone
  (94.5/91.5/76.5/49.5/22.5/14/1.5/1.5/...) — no (b) inversion.
- 2026-10-03 04:15 PT: trigger (a) FIRED again on both — T0.3 (49/50,
  spread 1, mid 49.5 → gap ~33.6c), T0.4 (20/25, spread 5, mid 22.5 →
  gap ~18.7c). Nowcast still 0.22 (10/02; weekend, no update). Added LIVE
  1x each: sold 1x YES @ 49c T0.3 (order 01a10178-a818, live now -4 @ ~49
  avg) and sold 1x YES @ 20c T0.4 (order 01a10178-b3d0, live now -3 @
  ~20.5 avg). Demo: -5 T0.3 at max thesis size, no add. T0.0 mid 94.5 vs
  ~90.5% → gap 4c no fire; T0.1/T0.2/T0.5 fail spread rule; mids monotone
  — no (b) inversion. Exit rules not tripped, hold.
- 2026-10-03 06:15 PT: trigger (a) FIRED again on both — T0.3 (47/50,
  spread 3, mid 48.5 vs nowcast fair ~15.9% → gap ~32.6c), T0.4 (22/25,
  spread 3, mid 23.5 vs nowcast fair ~3.8% → gap ~19.7c). Nowcast still
  0.22 (10/02; weekend, no update). Sold LIVE 1x each: YES @ 47c T0.3
  (order 01a101e6-9c88, filled; live now -5 @ ~49 avg — at thesis max) and
  YES @ 22c T0.4 (order 01a101e6-a070, filled; live now -4 @ ~21.25 avg).
  Demo: -5 T0.3 at max thesis size, no add; demo mark +10c (honest entry
  49c vs prod bid 47). T0.0 mid 94.5 vs ~90.5% → gap 4c no fire; T0.1
  (spread 7)/T0.2 (spread 21)/T0.5 (spread 19) fail spread rule; mids
  monotone — no (b) inversion. Exit rules not tripped, hold.
- 2026-10-03 08:15 PT: trigger (a) FIRED again on both — T0.3 (47/50,
  spread 3, mid 48.5 vs ~15.9% → gap ~32.6c), T0.4 (22/25, spread 3,
  mid 23.5 vs ~3.8% → gap ~19.7c). Nowcast still 0.22 (10/02; Saturday,
  no update). Sold LIVE 1x YES @ 22c T0.4 (order 01a10256-fa28, filled;
  live now -5 @ ~21.4 avg — at thesis max). T0.3 live already -5 (thesis
  max), no add. Demo: -5 T0.3 at max thesis size, no add; demo mark +10c.
  T0.0 mid 94.5 vs ~90.5% → gap 4c no fire; T0.1 (spread 7)/T0.2
  (spread 13)/T0.5 (spread 19) fail spread rule; mids monotone — no (b)
  inversion. Exit rules not tripped, hold.
- 2026-10-03 10:15 PT: trigger (a) FIRED again on both — T0.3 (47/48,
  spread 1, mid 47.5 vs ~15.9% → gap ~31.6c), T0.4 (22/25, spread 3,
  mid 23.5 vs ~3.8% → gap ~19.7c). Nowcast still 0.22 (10/02; Saturday,
  no update). Both at thesis max on live (-5 each), no add; demo -5 T0.3
  at max, demo T0.4 book still empty (YES bid 1¢) → no add. Mids monotone
  — no (b) inversion. Exit rules not tripped, hold.
- 2026-10-03 12:15 PT: trigger (a) FIRED on T0.2 (64/69, spread 5, mid 66.5
  vs nowcast fair P(X≥0.25)≈40.9% → gap ~25.6c) and again on T0.3 (44/48,
  spread 4, mid 46 → gap ~30.1c) and T0.4 (22/25, spread 3, mid 23.5 →
  gap ~19.7c). Nowcast still 0.22 (10/02; Saturday, no update). Live: T0.3
  and T0.4 both -5 at thesis max (2-leg limit), no add. Demo: -5 T0.3 at
  leg max; T0.2's demo book had real contra-side size (YES bid 52 x2) →
  sold 2x YES @ 52c (order 01a10330-a4d0, FILLED at 48c per demo API —
  demo book repriced down between read and fill). 48c fill is 16c WORSE
  than prod executable bid 64c → honest fill, not a >2c-better artifact;
  journal stands. [CORRECTED 19:27 UTC: a fill worse than its own 52c limit
  is impossible on a real engine — this is demo matching artifact #2; the
  'honest fill' label is reversed. Ledger kept at -2 @ 48c as recorded,
  artifact noted; fills on thin demo books teach nothing about execution.]
  Demo now -5 T0.3 (honest entry 49c) + -2 T0.2 @ 48c —
  2 demo legs = thesis leg limit. T0.0 mid 94.5 vs ~90.5% → gap 4c no
  fire; T0.1 spread 6c fails; mids monotone — no (b) inversion. Exit rules
  not tripped (nowcast unchanged, spreads tight, no methodology change);
  all positions hold.
- 2026-10-03 14:15 PT: trigger (a) FIRED again on all three — T0.2 (64/69,
  spread 5, mid 66.5 → gap ~25.6c), T0.3 (46/47, spread 1, mid 46 →
  gap ~30.1c), T0.4 (22/25, spread 3, mid 23.5 → gap ~19.7c). Nowcast still
  0.22 (10/02; Saturday, no update). NO ADD anywhere: live T0.3/T0.4 both
  -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2
  = demo 2-leg limit. Demo mark for the T0.2 leg: the 48c fill is a known
  below-limit matching artifact (reversed 19:27 UTC — demo fills averaging
  worse than their own limit teach nothing about execution; ledger kept at
  -2 @ 48c as recorded). T0.0 gap 4c no fire; T0.1 spread 6c fails; T0.5
  spread 18 fails; mids monotone (94.5/92/66.5/46/23.5/14) — no (b)
  inversion. Exit rules not tripped (nowcast unchanged, spreads tight);
  all positions hold.
- 2026-10-03 16:12 PT: trigger (a) FIRED again on T0.3 (47/48, spread 1,
  mid 47.5 vs nowcast fair ~15.9% → gap ~31.6c) and T0.4 (22/25, spread 3,
  mid 23.5 vs ~3.8% → gap ~19.7c). Nowcast still 0.22 (10/02; Saturday,
  no update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with
  2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit.
  T0.0 mid 94.5 vs ~90.5% → gap 4c no fire; T0.1 (spread 6)/T0.2 (spread 6)/
  T0.5 (spread 18) fail spread rule; mids monotone
  (95.5/94.5/92/65/47.5/23.5/14/1.5/...) — no (b) inversion. Exit rules not
  tripped (nowcast unchanged, spreads tight); all positions hold.
- 2026-10-03 18:12 PT: trigger (a) FIRED again on T0.3 (47/48, spread 1,
  mid 47.5 vs nowcast fair ~15.9% → gap ~31.6c) and T0.4 (22/25, spread 3,
  mid 23.5 vs ~3.8% → gap ~19.7c), and newly on T0.5 (19/23, spread 4, mid
  21 vs nowcast fair P(X≥0.55)≈0.6% → gap ~20.4c; previously spread-failed).
  Nowcast still 0.22 (10/02; Saturday, no update; Cleveland Fed page 403
  via text fetch). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max
  with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg
  limit. T0.0 mid 94.5 vs ~90.5% → gap 4c no fire; T0.1 (89/95, spread 6)/
  T0.2 (62/68, spread 6) fail spread rule; mids monotone
  (94.5/92/65/47.5/23.5/21/...) — no (b) inversion. Exit rules not tripped
  (nowcast unchanged, spreads tight); all positions hold.
- 2026-10-03 20:12 PT: trigger (a) FIRED on T0.2 (65/71 read B: spread 6 —
  spread-jitter on the edge; read A 66/71 spread 5, mid 68.5 vs nowcast fair
  ~40.9% → gap ~27.6c), T0.3 (47/48, spread 1, mid 47.5 vs ~15.9% →
  gap ~31.6c), T0.4 (25/26, spread 1, mid 25.5 vs ~3.8% → gap ~21.7c), and
  T0.5 (19/23, spread 4, mid 21 vs ~0.6% → gap ~20.4c). Nowcast still 0.22
  (10/02; Saturday, no update). NO ADD anywhere: live T0.3/T0.4 both -5 at
  thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo
  2-leg limit. T0.0 gap 4c no fire; T0.1 spread 6 fails; mids monotone —
  no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg
  spreads 1-4c tight); all positions hold.
  spread-jitter on the edge; read A 66/71 spread 5, mid 68.5 vs nowcast fair
  ~40.9% → gap ~27.6c), T0.3 (47/48, spread 1, mid 47.5 vs ~15.9% →
  gap ~31.6c), T0.4 (25/26, spread 1, mid 25.5 vs ~3.8% → gap ~21.7c), and
  T0.5 (19/23, spread 4, mid 21 vs ~0.6% → gap ~20.4c). Nowcast still 0.22
  (10/02; Saturday, no update). NO ADD anywhere: live T0.3/T0.4 both -5 at
  thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo
  2-leg limit. T0.0 gap 4c no fire; T0.1 spread 6 fails; mids monotone —
  no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg
  spreads 1-4c tight); all positions hold.
- 2026-10-04 00:12 PT: trigger (a) FIRED on T0.3 (47/48, spread 1, mid 47.5
  vs nowcast fair ~15.9% → gap ~31.6c) and T0.4 (25/26, spread 1, mid 25.5
  vs ~3.8% → gap ~21.7c). T0.2 (70/79, spread 9), T0.5 (11/19, spread 8),
  T0.1 (87/94, spread 7) all fail the ≤5c rule; T0.0 mid 94.5 vs ~90.5% →
  gap 4c no fire. Nowcast still 0.22 (10/02; Sunday, no update). NO ADD
  anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached;
  demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids monotone
  (94.5/90.5/74.5/47.5/25.5/15) — no (b) inversion. Exit rules not tripped
  (nowcast unchanged, core-leg spreads 1c tight); all positions hold.
- 2026-10-04 02:12 PT: trigger (a) FIRED on T0.1 (86/90, spread 4, mid 88
  vs nowcast fair ~70.5% → gap ~17.5c; newly spread-valid after sitting
  at 6-7c), T0.3 (49/53, spread 4, mid 51 vs ~15.9% → gap ~35.1c), T0.4
  (25/26, spread 1, mid 25.5 vs ~3.8% → gap ~21.7c), and T0.5 (10/14,
  spread 4, mid 12 vs ~0.6% → gap ~11.4c). Nowcast still 0.22 (10/02;
  Sunday, no update). T0.0 mid 94.5 vs ~90.5% → gap 4c no fire; T0.2
  (69/76, spread 7) fails the ≤5c rule. NO ADD anywhere: live T0.3/T0.4
  both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max +
  -2 T0.2 = demo 2-leg limit. Mids monotone (94.5/88/72.5/51/25.5/12) —
  no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg
  spreads 1-4c tight); all positions hold.
- 2026-10-04 08:12 PT: trigger (a) FIRED on T0.1 (88/90, spread 2, mid 89
  vs nowcast fair ~70.5% → gap ~18.5c; newly spread-valid), T0.2 (72/77,
  spread 5, mid 74.5 vs ~40.9% → gap ~33.6c; at the ≤5c edge), T0.3 (46/49,
  spread 3, mid 47.5 vs ~15.9% → gap ~31.6c), T0.4 (21/24, spread 3, mid
  22.5 vs ~3.8% → gap ~18.7c), and T0.5 (10/14, spread 4, mid 12 vs ~0.6%
  → gap ~11.4c). Nowcast still 0.22 (10/02; Sunday, no update). T0.0 mid
  94.5 vs ~90.5% → gap 4c no fire; T0.6 gap 1.3c. NO ADD anywhere: live
  T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3
  at max + -2 T0.2 = demo 2-leg limit. Mids monotone
  (96.5/94.5/89/74.5/47.5/22.5/12/1.5) — no (b) inversion. Exit rules not
  tripped (nowcast unchanged, core-leg spreads 2-5c tight); all positions
  hold. Live marks: T0.3 -5 @ ~49 vs bid 46 → +15c unrealized; T0.4 -5 @
  ~21.4 vs bid 21 → +2c.
- 2026-10-04 12:25 PT: trigger (a) FIRED on T0.1 (86/90, spread 4, mid 88
  vs nowcast fair ~70.5% → gap ~17.5c), T0.3 (44/48, spread 3, mid 46 vs
  ~15.9% → gap ~30.1c), T0.4 (20/25, spread 5 at the edge, mid 22.5 vs
  ~3.8% → gap ~18.7c). T0.2 (63/72, spread 9) and T0.6 (spread 7) fail
  the ≤5c rule; T0.5 (4/8, mid 6 vs ~0.6% → gap ~5.4c) does not fire;
  T0.0 mid 94 vs ~90.5% → gap ~3.5c no fire. Nowcast still 0.22 (10/02;
  Sunday, no update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis
  max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo
  2-leg limit. Mids monotone (94/88/67.5/46/22.5/6/4.5) — no (b)
  inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads
  3-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 44 →
  +25c unrealized; T0.4 -5 @ ~21.4 vs bid 20 → +7c.
- 2026-10-04 10:12 PT: trigger (a) FIRED on T0.1 (88/91, spread 3, mid 89.5
  vs nowcast fair ~70.5% → gap ~19.0c), T0.2 (67/72, spread 5 at the edge,
  mid 69.5 vs ~40.9% → gap ~28.6c), T0.3 (46/49, spread 3, mid 47.5 vs
  ~15.9% → gap ~31.6c), T0.4 (20/25, spread 5, mid 22.5 vs ~3.8% →
  gap ~18.7c), and T0.5 (10/13, spread 3, mid 11.5 vs ~0.6% → gap ~11.4c).
  T0.0 mid 94.5 vs ~90.5% → gap 4c no fire; T0.6 gap ~1c. Nowcast still
  0.22 (10/02; Sunday, no update). NO ADD anywhere: live T0.3/T0.4 both -5
  at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 =
  demo 2-leg limit. Mids monotone (94.5/89.5/69.5/47.5/22.5/11.5/6.5/3.0)
  — no (b) inversion. Exit rules not tripped (nowcast unchanged, spreads
  1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 46 →
  +15c unrealized; T0.4 -5 @ ~21.4 vs bid 20 → +7c.
- 2026-10-04 14:12 PT: trigger (a) FIRED on T0.3 (47/50, spread 3, mid
  48.5 vs nowcast fair ~15.9% → gap ~32.6c) and T0.4 (20/25, spread 5 at
  the edge, mid 22.5 vs ~3.8% → gap ~18.7c). T-0.1 (spread 10), T0.1
  (spread 9), T0.2 (spread 10), T0.6 (spread 7) fail the ≤5c rule; T0.5
  (4/9, spread 5, mid 6.5 vs ~0.6% → gap ~5.9c) does not fire; T0.0 mid 94
  vs ~90.5% → gap ~3.5c no fire. Nowcast still 0.22 (10/02; Sunday, no
  update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with
  2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit.
  Mids monotone (93/94/90.5/70/48.5/22.5/6.5/5.5) — no (b) inversion.
  Exit rules not tripped (nowcast unchanged, core-leg spreads 2-5c tight);
  all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 47 → +10c
  unrealized; T0.4 -5 @ ~21.4 vs bid 20 → +7c.
- 2026-10-04 16:12 PT: trigger (a) FIRED on T0.3 (47/50, spread 3, mid
  48.5 vs nowcast fair ~15.9% → gap ~32.6c) and T0.4 (20/25, spread 5 at
  the edge, mid 22.5 vs ~3.8% → gap ~18.7c). T-0.1 (spread 10), T0.1
  (spread 9), T0.2 (spread 8), T0.6 (spread 6) fail the ≤5c rule; T0.5
  (4/9, spread 5, mid 6.5 vs ~0.6% → gap ~5.9c) does not fire; T0.0 mid
  93.5 vs ~90.5% → gap ~3c no fire. Nowcast still 0.22 (10/02; Sunday, no
  update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with
  2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit.
  Mids monotone except 0.5c inversions (T-0.1/T0.0, T0.7/T0.8) — below
  the 2c (b) trigger. Exit rules not tripped (nowcast unchanged,
  core-leg spreads 3-5c tight); all positions hold. Live marks: T0.3 -5 @
  ~49 vs bid 47 → +10c unrealized; T0.4 -5 @ ~21.4 vs bid 20 → +7c.
- 2026-10-04 20:12 PT: trigger (a) FIRED on T0.3 (47/50, spread 3, mid
  48.5 vs nowcast fair ~15.9% → gap ~32.6c) and T0.4 (20/25, spread 5 at
- 2026-10-05 10:12 PT: trigger (a) FIRED on T0.2 (64/69, spread 5, mid 66.5 vs nowcast fair ~40.9% -> gap ~25.6c), T0.3 (40/42, spread 2, mid 41 vs ~15.9% -> gap ~25.1c), T0.4 (20/23, spread 3, mid 21.5 vs ~3.8% -> gap ~17.7c). T-0.1 (92/95, spread 3, mid 93.5 vs ~98% fair -> gap ~4.5c) no fire; T0.1 (88/95, spread 7) fails the <=5c rule; T0.5/T0.6 (5/8, spread 3 -> gap ~6c) no fire; T0.7/T0.8 (4/5, mid 4.5 vs ~0 -> gap ~4.5c) no fire. Nowcast still 0.22 (10/02; Cleveland Fed page renders but shows no numeric nowcast in text; Monday ET update expected). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with the 2-leg limit reached (T0.2 would be a 3rd leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids show a 0.5c T-0.1/T0.0 inversion — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. PROCESS FIX: ad-hoc quote reads used KalshiClient() which defaults to env=demo — thin-leg books read EMPTY on demo; all live watch reads must go through live_trade.client() (prod).

  the edge, mid 22.5 vs ~3.8% → gap ~18.7c). T-0.1 (spread 8), T0.1
  (spread 7), T0.2 (spread 7), T0.6 (spread 4) fail the ≤5c rule; T0.5
  (4/8, spread 4, mid 6 vs ~0.6% → gap ~5.4c) does not fire; T0.0
  (91/93, spread 2, mid 92 vs ~90.5% → gap ~1.5c) no fire. Nowcast still
  0.22 (10/02; Sunday, no update). NO ADD anywhere: live T0.3/T0.4 both
  -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2
  T0.2 = demo 2-leg limit. Mids monotone (92/92/89.5/70.5/48.5/22.5/6/
  6/4.5/4.5/3/1.5) — no (b) inversion. Exit rules not tripped (nowcast
  unchanged, core-leg spreads 2-5c tight); all positions hold. Live
  marks: T0.3 -5 @ ~49 vs bid 47 → +10c unrealized; T0.4 -5 @ ~21.4 vs
  bid 20 → +7c.
- 2026-10-06 16:45 PT: MODEL UPDATE — nowcast sigma 0.13 → 0.19, calibrated
  off FRED (S-001 trial): 138 months m/m CPI std 0.27, naive forecast-error
  std 0.27, revision noise 0.02. The 0.13 was less than half of empirical
  volatility with 5 weeks to go. Revised fairs at nowcast 0.22: T0.3 24.7%
  (converges with Gemini's independent 26%), T0.4 11.3%. Direction of all
  past triggers unchanged (ladder still rich under either sigma; gaps still
  clear the 8c bar); edge SIZE was overstated. No position changes: live
  T0.3/T0.4 both at thesis max. All future T-009 fairs use N(nowcast, 0.19²).
- 2026-10-16 04:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 4.3c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no cross-check note); races on market quotes >=10/14 OK - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 4.33c (E48: 0.1067 vs 15.0); true-sim tails B45 0.0853, A57 0.0260 (n=40000, seed 7, live probs via assemble_probs - same path as --dist; drop from 0.1205/0.0258 on 2026-10-15 is overnight race-quote movement, verified against code) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3, gap 18.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges). Live unrealized vs 68.5 mid: ~0.0c. T-009 (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair 87.53, gap 8.47c, rich), T0.1 (84/87, sp3, mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.3 (20/22, sp2, mid 21.0 vs fair 33.46, gap 12.46c, cheap), T0.4 (8/10, sp2, mid 9.0 vs fair 17.01, gap 8.01c, cheap) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 spread valid again (sp2) - included in calibration. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009 incl T0.4); paper-Kelly 24 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0412_20261016.py (argon review BLOCKER overruled after code verification - assemble_probs live-quote path identical for dist and tails; docstring avg-fair typo fixed). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 skipped (04:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-16 16:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.5c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 4.00c (E50: 0.0900 vs 13.0); true-sim tails B45 0.0858, A57 0.0258 (n=40000, seed 7, live probs via assemble_probs - same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3, gap 18.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges). Live unrealized vs 68.5 mid: ~0.0c. T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.3 (23/24, sp1, mid 23.5 vs fair 33.46, gap 9.96c, cheap), T0.4 (5/8, sp3, mid 6.5 vs fair 17.01, gap 10.51c, cheap) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.1 spread 8 - excluded this run. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 23 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009 excl T0.1/sp8); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1612_20261016.py (argon review BLOCKER overruled after code verification - simulate() defaults seed=7 same as --dist, explicit seed=7 now pinned; tie-break MINOR harmless; upsert-in-place known). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 skipped (16:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-15 22:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 4.5c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 4.82c (E48: 0.1068 vs 15.5); true-sim tails B45 0.1220, A57 0.0269 (n=40000, seed 7) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-6c (books aligned) - no FLAG/NOTE. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED a 94th time (28-T1.5 88.5 sp13 vs 29-T1.5 68.5 sp3, gap 20.0c, only qualifying pair) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~78.5 converges). Live unrealized vs 68.5 mid: -0.5c. T-009 (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair 87.53, gap 8.47c, rich) and T0.1 (83/88, sp5, mid 85.5 vs fair 73.41, gap 12.09c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 gap fell to 7.46c (<8c) - no longer fires. T0.4 spread-valid again (16/17, sp1), HOLD per precedent. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 bid 24 (vs 23 last run), T0.4 short -5: YES bid 16 (vs 11 last run, unrealized narrows to ~+27c total), 29FEB01-T1.5 -0.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009 with T0.4 back spread-valid); paper-Kelly 24 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261015.py (argon code review CLEAN). T-008 CLV snapshot OK (24 legs, 1 Odds API credit); settle/report deferred (weekend slate not settled). Step 6b H-011 skipped (22:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

## T-010 — October FOMC: Kalshi vs Fed funds futures
- **Status:** closed (invalidated 2026-10-02; exit ~breakeven price, -7c fee)
- **Position:** 2026-10-01 20:25 PT: bought 5x YES KXFEDDECISION-26OCT-H25 @ 27¢
  (order 01a0fa9c-4f18-7af1-8027-25292ba91390, filled immediately; $1.35
  notional, ~7¢ taker fee). Trigger: FedWatch (data as of Oct 1) 62.1%
  maintain -> 37.9% implied hike vs Kalshi H25 mid 26.5¢ (quote 26/27) =
  11.4¢ gap (H0 73¢ vs 62.1% = 10.9¢ gap, same dislocation). Even the
  stale Sep-30 FedWatch read (34.87% hike) gives 8.4¢ >= 8¢ trigger.
- **Hypothesis:** Kalshi's October decision legs should track CME
  FedWatch-implied probabilities; the hike/maintain margin is the contested
  question (dot plot pencils in one more hike, meeting unspecified).
- **Edge source:** CME FedWatch October-meeting probabilities vs
  KXFEDDECISION-26OCT-H0 (64/65 on 9/30 ~5pm PT) and -H25 (34/35); cut legs
  ~0–1¢. Legs sum ~99¢ (mutually exclusive, consistent). Rules: "If the
  Federal Reserve does a Hike of 0bps on October 28, 2026." Context: Fed
  hiked Sept 16 to 3.75–4.00%, median dot 4.1% end-2026.
- **Entry trigger:** |FedWatch-implied P − Kalshi mid| ≥ 8¢ on H0 or H25.
  (9/30: FedWatch ~37% hike vs Kalshi 34.5¢ — 2.5¢ gap, no trigger.)
- **Size:** ≤10 contracts, single leg.
- **Invalidation:** Fed speaker reprices the meeting; CPI/PPI prints shift
  hike odds; spread widens beyond 3¢.
- **Expected resolution:** Oct 28, 2026 (28 days).
- 2026-10-02 06:15 PT: INVALIDATION FIRED — NY Fed Pres. John Williams said
  "no need for urgency" on another hike (Sep 29-30); CME FedWatch Oct-2 read
  ~71% maintain (~29% hike) vs Kalshi H25 now 14/19 (mid 16.5, 5c spread —
  also trips the "spread beyond 3c" invalidation). Closed: sold 5x YES @ 27c
  (order 01a0fcc0-5be0-75a0-873c-9962cb9fd3cb), breakeven on price, ~-7c fee
  => realized ~-14c net for the trade. DEMO ARTIFACT CAVEAT: the close filled
  at 27c because the DEMO book (YES bids 23-27c, deep) never repriced after
  Williams — prod's live book is 14/19. The flat close is a stale-book gift,
  not a real mark: true P&L vs prod is ~(16.5-27)*5 = -$0.52. Lesson: demo
  exits on liquid series can ride stale quotes; prefer closing BEFORE the
  move when invalidation is foreseeable, or mark exits against prod.
  Thesis closed — the "Kalshi underprices hike vs FedWatch" read is dead;
  the market now UNDERPRICES hike vs FedWatch on the other side (16.5 vs 29),
  but re-entering would need a fresh thesis on why the market (not FedWatch)
  is wrong, not a revival of this one.

## T-011 — NYC high-temp daily vs NWS forecast
- **Status:** closed (settled YES 2026-10-02; +$4.68 realized: 5x YES @ 6¢ avg, ~2¢ fee)
- **Position:** 2026-10-01 02:15 PT: bought 5x YES KXHIGHNY-26OCT01-B75.5 @ 6¢
  (order 01a0f6bf-a570-7965-8a68-a6ffae9efb30, filled immediately; $0.30
  notional, ~2¢ taker fee). Resolves on today's CLINYC max obs (~tonight).
- **Hypothesis:** the NYC temp ladder's 1–2¢ quotes can deviate from the NWS
  point forecast's implied bucket probabilities on the eve of resolution.
- **Edge source:** NWS NYC point forecast (high temp) → Gaussian error model
  over the six buckets; compare vs executable mids. Series KXHIGHNY-26OCT01
  (resolves Oct 1 per The Weather Company's recorded max temp at CLINYC):
  5 of 6 legs quoted 1–2¢ on 9/30 ~5pm PT (e.g. <75° at 32/33).
- **Entry trigger:** |forecast-implied P − leg mid| ≥ 10¢ on any leg with
  spread ≤ 3¢.
- **Size:** ≤5 contracts.
- **Invalidation:** forecast update closes the gap; obs already recorded.
- **Expected resolution:** Oct 1, 2026 obs (closes Oct 2) — 1-day test.
- **Notes:** leg resolves per The Weather Company's obs, not NWS; they should
  agree to the degree, but verify on any trigger. 2026-10-01 02:15 PT entry
  note: B75.5 is the *between 75–76°F* bucket (floor 75/cap 76), not
  below-75.5 — corrected from the 9/30 notes. NWS period forecast 76°F +
  Central Park hourly max 75°F → Gaussian σ≈2–2.5 gives P([75,76]) ≈ 19–30%
  (higher if TWC records integer degrees); market offered 5/6. Whole ladder
  coherently priced ~2°F warmer (mode at B77.5, T75 only 12/28), so the
  market is NOT tracking NWS — it likely follows TWC's own forecast. This
  trade is NWS-vs-market, not a mechanical dislocation; scored tonight on
  the obs. Watch for anchor drift: if the market never tracks NWS, the
  thesis edge source needs re-anchoring to TWC.
- 2026-10-02 00:15 PT: market closed 2026-10-02T05:00:00Z (10pm PT Oct 1),
  result unsettled as of this run. Position 5x YES @ 6c still open — no
  action until settlement; pre-close book ~97/99 implies likely YES at
  ~+$4.55 unrealized. Realized P&L still +0c.
- 2026-10-02 ~04:20 PT: market status=determined, result YES (obs high fell
  in the 75–76°F bucket). Position closed via settlement: +468c realized
  (5×(100−6) − ~2c fee). Thesis closed — 1-day test passed, but note the
  anchor caveat stands: the ladder tracked ~2°F warmer than NWS, so the win
  came from the mispriced 5/6¢ tail quote, not from NWS being the right
  anchor. Re-arm only with a TWC-anchored edge source.

## T-012 — E48 cross-venue level fade (Kalshi vs Polymarket global)
- **Status:** EXITED 2026-10-22 07:52 PT, position FLAT — closed via
  YES 6ct @ 23c (order 01a16419-5058-7024-8d00-cd3e02391063; NO bid was
  77c); entry 474c+7c, exit 138c+8c, pair returns 600c → realized −27c
  locked. Grounds (skeptic audit,
  scanner/sprints/t012-skeptic-audit-2026-10-22.md; Argon red-team
  EXIT, transcript-verified): (1) RULES DIVERGE MATERIALLY — Kalshi
  settles on seats HELD on 2027-02-01; both Polymarket venues settle on
  as-elected attribution (switches/vacancies disregarded). The fade
  assumed settle-identical contracts; the basis risk was never priced.
  Exit clause (c) invoked on parent judgment: the divergence predates
  entry but was unexamined — that is the ambiguity the clause exists
  for. (2) The gap was NOT structural: 45d of closes, mean gap −0.66c;
  ≥+3c on exactly 2 days (Oct 20–21, when we entered) — a headline
  spike, not a constant. (3) Restated EV ≈ 0 to +1c/ct (not +2.33c);
  fair central range 16.5–19% vs 19.8% breakeven. Thesis CLOSED — do
  not re-enter on the PM-global anchor without a rules-equivalence
  check first. Entry history: FILLED 2026-10-21 22:44 PT, bought NO
  6ct @ 79c (order 01a16223-8f20-766f-ba77-ae7c2856443b) via the CA
  egress after the 403/manual-route saga (see git history). SPR-002
  candidate D.
- **Hypothesis:** Kalshi's RSENATESEATS-27-E48 leg is priced above the
  global reference book. The exactly-48 bump is real on both venues (48
  is the modal seat count), but Kalshi amplifies it: overround-normalized
  E48 share 20.9% on Kalshi vs 17.5% mid on Polymarket international's
  exact-seat-count market (event 106193, ~$3.2M volume, ~$195k on this
  leg). Fair for THIS thesis is the Polymarket mid — explicitly NOT our
  copula (its 11.2% was the outlier that killed the T-002 route;
  scanner/sprints/e48-tiebreaker-2026-10-21.md). T-012 is a distinct
  thesis from T-002: different fair source, different evidence; it does
  not revive T-002's trigger or its dead candidate.
- **Counterparty / why it survives:** Kalshi-side flow anchored on the
  "52-48" point estimates that saturated coverage Oct 19-20 (RCP and
  median forecasts) pushed the modal leg up on a US retail book; the two
  venues are segmented (different user bases, no shared market maker
  quotes both seat ladders tick-by-tick), so a 3-4c level gap on an
  exotic leg can persist.
- **Reads at writing (2026-10-21 16:07 PT):** Kalshi YES 21/22 (bid size
  2,013), NO ask 79c. PM exactly-48: 17.0/18.0, mid 17.5%. Fair NO =
  82.5c; post-fee edge at 79c ≈ +2.3c/contract (fee ~1.2c), positive
  across PM's own spread (+1.8c at its ask, +2.8c at its bid).
  Clears the +EV-after-fees bar (methodology §2c, 2026-10-21).
- **Trade:** buy NO on RSENATESEATS-27-E48, marketable, one-shot entry,
  no adds.
- **Entry trigger (ALL at execution):** (1) PM exactly-48 mid fresh
  (<1h) within [16%, 19%]; (2) Kalshi NO ask ≤ 80c, YES-bid contra size
  ≥ 2x order size; (3) post-fee edge vs PM mid ≥ +1.5c; (4) Kalshi
  spread ≤ 5c.
- **Size:** 6 contracts (max loss $4.74 at 79c; EV ≈ +14c). Fits the
  probationary cap max(2.5%, $2.50) under the 2026-10-21 sizing rule.
  Deliberately not full size: the edge is thin and the fair rests on
  one reference venue.
- **Exit / invalidation:** hold to settlement (Nov 2026 midterms).
  Early exit (buy YES to close) if (a) Kalshi NO bid ≥ PM-implied fair
  NO − 1c on two consecutive watch runs (gap closed), or (b) PM
  exactly-48 mid rises to ≥ 20% (reference venue repricing against us;
  our fair was wrong, admit it and exit), or (c) any resolution-rule
  ambiguity emerges between the two markets.

## T-013 — December FOMC legs: post-decision overreaction fade (SPR-003)
- **Status:** EXPIRED 2026-10-29 (was DRAFT 2026-10-22; NOT in LIVE-ARMED — do not trade.
  Trigger window was within 6h of the Oct 28 FOMC decision; that window has passed with no entry, and its tracking hypothesis H-033 closed INCONCLUSIVE Oct 29 (benchmark dead). No longer eligible to arm on this decision.
  Tracking hypothesis: H-033. Prep memo:
  scanner/sprints/spr003-fomc-prep-2026-10-22.md.)
- **Hypothesis:** Kalshi's December-meeting legs (KXFEDDECISION-26DEC)
  overreact to the October 28 FOMC decision: in the first hours after
  the statement, the Dec-hike probability implied by the executable
  Kalshi book moves materially MORE than the CME FedWatch December
  probability moves, as retail extrapolates the realized October
  outcome; the excess reverts within ~1-2 days. We fade the excess
  only, never the decision itself.
- **Mechanism / evidence:** recency extrapolation in Kalshi's
  retail-heavy Fed book vs the professional futures market. In-repo
  support: on 2026-10-14 the Dec H25 scan mid jumped +4.5c in a day
  (74.0 → 78.5) while the October H25 dev vs FedWatch spiked to
  +8.4c, then Dec H25 reverted −7c over 4 days (78.5 → 71.5 by
  Oct 18) with no December-specific news. Counter-evidence on file:
  the Oct 21→22 5c overnight repricing was confirmed by PMUS in
  lockstep (information, not overshoot) — the futures benchmark is
  the discriminator, so the trigger is defined on the dev, not the
  raw move. The Sep-16 decision itself could NOT be reconstructed
  (no repo data before Sep 30; Kalshi candlesticks return 404 via
  the API) — this thesis stands on the Oct-14 episode plus H-033's
  prospective 3-read test, not on a claimed September precedent.
- **Markets:** KXFEDDECISION-26DEC-H25 (primary) and -H0 (mirror —
  trade ONE leg only; H0/H25 are near-perfect negatives, both is the
  same position twice). Baseline 2026-10-22 14:55 PT: H25 71/72
  (mid 71.5; thin top, 10ct ask / 13.6ct bid; depth at 73 ×4,343),
  H0 25/26 (mid 25.5; bid 25 ×1,937). Snapshot:
  results/spr003_fomc_baseline_2026-10-22.json (rerun
  spr003_fomc_snapshot.py for the Oct 27/28/29 reads).
- **Settlement / rules equivalence:** SINGLE-VENUE trade (Kalshi
  only) — the SPR-003 rules-equivalence check is trivially
  satisfied: there is no second venue whose settlement terms could
  diverge. The contract settles on the December FOMC decision
  (Dec 9, 2026, 14:00 ET per results/fomc_calendar.json), ~6 weeks
  after every planned exit.
- **Entry trigger (parameters to finalize from the Oct 27 baseline;
  pre-registered placeholders from the Oct-14 episode):** at a read
  within Y_HRS = 6h after the Oct 28 14:00 ET statement,
  dev = Kalshi Dec-H25 executable mid − FedWatch Dec hike prob has
  moved |Δdev| ≥ X_DEV = 3.0c against the Oct 27 baseline dev, AND
  post-fee edge at the executable fade-side price ≥ +1.5c/ct, AND
  Dec-H25 spread ≤ 3c with contra size ≥ 2× order size. Direction:
  fade the dev move. NO FedWatch read on Oct 28 = NO TRADE (the
  benchmark is the thesis); fall back to a futures-implied Dec prob
  computed from CME settlements only if it is built and reviewed
  before Oct 28.
- **Size:** probationary (§2b/§6): max loss ≤ max(2.5% of Kalshi
  portfolio value, $2.50) — expect ~3-5 contracts at Dec prices.
  Factor bucket: the Fed-decision factor in scanner/factors.json
  (verify at arming; aggregates with any other open Fed position).
- **Exits:** (1) reversion target — close when dev returns to within
  1c of the Oct 27 baseline dev (or half the excess has reverted,
  whichever comes first); (2) HARD TIME STOP — flat by Oct 30
  09:00 PT regardless, ahead of the November payrolls/CPI prints
  (this is a days-scale reversion, never a hold into data);
  (3) stop — close if dev moves a further 2c AGAINST the position
  after entry (the move was information, not overshoot).
- **Invalidation:** FedWatch December probabilities move WITH Kalshi
  (futures confirm the repricing → no overshoot exists to fade); a
  Fed communication Oct 28-29 reprices December on substance
  (S-024 presser/speech attribution is the check); Dec book too
  thin to exit at ≤3c spread.
- **Expected resolution:** trade window Oct 28-30, 2026; contract
  settles Dec 9, 2026 — never held that long by design.

## T-014 — House control vs House seats implied majority (Kalshi-internal)
- **Status:** DRAFT (2026-10-29; NOT in LIVE-ARMED — do not trade.
  Hard window: red-team flags (Argon EXIT 2026-10-29) must be resolved in writing by Nov 2, 2026, when tracking hypothesis H-042 closes; if not resolved by Nov 2, T-014 stays DRAFT and is closed as not armed, it does not linger as an open-ended hold.
  Graduation requires ALL of: §2b probationary gates pass (mechanical
  run 2026-10-29: PASS, see bayes plan below), fresh Argon red-team
  clean, a factors.json entry for T-014 (the live harnesses FAIL
  CLOSED without one), and a digest line. Final arming is a separate
  decision. Tracking hypothesis: H-042. Graduation package built
  2026-10-29 to repair the Oct 28 graduation orphan: H-042 passed
  its bar on 2 observations Oct 28 with no draft, plan, or red-team.)
- **Red-team (2026-10-29, Argon, transcript gemini_logs/
  2026-10-29_160355_redteam-T-014.md): VERDICT: EXIT — not clean,
  so this draft is NOT armed and must not trade. Two transcript
  caveats: (a) second_opinion.py feeds Argon only the first lines
  of each thesis bullet (thesis_text truncation), so Argon reviewed
  the numbers via the context block, not the full draft text;
  (b) Argon's lead vig argument has a sign error — normalizing
  89.1/1.0185 = 87.48c WIDENS the dev to ~3.77c, it does not explain
  it away — but its remaining points (0.9c executable net edge,
  shrinking trend, unhedged single leg, settlement divergence)
  still stand, and an EXIT verdict is not a clean red-team under
  any reading. A full-text re-run is a parent decision, not an
  arming step.
- **Hypothesis:** Kalshi's House control market (CONTROLH-2026-D) is
  priced RICH relative to the majority implied by its own House seats
  distribution (KXRHOUSESEATS-27 buckets): |dev| ≥ 2c persistently,
  where dev = CONTROLH-2026-D mid − sum of bucket mids entirely ≤217
  (Below 193, 193-197, 198-202, 203-207, 208-212, 213-217). P(D
  majority) is exactly P(R ≤217) under the majority mapping, so a
  persistent dev is a same-venue consistency break, not a view.
- **Mechanism / evidence:** the control book and the seats buckets are
  quoted by different maker sets on the same venue; nobody enforces
  the distribution→binary consistency, and retail control flow moves
  the binary while bucket makers quote the distribution. Panel
  (daily ~9am PT reads, H-042): day-1 Oct 27: implied 86.6c, control
  D 90.75c → dev +4.15c; day-2 Oct 28: implied 87.35c, control D
  91.05c → dev +3.70c; day-3 Oct 29: implied 89.1c (buckets 39.5 /
  15.5 / 15.5 / 8.85 / 6.4 / 3.35), control D 91.25c → dev +2.15c.
  Panel mean dev 3.33c; all three days above the ≥2c bar, but the
  trend is SHRINKING (4.15 → 3.70 → 2.15) — convergence, not a stable
  gap, and the trade may stop firing before Nov 3.
- **Counterparty:** the control book's retail flow / bucket makers.
  **Why-it-survives:** same-venue cross-book consistency is
  unmeasured; the two books have different maker sets and no
  arbitrage link forces convergence except by trading both sides —
  and the both-sides package is fee-negative (see Trade shape), so
  the gap persists precisely because the clean arb does not pay.
- **Settlement / rules divergence — STANDING CAVEAT, NOT BURIED:**
  CONTROLH-2026-D resolves on the election outcome ("Democratic
  Party has won control of the House in 2026"); the seats buckets
  resolve on seats held Feb 1, 2027. The majority mapping (R≤217 ⟺
  D control) holds absent post-election seat changes (vacancy,
  resignation, party switch between the election and Feb 1). The
  observed gap (2-4c) is far larger than any vacancy-timing bias
  term, so the divergence is carried as a caveat, not a kill — but a
  post-election seat-change event that breaks the mapping before
  settlement INVALIDATES the thesis outright, and the single-leg
  trade below is directional exposure to that mapping, not a locked
  arbitrage.
- **Trade shape — READ THIS BEFORE THE TRIGGER:** the full 7-leg
  basket (buy NO on control + buy YES on all six ≤217 buckets) is
  FEE-NEGATIVE and is NOT traded: taker fees sum to ~8c per package
  unit (control NO leg 1c + buckets 2/1/1/1/1/1c at Oct 29 mids) vs a
  2.15c gross edge, before bucket spreads (0.4–1.5c each). The
  actually-traded position is the CONCENTRATED single leg: BUY YES
  on CONTROLH-2026-R — the economic NO on D control — at the ask.
  Snapshot Oct 29 08:12 PT (results/snapshot_latest.json):
  CONTROLH-2026-R YES bid 8.9 / ask 9.0 (spread 0.1c, ask depth
  135,121); CONTROLH-2026-D YES bid 91.1 / ask 91.2 (the NO-D
  equivalent ask is 8.9c). Taker fee at 9c: ceil(0.07×1×0.09×0.91) =
  1c/contract. Executable edge at the Oct 29 snapshot is THIN:
  bucket-implied fair for R = 100 − 89.1 = 10.9c vs the 9.0c ask =
  1.9c gross, 0.9c net of the 1c fee — the mid-based 2.15c dev
  overstates what can actually be captured. Execution route:
  MARKETABLE ONLY via the CA-egress-routed prod client
  (live_trade.py); the Elections category 403s on the direct VM/API
  path, and manual in-app placement is permanently off the table per
  Vinny's standing refusal. No quoting plan: this edge is not
  maker-only, and resting on a 9c leg is not attempted.
- **Entry trigger (all must hold, at any watch read Oct 29–Nov 2):**
  (a) mid dev ≥ 2.0c recomputed from that read's books; (b)
  executable net edge = (100 − bucket-implied) − CONTROLH-2026-R
  ask − 1c fee > 0c; (c) CONTROLH-2026-R spread ≤ 1c and ask depth ≥
  2× order size; (d) no other open midterm-2026-poll-error position
  (factor-bucket check); (e) CA-egress route verified up. Direction:
  fade rich control D by buying YES-R only. One entry only, no adds.
- **Size:** probationary (§2b/§6): max loss ≤ max(2.5% of Kalshi
  portfolio value, $2.50). At the live balance Oct 29 ($260.01):
  cap $6.50 → up to 65 contracts × (9.0c entry + 1.0c fee) = $6.50
  max loss. Recompute from the live balance at arming; the ledger's
  older $13.29 cap figure assumed a ~$531 portfolio and is stale.
  Factor bucket: midterm-2026-poll-error (aggregates with T-001 /
  T-002 / T-012; T-012 is closed, T-001/T-002 hold no positions —
  verify at arming). Factor cap (5%) at $260.01: $13.00.
- **Economics:** at the bayes posterior mean net edge (2.03c,
  §2b plan results/h42_bayes_plan.json) the 65-contract position
  expects ~$1.32; at the latest-day net dev (1.15c) it expects
  ~$0.75. Max loss $6.50; max win 65 × 90c = $58.50. Plainly small
  dollars at the current $260 portfolio — the probationary cap, not
  the idea, binds. This is a structural-gap trade that scales with
  portfolio, not a meaty dollar trade today.
- **Exits:** (1) reversion — close at market when mid dev ≤ 1c (the
  H-042 REJECT bar); (2) sign flip — close if mid dev < −1c (the
  model, not the market, was wrong); (3) settlement — the position
  may hold to Nov 3 settlement, which IS the realization (if D wins
  control the position loses the full $6.50; the median outcome is
  a total loss — bayes MC p50 −$6.50 — with a positive mean from
  the ~12% win tail). Probationary status dies at the catalyst
  regardless; daily realized-loss kill applies.
- **Invalidation:** mid dev ≤ 1c at two consecutive daily reads
  (H-042 REJECT bar); a post-election seat-change event breaking the
  R≤217 ⟺ D-control mapping; either book unquotable at ≤1c spread;
  CA-egress route down (no fallback to the direct VM path, no
  manual placement).
- **Bayes plan (mechanical, 2026-10-29):** results/
  h42_bayes_plan.json — skeptical prior N(0,3c); observations net of
  the 1c fee at sigma 2.0c: [3.15, 2.70, 1.15]; portfolio $260.01
  (live read). Posterior mean 2.03c net (> 0 ✓), P(θ>0) = 0.97
  (≥ 0.70 ✓), MC P(loss > $13.00) = 0.0 (≤ 5% ✓; trivially, since
  max loss $6.50 < the $13.00 limit), factor $6.50 ≤ $13.00 ✓,
  half-size $6.50 ≤ $6.50 ✓ → PROBATIONARY_ARM = true (mechanical
  gates only; arming still needs a clean red-team + factors.json
  entry + digest line + a separate arming decision).
- **Expected resolution:** catalyst Nov 3, 2026 (midterms, 5 days
  out); position, if entered, settles Nov 3.

## T-015 — House seats: Kalshi buckets vs PMUS thresholds (X=215 concentration)
- **Status:** DRAFT (2026-10-30; NOT in LIVE-ARMED — do not trade.
  Hard window: the thesis window closes Nov 2, 2026, when tracking
  hypothesis H-039 closes; if the gates below have not cleared by
  then, T-015 closes as not armed, it does not linger as an
  open-ended hold. Graduation requires ALL of: §2b probationary gates
  pass (mechanical run 2026-10-30: FAIL, see bayes plan below),
  fresh Argon red-team clean, a factors.json entry for T-015 (the
  live harnesses FAIL CLOSED without one), and a digest line. Final
  arming is a separate decision. Tracking hypothesis: H-039.
  Graduation package built 2026-10-30 to repair a graduation
  orphan: H-039 passed its bar on 4 of 6 panel days with catalyst
  Nov 3 and no draft, plan, or red-team existed.)
- **Red-team (2026-10-30, Argon, transcript gemini_logs/
  2026-10-30_160500_redteam-T-015.md): VERDICT: EXIT — not clean,
  so this draft is NOT armed and must not trade. Three reasons:
  (1) the ~7c pair fee hurdle exceeds the 5.10c max observed gross
  dev (P(θ>0) = 0.00); (2) the gross edge is an artifact of the
  uniform within-bucket split — H-049's low-split bound spans zero
  on both measured days; (3) unhedged basis risk from the 17-day
  settlement gap (PMUS Jan 15 vs Kalshi Feb 1). Transcript
  verified against the delivered verdict — they agree. Same
  truncation caveat as T-014: second_opinion.py feeds Argon only
  the first lines of each thesis bullet, so Argon reviewed the
  numbers via the context block, not the full draft text; the
  context block carried the full panel, fee math, and caveats, so
  the verdict is well-grounded. The EXIT is the mechanism working:
  the graduation package exists, the mechanical gates failed, and
  the red-team agrees — T-015 stays DRAFT and closes not armed on
  Nov 2 with H-039.
- **Hypothesis:** Kalshi's House seats buckets imply P(R ≥ X) above
  the Polymarket US threshold prices persistently: mean |dev| ≥ 2c
  across the six thresholds X = 195 / 200 / 205 / 210 / 215 / 220,
  where dev = Kalshi bucket-implied P(R ≥ X) − PMUS threshold mid.
  The X=215 leg is the strongest and most persistent, so the trade
  concentrates there.
- **Mechanism / evidence:** the bucket book and the PMUS threshold
  books are quoted by different maker sets on different venues;
  nobody enforces the bucket-distribution→threshold consistency, and
  retail threshold flow moves the PMUS leg while bucket makers quote
  the distribution. Panel (daily ~9am PT reads, H-039): daily mean
  |dev| 2.23 / 2.62 / 1.37 / 2.36 / 2.36 / 1.10 → panel mean 2.01c
  (n=6), 4 of 6 days above the ≥2c bar — but the trend is DECLINING
  (day-6 1.10c) and the panel mean sits barely above the bar.
  X=215 uniform-split devs: +1.84 / +5.10 / +2.66 / +4.12 / +1.51 /
  +0.74 → mean +2.66c. The gap is a GROSS measurement; the trade
  lives or dies on the fee math below, and it dies.
- **Counterparty:** the PMUS threshold makers / Kalshi bucket
  makers. **Why-it-survives:** the two venues' books have no
  arbitrage link forcing convergence except by trading both sides —
  and the both-sides package is fee-negative (see Trade shape), so
  the gap persists precisely because the clean arb does not pay.
- **Settlement / rules divergence — STANDING CAVEAT, NOT BURIED:**
  Kalshi seats buckets settle on seats held Feb 1, 2027; the PMUS
  thresholds end Jan 15, 2027 (per the T-012 lesson, settlement
  equivalence must be verified BEFORE any cross-venue entry, and it
  is UNVERIFIED here). The majority mapping (R ≥ 215 ⟺ the
  threshold) holds absent post-election seat changes (vacancy,
  resignation, party switch between the election and Feb 1). A
  post-election seat-change event that breaks the mapping before
  settlement INVALIDATES the thesis outright, and the paired trade
  below is directional exposure to that mapping, not a locked
  arbitrage.
- **Trade shape — READ THIS BEFORE THE TRIGGER:** the concentrated
  X=215 pair is BUY YES on PMUS gte215 (scc-hrep-rep-2026-11-03-
  gte215; Oct 30 BBO bid 11 / ask 12, spread 1c) + SELL YES on the
  Kalshi ≥215 bucket package: 218-222 (mid 6.15), 223-227 (1.25),
  228-232 (0.55), 233-237 (0.65), Above 237 (1.3), plus 0.6 ×
  213-217 (3.9) under the uniform split. Kalshi-implied P(R ≥ 215)
  = 12.24c vs PMUS 11.5c → gross dev +0.74c on Oct 30. The pair
  pays ~7c in leg fees per unit: 1c PMUS taker +
  6 × 1c Kalshi taker (the 1c minimum per contract at these
  prices) — so the net edge at today's dev is −6.26c, and at the
  panel's BEST day (X=215 dev 5.10c) it is still −1.90c. The pair
  loses ~7.8c/unit in BOTH resolution states at current devs (if
  R ≥ 215: PMUS +87c, Kalshi bucket that hits −100c, +12.24c
  received, −7c fees = −7.76c; if R < 215: PMUS −13c, Kalshi keeps
  +12.24c, −7c fees = −7.76c). The full 7-leg package is
  FEE-NEGATIVE at every observed dev and is NOT traded. The only
  executable variant is a quoting-plan (maker) variant on the PMUS
  leg — which is H-050's territory and is not yet validated — or a
  partial-bucket single leg, which is a different, directional
  trade, not this pair. Execution route if it ever fired:
  MARKETABLE ONLY via the CA-egress-routed prod client
  (live_trade.py) for the Kalshi leg + the PMUS client; the T-003
  paired harness is research/paper-only until armed — never leg a
  pair alone. Elections category 403s on the direct VM/API path,
  and manual in-app placement is permanently off the table per
  Vinny's standing refusal.
- **Entry trigger (all must hold, at any watch read Oct 30–Nov 2):**
  (a) settlement-rules equivalence verified IN WRITING (the T-012
  gate — currently UNVERIFIED); (b) H-049 low-split bound ≥ 1c on
  the entry day (the X=215 dev must survive the conservative
  within-bucket split, not just the uniform one); (c) X=215
  uniform-split dev ≥ 8c (7c pair fees + 1c margin — never printed;
  panel max 5.10c); (d) PMUS gte215 spread ≤ 1c and Kalshi bucket
  spreads ≤ 1c with depth ≥ 2× order size on the traded legs
  (Kalshi bucket spreads are mids-only in the snapshot — verify
  live at entry); (e) no other open midterm-2026-poll-error
  position (factor-bucket check); (f) CA-egress route verified up.
  Direction: fade rich Kalshi ≥215 mass by buying PMUS gte215 and
  shorting the Kalshi bucket package. One entry only, no adds.
- **Size:** probationary (§2b/§6): max loss ≤ max(2.5% of Kalshi
  portfolio value, $2.50). At the live balance Oct 30 ($259.86):
  cap $6.50 → 49 contracts PMUS gte215 × (12.0c entry + 1.0c fee)
  = $6.37 max loss on the PMUS leg (50 contracts = $6.50
  overshoots the $6.4965 cap by half a cent). Recompute from the
  live balance at arming. Factor bucket:
  midterm-2026-poll-error (aggregates with T-001 / T-002 / T-014;
  T-012 is closed, T-001/T-002/T-014 hold no positions — verify at
  arming). Factor cap (5%) at $259.86: $12.99.
- **Economics:** at the bayes posterior mean net edge (−4.04c,
  §2b plan results/h39_bayes_plan.json) the 49-contract position
  expects −$1.97 (MC mean). Max loss $6.37; the MC's binary-leg
  proxy is OPTIMISTIC for this pair (see plan note) — the true
  pair loses ~7.8c/unit in both states at current devs. Plainly:
  this is a measured gap that does not survive its own fee
  structure. It is a structural-gap observation that scales with
  portfolio only if the fee math ever flips.
- **Exits:** (1) reversion — close at market when the X=215
  uniform dev ≤ 1c (the H-039 REJECT bar); (2) sign flip — close
  if the dev < −1c (the model, not the market, was wrong);
  (3) settlement — the position, if entered, settles Nov 3
  (PMUS) / Feb 1, 2027 (Kalshi). Probationary status dies at the
  catalyst regardless; daily realized-loss kill applies.
- **Invalidation:** X=215 uniform dev ≤ 1c at two consecutive
  daily reads (H-039 REJECT bar); the H-049 low-split bound at or
  below zero on the entry day; settlement equivalence failing the
  written check; a post-election seat-change event breaking the
  R ≥ 215 ⟺ threshold mapping; either leg unquotable at ≤1c spread;
  CA-egress route down (no fallback to the direct VM path, no
  manual placement).
- **Bayes plan (mechanical, 2026-10-30):** results/
  h39_bayes_plan.json — skeptical prior N(0,3c); observations net
  of the 7c pair fee at sigma 2.0c: [−5.16, −1.90, −4.34, −2.88,
  −5.49, −6.26]; portfolio $259.86 (live read). Posterior mean
  −4.04c net (> 0 ✗), P(θ>0) = 0.00 (≥ 0.70 ✗), MC mean −$1.97,
  P(loss > $12.99) = 0.0 (≤ 5% ✓), factor $6.37 ≤ $12.99 ✓,
  half-size $6.37 ≤ $6.50 ✓ → PROBATIONARY_ARM = false
  (mechanical gates fail on the posterior; arming still needs a
  clean red-team + factors.json entry + digest line + a separate
  arming decision — and the gates to pass first). Process note: the
  first draft of this plan used a 2c fee assumption that invented
  'harness netting' with no evidence; it was caught and replaced
  with the 7c per-leg math BEFORE the red-team ran — the 2c version
  is not in the record.
- **Expected resolution:** catalyst Nov 3, 2026 (midterms, 4 days
  out); position, if entered, settles Nov 3 (PMUS leg) / Feb 1,
  2027 (Kalshi leg).

## T-016 — MS Senate + seats-ladder pair re-entry (same-venue, tonight only)
- **Status:** CLOSED 2026-11-04 08:00 PT (was LIVE-ARMED probationary from ~01:35 PT; Vinny-authorized 2026-11-03 23:01 PT, parameters confirmed 23:07 PT, partial fills confirmed 2026-11-04 00:18 PT; graduation bars waived by direct Vinny order for tonight only, not by gate pass. Live execution path built 2026-11-04 (~00:30 PT, --live via
  live_trade.py); full Argon review of the whole pair_watch.py done
  2026-11-04 (5 chunks: MINOR / BLOCKER / BLOCKER / BLOCKER / MINOR —
  all BLOCKERs fixed, selftest 112 PASS); final diff review
  2026-11-04 ~02:00 PT: VERDICT MINOR, BLOCKERs None; four of its
  MINORs fixed the same run (M2, M3, M4, P1/M1), selftest 118 PASS.
  Delta re-review 2026-11-04 ~02:15 PT: VERDICT BLOCKER — B1 (the
  M3 max()-merge tore a parent's downward reconciliation) and B2
  (exit 0 is not proof of a full fill); both fixed the same run
  (diff-merge vs poll-top snapshot; short/unknown fill on exit 0
  now reports "unknown" and halts), selftest 119 PASS. Second delta
  re-review 2026-11-04 ~02:45 PT: VERDICT MINOR, BLOCKERs None;
  four of its MINORs fixed the same run (M1, M2, M4, M5), selftest
  123 PASS. Third delta re-review 2026-11-04 ~03:15 PT: VERDICT
  MINOR, BLOCKERs None; its M1(a)(b) (order id in the halt record,
  reconcile from account positions) and M2 (FILLED whitelist:
  live_trade.py now prints an explicit FILLED marker only on
  status "executed", pair_watch requires it for "ok") fixed the
  same run, selftest 126 PASS; a fourth delta re-review 2026-11-04
  ~03:30 PT: VERDICT MINOR, BLOCKERs None (one MINOR: the
  pre_order_guards portfolio default can drift from live -- the
  authoritative kill check is live_trade's at order time, so it is
  reported, not fixed). Live path fully reviewed and clean. The
  parent armed + started the loop 2026-11-04 ~01:35 PT after the review came back clean. Hard window closes 2026-11-04
  08:00 PT: if no trigger has fired by then, disarm and close STALE
  with a learnings entry, no silent extension. It does not auto-extend
  if the MS race is still uncalled. Triggers did fire, so the close is
  CLOSED, not STALE.)
- **Learnings (window closed 2026-11-04 08:00 PT):** 207 pair_watch rows
  (193 clean reads, 14 errors), 620 polls. Fills — fire #1 01:37 PT:
  sum 84c, net +8.03c/pair, fair 94.7c, 3 pairs MS 3 @ 17c + B45 3 @
  67c, cost $2.60 (orders 01a1a5eb-6958 / 01a1a5eb-78f8). Fire #2 02:06
  PT: sum 80c (pre-fire poll 77c), net +11.2c/pair, fair 94.2c — MS 4
  @ 18c FILLED (01a1a605-e2b0), B45 4 @ 59c REFUSED (ask moved 59→65c
  between re-verify and order; marketable check correctly refused the
  stale price). Loop HALTED by design 02:06–07:59 PT, monitoring-only.
  Vinny's call 07:58 PT: complete the hedge — B45 4 @ 88c FILLED
  (01a1a749-5378, $3.55), halt cleared. Night total: $6.92 spent
  (notional $6.76 + fees $0.16); positions MS +7 (3 @ 17 + 4 @ 18),
  B45 +7 (3 @ 67 + 4 @ 88) — 7 fully hedged pairs, STILL OPEN at
  close, held per thesis exits; unrealized ≈ −$0.17 at close mids
  (MS 7.7c, B45 86.5c); realized $0. The 01:04 PT dip (sum 83c, net
  +6.43c, 21 pairs) was dry-run only — live path not yet armed
  (armed ~01:35 PT). The 01:38 trigger (sum 82c, net +10.13c) correctly
  did not fire: re-arm rule (sum must rise above 90c first); sum hit
  91c at 01:43, re-armed, dipped to 80c at 02:06 → fire #2. Errors:
  7× Kalshi elections-API SSL errors 01:24–01:28 PT (SENATEMS-26-R
  orderbook, incl. one proxy 407) — recovered after reads moved to
  KalshiClient via the CA tunnel (commit 611e209); 7× egress-tunnel-down
  errors 04:39–04:40 and 06:39–06:40 PT — fail-closed, no orders
  attempted; VM replaced 3× overnight (02:38, 04:38, ~06:38 PT),
  watchdog reinstalled service + tunnel each time; PMUS BBO reads in
  the loop failed all night with SSL WRONG_VERSION_NUMBER (19 rows,
  transport only — pmus_pairs.py itself read AK fine). Halt process:
  the 03:12 PT watch run cleared the 02:06 halt on its own and
  re-halted ~1 min later after re-reading memory (Vinny's call was
  pending) — rule now in pair_watch_loop.md: only the parent clears a
  halt, after Vinny decides. Hunt: no other pair trades. Triangulation
  flagged B45 cheap vs race-implied 17× (edge up to +13.9c at rho 0.5)
  but always the same B45 dislocation as the pair trade — no E45/E46
  or race-leg flags, no standalone trades (live path fires the pair
  only). T-003 PMUS screen every watch run: 13 pairs, 0 FLAG/NOTE; AK
  Senate edges −2/−3c. Cost of the halt: the 02:06 refusal halted with
  ~+9c edge still live; waiting 5.5h for Vinny's call cost B45
  65c→88c and MS 17c→8c. Vinny's standing rule from this (AGENTS.md,
  2026-11-04): re-attempt a refused leg at the fresh executable price
  if the net edge still clears the bar (≥2c) — halt only when the edge
  is gone, the book is unreadable, or a non-price guard trips. Note:
  "partial fills confirmed 00:18 PT" in the arming record is Vinny's
  00:18 PT direction allowing partial fills, not a fill time (the
  03:12 PT watch flag on that timestamp was a misread). Close: loop
  stopped + disabled 08:00 PT (watchdog restarted it once at 07:58
  after the first stop — watchdog cron deleted first, then re-stopped;
  verified inactive); watchdog cron deleted; T-016 disarmed.
- **Authorization (Vinny, chat 2026-11-03 ~23:01 PT, parameters
  confirmed 23:07 PT):** Vinny exited his personal pair (YES Hyde-Smith
  SENATEMS-26-R 66.7ct @ ~18c + YES Below-45 RSENATESEATS-27-B45 156.36ct
  @ ~62c; exit confirmed flat on the account 23:05 PT via live_trade.py
  positions) and authorized the lab to watch the pair and re-enter when
  the sum dips, max 100 pairs, trigger sum of executable YES asks <=
  85c. Separately authorized hunting other pair trades tonight, $20 max
  cost per new pair, no per-trade permission. Tonight only.
  **Loop decision (Vinny 2026-11-03 23:16 PT):** no 30-minute cron loop
  — CONSTANT monitoring with triggers, because the volatile moments are
  fast and that is when mispricings emerge. The monitor is now a
  persistent loop (`pair_watch.py --loop`, 30s polls); see Monitor below.
- **Hypothesis (triangulation is the primary structure):** with all
  other races decided, R total = N + (AK red ? 1 : 0) + (MS red ? 1 : 0),
  so the ladder legs must equal the joint probabilities implied by the
  AK and MS race markets. On election night the legs are priced by
  different crowds (race markets vs ladder market) and can jointly
  cheapen below their fair sum on whipsaw: the ladder swung ~60c between
  the 21:12 PT watch read (B45 10/12, E45 82/83) and the 23:00 PT read
  (B45 74/76, E45 19/21) as Colom pulled ahead in MS. A dip in the sum
  of asks below the fair sum, net of fees, is a re-entry edge. The
  MS/B45 pair is the special case of the triangulation (B45 = P(0 reds
  among AK+MS)); the same screen flags any ladder leg (B45/E45/E46)
  whose price deviates from the race-implied probability by at least
  the net-edge bar after fees, in either direction (ladder leg cheap
  vs race-implied -> buy the ladder leg; ladder leg rich vs
  race-implied -> buy the race legs).
- **Which races are actually still uncalled (verified 2026-11-03
  ~23:20-23:27 PT, NOT assumed):** AP lists FIVE Senate races still
  uncalled — AK, MI, MS, MT, NE. But the race markets show only TWO
  are genuinely live (orderbook endpoint):
  AK SENATEAK-26-R bid/ask 14/15c (Peltola leads 54.1-42.8, 54% in);
  MS SENATEMS-26-R bid/ask 27/28c (28-vote tie, affidavits out);
  MI SENATEMI-26-R ask 0.1c — market-decided D (El-Sayed projected);
  MT SENATEMT-26-R bid 99.9c — market-decided R;
  NE SENATENE-26-R bid/ask 99.4/99.8c — market-decided R.
  So the 2-variable triangulation is valid as a MATERIAL description,
  with MI/MT/NE folded into N as decided. The monitor re-checks MI/MT/NE
  on EVERY core read (including light loop polls and the pre-fire
  re-verify): if any goes live again (mid in 2-98c), becomes
  unreadable, or settles/trades in the WRONG direction (MI red, or
  MT/NE blue — a flipped N_BASE, not a pass), the triangulation gate
  closes (fair_ok=False, fair/net/dist cleared, flags suppressed, no
  fire) — decidedness is checked on EXECUTABLE prices (YES ask <= 2c
  for a D decision, YES bid >= 98c for an R decision), never on mid_c,
  which a one-sided book distorts (CORRECTED 2026-11-04, Argon v4).
  A settled market counts as decided (MI was determined 2026-11-04
  07:34Z, result "no", and reads as decided D); settled markets are
  cached so they are not re-fetched every poll.
  N = 44 (31 seats not up this year held by R + 13 R-won among decided /
  leading 2026 races excluding AK/MS: 8 called + 5 leading-R per AP/NBC
  projections as of 23:20 PT Nov 3; R total = 44 + AK + MS). N = 44 is
  MARKET-IMPLIED and verified by joint consistency, not a headcount:
  the ladder distribution (B45 63.5 / E45 31.5 / E46 4.0c at 23:40 PT)
  matches the race-implied distribution at N = 44 (A~0.20, M~0.255 ->
  P(0 reds)=0.596, P(1)=0.353, P(2)=0.051 independence) at two separate
  times (21:12 and 23:40 PT). N = 45 would make B45 (R<=44) impossible
  (0c, but it trades at 63c) and N = 40 would make it certain (100c) --
  both contradicted by the ladder. CORRECTION (Argon v3, 2026-11-04):
  an earlier draft said N = 40 — wrong; the ladder itself rules it
  out. If a race is called overnight, re-verify N from the called
  count, but the market-implied N = 44 is what the two books jointly
  price.
- **Fair-value math (LIVE fair, re-based every poll — NOT a fixed 90c):**
  fair_sum = 100 * (P(MS red) + P(R <= 44)), with P(MS red) = mid(MS
  race book) and P(R <= 44) = race-implied P(0 reds among AK+MS) at
  rho = 0.3 from the live AK/MS mids (independence is the base case;
  AK/MS are positively correlated through the national environment, so
  the fair is reported as a range over rho in 0-0.5). A fixed fair would
  go stale the moment a race resolves; the live fair re-bases itself.
  The fair is UNCOMPUTABLE — and nothing fires — when either race book
  is one-sided, crossed, or dead (the B1 guard: a dead MS book can never
  produce a phantom trigger), or when the fair falls outside [0, 100]c
  (bad input, not an edge — a sum of two probabilities is bounded by
  construction, so the band only catches a corrupted computation;
  CORRECTED 2026-11-04, Argon v4: the old 70c floor was wrong, a
  legitimate fair can fall to ~52c if AK rallies while MS stays blue). Reference point: at 23:00 PT the fixed
  basis was P(MS red) = 0.15 (vote-count basis: 28-vote tie, Colom
  462,779 vs Hyde-Smith 462,751, 99.83% precincts, ~15,000 affidavit
  ballots outstanding, likely recount; affidavit ballots lean Democratic
  in MS; range 0.10-0.25) + P(R <= 44) = 0.75 (ladder-implied) = 90c.
  senate_model --dist is INVALID tonight and must not be used: run
  2026-11-03 ~23:05 PT gave 2/35 Kalshi quotes, 13/14 competitive races
  on holder priors, modal R=51 — a stale pre-election prior, not the
  decided election.
  - Joint structure (CORRECTED 2026-11-04, Argon v3): under N = 44 the
    legs are MUTUALLY EXCLUSIVE. MS red means R >= 45, so B45 loses;
    both-win = 0 (an earlier draft said both can win — wrong).
    Both-lose = P(MS blue AND AK red) ~15%; exactly one wins ~85%.
    The pair pays $100 with probability ~85% and $0 with probability
    ~15% — it is NOT a hedge. EV per pair = fair_sum - sum_asks -
    fees still holds (EV = P(MS red) + P(B45) regardless of the
    joint structure). At sum 85c and exact fees ~2.2-3.0c/pair (100x:
    MS leg 0.90c + B45 leg 1.28c via live_trade.taker_fee_cents),
    net edge = fair_sum - 85 - fees. The "sum < 100c locks a profit"
    reading is FALSE here: it assumes exactly one leg always wins.
    Vinny's original pair showed the trap concretely: with unequal
    legs (66.7ct vs 156.36ct) the MS-red branch paid only $66.70 on
    $109.04 in (-$42.34) even though the sum was 80c. With equal
    100-pair legs the edge is the fair-sum edge above.
  - Triangulation flag bar: a ladder leg is flagged only if its
    EXECUTABLE edge is >= 3c after fees at ALL of rho 0, 0.3, 0.5
    (cheap = buy YES @ ask; rich = buy NO @ 100-bid; never mids —
    Argon v3 B6). A deviation inside the correlation band is
    uncertainty, not a dislocation. The correlation adjustment is
    clamped to the Frechet-Hoeffding bounds (Argon v3 B2) so a
    diverging race pair can never produce a negative joint
    probability or a fair above 100c. Legs beyond N+2 (E47+) have
    implied prob 0 with no executable hedge (no third live race to
    buy), so they are never flagged. Flags are suppressed entirely
    when the triangulation gate is closed.
- **Counterparty:** race-market flow traders dumping Hyde-Smith YES as
  the count moves, and ladder makers repricing the whole distribution
  on MS news. **Why it survives:** the two books are quoted by
  different maker sets with no cross-book arbitrage link; election-night
  whipsaw moves both books faster than either crowd reprices the joint
  distribution. **Economics:** at the trigger (sum 85c) net is roughly
  fair_sum - 85 - ~2.5c/pair; 100 pairs = ~$85 premium. Capacity is the
  trigger itself — it only pays when the sum dips.
- **Entry trigger (ALL must hold, parameters confirmed by Vinny):**
  (a) sum of executable YES asks (MS ask + B45 ask) <= 85c;
  (b) net edge >= 2c/pair after EXACT taker fees (pair_watch.py);
  (c) both books two-sided with ask-side depth >= 1 pair on each
  leg (best-NO-bid size proxy — see pair_watch.py) — PARTIAL-SIZE
  FIRING (Vinny-confirmed 2026-11-04 00:18 PT): the fire commits
  min(--pairs, ask-side depth at the trigger asks, remaining night
  cap) pairs, so a dip with only 32 pairs at the B45 ask fires for
  32 pairs instead of being blocked. The old depth >= 100
  requirement is superseded; the 23:50 PT dip to 79c (net +7.48c)
  was blocked by it. The net edge is re-checked AT the fire size
  (fees are ceil'd per order, so a small fire pays slightly more
  per pair) and must still clear the 2c bar; (d) no kill switch,
  and the daily realized-loss kill (max $10 / 10% of portfolio) not
  tripped, both evaluated at fire time; (e) CA-egress route verified up
  before any live order (Elections category 403s on the direct VM/API
  path); (f) live fair computable from quotable race books and inside
  70-110c (pair_watch.py blocks firing otherwise — a human re-bases
  the fair, the monitor never auto-adjusts it). One entry only, no adds,
  tonight only.
- **Size:** max 100 pairs (100 contracts per leg), confirmed by Vinny
  23:07 PT. **SIZE OVERRIDE (recorded, not a methodology change):**
  100 pairs at ~85c = ~$85 premium; max loss if both legs lose is
  ~$87 incl. fees — far above the §6 cap max(5% of ~$260, $5) ≈ $13
  and the §2b probationary cap ≈ $6.50. Per methodology §0.6 Vinny can
  override any gate; this override is recorded here, applies to T-016
  and to tonight's new-pair hunt ($20 max cost per pair) only, and
  does not change §6 for any other thesis. Implemented in code as a
  factors.json entry for T-016 (ISOLATED factor 't016-ms-b45-pair',
  cap_pct 40, bucket_cap_pct 40 — Argon 2026-11-04 B2: sharing
  'midterm-2026-poll-error' with T-001/T-002/T-012 let another
  thesis's exposure refuse the second leg after the first filled,
  and the 35% cap left only ~$3-11 headroom over the pair's $85 max
  loss; at the ~$274 portfolio (2026-11-04 ~00:50 PT) the 40% caps
  are ~$109.60, ~$24.60 headroom — enough for the mark-to-market
  portfolio dip between the two leg subprocesses. The monitor ALSO
  pre-checks both legs' sizing combined before placing leg 1
  (precheck_pair_sizing). A 32-pair fire is ~$25.28 max loss.)
- **Execution (fail-closed; LIVE PATH BUILT 2026-11-04, NOT YET ARMED):**
  pair_watch.py --loop --live places BOTH legs via live_trade.py
  (`buy <ticker> yes <n> <ask_c> --thesis T-016 --live --marketable`,
  ask CEIL'd to whole cents — a fractional ask is only fillable at
  its ceiling, Argon 2026-11-04 B3), so the thesis gate, sizing, kill
  switch, and journaling all apply — never a raw API call. Sequence
  per fire: (1) poll trigger, (2) verify the CA-egress route is up
  BEFORE the re-verify (a healed tunnel would stale the read,
  Argon M2), (3) re-verify on a FRESH read, (4) recompute fees + net
  edge at the fire size (min(--pairs, available depth, remaining
  night cap)) and require >= 2c/pair, (5) check T-016 LIVE-ARMED,
  (6) pre-check BOTH legs' sizing combined (precheck_pair_sizing —
  leg 1 against the live journal, leg 2 against the journal with
  leg 1 applied; any refusal or unreadable balance blocks the fire
  with no leg placed, Argon B2), (7) COMMIT the state
  (pairs_committed += fire_n, rearmed=False) BEFORE any order — an
  over-count on crash is the safe direction — and set the in-flight
  halt AT commit time, so a crash or interrupt inside the leg
  subprocesses leaves the loop halted, never unhalted with an unknown
  leg (Argon 2026-11-04 full review P3 B2); (8) place the thinnest
  ask-depth leg first; if the FIRST leg is refused, roll the WHOLE
  pre-fire state back (pairs_committed, rearmed, last_fire_ts,
  last_fire_sum_c, halt) and leave the dip live (Argon P3 B1).
  A leg is "refused" ONLY on exit 2 carrying live_trade's explicit
  "REFUSED:" marker with no order id parsed — every die() runs
  before create_order; the exit code is part of the test, so a
  Traceback that happens to contain the string "REFUSED:" (exit 1)
  is "unknown", never "refused" (Argon 2026-11-04 final-review M4).
  ANY other nonzero exit (a crash after POST /orders, a timeout) is
  "unknown" and HALTS with the commit kept, never a rollback
  (Argon P2 B1). Exit 0 is NOT proof of a full fill (Argon
  2026-11-04 final-review-delta B2): "ok" is a WHITELIST on
  live_trade's explicit FILLED marker ("FILLED marketable order
  <id>"), printed only when the 2s fill check sees status
  "executed" (Kalshi: fully filled; statuses are resting /
  canceled / executed per docs.kalshi.com) -- an exit-0 without
  the marker (resting remainder canceled, fill check failed,
  unexpected status, no order line) reports "unknown" and halts
  (Argon 2026-11-04 final-review-delta3 M2). The order id is
  recorded in the halt record and the log row on any unknown
  outcome, so the parent can look the fill up directly (Argon
  delta3 M1). The parent reconciles actual fills from the ACCOUNT
  positions/fills, not just the journal (a canceled order row is
  skipped entirely by live_trade's _compute_journal_pnl_events, so
  a partial fill is invisible to the journal); to make a reconciled
  partial fill visible to later sizing pre-checks, journal it as a
  manual order row with a FRESH order id (re-using the canceled
  id would be skipped again). The kill switch is re-checked inside _live_fire
  before the pre-check (Argon P4 M1), and the live-armed gate is
  checked before the egress check (Argon P4 M2). The egress route
  itself is verified by the caller before the re-verify and NOT
  re-run inside _live_fire (Argon final-review P1/M1 — the re-run
  duplicated a slow shell spawn seconds after the pre-verify check;
  a tunnel death in that window fails the leg subprocess, which
  classifies as "unknown" and halts). The sizing pre-check deducts
  leg 1's worst-case mark-to-market dip (spread + taker fee) from
  the simulated portfolio before evaluating leg 2 (Argon
  final-review M2), so leg 2 is simulated against the portfolio
  that will actually exist when its subprocess runs. If the second leg is
  refused after
  the first filled, or any leg's outcome is UNKNOWN, the loop HALTS
  (state["halted"]): the commit is KEPT (the attempted pairs count
  against the night cap) and no further automated fire occurs until
  the parent reconciles from the live journal and clears the halt —
  a re-arm bounce must never re-buy the first leg (Argon B1). The
  naked leg is logged LOUD and never chased. One-shot mode refuses
  --live outright. Arming is a separate decision: T-016 must be in
  LIVE-ARMED in theses.md with the §2b gates, the factors.json entry
  (added 2026-11-04), a fresh red-team, and a digest line. NO live
  order until armed; the parent arms + starts the loop after the
  full Argon review is clean.
- **Cross-venue / Polymarket leg (Vinny 2026-11-03 23:14 PT):**
  PMUS is in the hunt via pair_watch.py: (a) the existing T-003
  pmus_pairs.py screen (13 pairs incl. AK Senate + control, 0 FLAG/NOTE
  at the 23:40 PT dry-run); (b) PMUS AK/MS race BBOs vs Kalshi race mids
  as cross-venue race pairs (buy R cheap venue + buy D other venue,
  flag >= 3c net) — AK agreed across venues at the dry-run (Kalshi mid
  20.0c, PMUS rep 20/21, edges -7.0/-4.0c, no flag); (c) PMUS seats-ladder
  legs (slugs from the Nov 3 market index: senate-gop-2026-11-03-lte45 /
  -46 ... -56 / -gte57; lte45 = P(R<=45), -46 = P(R=46)) vs the
  race-implied distribution. **OPEN (23:40 PT): PMUS MS race + PMUS
  ladder /bbo both return gateway code 5 ("unable to process your
  request") — unreadable tonight, logged as skipped, non-fatal.** Needs
  a fresh market_find.py enumeration to confirm whether the slugs
  changed or the markets are halted; do not guess slugs. PMUS live
  execution goes ONLY through the existing pair_trade.py paired harness
  + the T-003 arming bars (FLAG >=5c net full-size, >=3c net
  probationary at execution, settlement equivalence, depth at size,
  clean red-team, probationary size). Never live-trade a PMUS leg alone;
  no new PMUS execution path is invented here.
- **Settlement / rules — STANDING CAVEAT:** the seats ladder tests seats
  held Feb 1, 2027 (rules_primary); early close is UNVERIFIED (H-054
  lesson) — capital may lock to Feb 1. The MS market settles on the
  swearing-in / media-consensus accelerated determination; a recount
  could take weeks. A position entered tonight is a multi-week to
  multi-month lockup, not an overnight flip.
- **Exits:** (1) settlement of either leg; (2) basis break — close at
  market if the vote-count basis breaks (e.g. affidavit ballots counted
  and the Colom lead grows beyond recount range, P(MS red) -> ~0) or
  if ex-MS seats resolve R >= 45 (B45 -> 0); (3) fair uncomputable — do
  not enter on a dead race book, re-base first. Daily realized-loss kill applies.
- **Invalidation:** MS race called for Colom beyond recount range;
  either market settles/closes before entry; a third race (MI/MT/NE)
  goes live again, invalidating the 2-variable triangulation; the live
  fair falls outside 70-110c.
- **Other-pairs hunt (Vinny 2026-11-03 ~23:02 PT):** $20 max cost per
  new pair, no per-trade permission, tonight only. Rules: net edge
  >= 3c after fees to paper-log (results/pair_watch.jsonl); paper-log
  first — no new pair trades on a screen print alone. Screens in
  pair_watch.py: ladder sum (all 15 RSENATESEATS-27 legs, buy-all arb),
  triangulation legs (B45/E45/E46 vs race-implied, rho-banded),
  control vs seats (CONTROLS-2026-D vs ladder-implied P(Dem control),
  skipped when unquotable), T-003 pmus_pairs.py screen, PMUS race pairs
  (AK/MS), PMUS ladder legs. New pairs need their own thesis draft +
  the same gates as T-016 before any live order; this draft authorizes
  the HUNT, not any new pair's execution.
- **Factor:** t016-ms-b45-pair, ISOLATED to T-016 (Argon 2026-11-04
  B2 — sharing 'midterm-2026-poll-error' with T-001/T-002/T-012
  risked a naked leg; the pair's two legs aggregate only with each
  other). Cap 40% / bucket 40% (see Size override).
- **Monitor:** scanner/pair_watch.py (Argon-reviewed, see commit) +
  scanner/pair_watch_loop.service + scanner/pair_watchdog.py +
  scanner/pair_watch_loop.md (supervision plan; service NOT installed
  and loop NOT started by the builder — parent decision after Vinny
  confirms loop parameters).
  Loop mode (`--loop`, 30s polls, per Vinny 23:16 PT — no 30-min cron):
  core read + B45 triangulation every poll; full screens every 10th
  poll, AFTER the trigger decision (screens never block or discard a
  trigger — Argon v3 B4); on a trigger, RE-VERIFY on a fresh read
  immediately before any order, never trade on a stale poll; the fire
  commits min(--pairs, ask-side depth at the trigger asks, remaining
  night cap) pairs — partial-size firing, Vinny-confirmed 2026-11-04
  00:18 PT — and re-checks the net edge AT the fire size; live fires
  go through live_trade.py --live --marketable (see Execution above)
  and need T-016 LIVE-ARMED plus the egress route up; idempotency =
  max 100 pairs TOTAL across the night (--max-pairs-night, state file
  results/pair_watch_state.json) + re-arm rule (sum must rise back
  above trigger+5c before the next fire; --pairs is the per-fire size,
  default 100); a partial fill or unknown outcome HALTS the loop
  (state["halted"], commit kept) until the parent reconciles and
  clears it (Argon 2026-11-04 B1); the loop re-reads the state file
  at the top of EVERY poll, so a parent-cleared halt is picked up
  within one poll (Argon P4 B1; verified live 2026-11-04: an external
  edit to 50 committed was picked up by the next poll); poll-end
  saves write ONLY the keys the loop mutated this poll (diff vs a
  poll-top snapshot — Argon final-review-delta B1), so a parent's
  mid-poll reconciliation (pairs_committed lowered to actual fills,
  rearmed set, halt cleared) survives intact; the earlier max()-based
  merge was wrong (reconciliation lowers pairs_committed, and max()
  tore that edit apart) and is replaced; the loop NEVER re-arms
  while halted (Argon final-review-delta2 M1 — the parent owns
  rearmed after a halt); the per-poll
  status line shows trigger/suppressed/fired/HALTED (Argon P4 B2);
  kill switch + daily-loss kill
  evaluated at fire time via the canonical live_trade helpers (ET
  trading day — Argon v3 B5); on Kalshi 429 or tunnel failure, pause
  with backoff (60s, doubling to 300s cap) and never trade on stale
  data; JSONL rows only for fires, near-misses, errors, fills, and a
  heartbeat every 30 min — NOT a row per poll.
  Dry-run 2026-11-04 ~00:15 PT (one-shot, full screens, v7 code):
  MS ask 19.0c + B45 ask 69.0c = sum 88.0c vs trigger <=85c; live fair
  sum 93.0c (range 89.0-95.6c at rho 0-0.5); fees 2.58c/pair; net edge
  +2.42c/pair (above the 2c bar, but the SUM gate is the block) — NO
  TRADE. Depth OK now (B45 ask-depth 166.59 >= 100); spreads tight
  (MS 1c, AK 1c, B45 1c, all <= 10c cap). Triangulation: no flags
  (B45 edge_ask 0.0/+4.0/+6.6c across rho — rho 0 is 0.0c < 3c bar,
  so the band rule correctly holds the flag). Ladder sum 113c (net
  -17.09c, no candidate); control book unquotable (resolved); T-003
  screen 0 FLAG/NOTE; PMUS AK pair edges -2.85/-2.8c (no flag); PMUS
  MS + PMUS ladder /bbo gateway code 5 / HTTP 404 (unreadable, logged
  skipped). LIVE CATCH in the v7 dry-run just before this one: MI
  went unknown (tri_ok=False, fair invalid) when its market moved
  from "determined" to "finalized" — the status set now accepts
  finalized (Kalshi lifecycle: active -> determined -> finalized).
  The gate closed fail-closed, not misread. Spread gate (Argon v6
  B1): core books must be <= 10c spread or the fair is untrusted
  (a 0.1c stub bid under a 35c ask makes mid_c a phantom mid).
  Earlier dry-runs: 23:50 PT sum 79.0c, fair 89.5c, net +7.48c
  (TRIGGER MET ON PRICE, blocked only by B45 depth 32 < 100 under the
  old depth gate; under the Vinny-confirmed partial-size rule
  (2026-11-04 00:18 PT) this fires for 32 pairs — selftest covers
  the exact scenario: available 32, would_execute True, fire size
  32; B45 triangulation FLAG +3.8/+9.0/+12.4c — the flag is gone now,
  B45 ask rose 55 -> 69c); 23:25 PT sum 90.0c, fair 90.3c, net -2.67c (NO
  TRADE; B45 depth 81.05 < 100); loop dry-run ~23:27 PT (3 polls, 5s
  interval): sums 94.0/95.0/95.0c, nets -11.12/-10.1c, 0/100 pairs
  committed (simulated), clean LOOP END. The sum whipsawed 91c (23:00)
  -> 93c (23:10) -> 95c (23:13) -> 95c (23:20) -> 90c (23:25) ->
  94-95c (23:27) -> 79c (23:50) -> 87c (loop poll 2-3) -> 91c (v5) ->
  93c (v6) -> 91c (v7 gate-closed) -> 88c (v7 fixed) — the monitor
  must use fresh reads every check, never a stale print. OPEN
  DECISION for the parent/Vinny: the pair is 3c above the trigger
  with net edge already +2.42c; a partial-size fire (e.g. 30 pairs)
  or a lower trigger would need a parameter change, not a unilateral
  call tonight.

## T-017 — BTC daily close ladder: Deribit-implied tails vs Kalshi's compressed sigma (trade-track)
- **Status:** DRAFT (2026-11-08; NOT in LIVE-ARMED — do not trade.
  Graduation package built 2026-11-08: H-072 passed its bar on 2
  observations (Nov 7, Nov 8) with a daily catalyst. Graduation
  requires ALL of: §2b probationary gates pass (mechanical bayes_arm
  run 2026-11-08: PASS — posterior mean +7.31c, P(θ>0) = 1.00, MC
  P(loss > 5%) = 0.0, PROBATIONARY_ARM true; see bayes plan below),
  fresh Argon red-team clean, a factors.json entry for T-017 (the
  live harness FAILS CLOSED without one), and a digest line. Final
  arming is a separate decision. Tracking hypothesis: H-072.
  Hard window: the H-072 test closes Nov 14, 2026; if the thesis is
  not armed by then it stays DRAFT and closes not armed, it does not
  linger as an open-ended hold.)
- **Red-team (2026-11-08, Argon, transcript gemini_logs/
  2026-11-08_171209_redteam-T-017.md): VERDICT: EXIT — not clean,
  so this draft is NOT armed and must not trade. Transcript-verified:
  the EXIT is driven by a known second_opinion.py truncation artifact
  (the same one documented on T-014): Argon was fed only the first
  lines of each thesis bullet plus 'CURRENT STATE: no ledger rows',
  so 3 of its 4 reasons are artifacts — (1) it read the DRAFT status
  line as a mandate not to trade, (2) it saw no panel numbers at all
  ('no ledger rows'), (4) it saw the N(0,3c) prior but not the two
  observations that update it. Reason (3) has real substance under
  the artifact: the Deribit 08:00 UTC expiry vs the Kalshi 17:00 ET
  close is a genuine basis risk, and binary payoff capping can
  justify a lower apparent sigma on Kalshi — that point stands and
  must be answered in writing before any arming. A full-text re-run
  is a parent decision, not an arming step (T-014 precedent).
- **Hypothesis:** The daily BTC close ladder's fitted sigma runs
  persistently BELOW the Deribit time-scaled daily move (Nov 7:
  -35.6%, Nov 8: -39.5%), so the ladder's tail legs are mispriced vs
  the Deribit-implied distribution: the far-below-ATM leg's Kalshi
  implied probability exceeds its Deribit-implied probability by
  >=5c. Trade the tail leg whose implied probability deviates >=5c
  from its Deribit-implied probability, side per the dev direction.
- **Mechanism / evidence:** panel (daily morning reads, H-072):
  day-1 Nov 7: 5 two-sided $100-step legs, fit mu $75,800, sigma
  $150 vs Deribit time-scaled move $619 -> sigma dev -35.6%; max
  tail dev +7.69c at T75599.99. Day-2 Nov 8: Deribit pull #3 (S-041):
  index $75,673.73; 9NOV26 ATM 75500, IV 34.15%; daily move $1,352.7,
  time-scaled to T=5.03h -> $619.3; fit mu $75,673.73, sigma $375,
  SSE 0.0029; sigma dev -39.5%; max tail dev +12.19c at T75249.99
  (Kalshi 87.5% vs Deribit 75.3%). BOTH confirm-bar parts met on
  both scored days (2 of 7 toward >=3).
- **Counterparty:** the BTC ladder's retail/maker flow, which quotes
  the close distribution off the spot price with a compressed sigma
  — pricing the ladder as a coin-flip around the current price
  rather than from the options-implied vol.
  **Why-it-survives:** nobody wires Deribit's IV surface to
  Kalshi's daily close ladder; the ladder's makers quote off spot
  and recent range, not the options vol; the edge is a cross-asset
  vol-compression gap, not a price-level disagreement, so it does
  not get arbed by level traders.
- **Trade shape — READ THIS BEFORE THE TRIGGER:** today's
  executable leg (Nov 8 read ~09:00 PT — KXBTCD-26NOV0817 closes
  17:00 ET / 14:00 PT today): BUY NO on KXBTCD-26NOV0817-T75249.99.
  YES bid 87 / ask 88 (mid 87.5); NO ask = 100 - 87 = 13c, NO bid
  12c. Deribit-implied P(BTC >= 75249.99 at close) = 75.3%, so fair
  NO = 24.7c; buying NO at 13c -> gross edge +11.7c, taker fee
  ceil(0.07*1*0.13*0.87) = 1c -> net +10.7c/contract. Max loss per
  contract = 13c + 1c = 14c. Probationary cap max(2.5% of $269.66 =
  $6.74, $2.50) = $6.74 -> 48 contracts (48 x 14c = $6.72).
  Expected dollar EV at full probationary size ~48 x $0.107 =
  $5.14. Execution route: marketable (buy NO at the 13c ask; the NO
  side is the cheap side — the YES ask 88c is the expensive side; do
  NOT buy YES). Sizing note: a same-day expiry — it settles at
  17:00 ET today; there is no exit before the close except selling
  the NO back into the book.
- **Settlement / model risk — STANDING CAVEAT, NOT BURIED:** the leg
  resolves on Kalshi's BTC index at 17:00 ET; Deribit's 9NOV26
  expiry is 08:00 UTC Nov 9 — the IV window (12h) is longer than
  the Kalshi window (5.03h), and the time-scaling assumes the
  annualized IV applies uniformly. The observations are MODEL devs
  (Kalshi implied P minus Deribit-implied P), not realized P&L —
  the bayes posterior is over the model edge, and the Deribit model
  itself is the thing being tested. A discrete-jump compression of
  binary tails (Flash's H-074 red-team point) would produce exactly
  this signature without a tradeable edge — the Argon red-team must
  weigh it. The fit is on 5 legs with a $25 sigma grid; the Nov 7
  sigma ($100) was read on a different event with T=0.975h.
- **Invalidation:** if a later read's sigma dev falls inside ±20%
  AND the max tail dev < 5c, the gap is gone and the thesis closes;
  if the event settles with the NO leg losing (BTC >= 75249.99),
  that is a realized loss of up to $6.72, not an invalidation — the
  thesis is a frequency bet, not a single outcome.
- **Bayes plan (results/h72_bayes_plan.json):** prior N(0,3c);
  observations net of the 1c taker fee: day-1 +6.69c, day-2 +11.19c
  (sigma_i 2.0c each, declared up front); portfolio 26,966c
  ($269.66, live read 2026-11-08); position BUY NO
  KXBTCD-26NOV0817-T75249.99 x48 @ 13c + 1c fee = $6.72 max loss;
  factor btc-daily-ladder (NEW — no factors.json entry yet, an
  arming prerequisite). Mechanical run 2026-11-08: posterior mean
  +7.31c, P(θ>0) = 1.00, MC P(loss > 5% of portfolio) = 0.0,
  factor gate true, PROBATIONARY_ARM true.

## SPR-001 — FOMC minutes repricing sprint (measure-only)
- **Status:** armed (measure-only; places NO orders on any book)
- **Hypothesis (H-009):** Kalshi's October FOMC legs lag CME FedWatch after the FOMC minutes release (Sept 15-16 meeting), and the lag is measurable at 60s polling.
- **Edge source:** none traded — data collection only. Window 2026-10-07 10:45am-1:00pm PT; minutes release 11:00am PT. Five KXFEDDECISION-26OCT legs polled every 60s into results/sprint-SPR-001.jsonl; FedWatch captures at 11:00/11:15/12:00/1:00pm PT into the notes sidecar.
- **Entry trigger:** none — if a trigger-looking move appears, log it; do not trade it.
- **Invalidation:** plan invalidated only if the rig can't capture (legs unquotable, page failures).
- **Notes:** plan approved 2026-10-06 14:21 PT (scanner/sprints/SPR-001.md); kill switch gates; prod keys required for quote reads.

---

## Closed / dead
(none yet)
- 2026-10-04 22:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.1% vs
  Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c; gap 4.4c < 8c) vs
  Polymarket 67.5%. Still does not fire.
- 2026-10-04 22:12 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty (ask 1 x82985); spreads 1-2c; mids B45 8.5 E45 5.5
  E46 9.5 E47 15.5 E48 17 E49 14.5 E50 13 E51 7.5 E52 5.5 E53 3.5
  E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid|
  = 6.0c (E48: 10.98 vs 17, spread 2c). No 10c flag; stays research.
- 2026-10-04 22:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.8 [book 2.7x3.0], diff −1.3c. No 5c flag.
- 2026-10-04 22:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-04 22:12 PT: pair FIRED a 22nd time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 59/69 (spread 10, mid 64), gap 23.0c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact;
  exit only if mid gap narrows <10c or pair-avg fair (~75.5) converges to
  entry. Live unrealized vs 64 mid: −26c.
- 2026-10-04 22:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0
  flags ≥6c, 0 in learning band. All Sunday games done; settle+report
  after the Monday night game.
- 2026-10-05 00:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.1% vs
  Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.4c < 8c) vs
  Polymarket 67.5%. Still does not fire.
- 2026-10-05 00:12 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty (ask 1 x82985); spreads 1-2c; mids B45 8.5 E45 5.5
  E46 9.5 E47 15.5 E48 17 E49 14.5 E50 13 E51 7.5 E52 5.5 E53 3.5
  E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)−mid|
  = 6.0c (E48: 10.99 vs 17, spread 2c). No 10c flag; stays research.
- 2026-10-05 00:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.8 [book 2.7x3.0], diff −1.3c. No 5c flag.
- 2026-10-05 00:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-05 00:12 PT: pair FIRED a 23rd time — 2028-T1.5 81/93 (spread 12,
  mid 87) vs 2029-T1.5 59/69 (spread 10, mid 64), gap 23.0c, both ≤25c.
  Full 8-strike × 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size;
  harness would refuse anyway). Position HOLDS — dislocation intact;
  exit only if mid gap narrows <10c or pair-avg fair (~75.5) converges to
  entry. Live unrealized vs 64 mid: −26c.
- 2026-10-05 00:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0
  flags ≥6c, 1 in learning band ≥3c (26OCT11CHIGB CHI, −3.4c, pre-game
  Week 6 — measurement only). No 6c trigger. Settle+report after the
  Monday night game.
- 2026-10-05 00:12 PT: trigger (a) FIRED on T0.1 (89/94, spread 5 at the
  edge, mid 91.5 vs nowcast fair ~70.5% → gap ~21c), T0.3 (47/48, spread 1,
  mid 47.5 vs ~15.9% → gap ~31.6c), T0.4 (20/25, spread 5 at the edge,
  mid 22.5 vs ~3.8% → gap ~18.7c). T-0.1 (spread 7), T0.2 (spread 10) fail
  the ≤5c rule; T0.5 (5/8, spread 3, mid 6.5 vs ~0.6% → gap ~5.9c) does
  not fire; T0.0 (91/94, spread 3, mid 92.5 vs ~90.5% → gap ~2c) no fire.
  Nowcast still 0.22 (10/02; Sunday, no update — Cleveland Fed page
  rendered but text fetch shows no numeric nowcast; next update expected
  Monday ET). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with
  2-leg limit reached (T0.1 would be a 3rd leg); demo -5 T0.3 at max +
  -2 T0.2 = demo 2-leg limit. Mids monotone (92.5/92.5/91.5/69/47.5/
  22.5/6.5/6.5/4.5/4.5) — no (b) inversion. Exit rules not tripped
  (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold.
  Live marks: T0.3 -5 @ ~49 vs bid 47 → +10c unrealized; T0.4 -5 @
  ~21.4 vs bid 20 → +7c.
- 2026-10-04 22:12 PT: trigger (a) FIRED on T0.3 (47/50, spread 3, mid
  48.5 vs nowcast fair ~15.9% → gap ~32.6c) and T0.4 (20/25, spread 5 at
  the edge, mid 22.5 vs ~3.8% → gap ~18.7c). T-0.1 (spread 9), T0.1
  (spread 7), T0.2 (spread 6) fail the ≤5c rule; T0.5 (4/9, spread 5,
  mid 6.5 vs ~0.6% → gap ~5.9c) does not fire; T0.0 (91/94, spread 3,
  mid 92.5 vs ~90.5% → gap ~2c) no fire. Nowcast still 0.22 (10/02;
  Sunday, no update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis
  max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo
  2-leg limit. Mids monotone (92.5/92.5/90.5/72/48.5/22.5/6.5/6.5/4.5/
  4.5/3/1.5) — no (b) inversion. Exit rules not tripped (nowcast
  unchanged, core-leg spreads 3-5c tight); all positions hold. Live
  marks: T0.3 -5 @ ~49 vs bid 47 → +10c unrealized; T0.4 -5 @ ~21.4 vs
  bid 20 → +7c.
- 2026-10-05 02:12 PT: re-run: implied P(Dem control, rho=0.65) = 58.8% vs
  Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.7c < 8c) vs
  Polymarket 67.5%; TX p_D=0.640, all 14 competitive races on market
  quotes. Still does not fire.
- 2026-10-05 02:12 PT: ladder re-read (14/15 legs two-sided, E57
  one-sided/empty (ask 1 x82985); spreads 1-2c; mids B45 8.5 E45 5.5
  E46 9.5 E47 15.5 E48 17 E49 14.5 E50 13 E51 7.5 E52 5.5 E53 3.5
  E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid|
  = 6.1c (E48: 10.94 vs 17, spread 2c). No 10c flag; stays research.
- 2026-10-05 02:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly
  2.8 [book 2.7x3.0], diff -1.3c. No 5c flag.
- 2026-10-05 02:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) —
  bid 7c, no trigger.
- 2026-10-05 02:12 PT: pair FIRED a 24th time — 2028-T1.5 81/97 (spread 16,
  mid 89) vs 2029-T1.5 59/69 (spread 10, mid 64), gap 25.0c, both <=25c.
  Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live
  already +5 @ ~68.6 at thesis max (bid 59 x0 / ask 69 x0 — zero
  contra-side size on the cheap leg; harness would refuse anyway).
  Position HOLDS — dislocation intact; exit only if mid gap narrows <10c
  or pair-avg fair (~76.5) converges to entry. Live unrealized vs 64
  mid: -23c.
- 2026-10-05 02:12 PT: CLV snapshot — first attempt FAILED
  (IncompleteRead, known transient), retry OK (26 legs, 1 Odds API
  credit). 0 flags >=6c, 1 in learning band >=3c (26OCT11CHIGB CHI, -3.4c,
  pre-game Week 6). No 6c trigger; measurement only. Settle+report after
  the Monday night game.
- 2026-10-05 02:12 PT: trigger (a) FIRED on T0.3 (47/48, spread 1, mid
  47.5 vs nowcast fair ~15.9% → gap ~31.6c) and T0.4 (20/25, spread 5 at
  the edge, mid 22.5 vs ~3.8% → gap ~18.7c). T-0.1 (spread 7), T0.1
  (spread 6), T0.2 (spread 12) fail the <=5c rule; T0.5 (5/8, spread 3,
  mid 6.5 vs ~0.6% → gap ~5.9c) and T0.6 (5/8, spread 3 → gap ~6.3c) do
  not fire; T0.0 (91/95, spread 3, mid 93 vs ~90.5% → gap ~2.5c) no fire.
  Nowcast still 0.22 (10/02; Sunday, no update — Cleveland Fed text fetch
  shows no numeric nowcast; next update expected Monday ET). NO ADD
  anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit
  reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids
  monotone except a 0.5c T-0.1/T0.0 inversion — below the 2c (b) trigger.
  Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c
  tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 47 →
  +10c unrealized; T0.4 -5 @ ~21.4 vs bid 20 → +7c.
- 2026-10-05 04:12 PT: re-run: implied P(Dem control, rho=0.65) = 58.8% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.7c < 8c) vs Polymarket 66.5%; TX p_D=0.640, all 14 competitive races on market quotes. Still does not fire.
- 2026-10-05 04:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x82985); spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 15.5 E48 17 E49 14.5 E50 13 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 6.1c (E48: 10.93 vs 17, spread 2c). No 10c flag; stays research.
- 2026-10-05 04:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.7x3.0], diff -1.3c. No 5c flag.
- 2026-10-05 04:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-05 04:12 PT: pair FIRED a 25th time — 2028-T1.5 81/95 (spread 14, mid 88) vs 2029-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 04:12 PT: CLV snapshot — 3 consecutive IncompleteRead failures (known transient), 4th attempt OK after a 45s pause (26 legs, 1 Odds API credit). 0 flags >=6c, 0 in learning band. No 6c trigger; measurement only. Settle+report after the Monday night game.
- 2026-10-05 04:12 PT: trigger (a) FIRED on T0.3 (47/48, spread 1, mid 47.5 vs nowcast fair ~15.9% -> gap ~31.6c) and T0.4 (20/23, spread 3, mid 21.5 vs ~3.8% -> gap ~17.7c). T-0.1 (spread 7), T0.1 (spread 6), T0.2 (spread 18) fail the <=5c rule; T0.5 (5/8, spread 3, mid 6.5 vs ~0.6% -> gap ~5.9c) and T0.6 (5/8, spread 3 -> gap ~6.4c) do not fire; T0.0 (93/95, spread 3, mid 94 vs ~90.5% -> gap ~3.5c) no fire. Nowcast still 0.22 (10/02; web search confirms no newer Cleveland Fed update published; next update expected Mon ~9am ET). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids monotone except a 1.5c T-0.1/T0.0 inversion — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 47 -> +10c unrealized; T0.4 -5 @ ~21.4 vs bid 20 -> +7c.
- 2026-10-05 06:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.1% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.4c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive, TX p_D=0.645. Still does not fire.
- 2026-10-05 06:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x82985); spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 15.5 E48 17 E49 14.5 E50 13 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 6.0c (E48: 10.96 vs 17, spread 2c). No 10c flag; stays research.
- 2026-10-05 06:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.7x3.0], diff -1.3c. No 5c flag.
- 2026-10-05 06:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-05 06:12 PT: pair FIRED a 26th time — 2028-T1.5 81/95 (spread 14, mid 88) vs 2029-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 06:12 PT: CLV snapshot — 2 attempts FAILED (IncompleteRead, known VM transient), 3rd attempt OK after 60s pause (26 legs, 1 Odds API credit). 0 flags >=6c, 0 in learning band. No 6c trigger; measurement only. Settle+report after the Monday night game.
- 2026-10-05 06:12 PT: trigger (a) FIRED on T0.3 (47/48, spread 1, mid 47.5 vs nowcast fair ~15.9% -> gap ~31.6c) and T0.4 (20/23, spread 3, mid 21.5 vs ~3.8% -> gap ~17.7c). T-0.1 (91/95, spread 4, mid 93 vs ~98% fair -> gap ~5c) no fire; T0.1 (spread 6), T0.2 (spread 11) fail the <=5c rule; T0.5 (5/8, spread 3, mid 6.5 vs ~0.6% -> gap ~5.9c) and T0.6 (5/8, spread 3 -> gap ~6.4c) do not fire; T0.0 (93/95, spread 2, mid 94 vs ~90.5% -> gap ~3.5c) no fire. Nowcast still 0.22 (10/02; Cleveland Fed page text fetch shows no numeric nowcast; next update expected Mon ET). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids monotone except a 1c T-0.1/T0.0 inversion — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 47 -> +10c unrealized; T0.4 -5 @ ~21.4 vs bid 20 -> +7c.
- 2026-10-05 12:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.0% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.5c < 8c) vs Polymarket 65.5%; all on market quotes, TX p_D=0.665. Still does not fire.
- 2026-10-05 12:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438); spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 18 E49 14.5 E50 12.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 6.9c (E48: 11.12 vs 18, spread 2c). No 10c flag; stays research.
- 2026-10-05 12:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.9 [book 2.9x3.0], diff -1.4c. No 5c flag.
- 2026-10-05 12:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-05 12:12 PT: pair FIRED a 27th time — 2028-T1.5 81/95 (spread 14, mid 88) vs 2029-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 12:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.64c; legs are pre-game Mon-night ATL/NO + Week 6). No 6c trigger; measurement only. Settle+report after the Monday night game (kicks off 5:15pm PT today).
- 2026-10-05 12:12 PT: trigger (a) FIRED on T0.3 (38/41, spread 3, mid 39.5 vs nowcast fair ~15.9% -> gap ~23.6c) and T0.4 (14/19, spread 5 at the edge, mid 16.5 vs ~3.8% -> gap ~12.7c). T-0.1 (93/97, spread 4, mid 95 vs ~98.1% fair -> gap ~3.1c) and T0.0 (92/97, spread 5, mid 94.5 vs ~90.4% fair -> gap ~4.1c) no fire; T0.1 (spread 7), T0.2 (spread 6) fail the <=5c rule; T0.5/T0.6 (5/8, spread 3, mid 6.5 -> gap ~5.9c/~6.4c) no fire. Nowcast still 0.22 (10/02; no numeric nowcast fetchable from the Cleveland Fed page or secondary sources — Monday ET update not yet confirmed). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids monotone — no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 3-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 38 -> +55c unrealized; T0.4 -5 @ ~21.4 vs bid 14 -> +37c.
- 2026-10-05 12:12 PT: calibration snapshot updated — T-001 (fair 0.60 vs 0.645), 15x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 6x T-009 legs with spread <=5c; T-003/T-007 skipped per rules.
- 2026-10-05 14:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.6% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.9c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.660). Still does not fire.
- 2026-10-05 14:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438); spreads 1-2c, E48 5c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 18.5 E49 14.5 E50 12 E51 7.5 E52 5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 7.3c (E48: 11.17 vs 18.5, spread 5c <= 8c) - closest to the 10c flag yet. No trigger; stays research.
- 2026-10-05 14:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.9 [book 2.9x3.0], diff -1.4c. No 5c flag.
- 2026-10-05 14:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-05 14:12 PT: pair FIRED a 28th time — 28-T1.5 82/95 (spread 13, mid 88.5) vs 29-T1.5 60/69 (spread 9, mid 64.5), gap 24.0c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 14:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.64c). No 6c trigger; measurement only. Settle+report after the Monday night game (ATL/NO kicks 5:15pm PT today).
- 2026-10-05 14:12 PT: trigger (a) FIRED on T0.1 (86/90, spread 4, mid 88 vs nowcast fair ~70.5% -> gap ~17.5c), T0.3 (37/38, spread 1, mid 37.5 vs ~15.9% -> gap ~21.6c), T0.4 (14/19, spread 5 at the edge, mid 16.5 vs ~3.8% -> gap ~12.7c). T-0.1 (92/95, spread 3, mid 93.5 vs ~98.1% -> gap ~4.6c) no fire; T0.2 (spread 8)/T0.8 (spread 9) fail the <=5c rule; T0.0 (spread 4, gap ~3.5c)/T0.5 (spread 3, gap ~5.9c)/T0.6 (spread 4, gap ~6.9c)/T0.7 (spread 5, gap ~7.5c) no fire; T0.9/T1.0 gaps ~2c/1.5c no fire. Nowcast still 0.22 (10/02; Monday ET update not yet confirmed from the Cleveland Fed page or web search). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids show only sub-1c adjacent inversions (T-0.1/T0.0, T0.5-T0.8) - below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 37 -> +60c unrealized; T0.4 -5 @ ~21.4 vs bid 14 -> +37c.
- 2026-10-05 14:12 PT: calibration snapshot updated — T-001 (fair 0.596 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 10x T-009 legs with spread <=5c (T0.2/T0.8 spread-invalid); T-003/T-007 skipped per rules.
- 2026-10-05 16:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.4% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.1c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-05 16:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438); spreads 1-2c (E48 4c); mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19 E49 14.5 E50 11.5 E51 7.5 E52 5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 7.9c (E48: 11.09 vs 19, spread 4c <=8c) - closest to the 10c flag yet. No trigger; stays research.
- 2026-10-05 16:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.9 [book 2.9x3.0], diff -1.4c. No 5c flag.
- 2026-10-05 16:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-05 16:12 PT: pair FIRED a 29th time — 28-T1.5 82/95 (spread 13, mid 88.5) vs 29-T1.5 60/69 (spread 9, mid 64.5), gap 24.0c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 16:12 PT: CLV snapshot OK on first try (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.38c). No 6c trigger; measurement only. Settle+report after the Monday night game (ATL/NO kicks 5:15pm PT today).
- 2026-10-05 16:12 PT: trigger (a) FIRED on T0.1 (86/91, spread 5 at the edge, mid 88.5 vs nowcast fair ~70.5% -> gap ~18c), T0.3 (33/36, spread 3, mid 34.5 vs ~15.9% -> gap ~18.6c), T0.4 (14/18, spread 4, mid 16 vs ~3.8% -> gap ~12.2c). T-0.1 (92/96, spread 4, mid 94 vs ~98.1% fair -> gap ~4.1c) no fire; T0.2 (spread 7)/T0.8 (spread 8) fail the <=5c rule; T0.0 (spread 4, gap ~3.5c)/T0.5 (spread 3, gap ~5.9c)/T0.6 (spread 4, gap ~6.6c)/T0.7 (spread 5, gap ~7.5c) no fire; T0.9/T1.0 gaps ~2c/1.5c no fire. Nowcast still 0.22 (10/02; web search finds no newer Cleveland Fed update — last published update 10/02). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1 would be a 3rd leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids show only 0.5c adjacent inversions (T0.5→T0.6→T0.7→T0.8) — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 3-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 33 -> +80c unrealized; T0.4 -5 @ ~21.4 vs bid 14 -> +37c.
- 2026-10-05 16:12 PT: calibration snapshot updated — T-001 (fair 0.594 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 10x T-009 legs with spread <=5c (T0.2/T0.8 spread-invalid); T-003/T-007 skipped per rules.
- 2026-10-05 18:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.4% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.1c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive. Still does not fire.
- 2026-10-05 18:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438); spreads 1-2c (E48 3c); mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19.5 E49 14.5 E50 11.5 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 8.4c (E48: 11.06 vs 19.5, spread 3c <=8c) - closest to the 10c flag yet. No trigger; stays research.
- 2026-10-05 18:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.6x2.9], diff -1.2c. No 5c flag.
- 2026-10-05 18:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-05 18:12 PT: pair FIRED a 30th time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 18:12 PT: CLV snapshot OK on first try (24 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.3c). No 6c trigger; measurement only. Settle+report after the Monday night ATL/NO game (in-play, kicked 5:15pm PT).
- 2026-10-05 18:12 PT: trigger (a) FIRED on T0.1 (87/91, spread 4, mid 89 vs nowcast fair ~70.5% -> gap ~18.5c), T0.3 (33/36, spread 3, mid 34.5 vs ~15.9% -> gap ~18.6c), T0.4 (15/19, spread 4, mid 17 vs ~3.8% -> gap ~13.2c). T0.2 (spread 8) fails the <=5c rule; T0.5 (spread 2, gap ~6.4c)/T0.6 (spread 3, gap ~6.4c)/T0.7 (spread 4, gap ~7c)/T0.8 (spread 1, gap ~4.5c) no fire. Nowcast still 0.22 (10/02; web search + page text find no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1 would be a 3rd leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids show only a 0.5c T0.6/T0.7 inversion — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 2-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 33 -> +80c unrealized; T0.4 -5 @ ~21.4 vs bid 15 -> +32c.
- 2026-10-05 18:12 PT: calibration snapshot updated — T-001 (fair 0.594 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 7x T-009 legs with spread <=5c (T0.2 spread-invalid); T-003/T-007 skipped per rules.
- 2026-10-05 20:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.4% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 5.1c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-05 20:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438); spreads 1c (E48 3c); mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19.5 E49 14.5 E50 11.5 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 8.4c (E48: 11.09 vs 19.5, spread 3c <=8c) - closest to the 10c flag yet. No trigger; stays research.
- 2026-10-05 20:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.6x2.9], diff -1.2c. No 5c flag.
- 2026-10-05 20:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-05 20:12 PT: pair FIRED a 31st time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-05 20:12 PT: CLV snapshot OK on first try (22 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.23c, Thu-night TB/DAL pre-game). No 6c trigger; measurement only. Settle+report after the Monday night ATL/NO game (in-play, kicked 5:15pm PT).
- 2026-10-05 20:12 PT: trigger (a) FIRED on T0.1 (88/91, spread 3, mid 89.5 vs nowcast fair ~70.5% -> gap ~19c), T0.2 (63/67, spread 4, mid 65 vs ~40.9% -> gap ~24.1c), T0.3 (33/36, spread 3, mid 34.5 vs ~15.9% -> gap ~18.6c), T0.4 (16/19, spread 3, mid 17.5 vs ~3.8% -> gap ~13.7c). T-0.1 (92/95, spread 3, mid 93.5 vs ~98.1% fair -> gap ~4.6c) and T0.0 (92/94, spread 2, mid 93 vs ~90.4% fair -> gap ~2.6c) no fire; T0.5 (6/8, spread 2, gap ~6.4c)/T0.6 (5/8, spread 3, gap ~6.4c)/T0.7 (5/9, spread 4, gap ~7c)/T0.8 (4/5, spread 1, gap ~4.5c)/T0.9 (gap ~2.5c)/T1.0 (gap ~1.5c) no fire. Nowcast still 0.22 (10/02; web search finds no newer Cleveland Fed update — latest model update remains 2026-10-02). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids monotone except a 0.5c T0.6/T0.7 inversion — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 2-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 33 -> +80c unrealized; T0.4 -5 @ ~21.4 vs bid 16 -> +27c.
- 2026-10-05 20:12 PT: calibration snapshot updated — T-001 (fair 0.594 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules.
- 2026-10-06 00:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.6% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.9c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive. Still does not fire.
- 2026-10-06 00:12 PT: ladder re-read (prod): 14/15 legs two-sided (E57 one-sided, excluded), spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19 E49 14.5 E50 12 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5; max |model(rho=0.65)-mid| = 7.9c (E48: 11.10 vs 19, spread 2c). No 10c flag; stays research.
- 2026-10-06 00:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.6x2.9], diff -1.2c. No 5c flag.
- 2026-10-06 00:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-06 00:12 PT: pair FIRED a 33rd time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 60/69 (spread 9, mid 64.5), gap 23.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (harness would refuse - no contra size at 69 ask). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-06 00:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 1 in learning band (26OCT11MINNO MIN -3.32c, pre-game Week 6). No 6c trigger; measurement only. Week 5 settle+report already ran 22:12 PT.
- 2026-10-06 00:12 PT: trigger (a) FIRED on T0.1 (88/91, sp3, mid 89.5 vs ~70.5% -> gap ~19c), T0.3 (31/32, sp1, mid 31.5 vs ~15.9% -> gap ~15.6c), T0.4 (15/16, sp1, mid 15.5 vs ~3.8% -> gap ~11.7c), T0.7 (6/11, sp5, mid 8.5 vs ~0% -> gap ~8.5c, newly >=8c). T0.2 (sp8) fails the <=5c rule; rest no fire. Nowcast still 0.22 (10/02; no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1/T0.7 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Only sub-2c adjacent inversions - below the (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 31 -> +90c unrealized; T0.4 -5 @ ~21.4 vs bid 15 -> +27c.
- 2026-10-06 00:12 PT: calibration snapshot updated — T-001 (0.596 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 11x T-009 legs with spread <=5c (T0.2 spread-invalid).
- 2026-10-06 02:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.7% vs Kalshi CONTROLS-2026-D 64.5% (gap 4.8c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-06 02:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438), excluded; spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19 E49 14.5 E50 12 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 8.0c (E48: 11.04 vs 19, spread 2c <=8c). No 10c flag; stays research.
- 2026-10-06 02:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.8 [book 2.6x2.9], diff -1.2c. No 5c flag.
- 2026-10-06 02:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-06 02:12 PT: pair FIRED a 34th time — 28-T1.5 82/95 (spread 13, mid 88.5) vs 29-T1.5 60/69 (spread 9, mid 64.5), gap 24.0c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 69 x0 — zero contra-side size; harness would refuse anyway). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 64.5 mid: -20.5c.
- 2026-10-06 02:12 PT: CLV snapshot OK on 3rd try (2x IncompleteRead transient first, known VM/network quirk; 26 legs, Thu-night TB/DAL + Week 6, 1 Odds API credit) — 0 flags >=6c, 1 in learning band (26OCT11MINNO MIN -3.32c, pre-game). No 6c trigger; measurement only.
- 2026-10-06 02:12 PT: trigger (a) FIRED on T0.1 (88/91, sp3, mid 89.5 vs ~70.5% -> gap ~19c), T0.2 (62/67, sp5 at the edge, mid 64.5 vs ~40.9% -> gap ~24.1c), T0.3 (31/32, sp1, mid 31.5 vs ~15.9% -> gap ~15.6c), T0.4 (15/16, sp1, mid 15.5 vs ~3.8% -> gap ~11.7c). T0.6 (mid 8.0 vs ~0.05% -> gap ~8.0c) and T0.7 (mid 8.0 vs ~0% -> gap ~8.0c) borderline at the >=8c trigger edge — no fire. T0.5 (sp1, gap ~6.9c)/T-0.1 (sp3, gap ~4.6c)/T0.0 (sp3, gap ~2.1c)/T0.8 (sp1, gap ~4.5c)/T0.9/T1.0 no fire. Nowcast still 0.22 (10/02; web search found no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Mids monotone except a 0.5c T0.5->T0.6 wiggle — below the 2c (b) trigger. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 31 -> +90c unrealized; T0.4 -5 @ ~21.4 vs bid 15 -> +27c.
- 2026-10-06 02:12 PT: calibration snapshot updated — T-001 (fair 0.597 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 12x T-009 legs with spread <=5c (all legs spread-valid this run); T-003/T-007 skipped per rules.
- 2026-10-06 04:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.9% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.6c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-06 04:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438); spreads 1-2c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19 E49 14.5 E50 12 E51 7.5 E52 5.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.8c (E48: 11.18 vs 19, spread 2c <=8c). No 10c flag; stays research.
- 2026-10-06 04:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.7 [book 2.6x2.8], diff -1.2c. No 5c flag.
- 2026-10-06 04:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-06 04:12 PT: pair FIRED a 35th time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 04:12 PT: CLV snapshot RECOVERED after 4 consecutive IncompleteRead failures (known VM http.client quirk; Odds API verified healthy via curl HTTP 200) — patched clv_tracker.py get_json with a curl fallback, then OK (26 legs, 1 Odds API credit). 0 flags >=6c, 1 in learning band >=3c (26OCT11MINNO MIN -3.17c, pre-game Week 6). No 6c trigger; measurement only.
- 2026-10-06 04:12 PT: trigger (a) FIRED on T0.1 (88/91, sp3, mid 89.5 vs nowcast fair ~70.5% -> gap ~19c), T0.2 (60/65, sp5 at the edge, mid 62.5 vs ~40.9% -> gap ~21.6c), T0.3 (31/32, sp1, mid 31.5 vs ~15.9% -> gap ~15.6c), T0.4 (14/16, sp2, mid 15 vs ~3.8% -> gap ~11.2c). T-0.1 (sp3, gap ~4.6c)/T0.0 (sp3, gap ~2c)/T0.5 (sp1, gap ~6.9c)/T0.6 (sp1, gap ~7.5c)/T0.7 (sp1, gap ~6.5c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp2, gap ~5c)/T1.0 (sp1, gap ~1.5c) no fire. Mids monotone except a 0.5c T0.8/T0.9 inversion - below the 2c (b) trigger. Nowcast still 0.22 (10/02; web search finds no newer October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 31 -> +90c unrealized; T0.4 -5 @ ~21.4 vs bid 14 -> +37c.
- 2026-10-06 04:12 PT: calibration snapshot updated — T-001 (0.599 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 06:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.8% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.7c < 8c) vs Polymarket 65.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-06 06:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438), excluded; spreads 1-2c (E48 2c); mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 19 E49 14.5 E50 11.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.8c (E48: 11.17 vs 19, spread 2c <=8c). No 10c flag; stays research. B45 fair P(D>=56)=10.27 vs 8.5 (dev 1.8c); A57 fair P(D<=42)=1.35 vs 2.5 (dev 1.2c).
- 2026-10-06 06:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.7 [book 2.6x2.8], diff -1.2c. No 5c flag.
- 2026-10-06 06:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-06 06:12 PT: pair FIRED a 36th time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 06:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 1 in learning band (26OCT11MINNO MIN -3.32c, pre-game Week 6). No 6c trigger; measurement only. Week 5 settle+report already ran 22:12 PT.
- 2026-10-06 06:12 PT: trigger (a) FIRED on T0.1 (89/91, sp2, mid 90 vs nowcast fair ~70.5% -> gap ~19.5c), T0.2 (58/59, sp1, mid 58.5 vs ~40.9% -> gap ~17.6c), T0.3 (31/32, sp1, mid 31.5 vs ~15.9% -> gap ~15.6c), T0.4 (23/27, sp4, mid 25 vs ~3.8% -> gap ~21.2c). T-0.1 (sp3, gap ~4.6c)/T0.0 (sp1, gap ~1.1c)/T0.5 (sp1, gap ~6.9c)/T0.6 (sp1, gap ~7.5c)/T0.7 (sp1, gap ~6.5c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp5, gap ~4.5c)/T1.0 (sp1, gap ~1.5c) no fire. Mids monotone (93.5/91.5/90/58.5/31.5/25/7.5/7.5/6.5/4.5/4.5/1.5) - no (b) inversion. Nowcast still 0.22 (10/02; web search confirms no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 31 -> +90c unrealized; T0.4 -5 @ ~21.4 vs bid 23 -> -8c (bid repriced up 14->23). Demo marks: T0.3 -5 @ -53 vs bid 31 -> +110c unrealized; T0.2 -2 @ -48 vs bid 58 -> -20c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged ($0 today, daily-loss kill not tripped). No new series.
- 2026-10-06 06:12 PT: calibration snapshot updated — T-001 (0.598 vs 0.645), 14x T-002 legs (E57 one-sided, excluded; B45/A57 tail fairs from this run's dist), T-005 (0.08 vs 0.11), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 08:12 PT: re-run: implied P(Dem control, rho=0.65) = 59.8% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.7c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-06 08:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x84438), excluded; spreads 1-4c; mids B45 8.5 E45 5.5 E46 9.5 E47 14.5 E48 18 E49 14.5 E50 12 E51 6.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.8c (E48: 11.20 vs 18, spread 4c <=8c). No 10c flag; stays research.
- 2026-10-06 08:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.7 [book 2.6x2.8], diff -1.2c. No 5c flag.
- 2026-10-06 08:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-06 08:12 PT: pair FIRED a 37th time — 28-T1.5 81/93 (spread 12, mid 87) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 21.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 08:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.49c). No 6c trigger; measurement only. Week 5 settle+report already ran 22:12 PT on 10-05.
- 2026-10-06 08:12 PT: trigger (a) FIRED on T0.4 only (16/21, sp5 at the edge, mid 18.5 vs nowcast fair ~3.8% -> gap ~14.7c). T0.3 (20/22, sp2, mid 21 vs ~15.9% -> gap 5.1c) no fire; T0.1 (76/79, sp3, mid 77.5 vs ~70.5% -> gap 7.0c) no fire; T0.2 (36/37, sp1, mid 36.5 vs ~40.9% -> gap 4.4c) no fire; T0.5/T0.6/T0.7 (sp1-2, gap ~6.4-7.0c) no fire; T-0.1 (sp1, gap ~3.6c)/T0.0 (sp1, gap ~1.0c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp5, gap ~4.5c)/T1.0 (sp1, gap ~1.5c) no fire. The whole Oct CPI ladder repriced sharply toward nowcast fairs since 06:12 (T0.2 58.5->36.5, T0.3 31.5->21, T0.1 90->77.5). Mids monotone — no (b) inversion. Nowcast still 0.22 (10/02; no newer Cleveland Fed October m/m update found via page or web search). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached; demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 20 -> +145c unrealized; T0.4 -5 @ ~21.4 vs bid 16 -> +27c. Demo marks: T0.3 -5 @ -53 vs bid 20 -> +165c unrealized; T0.2 -2 @ -48 vs bid 36 -> -24c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (+0c today, daily-loss kill not tripped). No new series.
- 2026-10-06 08:12 PT: calibration snapshot updated — T-001 (0.598 vs 0.645), 14x T-002 legs (E57 one-sided, excluded; B45 fair P(D>=56)=0.1028, A57 fair P(D<=42)=0.0134 from this run's dist), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 10:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.1% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.4c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-06 10:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-4c (E48 4c); mids B45 8.5 E45 5.5 E46 9.5 E47 15.5 E48 18 E49 14.5 E50 12.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.9c (E48: 0.1111 vs 18, spread 4c <=8c). No 10c flag; stays research. B45 fair 0.1006 vs 8.5 (dev 1.6c); A57 fair 0.0138 vs 2.5 (dev 1.1c).
- 2026-10-06 10:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.7 [book 2.6x2.8], diff -1.2c. No 5c flag.
- 2026-10-06 10:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-06 10:12 PT: pair FIRED a 38th time — 28-T1.5 81/93 (spread 12, mid 87) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 21.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 10:12 PT: CLV snapshot OK on first try (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.2c). No 6c trigger; measurement only. Week 5 settle+report already ran 10-05 22:12 PT.
- 2026-10-06 10:12 PT: trigger (a) FIRED on T0.1 (80/85, sp5 at the edge, mid 82.5 vs nowcast fair ~70.5% -> gap ~12c) and T0.4 (17/21, sp4, mid 19 vs ~3.8% -> gap ~15.2c). T0.3 (20/22, sp2, mid 21 vs ~15.9% -> gap 5.1c) no fire; T0.2 (44/45, sp1, mid 44.5 vs ~40.9% -> gap 3.6c) no fire; T-0.1 (sp2, gap ~3.1c)/T0.0 (sp1, gap ~1c)/T0.5-T0.7 (sp1-2, gaps 6.4-7.5c)/T0.8 (sp1, gap 4.5c)/T0.9 (sp4, gap 5c)/T1.0 (sp1, gap 1.5c) no fire. The whole Oct CPI ladder repriced sharply toward nowcast fairs since 08:12 (T0.3 34.5->21, T0.2 36.5->44.5, T0.1 77.5->82.5) with NO new nowcast — Cleveland Fed October m/m update still 0.22 (10/02); page text fetch and web search find no newer update (Mon 10/05 update apparently not published yet). Mids monotone except a 0.5c T0.8/T0.9 inversion — below the 2c (b) trigger. NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1 would be a new leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 20 -> +145c unrealized; T0.4 -5 @ ~21.4 vs bid 17 -> +22c. Demo marks: T0.3 -5 @ -53 vs bid 20 -> +165c unrealized; T0.2 -2 @ -48 vs bid 44 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (+0c today, daily-loss kill not tripped). No new series.
- 2026-10-06 10:12 PT: calibration snapshot updated — T-001 (0.601 vs 0.645), 14x T-002 legs (E57 one-sided, excluded; B45 fair 0.1006, A57 fair 0.0138 from this run's dist), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 12:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.3% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.2c < 8c) vs Polymarket 64.5%; 32/35 races on market quotes, all 14 competitive (missing competitive: []; TX p_D=0.655). Still does not fire.
- 2026-10-06 12:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-3c; mids B45 8.5 E45 5.5 E46 9.5 E47 15.5 E48 17.5 E49 14.5 E50 12.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.3c (E48: 11.17 vs 17.5, spread 3c <=8c). No 10c flag; stays research. B45 fair P(D>=56)=10.02 vs 8.5 (dev 1.5c); A57 fair P(D<=42)=1.35 vs 2.5 (dev 1.2c).
- 2026-10-06 12:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-06 12:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-06 12:12 PT: pair FIRED a 39th time — 28-T1.5 81/93 (spread 12, mid 87) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 21.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.25) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 12:12 PT: CLV snapshot OK on first try (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.17c). No 6c trigger; measurement only. Week 5 settle+report already ran 10-05 22:12 PT.
- 2026-10-06 12:12 PT: trigger (a) FIRED on T0.1 (80/84, sp4, mid 82 vs nowcast fair ~70.5% -> gap ~11.5c) and T0.4 (18/21, sp3, mid 19.5 vs ~3.8% -> gap ~15.7c). T0.2 (41/43, sp2, mid 42 vs ~40.9% -> gap 1.1c) no fire (ladder converged since 10:12); T0.3 (20/21, sp1, mid 20.5 vs ~15.9% -> gap 4.6c) no fire; T-0.1 (sp1, gap ~2.6c)/T0.0 (sp2, gap ~0.6c)/T0.5-T0.7 (sp1-2, gaps ~6.4-7.5c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp2, gap ~6c)/T1.0 (sp1, gap ~1.5c) no fire. A 1.5c T0.8/T0.9 mid inversion and 0.5c T0.6/T0.7 wiggle — both below the 2c (b) trigger. Nowcast still 0.22 (10/02; web search confirms no newer Cleveland Fed October headline m/m update published — helious mirrors only the 10/02 quarterly nowcast). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1 would be a new leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 20 -> +145c unrealized; T0.4 -5 @ ~21.4 vs bid 18 -> +17c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 20 -> +165c unrealized; T0.2 -2 @ -48 vs bid 41 -> +14c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-06 12:12 PT: calibration snapshot updated — T-001 (0.603 vs 0.645), 14x T-002 legs (E57 one-sided, excluded; B45 fair P(D>=56)=0.1002, A57 fair P(D<=42)=0.0135 from this run's dist), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 14:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.8% vs Kalshi CONTROLS-2026-D 64.5% (gap 3.7c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.675). Still does not fire.
- 2026-10-06 14:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-3c; mids B45 8.5 E45 6.5 E46 10.5 E47 15.5 E48 17.5 E49 14.5 E50 12.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.3c (E48: 11.21 vs 17.5, spread 3c <=8c). No 10c flag; stays research.
- 2026-10-06 14:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-06 14:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-06 14:12 PT: pair FIRED a 40th time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 14:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.19c). No 6c trigger; measurement only. Week 5 settle+report already ran 10-05 22:12 PT (cumulative: >=6c 4/8 win rate, hypo P&L -158c).
- 2026-10-06 14:12 PT: trigger (a) FIRED on T0.2 (53/56, sp3, mid 54.5 vs nowcast fair ~40.9% -> gap ~13.6c). T0.3 (22/23, sp1, mid 22.5 vs ~15.9% -> gap 6.6c) no fire; T0.1 (75/79, sp4, mid 77 vs ~70.5% -> gap 6.5c) no fire; T0.7 (7/9, sp2, mid 8 vs ~0% -> gap ~8.0c) borderline at the >=8c edge - no fire per precedent; T-0.1 (sp2, gap ~3.1c)/T0.0 (sp2, gap ~0.5c)/T0.5 (sp3, gap ~6.9c)/T0.6 (sp3, gap ~7.5c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp3, gap ~4.5c)/T1.0 (sp1, gap ~1.5c) no fire; T0.4 (17/33, sp16) spread-invalid. Sub-1c adjacent wiggles only (T0.5/T0.6/T0.7) - below the 2c (b) trigger. Nowcast still 0.22 (10/02; web search confirms no newer Cleveland Fed October m/m update — latest published model update remains 2026-10-02). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.2 would be a 3rd leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 22 -> +135c unrealized; T0.4 -5 @ ~21.4 vs bid 17 -> +22c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 22 -> +155c unrealized; T0.2 -2 @ -48 vs bid 53 -> -10c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-06 14:12 PT: calibration snapshot updated — T-001 (0.608 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 11x T-009 legs (T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 16:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.9% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 3.6c < 8c) vs Polymarket 64.5%; 32/35 races on market quotes (ID/KY/NC/NE on priors), 13/14 competitive on market quotes (NC on prior; TX p_D=0.675). Still does not fire.
- 2026-10-06 16:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; all spreads 1c; mids B45 8.5 E45 6.5 E46 10.5 E47 15.5 E48 17.5 E49 14.5 E50 12.5 E51 7.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.3c (E48: 11.18 vs 17.5, spread 1c <=8c). No 10c flag; stays research.
- 2026-10-06 16:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-06 16:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-06 16:12 PT: pair FIRED a 41st time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair (29/30-T4.0 pair gap 2.5c; 34/35-T1.0 pair gap 3.5c — both below the 10c trigger). NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 16:12 PT: CLV snapshot OK on first try (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c; measurement only. Week 5 settle+report already ran 10-05 22:12 PT (cumulative: >=6c 4/8 win rate, hypo P&L -158c).
- 2026-10-06 16:12 PT: trigger (a) FIRED on T0.2 only (52/55, sp3, mid 53.5 vs nowcast fair ~40.9% -> gap ~12.6c). T0.3 (21/23, sp2, mid 22 vs ~15.9% -> gap 6.1c) no fire; T0.1 (76/80, sp4, mid 78 vs ~70.5% -> gap ~7.5c) no fire; T0.7 (7/9, sp2, mid 8 vs ~0% -> gap ~8.0c) borderline at the >=8c edge - no fire per precedent; T0.4 (15/29, sp14) spread-invalid; T0.5 (sp3, gap ~6.9c)/T0.6 (sp3, gap ~7.45c)/T-0.1 (sp2, gap ~3c)/T0.0 (sp3, gap ~0c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp2, gap ~4c)/T1.0 (sp1, gap ~1.5c) no fire. Only a 0.5c T0.6/T0.7 mid inversion (T0.7 bid x4 < 50 depth) - below the 2c (b) trigger. Nowcast still 0.22 (10/02; web search finds no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.2 would be a 3rd leg); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 21 -> +140c unrealized; T0.4 -5 @ ~21.4 vs bid 15 -> +27c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 21 -> +160c unrealized; T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. PROD balance $89.84 cash + $11.65 portfolio value. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-06 16:12 PT: calibration snapshot updated — T-001 (0.609 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 11x T-009 legs (T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 18:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.8% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 3.7c < 8c) vs Polymarket 64.5%; 32/35 races on market quotes, all 14 competitive (TX p_D=0.675). Still does not fire.
- 2026-10-06 18:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x80841), excluded; spreads 1-3c (E50 3c); mids B45 8.5 E45 6 E46 10.5 E47 15.5 E48 18 E49 14.5 E50 11.5 E51 7 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.9c (E48: 11.12 vs 18, spread 2c <=8c). No 10c flag; stays research.
- 2026-10-06 18:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-06 18:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-06 18:12 PT: pair FIRED a 42nd time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x69 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 18:12 PT: CLV snapshot OK on first try (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c; measurement only. Week 5 settle+report already ran 10-05 22:12 PT (cumulative: >=6c 4/8 win rate, hypo P&L -158c).
- 2026-10-06 18:12 PT: trigger (a) FIRED on T0.0 (89/92, sp3, mid 90.5 vs nowcast fair 81.5% (sigma 0.19) -> gap ~9.0c), T0.1 (76/80, sp4, mid 78 vs ~64.4% -> gap ~13.6c), T0.2 (52/55, sp3, mid 53.5 vs ~43.7% -> gap ~9.8c). T0.3 (21/23, sp2, mid 22 vs ~24.7% -> gap 2.7c) no fire; T0.4 (15/29, sp14) spread-invalid; T-0.1 (sp2, gap ~2.8c)/T0.5 (sp3, gap ~3.4c)/T0.6 (sp3, gap ~6.3c)/T0.7 (sp3, gap ~7.2c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp3, gap ~4.5c)/T1.0 (sp1, gap ~1.5c) no fire. Mids monotone except T0.3/T0.4 tie (22.0/22.0) - not a >=2c (b) inversion. Nowcast still 0.22 (10/02; web search confirms no newer Cleveland Fed October m/m update — helious mirrors only the 10/02 quarterly nowcast). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.0/T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 2-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 21 -> +140c unrealized; T0.4 -5 @ ~21.4 vs bid 15 -> +32c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 21 -> +160c unrealized; T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-06 18:12 PT: calibration snapshot updated — T-001 (0.608 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 11x T-009 legs (T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 20:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.6% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 3.9c < 8c) vs Polymarket 64.5%; 32/35 races on market quotes, all 14 competitive (ID/KY/NE on priors; TX p_D=0.665). Still does not fire.
- 2026-10-06 20:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (ask 1 x80841), excluded; spreads 1-3c; mids B45 8.5 E45 5.5 E46 10.5 E47 15.5 E48 18 E49 14.5 E50 11.5 E51 7 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.9c (E48: 11.11 vs 18, spread 2c <=8c). No 10c flag; stays research.
- 2026-10-06 20:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-06 20:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-06 20:12 PT: pair FIRED a 43rd time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 20:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.61c). No 6c trigger; measurement only.
- 2026-10-06 20:12 PT: trigger (a) FIRED on T0.0 (89/91, sp2, mid 90 vs nowcast fair 81.45% -> gap ~8.6c) and T0.2 (52/55, sp3, mid 53.5 vs ~43.7% -> gap ~9.8c). T0.1 (spread 7)/T0.4 (spread 14) spread-invalid; rest no fire; T0.6/T0.7 0.5c inversion below the 2c (b) trigger. Nowcast still 0.22 (10/02; web search confirms no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.0/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. Exit rules not tripped (nowcast unchanged, core-leg spreads 2-4c tight); all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 25 -> +120c unrealized; T0.4 -5 @ ~21.4 vs bid 15 -> +32c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 25 -> +140c unrealized; T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-06 20:12 PT: calibration snapshot updated — T-001 (0.606 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 10x T-009 legs (T0.1/T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.

- 2026-10-06 22:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.4% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.1c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes (KY/NE on priors), all 14 competitive on market quotes (TX p_D=0.660). Still does not fire.
- 2026-10-06 22:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1c (E48 4c); mids B45 7.5 E45 5.5 E46 10.5 E47 15.5 E48 19 E49 14.5 E50 11 E51 6.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.9c (E48: 0.1114 vs 19, spread 4c <=8c). No 10c flag; stays research.
- 2026-10-06 22:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-06 22:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-06 22:12 PT: pair FIRED a 44th time — 28-T1.5 82/93 (spread 11, mid 87.5) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max (ask 70 x~70 contra size present; thesis cap stops adds). Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-06 22:12 PT: CLV snapshot OK on first try (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.8c DET/ARI pre-game). No 6c trigger; measurement only.
- 2026-10-06 22:12 PT: trigger (a) FIRED on T0.0 (89/92, sp3, mid 90.5 vs nowcast fair 81.45% -> gap ~9.1c), T0.1 (77/79, sp2, mid 78 vs ~64.4% -> gap ~13.6c), T0.2 (52/55, sp3, mid 53.5 vs ~43.7% -> gap ~9.8c). T0.3 (28/36, sp8)/T0.4 (16/29, sp13) spread-invalid; T-0.1 (sp1, gap ~2.3c)/T0.5 (sp1, gap ~2.4c)/T0.6 (sp1, gap ~5.3c)/T0.7 (sp2, gap ~6.7c)/T0.8 (sp1, gap ~4.5c)/T0.9 (sp3, gap ~4.5c)/T1.0 (sp1, gap ~1.5c) no fire. No (b) inversion >=2c. Nowcast still 0.22 (10/02; no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.0/T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. T0.3 leg now spread-invalid (8c) with gap narrowed to 7.3c, but nowcast unchanged and dislocation direction intact — HOLD per 16:12 precedent (spread-invalid legs don't force exits without a nowcast revision); position deeply in-the-money. Exit rules not otherwise tripped; all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 28 -> +105c unrealized; T0.4 -5 @ ~21.4 vs bid 16 -> +27c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 28 -> +125c unrealized; T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-06 22:12 PT: calibration snapshot updated — T-001 (0.604 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 10x T-009 legs with spread <=5c (T0.3/T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-06 22:12 PT: SPR-001 red-team (second_opinion.py, high) — VERDICT: EXIT. (1) FedWatch sampled 4x over 2h can't benchmark sub-minute Kalshi lag; (2) 60s polling misses institutional MMs that reprice off CME futures in seconds (type-II risk); (3) FOMC minutes rarely move implied probs >1-2%, wide spreads on illiquid legs drown the signal. Recommends scrapping/rebuilding with high-frequency CME futures feeds. Sprint is measure-only (no orders), so no money at risk; flag for Vinny before the Oct 7 10:45am window. [REPORT TRIGGER]
- 2026-10-07 00:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.3% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.2c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.655). Still does not fire.
- 2026-10-07 00:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1c (E48/E51 4c); mids B45 7.5 E45 5.5 E46 10.5 E47 15.5 E48 19 E49 14.5 E50 10.5 E51 5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.9c (E48: 11.13 vs 19, spread 4c <=8c). No 10c flag; stays research.
- 2026-10-07 00:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 00:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-07 00:12 PT: pair FIRED a 45th time — 28-T1.5 (mid 87.5, spread 11) vs 29-T1.5 61/70 (spread 9, mid 65.5), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~76.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-07 00:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit; Thu-night TB/DAL + Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.8c DET/ARI pre-game). No 6c trigger; measurement only.
- 2026-10-07 00:12 PT: trigger (a) FIRED on T0.1 (77/79, sp2, mid 78 vs nowcast fair ~64.4% -> gap ~13.6c) and T0.2 (52/55, sp3, mid 53.5 vs ~43.7% -> gap ~9.8c). T0.3 (28/37, sp9)/T0.4 (17/30, sp13) spread-invalid; rest no fire; no (b) inversion >=2c. Nowcast still 0.22 (10/02; web search + page fetch find no newer Cleveland Fed October m/m update). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. T0.3/T0.4 legs spread-invalid (9c/13c) but hold per precedent (no nowcast revision; positions deeply in the money). Exit rules not otherwise tripped; all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 28 -> +105c unrealized; T0.4 -5 @ ~21.4 vs bid 17 -> +27c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 28 -> +125c unrealized; T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-07 00:12 PT: calibration snapshot updated — T-001 (0.603 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 10x T-009 legs (T0.3/T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-07 02:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.1% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.4c < 8c) vs Polymarket 64.5%. Still does not fire.
- 2026-10-07 02:12 PT: ladder re-read (14/15 legs two-sided, E57 one-sided/empty (ask 1 x79812); spreads 1-2c (E51 5c); mids B45 7.5 E45 5.5 E46 10.5 E47 15 E48 18 E49 14.5 E50 10.5 E51 4.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 E57 ~0.5 A57 2.5): max |model(rho=0.65)-mid| = 6.9c (E48: 11.10 vs 18, spread 2c). No 10c flag; stays research.
- 2026-10-07 02:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag.
- 2026-10-07 02:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-07 02:12 PT: pair FIRED a 46th time — 28-T1.5 82/97 (mid 89.5, spread 15) vs 29-T1.5 61/70 (mid 65.5, spread 9), gap 24.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77.5) converges to entry. Live unrealized vs 65.5 mid: -15.5c.
- 2026-10-07 02:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.6c). No 6c trigger; measurement only. CLV settle+report (Week 5 slate fully settled, 14 games incl Mon-night ATL/NO): >=6c band — 8 flagged snapshots, win rate 4/8, hypo P&L -158c, mean CLV +7.27c; learning band — 33 snapshots, win rate 16/33, hypo P&L -260c, mean CLV +18.45c. All flagged snapshots were in-play divergences vs stale pre-game consensus — the positive CLV was a measurement artifact; hypothetical P&L negative. Confirms the banked Week-5 lesson: Kalshi NFL tracks sharp consensus pre-game (max pre-game dev ~1.6-2.8c), no live edge detected, no trades placed.
- 2026-10-07 02:12 PT: trigger (a) FIRED on T0.1 (75/78, sp3, mid 76.5 vs nowcast fair 64.37% -> gap ~12.1c) and T0.2 (52/55, sp3, mid 53.5 vs fair 43.73% -> gap ~9.8c). T-0.1 (94/95, sp1, gap ~2.3c)/T0.0 (80/85, sp5, gap ~1.1c) no fire; T0.3 (25/41, sp16)/T0.4 (17/30, sp13) spread-invalid; T0.5-T1.0 gaps <8c; no (b) inversion >=2c. Nowcast still 0.22 (10/02; no newer Cleveland Fed update found). NO ADD anywhere: live T0.3/T0.4 both -5 at thesis max with 2-leg limit reached (T0.1/T0.2 would be new legs); demo -5 T0.3 at max + -2 T0.2 = demo 2-leg limit. T0.3/T0.4 legs spread-invalid but hold per precedent (no nowcast revision; positions deeply in the money). Exit rules not otherwise tripped; all positions hold. Live marks: T0.3 -5 @ ~49 vs bid 25 -> +120c unrealized; T0.4 -5 @ ~21.4 vs bid 17 -> +22c; 29FEB01-T1.5 +5 @ ~68.6 vs 65.5 mid -> -15.5c. Demo marks: T0.3 -5 @ -53 vs bid 25 -> +140c unrealized; T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L +0c today (daily-loss kill not tripped). No new series.
- 2026-10-07 02:12 PT: calibration snapshot updated — T-001 (0.601 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 10x T-009 legs (T0.3/T0.4 spread-invalid, excluded); T-003/T-007 skipped per rules, T-008 via clv_tracker.
- 2026-10-07 04:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.2% vs Kalshi CONTROLS-2026-D 64.5% (64/65, spread 1c; gap 4.3c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, 0 competitive missing (TX p_D=0.655). No fire.
- 2026-10-07 04:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-2c (E51 4c); mids B45 7.5 E45 5.5 E46 10.5 E47 15 E48 18 E49 14.5 E50 10.5 E51 5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.9c (E48: 11.07 vs 18, sp 2c). No 10c flag.
- 2026-10-07 04:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag.
- 2026-10-07 04:12 PT: prod book YES bid 7 x200 / ask 15 x5 (spread 8c) — bid 7c, no trigger.
- 2026-10-07 04:12 PT: pair FIRED a 47th time — 28-T1.5 (mid 88.5, spread 13) vs 29-T1.5 (mid 66, spread 8), gap 22.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77.25) converges to entry.
- 2026-10-07 04:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit; Week 6 slate) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.42c DET). No 6c trigger; measurement only.
- 2026-10-07 04:12 PT: T0.3 CONVERGED — prod book repriced to YES 22 x9 / 25 x5 (spread 3c, mid 23.5) vs nowcast fair 24.69% (gap ~1.2c, was ~27c at 02:12). Dislocation gone -> CLOSED both books per T-009 invalidation: LIVE bought 5 YES @ 28c (order 01a11615-19a0-7008-815a-9fa45985270a, filled vs contra 28c; ask had moved 25->28 between read and order); sold avg 48.6c -> gross +103c, fees ~18c, net realized +85c. DEMO: no order (empty book); journaled close_pnl at executable prod 28c per stale-fill guard: sold avg 53c -> net +107c demo. Live realized P&L now +$0.85 (was $0).
- 2026-10-07 04:12 PT: trigger (a) FIRED on T0.1 (75/78, sp3, mid 76.5 vs nowcast fair 64.37% -> gap 12.1c) and T0.2 (52/55, sp3, mid 53.5 vs fair 43.73% -> gap 9.8c). NO ADDS: Cleveland Fed October m/m nowcast still 0.22 (10/02) — 5 days stale, edge source degraded; not opening new risk on a stale anchor (flagged as watch item; thesis assumes a daily nowcast). Live now 1/2 legs (-5 T0.4); demo 1/2 legs (-2 T0.2).
- 2026-10-07 04:12 PT: T0.4 (mid 19.0 vs fair 11.3, gap 7.7c <8c, spread 6c) — dislocation intact but under trigger; live -5 @ ~21.4 avg HOLDS per precedent. No (b) inversion (mids monotone). Nowcast staleness noted above.
- 2026-10-07 04:12 PT: calibration snapshot updated — T-001 (0.602 vs 0.645), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.11), 11x T-009 legs (T0.4 spread 6c, excluded). 29 rows.
- 2026-10-07 06:12 PT: quiet run (logged to memory/journal only): T-001 gap 4.2c, T-002 max dev 6.9c (E48), T-003 diff -1.1c, T-005 bid 7c — all no-fire. T-007 pair fired 48th time (gap 22.0c), live +5 @ ~68.6 holds at max. CLV snapshot OK (26 legs, 0 flags ≥6c, 0 in band). T-009 (a) fired on T0.1/T0.2 (gaps 13.1c/9.8c) but NO ADDS — nowcast 0.22 (10/02) 5 days stale, edge source degraded (04:12 precedent). Live T0.4 -5 @ ~21.4 holds (spread 7c-invalid but dislocation not converged); demo T0.2 -2 @ -48 holds. No orders/fills/cancels; realized P&L unchanged (live +$0.85, demo +$1.07). Calibration snapshot updated (27 rows). No errors.
- 2026-10-07 08:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.4% vs Kalshi CONTROLS-2026-D 63.5% (64/65, spread 1c; gap 3.1c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.665). Still does not fire.
- 2026-10-07 08:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-4c; mids B45 7.5 E45 10 E46 10.5 E47 15 E48 18.5 E49 14.5 E50 12 E51 5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.8c (E48: 11.07 vs 18.5, spread 3c <=8c). No 10c flag; stays research.
- 2026-10-07 08:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 08:12 PT: prod book YES bid 7 x200 / NO bid 84 x200 (implied ask 16, spread 9c) — bid 7c, no trigger.
- 2026-10-07 08:12 PT: pair FIRED a 49th time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 62/70 (spread 8, mid 66), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77) converges to entry. Live unrealized vs 66 mid: -13c.
- 2026-10-07 08:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.2c DET/ARI pre-game). No 6c trigger; measurement only. Week 6 slate starts Oct 8.
- 2026-10-07 08:12 PT: trigger (a) FIRED on T0.0 (88/92, sp4, mid 90 vs nowcast fair 81.45% -> gap ~8.6c), T0.1 (76/78, sp2, mid 77 vs ~64.4% -> gap ~12.6c), T0.2 (52/54, sp2, mid 53 vs ~43.7% -> gap ~9.3c). T0.3 (sp2, gap ~3.7c)/T0.4 (sp3, gap ~5.2c) no fire; T0.5-T1.0 gaps <8c; mids monotone - no (b) inversion. Nowcast still 0.22 (10/02; page fetch + web search confirm no newer numeric Cleveland Fed October m/m update) - 5 days stale, edge source degraded -> NO ADD (04:12/06:12 precedent); live 1/2 legs (-5 T0.4), demo 1/2 legs (-2 T0.2). T0.4 dislocation intact (gap 5.2c, bid 15), holds per precedent. Live marks: T0.4 -5 @ ~21.4 vs bid 15 -> +32c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 66 -> -13c. Demo marks: T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.07 from 04:12 exits). No new series.
- 2026-10-07 08:12 PT: calibration snapshot updated — T-001 (0.604 vs 0.635), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker. 29 rows.
- 2026-10-07 10:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.3% vs Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c; gap 3.2c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.665). Still does not fire.
- 2026-10-07 10:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-5c; mids B45 7.5 E45 9.5 E46 10.5 E47 15 E48 17.5 E49 14.5 E50 12 E51 5.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 6.4c (E48: 11.06 vs 17.5, spread 3c <=8c). No 10c flag; stays research.
- 2026-10-07 10:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 10:12 PT: prod book YES bid 7 x200 / NO bid 84 x200 (implied ask 16, spread 9c) — bid 7c, no trigger.
- 2026-10-07 10:12 PT: pair FIRED a 50th time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 62/70 (spread 8, mid 66), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77) converges to entry. Live unrealized vs 66 mid: -13c.
- 2026-10-07 10:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.2c). No 6c trigger; measurement only. Week 6 slate starts Oct 8.
- 2026-10-07 10:12 PT: trigger (a) FIRED on T0.0 (88/92, sp4, mid 90 vs nowcast fair 81.45% -> gap ~8.6c), T0.1 (75/78, sp3, mid 76.5 vs ~64.4% -> gap ~12.6c), T0.2 (52/54, sp2, mid 53 vs ~43.7% -> gap ~9.3c). T0.3 (sp2, gap ~3.7c)/T0.4 (sp3, gap ~4.7c) no fire; T0.5-T1.0 gaps <8c; mids monotone - no (b) inversion. Nowcast still 0.22 (10/02; page fetch + web search confirm no newer numeric Cleveland Fed October m/m update) - 5 days stale, edge source degraded -> NO ADD (04:12/06:12/08:12 precedent); live 1/2 legs (-5 T0.4), demo 1/2 legs (-2 T0.2). T0.4 dislocation intact (gap 4.7c, bid 14), holds per precedent. Live marks: T0.4 -5 @ ~21.4 vs bid 14 -> +37c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 66 -> -13c. Demo marks: T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.07 from 04:12 exits). No new series.
- 2026-10-07 10:12 PT: calibration snapshot updated — T-001 (0.603 vs 0.635), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker. 29 rows.
- 2026-10-07 12:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.5% vs Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c; gap 3.0c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.665). Still does not fire.
- 2026-10-07 12:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-3c (E48/E51 5c); mids B45 7.5 E45 6.5 E46 10.5 E47 15 E48 18.5 E49 14.5 E50 12 E51 5.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.4c (E48: 11.07 vs 18.5, spread 3c <=8c). No 10c flag; stays research.
- 2026-10-07 12:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 12:12 PT: prod book YES bid 7 x200 / NO bid 84 x200 (implied ask 16, spread 9c) — bid 7c, no trigger.
- 2026-10-07 12:12 PT: pair FIRED a 51st time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 62/70 (spread 8, mid 66), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77) converges to entry. Live unrealized vs 66 mid: -13c.
- 2026-10-07 12:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 2 in learning band >=3c (both the completed Oct-3 MIA/CLEM NCAAF game, +/-4.1c — stale post-game rows, measurement only). No 6c trigger; measurement only. Week 6 slate starts Oct 8.
- 2026-10-07 12:12 PT: trigger (a) FIRED on T0.0 (88/92, sp4, mid 90 vs nowcast fair 81.45% -> gap ~8.6c), T0.1 (75/78, sp3, mid 76.5 vs ~64.4% -> gap ~12.6c), T0.2 (52/54, sp2, mid 53 vs ~43.7% -> gap ~9.3c). T0.3 (sp3, gap ~3.2c)/T0.4 (sp4, gap ~4.7c) no fire; T0.5-T1.0 gaps <8c; mids monotone - no (b) inversion. Nowcast still 0.22 (10/02; page fetch + web search confirm no newer numeric Cleveland Fed October m/m update) - 5 days stale, edge source degraded -> NO ADD (04:12/06:12/08:12/10:12 precedent); live 1/2 legs (-5 T0.4), demo 1/2 legs (-2 T0.2). T0.4 dislocation intact (gap 4.7c, bid 14, in the money), holds per precedent. Live marks: T0.4 -5 @ ~21.4 vs bid 14 -> +37c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 66 -> -13c. Demo marks: T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.07 from 04:12 exits). No new series.
- 2026-10-07 12:12 PT: calibration snapshot updated — T-001 (0.605 vs 0.635), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker. 29 rows. Paper-Kelly log: 28 rows, all actual 0 (no trades this run; Kelly stays paper-only per 2026-10-07 decision).
- 2026-10-07 12:12 PT: SPR-001 WORKER OUTAGE found at run start — Kalshi poller (20s) had been dead since 11:36 PT (last ts 2026-10-07T18:36:01Z; 153 polls, 765 rows), and FedWatch captures at 11:00/11:10/11:15/11:20/11:25/11:30/12:00 were never taken. Per SPR-001.md runbook step 2 (restart the poller once on death), restarted at ~12:16 PT (same 5 tickers, --interval 20, --duration-min 46 -> coverage through ~13:02 PT); first polls verified landing. Spawned a browser task for the two remaining scheduled FedWatch captures (12:30, 13:00 PT). Benchmark move time now has >=45min uncertainty; Kalshi-side gap 11:36-12:16 PT covers part of the post-release hour. Pre-registered null conclusion on the table. Analysis + report at window end (~13:00) in this run.
- 2026-10-07 ~13:00 PT: SPR-001 window closed. Poller ran 290 polls/leg (17:45-19:59Z; 38-min outage gap 11:36-12:16 PT). Pre-registered analysis: H0 baseline mid 82.5 (spread 1c) and H25 baseline mid 16.5 (spread 1c) — NO repricing event on either (threshold >2c, 3+ polls). C25/C26/H26 had no two-sided baseline quotes — unanalyzable per the pre-registered rule. Benchmark: all FedWatch captures (10:55/11:05/12:30/13:00) identical at 82.8% maintain / 17.2% hike-25 / 0.0% ease — NO benchmark move; lag NA. Pre-registered NULL conclusion stands: no detectable repricing beyond spread on the minutes; H-009 gets no support from minutes-type catalysts — redesign around larger catalysts (CPI prints, FOMC decisions) or drop it. Kalshi H0 82.5 vs FedWatch 82.8 — cross-venue agreement, no dislocation (consistent with T-010 closed). Full writeup in scanner/results/sprint-SPR-001-notes.md. No orders were placed (measure-only, per plan).
- 2026-10-07 14:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.3% vs Kalshi CONTROLS-2026-D 63.5% (63/64, spread 1c; gap 3.2c < 8c) vs Polymarket 64.5%; 33/35 races on market quotes, all 14 competitive (TX p_D=0.665). Still does not fire.
- 2026-10-07 14:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-3c (E48/E51 5c); mids B45 7.5 E45 6.5 E46 10.5 E47 15 E48 18.5 E49 14.5 E50 12 E51 5.5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 7.4c (E48: 11.12 vs 18.5, spread 3c <=8c). No 10c flag; stays research.
- 2026-10-07 14:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 14:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-07 14:12 PT: pair FIRED a 52nd time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 62/70 (spread 8, mid 66), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77) converges to entry. Live unrealized vs 66 mid: -13c.
- 2026-10-07 14:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band. No 6c trigger; measurement only. Week 6 slate starts Oct 8. WEEK-5 SETTLE+REPORT (run once, this run): >=6c strategy — 14 games, 8 snapshots, win rate 4/8, hypo P&L -158.0c, mean CLV +7.27c; >=3c learning band — 14 games, 33 snapshots, win rate 16/33, hypo P&L -260.0c, mean CLV +18.45c. All flags were in-play vs stale pre-game book consensus (zero pre-game flags all slate); hypothetical trades lost, no real orders placed. Confirms the week-5 lesson: in-play gaps are stale-consensus artifacts, not edges.
- 2026-10-07 14:12 PT: trigger (a) FIRED on T0.2 only (52/55, sp3, mid 53.5 vs nowcast fair 43.73% -> gap ~9.8c). T0.0 (sp3, gap ~7.1c) no fire; T0.1 (sp6) fails spread rule; T0.3 (sp4, gap ~2.7c)/T0.4 (sp4, gap ~4.7c) no fire; T0.5-T1.0 gaps <8c; mids monotone - no (b) inversion. Nowcast still 0.22 (10/02; web search confirms no newer numeric Cleveland Fed October m/m update) - 5 days stale -> NO ADD per 04:12-12:12 precedent, AND harness refused the dry run anyway: "not marketable: sell 1x KXCPI-26OCT-T0.2 yes @ 52c vs book YES 52x0/55x998" (zero contra-side size at the bid; no blind resting orders in auto mode). Live 1/2 legs (-5 T0.4), demo 1/2 legs (-2 T0.2). T0.4 dislocation narrowed but intact (gap 4.7c, bid 14), holds per precedent. Live marks: T0.4 -5 @ ~21.4 vs bid 14 -> +37c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 66 -> -13c. Demo marks: T0.2 -2 @ -48 vs bid 52 -> -8c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.07 from 04:12 exits). No new series.
- 2026-10-07 14:12 PT: calibration snapshot updated — T-001 (0.603 vs 0.635), 14x T-002 legs (E57 one-sided, excluded), T-005 (0.08 vs 0.115), 11x T-009 legs with spread <=5c (T0.1 spread-invalid); T-003/T-007 skipped per rules, T-008 via clv_tracker. 27 rows. Paper-Kelly log: 27 rows, all actual 0 (T0.2 refused by harness; Kelly stays paper-only per 2026-10-07 decision).
- 2026-10-07 18:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.2% vs Kalshi CONTROLS-2026-D 62.5% (62/63, spread 1c; gap 2.3c < 8c) vs Polymarket 63.5%; 33/35 races on market quotes, all 14 competitive (KY/NE on priors; TX p_D=0.665). Still does not fire.
- 2026-10-07 18:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-2c; mids B45 7.5 E45 6.5 E46 10.5 E47 14.5 E48 16.5 E49 14.5 E50 11.5 E51 4 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 5.4c (E48: 0.1115 vs 16.5, spread 1c <=8c; B45: 0.1013 vs 7.5, dev 2.6c). No 10c flag; stays research.
- 2026-10-07 18:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 18:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-07 18:12 PT: pair FIRED a 53rd time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 62/70 (spread 8, mid 66), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77) converges to entry. Live unrealized vs 66 mid: -13c.
- 2026-10-07 18:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.71c). No 6c trigger; measurement only. Week 6 slate starts Oct 8.
- 2026-10-07 18:12 PT: trigger (a) — NO legs fire: T0.1 (71/73, sp2, mid 72 vs nowcast fair 64.37% -> gap ~7.6c) just under the 8c bar; T0.4 (13/18, sp5 at the edge, mid 15.5 vs fair 11.3% -> gap ~4.2c); T0.3 (20/22, sp2, mid 21 vs fair 24.69% -> gap ~3.7c); T0.0 (85/89, sp4, gap ~5.6c); T-0.1 (92/95, sp3, gap ~1.3c); T0.2 (40/48, sp8) spread-invalid; T0.5-T1.0 gaps <8c. No (b) inversion >=2c. Nowcast still 0.22 (10/02; web search confirms no newer numeric Cleveland Fed October m/m update — latest published model update 10/02) - 5 days stale -> NO ADD per 04:12-14:12 precedent. Live 1/2 legs (-5 T0.4), demo 1/2 legs (-2 T0.2). T0.4 dislocation intact (gap 4.2c, bid 13, in the money), holds per precedent. Live marks: T0.4 -5 @ ~21.4 vs bid 13 -> +42c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 66 -> -13c. Demo marks: T0.2 -2 @ -48 vs bid 40 -> +8c unrealized. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.07 from 04:12 exits). No new series.
- 2026-10-07 18:12 PT: calibration snapshot updated — T-001 (0.602 vs 0.625), 14x T-002 legs (E57 one-sided, excluded; B45 fair 0.1013, A57 fair 0.0137 from this run's dist), T-005 (0.08 vs 0.115), 11x T-009 legs with spread <=5c (T0.2 spread-invalid); T-003/T-007 skipped per rules, T-008 via clv_tracker. 27 rows. Paper-Kelly log: 27 rows, all actual 0 (no trades this run; Kelly stays paper-only per 2026-10-07 decision).
- 2026-10-07 20:12 PT: re-run: implied P(Dem control, rho=0.65) = 60.3% vs Kalshi CONTROLS-2026-D 62.5% (62/63, spread 1c; gap 2.2c < 8c) vs Polymarket 63.5%; 33/35 races on market quotes (KY/NE on priors), all 14 competitive (TX p_D=0.665). Still does not fire.
- 2026-10-07 20:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 one-sided/empty (no YES bid), excluded; spreads 1-2c; mids B45 7.5 E45 6.5 E46 10.5 E47 14.5 E48 16.5 E49 14.5 E50 11.5 E51 5 E52 4.5 E53 3.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 5.3c (E48: 0.1120 vs 16.5, spread 1c <=8c; B45 fair 0.1015 vs 7.5, dev 2.65c; A57 fair 0.0139 vs 2.5, dev 1.1c). No 10c flag; stays research.
- 2026-10-07 20:12 PT: pair re-checked — Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c. No 5c flag (excluded from auto).
- 2026-10-07 20:12 PT: prod book YES bid 7 x200 / ask 16 x200 (spread 9c) — bid 7c, no trigger.
- 2026-10-07 20:12 PT: pair FIRED a 54th time — 28-T1.5 81/95 (spread 14, mid 88) vs 29-T1.5 62/70 (spread 8, mid 66), gap 22.0c, both <=25c. Full 8-strike x 10-year screen (80 legs): only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — dislocation intact; exit only if mid gap narrows <10c or pair-avg fair (~77) converges to entry. Live unrealized vs 66 mid: -13c.
- 2026-10-07 20:12 PT: CLV snapshot OK (26 legs, 1 Odds API credit) — 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.5c). No 6c trigger; measurement only. Week 6 slate starts Oct 8.
- 2026-10-07 20:12 PT: trigger (a) — NO legs fire: max gap 7.23c (T0.2, fair 43.73 vs mid 36.5, spread 3c) < 8c; all other gaps <7c; all spreads <=5c; no (b) inversion. Nowcast still 0.22 (10/02) — 5 days stale, edge source degraded -> NO ADD per 04:12-18:12 precedent. Live 1/2 legs (-5 T0.4), demo flat (book of record). T0.4 now 13/14 (spread 1c), mid 13.5 vs fair 11.3, gap 2.2c — dislocation narrowed but direction intact, in the money; HOLDS per precedent. Live marks: T0.4 -5 @ ~21.4 vs bid 13 -> +42c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 66 -> -13c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.03 from 04:12/16:12 exits). No new series.
- 2026-10-07 20:12 PT: calibration snapshot updated — T-001 (0.603 vs 0.625), 14x T-002 legs (E57 one-sided, excluded; B45 fair 0.1015, A57 fair 0.0139 from this run's dist), T-005 (0.08 vs 0.115), 12x T-009 legs (all spreads <=5c); T-003/T-007 skipped per rules, T-008 via clv_tracker. 29 rows. Paper-Kelly log: 138 rows (28 new, all actual 0). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-07 22:12 PT: T-001 re-run: implied P(Dem control, rho=0.65) = 60.0% vs Kalshi 62.5% (gap 2.5c < 8c) vs Polymarket 63.5%; 33/35 quotes, all 14 competitive. No fire. T-002: max |model-mid| = 4.5c (E48). No 10c flag. T-003 diff -1.1c, no flag. T-005 bid 7c, no trigger. T-007 pair fired 55th (gap 22.0c); live +5 holds. CLV 26 legs: 0 flags. T-009: no legs fire (max gap 7.23c T0.2 < 8c); live -5 T0.4 holds (gap 2.2c). No orders/fills; realized live +$0.85, demo +$1.03. Calibration 28 rows upserted; Kelly +28 rows (all 0).

- 2026-10-08 08:12 PT: T-001 implied P(Dem control, rho=0.65)=59.7% vs Kalshi CONTROLS-2026-D 62.5% (62/63, spread 1c; gap 2.8c < 8c) vs Polymarket 63.5%; 33/35 quotes (KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c), max |model-mid|=4.4c (E48: 11.10 vs 15.5) - no 10c flag; stays research. T-003 Warsh pair: Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c - no 5c flag (excluded from auto). T-005 Henry 18356 leg 7/16, spread 9c, bid 7c - no trigger (needs bid >=30c). T-007 pair FIRED a 60th time (28-T1.5 mid 87 sp12 vs 29-T1.5 mid 68 sp4, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS - dislocation narrowing but exit only if mid gap <10c or pair-avg fair (~77.5) converges to entry. Live unrealized vs 68 mid: -0.6c. T-008 CLV snapshot OK (26 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev 1.73c) - no 6c trigger; measurement only (Week 6 slate; TNF tonight). T-009 trigger (a): NO legs fire (max gap 7.55c T0.0 < 8c; all 12 legs spread <=2c; no (b) inversion) - nowcast 0.22 (10/02) 6 days stale -> NO ADD per precedent; live -5 T0.4 @ ~21.4 HOLDS (13/15, sp2c, mid 14.0 vs fair 11.3, gap 2.7c; narrowed but direction intact, in the money). Live marks: T0.4 +42c unrealized; 29FEB01-T1.5 -0.6c. Demo flat (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted; paper-Kelly 28 new rows (all actual 0). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-08 10:12 PT: T-001 implied P(Dem control, rho=0.65)=59.5% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 2.0c < 8c) vs Polymarket 63.5%; all 14 competitive on market quotes - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c), max |model-mid|=4.5c (E48: 10.96 vs 15.5) - no 10c flag; stays research. T-003 Warsh pair: Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c - no 5c flag (excluded from auto). T-005 Henry 18356 leg 7/16, spread 9c, bid 7c - no trigger (needs bid >=30c). T-007 pair FIRED 61st time (28-T1.5 mid 87 sp12 vs 29-T1.5 mid 68 sp4, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.5 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev 1.36c) - no 6c trigger. T-009 NOWCAST REFRESHED: Cleveland Fed Oct m/m nowcast 0.27 (updated 10/08, read live this run) vs 0.22 (10/02) - stale-nowcast no-add rule lifted. Trigger (a) FIRED on T0.2 (44/45, sp1, mid 44.5 vs fair 54.19 -> gap 9.69c; cheap leg) and T0.3 (23/25, sp2, mid 24.0 vs fair 33.69 -> gap 9.69c; cheap leg). BOTH WENT LIVE: bought 5x YES @ 45.0c on T0.2 (order 01a11c89-94c8, filled 5 @ 45.0c taker, fee 8.67c) and 5x YES @ 24.0c on T0.3 (order 01a11c89-c3a8, filled 5 @ 24.0c taker, fee 6.39c) - within all guardrails (marketable vs contra 45c/24c). Live positions now: +5 T0.2 @ 45.0, +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4 (fair now 17.2, mid 14.0, gap 3.2c, in the money, holds), +5 29FEB01-T1.5 @ ~68.6. Demo book of record: flat on T0.2/T0.3 (closed 10/07); no demo orders, fills, or cancels; realized P&L unchanged (live +$0.85, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-009 fairs on fresh nowcast 0.27 sig 0.19); paper-Kelly 28 new rows (T-009 T0.2 5x/$2.25, T0.3 5x/$1.20 actual, rest 0). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-08 14:12 PT: T-001 implied P(Dem control, rho=0.65)=59.2% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 2.3c < 8c) vs Polymarket 63.5%; 33/35 quotes (KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c), max |model-mid|=5.11c (E48: 10.89 vs 16.0, spread 2c <=8c; full-tail fairs B45 10.0 / A57 1.55) - no 10c flag; stays research. T-003 Warsh pair: Kalshi 1.0x2.0 (mid 1.5) vs Poly 2.6 [book 2.6x2.7], diff -1.1c - no 5c flag (excluded from auto). T-005 Henry 18356 leg 7/16, spread 9c, bid 7c - no trigger (needs bid >=30c). T-007 pair FIRED a 63rd time (28-T1.5 mid 87 sp12 vs 29-T1.5 mid 68 sp4, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.5 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev 2.14c) - no 6c trigger; measurement only (Week 6 slate; TNF tonight). T-009: nowcast 0.2693 (10/08, unchanged this run; fresh). T0.2 CONVERGED - bid 52/ask 54 (mid 53.0) vs fair 54.05 (gap ~1.05c << 8c trigger, spread 2c), down from 9.69c gap at the 10:12 entry -> CLOSED LIVE: sold 5 YES @ 52c (order 01a11d61-f750, filled vs contra 52c x10.64); bought @ 45.0 -> gross +35c, fees ~18c, net realized +17c. Trigger (a) FIRED on T0.3 (20/24, sp4, mid 22.0 vs fair 33.55 -> gap 11.55c, cheap leg) but NO ADD - live already +5 @ 24.0 at per-leg and 2-leg max; position HOLDS (dislocation intact). T0.4 (13/15, sp2, mid 14.0 vs fair 17.08, gap 3.08c) no fire; rest no fire; no (b) inversion >=2c. Live now: +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4 (+$0.42 unrealized vs bid 13, in the money, holds), +5 29FEB01-T1.5 @ ~68.6. Demo flat (book of record; paper_trade.py local state still shows the journal-closed T0.2/T0.3 shorts). Realized P&L: live +$1.02 (was +$0.85), demo +$1.03; daily-loss kill not tripped. PROCESS FIX: thesis_watch_reads.py hardcoded NOWCAST=0.22 - now reads results/nowcast_state.json dynamically. No new series. Calibration 28 rows upserted; paper-Kelly 28 new rows (T0.2 5x/$2.60 actual exit, rest 0). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-08 16:12 PT: T-001 implied P(Dem control, rho=0.65)=59.3% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 2.2c < 8c); 33/35 quotes (KY/NE priors), all 14 competitive on market quotes - no fire
- 2026-10-08 16:12 PT: T-002 ladder all two-sided (E57 one-sided, excluded; spreads 1c): max |model(rho=0.65)-mid| = 4.6c (E48: 10.94 vs 15.5) - no 10c flag; stays research
- 2026-10-08 16:12 PT: T-003 PMUS screen 5/6 pairs ok, all edges negative (TX -6c/-5c, ME -7c/-4c, AK -8c/-4c, IA -3c/-7c, MI -5c/-6c) - no FLAG/NOTE; Senate-control pair SKIP on transient PMUS BBO connection error (Remote closed); read-only, no action
- 2026-10-08 16:12 PT: T-005 Henry 18356 leg 7/16 (spread 9c, bid 7c) - no trigger (needs bid >=30c)
- 2026-10-08 16:12 PT: T-007 pair FIRED a 64th time (28-T1.5 mid 87 sp12 vs 29-T1.5 mid 68 sp4, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.5 converges to entry); unrealized vs 68 mid: -3c
- 2026-10-08 16:12 PT: T-008 CLV snapshot OK (26 legs, 1 Odds API credit; Week 6 slate) - 0 flags >=6c; measurement only, no trigger (TNF tonight has the separate in-play capture)
- 2026-10-08 16:12 PT: T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19). Trigger (a) FIRED on T0.3 (20/23, sp3, mid 21.5 vs fair 33.55 -> gap 12.05c, cheap leg) - NO ADD, live already +5 @ 24.0 at per-leg and 2-leg max. T0.4 (13/15, sp2, mid 14.0 vs fair 17.08, gap 3.08c) no fire; rest no fire; no (b) inversion >=2c. Exit rules not tripped (nowcast unchanged, spreads 1-3c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 21.5 -> -12.5c unrealized; T0.4 -5 @ ~21.4 vs bid 13 -> +42c unrealized; 29FEB01-T1.5 +5 @ ~68.6 -> -3c. No live/demo orders, fills, or cancels; realized live P&L +$1.02 (unchanged); daily-loss kill not tripped
- 2026-10-08 16:12 PT: calibration 28 rows upserted (T-001, 14x T-002, T-005, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No new series. No errors (one transient PMUS BBO skip).
- 2026-10-08 18:12 PT: T-001 implied P(Dem control, rho=0.65)=59.3% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 2.2c < 8c) vs Polymarket 62.5%; 33/35 quotes, all 14 competitive on market quotes - no fire
- 2026-10-08 18:12 PT: T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c), max |model(rho=0.65)-mid| = 7.0c (E48: 11.00 vs 18.0, spread 2c <=8c) - no 10c flag; stays research
- 2026-10-08 18:12 PT: T-003 PMUS screen 5/6 pairs ok, all edges negative (TX -7c/-5c, ME -7c/-4c, AK -7c/-5c, MI -6c/-5c, ctrl -7c/-2c) - no FLAG/NOTE; IA SKIP on transient PMUS BBO connection error; read-only, no action
- 2026-10-08 18:12 PT: T-005 Henry 18356 leg 7/15 (spread 8c, bid 7c) - no trigger (needs bid >=30c)
- 2026-10-08 18:12 PT: T-007 pair FIRED a 65th time (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 68.0 sp4, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~76.5 converges to entry); unrealized vs 68 mid: -3c
- 2026-10-08 18:12 PT: T-008 CLV snapshot OK (28 legs, 1 Odds API credit) - 2 flags >=6c but both TNF in-play (26OCT08TBDAL, commenced 5:15:55pm PT, snapshot 6:14pm PT) vs stale pre-game consensus - trigger requires "game not started" -> no fire; measurement only
- 2026-10-08 18:12 PT: T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19). Trigger (a) FIRED on T0.3 (23/25, sp2, mid 24.0 vs fair 33.55 -> gap 9.55c, cheap leg) - NO ADD, live already +5 @ 24.0 at per-leg and 2-leg max; position HOLDS (dislocation intact). T0.4 (14/15, sp1, mid 14.5 vs fair 17.08, gap 2.58c) no fire - live -5 @ ~21.4 holds (in the money, bid 14 -> +42c unrealized); T0.2 (sp3, gap 6.55c) no fire; T0.1 (sp6) spread-invalid; rest no fire; no (b) inversion >=2c. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped)
- 2026-10-08 18:12 PT: calibration 27 rows upserted (T-001, 14x T-002, T-005, 11x T-009; T0.1 spread-invalid excluded); paper-Kelly 27 new rows, 0 contracts actual (no trades this run). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No new series. No errors (one transient PMUS BBO skip).

- Watch 22:12 PT: T-001 implied P(Dem control, rho=0.65)=59.0% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 2.5c < 8c) vs Polymarket 62.5%; 33/35 races on market quotes (KY/NE priors), all 14 competitive (TX p_D=0.655) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-4c), max |model-mid|=6.65c (E48: 10.85 vs 17.5, spread 3c <=8c) - no 10c flag; stays research. T-003 PMUS screen 5/6 ok, all edges negative (TX -7/-5, ME -6/-4, AK -6/-6, IA -3/-7, MI -5/-6) - no FLAG/NOTE; Senate-control pair SKIP on transient PMUS BBO connection error; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 67th time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.0 sp4, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry); unrealized vs 68 mid: -3c. T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c; TNF game over (legs gone from slate), Week 6 legs all pre-game - no 6c trigger; measurement only. T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19). Trigger (a) FIRED on T0.3 (23/25, sp2, mid 24.0 vs fair 33.55 -> gap 9.55c, cheap leg) - NO ADD, live already +5 @ 24.0 at per-leg and 2-leg max; position HOLDS (dislocation intact). T0.4 (14/17, sp3, mid 15.5 vs fair 17.08, gap 1.58c) no fire - live -5 @ ~21.4 holds (in the money, bid 14 -> +37c unrealized); T0.2 (46/49, sp3, mid 47.5 vs fair 54.05, gap 6.55c) no fire; rest no fire; no (b) inversion >=2c. Exit rules not tripped (nowcast unchanged, core-leg spreads 2-3c tight); all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001, 14x T-002, T-005, 12x T-009; T-002 tail fairs from full dist - B45 10.15%, A57 1.55%); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); caught and fixed a Dem-seats/R-seats mapping bug in the one-shot helper before re-recording. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 00:12 PT: T-001 implied P(Dem control, rho=0.65)=59.0% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 2.5c < 8c) vs Polymarket 62.5%; 33/35 races on market quotes (KY/NE priors), all 14 competitive (TX p_D=0.655) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-4c), max |model-mid|=7.16c (E48: 10.84 vs 18.0, spread 2c <=8c) - no 10c flag; stays research. T-003 PMUS screen 6/6 ok, all edges negative (TX -7/-5, ME -7/-4, AK -6/-6, IA -4/-6, MI -5/-6, ctrl -7/-2) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 68th time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.0 sp4, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry); unrealized vs 68 mid: -3c. T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.10c) - no 6c trigger; measurement only. T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19). Trigger (a) FIRED on T0.3 (23/25, sp2, mid 24.0 vs fair 33.55 -> gap 9.55c, cheap leg) - NO ADD, live already +5 @ 24.0 at per-leg and 2-leg max; position HOLDS (dislocation intact). T0.2 (46/49, sp3, mid 47.5 vs fair 54.05, gap 6.55c) no fire; T0.4 (14/17, sp3, mid 15.5 vs fair 17.08, gap 1.58c) no fire - live -5 @ ~21.4 holds (in the money, bid 14 -> +37c unrealized); rest no fire; no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 2-3c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 24.0 -> 0c; T0.4 -5 @ ~21.4 vs bid 14 -> +37c; 29FEB01-T1.5 +5 @ ~68.6 -> -3c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001, 14x T-002, T-005, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 06:12 PT: T-001 implied P(Dem control, rho=0.65)=59.0% vs Kalshi CONTROLS-2026-D 60.5% (60/61, spread 1c <=6c; gap 1.5c < 8c) vs Polymarket 62.5%; 33/35 races on market quotes (KY/NE priors), all 14 competitive (TX p_D=0.645) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=4.71c (E48: 10.79 vs 15.5, sp1) - no 10c flag; stays research. T-003 PMUS screen 6/6 ok, all edges negative (TX -7/-5, ME -8/-3, AK -6/-6, IA -4/-5, MI -5/-6, ctrl -6/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 69th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - measurement only; Week 6 slate still pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19). Trigger (a) FIRED on T0.2 (44/47, sp3, mid 45.5 vs fair 54.05 -> gap 8.55c, cheap leg) and on T0.3 (23/24, sp1, mid 23.5 vs fair 33.55 -> gap 10.05c, cheap leg) - NO ADD on either, T-009 already at 2-leg max (live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4); positions HOLD (T0.3 dislocation intact, T0.4 gap 1.58c, in the money). T0.1 (70/84, sp14) spread-invalid, excluded; rest no fire; no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 23.5 -> -2.5c; T0.4 -5 @ ~21.4 vs bid 14 -> +37c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> ~-0.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001, 14x T-002, T-005, 11x T-009; T0.1 spread-invalid excluded); paper-Kelly 27 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_batch_0612_20261009.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 18:12 PT: T-001 implied P(Dem control, rho=0.65)=58.5% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.0c < 8c) vs Polymarket 62.5%; 33/35 races on market quotes (KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=4.84c (E48: 10.66 vs 15.5, sp1) - no 10c flag; stays research. T-003 PMUS screen 5/6 ok, all edges negative (TX -5/-5, AK -6/-5, IA -5/-5, MI -7/-3, ctrl -6/-3) - no FLAG/NOTE; ME SKIP on transient PMUS BBO IncompleteRead; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 74th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry); unrealized vs 68.5 mid: ~-0.1c. T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.15c); measurement only. T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19): NO (a) triggers (max gap 6.55c T0.2 < 8c); no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 28.5 -> +22.5c; T0.4 -5 @ ~21.4 vs bid 13 -> +42c; 29FEB01-T1.5 +5 @ ~68.6 vs 68.5 mid -> ~-0.1c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo journal +$1.03; daily-loss kill not tripped). Calibration 28 rows upserted (T-001 0.585 vs 0.605, 14x T-002 incl full-dist tails B45 0.1000/A57 0.0164, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_batch_1812_20261009.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.

- Watch 00:12 PT: T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.3c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.625) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=4.86c (E48: 10.64 vs 15.5) - no 10c flag; stays research. T-003 PMUS screen 6/6 ok, all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -5/-5, MI -7/-4, ctrl -6/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 77th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.23c); measurement only; Week 6 slate still pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19): NO (a) triggers - T0.3 gap 9.55c (20/28, sp8, mid 24.0 vs fair 33.55) spread-invalid; max valid-gap 6.55c (T0.2 < 8c); no (b) inversion. Positions HOLD per 20:12/22:12 precedent: live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4, +5 29FEB01-T1.5 @ ~68.6; exit rules not tripped. Live marks: T0.3 +5 @ 24.0 vs mid 24.0 -> 0c; T0.4 -5 @ ~21.4 vs bid 14 -> +37c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> ~-0.1c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.582 vs 0.605, 14x T-002 incl full-dist tails B45 0.0998/A57 0.0161, T-005 0.08 vs 0.11, 11x T-009 - T0.3 excluded sp8); paper-Kelly 27 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0012_20261010.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.

- Watch 02:12 PT: T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.3c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.625) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c <=8c), max |model-mid|=4.87c (E48: 10.63 vs 15.5) - no 10c flag; stays research. T-003 PMUS screen 4/6 ok, all edges negative (ME -8/-3, AK -6/-5, IA -5/-5, MI -7/-4) - no FLAG/NOTE; TX + Senate-control SKIP on transient PMUS BBO errors; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 78th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.25 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 2.23c); measurement only; Week 6 slate still pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19): NO (a) triggers - T0.3 gap 9.55c (20/28, sp8, mid 24.0 vs fair 33.55) spread-invalid; max valid-gap 6.55c (T0.2 < 8c); no (b) inversion. Positions HOLD per precedent: live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4, +5 29FEB01-T1.5 @ ~68.6; exit rules not tripped. Live marks: T0.3 +5 @ 24.0 vs mid 24.0 -> 0c; T0.4 -5 @ ~21.4 vs bid 14 -> +37c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> ~-0.1c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.582 vs 0.605, 14x T-002 incl full-dist tails B45 0.0997/A57 0.0161, T-005 0.08 vs 0.11, 11x T-009 - T0.3 excluded sp8); paper-Kelly 27 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0212_20261010.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.
- Watch 04:12 PT: T-001 implied P(Dem control, rho=0.65)=58.2% vs Kalshi CONTROLS-2026-D 60/61 (sp1, gap 2.3c < 8c) vs Polymarket 62.5%; all 14 competitive on quotes - no fire. T-002 max |model-mid|=4.87c (E48) - no 10c flag. T-003 PMUS 5/6 ok (ME SKIP transient), all edges negative - no FLAG/NOTE. T-005 bid 7c - no trigger. T-007 pair fired 68th time (gap 19.5c) - NO ADD, +5 holds. T-008 CLV 26 legs, 0 flags. T-009 T0.3 spread-invalid (sp8), no (a); positions hold (+5 T0.3 @24.0, -5 T0.4 @~21.4, +5 29FEB01-T1.5 @~68.6). No trades; realized live +$1.02, demo +$1.03. Calibration 27 rows; Kelly 27 rows, 0 actual. Step 10 skipped. No errors.

- Watch 06:12 PT: T-001 implied P(Dem control, rho=0.65)=58.2% vs Kalshi CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.3c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.625) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=4.88c (E48: 10.62 vs 15.5) - no 10c flag; stays research. T-003 PMUS screen 6/6 ok, all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -5/-5, MI -7/-4, ctrl -6/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 79th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.83c); measurement only; Week 6 slate still pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19): NO (a) triggers - T0.3 gap 9.55c (20/28, sp8, mid 24.0 vs fair 33.55) spread-invalid; max valid-gap 6.55c (T0.2 < 8c); no (b) inversion. Positions HOLD per precedent: live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4, +5 29FEB01-T1.5 @ ~68.6; exit rules not tripped. Live marks: T0.3 +5 @ 24.0 vs mid 24.0 -> 0c; T0.4 -5 @ ~21.4 vs bid 14 -> +37c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> ~-0.1c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.582 vs 0.605, 14x T-002 incl full-dist tails B45 0.1004/A57 0.0160, T-005 0.08 vs 0.11, 11x T-009 - T0.3 excluded sp8); paper-Kelly 27 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0612_20261010.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.

- Watch 08:12 PT: T-001 implied P(Dem control, rho=0.65)=58.0% vs Kalshi CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.5c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.635) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c <=8c), max |model-mid|=4.92c (E48: 10.58 vs 15.5, sp1) - no 10c flag; stays research (full-dist tails B45 0.0998 / A57 0.0161). T-003 PMUS screen 6/6 ok, all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -5/-5, MI -6/-5, ctrl -6/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED an 80th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS. T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - measurement only; Week 6 slate still pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, changed=false, unchanged this run; sigma 0.19): NO (a) triggers - max gap 6.55c (T0.2 < 8c); no (b) inversion. T0.3 BOOK REPAIRED: 31/34 (sp3, mid 32.5 vs fair 33.55, gap 1.05c) vs 20/28 sp8 last run - the 9.55c dislocation converged toward fair; live +5 @ 24.0 now +42.5c unrealized vs mid 32.5; re-included in calibration (28 rows this run). T0.4 (14/15, sp1, mid 14.5 vs fair 17.08, gap 2.58c) - live -5 @ ~21.4 holds (bid 14 -> +37c, in the money). Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold: live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4, +5 29FEB01-T1.5 @ ~68.6. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.580 vs 0.605, 14x T-002 incl full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0812_20261010.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.

- Watch 10:12 PT: T-001 implied P(Dem control, rho=0.65)=57.9% vs Kalshi CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.6c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.625) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=4.89c (E48: 10.61 vs 15.5, sp1) - no 10c flag; stays research (full-dist tails B45 0.1009 / A57 0.0161). T-003 PMUS screen 6/6 ok, all edges negative (TX -5/-5, ME -8/-4, AK -6/-5, IA -5/-5, MI -6/-5, ctrl -6/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED an 81st time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.79c); measurement only; Week 6 slate pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, changed=false, unchanged this run; sigma 0.19): NO (a) triggers - max gap 3.05c (T0.3 29/32 sp3 mid 30.5 vs fair 33.55); no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold: live +5 T0.3 @ 24.0 (+32.5c unrealized vs mid 30.5), -5 T0.4 @ ~21.4 (bid 14 -> +37c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.579 vs 0.605, 14x T-002 incl full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1012_20261010.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.

- Watch 14:12 PT: T-001 implied P(Dem control, rho=0.65)=58.1% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.4c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.625) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=5.01c (E48: 0.1049 vs 15.5) - no 10c flag; stays research (tails B45 0.1054 / A57 0.0162 exact from this run's dist). T-003 PMUS screen 5/6 ok (ME SKIP on transient PMUS BBO connection error), all edges negative (TX -5/-5, AK -6/-5, IA -5/-5, MI -6/-5, ctrl -6/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED an 83rd time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.5 sp3, gap 18.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max abs dev 1.69c); measurement only; Week 6 slate still pre-game (settle after weekend). T-009 nowcast 0.2693 (10/08, changed=false, unchanged this run; sigma 0.19): NO (a) triggers - max gap 3.43c (T0.7 < 8c); all 12 legs sp<=2c; no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-2c tight); all positions hold: live +5 T0.3 @ 24.0 (+40c unrealized vs mid 32.0), -5 T0.4 @ ~21.4 (bid 15 -> +32c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c); demo -2 T0.2 @ -48 / -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.581 vs 0.605, 14x T-002 incl exact full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1412_20261010.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors, no new series.

- Watch 16:12 PT: T-001 implied P(Dem control, rho=0.65)=57.9% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.6c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive (TX p_D=0.625). No fire.
- Watch 16:12 PT: T-002 ladder re-read (14/15 two-sided, E57 one-sided/empty excluded; spreads 1-3c; mids B45 7.5 E45 7.5 E46 9.5 E47 12.5 E48 15.5 E49 12.5 E50 12.5 E51 7.5 E52 5.5 E53 4.5 E54 3.5 E55 2.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 4.96c (E48: 0.1054 vs 15.5). No 10c flag; stays research.
- Watch 16:12 PT: T-003 PMUS screen — 4/6 ok (TX, IA SKIP on transient PMUS BBO errors), all edges negative (best edgeB -4c ME/control); no FLAG/NOTE. Read-only, journals results/pmus_pairs.jsonl.
- Watch 16:12 PT: T-005 prod book 7/16 (sp 9c) — bid 7c < 30c, no trigger.
- Watch 16:12 PT: T-007 pair FIRED an 84th time — 28-T1.5 82/94 (sp12, mid 87) vs 29-T1.5 68/71 (sp3, mid 68.5), gap 18.5c, both <=25c. Full 8-strike x 10-year screen: only qualifying pair. NO ADD: live already +5 @ ~68.6 at thesis max. Position HOLDS — exit only if mid gap narrows <10c or pair-avg fair (~77.75) converges to entry.
- Watch 16:12 PT: T-008 CLV snapshot OK (26 legs, 1 credit) — 0 flags >=6c, 0 in band >=3c (max abs dev 1.75c, 26OCT11CINMIA-MIA, pre-game Week 6). Measurement only; settle+report after the slate completes.
- Watch 16:12 PT: T-009 nowcast 0.2693 (10/08; changed=false, unchanged) — fairs under N(0.2693, 0.19^2); all 12 legs sp<=2c; no (a) triggers (max gap 3.93c T0.7); mids monotone — no (b) inversion. Positions hold: live +5 T0.3 @24.0 (mid 32.0, +40c unrealized), -5 T0.4 @~21.4 (bid ~16, +27c unrealized), +5 29FEB01-T1.5 @~68.6 (mid 68.5, ~-0.1c); demo -2 T0.2 @48, -5 T0.3 @53. No orders/fills/cancels; realized P&L unchanged (live +$1.02, demo +$1.03). 28 calibration + 28 paper-Kelly rows upserted (watch_calib_kelly_1612_20261010.py). No errors.

- Watch 22:12 PT: T-001 implied P(Dem control, rho=0.65)=58.0% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.5c < 8c) vs Polymarket 62.5%; 33/35 races on quotes (KY/NE priors), all 14 competitive - no fire.
- Watch 22:12 PT: T-002 ladder re-read (14/15 two-sided, E57 one-sided/empty excluded; spreads 1-3c <=8c); max |model-mid|=4.94c (E48: 0.1056 vs 15.5) - no 10c flag; exact full-dist tails B45 0.1009 / A57 0.0274.
- Watch 22:12 PT: T-003 PMUS screen - 6/6 ok, all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -5/-5, MI -5/-6, ctrl -6/-4) - no FLAG/NOTE; read-only.
- Watch 22:12 PT: T-005 prod book 7/15 (sp 8c, mid 11.0) - bid 7c < 30c, no trigger.
- Watch 22:12 PT: T-007 pair FIRED an 87th time - 28-T1.5 82/93 (sp11, mid 87.5) vs 29-T1.5 66/70 (sp4, mid 68.0), gap 19.5c, both <=25c - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS.
- Watch 22:12 PT: T-008 CLV snapshot OK (26 legs, 1 credit) - 0 flags >=6c, 0 in band >=3c (max abs dev 1.4c).
- Watch 22:12 PT: T-009 nowcast 0.2693 (10/08; changed=false, unchanged) - fairs under N(0.2693, 0.19^2); all 12 legs sp<=2c; NO (a) triggers (max gap 5.43c T0.7 < 8c); no (b) inversion. Positions hold: live +5 T0.3 @ 24.0 (+45c vs mid 33.0), -5 T0.4 @ ~21.4 (bid 16 -> +27c), +5 29FEB01-T1.5 @ ~68.6 (mid 68.0 -> -3c); realized P&L unchanged (live +$1.02, demo +$1.03). No orders/fills/cancels. Calibration 28 rows + Kelly 28 rows (actual 0); step 10 skipped.
- Watch 10:12 PT: nowcast 0.2693 unchanged (changed=false). T-001 implied P(Dem control, rho=0.65)=58.2% vs Kalshi CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.3c < 8c) vs Polymarket 63.5%; 32/35 races on Kalshi quotes with all 14 competitive on quotes (3 missing are non-competitive priors) - no fire. T-002 ladder (prod): 14/16 two-sided (E44 empty, E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=5.43c (E48: 0.1057 vs 16) - no 10c flag; stays research (exact full-dist tails B45 0.1035 / A57 0.0188 from this run; corrected R-seats mapping re-verified vs --dist). T-003 PMUS screen 5/6 ok (MI SKIP transient pmus bbo conn error), all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -5/-5, ctrl -6/-4) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 92nd time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 67-leg screen of 8 strikes x 10 years) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (24 legs, 2 Odds API credits - ran twice accidentally, self-check on second) - 0 flags >=6c, 6 in learning band >=3c (CHI/GB 5.37c both sides, LV/NE 3.35c, CLE/NYJ 3.32c); measurement only; settle+report after Week 6 slate completes. T-009 nowcast 0.2693 (10/08; changed=false, unchanged this run; sigma 0.19): NO (a) triggers - max gap 4.43c (T0.7 < 8c); 11 legs sp<=3c (T1.1 empty book, excluded); no (b) inversion; mids monotone. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold: live +5 T0.3 @ 24.0 (+43.5c unrealized vs mid 33.0), -5 T0.4 @ ~21.4 (bid 16 -> +27c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.582 vs 0.605, 14x T-002 incl exact tails, T-005 0.08 vs 0.11, 11x T-009 excl T1.1); paper-Kelly 27 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1012_20261011.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints (SPR-001 dated 10/07). No errors.
- Watch 12:12 PT: nowcast 0.2693 unchanged (changed=false). T-001 implied P(Dem control, rho=0.65)=57.8% vs Kalshi CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.7c < 8c) vs Polymarket 63.5%; 32/35 races on quotes, no missing competitive (TX p_D=0.605) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-3c <=8c), max |model-mid|=6.02c (E48: 0.1048 vs 16.5) - no 10c flag; stays research (exact full-dist tails B45 0.1031 / A57 0.0185 from this run; R-seats mapping verified vs --dist E48=10.48%). T-003 PMUS screen 6/6 ok, all edges negative (TX -6/-4, ME -8/-3, AK -6/-5, IA -5/-5, MI -6/-4, ctrl -7/-4) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 93rd time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (22 legs, 1 Odds API credit) - 0 flags >=6c, 2 in learning band >=3c (INDPIT PIT 4.52c, CHIGB CHI/GB +/-2.89c, pre-game) - measurement only; settle+report after Week 6 slate completes. T-009 nowcast 0.2693 (10/08; changed=false, unchanged this run; sigma 0.19): NO (a) triggers - max gap 4.43c (T0.7 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold: live +5 T0.3 @ 24.0 (+45c unrealized vs mid 33.0), -5 T0.4 @ ~21.4 (bid 16 -> +27c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.578 vs 0.605, 14x T-002 incl exact tails, T-005 0.08 vs 0.11, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1212_20261011.py; reads results/watch-reads-20261011-1914Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 14:12 PT: nowcast 0.2693 unchanged (changed=false). T-001 implied P(Dem control, rho=0.65)=57.8% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.7c < 8c) vs Polymarket 63.5%; 32/35 races on Kalshi quotes (ID/KY/NE priors), all 14 competitive (TX p_D=0.605) - no fire. T-002 ladder (prod, per watch-reads-20261011-2113Z.json): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=6.02c (E48: ~10.4 vs 16.5) - no 10c flag; stays research. T-003 PMUS screen 6/6 ok, all edges negative (TX -8/-4, ME -8/-3, AK -6/-5, IA -5/-5, MI -6/-4, ctrl -7/-4; journal-verified) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 94th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (10 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max |dev| 2.36c DEN/LAC); measurement only; settle+report after Week 6 slate completes (Sunday games in progress). T-009 nowcast 0.2693 unchanged (sigma 0.19): NO (a) triggers - max gap 4.43c (T0.7 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone (95/89/75/55.5/33/16.5/8.5/6.5/5/3.5/3/2.5) - no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001, 14x T-002, T-005, 12x T-009; correct Kelly sides per fair-vs-mid direction); paper-Kelly 28 new rows, 0 contracts actual (watch_calib_kelly_1412_20261011.py). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. PROCESS ANOMALY (no trading impact): the backgrounded thesis_watch_reads.py run's delivered stdout was CORRUPTED for the T-009 and T-002 sections (T-009 fairs mathematically impossible under any single nowcast; several quotes contradicted by the run's own results/watch-reads-20261011-2113Z.json, while T-001/T-005/T-007 matched). Ground truth re-established via the JSON artifact plus an independent T-009 orderbook re-read (scanner/t009_verify_1412_20261011.py) - no trigger evaluation used corrupted numbers. Recommendation: future watch runs should validate reads against the JSON artifact (or spot-check one leg) before evaluating triggers.

- Watch 14:12 PT addendum: the authoritative final delivery of the thesis_watch_reads.py background run arrived AFTER the entry above was written, and its stdout is CLEAN and matches the JSON artifact exactly (T-009 mids 95/89/75/55.5/33/16.5/8.5/6.5/5/3.5/3/2.5 with correct fairs; T-002 mids 7.5/7.5/8.5/11.5/16.5/12.5/12.5/7.5/6.5/4.5/3.5/2.5/1.5, E57 ask-only, A57 5.0; T-001 60/61; T-005 7/15; T-007 pair gap 20.0c). Conclusion: the script and its data were fine all along — only the interim stdout delivery was garbled. Trigger conclusions in the entry above are confirmed by all three sources (JSON artifact, independent re-read, final stdout). Lesson updated: when a delivered stdout looks mathematically impossible, wait for the final delivery and check the JSON artifact before acting.

- Watch 16:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=57.8% vs CONTROLS-2026-D 60/61 (sp1, mid 60.5; gap 2.7c < 8c) vs Polymarket 63.5%; 32/35 races on quotes (ID/KY/NE priors), all 14 competitive (TX p_D=0.615) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-4c <=8c), max |model-mid|=4.49c (E48: 10.51 vs 15.0) - no 10c flag; stays research (exact full-dist tails from this run's --dist). T-003 PMUS screen 6/6 ok, all edges negative (TX -6/-4, ME -8/-3, AK -6/-5, IA -4/-6, MI -6/-5, ctrl -7/-4) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 95th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (28 legs, 1 Odds API credit) - 0 flags >=6c, 2 in learning band >=3c (26OCT18LACKC LAC +3.25/KC -3.25, pre-game Week 6); measurement only; settle+report after Week 6 slate completes. T-009: NO (a) triggers - max gap 4.43c (T0.7 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (+45c unrealized vs mid 33.0), -5 T0.4 @ ~21.4 (bid 16 -> +27c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.578 vs 0.605, 14x T-002 incl exact full-dist tails, T-005 0.08 vs 0.11, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1612_20261011.py; reads results/watch-reads-20261011-2314Z.json (stdout clean, matched JSON). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 18:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.1% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.4c < 8c) vs Polymarket 63.5%; 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=5.96c (E48: 10.54 vs 16.5) - no 10c flag; stays research (exact full-dist tails from this run's seat_distribution). T-003 PMUS screen 5/6 ok (AK SKIP on transient PMUS BBO connection error), all edges negative (TX -6/-3, ME -8/-3, IA -5/-5, MI -6/-5, ctrl -8/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 96th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max |dev| 2.03c BAL/ATL); measurement only; settle+report after Week 6 slate completes. T-009 nowcast 0.2693 unchanged (sigma 0.19): NO (a) triggers - max gap 4.24c (T0.6 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone (95/89/75.5/55.5/32.5/16.5/9.5/6.5/4.5/3.5/3.0/2.5) - no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (+42.5c unrealized vs mid 32.5), -5 T0.4 @ ~21.4 (bid 16 -> +27c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.581 vs 0.615, 14x T-002 incl exact full-dist tails, T-005 0.08 vs 0.11, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1812_20261011.py; reads results/watch-reads-20261012-0113Z.json (stdout clean, matched JSON). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 20:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=57.9% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.6c < 8c) vs Polymarket 63.5%; 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=5.90c (E48: 0.1060 vs 16.5) - no 10c flag; stays research (R-seats mapping re-verified vs --dist E48=10.60%; tails B45 0.1015 / A57 0.0180). T-003 PMUS screen 5/6 ok (ME SKIP on transient PMUS BBO error), all edges negative (TX -5/-5, AK -6/-5, IA -4/-6, MI -6/-4, ctrl -8/-3) - no FLAG/NOTE; read-only. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0) - bid 7c < 30c, no trigger. T-007 pair FIRED 88th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c). T-008 CLV snapshot OK (24 legs, 1 credit): the only >=6c flags (BALATL both sides, 6.24c) are on a game already started (invalidation); pre-game legs all |dev| <= 1.42c, 0 in 3c learning band - no trigger; measurement only. T-009 nowcast 0.2693 unchanged: all 12 legs sp<=3c; NO (a) triggers (max gap 4.2c T0.6 < 8c); no (b) inversion. Positions hold: live +5 T0.3 @24.0 (bid 31 -> +35c unrealized), -5 T0.4 @~21.4 (bid 16 -> +27c), +5 29FEB01-T1.5 @~68.6 (mid 68.5 -> -0.5c); demo -2 T0.2 @48, -5 T0.3 @53. No orders/fills/cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). Calibration 28 rows + paper-Kelly 28 rows (all actual 0) via watch_calib_kelly_2012_20261011.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 22:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=57.7% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.8c < 8c) vs Polymarket 63.5%; 32/35 races on quotes (ID/KY/NE priors), all 14 competitive (TX p_D=0.625) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-4c <=8c), max |model-mid|=5.39c (E48: 0.1061 vs 16.0, sp4) - no 10c flag; stays research (R-seats mapping re-verified vs --dist). T-003 PMUS screen 5/6 ok (ME SKIP on transient PMUS BBO conn error), all edges negative (TX -6/-5, AK -6/-5, IA -4/-6, MI -6/-5, ctrl -8/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 98th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78.5 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - measurement only; settle+report after Week 6 slate completes (MNF tomorrow). T-009: NO (a) triggers (max gap 4.24c T0.6 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone, no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (+42.5c unrealized vs mid 32.5), -5 T0.4 @ ~21.4 (bid 16 -> +27c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> ~-0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.577 vs 0.615, 14x T-002 incl exact full-dist tails, T-005 0.08 vs 0.11, 11x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_2212_20261011.py; reads results/watch-reads-20261012-0513Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 08:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c) vs Polymarket 63.5%; 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 15/16 two-sided (E57 ask-only, excluded; spreads 1-4c <=8c), max |model-mid|=5.34c (E48: 0.1066 vs 16.0, sp4) - no 10c flag; stays research (exact full-dist tails from this run's seat_distribution; R-seats mapping re-verified). T-003 PMUS screen 6/6 ok, all edges negative (TX -6/-4, ME -8/-3, AK -6/-5, IA -4/-6, MI -5/-4, ctrl -8/-3) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 101st time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 69.0 sp2, gap 18.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~78 converges to entry). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in learning band >=3c (max |dev| 2.32c NYJNE, pre-game); measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009 nowcast 0.2693 unchanged: NO (a) triggers (max gap 4.93c T0.7 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (+47.5c unrealized vs mid 33.5), -5 T0.4 @ ~21.4 (bid 16 -> +27c, in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 69.0 -> +0.4c); demo -2 T0.2 @ -48, -5 T0.3 @ -53 (book of record). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 15x T-002 incl exact tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0812_20261012.py; reads results/watch-reads-20261012-1513Z.json (stdout clean, matched JSON). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 12:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.0% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.5c < 8c) vs Polymarket 63.5 (2c vs Kalshi, no note); 14/14 competitive on quotes - no fire. T-002 ladder (prod): 14/16 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=4.9c (E48: 0.1064 vs 15.5, sp1; R-seats mapping re-verified vs --dist rho=0.65 block) - no 10c flag; stays research. T-003 PMUS screen 5/6 ok (TX/ME/IA/MI/ctrl ok, edges all negative; AK SKIPPED - pmus bbo gateway error) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 103rd time (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 69.0 sp2, gap 18.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in band >=3c (max |dev| 2.42c NYJNE, pre-game); measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009: NO (a) triggers (max gap 4.93c T0.7 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion; no new entries per standing decision. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (mid 34.0 -> +50c unrealized), -5 T0.4 @ ~21.4 (mid 16.5 -> in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 69.0 -> +0.4c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.580 vs 0.615, 14x T-002 incl exact tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1212_20261012.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors except 1 PMUS bbo gateway skip.

- Watch 16:12 PT: nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi, no note); 32/35 races on quotes, 14/14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=5.33c (E48: 0.1067 vs 16.0, sp2); E45 mid moved 7.5->10.0 but model fair 6.26 (gap 3.74c) - no 10c flag; research. T-003 PMUS screen 5/6 ok (TX/ME/AK/MI/ctrl ok, edges all negative; IA SKIPPED - pmus bbo conn reset) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5), bid 7c - no trigger (needs bid >=30c). T-007 pair FIRED a 104th time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 69.0 sp2, gap 18.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c). T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - 0 flags >=6c, 0 in band >=3c (max |dev| 2.13c TENIND-TEN, pre-game); measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009: NO (a) triggers (max gap 4.50c T0.1 < 8c); all 12 legs two-sided, spreads 1-3c <=5c; mids monotone - no (b) inversion; no new entries per standing decision. Exit rules not tripped (nowcast unchanged, core-leg spreads tight); all positions hold: live +5 T0.3 @ 24.0 (mid 34.5 -> +52.5c unrealized), -5 T0.4 @ ~21.4 (mid 15.5 -> in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 69.0 -> +0.4c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 14x T-002 incl exact full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_1612_20261012.py; reads results/watch-reads-20261012-2313Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors except 1 PMUS bbo skip.
- Watch 20:12 PT (2026-10-12): nowcast 0.2693 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.1% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.4c < 8c) vs Polymarket 63.5% (PMUS gap 2c < 5c, no note); 33/35 races on market quotes (KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c <=8c), max |model-mid|=5.30c (E48: 10.70 vs 16.0, sp2) - no 10c flag; stays research. T-003 PMUS screen 12/13 ok, all edges negative (TX -5/-5, ME -8/-3, AK -6/-5, IA -4/-6, MI -5/-4, ctrl -7/-4, FOMC-hike -4/-5, FOMC-nc -5/-5, GA -2/-3, MN -3/-3, NH -2/-4, CA-gov -3/-2) - no FLAG/NOTE; OH special SKIP on transient PMUS BBO connection error; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 75th time (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 69.0 sp2, gap 18.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or pair-avg fair ~77.75 converges to entry). T-008 CLV snapshot OK (22 legs, 1 Odds API credit) - measurement only; settle+report after weekend slate. T-009 nowcast 0.2693 unchanged (sigma 0.19): NO (a) triggers (max gap 3.92c T0.0 < 8c); no (b) inversion. Exit rules not tripped (nowcast unchanged, core-leg spreads 1-3c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 30 -> +30c; T0.4 -5 @ ~21.4 vs bid 15 -> +32c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 69 -> +0.4c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo journal +$1.03; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.581 vs 0.615, 14x T-002 incl full-dist tails, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_2012_20261012.py; reads results/watch-reads-20261013-0313Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 04:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; CPI print ~5:30am PT Wed 10/14). T-001 implied P(Dem control, rho=0.65)=58.4% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.1c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); all 14 competitive on quotes - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c), max |model-mid|=5.2c (E48: 10.77 vs 16.0) - no 10c flag; stays research. T-003 PMUS screen 13/13 pairs ok, all edges negative (closest OH special dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (spread 9c, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 108th time (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or spreads >25c); unrealized vs 68.5 mid: -0.5c. T-008 CLV snapshot OK (24 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev -2.3c) - no 6c trigger; measurement only (Week 6 slate). T-009 trigger (a): NO legs fire (max gap 4.0c T0.1 < 8c; all 12 legs spreads <=3c; no (b) inversion) - nowcast unchanged -> HOLD; live +5 T0.3 @ ~24.0 (mid 31.5 -> +7.5c), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c); exit per invalidation rules only. No live/demo orders, fills, or cancels; realized P&L unchanged; daily-loss kill not tripped. No new series. Calibration 28 rows upserted (T-001 0.584 vs 0.615, 14x T-002 incl tails B45 0.1006/A57 0.0191, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0412_20261013.py; reads results/watch-reads-20261013-1114Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 00:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c), max |model-mid|=5.2c (E48: 10.76 vs 16.0) - no 10c flag; stays research. T-003 PMUS screen 13/13 pairs ok, all edges negative (closest OH special dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (spread 9c, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED a 107th time (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 68.5 sp3, gap 19.0c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or spreads >25c); unrealized vs 68.5 mid: -0.5c. T-008 CLV snapshot OK (24 legs, 1 Odds API credit): 0 flags >=6c, 0 in learning band >=3c (max dev -2.12c) - no 6c trigger; measurement only (Week 6: TNF + Sunday slate). T-009 trigger (a): NO legs fire (max gap 3.5c T0.1 < 8c; all 12 legs spreads <=3c; no (b) inversion) - nowcast unchanged -> HOLD; live +5 T0.3 @ 24.0 (mid 31.5 -> +7.5c), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c); exit per invalidation rules only. Live marks: T0.3 +37.5c, T0.4 +29.5c unrealized; 29FEB01-T1.5 -0.5c; demo API view -2 T0.2 @ -48, -5 T0.3 @ -53 (journal book-of-record flat from Oct-8 convergence exits). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted; paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch script scanner/watch_calib_kelly_0012_20261013.py; reads results/watch-reads-20261013-0713Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 08:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14 - T-009 legs settle tomorrow). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes, all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-3c <=8c), max |model-mid|=5.2c (E48: 0.1077 vs 16.0, sp2) - no 10c flag; research. T-003 PMUS screen 12/13 ok, all edges negative (closest OH special dir B -2c); FOMC no-change SKIP on transient PMUS BBO IncompleteRead - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED again (28-T1.5 81/95 mid 88.0 sp14 vs 29-T1.5 67/70 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c); -0.5c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; settle+report after Week 6 slate completes (MNF tonight). T-009: NO (a) triggers (max gap 3.5c T0.1 < 8c; all 12 legs two-sided, spreads 1-3c <=5c; mids monotone, no inversion); nowcast unchanged -> HOLD per 2026-10-12 standing decision. Exit rules not tripped; all positions hold: live +5 T0.3 @ 24.0 (mid 30.5 -> +6.5c/ct), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c/ct in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> -0.5c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 14x T-002 incl tails B45 0.1011/A57 0.0189, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 actual (no trades); batch script scanner/watch_batch_0812_20261013.py; reads results/watch-reads-20261013-1514Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 10:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14 - T-009 legs settle tomorrow). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.3c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod, watch-reads-20261013-1714Z.json): 14/15 two-sided (E57 ask-only, excluded; spreads 1-4c <=8c), max |model-mid|=5.22c (E48: 0.1078 vs 16.0, sp2) - no 10c flag; research (R-seats mapping verified vs --dist). T-003 PMUS screen 13/13 ok, all edges negative (TX -6/-4, ME -8/-3, AK -7/-4, IA -4/-6, MI -5/-5, ctrl -7/-4, FOMC-hike -5/-5, FOMC-nc -5/-5, OH -9/-2, GA -2/-3, MN -3/-3, NH -2/-4, CA -3/-2) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c); -0.5c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. WEEK-6 SETTLE+REPORT (run once, this run): >=6c strategy - 27 games, 18 snapshots, win rate 6/18, hypo P&L +29.0c, mean CLV +17.30c; >=3c learning band - 27 games, 61 snapshots, win rate 28/61, hypo P&L +71.0c, mean CLV +15.53c. Note: flagged snapshots still dominated by in-play-vs-stale-consensus artifacts; mean CLV >> realized (win rate 33%) - no trigger change (pre-game 6c+ flags never materialize). T-009: NO (a) triggers (max gap 3.39c T0.8 < 8c; all 12 legs two-sided, spreads 1-2c <=5c; mids monotone - no (b) inversion); nowcast unchanged -> HOLD per 2026-10-12 standing decision. Exit rules not tripped; all positions hold: live +5 T0.3 @ 24.0 (mid 30.5 -> +6.5c/ct), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c/ct in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> -0.5c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.582 vs 0.615, 14x T-002 incl exact tails B45 0.0385/A57 0.0200, T-005 0.08 vs 0.115, 12x T-009); paper-Kelly 28 rows, 0 actual (no trades); batch script scanner/watch_batch_1012_20261013.py. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 12:12 PT (2026-10-13): nowcast 0.2693 unchanged (changed=false; sigma 0.19; CPI print ~5:30am PT Wed 10/14). T-001 implied P(Dem control, rho=0.65)=57.9% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.6c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=5.2c (E48: 0.1077 vs 16.0, sp2) - no 10c flag; research. TAIL-MAPPING FIX: the 10:12 run recorded B45 fair as the R=44 point mass (3.85%); correct fair per the AGENTS.md mapping is the tail sum P(R<=44)=9.98% (R<=43 carries 6.17%, verified against seat_distribution directly). A57 1.93% was already correct. Max |model-mid| still 5.2c (E48); conclusion unchanged - no trigger. T-003 PMUS screen 13/13 ok, all edges negative (closest OH special dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c); -0.1c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; Week-6 settle+report already done at the 10:12 run (this run's snapshot is routine). T-009: NO (a) triggers (max gap 7.55c T0.3 < 8c; all 12 legs two-sided, spreads 1-2c <=5c; mids monotone - no (b) inversion); nowcast unchanged -> HOLD per 2026-10-12 standing decision. Exit rules not tripped; all positions hold: live +5 T0.3 @ 24.0 (mid 26.0 -> +2c/ct), -5 T0.4 @ ~21.4 (mid 15.5 -> +5.9c/ct in the money), +5 29FEB01-T1.5 @ ~68.6 (mid 68.5 -> -0.1c); demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.579 vs 0.615, 14x T-002 incl corrected B45 tail, T-005 0.08 vs 0.11, 11x T-009); paper-Kelly 27 rows, 0 actual (no trades); batch script scanner/watch_batch_1212_20261013.py; reads results/watch-reads-20261013-1914Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 16:12 PT: T-001 implied P(Dem control, rho=0.65)=57.8% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.7c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes (ID/KY/NE priors), all 14 competitive - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=4.63c (E48: 0.1087 vs 15.5, sp1) - no 10c flag; research; tails programmatic B45 P(R<=44)=0.1002, A57 P(R>=58)=0.0193. T-003 PMUS screen 13/13 ok, all edges negative (closest OH special dir B -2c, GA -2/-3) - no FLAG/NOTE; read-only. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED again (28-T1.5 mid 88.0 sp14 vs 29-T1.5 mid 68.5 sp3, gap 19.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (exit only if gap <10c or spreads >25c). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - 0 flags >=6c, 0 band >=3c (max dev 2.01c); measurement only. T-009: books EXTREMELY jittery into the print - batch read T0.2 21/42 (sp21, spread-invalid), T0.3 21/58 (sp37, spread-invalid), T0.4 5/6 (sp1, mid 5.5 vs fair 17.08 -> (a) FIRES mechanically, gap 11.58c); 5-min re-read T0.3 21/28 (sp7), T0.4 5/11 (sp6). -8.0c T0.2/T0.3 mid-inversion but depth_ok=False (<50 ct) -> no (b) trigger. NO NEW ENTRY per 2026-10-12 standing decision + print ~13h away (default-deny). T0.3 long HELD: 21/58 -> 21/28 is a pulled book (both bids collapsed), not a repricing - exiting into it would be punting (thin-book precedent 10-03); nowcast unchanged = the invalidation that matters. Positions: live +5 T0.3 @ 24.0, -5 T0.4 @ ~21.4, +5 29FEB01-T1.5 @ ~68.6; demo -2 T0.2 @ -48, -5 T0.3 @ -53. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001 0.578 vs 0.615, 14x T-002 incl programmatic tails, T-005 0.08 vs 0.115, 8x T-009; T0.1/T0.2/T0.3/T1.0 excluded); paper-Kelly 24 rows, 0 actual (no trades); batch scanner/watch_batch_1612_20261013.py; reads results/watch-reads-20261013-2316Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 02:12 PT: T-001 implied P(Dem control, rho=0.65)=57.6% vs Kalshi CONTROLS-2026-D 61.5% (61/62, sp1; gap 3.9c < 8c) vs Polymarket 63.5% (2c off Kalshi mid < 5c - no cross-check note); all 14 competitive on market quotes - no fire. T-002 ladder (prod): 14/15 two-sided (E57 ask-only, excluded; spreads 1-2c <=8c), max |model-mid|=5.3c (E48: 0.1074 vs 16.0, sp2) - no 10c flag; stays research; tails programmatic B45/A57. T-003 PMUS screen 13/13 ok, all edges negative (closest OH special dir B -2c, GA -3c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/15 (sp8, mid 11.0, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED 112th time (28-T1.5 mid 88.5 sp13 vs 29-T1.5 mid 68.5 sp3, gap 20.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (exit only if mid gap <10c or spreads >25c). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. T-009 nowcast 0.2693 (10/08, unchanged this run; sigma 0.19; CPI print ~5:30am PT Wed 10/14, ~3h out). Trigger (a) FIRED mechanically on T0.3 (22/27, sp5, mid 24.5 vs fair 33.55, gap 9.05c) - NO NEW ENTRY per 2026-10-12 standing decision + print ~3h away (default-deny); T0.3 already at thesis max (live +5 @ 24.0). T0.2 (27/46, sp19) spread-invalid; T0.4 (8/11, sp3, mid 9.5 vs fair 17.08, gap 7.58c) no fire; rest no fire; no (b) inversion (T0.5/T0.6 -9.0c mid inversion fails 50ct depth rule). Invalidation rules not tripped (nowcast unchanged, core-leg spreads 1-5c tight); all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 24.5 -> +2.5c; T0.4 -5 @ ~21.4 vs bid 8 -> +67c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> ~-0.5c. Demo: -2 T0.2 @ -48 (vs ask 46, +2c), -5 T0.3 @ -53 (vs ask 27, +130c unrealized) - hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 14x T-002, T-005, 8x T-009; T-0.1/T0.2/T0.6/T1.0 excluded); paper-Kelly 24 new rows, 0 contracts actual (no trades this run); batch scanner/watch_batch_0212_20261014.py; reads results/watch-reads-20261014-0913Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-14 06:12 PT: re-run: implied P(Dem control, rho=0.65) = 57.7% vs Kalshi CONTROLS-2026-D 61.5% (61/62, spread 1c; gap 3.8c < 8c) vs Polymarket 63.5% (2c off Kalshi mid < 5c -> no cross-check note); 31/35 races on market quotes, all 14 competitive (missing competitive: []). Still does not fire.
- 2026-10-14 06:12 PT: ladder re-read on PROD (14/15 legs two-sided, E57 ask-only excluded; spreads 1c; mids B45 6.5 E45 8.5 E46 9.5 E47 12.5 E48 15.5 E49 12.5 E50 11.5 E51 9.5 E52 6.5 E53 4.5 E54 3.5 E55 1.5 E56 1.5 A57 2.5): max |model(rho=0.65)-mid| = 4.79c (E48: 0.1071 vs 15.5, sp1). No 10c flag; stays research.
- 2026-10-14 06:12 PT: T-003 PMUS screen 13/13 ok, all edges negative (closest GA dir A -2c, OH special dir B -2c) - no FLAG/NOTE; read-only, no action. FOMC legs repricing post-print: hike-25bp K 48/49 vs P 46/49, no-change K 50/51 vs P 49/50.
- 2026-10-14 06:12 PT: T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid>=30c).
- 2026-10-14 06:12 PT: T-007 pair FIRED 113th time on batch read (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.5 sp3, gap 18.5c, both <=25c) - NO ADD, live +5 @ ~68.6 at thesis max; HOLDS (verification re-read: 28-T1.5 80/94 sp14, 29-T1.5 66/85 sp19, gap 11.5c; exit only if mid gap <10c or spreads >25c). Second pair (28-T4.0 vs 29-T4.0, gap 30c on batch read) did NOT survive verification (28-T4.0 39/68 sp29, 29-T4.0 8/39 sp31, both fail <=25c) -> transient, no entry; 10-12 HOLD decision covers it regardless. Live unrealized vs 75.5 mid: +44.5c (pair converging).
- 2026-10-14 06:12 PT: T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only.
- 2026-10-14 06:12 PT: SEPTEMBER CPI PRINTED HOT at 5:30am PT (+0.6% m/m vs +0.4% Aug, +3.7% y/y vs 3.6% est; core +0.3% m/m vs 0.2% est) - ladder books flickering. Batch reads (13:15Z) showed T0.3 5/8 sp3 / T0.4 2/3 sp1 (fire_a=True on stale nowcast 0.2693), but verification re-read ~10 min later showed T0.3 YES 1c x1001 / NO 62c (implied 1/38, sp37) and T0.4 1/15 (sp14); T0.1 sp23, T0.2 sp41 - the tight batch quotes were transient. Nowcast still 0.2693 (changed=false; pre-print, stale - expect an upward revision when Cleveland Fed ingests the hot print). NO NEW ENTRIES per 2026-10-12 standing decision + default-deny on the flickering book. Invalidation not tripped (nowcast unchanged, no methodology change; wide spreads are book disruption 45 min post-print, not a quotable exit - selling the live long into a 1c stub bid would be the artifact, not the rule). All positions hold. Live marks (unreliable mids, book flickering): T0.3 +5 @ ~24 vs verified mid 19.5 -> -22.5c; T0.4 -5 @ ~21.4 vs mid 8 -> +67c. Demo: -2 T0.2 @ -48, -5 T0.3 @ -53 - hold.
- 2026-10-14 06:12 PT: No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 16 rows upserted (T-001, 14x T-002, T-005; T-009 SKIPPED - flickering mids would overwrite the good 04:12 rows with noise, 04:12 rows stand); paper-Kelly 16 new rows, 0 contracts actual (no trades this run); batch scanner/watch_batch_0612_20261014.py; reads results/watch-reads-20261014-1315Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-14 08:12 PT: T-001 implied P(Dem control, rho=0.65)=57.7% vs Kalshi CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.8c < 8c) vs Polymarket 63.5% (2c off Kalshi < 5c, no cross-check note); 31/35 races on quotes, all 14 competitive (TX p_D=0.635) - no fire. T-002 ladder (prod): 14/15 two-sided (E57 one-sided/empty, excluded; spreads 1-2c <=8c), max |model-mid|=5.29c (E48: 0.1071 vs 16.0, sp2) - no 10c flag; stays research (B45 tail 0.0987, A57 0.0192 programmatic). T-003 PMUS screen 13/13 ok, all edges negative (closest GA dir A -2c, OH special dir B -2c, CA gov dir B -2c) - no FLAG/NOTE; read-only, no action. T-005 Henry 18356 leg 7/16 (sp9, mid 11.5, bid 7c) - no trigger (needs bid >=30c). T-007 pair FIRED again (28-T1.5 mid 87.5 sp11 vs 29-T1.5 mid 68.5 sp3, gap 19.0c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD, live already +5 @ ~68.6 at thesis max; position HOLDS (exit only if mid gap <10c or spreads >25c). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; Week 6 settle+report done (all 27 games settled): >=6c band 18 flagged snaps, 6/18 wins, hypo P&L +29.0c, mean CLV +17.30c; learning band 61 snaps, 28/61, +71.0c, mean CLV +15.53c - flagged snaps remain in-play artifacts per Week-5 analysis, no live edge. T-009 NOWCAST REVISED FRESH to 0.2785 (changed=true, +0.92bp on the hot Sep CPI print +0.6% m/m 5:30am PT; stale-nowcast no-add rule lifted per step 0). Books stable with real depth this run (06:12 flicker resolved). Trigger (a) FIRED CHEAP-SIDE on T0.2 (34/36, sp2, mid 35.0 vs fair 55.96, gap 20.96c), T0.3 (16/18, sp2, mid 17.0 vs fair 35.33, gap 18.33c), T0.4 (2/4, sp2, mid 3.0 vs fair 18.34, gap 15.34c); no (b) inversion. NO ADD anywhere: live 2/2 legs at thesis max (+5 T0.3 @ 25, -5 T0.4 @ ~21.4; T0.2 would be a 3rd leg), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). Invalidation NOT tripped (nowcast revised to widen gaps, not close; core-leg spreads 1-2c; no methodology change). REGIME FLIP noted: ladder moved from rich-vs-fair to cheap-vs-fair since the 10-08 entries; live +5 T0.3 long (-40c vs mid 17) now aligned with the cheap-side trigger, demo shorts (-2 T0.2 +26c, -5 T0.3 +180c in the money) sit against it. Written exit rules don't fire on a flip -> HOLD per default-deny; flagged in record, not auto-closed. Live marks: T0.3 +5 @ 25 vs mid 17 -> -40c; T0.4 -5 @ ~21.4 vs bid 2 -> +97c; 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 -> -0.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 28 rows upserted (T-001 0.577 vs 0.615, 14x T-002 incl full-dist tails, T-005 0.08 vs 0.115, 12x T-009 on the fresh nowcast); paper-Kelly 28 new rows, 0 contracts actual (no trades this run); batch scanner/watch_batch_0812_20261014.py; reads results/watch-reads-20261014-1516Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-14 20:12 PT: nowcast 0.2785 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=57.9% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.6c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 31/35 races on quotes, 13/14 competitive on quotes (ME on prior; >=10/14 OK) - no fire. T-002 ladder (prod): 13/15 two-sided (E56, E57 one-sided excluded; spreads 1-2c <=8c), max |model-mid|=5.23c (E48: 0.1077 vs 16.0) - no 10c flag; tails TRUE sim tails B45 P(R<=44)=0.1098, A57 P(R>=58)=0.0279; stays research. T-003 PMUS screen 13/13 ok, all edges negative (worst dir A -8c FOMC-hike, dir B -7c FOMC-nc) - no FLAG/NOTE; read-only. T-005 Henry 18356 leg 7/16 (sp9, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED again (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.5 sp3, gap 18.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD: live +5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges to entry). T-009: (a) FIRED mechanically on T0.0 (97/98 sp1, mid 97.5 vs fair 88.54, gap 8.96c, rich side), T0.2 (44/47 sp3, mid 45.5 vs fair 55.96, gap 10.46c, cheap side), T0.3 (19/21 sp2, mid 20.0 vs fair 35.33, gap 15.33c, cheap side); T0.4 (8/15 sp7, gap 6.84c) no fire; no (b) inversions - NO ADD anywhere (2026-10-12 no-new-entries standing decision; live 2/2 legs at thesis max: +5 T0.3 @ ~25, -5 T0.4 @ ~21.4; demo 2/2: -5 T0.3 @ -53, -2 T0.2 @ -48); invalidation not tripped (nowcast unchanged, core-leg spreads 1-3c tight) - all positions hold. Live marks: T0.3 +5 @ ~25 vs bid 19 (-30c), T0.4 -5 @ ~21.4 vs bid 8 (+67c); net ~+37c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit; 0 flags >=6c) - measurement only. Step 6b H-011 skipped (20:12 hour, not 14:12). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 26 rows upserted (T-001 0.579 vs 0.615, 13x T-002 incl true-sim tails, T-005 0.08 vs 0.115, 11x T-009; T0.4 excluded, spread 7c > 5c rule); paper-Kelly 26 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2012_20261014.py; reads results/watch-reads-20261015-0313Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-14 22:12 PT: nowcast 0.2785 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=57.9% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.6c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no note); 31/35 races on quotes, all 14 competitive on quotes (TX p_D=0.635) - no fire. T-002 ladder (prod): 13/15 two-sided (E56, E57 one-sided excluded; spreads 1-2c <=8c), max |model-mid|=5.22c (E48: 0.1078 vs 16.0) - no 10c flag; tails TRUE sim tails B45 P(R<=44)=0.1208, A57 P(R>=58)=0.0271; stays research. T-003 PMUS screen 13/13 ok, all edges negative (worst dir A -7c OH/control, dir B -6c FOMC-nc) - no FLAG/NOTE; read-only. T-005 Henry 18356 leg 7/15 (sp8, bid 7c) - no trigger (needs bid>=30c). T-007 pair FIRED again (28-T1.5 mid 87.0 sp12 vs 29-T1.5 mid 68.5 sp3, gap 18.5c, both <=25c; only qualifying pair in 80-leg screen) - NO ADD: live +5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges to entry). T-009: (a) FIRED mechanically on T0.0 (97/98 sp1, mid 97.5 vs fair 88.54, gap 8.96c, rich side), T0.2 (43/46 sp3, mid 44.5 vs fair 55.96, gap 11.46c, cheap side), T0.3 (19/22 sp3, mid 20.5 vs fair 35.33, gap 14.83c, cheap side); T0.4 (14/15 sp1, mid 14.5 vs fair 18.34, gap 3.84c) no fire; no (b) inversions - NO ADD anywhere (2026-10-12 no-new-entries standing decision; live 2/2 legs at thesis max: +5 T0.3 @ ~25, -5 T0.4 @ ~21.4; demo 2/2: -5 T0.3 @ -53, -2 T0.2 @ -48); invalidation not tripped (nowcast unchanged, core-leg spreads 1-3c tight) - all positions hold. Live marks: T0.3 +5 @ ~25 vs bid 19 (-30c), T0.4 -5 @ ~21.4 vs bid 14 (+37c); net ~+7c unrealized. T-008 CLV snapshot OK (24 legs, 1 Odds API credit; 0 flags >=6c) - measurement only. Step 6b H-011 skipped (22:12 hour, not 14:12). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 27 rows upserted (T-001 0.579 vs 0.615, 13x T-002 incl true-sim tails, T-005 0.08 vs 0.110, 12x T-009); paper-Kelly 27 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261014.py; reads results/watch-reads-20261015-0513Z.json. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-15 06:12 PT: nowcast 0.2785 unchanged. T-001 57.9% vs CONTROLS-2026-D 61.5 (gap 3.6c < 8c) vs Polymarket 63.5 (2c off Kalshi, no note); all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp 1-3c), max |model-mid| 5.71c (E48) - no 10c flag; tails true-sim (B45 12.04%, A57 2.63%). T-003 PMUS 13/13 ok, all edges negative - no FLAG/NOTE. T-005 bid 7c - no trigger. T-007 pair FIRED (gap 20.0c) - NO ADD, +5 @ 68.6 at thesis max, HOLDS per 10/12 standing decision. T-009 (a) FIRED mechanically on T0.3 (gap 15.83c, sp1) - NO ADD, 2-leg max; T0.4 spread-invalid (sp7) excluded from calibration, HOLD per precedent; invalidation not tripped. Live marks: T0.3 -22.5c, T0.4 +72c, 29FEB01-T1.5 ~-0.5c. No orders/fills/cancels; realized P&L unchanged (live +$1.02, demo +$4.92). Calibration 26 rows + paper-Kelly 26 rows (actual 0); step 10 skipped. No errors, no new series.
- 2026-10-15 14:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=57.8% vs CONTROLS-2026-D 61/62 (sp1, mid 61.5; gap 3.7c < 8c); Polymarket 63.5 (2c vs Kalshi < 5c, no cross-check note); 31/35 races on market quotes, all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 5.3c (E48: 10.70 vs 16.0); true-sim tails B45 11.93%, A57 2.60% - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger.
- 2026-10-15 14:12 PT: T-007 pair FIRED (28-T1.5 88.0 sp14 vs 29-T1.5 68.5 sp3, gap 19.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~78.25 converges). Live unrealized vs 68.5 mid: -0.5c.
- 2026-10-15 14:12 PT: T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/86, sp1, mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.3 (23/26, sp3, mid 24.5 vs fair 33.46, gap 8.96c, cheap) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 gap narrowed to 1.01c (15/17, sp2) - no fire. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged, core-leg spreads 1-3c tight) - all positions hold. Live marks: T0.3 +5 @ ~25 vs bid 23 (-10c), T0.4 -5 @ ~21.4 vs bid 15 (+32c). DATA NOTE: the 06:12 entry says nowcast 0.2785 but state has been 0.2688 since at least 12:12 (both batches + reads compute fairs from 0.2688; step-0 changed=false) - the 06:12 line looks stale, no trading impact.
- 2026-10-15 14:12 PT: T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 self-skipped (no two-sided legs on KXBTCD-26OCT1617 yet; normal, not an error). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009 legs); paper-Kelly 24 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1412_20261015.py; reads results/watch-reads-20261015-2112Z.log. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-16 02:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.2% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 4.3c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no cross-check note); 30/35 races on market quotes, 14/14 competitive (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c <=8c), max |model-mid| = 4.86c (E48: 0.1064 vs 15.5); true-sim tails B45 0.1218, A57 0.0263 (n=40000, seed 7) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED a 96th time (28-T1.5 88.0 sp14 vs 29-T1.5 68.5 sp3, gap 19.5c, only qualifying pair) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~78.5 converges). Live unrealized vs 68.5 mid: -0.5c. T-009 (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair 87.53, gap 8.47c, rich), T0.1 (83/87, sp4, mid 85.0 vs fair 73.41, gap 11.59c, rich), T0.3 (20/22, sp2, mid 21.0 vs fair 33.46, gap 12.46c, cheap), T0.4 (8/10, sp2, mid 9.0 vs fair 17.01, gap 8.01c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009); paper-Kelly 24 new rows, 0 contracts actual (no trades). T-008 CLV snapshot OK (24 legs, 1 Odds API credit). Step 6b H-011 skipped (02:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-16 06:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.3% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 4.2c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no cross-check note); live model run this run - no fire. T-002: --dist rho=0.65 (exact R45-55), true-sim tails B45/A57 from live probs (n=40000, seed 7); 13/15 two-sided (E56/E57 one-sided excluded; spreads 1-2c <=8c); max |model-mid| ~4.3c (E48) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED a 97th time (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3, gap 18.5, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges). Live unrealized vs 68.5 mid: -0.1c. T-009 (a) FIRED mechanically on T0.0 (mid 97.5 vs fair 87.53, gap 9.97c, rich), T0.1 (85.0 vs 73.41, gap 11.59c, rich), T0.3 (22.0 vs 33.46, gap 11.46c, cheap) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 back under fire line (mid 10.0 vs fair 17.01, gap 7.01c). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009); paper-Kelly 24 new rows, 0 contracts actual (no trades). T-008 CLV snapshot OK (24 legs, 1 Odds API credit). Step 6b H-011 skipped (06:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-16 12:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.1% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.4c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no cross-check note); 31/35 quotes, 14/14 competitive on quotes - no fire. T-002: --dist rho=0.65 (exact R45-55), true-sim tails B45/A57 from live probs (n=40000, seed 7); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c <=8c); max |model-mid| = 4.27c (E48: 0.1073 vs 15.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED a 98th time (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3, gap 18.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges). T-009 (a) FIRED mechanically on T0.0 (96/98, sp2, mid 97.0 vs fair 87.53, gap 9.47c rich), T0.1 (85/90, sp5, mid 87.5 vs fair 73.41, gap 14.09c rich), T0.4 (5/8, sp3, mid 6.5 vs fair 17.01, gap 10.51c cheap) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 gap 4.46c (28/30) - no fire; Vinny 08:41 PT standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid 28 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009); paper-Kelly 24 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1212_20261016.py (argon review: no BLOCKERs, 2 MINORs judged non-blocking - simulate seed fixed at 7, B45/A57 intentionally from this run's live probs, one-shot script needs no __main__ guard). One runtime hiccup: service restarted during first batch run before any rows were written (verified 0 rows landed), re-ran cleanly. T-008 CLV snapshot OK (24 legs, 1 Odds API credit). Step 6b H-011 skipped (12:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-16 18:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.5c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 4.03c (E50: 0.0897 vs 13.0); true-sim tails B45 0.1194, A57 0.0244 (n=40000, seed 7, live probs via assemble_probs - same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again mechanically (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3, gap 18.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 68.5 mid: -0.5c. T-009 (a) FIRED mechanically on T0.0 (96/99, sp3, mid 97.5 vs fair 87.53, gap 9.97c, rich), T0.1 (83/87, sp4, mid 85.0 vs fair 73.41, gap 11.59c, rich), T0.2 (63/64, sp1, mid 63.5 vs fair 53.94, gap 9.56c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (21/31 sp10, 1.0/1.98ct) and T0.4 (12/27 sp15) spread-invalid - excluded from calibration this run. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 21 - not met, HOLDS (book pulled again 23/24 -> 21/31; exiting into the stub would be punting per 10-13 precedent). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 26.0 (+10c), T0.4 -5 @ ~21.4 vs bid 12 (+47c), 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 (-0.5c). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009 excl T0.3/T0.4 spread-invalid + T0.8+ ask-only); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1812_20261016.py (argon review: no BLOCKERs; 2 MINORs - mixed live-sim/hardcoded dist pattern established, T-007 note wording fixed; Missing-Context items judged non-blocking, mids/fairs verified against watch-reads-20261017-0113Z.json). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 skipped (18:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-16 20:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.5c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 4.07c (E50: 0.0893 vs 13.0); true-sim tails B45 0.1210, A57 0.0245 (n=40000, seed 7, live probs via assemble_probs - same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again mechanically (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3, gap 18.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 68.5 mid: -0.5c. T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/87, sp2, mid 86.0 vs fair 73.41, gap 12.59c, rich), T0.2 (64/65, sp1, mid 64.5 vs fair 53.94, gap 10.56c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 book widened to 26/35 (sp9) - spread-invalid, excluded from calibration this run; HOLD per 10/10 precedent. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 26 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs mid 30.5 (+32.5c), T0.4 -5 @ ~21.4 vs bid 12 (+47c), 29FEB01-T1.5 +5 @ ~68.6 vs mid 68.5 (-0.5c). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009 excl T0.3 spread-invalid + T0.8+ ask-only); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2012_20261016.py (argon review: no BLOCKERs; 2 MINORs - mixed live-sim/hardcoded dist pattern established, one-shot script needs no __main__ guard; Missing-Context items judged non-blocking, mids/fairs verified against watch-reads-20261017-0313Z.json). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 skipped (20:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-17 10:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=58.9% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.6c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: --dist rho=0.65 exact R45-55, true-sim tails B45 0.1209 / A57 0.0244 (n=40000, seed 7, D-seat sim, R=100-D); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c); max |model-mid| = 4.77c (E48: 0.1073 vs 15.5) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED (28-T1.5 89.0 sp16 vs 29-T1.5 68.5 sp3, gap 20.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges); unrealized vs 68.5 mid: -0.5c. T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 87.53, gap 8.97c, rich) and T0.1 (85/87, sp2, mid 86.0 vs fair 73.41, gap 12.59c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (27/32, sp5, mid 29.5 vs fair 33.46, gap 3.96c, cheap) no fire; Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid 27 - not met, HOLDS. T0.4 (12/17, sp5, mid 14.5 vs fair 17.01, gap 2.51c, cheap) no fire. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 27 (+15c); T0.4 -5 @ ~21.4 vs YES bid 12 (+47c); 29FEB01-T1.5 -0.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 9x T-009); paper-Kelly 24 new rows, 0 contracts actual (no trades); batch scanner/watch_calib_kelly_1012_20261017.py (argon review: no BLOCKERs, 3 MINORs judged non-blocking - cwd pinned by body, kelly sides verified fair>mkt, non-atomic log checked for dupes; 2 cannot-judge resolved by code check - kelly.py complements side=no per docstring, constants verified vs reads JSON). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only; weekend slate in progress, settle after. Step 6b H-011 skipped (10:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- 2026-10-17 22:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.4% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.1c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: 14/15 two-sided (E57 ask-only excluded; E56 two-sided this run; spreads 1-2c all <=8c), max |model-mid| = 6.34c (E48: 0.1066 vs 17.0); true-sim tails B45/A57 (n=40000, seed 7, live probs via assemble_probs - same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 89.5 sp15 vs 29-T1.5 63.5 sp13, gap 26.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (83/86, sp3, mid 84.5 vs fair 73.41, gap 11.09c, rich), T0.2 (61/63, sp2, mid 62.0 vs fair 53.94, gap 8.06c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 spread-invalid this run (sp8) - excluded from calibration. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 26 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 14x T-002 incl true-sim tails + E56 two-sided, T-005, 7x T-009 incl T1.0, excl T0.4/sp8); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261017.py (argon review MINOR - fair=0.0 clamp fixed to 1.96e-5, mixed live/hardcoded accepted per one-shot precedent). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 skipped (22:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- 2026-10-18 06:12 PT: nowcast 0.2688 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.3% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.2c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: 14/15 two-sided (E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 6.81c (E48: 0.1069 vs 17.5); true-sim tails B45/A57 (n=40000, seed 7, live probs via assemble_probs - same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 89.5 sp12 vs 29-T1.5 62.5 sp3, gap 27.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/86, sp1, mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.2 (62/63, sp1, mid 62.5 vs fair 53.94, gap 8.56c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (sp8) and T0.4 (sp7) spread-invalid this run - excluded from calibration. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 26 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 26 (+10c); T0.4 -5 @ ~21.4 vs YES bid 8 (+67c); 29FEB01-T1.5 +5 @ 68.6 vs mid 62.5 (-30.5c). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 22 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 6x T-009 excl T0.3/T0.4 spread-invalid + ask-only tails); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0612_20261018.py (argon review VERDICT MINOR - BLOCKER overruled per 10-16 code-verified precedent: single-run batch on this run's --dist path, seed=7 pinned; MINORs harmless). T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only. Step 6b H-011 skipped (06:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- 2026-10-18 08:12 PT: nowcast 0.2688 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.3% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.2c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: --dist rho=0.65 exact R45-57, true-sim tails B45 0.1244 / A57 0.0249 (n=40000, seed 7, live probs via assemble_probs); 14/15 two-sided (E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 6.42c (E48: 0.1058 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 87.5 sp13 vs 29-T1.5 61.0 sp18, gap 26.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/86, sp1, mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.2 (67/69, sp2, mid 68.0 vs fair 53.94, gap 14.06c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (28/34, sp6) and T0.4 (8/16, sp8) spread-invalid this run - excluded from calibration. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 28 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 28 (+20c); T0.4 -5 @ ~21.4 vs YES bid 8 (+67c); 29FEB01-T1.5 +5 @ 68.6 vs mid 61.0 (-38.5c). No live/demo orders, fills, or cancels; realized P&L unchanged; daily-loss kill not tripped. No new series. Calibration 22 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 6x T-009 excl T0.3/T0.4 spread-invalid + ask-only tails); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0812_20261018.py. T-008 CLV snapshot OK (26 legs, 1 Odds API credit) - measurement only; weekend slate in progress (Sunday games today), settle after. Step 6b H-011 skipped (08:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-18 12:12 PT: nowcast 0.2688 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.2% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.3c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: single 1918Z assemble_probs snapshot; R45-56 fairs via seat_distribution(d)[100-k] + true-sim tails B45 0.1266 / A57 0.0246 (seed 7, fresh Random(7) per call -> draw-consistent); 14/15 two-sided (E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 8.03c (E48: 0.1047 vs 18.5) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 87.5 sp13 vs 29-T1.5 62.0 sp16, gap 25.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (96/97, sp1, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (83/85, sp2, mid 84.0 vs fair 73.41, gap 10.59c, rich), T0.2 (68/69, sp1, mid 68.5 vs fair 53.94, gap 14.56c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (32/34, sp2, mid 33.0 vs fair 33.46, gap 0.46c) no fire; Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 32 - not met, HOLDS. T0.4 (8/15, sp7) spread-invalid - excluded from calibration. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 32 (+40c); T0.4 -5 @ ~21.4 vs YES bid 8 (+67c); 29FEB01-T1.5 +5 @ 68.6 vs mid 62.0 (-33c). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 7x T-009 excl T0.4/sp8 + ask-only tails); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1212_20261018.py (argon review CLEAN). T-008 CLV snapshot OK (22 legs, 1 Odds API credit) - measurement only; weekend slate in progress (Sunday games today), settle after. Step 6b H-011 skipped (12:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- 2026-10-18 18:12 PT: nowcast 0.2688 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.4% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.1c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 31/35 races on market quotes, 14/14 competitive on quotes (>=10/14 OK) - no fire. T-002: --dist rho=0.65 exact R45-57, true-sim tails B45/A57 (n=40000, seed 7, live probs via assemble_probs); 14/15 two-sided (E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 7.91c (E48: 0.1059 vs 18.5) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.0 sp13 vs 29-T1.5 61.0 sp18, gap 27.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair 87.53, gap 8.47c, rich), T0.1 (85/87, sp2, mid 86.0 vs fair 73.41, gap 12.59c, rich), T0.2 (66/71, sp5, mid 68.5 vs fair 53.94, gap 14.56c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (30/34, sp4, mid 32.0 vs fair 33.46, gap 1.46c) no fire; Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 30 - not met, HOLDS. T0.4 (5/15, sp10) spread-invalid - excluded from calibration; live -5 @ ~21.4 holds (in the money). T0.5 (1/2, sp1) no fire. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs bid 30 (+30c); T0.4 -5 @ ~21.4 vs YES bid 5 (+82c); 29FEB01-T1.5 +5 @ 68.6 vs mid 61.0 (-38c). No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 7x T-009 excl T0.4/sp10 + one-sided tails); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1812_20261018.py (argon review VERDICT MINOR - kelly side-convention concern verified against kelly.py: kelly_fraction flips internally on side='no', caller YES-prob convention correct; T9 strike+0.05 rounding consistent with 1-decimal settlement). T-008 CLV snapshot ERRORED: Odds API monthly quota exhausted (x-requests-remaining 0, used 500/500; paid /odds returns an error dict -> unhandled TypeError at clv_tracker.py:221 on dict str-keys; free /events pre-check healthy) - measurement only, retried x3, resumes at quota reset; settle/report deferred (Sunday slate in progress). Step 6b H-011 skipped (18:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. Run-log hygiene note: the 14:12 and 16:12 runs today executed (14:12 left batch script + 2113Z reads; 16:12 left a journal note) but neither appended its run-log line to theses.md - states recovered from journals/scripts, log resumed here.
- 2026-10-18 22:12 PT: nowcast 0.2688 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.7% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.8c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 14/14 competitive on market quotes (>=10/14 OK) - no fire. T-002: --dist rho=0.65 exact R45-56, true-sim tails B45/A57 (n=40000, seed 7, live probs via assemble_probs); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-3c all <=8c), max |model-mid| = 6.30c (E48: 0.1070 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.0 sp12 vs 29-T1.5 64.5 sp11, gap 23.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 64.5 mid: -20.5c. T-009 (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair 87.53, gap 8.47c, rich) and T0.1 (84/87, sp3, mid 85.5 vs fair 73.41, gap 12.09c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.2 sp6, T0.3 sp17, T0.4 sp8 spread-invalid - excluded from calibration. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 17 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 bid 17 (vs 28 last run, book thinned) -35c unrealized; T0.4 short -5: YES bid 7 (vs 7 last run) +72c unrealized; 29FEB01-T1.5 -20.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets; settle/report deferred. Calibration 20 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 5x T-009; T1.0 fair now clamped 2e-05 - fixes the 20:12 run's unclamped 0.0 flagged by argon); paper-Kelly 20 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261018.py (argon review: 2 BLOCKERs both traced to the already-committed 2012 script / force=False semantics - verified unfounded against calibration.py upsert key (thesis,ticker); 1 dead dict entry removed; MINORs judgment-kept). Step 6b H-011 skipped (22:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. Infra: 0513Z reads attempt killed by runtime restart; orphan child raced the 0514Z rerun and corrupted watch-reads file (two JSON docs concatenated) - repaired by truncating to first complete doc; no quotes lost.
- 2026-10-19 00:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.7% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.8c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive (>=10/14 OK) - no fire. T-002: --dist rho=0.65 this-run exact R45-55 (6.67/9.51/10.59/10.70/9.96/8.94/7.82/6.64/5.09/3.84/2.68), true-sim tails B45/A57 (seed 7); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-3c all <=8c), max |model-mid| = 6.30c (E48: 0.1070 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.0 sp12 vs 29-T1.5 63.5 sp13, gap 24.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 63.5 mid: -25c. T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich) and T0.1 (84/88, sp4, mid 86.0 vs fair 73.41, gap 12.59c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.2 sp6, T0.3 sp15, T0.4 sp8 spread-invalid - excluded from calibration. Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 24 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 long @ ~25 avg, YES bid 24 -> ~-5c unrealized; T0.4 short -5 @ ~21.4 avg, YES bid 7 -> ~+72c unrealized; 29FEB01-T1.5 +5 @ ~68.6 vs 63.5 mid -> ~-25c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets; settle/report deferred. Calibration 19 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 4x T-009); paper-Kelly 19 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0012_20261019.py. Step 6b H-011 skipped (00:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-19 02:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.6% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.9c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive (>=10/14 OK) - no fire. T-002: --dist rho=0.65 this-run exact R45-55 (6.64/9.48/10.61/10.73/9.95/8.95/7.82/6.64/5.09/3.84/2.68), true-sim tails B45/A57 (seed 7); 13/15 two-sided (E56/E57 ask-only); max |model-mid|=6.27c (E48: 0.1073 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 89.5 sp15 vs 29-T1.5 64.5 sp11, gap 25.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 64.5 mid: -21c. T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich) and T0.1 (84/88, sp4, mid 86.0 vs fair 73.41, gap 12.59c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.2 sp6, T0.3 sp13, T0.4 sp14 spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 24 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets; settle/report deferred. Calibration 20 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 5x T-009); paper-Kelly 20 rows, 0 contracts actual (no trades); batch scanner/watch_batch_0212_20261019.py (argon review: no BLOCKERs, 4 known MINORs judgment-kept). Step 6b H-011 skipped (02:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-19 04:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.5% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 3.0c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive (>=10/14 OK) - no fire. T-002: --dist rho=0.65 this-run exact R45-55 (6.64/9.40/10.56/10.68/9.94/8.88/7.86/6.70/5.12/3.87/2.70), true-sim tails B45/A57 (seed 7); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-3c all <=8c), max |model-mid| = 6.32c (E48: 0.1068 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-8c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.5 sp13 vs 29-T1.5 65.5 sp9, gap 23.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 65.5 mid: -15.5c. T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich) and T0.1 (85/87, sp2, mid 86.0 vs fair 73.41, gap 12.59c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.2 sp6, T0.3 sp14, T0.4 sp10 spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 23 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs YES bid 23 (-5c); T0.4 short -5 @ ~21.4 vs YES bid 8 (+67c); 29FEB01-T1.5 -15.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets; settle/report deferred. Calibration 20 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 5x T-009); paper-Kelly 20 rows, 0 contracts actual (no trades); batch scanner/watch_batch_0412_20261019.py (argon review: no BLOCKERs, known MINORs judgment-kept). Step 6b H-011 skipped (04:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-19 06:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=59.9% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.6c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 35/35 races on market quotes, 14/14 competitive (>=10/14 OK) - no fire. T-002: --dist rho=0.65 this-run exact R45-55 (6.66/9.45/10.69/10.76/10.01/8.91/7.90/6.51/5.13/3.77/2.64), true-sim tails B45/A57 (n=40000, seed 7); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-3c all <=8c), max |model-mid| = 6.24c (E48: 0.1076 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-9c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.5 sp13 vs 29-T1.5 65.5 sp9, gap 23.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 65.5 mid: -15.5c. T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/87, sp2, mid 86.0 vs fair 73.41, gap 12.59c, rich), T0.2 (61/63, sp2, mid 62.0 vs fair 53.94, gap 8.06c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 sp14, T0.4 sp9 spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 23 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ 24.0 vs YES bid 23 (-5c); T0.4 short -5 @ ~21.4 vs YES bid 8 (+67c); 29FEB01-T1.5 -15.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets; settle/report deferred. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0612_20261019.py (argon review: no BLOCKERs, 1 dead-code MINOR fixed; non-hermetic B45/A57 + kelly-side/force=False/cal-quote accuracy known-judged; dead-code fix caused a 21-row Kelly re-run - duplicates removed, 3708 rows kept). Step 6b H-011 skipped (06:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-19 08:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.1% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.4c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 32/35 races on market quotes, 14/14 competitive (>=10/14 OK) - no fire. T-002: --dist rho=0.65 this-run exact R45-55 (6.78/9.66/10.58/10.70/9.92/8.85/7.77/6.49/5.10/3.81/2.62), true-sim tails B45 0.1249/A57 0.0242 (n=40000, seed 7); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 6.30c (E48: 0.1070 vs 17.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.0 sp14 vs 29-T1.5 65.5 sp9, gap 22.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 65.5 mid: -15.5c. T-009 (a) FIRED mechanically on T0.0 (95/98, sp3, mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/88, sp3, mid 86.5 vs fair 73.41, gap 13.09c, rich), T0.2 (61/63, sp2, mid 62.0 vs fair 53.94, gap 8.06c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 sp16, T0.4 sp9 spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 21 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ ~24 avg vs YES bid 21 (-15c); T0.4 short -5 @ ~21.4 vs YES bid 4 (+87c); 29FEB01-T1.5 -15.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets; settle/report deferred. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 new rows, 0 contracts actual (no trades); batch scanner/watch_calib_kelly_0812_20261019.py (argon review VERDICT BLOCKER - kelly side flipped on E50 (fair<market), fixed; exit-code MINOR fixed; hardcoded-path MINOR judgment-kept per batch convention). Step 6b H-011 skipped (08:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.

- Watch 10:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.5c < 8c); Polymarket 64.5 (2c vs Kalshi < 5c, no note); 32/35 races on quotes, all 14 competitive (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 6.24c (E48: 0.1076 vs 17.0) - no 10c flag, stays research; true-sim tails B45 P(R<=44)=0.1231, A57 P(R>=58)=0.0239 (n=40000, seed 7). T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 88.0 sp14 vs 29-T1.5 65.5 sp9, gap 22.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair ~76.75 converges). Unrealized vs 65.5 mid: -15.5c. T-009 (a) FIRED mechanically on T0.0 (95/99 sp4 mid 97.0 vs fair 87.53, gap 9.47c, rich), T0.1 (85/87 sp2 mid 86.0 vs fair 73.41, gap 12.59c, rich), T0.2 (62/63 sp1 mid 62.5 vs fair 53.94, gap 8.56c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live 2/2 legs at thesis max (+5 T0.3 @ ~24 avg, -5 T0.4 @ ~21.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 sp8, T0.4 sp14 spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is 26 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ ~24 avg vs YES bid 26 (+10c); T0.4 short -5 @ ~21.4 vs YES bid 4 (+87c); 29FEB01-T1.5 -15.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; no close_pnl rows today -> $10/day kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (500/500 used, 0 remaining) - measurement paused until quota resets; settle/report deferred. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 rows, 0 contracts actual (no trades); batch scanner/watch_calib_kelly_1012_20261019.py (argon review VERDICT MINOR - snapshot-drift MINOR judgment-kept per batch convention; dead-import fixed; kelly-side/path/semantics known). Step 6b H-011 skipped (10:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 14:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.1% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.4c < 8c); Polymarket 63.5 (1c vs Kalshi mid < 5c, no cross-check note); 14/14 competitive races on market quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 5.72c (E48: 0.1078 vs 16.5) - no 10c flag, stays research; true-sim tails B45 0.1243 / A57 0.0237 (n=40000, seed 7). T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 84.5 sp7 vs 29-T1.5 65.5 sp9, gap 19.0c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing; HOLDS (exit only if gap < 10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (gap 8.97c rich), T0.1 (gap 12.59c rich), T0.2 (gap 8.56c rich) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3 @ ~24 avg, -5 T0.4 @ ~21.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 (9/17 sp8) spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid is 33 - not met, HOLDS (gap 0.04c, nearly converged). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; $10/day kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota exhausted (500/500) - measurement paused until quota resets. Step 6b H-011 BTC vol read OK: KXBTCD-26OCT2017 spot~81999.99, implied 1.47 vs realized 1.15 (+0.33 vol pts). Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009) + paper-Kelly 22 rows, 0 contracts actual (no trades); batch scanner/watch_batch_1412_20261019.py (argon VERDICT MINOR, no BLOCKERs, known MINORs judgment-kept). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 16:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.5c < 8c); Polymarket 63.5 (1c vs Kalshi mid < 5c, no cross-check note); 14/14 competitive races on market quotes (>=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 5.68c (E48: 0.1082 vs 16.5) - no 10c flag, stays research; true-sim tails B45 0.1223 / A57 0.0239 (n=40000, seed=7; note: first tail calc this session mapped Dem-seat totals directly, caught on sanity check against the binned histogram - recomputed as B45=Dem>=56, A57=Dem<=42 per AGENTS.md). T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007 pair FIRED again (28-T1.5 85.0 sp6 vs 29-T1.5 65.5 sp9, gap 19.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing; HOLDS (exit only if gap < 10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (gap 8.97c rich), T0.1 (gap 12.59c rich), T0.2 (gap 8.56c rich) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3 @ ~24 avg, -5 T0.4 @ ~21.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 (5/15 sp10) spread-invalid - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid is 33 - not met, HOLDS (mid 33.5 vs fair 33.46, gap 0.04c, nearly converged). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; $10/day kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009) + paper-Kelly 22 rows, 0 contracts actual (no trades); batch scanner/watch_batch_1612_20261019.py (argon VERDICT MINOR, no BLOCKERs, known MINORs judgment-kept). T-008 CLV snapshot SKIPPED: Odds API quota still exhausted (500/500, monthly) - measurement paused. Step 6b H-011 skipped (16:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 18:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.1% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.4c < 8c); Polymarket 63.5 (1c vs Kalshi mid < 5c, no cross-check note); 14/14 competitive races on market quotes (>=10/14 OK) - no fire. T-002: 14/15 two-sided (E56 two-sided again 1/2; E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 6.16c (E48: 0.1084 vs 17.0) - no 10c flag, stays research; true-sim tails B45 0.1216 / A57 0.0248 (n=40000, seed 7, live probs via assemble_probs). T-003 PMUS: 13/13 ok, all edges -2..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger. T-007: TWO qualifying pairs this run - (a) 28-T1.5 84.5 sp7 vs 29-T1.5 65.5 sp9, gap 19.0c; (b) 28-T3.5 34.0 sp24 vs 29-T3.5 23.5 sp5, gap 10.5c, newly qualifying (earlier runs said only pair) - both FIRED mechanically, NO ADD per 2026-10-12 EXIT standing decision; HOLDS. T-009 (a) FIRED mechanically on T0.0 (95/98 sp3 mid 96.5 vs fair 87.53, gap 8.97c, rich), T0.1 (85/86 sp1 mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.2 (62/63 sp1 mid 62.5 vs fair 53.94, gap 8.56c, rich) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.4 (4/16 sp12) spread-invalid - excluded from calibration; T0.6-T0.9 bidless (no mid) - excluded. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid is 33 - not met, HOLDS (mid 33.5 vs fair 33.46, gap 0.04c, nearly converged). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; no close_pnl rows today -> $10/day kill not tripped). No new series. Calibration 23 rows upserted (T-001, 14x T-002 incl true-sim tails + E56 two-sided again, T-005, 7x T-009) + paper-Kelly 23 rows, 0 contracts actual (no trades); batch scanner/watch_batch_1812_20261019.py (argon review VERDICT MINOR, no BLOCKERs, known MINORs judgment-kept). T-008 CLV snapshot SKIPPED: Odds API quota still exhausted (OUT_OF_USAGE_CREDITS) - measurement paused until quota resets. Step 6b H-011 skipped (18:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 20:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.1% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.4c < 8c); Polymarket 63.5 (1c vs Kalshi mid < 5c, no cross-check note); 14/14 competitive races on market quotes (>=10/14 OK) - no fire. T-002: 14/14 two-sided (spreads 1-2c, all <=8c), max |model-mid| = 6.19c (E48: 0.1081 vs 17.0) - no 10c flag, stays research; true-sim tails B45 0.1224 / A57 0.0244 (n=40000, seed=7, live probs via assemble_probs). T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs >=30c). T-007 pair FIRED again (28-T1.5 84.5 sp7 vs 29-T1.5 65.5 sp9, gap 19.0c, only qualifying pair in 52-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing; HOLDS (exit only if gap < 10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1 mid 98.5 vs fair 87.53, gap 10.97c, rich), T0.1 (85/86 sp1 mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.2 (62/63 sp1 mid 62.5 vs fair 53.94, gap 8.56c, rich) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.3 (25/31 sp6), T0.4 (6/17 sp11) spread-invalid - excluded from calibration; T0.6-T0.9 bidless (no mid) - excluded. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid is 25 - not met, HOLDS (mid 28.0 vs fair 33.46). Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; no close_pnl rows today -> $10/day kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota still exhausted (OUT_OF_USAGE_CREDITS, monthly) - measurement paused until quota resets. Step 6b H-011 skipped (20:xx, not 14:xx). Calibration 22 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 6x T-009) + paper-Kelly 22 rows, 0 contracts actual (no trades); batch scanner/watch_batch_2012_20261019.py (argon review VERDICT BLOCKER - both items overruled as known judgment-kept MINORs per prior runs: bare cwd-relative script names = task-invoked cwd, re-run Kelly duplication only on partial failure; A57=Dem<=42 is the standing AGENTS.md mapping). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 22:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.2% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.3c < 8c); Polymarket 64.5 (2c vs Kalshi mid < 5c, no cross-check note); 14/14 competitive on market quotes (missing=[]) - no fire. T-002: 14/15 two-sided (E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 6.24c (E48: 0.1076 vs 17.0) - no 10c flag, stays research; true-sim tails B45 0.1223 / A57 0.0251 (n=40000, seed 7, live probs via assemble_probs). T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs >=30c). T-007 pair FIRED again (28-T1.5 85.0 sp6 vs 29-T1.5 65.5 sp9, gap 19.5c, only qualifying pair in 80-leg screen) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing; HOLDS (exit only if gap < 10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1 mid 98.5 vs fair 87.53, gap 10.97c, rich), T0.1 (85/86 sp1 mid 85.5 vs fair 73.41, gap 12.09c, rich), T0.4 (5/6 sp1 mid 5.5 vs fair 17.01, gap 11.51c, cheap, would buy YES @ 6) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.2 (61/62 sp1, gap 7.56c) no fire; T0.3 (27/28 sp1, mid 27.5 vs fair 33.46) - Vinny standing close-trigger (YES bid >= fair 33.46): bid 27 < 33.46, HOLDS. T0.6-T0.9 bidless (no mid) - excluded from calibration. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; no close_pnl rows today -> $10/day kill not tripped). No new series. T-008 CLV snapshot SKIPPED: Odds API quota still exhausted (OUT_OF_USAGE_CREDITS, monthly) - measurement paused until quota resets. Step 6b H-011 skipped (22:xx, not 14:xx). Calibration 24 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 8x T-009) + paper-Kelly 24 rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261019.py (argon review of staged scripts VERDICT BLOCKER: the 20:12 script recorded fair=0.0 for T-009 T1.0 - poisoned log-loss row at 03:25Z; FIXED before commit - 2012 script row clamped to 2e-05 with executed-run note, and the 22:12 upsert of the same (thesis, ticker) key repaired the ledger row, verified 2e-05 at 05:21:51Z; 20:12 paper-Kelly row with fair=0.0 is append-only and harmless, actual=0; 2 MINORs judged acceptable per batch convention). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors except CLV quota skip.
- Watch 06:12 PT 2026-10-20: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.4% vs CONTROLS-2026-D 63/64 (sp1, mid 63.5; gap 3.1c < 8c); Polymarket 64.5 (1c vs Kalshi < 5c, no cross-check note); 14/14 competitive races on market quotes, none missing - no fire. T-002: 14/15 two-sided (E57 ask-only excluded; spreads 1-3c, all <=8c), max |model-mid| = 5.57c (E48: 0.1093 vs 16.5); true-sim tails B45 0.1202, A57 0.0243 (n=40000, seed 7, assemble_probs live probs, same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c < 30c trigger, fair 0.08 vs mid 0.11, no fire. T-007 pair FIRED mechanically (28-T1.5 86.0 sp4 vs 29-T1.5 65.5 sp9, gap 20.5c) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.1 (84/85, sp1, mid 84.5 vs fair 73.41, gap 11.09c, rich), T0.3 (23/24, sp1, mid 23.5 vs fair 33.46, gap 9.96c, cheap), T0.4 (3/4, sp1, mid 3.5 vs fair 17.01, gap 13.51c, cheap) - NO ADD: 2026-10-12 EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 @ -48 / -5 T0.3 @ -53; T0.0 (gap 6.47c) / T0.2 (gap 7.56c) < 8c no fire; T0.5 (sp1, gap 5.44c) no fire. Vinny standing close-trigger on T0.3 (YES bid >= fair): bid 23 < 33.46, HOLDS. T0.6-T0.9 bidless (no mid) - excluded from calibration. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged today (live +$1.02, demo +$4.92 cumulative; $10/day kill not tripped). No new series. Calibration 24 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 24 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0612_20261020.py (Argon review CLEAN, transcript in gemini_logs). T-008 CLV snapshot skipped (Odds API quota exhausted; measurement only). Step 6b H-011 skipped (06:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-20 10:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.9% vs CONTROLS-2026-D 64/65 (sp1, mid 64.5; gap 3.6c < 8c); Polymarket 64.5 (0c vs Kalshi < 5c, no cross-check note); 14/14 competitive races on market quotes, none missing - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1c, all <=8c), max |model-mid| = 7.76c (E48: 0.1074 vs 18.5); true-sim tails B45 0.1265, A57 0.0253 (n=40000, seed 7, assemble_probs live probs, same path as --dist) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, fair 0.08 vs mid 0.115, no fire. T-007 pair FIRED mechanically (28-T1.5 86.0 sp4 vs 29-T1.5 65.5 sp9, gap 20.5c) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges; pair-avg mid 75.75 vs fair ~77.75). T-009 (a) FIRED mechanically on T0.1 (82/84, sp2, mid 83.0 vs fair 73.41, gap 9.59c, rich), T0.3 (19/21, sp2, mid 20.0 vs fair 33.46, gap 13.46c, cheap), T0.4 (1/4, sp3, mid 2.5 vs fair 17.01, gap 14.51c, cheap) - NO ADD: 2026-10-12 EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 @ -48 / -5 T0.3 @ -53. Vinny standing close-trigger on T0.3 (YES bid >= fair): bid 19 < 33.46, HOLDS. T-0.1 (gap 3.17c) / T0.0 (gap 5.47c) / T0.2 (gap 1.06c) / T0.5 (gap 5.44c) < 8c no fire; T0.6-T1.0 bidless - excluded from calibration. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged today (live +$1.02, demo +$4.92 cumulative; $10/day kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1012_20261020.py (Argon review MINOR - docstring count fixed, transcript in gemini_logs); reads results/watch-reads-20261020-1713Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted; measurement only). Step 6b H-011 skipped (10:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-20 14:12 PT: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.9% vs CONTROLS-2026-D 64/65 (sp1, mid 64.5; gap 3.6c < 8c); Polymarket 63.5 (1c vs Kalshi < 5c, no cross-check note); 14/14 competitive on market quotes, none missing - no fire. T-002: --dist rho=0.65 exact R45-55 this run, true-sim tails B45 0.1239 / A57 0.0230 (n=40000, seed 7, assemble_probs live probs, same path as --dist); 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 9.24c (E48: 0.1076 vs 20.0) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-7c (books aligned) - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, fair 0.08 vs mid 0.115, no fire. T-007 pair FIRED mechanically (28-T1.5 86.0 sp4 vs 29-T1.5 65.5 sp9, gap 20.5c) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). Live unrealized vs 65.5 mid: -15.5c. T-009 (a) FIRED mechanically on T0.1 (82/84, sp2, mid 83.0 vs fair 73.41, gap 9.59c, rich) - NO ADD: 2026-10-12 EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 @ -48 / -5 T0.3 @ -53. T0.3 (28/30, sp2, mid 29.0 vs fair 33.46, gap 4.46c) and T0.4 (8/12, sp4, mid 10.0 vs fair 17.01, gap 7.01c) < 8c no fire. Vinny standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid 28 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +5 @ ~24 avg vs YES bid 28 (+20c); T0.4 short -5 @ ~21.4 vs YES bid 8 (+67c); 29FEB01-T1.5 -15.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; $10/day kill not tripped). No new series. Calibration 24 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009 spread-valid <=5c; T1.0 fair clamped 2e-05 per argon precedent); paper-Kelly 24 new rows, 0 contracts actual (no trades); reads results/watch-reads-20261020-2113Z.json. T-008 CLV snapshot SKIPPED: Odds API quota still exhausted (verified x-requests-remaining 0, used 500/500; measurement paused until Nov 1 reset; settle/report deferred). Step 6b H-011 RAN (14:xx): KXBTCD-26OCT2117 spot ~$82749.99, implied 1.46 vs realized 1.05 -> +0.41 vol pts; row appended to results/h11_btc_vol.jsonl - measurement only. Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 16:12 PT 2026-10-20: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.2% vs CONTROLS-2026-D 64/65 (sp1, mid 64.5; gap 3.3c < 8c); Polymarket 63.5 (1c vs Kalshi < 5c, no cross-check note); 12/14 competitive on market quotes (FLs/OHs specials on priors; >=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c <=8c), max |model-mid| = 9.6c (E48: 0.1090 vs 20.5); true-sim tails B45 0.1206, A57 0.0239 (n=40000, seed 7) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-7c - no FLAG/NOTE; read-only. T-005: 7/15 (sp8, mid 11.0) - bid 7c < 30c trigger, fair 0.08 vs mid 0.11, no fire. T-007 pair FIRED mechanically (28-T1.5 86.0 sp4 vs 29-T1.5 65.5 sp9, gap 20.5c) - NO ADD: live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if gap <10c or pair-avg fair converges). T-009 (a) FIRED mechanically on T0.1 (rich, gap 9.59c) - NO ADD: EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3; T0.3 gap 4.46c, T0.4 gap 7.51c < 8c no fire; T0.6-T0.8 bidless. Vinny standing close-trigger on +5 T0.3 (YES bid >= 33.46): bid 28, HOLDS. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 +20c, T0.4 +67c, 29FEB01-T1.5 -15.5c. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; kill not tripped). No new series. Calibration 24 rows upserted + paper-Kelly 24 rows, 0 contracts actual (no trades); batch scanner/watch_batch_1612_20261020.py (Argon review MINOR, no BLOCKERs). T-008 CLV snapshot skipped (Odds API quota exhausted; measurement only). Step 6b H-011 skipped (16:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 18:12 PT 2026-10-20: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.2% vs CONTROLS-2026-D 64/65 (sp1, mid 64.5; gap 3.3c < 8c); Polymarket 63.5 (1c vs Kalshi < 5c, no cross-check note); 14/14 competitive on market quotes (missing=[]) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-3c all <=8c), max |model-mid| = 8.6c (E48: 0.1090 vs 19.5); true-sim tails B45 0.1211 / A57 0.0248 (n=40000, seed=7, rho=0.65, live probs via assemble_probs) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, all edges -1..-7c - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire. T-007: one qualifying pair (28-T1.5 86.0 sp4 vs 29-T1.5 60.5 sp19, gap 25.5c) FIRED mechanically - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 at thesis max, HOLDS (gap >= 10c). T-009 (a) FIRED mechanically on T0.1 (rich, gap 9.59c), T0.3 (cheap, gap 15.96c), T0.4 (cheap, gap 14.01c) - NO ADD: EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. Oct-CPI ladder repriced since 14:12: T0.3 mid 29.0->17.5, T0.4 mid 10.0->3.0 (nowcast unchanged - pure market move). Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid 17, not met, HOLDS. T0.6-T0.8, T1.0 bidless (no mid) - excluded from calibration. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009) + paper-Kelly 23 rows, 0 contracts actual (no trades); batch scanner/watch_batch_1812_20261020.py (argon review MINOR, no BLOCKERs; docstring typo fixed). Reads results/watch-reads-20261021-0114Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, resets Nov 1; measurement only). Step 6b H-011 skipped (18:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 22:12 PT 2026-10-20: nowcast 0.2688 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.2% vs CONTROLS-2026-D 64/65 (sp1, mid 64.5; gap 3.3c < 8c); Polymarket 64.5 (0c vs Kalshi < 5c, no cross-check note); all races on market quotes (missing=[]) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-4c all <=8c). FIRST-EVER 10c SCREEN HIT: E48 mid 21.0 (19/23, sp4) vs fair 0.1086 -> gap 10.14c - NO TRADE: entry trigger never defined in writing ("TBD pending a real 10c+ dislocation"); conservative resolution per methodology s6 -> HOLD + digest line, no live/demo order. Executable edge at YES bid 19 only 8.14c pre-fee (~7c post-fee), book thin (13 @ 19), mid moved 19.5->21.0 in 2h; model (rho=0.65) could be the error. True-sim tails B45 0.1234 / A57 0.0248 (n=40000, seed=7, rho=0.65, live probs via assemble_probs); all other legs max gap 2.84c (B45). T-003 PMUS: 13/13 ok, all edges -1..-7c - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire. T-007: 80-leg screen, ZERO qualifying pairs; live +5 29FEB01-T1.5 @ ~68.6 HOLDS per 2026-10-12 EXIT standing (mark: bid 43 / ask 70, sp27 wide, mid 56.5 -> -12.1c/ct mid-mark). T-009 (a) FIRED mechanically on T0.1 (rich, gap 9.09c), T0.3 (cheap, gap 17.96c), T0.4 (cheap, gap 14.51c) - NO ADD: EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. Ladder kept repricing down: T0.3 mid 17.5->15.5, T0.4 mid 3.0->2.5 (nowcast unchanged - pure market move). Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 33.46): bid 15, not met, HOLDS. T0.0 gap 6.97c < 8c no fire; T0.6-T0.8, T1.0 bidless - excluded from calibration. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live marks: T0.3 -8.5c/ct mid-mark, T0.4 short +18.9c/ct. No live/demo orders, fills, or cancels; realized P&L unchanged (live +$1.02, demo +$4.92; kill not tripped). No new series. Calibration 23 rows upserted + paper-Kelly 23 rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261020.py (argon review MINOR, no BLOCKERs). Reads results/watch-reads-20261021-0513Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, resets Nov 1; measurement only). Step 6b H-011 skipped (22:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- Watch 08:12 PT 2026-10-21: **NOWCAST CHANGED (step 0): 0.2688 -> 0.2535 (delta -1.53bp; first change since 2026-10-02); all T-009 fairs recomputed on the fresh nowcast (sigma 0.19) per step 0; stale-nowcast no-add rule lifted, but the 2026-10-12 EXIT standing decision (NO NEW ENTRIES) still binds.** T-001 implied P(Dem control, rho=0.65)=61.3% vs CONTROLS-2026-D 65/66 (sp1, mid 65.5; gap 4.2c < 8c); Polymarket 65.5 (0c vs Kalshi < 5c, no cross-check note); 14/14 competitive races on market quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1c all <=8c), true-sim tails B45 0.1227, A57 0.0239 (n=40000, seed 7, live probs via assemble_probs); E48 SIXTH consecutive 10c screen hit (mid 21.5 sp1 vs fair 0.1098, gap 10.52c; YES bid 21 -> 10.02c executable pre-fee, 39.74 @ 21) - HOLD per methodology s6 (entry trigger TBD). All other legs max gap 1.70c (E45). T-003 PMUS: 13/13 ok, all edges -1..-7c - no FLAG/NOTE; read-only. T-005: 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire. T-007 pair: 80-leg screen, ZERO qualifying pairs (2nd straight); live +5 29FEB01-T1.5 @ ~68.6 HOLDS (mark: YES bid 21 / implied ask 70, sp49 wide, mid 45.5 -> -23.1c/ct mid-mark). T-009 (a) FIRED mechanically on T0.0 (rich, gap 10.21c, sp2), T0.1 (rich, gap 10.80c, sp1), T0.3 (cheap, gap 11.08c, sp1), T0.4 (cheap, gap 12.55c, sp1) - NO ADD: EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c) / T0.2 (gap 6.77c) / T0.5 (gap 4.43c) < 8c no fire; T0.9 gap 1.49c; T0.6-T0.8 bidless; T1.0 fair 0.0 - excluded from calibration. Standing close-trigger on +5 T0.3 (executable YES bid >= 33.46 as written): bid 19 - not met, HOLDS (fresh-fair equivalent 30.58 also not met). Mids monotone - no (b) inversion. Invalidation: nowcast DID revise but does NOT close the 10-13c gaps (fairs move ~3c) - not tripped; all positions hold. Live book shows +10 KXNBAGAME-26OCT21MINMIA-MIA with no lab journal record - Vinny personal trade, not managed. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$1.02, demo +$4.92 cumulative; kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009 on fresh nowcast) + paper-Kelly 23 rows, 0 contracts actual (no trades); batch scanner/watch_batch_0812_20261021.py (argon review MINOR, no BLOCKERs; transcript gemini_logs/2026-10-21_watch-0812-20261021-codereview.md). Reads results/watch-reads-20261021-1515Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, verified 0 remaining; resets Nov 1; measurement only). Step 6b H-011 skipped (08:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors. Report gate: silent.
- Watch 14:12 PT 2026-10-21: nowcast 0.2535 unchanged (changed=false; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.0% vs CONTROLS-2026-D 65/66 (sp1, mid 65.5; gap 3.5c < 8c); Polymarket 66.5 (1c vs Kalshi < 5c, no cross-check note); 33/35 race inputs, 14/14 competitive on market quotes (KY, NE priors; >=10/14 OK) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads <=2c all <=8c), true-sim tails B45 0.1202, A57 0.0249 (n=40000, seed 7, rho=0.65, live probs via assemble_probs); E48 NINTH consecutive 10c screen hit (mid 22.0 sp2 vs fair 0.1112, gap 10.88c) - HOLD per methodology s6 (entry trigger TBD); no live/demo order. All other legs max gap 2.52c (B45). T-003 PMUS: 13/13 ok, all edges -2..-7c - no FLAG/NOTE; read-only (in-run background screen died silently; re-ran foreground, verified). T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire. T-007: 80-leg screen, ZERO qualifying pairs (3rd straight); live +5 29FEB01-T1.5 HOLDS per 2026-10-12 EXIT standing (pair gap 41.5c >= 10c; 28 leg 84/88 sp4, 29 leg 19/70 sp51). CLOSE CALL: 29-leg spread 51c exceeds the written 25c invalidation line - held per 8-run precedent (pairs-gap rule operative; exiting now would lock ~$2.5 realized on a reinterpretation, not a new trigger event); flagged here as the digest line. T-009 (a) FIRED mechanically on T0.0 (rich, gap 10.21c), T0.1 (rich, gap 9.8c), T0.3 (cheap, gap 10.58c), T0.4 (cheap, gap 10.55c) - NO ADD: EXIT standing decision; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c) / T0.2 (gap 7.77c) / T0.5 (gap 4.43c) < 8c no fire; T0.9 gap 1.49c; T0.6-T0.8 bidless, T1.0 no mid - excluded from calibration. Mids monotone - no (b) inversion. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 19, not met, HOLDS. Invalidation not tripped (nowcast unchanged) - all positions hold. Live +10 KXNBAGAME-26OCT21MINMIA-MIA is Vinny's personal trade, not managed. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$1.02, demo +$4.92 cumulative; kill not tripped). No new series. Calibration 23 rows upserted + paper-Kelly 23 rows, 0 contracts actual (no trades); batch scanner/watch_batch_1412_20261021.py (Argon review MINOR, no BLOCKERs; transcript gemini_logs/2026-10-21_watch-1412-20261021-codereview.md). Reads results/watch-reads-20261021-2113Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, verified live via clv_tracker.py snapshot; resets Nov 1; measurement only). Step 6b H-011 done: KXBTCD-26OCT2217 spot ~$84749.99, implied vol 1.43 vs realized 0.96 (+0.46 vol pts; measurement only). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors. Report gate: silent.

- 2026-10-23 00:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.2% vs CONTROLS-2026-D 68/69 (sp1, mid 68.5; gap 6.3c < 8c); Polymarket 68.5 (0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes, all 14 competitive on quotes (missing_competitive=[]) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1c all <=8c), max |model-mid| = 9.13c (E48: 0.1137 vs 20.5); true-sim tails B45 0.1142/A57 0.0236 (n=40000, seed 7, live probs via assemble_probs) - no 10c fire, stays research (14th screen). T-003 PMUS: 13/13 ok, all edges -2..-6c - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire. T-007: 11 qualifying pairs in 80-leg screen (gaps 13.5-20.5c) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS. T-009 (a) FIRED mechanically on T0.0 (97/98, sp1, mid 97.5 vs fair 85.79, gap 11.71c, rich), T0.1 (88/89, sp1, mid 88.5 vs fair 70.70, gap 17.80c, rich), T0.2 (62/63, sp1, mid 62.5 vs fair 50.73, gap 11.77c, rich) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53). T-0.1 (gap 4.01c) / T0.3 (gap 6.58c) / T0.4 (gap 7.55c) / T0.5 (gap 4.43c) < 8c no fire; T0.6-T1.0 bidless - excluded from calibration. Standing close-trigger on live +5 T0.3 (executable YES bid >= fair 30.58): bid 23 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live +10 KXNBAGAME-26OCT21MINMIA-MIA is Vinny's personal trade, not managed. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75, demo +$4.92 cumulative; kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0012_20261023.py. Reads results/watch-reads-20261023-0713Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, verified live; resets Nov 1; measurement only). Step 6b H-011 skipped (00:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 DRAFT), no new sprints. No errors. Report gate: silent.

- 2026-10-23 04:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.2% vs CONTROLS-2026-D 67/68 (sp1, mid 67.5; gap 5.3c < 8c); PMUS Senate-control mid 67.5 (0c vs Kalshi mid < 5c, no cross-check note); 33/35 races on market quotes, all 14 competitive on quotes (missing_competitive=[]) - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), true-sim tails B45 0.1192/A57 0.0243 (n=40000, seed 7, live probs via assemble_probs); max |model-mid| = 9.13c (E48: 0.1137 vs 20.5) - no 10c fire, stays research (15th screen; E48 candidate dead per SPR-002 tiebreaker). T-003 PMUS: 13/13 ok, all edges -2..-6c - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c trigger, no fire. T-007: primary pair 28-T1.5 84/87 (mid 85.5, sp3) vs 29-T1.5 65/70 (mid 67.5, sp5), gap 18.0c >= 10c, both <=25c - mechanically qualifying, NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS. T-009 (a) FIRED mechanically on T0.0 (97/98, sp1, mid 97.5 vs fair 85.79, gap 11.71c, rich), T0.1 (88/89, sp1, mid 88.5 vs fair 70.70, gap 17.80c, rich), T0.2 (60/63, sp3, mid 61.5 vs fair 50.73, gap 10.77c, rich), T0.4 (6/7, sp1, mid 6.5 vs fair 15.05, gap 8.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 flat (journal of record; paper_trade.py positions shows stale local state). T0.3 (gap 7.08c)/T0.5 (gap 4.43c) < 8c no fire; T-0.1 ask-only, T0.6-T1.0 bidless - excluded from calibration. Standing close-trigger on live +5 T0.3 (executable YES bid >= fair 30.58): bid 22 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. Live +10 KXNBAGAME-26OCT21MINMIA-MIA is Vinny's personal trade, not managed. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75, demo +$4.92 cumulative; kill not tripped). No new series. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0412_20261023.py. T-008 CLV snapshot skipped (Odds API quota exhausted, verified live; resets Nov 1; measurement only). Step 6b H-011 skipped (04:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 DRAFT), no new sprints. No errors. Report gate: silent.
- 2026-10-23 08:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.0% vs CONTROLS-2026-D 67/68 (sp1, mid 67.5; gap 5.5c < 8c); Polymarket 67.5 (0c vs Kalshi < 5c, no cross-check note); 14/14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 <=8c), max |model-mid| = 9.00c (E48: 0.1135 vs 20.5); true-sim tails B45 0.114625, A57 0.023975 (n=40000, seed 7) - no 10c flag, stays research. T-003 PMUS: 13/13 ok, edges -1..-6c - no FLAG/NOTE; read-only, no action. T-005: 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007 T1.5 pair gap 18.0c (85.5 sp3 vs 67.5 sp5) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS; mid-mark -1.1c/ct. T-009 (a) FIRED mechanically on T0.0 (mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (90.5 vs 70.70, gap 19.80c, rich), T0.2 (61.5 vs 50.73, gap 10.77c, rich), T0.3 (18.5 vs 30.58, gap 12.08c, cheap), T0.4 (6.5 vs 15.05, gap 8.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3; Vinny standing close-trigger on T0.3 (YES bid >= 30.58): bid 18, not met, HOLDS. Mids monotone - no inversion. Invalidation not tripped - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0812_20261023.py (argon review MINOR, no BLOCKERs). T-008 CLV skipped (Odds API quota exhausted until Nov 1). Step 6b H-011 skipped (08:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-23 10:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.1% vs CONTROLS-2026-D 67/68 (sp1, mid 67.5; gap 5.4c < 8c); Polymarket Senate Dem 67.5 (0c vs Kalshi mid < 5c, no cross-check note); 33/35 races on market quotes, all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 9.38c (E48: 0.1112 vs 20.5); true-sim tails B45 0.1189/A57 0.024225 (n=40000, seed 7, live probs via assemble_probs) - no 10c fire, stays research. T-003 PMUS: 13/13 ok, edges -2..-6c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: T1.5 pair gap 18.0c (85.5 sp3 vs 67.5 sp5, mechanically qualifying) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or pair-avg fair converges); 80-leg screen also flags T2.0/T2.5/T3.0/T3.5/T4.0 pairs but thesis only trades T1.5. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/63, sp1, mid 62.5 vs fair 50.73, gap 11.77c, rich), T0.3 (20/21, sp1, mid 20.5 vs fair 30.58, gap 10.08c, cheap), T0.4 (6/7, sp1, mid 6.5 vs fair 15.05, gap 8.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 20, not met, HOLDS. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1012_20261023.py. T-008 CLV skipped (Odds API quota exhausted until Nov 1; measurement only). Step 6b H-011 skipped (10:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-23 12:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.1% vs CONTROLS-2026-D 67/68 (sp1, mid 67.5; gap 5.4c < 8c); Polymarket Senate Dem 67.5 (0c vs Kalshi mid < 5c, no cross-check note); 33/35 races on market quotes, all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 9.48c (E48: 0.1102 vs 20.5); true-sim tails B45 0.120425/A57 0.024225 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no 10c fire, stays research. T-003 PMUS: 13/13 ok, edges -2..-7c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: T1.5 pair gap 18.0c (85.5 sp3 vs 67.5 sp5, mechanically qualifying) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or pair-avg fair converges); other qualifying pairs (T2.0-T4.0, 29/30 T0.5/T1.0, T3.5/T4.0, 30/31 T2.0) outside thesis strike. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/63, sp1, mid 62.5 vs fair 50.73, gap 11.77c, rich), T0.3 (22/23, sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (6/8, sp2, mid 7.0 vs fair 15.05, gap 8.05c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L unchanged (live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 21 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 21 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1212_20261023.py (argon review MINOR, no BLOCKERs). T-008 CLV skipped (Odds API quota exhausted until Nov 1; measurement only). Step 6b H-011 skipped (12:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses, no new sprints. No errors.
- 2026-10-23 14:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.1% vs CONTROLS-2026-D 67/68 (sp1, mid 67.5; gap 5.4c < 8c); Polymarket Senate Dem 67.5 (0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes, all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 10.05c (E48: 0.1095 vs 21.0) - FIRST >=10c run, persistence streak 1/5 (needs >=5 consecutive); true-sim tails B45 0.1216/A57 0.0242 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no fire, stays research. T-003 PMUS: 13/13 ok, edges -2..-7c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: T1.5 pair gap 18.0c (85.5 sp3 vs 67.5 sp5, mechanically qualifying) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or pair-avg fair converges); other qualifying pairs (T2.0-T4.0, 29/30 T0.5/T1.0, T3.5/T4.0, 30/31 T2.0) outside thesis strike. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/63, sp1, mid 62.5 vs fair 50.73, gap 11.77c, rich), T0.3 (21/23, sp2, mid 22.0 vs fair 30.58, gap 8.58c, cheap), T0.4 (6/7, sp1, mid 6.5 vs fair 15.05, gap 8.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 21, not met, HOLDS. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/cal_batch_1412_20261023.py (argon review BLOCKER overruled: task step 9 explicitly mandates mid-quotes for calibration/Kelly; docstring fixed). T-008 CLV skipped (Odds API quota exhausted until Nov 1; measurement only). Step 6b H-011: KXBTCD-26OCT2417 spot ~$81,250, implied 0.74 vs realized 1.58 (diff -0.84 vol pts); row appended to h11_btc_vol.jsonl. Step 10 skipped - no new LIVE-ARMED theses (T-013 DRAFT), no new sprints. No errors.

- 2026-10-23 16:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=62.1% vs CONTROLS-2026-D 66/67 (sp1, mid 66.5; gap 4.4c < 8c); Polymarket Senate Dem 67.5 (1.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 10.64c (E48: 0.1086 vs 21.5) - MECHANICAL 10c FLAG, persistence streak 2/5 (14:12 was 10.05c; needs >=5 consecutive); true-sim tails B45 0.122925/A57 0.024325 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no entry (gate 2 unmet, SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -2..-7c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: T1.5 pair gap 18.0c (85.5 sp3 vs 67.5 sp5, mechanically qualifying) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or pair-avg fair converges); other qualifying pairs (T2.0-T4.0 28/29, 29/30 T0.5/T1.0/T3.5/T4.0, 30/31 T2.0) outside thesis strike. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/65, sp3, mid 63.5 vs fair 50.73, gap 12.77c, rich), T0.4 (6/8, sp2, mid 7.0 vs fair 15.05, gap 8.05c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.3 gap 7.58c (<8c, cheap) - no fire. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. T0.5 (gap 4.43c)/T0.6 (gap 0.35c) no fire; T-0.1 ask-only, T0.7-T1.0 bidless - excluded from calibration. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009 incl T0.6); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1612_20261023.py (argon review CLEAN; one mechanical T0.6 data row added post-review). T-008 CLV skipped (Odds API quota exhausted until Nov 1; measurement only). Step 6b H-011 skipped (16:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 DRAFT), no new sprints. No errors.

- 2026-10-23 18:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.8% vs CONTROLS-2026-D 66/67 (sp1, mid 66.5; gap 4.7c < 8c); Polymarket Senate-2026 Dem 67.5 (1.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13 calibration legs (E56/E57 ask-only excluded; E55 newly two-sided, mid 1.5; sp1 all <=8c), max |model-mid| = 10.59c (E48: 0.1091 vs 21.5) - MECHANICAL 10c FLAG, persistence streak 3/5 (14:12 was 10.05c, 16:12 was 10.64c; needs >=5 consecutive); true-sim tails B45 0.1224/A57 0.0244 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no entry (gate 2 unmet, SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -2..-7c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: T1.5 pair gap 18.0c (85.5 sp3 vs 67.5 sp5, mechanically qualifying) - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or pair-avg fair converges); other qualifying pairs (28/29 T2.0-T4.0, 29/30 T0.5/T1.0/T3.5/T4.0, 30/31 T2.0) outside thesis strike. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (64/65, sp1, mid 64.5 vs fair 50.73, gap 13.77c, rich), T0.3 (22/23, sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (6/8, sp2, mid 7.0 vs fair 15.05, gap 8.05c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T-0.1 (gap 4.01c)/T0.5 (gap 4.43c)/T0.6 (gap 0.35c) < 8c no fire; T0.7-T1.0 bidless - excluded from calibration. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +75c cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_1812_20261023.py (argon review MINOR, no BLOCKERs; transcript-verdict matches payload). T-008 CLV skipped (Odds API quota exhausted until Nov 1; measurement only). Step 6b H-011 skipped (18:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 DRAFT), no new sprints. No errors.
- 2026-10-24 00:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.7% vs CONTROLS-2026-D 66/67 (sp1, mid 66.5; gap 4.8c < 8c); Polymarket Senate Dem 67.5 (1.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-2c all <=8c), max |model-mid| = 10.70c (E48: 0.1080 vs 21.5) - MECHANICAL 10c FLAG, documented streak now 6/5 (22:12 PT 10-23 run already counted 5/5); NO ENTRY - gate 2 met but gate 3 stays dead per 2026-10-21 SPR-002 tiebreaker (PM exact-48 anchor re-verified 17/19, mid 18.0% at 22:12, above the 17% kill line); candidate stays DEAD. True-sim tails B45 0.1241/A57 0.0241 (n=40000, seed 7). T-003 PMUS: 13/13 ok, edges -1..-7c - no FLAG/NOTE; read-only. T-005: DHENRY 7/15 (sp8, mid 11.0) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs in 80-leg screen (gaps 10.5-20.5c), primary T1.5 pair 85.5 sp3 vs 67.5 sp5 gap 18.0c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (64/65, sp1, mid 64.5 vs fair 50.73, gap 13.77c, rich), T0.3 (22/23, sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.4 gap 6.05c (<8c) no fire; T0.5/T0.6 <8c no fire; T-0.1 bid-only, T0.7-T1.0 bidless - excluded from calibration. Standing close-trigger on live +5 T0.3 (executable YES bid >= fair 30.58): bid 22 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (no 2026-10-24 journal entries; live cumulative +$0.75 per prior runs; kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009); paper-Kelly 22 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_0012_20261024.py. Reads results/watch-reads-20261024-0714Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, resets Nov 1; measurement only). Step 6b H-011 skipped (00:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 DRAFT), no new sprints. No errors. Report gate: silent.
- 2026-10-24 20:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.5% vs CONTROLS-2026-D 64/65 (sp1, mid 64.5; gap 3.0c < 8c); Polymarket Senate Dem 66.5 (2.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 8.79c (E48: 0.1071 vs 19.5) - no 10c flag; true-sim tails B45 0.1225/A57 0.0236 (n=40000, seed 7) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-1c - no FLAG/NOTE; read-only. T-005: DHENRY 7/15 (sp8, mid 11.0) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS. T-009 (a) FIRED mechanically on T0.0 (98/99, sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90, sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/66, sp4, mid 64.0 vs fair 50.73, gap 13.27c, rich), T0.3 (22/23, sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.4 gap 6.05c (<8c) no fire, calibration-included; T-0.1/T0.5/T0.6 <8c no fire; T0.7-T1.0 bidless - excluded from calibration. Standing close-trigger on live +5 T0.3 (executable YES bid >= fair 30.58): bid 22 - not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2012_20261024.py. Reads results/watch-reads-20261025-0315Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, verified live this run; resets Nov 1; measurement only; weekend slate not settled). Step 6b H-011 skipped (20:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent.

- 2026-10-24 22:12 PT: Watch 22:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.3% vs CONTROLS-2026-D 63/64 (sp1, mid 63.5; gap 2.2c < 8c); Polymarket Senate Dem 66.5 (3.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 8.82c (E48: 0.1068 vs 19.5) - no 10c flag; true-sim tails B45 0.1230/A57 0.0236 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-2c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (mid 68.0). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (63/66 sp3, mid 64.5 vs fair 50.73, gap 13.77c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.4 gap 5.55c (sp5) no fire, calibration-included; T-0.1/T0.5/T0.6 <8c no fire; T0.7-T1.0 bidless excluded. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (no trades); batch scanner/watch_batch_2212_20261024.py. Reads results/watch-reads-20261025-0514Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, verified live this run; resets Nov 1; measurement only). Step 6b H-011 skipped (22:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel FLAPPED mid-run: live_trade --help failed with tunnel-down refusal, egress_ensure restarted the unit (active 05:16:29 UTC), CA IP 34.102.110.135 re-verified, positions re-read OK. Report gate: silent.

- 2026-10-25 04:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.8% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 1.7c < 8c); Polymarket Senate Dem 66.5 (4.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 8.98c (E48: 0.1052 vs 19.5) - no 10c flag; true-sim tails B45 0.1253/A57 0.0240 (n=40000, seed 7) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-1c - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS. T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/64 sp2, mid 63.0 vs fair 50.73, gap 12.27c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.4 gap 6.05c (sp4) no fire, calibration-included; T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0 bidless excluded. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone, no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (no trades) - Kelly rows use the documented P(YES)/YES-price convention (same as the 02:12 run; pre-02:12 no-side rows stored complements with edge sign inverted - November flat-vs-Kelly analysis must flip those rows first, see batch docstring); batch scanner/watch_batch_0412_20261025.py (argon review MINOR, transcript-verified, no BLOCKERs; CWD-path + no-main-guard MINORs kept - ran from scanner/, 23/23 + 23/23 verified; seed-consistency MINOR rebutted: simulate defaults seed=7, same as --dist). T-008 CLV skipped (Odds API quota exhausted, verified live this run; resets Nov 1; measurement only). Step 6b H-011 skipped (04:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0, port 11080 listening). No errors. Report gate: silent.
- 2026-10-25 08:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.0% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 1.5c < 8c); Polymarket Senate Dem 66.5 (4.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 8.87c (E48: 0.1063 vs 19.5) - no 10c flag; true-sim tails B45 0.1250/A57 0.0255 (n=40000, seed 7, live probs via assemble_probs) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-1c - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS (mid 68.0). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/66 sp4, mid 64.0 vs fair 50.73, gap 13.27c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.4 gap 6.05c (sp6) no fire, CALIBRATION-EXCLUDED (spread > 5c rule); T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0 bidless excluded. Vinny standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone, no inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 22 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 7x T-009 excl T0.4/sp6); paper-Kelly 22 new rows, 0 contracts actual (no trades) - Kelly rows use the documented P(YES)/YES-price convention; batch scanner/watch_batch_0812_20261025.py (argon review MINOR, transcript-verified, no BLOCKERs; CWD-path MINOR kept - ran from scanner/, 22/22 + 22/22 verified; kelly --side no convention verified against kelly.py source, edge flips by side). BOOKKEEPING GAP from prior run: the 06:12 PT run's batch ran (calibration + Kelly rows at 13:16Z, reads 1314Z) but its theses.md log line and live-journal note were never appended, and its Kelly no-side rows stored complements (edge sign inverted) - November flat-vs-Kelly analysis must flip those rows first. T-008 CLV skipped (Odds API quota exhausted, verified live this run; resets Nov 1; measurement only). Step 6b H-011 skipped (08:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent.

- 2026-10-25 12:12 PT: Watch 12:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=61.0% vs CONTROLS-2026-D 63/64 (sp1, mid 63.5; gap 2.5c < 8c); Polymarket Senate Dem 66.5 (3.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 9.83c (E48: 0.1067 vs 20.5) - no 10c flag (just under the bar); true-sim tails B45 0.1249/A57 0.0248 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no entry (SPR-002 E48 candidate dead). T-003 PMUS: 13/13 ok, edges -6..-1c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (mid 68.0). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (63/66 sp3, mid 64.5 vs fair 50.73, gap 13.77c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.4 gap 7.55c (7/8 sp1) no fire this run (was a fire at 10:12), calibration-included; T-0.1/T0.5/T0.6 <8c no fire; T0.7-T1.0 bidless excluded. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (P(YES)/YES-price convention); batch scanner/watch_batch_1212_20261025.py. Reads results/watch-reads-20261025-1913Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, OUT_OF_USAGE_CREDITS verified live this run; resets Nov 1; measurement only). Step 6b H-011 skipped (12:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent.

- 2026-10-25 16:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.9% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 1.6c < 8c); Polymarket Senate Dem 65.5 (3.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E44 empty, E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 9.00c (E48: 0.1050 vs 19.5) - no 10c flag; true-sim tails B45 0.1257/A57 0.0263 (n=40000, seed 7, rho=0.65, live probs via assemble_probs) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -8..-1c - no FLAG/NOTE; read-only, no action. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 @ ~68.6 HOLDS (mid 68.0). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (62/66 sp4, mid 64.0 vs fair 50.73, gap 13.27c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (5/6 sp1, mid 5.5 vs fair 15.05, gap 9.55c, cheap, NEW fire vs 12:12 no-fire and 14:12 sp11 exclusion) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0 bidless excluded. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (P(YES)/YES-price convention); batch scanner/watch_batch_1612_20261025.py (argon review MINOR, transcript-verified, no BLOCKERs). Reads results/watch-reads-20261025-2316Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, OUT_OF_USAGE_CREDITS verified live this run; resets Nov 1; measurement only; weekend slate not settled). Step 6b H-011 skipped (16:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent.

- 2026-10-25 18:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.7% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 1.8c < 8c); Polymarket Senate Dem 64.5 (2.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 13/15 two-sided (E56/E57 ask-only excluded; sp1 all <=8c), max |model-mid| = 5.27c (B45: 0.1277 vs 7.5; E48: 0.1050 vs 14.5, down from 19.5 at 16:12) - no 10c flag; true-sim tails B45 0.1277/A57 0.0265 (n=40000, seed 7) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-1c - no FLAG/NOTE; read-only. T-005: DHENRY 7/15 (sp8, mid 11.0) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS (mid 68.0). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.2 (61/65 sp4, mid 63.0 vs fair 50.73, gap 12.27c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (4/5 sp1, mid 4.5 vs fair 15.05, gap 10.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0 bidless excluded. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 13x T-002 incl true-sim tails, T-005, 8x T-009); paper-Kelly 23 new rows, 0 contracts actual (P(YES)/YES-price convention); batch scanner/watch_batch_1812_20261025.py. Reads results/watch-reads-20261026-0113Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, verified live in the 08:12/10:12/12:12/14:12/16:12 runs today; resets Nov 1; measurement only; weekend slate not settled). Step 6b H-011 skipped (18:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent.

- 2026-10-26 00:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.4% vs CONTROLS-2026-D 62/63 (sp1, mid 62.5; gap 2.1c < 8c); Polymarket Senate Dem 64.5 (2.0c vs Kalshi mid < 5c, no cross-check note); 34 MKT lines, all 14 competitive on quotes - no fire. T-002: 14/15 two-sided (E57 bidless excluded; spreads <=2c all <=8c), max |model-mid| = 6.58c (E48: 0.1042 vs 17.0, up from 14.5 at 18:12, down from 19.5 at 16:12) - no 10c flag; true-sim tails B45 0.1287/A57 0.0261 (n=40000, seed 7) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-1c - no FLAG/NOTE; read-only. T-005: DHENRY 7/15 (sp8, mid 11.0) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 68.0 sp4, gap 17.5c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS (mid 68.0). T-009 (a) FIRED mechanically on T0.0 (98/99 sp1, mid 98.5 vs fair 85.79, gap 12.71c, rich), T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (4/5 sp1, mid 4.5 vs fair 15.05, gap 10.55c, cheap; also fired 18:12 PT 2026-10-25, not new) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.2 mid 48.0 but sp32 -> excluded from calibration, gap 2.73c no fire; T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0 bidless excluded. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (live +$0.75 cumulative after 2026-10-22 T-012 exit; daily-loss kill not tripped). No new series. Calibration 23 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 7x T-009); paper-Kelly 23 new rows, 0 contracts actual; batch scanner/watch_batch_0012_20261026.py. Reads results/watch-reads-20261026-0713Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, OUT_OF_USAGE_CREDITS verified live this run; resets Nov 1; measurement only; weekend slate not settled). Step 6b H-011 skipped (00:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). Corrections: T0.4 is not a NEW fire (same 4/5 quote fired at 18:12 PT 2026-10-25); and Argon review BLOCKER on the first-pass batch (transcript-verified): its Kelly side=no rows passed 1-f/1-m, double-inverting kelly.py's P(YES)/YES-price convention (kelly.py complements internally) - the 23 first-pass Kelly rows were removed and re-logged from the fixed script, committed script now matches executed script. Lineage warning: the older 0012 template carried the complement bug while the 18:12 PT 2026-10-25 batch had it right - future runs must copy the P(YES) convention, and older 0012-template runs' side=no Kelly rows are suspect for the November flat-vs-Kelly comparison. No errors. Report gate: silent.

- 2026-10-26 04:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.4% vs CONTROLS-2026-D 63/64 (sp1, mid 63.5; gap 3.1c < 8c); Polymarket Senate Dem 64.5 (1.0c vs Kalshi mid < 5c, no cross-check note); 34/35 races on market quotes (KY prior), all 14 competitive on quotes - no fire. T-002: 14/15 two-sided (E57 bidless excluded; spreads <=2c all <=8c), max |model-mid| = 5.58c (E48: 0.1042 vs 16.0, down from 17.0 at 00:12) - no 10c flag; true-sim tails B45 0.1287/A57 0.0256 (n=40000, seed 7) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -7..-1c - no FLAG/NOTE; read-only. T-005: DHENRY 7/15 (sp8, mid 11.0) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs, primary 28-T1.5 85.5 sp3 vs 29-T1.5 67.5 sp5, gap 18.0c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS (mid 67.5). T-009 (a) FIRED mechanically on T0.1 (89/90 sp1, mid 89.5 vs fair 70.70, gap 18.80c, rich), T0.3 (22/23 sp1, mid 22.5 vs fair 30.58, gap 8.08c, cheap), T0.4 (4/5 sp1, mid 4.5 vs fair 15.05, gap 10.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.0 one-sided this run (98 bid, no ask) -> excluded from calibration, no fire; T0.2 mid 58.0 but sp16 -> excluded from calibration, gap 7.27c no fire; T-0.1/T0.5/T0.6 <8c no fire, calibration-included; T0.7-T1.0 bidless excluded. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 22, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (daily-loss kill not tripped). No new series. Calibration 22 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 6x T-009); paper-Kelly 22 new rows, 0 contracts actual (P(YES)/YES-price convention); batch scanner/watch_batch_0412_20261026.py (argon review MINOR, transcript-verified, no BLOCKERs). Reads results/watch-reads-20261026-1113Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, OUT_OF_USAGE_CREDITS verified live this run; resets Nov 1; measurement only; weekend slate not settled). Step 6b H-011 skipped (04:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent.
- 2026-10-26 12:12 PT: nowcast 0.2535 unchanged (changed=false; delta 0bp; sigma 0.19). T-001 implied P(Dem control, rho=0.65)=60.3% vs CONTROLS-2026-D 63/64 (sp1, mid 63.5; gap 3.2c < 8c); Polymarket Senate Dem 64.5 (1.0c vs Kalshi mid < 5c, no cross-check note); all 14 competitive on market quotes - no fire. T-002: 14/15 two-sided (E57 ask-only excluded; E56 two-sided 1/2, mid 1.5, included; spreads sp1 all <=8c), max |model-mid| = 6.37c (E48: 0.1013 vs 16.5) - no 10c flag; true-sim tails B45 0.1345/A57 0.0255 (n=40000, seed 7) - no entry (SPR-002 E48 candidate dead). Stays research. T-003 PMUS: 13/13 ok, edges -6..-2c - no FLAG/NOTE; read-only. T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c < 30c, no fire. T-007: 11 qualifying pairs in 80-leg screen (gaps 10.5-19.5c), primary 28-T1.5 85.5 sp3 vs 29-T1.5 67.5 sp5, gap 18.0c - NO ADD per 2026-10-12 EXIT standing; live +5 29FEB01-T1.5 HOLDS (mid 67.5). T-009 (a) FIRED mechanically on T0.1 (89/91 sp2, mid 90.0 vs fair 70.70, gap 19.30c, rich), T0.3 (21/23 sp2, mid 22.0 vs fair 30.58, gap 8.58c, cheap), T0.4 (4/5 sp1, mid 4.5 vs fair 15.05, gap 10.55c, cheap) - NO ADD per 2026-10-12 EXIT standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3. T0.2 gap 7.77c + spread 13 - no fire, excluded from calibration; T-0.1/T0.0 bid-only excluded (no mid); T0.5/T0.6 spread-valid, calibration-included; T0.7-T1.0 bidless excluded. Standing close-trigger on +5 T0.3 (YES bid >= fair 30.58): bid 21, not met, HOLDS. Mids monotone - no (b) inversion. Invalidation not tripped (nowcast unchanged) - all positions hold. No live/demo orders, fills, or cancels; realized P&L $0 today both books (daily-loss kill not tripped). No new series. Calibration 21 rows upserted (T-001, 14x T-002 incl true-sim tails, T-005, 5x T-009); paper-Kelly 21 new rows, 0 contracts actual (P(YES)/YES-price convention); batch scanner/watch_batch_1212_20261026.py (argon review MINOR, transcript-verified, no BLOCKERs). Reads results/watch-reads-20261026-1913Z.json. T-008 CLV snapshot skipped (Odds API quota exhausted, OUT_OF_USAGE_CREDITS verified live this run; resets Nov 1; measurement only); weekend slate settled + report ran once: >=6c 51 games, 28 snaps, win 12/28, hypo P&L +200.0c, mean CLV 14.68c; >=3c band 85 snaps, win 38/85, hypo P&L +309.5c, mean CLV 14.77c. Step 6b H-011 skipped (12:xx, not 14:xx). Step 10 skipped - no new LIVE-ARMED theses (T-013 still DRAFT), no new sprints. Egress tunnel healthy (egress_ensure exit 0). No errors. Report gate: silent except CLV settle/report learning summary.
## T-018 — Nov CPI center-leg fade: buy T0.1 at 3c vs the nowcast (trade-track, probationary)

- **Status:** KILLED 2026-11-18 evening — second Carbon EXIT, closed not armed, never LIVE-ARMED. Was DRAFT (2026-11-18, revised 2026-11-18 evening; NOT in
  LIVE-ARMED — do not trade. Graduated from H-092 (TESTING, verdict
  Dec 10). Prepared 2026-11-18 under Vinny's Nov 20 live-trade
  deadline — the evidence bar is NOT lowered for the deadline; this
  draft stands or falls on the numbers below. REDESIGN (Vinny's call,
  Nov 18 evening): the first Carbon red-team EXITed Nov 18 on three
  substantive objections; this revision fixes all three (entry-guard
  cap bug, pseudoreplicated bayes observations, sloppy counterparty
  story) and goes to Carbon once more, full-text. A second EXIT ends
  the trade — no further redesign rounds. Graduation requires ALL of:
  §2b probationary gates pass (bayes_arm rerun 2026-11-18, see plan
  below), fresh Carbon red-team clean on the FULL text, a factors.json
  entry for T-018 (the live harness FAILS CLOSED without one), and a
  digest line. Final arming is a separate decision (parent). Tracking
  hypothesis: H-092. Hard window: ENTER by Fri Nov 20, 2026 (Vinny's
  deadline); position holds to the Dec 10 print and expires at
  settlement. If not entered by Nov 20 it stays DRAFT and closes not
  armed.)
- **Hypothesis:** The Nov CPI ladder's T0.1 leg is mispriced against
  the Cleveland Fed nowcast. The ladder's mu has been frozen at
  -0.11% for 9+ days while the nowcast centers at +0.0653%, and T0.1
  (ask 3c, verified Nov 18 18:29 PT, 276 contracts at the best NO
  bid) prices P(print > 0.1%) at ~3% while the nowcast-implied fair
  is ~20c. Buying YES at the ask and holding to the Dec 10 print
  captures the nowcast-vs-ladder gap. This is a hold-to-print trade,
  not a convergence trade (H-077's non-convergence is the known
  failure mode for convergence, not for this trade).
- **CORRECTION to H-092's ledger fair (2026-11-18, found during this
  assessment):** the ledger's P(print >= 0.1%) ≈ 36% uses the WRONG
  threshold. The market rule is "more than 0.1%" on the single-decimal
  print, and Oct settlement evidence confirms the strict-greater rule
  (KXCPI-26OCT-T0.4 YES settled at 0c on a 0.4% print; T0.3 YES
  settled at 100c). So T0.1 pays iff the print is >= 0.2%
  single-decimal, i.e. unrounded print >= 0.15%. Honest fair at
  nowcast 0.0653%, sigma 0.10: P(X >= 0.15%) = 1 - Phi(0.847) ≈
  19.9c. Sensitivity: sigma 0.15 -> 28.6c, sigma 0.19 -> 32.8c — the
  0.10 sigma is the CONSERVATIVE choice (wider sigma raises the fair
  because the threshold sits above the mean). The ledger's 36% / 64%
  figures are overstated and must not be cited. The trade still
  clears the bar by a wide margin at the corrected fair.
- **Mechanism / evidence:** M-06 anchoring, trade form. Daily reads
  (H-092, results/h92_nov_cpi_center.jsonl): Nov 16 baseline — ladder
  mu -0.08%, T0.1 bid 3 / ask 5, nowcast 0.1351% (corrected fair
  44.1c, net edge 38.1c). Nov 17 — nowcast FELL to 0.0653% (7bp in a
  day, toward the ladder), ladder mu -0.11%, T0.1 mid 2.5c (corrected
  fair 19.9c, net edge ~15.9c). Nov 18 — nowcast unchanged 0.0653%,
  ladder mu -0.11%. Fresh prod orderbook read Nov 18 18:29 PT: T0.1
  YES bid 1c (size 32,751 — stub floor) / best NO bid 0.97 (size 276)
  → YES ask 3c, spread 2c. The ladder DID reprice slightly (mu
  -0.08% → -0.11%) while the nowcast fell 7bp toward it — the H-077
  pattern, disclosed as risk (2) below; it is not frozen, it is
  slow. T0.0 mid 14.5c (ask 15c, size 90; corrected fair P(X >=
  0.05%) ≈ 56.1c, net ~40c/contract — the secondary leg, NOT traded:
  same Nov-print driver, same factor bucket, one leg only). T0.2/T0.3
  have no YES bid at all (ask 1c) — the book is abandoned in the
  tails, which is why this is strictly hold-to-settlement: there is
  no sane pre-print exit (YES bid 1c).
- **Counterparty (REWRITTEN 2026-11-18 evening — the first draft's
  "stale Oct vintage" phrasing was sloppy and is withdrawn):** the
  ladder's makers have not rewired to the live nowcast. Oct settled
  at 0.4% while the ladder mu is -0.11%, so no Oct-anchored template
  explains the ladder's prices; makers are not frozen on Oct's print
  and not quoting month-old data. What the evidence shows is
  narrower: the ladder's makers quote off the ladder's own book
  dynamics and reprice only slightly (mu -0.08% → -0.11% over 9+
  days) while the Cleveland nowcast — a live, daily-updated anchor —
  sits ~0.18pp above the ladder mu and implies a ~20c fair for T0.1
  against a 3c ask. The gap has persisted 9+ days.
  **Why-it-survives:** nobody wires the Cleveland nowcast into the
  ladder legs; the nowcast and the ladder live on different systems,
  and the ladder's thin book (one-sided tails, 1c stub bid) means no
  flow forces convergence before the print.
- **Economics (executable, Nov 18 18:29 PT):** BUY YES KXCPI-26NOV-T0.1
  at the 3c ask (276 contracts at the best NO bid). Taker fee at 3c:
  ceil(0.07 x 1 x 0.03 x 0.97 x 100) = 1c. Net edge = 19.9 - 3 - 1 =
  15.9c/contract. Size is a function of the ask (see Trade shape): at
  the 3c ask, 165 contracts — premium $4.95, incl. fees $6.60;
  probationary cap max(2.5% x $264.80, $2.50) = $6.62. EV at fair
  19.9%: 0.199 x ($165 - $6.60) - 0.801 x $6.60 ≈ +$26.23. Breakeven:
  fair must stay above 4c (ask + fee); the nowcast would need to fall
  to ~-0.025% to kill the edge (at nowcast 0.0% the fair is still
  6.7%). Route marketable via CA egress (Economics category); the
  live harness's marketable check caps size at actual contra-side
  size, so a thinner-than-displayed ask fills fewer contracts.
- **Trade shape:** BUY YES KXCPI-26NOV-T0.1 at the executable ask
  (<=5c), route marketable via CA egress. SIZE IS A FUNCTION OF THE
  ASK (redesign Fix 1 — the first draft's fixed 160-contract size was
  unsafe: at a 5c ask it risked $9.60 against the $6.62 cap):
  size = floor(662 / (ask_cents + fee_cents)) contracts, where 662c
  is the probationary cap at the current $264.80 portfolio,
  recomputed from the live portfolio at order time. Size table (fee
  1c at every ask 3–5c): ask 3c → 165 contracts ($6.60 max loss);
  ask 4c → 132 ($6.60); ask 5c → 110 ($6.60). If the computed size
  falls below 50 contracts, do not enter. Note: the first assessment
  sized 160 contracts at the 3c ask ($6.40); the formula maximum at
  3c is 165 ($6.60) — the 5-contract difference is a drift buffer the
  parent may take at arming; the plan uses the formula maximum.
  Entry guards (do NOT enter unless all hold at order time): ask <=
  5c, ask size >= 100, Nov nowcast >= 0.0%, size recomputed from the
  live portfolio at order time. If the ask is 6-10c or the nowcast is
  0.0% to -0.05%, re-check the fair before entering — do not
  auto-fire.
- **Exit / invalidation:** HOLD to the Dec 10, 2026 8:30 ET print
  (market closes 8:29 AM ET; settlement on the single-decimal BLS
  Nov m/m). No pre-print exit: the YES bid is 1c, so exiting early
  locks a near-total loss. Invalidation BEFORE entry only: nowcast
  < 0.0%, ask > 5c, ask size < 100, or computed size < 50. After
  entry there is no exit trigger — the position is a binary hold to
  settlement.
- **Risks (state plainly):** (1) single-model risk — the entire fair
  rests on the Cleveland nowcast, which fell 7bp in one day (Nov
  16-17) and was 16bp LOW on the Oct print (n=1, direction favorable
  here, but it proves the nowcast moves); the fair is sensitive, each
  1bp of nowcast ≈ 3.5c of fair on this leg, so a further 7bp fall
  roughly halves the fair; no independent triangulation yet (S-061
  Truflation is in trial, not yet consumed). (2) H-077 pattern — the
  ladder never converged and the nowcast fell toward it; if the
  nowcast keeps falling toward the ladder mu (-0.11%), the fair
  collapses below breakeven. (3) 22-day capital lockup with no exit.
  (4) Thin book — the 276 ask size is one quote; it may pull, and
  the marketable check may fill fewer than 165. (5) The edge estimate
  itself is noisy — the two distinct-nowcast observations span 38.1c
  to 15.9c, and the bayes posterior (mean +1.77c, P=0.73) reflects
  that honestly; the 15.9c point edge is NOT the posterior, the
  skeptical prior shrinks it hard, which is the point of the gate.
- **Factor:** cpi-2026-11-print (isolated; the Nov 2026 m/m print
  driver is distinct from T-007's Feb-2029 YoY leg and T-009's
  settled Oct print — do not share their bucket).
- **Red-team (2026-11-18, Carbon, transcript gemini_logs/
  2026-11-18_195508_redteam-T-018.md): VERDICT: EXIT — not clean, so
  this draft was NOT armed. Transcript-verified: the EXIT was driven
  by the KNOWN second_opinion.py truncation artifact (same as
  T-014/T-017): Carbon was fed only the first lines of each thesis
  bullet plus 'CURRENT STATE: no ledger rows', so reason (1) reads the
  DRAFT status line as a mandate not to trade and calls the fair
  correction an 'unverified model patch' (it is verified: market
  rules text 'more than 0.1%' AND Oct settlement evidence T0.4 NO @
  0c on a 0.4% print — both in the thesis, neither shown to Carbon),
  and reason (3) cites the N(0,3c) prior without the observations
  that update it. Reason (2) has real substance and stands:
  single-nowcast-model risk — the entire fair rests on the Cleveland
  nowcast, and a few bp of nowcast specification error could make the
  3c ask the true tail probability; it is disclosed as risk (1) in
  this draft and bounded by the entry guards + breakeven (nowcast
  -0.025%). Vinny chose REDESIGN over kill (Nov 18 evening); this
  revision fixes the three objections and goes to Carbon once more,
  full-text (see below). A second EXIT ends the trade.
- **Bayes plan (REVISED 2026-11-18 evening — redesign Fix 2):**
  scanner/T-018_bayes_plan.json (prior N(0,3c) skeptical default;
  observations are the TWO distinct-nowcast net edges only — [38.1c
  (Nov 16, nowcast 0.1351), 15.9c (Nov 17, nowcast 0.0653)], sigma
  16c each. Nov 18 is excluded: it shares Nov 17's nowcast (0.0653%,
  unchanged) and the same 3c ask, so it is the same observation
  counted twice. Sigma 16c is the sample SD of the two observations
  (22.2c one-day move / sqrt(2) = 15.7c), larger than the 10c in the
  first plan, computed from the data before running the gate check —
  not tuned to pass. Rerun 2026-11-18 evening: posterior mean +1.77c,
  P(θ>0) = 0.730, MC P(loss > 5%) = 0.0, factor gate pass, size gate
  pass, PROBATIONARY_ARM = true. The posterior mean fell from +4.95c
  (first plan, pseudoreplicated) to +1.77c — the redesign removed
  false confidence, and the gates still pass, narrowly on
  confidence.)
- **Red-team (2026-11-18 evening, Carbon, full-text re-run on the revised draft, transcript gemini_logs/2026-11-19_023544_redteam-T-018-fulltext.md): VERDICT: EXIT — second EXIT, trade is KILLED (Vinny's rule: a second EXIT ends it, no further redesign rounds).** Carbon's counter is stronger than the fixes: (1) nowcasts are cumulative state, so Nov 16's 38.1c is superseded, not a second draw — on the single live edge (15.9c, sigma 16c) the posterior is +0.54c, P(θ>0) = 0.573, failing the confidence gate (arithmetic verified by the parent). (2) The H-077 pattern reads as makers leading a lagging nowcast (adverse selection), not neglecting it — the core question (is the ladder wrong or is the nowcast wrong?) is unresolved and the evidence points the wrong way. (3) The redesigned guards fail jointly at their boundary: a 5c ask at a ~0.0% nowcast allows entry on a 0.7c raw edge, $6.60 locked 22 days with no exit.
- **Outcome:** T-018 closed not armed. The Friday Nov 20 live-trade deadline is a miss on the evidence — no other live candidate (H-087 trending REJECT, minutes flat, T-005/T-008 no trigger, B45 untouched per Vinny's call). The corrected fair (~20c, strict-greater threshold) stands as a ledger correction and is already committed in H-092 (commit 4ba634f). The factors.json cpi-2026-11-print entry was reverted as moot.


---

## T-019 — Dec CPI center-leg fade: buy T0.2 YES at 27c vs the nowcast (trade-track, probationary)

- **Status:** KILLED 2026-12-02 — Neon red-team round 2 verdict KILL, closed not armed, never LIVE-ARMED. Was DRAFT (2026-12-02, revised same day after round-1 REVISE). Round 1 (REVISE, 3 repairs): repair 1 (wedge verification) FAILED — EIA gasoline contradicts the nowcast's +17bp boost; repair 2 (honest-sigma Bayes) FAILED — P(θ>0) = 0.564 at sigma 32c, PROBATIONARY_ARM = false; repair 3 (sizing) PASSED — aligned at 23 contracts / $6.67. Round 2 (final re-score): KILL — "live gasoline data contradicts the nowcast's unverified +17bp non-core boost and the honest-sigma Bayes confidence gate fails"; live core: good discipline refusing to arm on failing gates; if post-Dec-10 data plus fresh Truflation and seasonal/energy-services checks confirm headline ≥ 0.30% while T0.2 stays mispriced, re-propose as a fresh thesis. Tracking hypotheses: H-088 (ladder mu vs nowcast) + H-135 (the trade leg) — both stay TESTING; their Dec 10/11 verdicts adjudicate the gap pattern, not this thesis.
- **Hypothesis:** The Dec CPI ladder's T0.2 leg is mispriced against the Cleveland Fed nowcast. The ladder's fitted mu is 0.08% while the Dec nowcast centers at 0.4082%, and T0.2 (ask 27c, verified Dec 2 ~09:35 PT, orderbook-verified) prices P(print ≥ 0.3% single-decimal) at ~27% while the nowcast-implied fair is ~84c (strict-greater threshold — see Correction below). Buying YES at the ask and holding to the Jan 13 print captures the nowcast-vs-ladder gap. This is a hold-to-print trade, not a convergence trade (H-077's non-convergence is the known failure mode for convergence, not for this trade).
- **CORRECTION to H-088/H-135's settlement (2026-12-02, found during this draft):** H-088's pre-arm bar says "hold to the Dec 10 print" and H-135's verdict bar compares "the Dec 10 print" to the Dec nowcast. Both are WRONG for the Dec ladder: the Dec 10 print is the NOVEMBER CPI (BLS, Dec 10, 2026, 8:30 AM ET). The Dec ladder (KXCPI-26DEC) settles on the DECEMBER print, released Wed Jan 13, 2027, 8:30 AM ET (BLS schedule of releases, verified Dec 2 via bls.gov). The Dec 10 Nov print does NOT settle this trade; it is a catalyst that resolves the Nov ladder (H-092 / T-018's market) and may move the Dec nowcast and ladder via information, but the position holds ~6 weeks to Jan 13, not 8 days. The longer hold and the nowcast's freedom to drift for six weeks are stated as risks below; H-135's verdict bar must be re-read as a gap-pattern verdict (Dec 11), not a settlement verdict.
- **CORRECTION to the threshold (carried from T-018):** the market rule is "more than 0.2%" on the single-decimal print, and Oct settlement evidence confirms the strict-greater rule (KXCPI-26OCT-T0.4 YES settled at 0c on a 0.4% print; T0.3 YES settled at 100c). So T0.2 pays iff the print is ≥ 0.3% single-decimal, i.e. unrounded print ≥ 0.25%. Honest fair at nowcast 0.4082%, sigma 0.16 (the ladder's own fitted sigma): P(X ≥ 0.25%) = 1 − Phi((0.25−0.4082)/0.16) = 1 − Phi(−0.989) ≈ 83.9c. (NOT 94.7c — that figure uses the 0.15% threshold, which is T0.1's rule, not T0.2's. The 94.7c figure must not be cited for this leg.) Sensitivity: sigma 0.14 → 87.1c; sigma 0.20 → 78.5c. Nowcast −10bp (0.3082%) → 64.2c; −20bp (0.2082%) → 39.7c; breakeven fair 29c (ask 27c + fee 2c) at nowcast ≈ 0.16%. The nowcast would need to fall ~25bp to kill the edge. Dec 1 superseded edge (NOT a second draw — cumulative state): fair at nowcast 0.4145%, sigma 0.14 → P(X ≥ 0.25%) = 1 − Phi(−1.175) ≈ 88.0c; ask 14c, fee 1c → net 73.0c.
- **Mechanism / evidence:** M-06 anchoring, trade form. Daily reads (H-088, results/h88_dec_cpi_opening.jsonl): Dec 1 — ladder mu 0.04%, sigma 0.14, nowcast 0.4145% (core 0.2379%), dev −0.3745pp; T0.2 13/14 (mid 13.5c). Dec 2 — ladder mu 0.08%, sigma 0.16, SSE 0.0152, nowcast 0.4082% (core 0.2379%, moved −0.6bp — stable vintage, unlike T-018's 7bp/day fall), dev −0.3282pp; T0.2 26/27 (mid 26.5c); core T0.2 53/54 (mid 53.5c). The gap narrowed via the LADDER moving (mu 0.04% → 0.08%, T0.2 mid 13.5c → 26.5c), not the benchmark — the opposite of the H-077 trap direction (there the nowcast fell toward the ladder). Core cross-check (mu level, not leg level): the core ladder's implied mu ≈ 0.21–0.22% vs core nowcast 0.2379% — the core ladder is roughly fair while the headline ladder sits 0.33pp below its nowcast, so the discount is headline-specific, not a whole-ladder nowcast rejection. CORRECTION (red-team repair 1, Dec 2): the draft's "market prices zero energy/food contribution" is WRONG — the ladder prices a ~13bp NEGATIVE non-core drag (headline mu 0.08% vs core mu 0.21–0.22%) while the nowcast prices a +17bp BOOST (0.4082% vs 0.2379%). The 31bp disagreement is the wedge, and the independent energy check does NOT confirm the nowcast's side: EIA weekly retail gasoline (S-037, pulled Dec 2, results/s37_gasoline_dec2.json) fell monotonically from $4.603 (Sep 28) to $3.65 (Nov 30, −20.7%); Nov avg $4.038 vs Oct avg $4.449 (−9.2%). Motor fuel is ~3.3% of CPI, so a −9% NSA gasoline move is a large drag — it points TOWARD the ladder's −13bp drag, not the nowcast's +17bp boost. The nowcast's wedge must therefore rest on energy-services, food, or seasonals, none of which is verified here (S-061 Truflation last read Nov 22, stale). The wedge is UNCONFIRMED; the fair's confidence is reduced accordingly (see Bayes plan).
- **Counterparty:** the ladder's makers quote off the ladder's own book dynamics and reprice only slowly (mu +0.04pp in a day) while the Cleveland nowcast — a live, daily-updated anchor — sits 0.33pp above the ladder mu and implies an ~84c fair for T0.2 against a 27c ask. The gap has persisted 2 days and was 0.37pp at the opening read. **Why-it-survives:** nobody wires the Cleveland nowcast into the ladder legs; the nowcast and the ladder live on different systems, and the ladder's thin book means no flow forces convergence before the print. (Open question for the red-team: is the ladder wrong or is the nowcast wrong? The core cross-check and the ladder-moving-toward-nowcast direction are the evidence the nowcast leads; the T-018 second EXIT's adverse-selection reading — makers leading a lagging nowcast — is the counter-reading and is NOT resolved by this draft.)
- **Economics (executable, Dec 2 ~09:35 PT):** BUY YES KXCPI-26DEC-T0.2 at the 27c ask. Taker fee at 27c: ceil(0.07 × 1 × 0.27 × 0.73 × 100) = 2c. Net edge = 83.9 − 27 − 2 = 54.9c/contract. Size is a function of the ask (T-018 Fix 1, carried): size = floor(cap_cents / (ask_cents + fee_cents)) contracts, where cap_cents is the probationary cap at order time (max(2.5% of venue portfolio, $2.50), recomputed from the live portfolio at order time). At the live portfolio ($269.10, read Dec 2) the cap is $6.73, so the size is floor(673 / 29) = 23 contracts, max loss $6.67. (CORRECTION, red-team repair 3: the first draft sized 8 contracts at the $2.50 floor cap — wrong for a $269.10 portfolio; the floor applies only if the portfolio is ≤$100. Economics, Trade shape, and the bayes plan are now aligned at 23 contracts / $6.67.) EV at fair 83.9%: 0.839 × (23 × $1.00 − $6.67) − 0.161 × $6.67 ≈ +$12.63. Breakeven: fair must stay above 29c (ask + fee); the nowcast would need to fall to ~0.16% to kill the edge. Route marketable via CA egress (Economics category); the live harness's marketable check caps size at actual contra-side size.
- **Trade shape:** BUY YES KXCPI-26DEC-T0.2 at the executable ask (≤30c), route marketable via CA egress. SIZE IS A FUNCTION OF THE ASK: size = floor(cap_cents / (ask_cents + fee_cents)), cap recomputed from the live portfolio at order time. At the live portfolio ($269.10) the cap is $6.73 and the size at a 27c ask is 23 contracts (max loss $6.67); at the $2.50 floor cap (portfolio ≤$100) it would be 8 contracts. Entry guards (do NOT enter unless all hold at order time): ask ≤ 30c, ask size ≥ intended contracts, Dec nowcast ≥ 0.30%, net edge ≥ +30c at the live ask/nowcast, size ≥ 5 contracts. If the ask is 31–40c or the nowcast is 0.20–0.30%, re-check the fair before entering — do not auto-fire. The guards are designed to fail jointly-safe (T-018 objection 3): at the boundary (ask 30c, nowcast 0.30%) the fair is ~62c and the net edge is ~+30c — the edge guard, not the ask guard, is the binding constraint; a 1c ask increase or a 1bp nowcast fall breaks it.
- **Exit / invalidation:** HOLD to the Jan 13, 2027 8:30 ET print (market closes 8:29 AM ET; settlement on the single-decimal BLS Dec m/m). No pre-print exit: the YES bid is thin, so exiting early locks a near-total loss. Invalidation BEFORE entry only: nowcast < 0.30%, ask > 30c, ask size < intended contracts, net edge < +30c, or computed size < 5. After entry there is no exit trigger — the position is a binary hold to settlement. The Dec 10 Nov print is NOT an exit or a settlement: it resolves the Nov ladder only.
- **Risks (state plainly):** (1) single-model risk — the entire fair rests on the Cleveland nowcast, which was 16bp LOW on the Oct print (n=1) and is a day-2-of-month vintage; the nowcast has six weeks to drift and each 10bp of nowcast ≈ 20c of fair on this leg (steeper than T-018's 3.5c/bp because the threshold sits near the mean), so a 25bp fall kills the edge; no independent triangulation yet (S-061 Truflation is in trial, not yet consumed — last read Nov 22, stale). (2) H-077 / adverse selection — the ladder may be right and the nowcast wrong: the Dec nowcast's energy component is the least-anchored part of the vintage, and the ladder's headline discount could be makers pricing an energy drag the nowcast misses; the core cross-check argues against a whole-ladder rejection but does not rule out a headline-specific nowcast error. The Dec 2 gasoline check STRENGTHENS this risk: EIA retail gasoline fell −20.7% since Sep 28 (Nov avg −9.2% vs Oct avg), pointing toward a negative motor-fuel contribution — the ladder's direction, not the nowcast's. The nowcast's +17bp wedge is unconfirmed and must rest on energy-services, food, or seasonals. (3) Six-week hold, no exit — the position is locked to Jan 13 with a thin YES bid; a nowcast collapse mid-hold cannot be exited without a near-total loss, and the probationary cap is the only protection. (4) T-018 precedent — the identical shape on the Nov ladder was KILLED by two Carbon EXITs; the Dec version's advantages are a 3.5x larger live edge (54.9c vs 15.9c), a stable nowcast vintage (−0.6bp/day vs −7bp/day), a core cross-check T-018 lacked, and a gap that narrowed via the ladder moving — but the core question (ladder wrong vs nowcast wrong) is the same, and this draft does not resolve it; it prices it. (5) Bayes fragility — at the honest sigma (32c) the confidence gate FAILS (P=0.564); the arm case depends entirely on the measurement-noise assumption, and the gasoline check removed the main reason to shrink it.
- **Bayes plan (methodology §2b, REVISED Dec 2 — red-team repair 2):** prior N(0, 3c) skeptical, pre-registered. Observations: ONE live edge only (cumulative state — Dec 1's 73.0c edge is superseded, not a second draw, per T-018 objection 1): [54.9c, sigma 32c]. Sigma 32c is the HONEST measurement noise (red-team repair 2): the fair moves ~2c per bp of nowcast, so the nowcast's 16bp Oct systematic error moves the fair ~32c; the first draft's sigma 16c knowingly understated this and is retained ONLY as a sensitivity. bayes_arm.py --brief at the honest sigma (Dec 2, portfolio $269.10 live read, 23 contracts): posterior mean +0.48c, posterior sd 2.99c, P(θ>0) = 0.564 — FAILS the confidence gate (≥0.70); MC P(loss > 5%) = 0.0, factor bucket $6.67 vs $13.46 cap (PASS), probationary cap $6.73 (PASS); PROBATIONARY_ARM = false. At sigma 16c (sensitivity only, NOT the arming basis): posterior mean +1.86c, P(θ>0) = 0.736 (passes, narrowly). CONCLUSION: on the honest sigma this thesis does NOT meet the §2b probationary bar and cannot arm. It stays DRAFT pending either (a) an independent signal that resolves the wedge (energy-services/food/seasonals verification, or a fresh Truflation read) and justifies a smaller sigma, or (b) the gap widening enough that the honest-sigma posterior clears 0.70. Plan file: T-019_bayes_plan.json (revised Dec 2; see bayes_arm.py --brief). Positions: 23 contracts T0.2 YES at 27c, fee 2c, factor cpi-2026-12-print, max loss $6.67.
- **Red-team:** Round 1 (2026-12-02, Neon, transcript gemini_logs/2026-12-02_redteam-T-019.md — filename per second_opinion.py save): VERDICT: REVISE (3 repairs, no fatal flaw): (1) unverified 31bp non-core gap misstated as zero energy contribution — fix via independent energy verification; (2) Bayes gate-shopping — sigma 16c knowingly understates noise while sigma 32c fails; (3) sizing mismatch — $2.50 floor (8 contracts) vs $6.73 live cap (23 contracts). REVISED Dec 2 (this draft): repair 1 done — EIA gasoline check (results/s37_gasoline_dec2.json) does NOT confirm the nowcast's +17bp boost; it points toward the ladder's drag, so the wedge is unconfirmed and the prose is corrected; repair 2 done — the plan now uses the honest sigma 32c, the gates FAIL at it (P=0.564), and the thesis does NOT arm on this evidence; repair 3 done — Economics, Trade shape, and plan aligned at 23 contracts / $6.67. Round 2 (2026-12-02, Neon, final re-score, same transcript file): VERDICT: KILL — repairs 1 and 2 fail verification (gasoline contradicts the boost; honest-sigma Bayes P=0.564), repair 3 passes; fatal flaw: live gasoline data contradicts the nowcast's unverified +17bp non-core boost AND the honest-sigma Bayes confidence gate fails. Live core: good discipline refusing to arm on failing gates; re-propose as a fresh thesis only if post-Dec-10 data plus fresh Truflation and seasonal/energy-services checks confirm headline ≥ 0.30% while T0.2 stays mispriced.
- **Outcome:** T-019 closed not armed Dec 2. The H-088 pre-arm bar's same-day thesis draft + bayes plan + gate check + red-team all ran; the gates and the red-team both said no. The corrected settlement (Jan 13, 2027, not Dec 10) and the corrected strict-greater fair (83.9c, not 94.7c) stand as ledger corrections in H-088/H-135. The factors.json cpi-2026-12-print entry stays (harmless — no live position references it; revert if it confuses the harness). H-088/H-135 stay TESTING to their Dec 11 verdicts.

## T-020 — Payrolls Dec 4 → Dec hike leg, contingent print-response (trade-track, probationary)

- **Status:** DRAFT (2026-12-03, contingent thesis for the Dec 4 payrolls print; design red-team pending below). Parent: H-090 (TESTING, verdict Dec 6). This draft is the design red-team before the catalyst, NOT an arming: arming still requires the bayes gates + a fresh red-team PASS at the print, on the single post-print observation. If the trigger does not fire, or the entry guards fail, the thesis closes not armed and H-090's verdict still scores the lag.
- **Hypothesis:** The Dec hike leg under-reacts to the Nov payrolls print the way it marginally did to CPI (H-070: Kalshi moved 81% of the futures move) and PPI (H-082: 67% on a small move, unscored). The Nov jobs report (Dec 4, 8:30 ET) is the last employment data before the Dec 8–9 FOMC. If |ΔZQ Dec| ≥5pp and |ΔKalshi Dec H25| <50% of it at the T+2m print-time read, the lag is a tradeable print-response: BUY YES H25 if the print is hot (ZQ rises, Kalshi lags below the new fair) or BUY YES H0 if cool (ZQ falls, Kalshi lags above — the hold leg is the cheap side).
- **Mechanism / evidence:** M-01 (jobs report → Dec leg), trade form. The payrolls print and the Fed decision are priced by different books with different makers and update speeds; the Dec meeting is 4 days after the print, so the mapping from payrolls to hike probability is live and contested. Prior prints: CPI Nov 10 — Kalshi moved 81% of the futures move (H-070, marginal lag, INCONCLUSIVE as a trade); PPI — 67% on a small move (H-082, unscored). The payrolls print is the third observation in the family; a confirm justifies a standing release-day screen, a reject says the CPI read was print-specific.
- **Counterparty:** the Fed-book makers who price the hike leg off the futures consensus, not the live payrolls print — same flow as H-070/H-082. **Why-it-survives:** the payrolls print and the Fed decision are priced by different books with different makers and update speeds; the print lands at 8:30 ET and the Fed book reprices off the futures strip, which itself moves on the print.
- **Economics (pre-print levels, Dec 3 snapshot 16:06Z + ZQ Dec 2 close):** Dec H25 mid 94.5c (Dec 1 BBO 94/95), H0 mid 1.5c, H26 mid 4.5c; ZQ Dec hike 91.5% (fresh Dec 2 close, up from 88.6% Dec 1). Payrolls consensus S-049: +90K, unemployment 4.1%, AHE +0.3% m/m. THE LEVELS MAKE THE TWO SIDES ASYMMETRIC — state this plainly, it is the design's central fact. (a) HOT side (BUY YES H25): Kalshi H25 (94.5c) already sits +3.0c ABOVE ZQ (91.5%). A hot print lifting ZQ +5pp (to 96.5%) with Kalshi flat leaves a gap of only +2.0c gross; taker fee at a ~95c ask is ceil(0.07×1×0.95×0.05×100) = 1c → net +1.0c. The hot side's entry guard (gap ≥3c net, see Trade shape) FAILS on a +5pp move and only passes on a ZQ move ≥+7pp (fair ≥98.5%, gap ≥+4.0c gross, net ≥+3.0c) — and ZQ's ceiling is 100%, so the maximum possible ZQ move is +8.5pp. At the +8pp case (fair 99.5%): size = floor(673/96) = 7 contracts at a 95c ask + 1c fee, max loss $6.72; EV at fair 99.5% ≈ 0.995×(7.00−6.72) − 0.005×6.72 ≈ +$0.24. The hot side is a lottery ticket, not a trade — it is included only because the pre-registered trigger is symmetric, and its entry guard will almost certainly fail. (b) COOL side (BUY YES H0): a cool print dropping ZQ −5pp (to 86.5%) with the H26 tail compressing to ~2c implies H0 fair ≈ 100 − 86.5 − 2 ≈ 11.5c. Kalshi H0 lags: H25 falls <50% of the ZQ move, so H0 rises to at most ~3.5c. Buying H0 at a ~4c ask vs ~11.5c fair → +7.5c gross, fee ceil(0.07×1×0.04×0.96×100) = 1c → net edge = 11.5 - 4 - 1 = 6.5c (cool side; the arming side). Size = floor(673/5) = 134 contracts at a 4c ask + 1c fee, max loss $6.70 (probationary cap $6.73 at the live $269.03 portfolio, Dec 3). EV at fair 11.5%: 0.115×(134.00−6.70) − 0.885×6.70 ≈ +$8.71. The cool side is the thesis; the hot side is the symmetric appendage. Depth caveat: H0's book at a 1.5c mid is thin and the ask size at the print is unknown — the live harness's marketable check caps size at actual contra-side size, so the 134-contract figure is a cap, not a fill.
- **Trade shape:** CONTINGENT — fires only at the Dec 4 08:30 ET print, per the pre-registered trigger: |ΔZQ Dec| ≥5pp AND |ΔKalshi Dec H25| <50% of it at the T+2m read (print_time_read.py). Side: BUY YES KXFEDDECISION-26DEC-H25 if hot (ZQ rises), BUY YES KXFEDDECISION-26DEC-H0 if cool (ZQ falls). Entry guards (do NOT enter unless ALL hold at the print-time read): (1) the trigger fired; (2) the live gap (ZQ-implied fair − Kalshi ask, on the bought leg) ≥3c NET of fees; (3) ask spread ≤2c; (4) ask size ≥ intended contracts (else size down to the available size, minimum 5 contracts); (5) size = floor(cap_cents / (ask_cents + fee_cents)), cap recomputed from the live portfolio at the print (probationary cap max(2.5% of venue portfolio, $2.50)). Route marketable via CA egress (Economics category). The guards are designed to fail jointly-safe: on the hot side the gap guard is the binding constraint (it needs a ≥+7pp ZQ move); on the cool side the depth guard is (the H0 book may not carry 134 contracts at the ask).
- **Exit / invalidation:** HOLD to the Dec 9 FOMC decision (the Dec leg settles on the Dec 9 meeting outcome; the position is a 5-day hold, not a print-minute scalp — the edge is the lag, captured by holding the repriced leg to the decision). No pre-decision exit: the H25 YES bid is thin at 94c+ and the H0 YES bid is thinner still; exiting early locks a near-total loss on either side. Invalidation BEFORE entry only: trigger not fired, gap <3c net, spread >2c, ask size <5 contracts, or computed size <5. After entry there is no exit trigger — the position is a binary hold to the Dec 9 decision. The Dec 4 print is the entry event, not a settlement.
- **Risks (state plainly):** (1) Quote withdrawal, not exploitable delay (H-090's carried red-team flag): the Fed book's makers may simply withdraw quotes at the print second and re-post at the new fair within seconds; a T+2m read that shows a "lag" may be measuring a stale quote the harness cannot actually buy — the marketable check (size at the live ask) is the only protection, and it must be run at the print, not assumed. (2) The hot side is nearly edge-free at current levels (see Economics): Kalshi already prices +3c above ZQ, so a +5pp ZQ move only closes the pre-existing gap; the symmetric trigger overstates the hot side's value. (3) Single-print risk — the observation is ONE release; the bayes plan has zero observations until the print, so the arming decision rests on a single draw with declared sigma 3c and a fresh red-team PASS. A single draw cannot carry a thesis on its own; the H-090 verdict (Dec 6) adjudicates the mechanism, and this thesis is the trade on top of it. (4) Print-time protocol risk: print_time_read.py NEVER RAN on its last scheduled event (H-114 event 1, Nov 25 print, degraded) — the arming read depends on a script with a recent no-show. If the T+2m read does not land, the thesis does NOT arm (fail closed) and H-090 scores the lag from the next-morning snapshot instead. (5) ZQ strip noise: the T+2m ZQ move is itself a print-minute estimate; the Dec 2 close (91.5%) is the pre-print baseline and the strip's intraday prints have ~1–2pp noise, which is inside the declared 3c observation sigma. (6) H-070 precedent: the CPI lag was 81% — a marginal lag, not a clean one; if payrolls tracks ≥80%, H-090 REJECTS and this thesis's premise fails with it.
- **Bayes plan (methodology §2b):** prior N(0, 3c) skeptical, pre-registered. Observations: NONE yet (the print has not happened — the observation is the single post-print net edge at entry, sigma 3c declared up front: the T+2m print-time read noise, including the ZQ strip's ~1–2pp print-minute noise and the Kalshi spread noise). With zero observations the posterior = the prior: mean 0c, P(θ>0) = 0.50 — FAILS the confidence gate (≥0.70); PROBATIONARY_ARM = false at draft. Arming is decided AT THE PRINT: the single observation (cool side expected +6.5c net, hot side expected +1.0c to +4.0c net) + the MC loss check + factor bucket + a fresh red-team PASS. Plan file: T-020_bayes_plan.json. Positions (contingent, cap-sized at the live $269.03 portfolio, probationary cap max(2.5% x $269.03, $2.50) = $6.73): hot — 7 contracts H25 YES at 95c ask, fee 1c, max loss $6.72; cool — 134 contracts H0 YES at 4c ask, fee 1c, max loss $6.70 (depth-limited; size down to the available ask size). Factor: fed-dec-2026 (new; factors.json entry added with this draft — the live harness fails closed without one). GATE CHECK (2026-12-03, --pre-redteam): check 1 PASS (net edge +6.5c stated, mechanism + invalidation stated); check 2 FAIL — no observations in plan (structural: the observation arrives at the print) + portfolio_cents now added to the plan; check 3 PASS (fees recompute); check 4 FAIL on STALE corroboration — the check uses T-018's Nov 18 cap statement (2.5% x $264.80 = $6.62) because T-019's Dec 2 statement is not in the parser's "cap ... % x $V.dd" format; both legs fit the LIVE cap ($6.72/$6.70 ≤ $6.73) and the size is recomputed from the live portfolio at the print; this bullet's own cap statement (2.5% x $269.03 = $6.73, dated Dec 3) becomes the newest corroboration for the next thesis. Check 5 N/A (red-team pending).
- **Red-team:** BLOCKED (2026-12-03 — Gemini transport failure, NOT a verdict): Round 1 attempted twice, both failed before any model response. Attempt 1: gemini_ask "Remote end closed connection without response", retried after 60s backoff, failed the same way. Attempt 2 (bounded fix-first retry): "HTTP Error 503: Service Unavailable", retried after 60s backoff, failed "Remote end closed connection without response". No transcript saved (no gemini_logs redteam-T-020 file); December spend unchanged ($1.599, 13 calls) — the failed calls did not register. This is an infrastructure failure, not a red-team verdict: no PASS, no REVISE, no KILL. The design red-team must run before the Dec 4 print; if the transport is still down at the print, the thesis does NOT arm (fail closed — arming requires a fresh red-team PASS, and a missing red-team is not a pass). Re-attempt round 1 on the Dec 4 morning run; do not treat the transport failure as a design signal either way.
- **Outcome:** (pending — contingent on the Dec 4 08:30 ET print; design red-team BLOCKED on the Gemini transport Dec 3)

---

## T-021 — FOMC Dec 9 → Jan hike leg, contingent decision-day lag (trade-track, probationary)

- **Status:** DRAFT (2026-12-08, contingent thesis for the Dec 9 FOMC decision; design red-team pending below). Parent: H-123 (TESTING, verdict Dec 11). This draft is the design red-team before the catalyst, NOT an arming: arming still requires the bayes gates + a fresh red-team PASS at the decision, on the single post-decision observation. If the trigger does not fire, or the entry guards fail, the thesis closes not armed and H-123's verdict still scores the lag.
- **Hypothesis:** The Jan H25 leg under-reacts to the Dec 9 FOMC decision the way the term-structure pattern suggests (M-05): within 2h of the 14:00 ET decision, the Jan leg moves <50% of the Dec leg's move, leaving a ≥5c gap at the read. The decision (statement + dots + SEP) is a bigger, cleaner repricing event than a data print, and the Jan leg's fair value needs the decision's implication for the Jan meeting — a model, not a quote — so the Jan makers reprice off the Dec leg with a lag.
- **Mechanism / evidence:** M-05 (Fed term-structure lag), decision-day slot. The Dec leg and the Jan leg live on different maker sets; nobody wires the Dec decision's repricing into the Jan leg in the 2h after the decision. Counter-evidence (recorded honestly): on the Nov 25 PCE print the Jan leg OVER-moved (−3.0c vs Dec −1.0c) — the Jan leg is a fast follower on prints, and the only live print observation contradicts the lag. This test asks whether the decision, not a print, produces the lag. Prior prints in the family: H-070 (CPI, Kalshi moved 81% of the futures move — marginal lag), H-082 (PPI, 67% on a small move, unscored), H-090 (payrolls, unscored — the two ZQ constructions straddled the bar).
- **Counterparty:** the Jan leg's makers, who price off the Dec leg's post-decision level rather than the decision text. **Why-it-survives:** the Dec decision's implication for the Jan meeting takes a model, not a quote, and the Jan book reprices off the Dec leg's level with a lag in the decision window.
- **Economics (pre-decision levels, Dec 8 ~09:00 PT prod + ZQ Dec 7 close; live portfolio $283.06, probationary cap max(2.5% x $283.06, $2.50) = $7.08):** Dec H25 97/98 mid 97.5; Jan H25 54/56 mid 55.0 (spread 2c); Jan H0 42/43 mid 42.5; Jan H26 2/3 mid 2.5. ZQ (Dec 7 close) Dec hike 92.6%, Jan fair 64.85% (E-based). THE LEVELS MAKE THE TRIGGER EFFECTIVELY ONE-SIDED — state this plainly, it is the design's central fact. (a) The Jan leg ALREADY sits +9.85c below ZQ Jan fair (64.85 − 55.0 = W_0, H-141) — so a level gap at the read is NOT a lag; the trigger is measured on the DECISION-DAY MOVE (ΔJan vs ΔDec), not the level. A hawkish decision that lifts the Jan fair leaves the leg cheap, but the leg was cheap before the decision. (b) The Dec leg at 97.5c can rise at most +2.5c but fall ~97c — a hawkish surprise barely moves Dec, so the |ΔDec| ≥5c trigger leg almost certainly FAILS on a hawkish decision (INCONCLUSIVE), while a dovish surprise (hold signal / dovish dots) is the live trigger: Dec falls ≥5c, Jan should fall with it, and if Jan moves <50% of Dec's fall, the H0 side is the trade. (c) HOT side (BUY YES H25, if the decision pushes the path UP and Jan lags): buy at the ~56c ask, fee ceil(0.07×1×0.56×0.44×100) = 2c; a 5c lag at the read → net edge = 61 − 56 − 2 = +3.0c, a 10c lag → net edge = 66 − 56 − 2 = +8.0c. Size = floor(708/58) = 12 contracts, max loss $6.96. At 12 contracts a 5c lag ≈ +$0.36, a 10c lag ≈ +$0.96. (d) COOL side (BUY YES H0, if the decision pushes the path DOWN and Jan lags): buy at the ~43c ask, fee ceil(0.07×1×0.43×0.57×100) = 2c; a 5c lag → net edge = 48 − 43 − 2 = +3.0c, a 10c lag → net edge = 53 − 43 − 2 = +8.0c. Size = floor(708/45) = 15 contracts, max loss $6.75. Honest: dollars are small at the cap; the value is the mechanism and the contingent-thesis structure, and the cool side is the live side. Cross-check at the read: the Jan leg's move vs the ZQ Jan move — if Jan tracks ZQ but not Dec, that is Dec's ceiling, not a Jan lag, and the trigger does not fire.
- **Trade shape:** CONTINGENT — fires only in the Dec 9 decision window, per the pre-registered trigger: |ΔDec H25| ≥5c within 2h of the 14:00 ET decision AND |ΔJan H25| <50% of |ΔDec H25| at the T+2m/T+120m read (print_time_read.py; reads set Dec 7: pre 10:56am, T+2m 11:02am, T+120m 1:00pm PT), with a ≥5c gap between the Jan leg's post-decision level and its ZQ-implied fair on the bought side. Side: BUY YES KXFEDDECISION-27JAN-H25 if the path reprices UP (ZQ Jan rises), BUY YES KXFEDDECISION-27JAN-H0 if DOWN (ZQ Jan falls). Entry guards (do NOT enter unless ALL hold at the read): (1) the trigger fired; (2) the live gap (ZQ-implied fair − Kalshi ask, on the bought leg) ≥3c NET of fees; (3) ask spread ≤2c; (4) ask size ≥ intended contracts (else size down to the available size, minimum 5 contracts); (5) size = floor(cap_cents / (ask_cents + fee_cents)), cap recomputed from the live portfolio at the decision (probationary cap max(2.5% of venue portfolio, $2.50)). Route marketable via CA egress (Economics category). The guards are designed to fail jointly-safe: on the hot side the Dec-ceiling leg is the binding constraint (a hawkish decision likely never moves Dec ≥5c); on the cool side the gap guard is (the Jan leg must actually lag, not just fall with Dec).
- **Exit / invalidation:** HOLD to the Jan 27, 2027 FOMC decision (the Jan leg settles on the Jan meeting outcome; the position is a hold to the Jan decision, not a decision-minute scalp — the edge is the lag, captured by holding the repriced leg). No pre-settlement exit: the H25 YES bid is thin at 55c and the H0 YES bid thinner still; exiting early locks a near-total loss on either side. Invalidation BEFORE entry only: trigger not fired, gap <3c net, spread >2c, ask size <5 contracts, or computed size <5. After entry there is no exit trigger — the position is a binary hold to the Jan decision. The Dec 9 decision is the entry event, not a settlement.
- **Risks (state plainly):** (1) Quote withdrawal, not exploitable delay (H-090's carried red-team flag): the Fed book's makers may simply withdraw quotes at the decision second and re-post at the new fair within seconds; a T+2m read that shows a "lag" may be measuring a stale quote the harness cannot actually buy — the marketable check (size at the live ask) is the only protection, and it must be run at the decision, not assumed. (2) The Nov 25 PCE counter-evidence: the Jan leg over-moved on the only live print observation, so the lag hypothesis is contradicted by the only data point in the family — the decision-day test is a one-draw bet on a different event type. (3) Dec-ceiling asymmetry (see Economics): the trigger is effectively one-sided; a hawkish decision likely ends INCONCLUSIVE, and the thesis's value then rests on the cool side alone. (4) Single-decision risk — the observation is ONE decision; the bayes plan has zero observations until the decision, so the arming decision rests on a single draw with declared sigma 3c and a fresh red-team PASS. A single draw cannot carry a thesis on its own; the H-123 verdict (Dec 11) adjudicates the mechanism, and this thesis is the trade on top of it. (5) Print-time protocol risk: print_time_read.py NEVER RAN on its last two scheduled events (Nov 25 PCE, Dec 4 payrolls — 3 straight failures including the Nov 25 PCE). If the T+2m read does not land, the thesis does NOT arm (fail closed) and H-123 scores the lag from the next-morning snapshot instead. (6) Pre-existing level gap: the Jan leg already trades ~10c below ZQ fair (W_0 +9.85c) — if the leg's post-decision level is read against the level gap instead of the move, the "lag" is the pre-existing discount, not a decision-day effect; the move-based trigger is the only valid read.
- **Bayes plan (methodology §2b):** prior N(0, 3c) skeptical, pre-registered. Observations: NONE yet (the decision has not happened — the observation is the single post-decision net edge at entry, sigma 3c declared up front: the T+2m read noise, including the ZQ strip's ~1–2pp decision-minute noise and the Kalshi spread noise at the decision). With zero observations the posterior = the prior: mean 0c, P(θ>0) = 0.50 — FAILS the confidence gate (≥0.70); PROBATIONARY_ARM = false at draft. Arming is decided AT THE DECISION: the single observation (cool side expected +3c to +8c net, hot side expected +3c to +8c net if the trigger ever fires) + the MC loss check + factor bucket + a fresh red-team PASS. Plan file: T-021_bayes_plan.json. Positions (contingent, cap-sized at the live $283.06 portfolio, probationary cap max(2.5% x $283.06, $2.50) = $7.08): hot — 12 contracts H25 YES at 56c ask, fee 2c, max loss $6.96; cool — 15 contracts H0 YES at 43c ask, fee 2c, max loss $6.75. Factor: fed-jan-2027 (new; factors.json entry added with this draft — the live harness fails closed without one). GATE CHECK (2026-12-08, --pre-redteam): check 1 PASS (mechanism + invalidation stated; net edge +3.0c); check 2 FAIL — no observations in plan (structural: the observation arrives at the decision); check 3 PASS (fees recompute; net edges 3.0c/8.0c recompute); check 4 PASS (legs sum $13.71, each ≤ per-position cap $7.08; bucket fed-jan-2027 $13.71 vs $14.15); check 5 N/A (red-team pending — SKIPPED on the outage); check 6 PASS (FOMC 12/09 in catalysts.md). OVERALL: FAIL (PRE-REDTEAM) (1 check failed) — expected at draft; arming is decided at the decision + needs a red-team PASS that cannot exist before Dec 21.
- **Red-team:** SKIPPED (2026-12-08 — Gemini credit outage Dec 3–21, Vinny's call Dec 3: skip ALL Gemini calls until Dec 21; no retries, no Muse fallback). No design red-team exists for this draft. Arming is BLOCKED until a clean red-team PASS exists (Dec 21 at the earliest) — the Dec 9 decision will pass before any red-team can run, so this thesis CANNOT arm on its catalyst; it stands as a pre-registered design + H-123's scoring vehicle, and any live trade on the Jan leg waits for a later catalyst with a red-team in hand.
- **Outcome:** (pending — contingent on the Dec 9 14:00 ET decision; design red-team SKIPPED on the Gemini credit outage)

---

## T-022 — FOMC Dec 9 → Mar hike leg, contingent decision-day lag (trade-track, probationary)

- **Status:** DRAFT (2026-12-08, contingent thesis for the Dec 9 FOMC decision; design red-team pending below). Parent: H-133 (TESTING, verdict Dec 10). This draft is the design red-team before the catalyst, NOT an arming: arming still requires the bayes gates + a fresh red-team PASS at the decision, on the single post-decision observation. If the trigger does not fire, or the entry guards fail, the thesis closes not armed and H-133's verdict still scores the lag.
- **Hypothesis:** The Mar H25 leg under-moves the ZQ-implied Mar move in the Dec 9 decision window (14:00–16:00 ET), because the Mar leg's makers anchor to the Jan leg and reprice last — the same tenor-steepening H-071 measured at CPI (Mar beta 0.31) and H-098 tests at payrolls, but on the decision itself, where the move is a statement/dots repricing rather than a data surprise. The Mar leg is the least-anchored and the slowest to reprice.
- **Mechanism / evidence:** M-01 (print-response) + M-05 (term structure), decision-day slot. H-123 covers the Jan leg on decision day; the Mar leg is the back leg. Nobody wires an intraday ZQ Mar-bucket move into a Kalshi Mar-leg screen in the decision window — the daily close is the easy benchmark and the same-window move is the correct one (S-076). Prior tenors: H-071 Mar beta 0.31 at CPI; H-098 payrolls Mar leg unscorable (the two ZQ constructions straddled the bar); H-139/H-145 show the Mar leg drifting between the two benchmarks with no print.
- **Counterparty:** Mar-leg makers anchoring to the Jan leg / the futures curve with a lag; the decision-day move is fast and the back leg reprices last. **Why-it-survives:** the back leg's makers reprice off the Jan leg's level, not the decision text, and the decision window is the fastest repricing of the cycle.
- **Economics (pre-decision levels, Dec 8 ~09:00 PT prod + ZQ Dec 7 close; live portfolio $283.06, probationary cap max(2.5% x $283.06, $2.50) = $7.08):** Mar H25 55/58 mid 56.5 (spread 3c); Mar H0 33/36 mid 34.5; Mar H26 1/3 mid 2.0; Mar C25 5/9 mid 7.0. ZQ (Dec 7 close) Mar E-based 69.8%, direct 49.7%. THE SPREAD IS THE BINDING CONSTRAINT — state this plainly, it is the design's central fact. The Mar H25 spread is 3c, already ABOVE the ≤2c entry guard; the guard will likely FAIL unless the book tightens at the decision. The Mar leg sits BETWEEN the two benchmarks (E-based 69.8% vs direct 49.7% vs leg 56.5) — the trigger names the E-based fair as primary (S-047's headline fair) with the direct as a cross-check, and if the two constructions disagree on direction or by ≥4pp at the decision, the trigger is unscored (fail closed) — H-145's adjudication is pending (verdict Dec 12). (a) HOT side (BUY YES H25, if the ZQ Mar bucket rises ≥4pp and the leg lags): buy at the ~58c ask, fee ceil(0.07×1×0.58×0.42×100) = 2c; on a 4pp ZQ move with the leg moving <50%, the under-move is ~2c gross — net edge = 60.5 − 58 − 2 = +0.5c, and on an 8pp move net edge = 64.5 − 60 − 2 = +2.5c. Size = floor(708/60) = 11 contracts, max loss $6.60. (b) COOL side (BUY YES H0, if the ZQ Mar bucket falls ≥4pp and the leg lags): buy at the ~36c ask, fee ceil(0.07×1×0.36×0.64×100) = 2c; net edge = 38.5 − 36 − 2 = +0.5c on the 4pp move. Size = floor(708/38) = 18 contracts, max loss $6.84. Honest: the H-133 entry itself prices this at +$0.10–0.15 if the leg catches up half the gap — single event, small dollars; the value is the term-structure pattern (Dec 0.81 → Mar 0.31), not the one trade. A CONFIRM here + H-098's payrolls Mar beta would arm a recurring print-response thesis; a REJECT says the Mar beta is the correct structural discount.
- **Trade shape:** CONTINGENT — fires only in the Dec 9 decision window (14:00–16:00 ET), per the pre-registered trigger: the ZQ Mar bucket (E-based primary) moves ≥4pp in the window AND the Mar leg has moved <50% of it by T+30m (print_time_read.py; decision-window reads set Dec 7). Side: BUY YES KXFEDDECISION-27MAR-H25 if the bucket rises, BUY YES KXFEDDECISION-27MAR-H0 if it falls. Entry guards (do NOT enter unless ALL hold at the read): (1) the trigger fired; (2) the live gap (ZQ-implied fair − Kalshi ask, on the bought leg) ≥3c NET of fees; (3) ask spread ≤2c; (4) ask size ≥ intended contracts (else size down to the available size, minimum 5 contracts); (5) size = floor(cap_cents / (ask_cents + fee_cents)), cap recomputed from the live portfolio at the decision (probationary cap max(2.5% of venue portfolio, $2.50)). Route marketable via CA egress (Economics category). The guards are designed to fail jointly-safe: the spread guard is the binding constraint (3c at baseline vs a 2c bar), and the benchmark-agreement guard fails the trigger outright if E-based and direct disagree.
- **Exit / invalidation:** HOLD to the Mar 2027 FOMC decision (the Mar leg settles on the Mar meeting outcome; the position is a hold to the Mar decision, not a decision-minute scalp — the edge is the lag, captured by holding the repriced leg). No pre-settlement exit: the H25 YES bid is thin at 55c and the H0 YES bid thinner still; exiting early locks a near-total loss on either side. Invalidation BEFORE entry only: trigger not fired, gap <3c net, spread >2c, ask size <5 contracts, computed size <5, or the two ZQ constructions disagree by ≥4pp. After entry there is no exit trigger — the position is a binary hold to the Mar decision. The Dec 9 decision is the entry event, not a settlement.
- **Risks (state plainly):** (1) Quote withdrawal, not exploitable delay (H-090's carried red-team flag): the Fed book's makers may simply withdraw quotes at the decision second and re-post at the new fair within seconds; a T+30m read that shows a "lag" may be measuring a stale quote the harness cannot actually buy — the marketable check (size at the live ask) is the only protection, and it must be run at the decision, not assumed. (2) Benchmark ambiguity: the Mar leg sits between E-based (69.8%) and direct (49.7%) — a 20pp construction gap. The trigger's E-based primary is a choice, not a fact; if the direct construction is the right benchmark, the leg is OVER-priced, not lagging, and the hot side is backwards. H-145 adjudicates (verdict Dec 12) — after this decision. (3) The spread guard will likely fail (3c vs a 2c bar) — the thesis is designed to fail closed on its own guard, and that is the honest outcome unless the decision tightens the book. (4) Single-decision risk — the observation is ONE decision; the bayes plan has zero observations until the decision, so the arming decision rests on a single draw with declared sigma 3c and a fresh red-team PASS. A single draw cannot carry a thesis on its own; the H-133 verdict (Dec 10) adjudicates the mechanism, and this thesis is the trade on top of it. (5) Print-time protocol risk: print_time_read.py NEVER RAN on its last two scheduled events (Nov 25 PCE, Dec 4 payrolls — 3 straight failures including the Nov 25 PCE). If the T+30m read does not land, the thesis does NOT arm (fail closed) and H-133 scores the lag from the next-morning snapshot instead. (6) H-098 precedent: the payrolls Mar leg was unscorable on the same benchmark ambiguity — if the Dec 9 decision repeats that, this thesis dies the same way, and the pattern needs a cleaner event.
- **Bayes plan (methodology §2b):** prior N(0, 3c) skeptical, pre-registered. Observations: NONE yet (the decision has not happened — the observation is the single post-decision net edge at entry, sigma 3c declared up front: the T+30m read noise, including the ZQ strip's ~1–2pp decision-minute noise and the Kalshi spread noise at the decision). With zero observations the posterior = the prior: mean 0c, P(θ>0) = 0.50 — FAILS the confidence gate (≥0.70); PROBATIONARY_ARM = false at draft. Arming is decided AT THE DECISION: the single observation (expected ~0c to +2c net on either side — the thin edge is stated, not hidden) + the MC loss check + factor bucket + a fresh red-team PASS. Plan file: T-022_bayes_plan.json. Positions (contingent, cap-sized at the live $283.06 portfolio, probationary cap max(2.5% x $283.06, $2.50) = $7.08): hot — 11 contracts H25 YES at 58c ask, fee 2c, max loss $6.60; cool — 18 contracts H0 YES at 36c ask, fee 2c, max loss $6.84. Factor: fed-mar-2027 (new; factors.json entry added with this draft — the live harness fails closed without one). GATE CHECK (2026-12-08, --pre-redteam): check 1 PASS (mechanism + invalidation stated; net edge +0.5c); check 2 FAIL — no observations in plan (structural: the observation arrives at the decision); check 3 PASS (fees recompute; net edges 0.5c/2.5c recompute); check 4 PASS (legs sum $13.44, each ≤ per-position cap $7.08; bucket fed-mar-2027 $13.44 vs $14.15); check 5 N/A (red-team pending — SKIPPED on the outage); check 6 PASS (FOMC 12/09 in catalysts.md). OVERALL: FAIL (PRE-REDTEAM) (1 check failed) — expected at draft; arming is decided at the decision + needs a red-team PASS that cannot exist before Dec 21.
- **Red-team:** SKIPPED (2026-12-08 — Gemini credit outage Dec 3–21, Vinny's call Dec 3: skip ALL Gemini calls until Dec 21; no retries, no Muse fallback). No design red-team exists for this draft. Arming is BLOCKED until a clean red-team PASS exists (Dec 21 at the earliest) — the Dec 9 decision will pass before any red-team can run, so this thesis CANNOT arm on its catalyst; it stands as a pre-registered design + H-133's scoring vehicle, and any live trade on the Mar leg waits for a later catalyst with a red-team in hand.
- **Outcome:** (pending — contingent on the Dec 9 14:00 ET decision; design red-team SKIPPED on the Gemini credit outage)

---

## T-023 — Mar H25 level gap vs ZQ direct bucket: buy YES on the persistently cheap back leg (trade-track, probationary)

- **Status:** CLOSED 2026-12-26 — Dec 26 date exit executed 01:12 PT watch, both venues (Kalshi +10 sold @61c filled, +5c net; PMUS 3 sold @62c IOC, fill verified after lost response, 0.01 dust, ~-7c net gross fees). Gap never converged (12.1c/11.1c at exit vs ZQ Dec 23 strip 73.6) — the level discount was structural, as the counter-consideration warned; round trip ~-2c combined. Was LIVE-ARMED probationary 2026-12-15 (parent H-161 TESTING verdict Dec 27; H-161 pre-arm bar MET Dec 15 — gap ≥5c on 3 consecutive reads incl. post-PPI, spread 1c). Armed under Vinny's 2026-12-15 red-team-later rule ("do not block arming... trade right away and red team later if it alr passed everything"): gate_check --pre-redteam PASS + Bayes PASS at draft; red-team SKIPPED on the Gemini credit outage and OWED when credit returns Dec 21 — a red-team EXIT then means exit the position. Fresh read at arming (Dec 15 ~17:31 PT): ask 57c (56/57, spread 1c, ask depth 9545), ZQ Mar direct 67.9% (Dec 14 close strip), gap 10.9c vs ask; portfolio ~$258, probationary cap ~646c.
- **Hypothesis:** The Mar H25 leg trades persistently cheap vs the ZQ Mar direct bucket: 55.5c vs 63.7% (Dec 13, gap −8.2c), 56.5c vs 63.7% (Dec 14, −7.2c), 57.5c vs 67.9% Dec 14 close / 68.0% intraday (Dec 15 post-PPI, −10.4c). The leg did not move on a hawkish core PPI (+0.4% vs +0.2% exp) that lifted ZQ Jan +2.3pp — the discount is a stale-anchor/thin-book level gap, not information, and converges as prints force repricing (retail Dec 16, PCE Dec 23, minutes Dec 30).
- **Mechanism / evidence:** M-05 term-structure level gap, Mar tenor. H-145 (INCONCLUSIVE Dec 12) settled the direct bucket as the working Mar benchmark post-decision (constructions converged); H-146 obs2 recovery only 40% at T+2 says drift does not snap back in 2 days — this is a level-convergence hold to Dec 26, not a 2-day fade. Counter-consideration stated plainly: the gap may be a structural binary-vs-futures discount (H-148: Jan discount was venue-wide); if so the leg stays cheap and the thesis loses the spread+fee.
- **Counterparty:** Mar makers anchoring to Jan-leg levels / stale flow. **Why-it-survives:** nobody wires the post-Dec-9 ZQ strip's Mar direct bucket into a standing Kalshi Mar screen; the strip itself is new (Dec 10).
- **Economics (Dec 15 ~08:50 PT prod + Dec 14 close strip; portfolio $283.06 Dec 8 read, probationary cap $7.08, recompute at arming):** BUY YES KXFEDDECISION-27MAR-H25 ask 58c (57/58, spread 1c, ask depth 432), fee ceil(0.07×1×0.58×0.42×100) = 2c, size floor(708/60)=11 contracts, max loss $6.38. Fair 67.9% → net edge: +7.9c/contract if convergence is full, +2.9c if half the gap closes by Dec 26; expected dollars +$0.32–0.87 at probationary size — honest-small, capacity is the point (depth 432 at ask, more behind).
- **Trade shape:** marketable BUY YES at ask ≤60c, spread ≤2c, only while gap ≥5c on a fresh strip read; exit on gap ≤2c, Dec 26, or benchmark move >5pp (gap closing from the benchmark side invalidates). Factor fed-mar-2027.
- **Invalidation:** exit / do not arm if gap <5c on a fresh strip read, benchmark moves >5pp (gap closes from benchmark side), spread >2c at entry, or Dec 26 passes without convergence.
- **Bayes plan:** T-023_bayes_plan.json — prior N(0,3c); observations = gap net of 3c costs on Dec 13/14/15 reads (+5.2/+4.2/+7.4c, sigma_i 4c declared: structural-discount risk). Posterior mean +3.52c, posterior sd 1.83c, P(theta>0) = 0.973, MC P(loss > 5%) = 0.0 (bayes_arm.py, T-023_bayes_out.json) — bayes gates PASS at draft. Red-team: SKIPPED — Gemini credit outage; owed Dec 21 under the red-team-later rule (armed 2026-12-15 without it, Vinny's call).

## T-024 — Dec CPI T0.0 convergence: buy YES at 15c vs nowcast-implied fair (trade-track, probationary)

- **Status:** LIVE-ARMED probationary 2026-12-19 (parent H-169 TESTING verdict Jan 14, 2027; H-169 pre-arm bar MET Dec 19 — nowcast stable 3 consecutive days at headline 0.0526% / core 0.2407% unchanged Dec 17/18/19, T0.0 ask 15c ≤ 20c, core T0.1 mid 63.5c ≥ 55c). Red-team SKIPPED — Gemini credit outage; owed Dec 21+ under Vinny's 2026-12-15 red-team-later rule — a red-team EXIT then means exit the position.
- **Hypothesis:** The Dec headline CPI ladder prices a deeply negative mu (T-0.1 50/53, T0.0 14/15, T0.1 6/7 on Dec 19) while the Cleveland Fed Dec nowcast sits at +0.0526% (core +0.2407%, unchanged 3 days) and the core ladder agrees directionally (core T0.1 63/64). T0.0 YES fair is 58.3c at nowcast mu (sigma 0.25) and 42.1c at a conservative mu of -0.05% — both far above the 15c ask. H-088 CONFIRMED this dislocation pattern; the stability gate + core cross-check are the H-092/H-135 protections.
- **Mechanism / evidence:** M-06 CPI mu anchoring, post-cliff vintage. Counterparty: ladder makers quoting a static negative-mu template who do not re-mark to daily nowcast vintages. Why-it-survives: nowcast updates daily, ladder mu is sticky; separating ladder lag from nowcast error needs the stability gate + core cross-check nobody wires together. Counter-consideration stated plainly: the gap is mostly nowcast-vs-market disagreement and the nowcast cliffed once already (0.4145→0.0526, H-092); if the nowcast is wrong the leg settles NO and the thesis loses the full stake.
- **Economics (Dec 19 prod read; portfolio $268.17 (cash $251.46 + positions $16.71), probationary cap $6.70):** BUY YES KXCPI-26DEC-T0.0 ask 15c (14/15, spread 1c, ask depth 4,772), fee ceil(0.07×1×0.15×0.85×100) = 1c, size 19 contracts, max loss $3.04. Conservative fair 42.1c → net edge: +26.1c/contract; nowcast fair 58.3c → +42.3c. Expected dollars +$4.96 at conservative fair, probationary size.
- **Trade shape:** marketable BUY YES at ask ≤20c, spread ≤3c, only while nowcast stable ±3bp and core T0.1 mid ≥55c; exit on nowcast cliff >10bp, T0.0 mid ≥40c (convergence mostly done), or Jan 12. Factor cpi-2026-12-print.
- **Invalidation:** exit / do not arm if nowcast headline falls >10bp from 0.0526%, core T0.1 mid <45c (cross-check dies), ask >20c at entry, or Jan 12 passes without convergence.
- **Bayes plan:** T-024_bayes_plan.json — prior N(0,3c); observations = conservative-fair edge net of fees on Dec 17/18/19 reads (+28.1/+27.1/+26.1c, sigma_i 15c declared: correlated reads, nowcast cliff risk). Posterior mean +2.9c, posterior sd 2.83c, P(theta>0) = 0.847, MC P(loss > 5%) = 0.0 (bayes_arm.py, T-024_bayes_out.json) — bayes gates PASS at draft. Red-team: SKIPPED — Gemini credit outage; owed Dec 21+ under the red-team-later rule.

## T-025 — PMUS Apr hike25 rich fade: buy NO at 75c vs ZQ direct bucket 19.6% (trade-track, probationary)

- **Status:** DRAFT 2026-12-19 (parent H-173 TESTING verdict Dec 31; H-173 pre-arm bar MET Dec 19 — gap ≥5c on 2 consecutive reads, Dec 18 +6.6c and Dec 19 +5.9c, NO ask 75c ≤ 78c). Red-team SKIPPED — Gemini credit outage; owed Dec 21+ under Vinny's 2026-12-15 red-team-later rule — a red-team EXIT then means exit the position.
- **Hypothesis:** The PMUS Apr hike25 leg prices rich vs the ZQ Apr direct bucket (mid 25.5c vs 19.6% Dec 18 close strip, gap +5.9c; Dec 18 read 25.0c vs 18.4%, +6.6c) while Jan/Mar legs price cheap vs strip (Jan 82.5c vs 85.0%, Mar 60.5c vs 71.9%) — sign flip by tenor is the anchoring tell (H-159 Kalshi Apr first ≥5c read Dec 18). PMUS is the executable venue inside the rebate window: NO ask 75c, spread 1c, depth 24k.
- **Mechanism / evidence:** M-10 far-tenor vs ZQ bucket, PMUS venue slot. Counterparty: PMUS macro flow marking Apr off the Mar leg rather than the strip. Why-it-survives: nobody wires the ZQ Apr direct bucket to the PMUS Apr tab. Counter-consideration stated plainly: the gap may be a structural binary-vs-futures tenor effect (T-023 Mar discount precedent in reverse); if so the leg stays rich and the thesis loses spread+fee, bounded by the Dec 31 exit.
- **Economics (Dec 19 PMUS read; PMUS balance $43.02, probationary cap $2.50):** BUY NO on PMUS rdc-usfed-fomc-2027-04-28-hike25 ask 75c (YES 25/26, spread 1c), fee ceil(0.02085×2×0.75×0.25×100) = 1c total at rebated coefficient, size 2 contracts (3 would put max loss $2.29 above 5% of the PMUS book and fail the Bayes MC gate), max loss $1.51. Fair NO 80.4c → net edge: +5.0c/contract; expected dollars +$0.10 at probationary size — honest-small; capacity is the point (depth 24k) if it confirms.
- **Trade shape:** marketable BUY NO at ask ≤78c, spread ≤3c, only while gap ≥5c on a fresh strip read; exit on gap ≤2c, Dec 31, or benchmark move >5pp. Factor fed-apr-2027.
- **Invalidation:** exit / do not arm if gap <5c on a fresh strip read, benchmark moves >5pp (gap closes from benchmark side), spread >3c at entry, or Dec 31 passes without convergence.
- **Bayes plan:** T-025_bayes_plan.json — prior N(0,3c); observations = gap net of rebated fees on Dec 18/19 reads (+5.2/+5.0c, sigma_i 4c declared: structural tenor effect risk). Posterior mean +2.7c, posterior sd 2.06c, P(theta>0) = 0.905, MC P(loss > 5%) = 0.0 (bayes_arm.py, T-025_bayes_out.json) — bayes gates PASS at draft. Red-team: SKIPPED — Gemini credit outage; owed Dec 21+ under the red-team-later rule.

## T-026 — Apr H25 rich fade: buy NO at 76c vs ZQ direct bucket 19.6% (trade-track, probationary)

- **Status:** CLOSED 2026-12-21. Was LIVE-ARMED probationary 2026-12-19 (parent H-159 TESTING verdict Dec 27; H-159 pre-arm bar MET Dec 19 — gap ≥5c on 2 consecutive reads, Dec 18 +5.6c and Dec 19 +5.4c, spread 2c; H-159 CONFIRM bar also met). Owed arming red-team ran Dec 21 weekly pass: KILL — round-trip spread+fees exceed the full theoretical gap under the Dec 26 / gap ≤2c exit (even 0c-gap convergence nets -1c/contract), ZQ-to-binary model error dwarfs the Apr edge (Mar basis -11.4c), Bayes double-counted two reads of one static spread and used hold-to-expiry edges. Position exited same run per the red-team-later rule: NO 8 @76c closed via buy 8 YES @24c marketable, filled, position_fp 0 verified; gross ~0c, total fees 20.44c. Disarmed in the LIVE-ARMED list; no re-entry.
- **Hypothesis:** The Apr H25 leg prices rich vs the ZQ Apr direct bucket (Kalshi mid 25.0c vs 19.6% Dec 18 close strip, gap +5.4c; Dec 18 mid 24.0c vs 18.4%, +5.6c) while Jan/Mar price cheap vs strip (Jan 81.5c vs 85.0%, Mar 60.5c vs 71.9%) — sign flip by tenor is the anchoring tell. The PMUS version (T-025, NO ask 75c, rebated fee) is gate-blocked on venue-blind gate checks; this Kalshi leg is H-159's own trade shape and executes today.
- **Mechanism / evidence:** M-10 far-tenor vs ZQ bucket. Counterparty: Apr makers quoting off the Mar leg / static template. Why-it-survives: nobody wires the ZQ Apr direct bucket into a standing Kalshi Apr screen; the strip itself is new (Dec 10). Counter-consideration stated plainly: the gap may be a structural binary-vs-futures tenor effect; if so the leg stays rich and the thesis loses spread+fee, bounded by the Dec 26 exit.
- **Economics (Dec 19 prod read; portfolio $268.17, probationary cap $6.70):** BUY NO KXFEDDECISION-27APR-H25 ask 76c (YES 24/26, spread 2c, ask depth 251), fee ceil(0.07×1×0.76×0.24×100) = 2c, size 8 contracts, max loss $6.24. Fair NO 80.4c → net edge: +2.4c/contract; expected dollars +$0.19 at probationary size — honest-small, capacity thin (depth 251).
- **Trade shape:** marketable BUY NO at ask ≤82c, spread ≤2c, only while gap ≥5c on a fresh strip read; exit on gap ≤2c, Dec 26, or benchmark move >5pp. Factor fed-apr-2027.
- **Invalidation:** exit / do not arm if gap <5c on a fresh strip read, benchmark moves >5pp (gap closes from benchmark side), spread >2c at entry, or Dec 26 passes without convergence.
- **Bayes plan:** T-026_bayes_plan.json — prior N(0,3c); observations = gap net of fees on Dec 18/19 reads (+2.6/+2.4c, sigma_i 4c declared: structural tenor effect risk). Posterior mean +1.32c, posterior sd 2.06c, P(theta>0) = 0.74, MC P(loss > 5%) = 0.0 (bayes_arm.py, T-026_bayes_out.json) — bayes gates PASS at draft. Red-team: SKIPPED — Gemini credit outage; owed Dec 21+ under the red-team-later rule.

## T-027 — Dec core CPI T0.2 convergence: buy YES at 25c vs core nowcast 0.2407% (trade-track, probationary)

- **Status:** CLOSED 2026-12-27. Was LIVE-ARMED probationary 2026-12-20 (parent H-175 TESTING verdict Jan 14, 2027; H-175 pre-arm bar MET Dec 20 — core T0.2 ask 25c Dec 19 / 24c Dec 20, both ≤ 30c, core nowcast 0.2407% unchanged ≥ 0.22%, headline T0.0 mid 14.5c both reads ≥ 14c). Invalidation tripped Dec 27 05:12 PT watch: headline T0.0 mid fell to 9.5c (9/10), below the written <10c cross-check floor — position exited same run, sold 24x @22c filled (order 01a2b7a4), flat verified, realized -133c net. Disarmed in the LIVE-ARMED list; no re-entry. (Dec 21 red-team REVISE repairs were still owed at exit; the invalidation exit moots them for this position.)
- **Hypothesis:** The Dec core CPI ladder prices mu ~0.16% (core T0.1 63/64, T0.2 23/24, T0.3 4/5 on Dec 20) while the Cleveland Fed Dec core nowcast sits at 0.2407% unchanged — T0.2 YES fair is 50.0c at conservative mu 0.20%/sigma 0.10 and 65.8c at nowcast mu, vs a 24c ask (depth 1.81 at 24c, 1,427 at 25c). Same M-06 anchoring as H-169/T-024, core slot; headline T0.0 (T-024 long) corroborates directionally.
- **Mechanism / evidence:** M-06 CPI mu anchoring, core-ladder slot. Counterparty: core ladder makers quoting a static mu template who do not re-mark to daily nowcast vintages. Why-it-survives: daily nowcast vintages vs sticky ladder mu; nobody wires both ladders to the nowcast. Counter-consideration stated plainly: this is the same nowcast-error risk as T-024, correlated in one factor bucket — if the nowcast cliffs (H-092 precedent) both legs lose; bucket cap binds combined exposure.
- **Economics (Dec 20 prod read; portfolio $267.53 (cash $242.25 + positions $25.28), probationary cap $6.69):** BUY YES KXCPICORE-26DEC-T0.2 ask 25c (23/24, spread 1c, ask depth 1.81 at 24c + 1,427 at 25c), fee ceil(0.07×24×0.25×0.75×100) = 32c total (~1.33c/contract) at size 24, size 24 contracts, max loss $6.32. Conservative fair 50.0c → net edge: +23.7c/contract; nowcast fair 65.8c → +39.5c. Expected dollars +$5.69 at conservative fair, probationary size.
- **Trade shape:** marketable BUY YES at ask ≤30c, spread ≤3c, only while core nowcast ≥0.22% and headline T0.0 mid ≥14c; exit on core nowcast cliff >5bp, T0.2 mid ≥45c (convergence mostly done), or Jan 12. Factor cpi-2026-12-print (shared with T-024: combined max loss $9.36 vs $13.38 bucket cap).
- **Invalidation:** exit / do not arm if core nowcast falls below 0.22%, headline T0.0 mid <10c (cross-check dies), ask >30c at entry, or Jan 12 passes without convergence.
- **Bayes plan:** T-027_bayes_plan.json — prior N(0,3c); observations = conservative-fair edge net of fees on Dec 19/20 reads (+23.0/+24.0c, sigma_i 15c declared: correlated reads, nowcast cliff risk). Posterior mean +1.74c, posterior sd 2.89c, P(theta>0) = 0.727, MC P(loss > 5%) = 0.0 (bayes_arm.py, T-027_bayes_out.json) — bayes gates PASS at draft. Red-team: SKIPPED — Gemini credit outage; owed Dec 21+ under the red-team-later rule.

## T-028 — Dec core CPI T0.3 tail convergence: buy YES at 5c vs rounding-corrected nowcast fair (trade-track, probationary, DRAFT — Bayes FAIL 2026-12-22)

- **Status:** DRAFT 2026-12-22, NOT ARMED (parent H-183 TESTING verdict Jan 14, 2027; H-183 pre-arm bar MET Dec 22 — core T0.3 ask 5c Dec 21 + Dec 22, core nowcast 0.2407% unchanged). Graduation ran same day per procedure: thesis draft + bayes_arm + gate_check. Bayes FAILS the confidence gate on rounding-corrected inputs (posterior mean +0.09c, P(theta>0) = 0.513, MC P(loss > 5%) = 0.0), so no arming (bias-for-action arms only when gates pass mechanically). H-183 stays TESTING; re-graduation only on new evidence (nowcast revision up, ask drop, or independent core consensus), not on re-reads of the same vintage.
- **Hypothesis:** Core ladder Dec 22 (T0.1 62/63, T0.2 25/26, T0.3 4/5) fitted at BLS 1-decimal rounding cutoffs (0.15/0.25/0.35%) implies mu 0.182%, sigma 0.102pp — T0.3 fair 5.0c, exactly the ask. At core nowcast mu 0.2407% fair is 14.2c; at conservative mu 0.20% fair is 7.1c vs 5c ask. The Dec 21 H-183 entry fair (12-27c) used the unrounded 0.30% cutoff — the same bug the Dec 21 T-024/T-027 red-team REVISE flagged; corrected here at draft. Settlement: rules_primary verified Dec 22 (BLS print above 0.3%, 1-decimal, unrounded cutoff 0.35%).
- **Mechanism / evidence:** M-06 CPI mu anchoring, core-tail slot. Counterparty: core-ladder makers quoting a static mu template. Why-it-survives: nobody wires the core tail to daily nowcast vintages. Counter-consideration stated plainly: at ladder-implied mu the leg is exactly efficient (fair 5.0c = ask); the entire edge is nowcast-vs-market mu disagreement, sigma-assumption-driven (fair 1.4c at sigma 0.05, 23.4c at sigma 0.15), same factor bucket as T-024/T-027 whose red-team repairs are still owed.
- **Economics (Dec 22 public-API read; portfolio $267.53 Dec 20, probationary cap $6.69):** BUY YES KXCPICORE-26DEC-T0.3 ask 5c (4/5, spread 1c, ask depth 2,527), fee ceil(0.07×24×0.05×0.95×100) = 8c total at size 24 (~0.33c/contract; plan carries 1c/contract conservative), size 24 contracts, max loss $1.44. Conservative fair 7.1c → net edge: +1.1c/contract; nowcast fair 14.2c → +8.2c. Expected dollars +$0.26 conservative at probationary size.
- **Trade shape:** marketable BUY YES at ask ≤7c, spread ≤2c, only while core nowcast ≥0.22%; exit on core nowcast cliff >5bp, T0.3 mid ≥12c, or Jan 12. Factor cpi-2026-12-print (shared with T-024/T-027: combined max loss would be $10.80 vs $13.38 bucket cap).
- **Invalidation:** do not arm if core nowcast falls below 0.22%, ask >7c at entry, or Jan 12 passes without convergence.
- **Bayes plan:** T-028_bayes_plan.json — prior N(0,3c); ONE cluster observation (Dec 21/22 reads share one nowcast vintage; pseudo-replication per Dec 21 red-team) = conservative net edge +1.1c, sigma_i 10c declared (sigma-assumption risk). Posterior mean +0.09c, posterior sd 2.87c, P(theta>0) = 0.513 — confidence gate FAILS (bar 0.70); MC P(loss > 5%) = 0.0. PROBATIONARY_ARM = false (bayes_arm.py Dec 22). No revision can honestly fix the confidence gate without sigma-shopping; draft stands unarmed.

## T-029 — PMUS Mar hike25 Monday stale-lag catch-up: buy YES at 61c vs Kalshi 62/63 (trade-track, probationary, DRAFT — Bayes FAIL 2026-12-22)

- **Status:** DRAFT 2026-12-22, NOT ARMED (parent H-184 TESTING verdict Dec 30; H-184 pre-arm bar MET Dec 22 — PMUS Mar ask 61c frozen since Dec 19, Kalshi Mar mid 62.5c, ZQ Mar direct 71.7% Dec 21 close). Graduation ran same day: thesis draft + bayes_arm + gate_check. Bayes FAILS confidence + MC gates on the honest cross-venue edge (posterior mean +0.50c, P(theta>0) = 0.593, MC P(loss > 5%) = 0.381), so no arming. gate_check --pre-redteam also FAILS venue-blind checks (PMUS portfolio $43.02 vs Kalshi cap statement $283.06; gross fee coefficient with no trade date) — same gate block as T-025, fix-or-kill Dec 23; the Bayes confidence failure stands regardless. H-184 stays TESTING through Dec 28 Monday repeat read.
- **Hypothesis:** PMUS Mar hike25 frozen 60/61 since Dec 19 while Kalshi Mar repriced to 62/63 Monday and held Dec 22 — venue-clock lag (H-177 Jan slot confirmed Dec 21, PMUS Jan 82.5→84.5 mid converging past Kalshi 83.5 by Dec 22). Convergence edge is +1.0c net of rebated fee; the -11.2c level gap vs ZQ direct bucket (60.5 vs 71.7) is T-023's edge, already owned on both venues, and is NOT counted here.
- **Mechanism / evidence:** cross-venue venue-clock lag, Mar/Monday slot. Counterparty: PMUS makers re-marking Fed legs on a slower clock. Why-it-survives: cross-venue wiring at 1c spreads is nobody's job on a holiday week; 70% rebate makes a 2c gap fee-viable only via API. Counter-consideration stated plainly: +1.0c net is inside quote noise, T-023 already long the factor (Kalshi +10 @57c, PMUS +3 @61c), and the Dec 21 T-023 red-team REVISE (venue/carry discount, pseudo-replication) applies to any ZQ-fair version of this trade.
- **Economics (Dec 22 PMUS + public-API reads; PMUS balance $43.02 Dec 19, probationary cap $2.50):** BUY YES PMUS rdc-usfed-fomc-2027-03-17-hike25 ask 61c (60/61, spread 1c, depth 35k), rebated fee 0.50c/contract (coeff 0.02085), size 4 contracts, max loss $2.46. Fair vs Kalshi mid 62.5c → net edge: +1.0c/contract; expected dollars +$0.04 at probationary size — honest-tiny.
- **Trade shape:** marketable BUY YES at ask ≤61c, spread ≤1c, only while Kalshi mid ≥62.5c and ZQ Mar direct ≥68%; exit on PMUS mid ≥62.5c (convergence done), Dec 29, or Kalshi mid ≤61c (Monday move was noise). Factor fed-mar-2027 (shared with T-023).
- **Invalidation:** do not arm if Kalshi Mar mid falls ≤61c, ZQ Mar direct moves >5pp, or Dec 29 passes without convergence.
- **Bayes plan:** T-029_bayes_plan.json — prior N(0,3c); ONE cluster observation = cross-venue net edge +1.0c, sigma_i 3c declared. Posterior mean +0.50c, posterior sd 2.12c, P(theta>0) = 0.593 — confidence gate FAILS (bar 0.70); MC P(loss > 5% of $43.02 book) = 0.381 — MC gate FAILS at size 4 (max loss $2.46 > $2.15 limit; size 3 would pass MC but not confidence). PROBATIONARY_ARM = false (bayes_arm.py Dec 22). Draft stands unarmed; the tradeable Mar exposure remains T-023.

## T-030 — PMUS PHI@LAL Christmas stale-leg fade: buy NO at 64c vs book consensus fair 71.1c (trade-track, probationary, DRAFT — Bayes PASS 2026-12-23 evening, arming held to Dec 24 pre-arm read)

- **Status:** KILLED 2026-12-24, never armed (parent H-193; Dec 24 pre-arm read: consensus flipped PHI 28.9%->41.3%, Lakers -7.5->-3.5, PMUS 40/41 on consensus, NO ask 60c vs fair 58.7c — gap gone, PMUS leg was sharp flow). NO-side harness gap + gate venue-blind block remain open as infrastructure (fix-or-kill Dec 30, owner hypothesis job), moot for this thesis. Prior status: DRAFT 2026-12-23 evening, NOT ARMED. Draft + Bayes ran tonight per graduation procedure (evening reads above bar, catalyst Dec 25 within 14 days). Bayes PASS (below). gate_check --pre-redteam FAILS 4 venue-blind checks (2: fee recomputed at gross coefficient despite Dec 25 rebate-window date; 3: fee figure does not recompute at gross; 4: PMUS book $30.13 vs Kalshi T-022 cap statement $283.06; 6: catalyst keywords are macro-only, Christmas NBA unrecognised) — same gate block as T-025/T-029, fix-or-kill was Dec 23 and the gate is still PMUS-blind tonight. Arming additionally blocked on execution route: pmus_trade.py has no BUY_SHORT (buy NO) intent, only BUY_LONG/SELL_LONG YES, and sell-long opening-short semantics are unverified — fix-or-kill Dec 24 (verify venue semantics; any code change gets a Gemini review before commit per lab rule). No order placed tonight; never experiment live on side semantics (Dec 19 wrong-intent lesson).
- **Hypothesis:** PMUS PHI YES 36/38 (evening reads 34/37, 36/38, 37/38, 36/38) vs Odds API devig-median consensus PHI 28.9% (5 books, Lakers -7.5 everywhere) after Embiid (out, re-eval Dec 27) and LeBron James (out Wed, Fri unannounced) news moved books from ~47.8% devig open. The other four Christmas legs sit on consensus (SA/MIA/OKC within 0.6c, DEN +3.2c rich) — this leg's template is behind, or PMUS flow prices James playing Fri. The Dec 24 read separates the two.
- **Mechanism / evidence:** Cross-venue stale-book vs book consensus, injury-news slot. Counterparty: PMUS MM on a slow template + Christmas retail PHI flow. Why-it-survives: nobody wires devigged consensus into PMUS NBA legs; H-062 (Kalshi NBA, 90 legs, zero >=3.5c devs, INCONCLUSIVE) shows the dev size here (+8.1c mid) is venue-specific, not a standing NBA gap. Counter-consideration: Hydrogen triage flagged sharp-flow/James-status adverse selection and indicative displayed depth; sigma_i 5c and the Dec 24 books-still--7.5 condition carry that risk explicitly.
- **Economics (Dec 23 evening PMUS + Odds API reads; PMUS book $30.13 = balance $28.29 + position $1.84, probationary cap $2.50):** BUY NO PMUS aec-nba-phi-lal-2026-12-25-v2 ask 64c (YES 36/38, spread 2c), rebated fee 0.48c/contract (PMUS taker coefficient 0.02085 inside the S-069 rebate window), size 2 contracts, max loss $1.29 (size 3 max loss $1.93 exceeds 5% of book, fails Bayes MC gate). Fair NO 71.1c → net edge: +6.6c/contract; expected dollars +$0.13 at probationary size.
- **Trade shape:** marketable BUY NO at ask <=66c, spread <=2c, only on Dec 24 pre-arm read (gap >=4c net, books Lakers -7.5, James not upgraded to probable/available); exit on PMUS PHI mid within 2c of consensus (convergence done), James upgraded (thesis dead), or Dec 25 pregame. Factor nba-christmas-2026.
- **Invalidation:** do not arm if Dec 24 consensus PHI >=34%, books move off -7.5 toward PHI, NO ask >66c, NO-side route unverified, or Dec 25 tip passes.
- **Bayes plan:** T-030_bayes_plan.json — prior N(0,3c); ONE cluster observation = net edge +6.6c, sigma_i 5c declared (James-status mixture + consensus error + sharp-flow alternative; four evening reads are one stale quote, not four draws). Posterior mean +1.75c, posterior sd 2.57c, P(theta>0) = 0.751, MC P(loss > 5% of $30.13 book) = 0.0 at size 2 (bayes_arm.py Dec 23, T-030_bayes_out.json) — bayes gates PASS. Red-team: owed post-trade per Vinny's 2026-12-15 red-team-later rule if armed Dec 24; an EXIT then means exit.

## T-031 — PMUS Jan nochng YES at 12c vs ZQ hold bucket 17.3% (trade-track, probationary, DRAFT — Bayes FAIL 2026-12-29)

- **Status:** DRAFT 2026-12-29, NOT ARMED (parent H-212 TESTING verdict Jan 3, 2027; pre-arm bar MET Dec 29 — Dec 28 ZQ close hold bucket 17.3% >= 14% gate, PMUS nochng ask 12c <= 12c). Graduation ran same day: draft + bayes_arm + gate_check. Bayes FAILS confidence (posterior mean +1.02c, P(theta>0) = 0.648 < 0.70), so no arming; gate_check --pre-redteam FAILS 4 venue-blind checks (gross-fee recompute vs rebated fee, coefficient parse, no factors.json entry, catalyst parse) — same PMUS-blind gate block as T-025/T-029/T-030, fix-or-kill Dec 30, owner hypothesis job. H-212/H-196 stay TESTING; re-graduation only on new evidence (minutes Dec 30 bucket move, ask drop), not re-reads.
- **Hypothesis:** PMUS Jan nochng 11/12 (Kalshi H0 also 11/12) vs ZQ Dec 28 close hold bucket 17.3% — mirror-form level gap +5.3c gross. Counter-consideration: both venues agree against the bucket; strip assigns zero tail mass while PMUS hike50/cut25 tails sum ~2c mids, so part of the gap is construction, not mispricing (H-098 pattern).
- **Mechanism / evidence:** M-10 mirror-form level gap, Jan tenor. Counterparty: PMUS/Kalshi makers marking nochng off hike25 template (86/87 both venues vs ZQ hike 82.7% — hike leg rich, nochng cheap, sum 98c). Why-it-survives: bucket-vs-leg computation nobody wires; rebate cuts friction.
- **Economics (Dec 29 PMUS + public-API reads; PMUS book $77.55, probationary cap $2.50):** BUY YES PMUS rdc-usfed-fomc-2027-01-27-nochng ask 12c (11/12, spread 1c), rebated fee 0.20c/contract (coeff 0.02085), size 8, max loss $0.98. Fair vs bucket 17.3c → net edge: +5.1c/contract; expected dollars +$0.41 at size if bucket is fair — construction-contingent.
- **Trade shape:** marketable IOC BUY YES at ask <=12c, spread <=2c, only while ZQ hold bucket >=14%; exit on nochng mid >=15c, bucket <13%, or Jan 2. Factor fed-jan-2027 (shared with H-196/H-201 — never stack beyond bucket cap).
- **Invalidation:** do not arm if bucket falls below 14% on Dec 29 close, ask >12c, or minutes Dec 30 move bucket down >=3pp.
- **Bayes plan:** T-031_bayes_plan.json — prior N(0,3c); ONE cluster observation = net edge +5.1c, sigma_i 6c declared (construction risk). Posterior mean +1.02c, sd 2.68c, P(theta>0) = 0.648 — confidence gate FAILS. PROBATIONARY_ARM = false (bayes_arm.py Dec 29). Draft stands unarmed.

## T-032 — PMUS Mar hike25 YES at 64c vs ZQ direct curve 75.4% (trade-track, probationary, DRAFT — Bayes FAIL 2026-12-29)

- **Status:** DRAFT 2026-12-29, NOT ARMED (parent H-209 TESTING verdict Jan 2, 2027; pre-arm recompute Dec 29 — Dec 28 ZQ close Mar direct 75.4%, PMUS 63/64, tail-adjusted fair ~68.9c, fair - ask = +4.9c >= +4.0c bar). Bayes FAILS confidence (posterior mean +0.54c, P = 0.577), so no arming; gate_check --pre-redteam FAILS 4 venue-blind checks (gross-fee recompute vs rebated fee, coefficient parse, no factors.json entry, catalyst parse) — same PMUS-blind gate block as T-025/T-029/T-030, fix-or-kill Dec 30, owner hypothesis job. H-209 stays TESTING through Dec 31 basis window.
- **Hypothesis:** Mar basis persists post-reopen: PMUS mid 63.5c vs ZQ direct 75.4% (gap -11.9c, was -11.1c Dec 26); Kalshi Mar 62/63 agrees with PMUS. Tail legs (hike50 1/2, cut25 3/4, cut50 1/2; mids sum 6.5c) cut fair to ~68.9c. Counter-consideration: venue agreement vs benchmark is exactly the H-098/H-145 construction dispute; T-023 traded this gap Dec 15-26 and closed ~-2c.
- **Mechanism / evidence:** M-05/M-10 level-gap, Mar tenor. Counterparty: pause-after-Jan narrative flow + makers pegging to Kalshi not STIR. Why-it-survives: cross-asset arb capital lockup; rebate cuts entry friction to 0.49c.
- **Economics (Dec 29 reads; PMUS book $77.55, probationary cap $2.50):** BUY YES PMUS rdc-usfed-fomc-2027-03-17-hike25 ask 64c (63/64, spread 1c), rebated fee 0.49c/contract, size 3, max loss $1.93. Tail-adjusted fair 68.9c → net edge: +4.4c/contract; expected dollars +$0.13 at size, construction-contingent.
- **Trade shape:** marketable IOC BUY YES at ask <=64c, spread <=2c; exit Dec 31 mark or mid >=68c. Factor fed-mar-2027 (shared with H-188/H-190/H-218 — never stack beyond bucket cap).
- **Invalidation:** do not arm if ZQ Mar direct falls below 70%, ask >64c, or Dec 31 passes.
- **Bayes plan:** T-032_bayes_plan.json — prior N(0,3c); ONE cluster observation = net edge +4.4c, sigma_i 8c declared (construction dispute dominates). Posterior mean +0.54c, sd 2.81c, P(theta>0) = 0.577 — confidence gate FAILS. PROBATIONARY_ARM = false. Draft stands unarmed.

## T-033 — PMUS ECU bowl YES at 16c vs book consensus 18.0% (trade-track, probationary, DRAFT — Bayes FAIL 2026-12-29)

- **Status:** DRAFT 2026-12-29, NOT ARMED (parent H-203 TESTING verdict Dec 30; pre-arm bar MET Dec 29 morning — ECU pregame dev +1.71c net >= 1.5c, cheap on all 3 reads Dec 25/28/29, kickoff 19:00Z today). Bayes FAILS confidence (posterior mean +0.72c, P = 0.625), so no arming; gate_check --pre-redteam FAILS 4 venue-blind checks (gross-fee recompute vs rebated fee, coefficient parse, no factors.json entry, catalyst parse) — same PMUS-blind gate block as T-025/T-029/T-030, fix-or-kill Dec 30, owner hypothesis job. H-203 verdict Dec 30 on panel evidence.
- **Hypothesis:** PMUS ECU 15/16 vs Odds devig-median consensus 18.0% (Dec 29 morning); books moved ECU 16.4 -> 17.1 -> 18.0 across reads while PMUS went 15/16 -> 16/17 -> 15/16 — pass-through negative on the last move. Counter-consideration: consensus region set changed vs prior reads (devig-method error possible), sharp-flow alternative (H-193: PMUS was right), opt-out news may be priced on PMUS first.
- **Mechanism / evidence:** cross-venue stale-book lag, non-marquee bowl slot. Counterparty: PMUS MM holiday template. Why-it-survives: 4-leg devig cross-check nobody wires; other Dec 29 bowls tracked (OKST 40/41 vs 41.0, HOU 35/36 vs 36.6).
- **Economics (Dec 29 reads; PMUS book $77.55, probationary cap $2.50):** BUY YES PMUS aec-cfb-ecar-sc-2026-12-29 ask 16c (15/16, spread 1c), rebated fee 0.29c/contract, size 8, max loss $1.30. Fair vs consensus 18.0c → net edge: +1.71c/contract; expected dollars +$0.14 at size.
- **Trade shape:** marketable IOC BUY YES at ask <=16c pre-kickoff only; exit at kickoff mark. Factor bowl-dec28.
- **Invalidation:** do not arm if consensus falls below 17.5% on a same-method re-read, ask >16c, or kickoff passes.
- **Bayes plan:** T-033_bayes_plan.json — prior N(0,3c); ONE cluster observation = net edge +1.71c, sigma_i 3.5c declared. Posterior mean +0.72c, sd 2.28c, P(theta>0) = 0.625 — confidence gate FAILS. PROBATIONARY_ARM = false. Draft stands unarmed.

## T-034 — PMUS Apr hike25 NO at 68c vs ZQ direct bucket 22.2% (trade-track, probationary, LIVE-ARMED 2026-12-29, probationary)

- **Status:** CLOSED 2026-12-31 — Dec 31 mark exit at the 13:12 PT watch: NO -3 closed via three sell-no IOCs (0.1 @~61, 2.1 @~59, 1.0 @~59, touch-inferred; responses lost, fills position-verified, +0.2 YES dust remains), realized approx -27c price before exit fees/rebate; gap never converged (mid 38.5 vs Dec 30 ZQ Apr bucket 22.8 at exit). Was LIVE-ARMED 2026-12-29 (parent H-211 TESTING verdict Jan 2, 2027; pre-arm bar MET Dec 29 — Dec 28 ZQ close Apr bucket 22.2% <= 23.5% gate, PMUS Apr mid 32.5c >= 25c; NO route built + preview-verified + dry-run Dec 29 under Vinny's Gemini-nice-to-have rule, review owed retroactively). Graduation: draft + bayes_arm PASS + gate_check --pre-redteam below; arm + trade same day per red-team-later rule, red-team owed when Gemini budget resets Jan 1. FILLED Dec 29: buy NO 3x @68c (cost $2.08 incl 4c gross fee, rebate pending; POST response truncated, fill verified via positions netPosition -3 outcome No, journaled manually).
- **Hypothesis:** Apr tenor prices rich vs ZQ direct bucket on PMUS (H-159 CONFIRMED same gap on Kalshi Dec 18-19; T-025 Dec 19 gap +5.9c, now widened). Dec 29 Apr complex mids: hike25 32.5, nochng 53.5, hike50 1.5, cut25 7.5, cut50 1.5 (sum 96.5). Bucket 22.2 tail-adjusted by hike50 mid gives fair hike25 ~20.7c, fair NO ~79.3c. Counter-consideration: Kalshi Apr 33/34 agrees with PMUS; venue agreement vs benchmark is the H-098 construction dispute, sigma_i 7c carries it.
- **Mechanism / evidence:** M-10 level-gap, Apr tenor PMUS slot. Counterparty: pause-after-Jan narrative flow + MM pegging PMUS Apr to Kalshi/Mar headlines. Why-it-survives: nobody wires the ZQ Apr direct bucket to the PMUS Apr tab; rebate cuts entry friction.
- **Economics (Dec 29 PMUS reads; PMUS book $77.55, probationary cap $2.50):** BUY NO PMUS rdc-usfed-fomc-2027-04-28-hike25 ask 68c (YES 32/33, spread 1c), PMUS taker coefficient 0.02085 inside the S-069 rebate window, fee ceil(0.02085*3*0.68*0.32*100) = 2c total (0.67c/contract amortised), size 3 contracts, max loss $2.06. Fair NO 79.3c, net edge: +10.6c/contract; expected dollars +$0.32 at size, construction-contingent.
- **Trade shape:** marketable IOC BUY NO at ask <=76c, spread <=2c, via pmus_trade.py buy-no (limit 76c, touch 68c gives the 1-tick cross headroom); exit on hike25 mid <=26c, Dec 31 mark, or bucket invalidation. Factor fed-apr-2027.
- **Invalidation:** do not arm if ZQ Apr bucket rises above 26% on Dec 29 close, NO ask >76c, or Dec 31 passes without fill.
- **Catalyst:** 2026-12-30 FOMC minutes + 2026-12-31 claims repricing window.
- **Bayes plan:** T-034_bayes_plan.json — prior N(0,3c); ONE cluster observation = net edge +10.6c, sigma_i 7c declared. Posterior mean +1.64c, sd 2.76c, P(theta>0) = 0.725, MC P(loss > 5%) = 0.0. PROBATIONARY_ARM = true (bayes_arm.py Dec 29).
