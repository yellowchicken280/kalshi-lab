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
