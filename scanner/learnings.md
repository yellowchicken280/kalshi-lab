# Learnings Journal

Distilled lessons from dead hypotheses (REJECTED / INCONCLUSIVE / STALE).
The ledger (`hypotheses.md`) holds the full numbers; this file holds what
they taught us. Updated whenever a hypothesis gets a verdict. Read this
before drafting new candidates — it is the "don't repeat this" list.

## Meta

- **A rejected hypothesis is a win; it cost measurement, not money.**
  (H-007). The verdict bar doing its job is the system working.
- **Attention is overrated as a mechanism.** Two attention-based hypotheses
  died cleanly: H-007 (primetime games track consensus no tighter than
  Sunday slate, 0.05c vs ≥1c predicted) and H-008 (CPI-week spreads flat
  at 1.0c into the print, no tightening). "More eyeballs → tighter prices"
  has a 0-2 record. New attention hypotheses need a sharper mechanism than
  "people are watching."
- **Check venue demographics before drafting behavioral mechanisms
  (2026-10-20).** Kalshi is a US-persons-only CFTC venue — there is no
  Chinese retail to exhibit "home-nation bias" toward Chinese tennis
  players (killed Candidate C at triage, 1/5 plausibility). Any mechanism
  that leans on WHO is on the other side of the trade must name a
  population that can actually open a Kalshi account.
- **Thin books are the perennial caveat.** H-005's fits were noisy on
  4–6/14 two-sided legs. If the book is thin, say so in the verdict and
  discount accordingly — but a clean directional miss still kills.
- **Graduation orphan (2026-10-28, SPR-003 post-mortem).** The Oct 28
  deadline missed with zero new theses armed, not because no candidate
  passed, but because no job owned graduation: the hypothesis cron
  only updates the ledger and drafts new candidates, and the 2h watch
  only trades theses already LIVE-ARMED. H-042 passed the probationary
  numeric gates on 2 observations (posterior mean 3.21c gross, 2.39c
  net of a ~1c fee, P(theta>0) 0.99 / 0.97) and no thesis draft, plan,
  or red-team was ever run. Constrains: a passing panel now triggers
  a same-day thesis draft + bayes_arm plan + Argon red-team, and a
  passing panel with no draft is reported as a process defect.
  Companion lessons from the same miss: a benchmark broken for 9 days
  (FedWatch, Oct 19-28) with a fallback that was only a memo note is
  a process failure, not bad luck — fallback builds are now
  triggered at 3 consecutive failures and due within 48 hours; and
  triage winners that are not trade-shaped (H-046 validation gate,
  H-047 fee-marginal speed test) cannot become trades no matter how
  well they confirm, so trade-shaped drafting and triage reweighting
  are now in methodology §1.
- **Hard windows (2026-10-29, Vinny).** Every TESTING entry now carries
  a hard window end date in its Status line, and at window close the
  next run must give a verdict or move it to STALE, with a learnings
  entry — no silent extensions. Cleanup that forced this: H-010
  (INCONCLUSIVE, thin-book kink unworkable: 4 fit reads, mean
  -0.23c, kink not computable on 16 of 22 days), H-011 (REJECTED by
  its own bar: 14 rows, mean vol diff -0.003 pts vs predicted
  >= +0.3, no BTC vol premium), H-033 (INCONCLUSIVE, benchmark
  dead: FedWatch December leg never arrived, overreaction metric
  uncomputable). Constrains: a future proposal without a hard
  window end date, a verdict bar, and a sample size does not enter
  TESTING; it stays a pitch, not a test. Remaining TESTING
  windows as of Oct 29: Nov 2 cluster (Senate/House), Nov 3
  (H-044), Nov 4 verdicts (H-003 schedule-or-STALE, H-004),
  Nov 8 (H-001 verdict-or-STALE), Nov 9 (H-045), Nov 10-11
  (H-046).
- **Viability before collection (Vinny, 2026-10-21).** The lab drifted
  toward proposing anything with a plausible dislocation story and letting
  a week of collection sort it out — churn, not iteration. The market is
  efficient until proven otherwise; an apparent gap is presumed our model
  error. Candidates now carry Counterparty / Why-it-survives / Economics
  lines at drafting and die there if they can't (methodology §1). Pace
  comes from dated sprints with deliverables (SPR-002), not from lowering
  the evidence bar for real money.

## Pricing

- **Cross-venue agreement is the default on liquid books (H-030/H-032, 2026-10-29).** Kalshi and PMUS hold legs (mean |dev| 0.44c, n=9) and WS series legs (0.25c, n=4) track to the cent on post-game/decision mornings. A cross-venue gap claim needs an illiquidity, timing, or settlement reason — "different venues" alone predicts agreement, not a gap.

- **No lottery premium on CPI tails (H-005, REJECTED 2026-10-14).** Both
  tails traded *below* the interior-implied normal CDF (−0.40c high,
  −1.21c low). Retail does not overpay inflation lottery tickets, at
  least not on the CPI ladder. Note the tension with H-026 (Senate tails):
  if Senate tails also print flat/negative, the "retail loves lottery
  tickets" story is probably wrong everywhere on Kalshi, not just CPI.
  RESOLVED 2026-11-02: H-026 REJECTED — Senate tails also printed
  flat/negative (B45 mean premium −3.34c, A57 −0.64c, n=16). The
  lottery-premium story is dead venue-wide; longshot bias is not the
  mechanism on Kalshi's thin legs.
- **The book can underprice the realized outcome (H-005).** Sept CPI
  printed 0.59% vs 0.52% fit-implied mu. Fitted-distribution fairs are
  only as good as the interior legs' information.
- **A level gap that whipsaws is two clocks disagreeing, not a dislocation (H-067, REJECTED 2026-11-07).** The Dec-H25 vs FedWatch gap ran −16.2c → +10.1c → +0.2c over three days (a 26c swing, then a snap to ~0), and H-073's sign agreement is 0/3 — the two venues move in OPPOSITE directions on the same days. The Nov 5 −16.2c print was a flow overshoot that corrected within 48 hours; a thesis built on it would have bought into a gap that closed by itself. Constrains: a level gap measured on a single morning is a snapshot of two repricing clocks, not a tradeable dislocation — a gap test needs a persistence bar (3+ reads) AND a sign-agreement check on the moves, and a gap that flips sign twice in three days is evidence of independent flow, not a lag. The correct successor is a move-correlation test (H-073) or a release-response test (H-070/H-071), not a longer level panel.

## Structure

- **Multi-leg pairs pay per-leg minimum fees — the fee floor scales with leg count, not notional (T-015 / H-039, 2026-10-30).** A cross-venue pair built from N Kalshi bucket legs pays N × 1c minimum taker fees (ceil(0.07·C·P·(1−P)) floors at 1c per contract at these prices), plus 1c on the PMUS leg — the X=215 pair paid ~7c per unit against a 5.10c max observed gross dev, so it was fee-negative on every panel day (bayes posterior mean −4.04c net, P(θ>0) = 0.00; Argon EXIT). A pair's gross dev must exceed its LEG COUNT in cents, not just a round-trip fee. Constrains: any future bucket-package pair must state the per-leg fee total upfront; a gross dev below the leg count is dead at drafting, not at the red-team. Process catch recorded: the first T-015 bayes plan used a 2c fee assumption that invented "harness netting" with no evidence — caught and replaced with the 7c per-leg math BEFORE the red-team ran; a fee assumption without a named mechanism is a fabrication, not a simplification.

- **Dead legs are delisted, not left stale (H-014, 2026-10-29).** Kalshi clears eliminated futures legs to empty books (no bid, no ask, not even a 1c wall) — the venue's cleanup behavior, verified across 97 eliminated-leg-days and 3 post-clinch eliminations. A stale-quote candidate on this venue must first produce a surviving quote.

- **Cross-venue devs are rules spreads until proven otherwise (H-054, 2026-10-31).** Kalshi's Senate seats legs settle on a Feb 1, 2027 snapshot; PMUS's settle on election attribution frozen at the election (contested seats keep the elected party through switches/vacancies; independents count only if they caucus, with a Jan 4 cutoff). The E52 "discount" (Kalshi 5.5c vs PMUS 8.5c) runs exactly in the direction that rules difference predicts — a post-election vacancy or party switch drops Kalshi's count but not PMUS's. Constrains: every cross-venue pair design must read BOTH contracts' settlement rules on day 1 before any panel point counts; a dev between non-equivalent contracts is a rules spread, not a mispricing, and the H-035 ladder-mean panel inherits the same caveat (its devs are partly this spread, not pure cross-venue mispricing). Magnitude note: a naive vacancy/switch probability prices well under 3c, so the rules spread explains the direction, not the full size — but a test that cannot separate the two closes INCONCLUSIVE, it does not keep collecting.

- **In-play sports arb is saturated (H-002, INCONCLUSIVE → faded).**
  Vinny's read 2026-10-08: effort belongs elsewhere. Do not revive
  in-play divergence hypotheses without new evidence the regime changed.
- **FOMC minutes windows are short (H-009, STALE).** The Oct 7 window
  closed with no verdict (no intraday read owner). Revivable ~Nov 18
  (after Oct 27–28 meeting) — but only with a named read owner upfront.

## Method

- **A test whose benchmark or read owner fails is INCONCLUSIVE, and the failure mode must be named (H-020/H-047, 2026-10-29).** H-020's benchmark (FedWatch) died for 10 days; H-047's read owner (the 2h watch) never wrote the +4h row. Neither failure is market evidence. Future designs must confirm the benchmark and the read owner BEFORE the event window (H-041's Nov 17 gate is the template).

- **A persistent gap against a broken benchmark measures the benchmark, not the market (H-053, 2026-11-01).** H-053's panel showed a ~10c Dec-hike dev for 7 straight observations — but the benchmark had been frozen at Oct 29 for three days while futures moved 9.2pp toward hold on Oct 30; the first fresh settle (Yahoo ZQ closes through the package's own calc, reproducing Oct 29 exactly) collapsed the recomputed panel to 1.0c. A gap series computed against a stale benchmark is not evidence of a market lag — it is evidence the benchmark is stale. Build the fallback BEFORE reading the panel as evidence, and never let a gap panel accumulate against a benchmark whose last-good date is older than the panel's reads.

- **A series_ticker probe is not an existence test (H-068, 2026-11-08).** The public /markets series_ticker=KXCPI-26NOV probe returns 0 markets — but it also returns 0 for KXCPI-26OCT, a ladder with live books read minutes earlier via the prod client. The probe is broken for this series (likely the event-level suffix handling), not evidence the ladder is unlisted. The Nov ladder IS listed (market_find.py on the fresh index, rebuilt 15:56Z — KXCPI-26NOV, 107 matches, live books) and its opening mu (0.03%) was read the same run. Constrains: never conclude "not listed" from a series_ticker probe; use market_find.py on the fresh index (the sanctioned existence check) or a direct prod get_orderbook on a known ticker.

- **Time-scale the Kalshi sigma before comparing across events (H-074, 2026-11-08).** A ladder's fitted sigma scales with sqrt(T): the Nov 7 read (0713 event, T=0.975h, sigma $100) and the Nov 8 read (0817 event, T=5.03h, sigma $375) are on different events with different T, so the literal IV-response ratio (363.4%) is contaminated — the T-corrected ratio (daily-equivalent sigma $496→$819 vs the IV move, 86.0%) is the honest read, and it lands in the tracking band, not the confirm band. Constrains: any sigma comparison across events with different T must time-scale the Kalshi sigma by sqrt(T) first; a test whose bar does not time-scale the sigma must record both the literal and the T-corrected ratio and flag the design flaw, not silently change the bar.

- **PMUS wide-spread BBOs flicker; second-pull on wide spreads (H-039, 2026-11-01).** The gte200 threshold printed 30/34 (mid 32.0) on the first pull and 27/34 (mid 30.5) a minute later — a 3c bid flicker on a 4–7c spread — while gte195/205/210 re-pulled identical. A single-pull mid on a wide-spread PMUS leg is noisy; second-pull any leg whose spread is ≥3c and report the dev as a range when the pulls disagree (X=200 dev 4.55–6.05c this run; the panel mean 7.7–7.95c either way, still far above the ≥2c bar, so the conclusion is robust to the flicker — but a borderline panel would not be). Constrains: panel verdicts must state the spread alongside the mid on wide-spread legs; a gap inside the spread is not an edge.

- **Gamma duplicate-event trap (2026-10-21).** Polymarket's international
  search returns resolved/duplicate events alongside live ones — pairing
  their stale 0/100 outcome prices against Kalshi mids faked devs up to
  +89.5c on H-031's first run. Filter to upcoming matches only
  (event startTime > now) AND the main match-winner market (market
  question == event title); outcomePrices sometimes arrive as
  repr-strings needing ast.literal_eval. The contaminated 50 rows were
  wiped before the clean read.
- **Worst-bid indexing bug (2026-10-18).** A new close-read script indexed
  worst bids wrong and faked a uniform +9c repricing across 14 legs.
  Caught by Argon before commit. Lesson: any "everything moved together"
  result is guilty until the indexing is verified.
- **Decimal vs American odds (2026-10-16).** Odds API returns decimal by
  default; devigging with the American formula silently printed 34c
  instead of 62c. Always pass oddsFormat=american; sanity-check devigged
  totals ≈ 100c per book.
- **Use true sim tails, not binned distributions (2026-10-14).** For
  tail legs, sum raw simulate() totals — the 40–60 binning understated
  B45/A57 fairs by ~2c.
- **Regression-check any implied-probability helper against a hand-computed row before its first panel write (2026-10-31 evening).** The H-039 implied helper counted the straddling 5-seat bucket whole instead of (hi−x+1)/5, inflating implieds by up to +5.4c — caught only because the X=215 split range failed to match the Oct 30 verified 12.12c check; the bad rows were deleted and rewritten from second-pull BBOs. A helper that touches every threshold can fake a panel-wide blowout.
- **Kalshi 429 hard stop, first live fire (2026-10-31 evening).** A burst of ~45 direct-API calls in ~2 min tripped HTTP 429 on a weather list fetch; the stop blocked the fresh T-003 screen and the FedWatch retry (the 2h watch's screen was cited instead; a CME-only FedWatch check is not a Kalshi call and was allowed). Inline multi-read scripts need a per-call 429 gate that aborts remaining Kalshi calls immediately — the evening script's weather loop ran LAX after CHI's 429. Spread direct-API bursts with sleeps, or use the shared snapshot where the design allows.

- **Egress tunnel reinstall after an /etc wipe (2026-11-02 midday).** The CA tunnel was down at run start (systemd unit inactive, /etc/kalshi-egress/ gone — a VM replacement wipes /etc); egress_ensure.sh reinstalled the unit + proxy.env from persistent sources and the tunnel came up, and the T-003 screen then ran clean with no 429. Constrains: any job needing prod Kalshi access must run egress_ensure.sh first (the 2h watch does as step 0c); a "tunnel down" failure is infra, not a market read — heal it and re-run, don't record the reads as missing.
- **Straddle-fraction construction for ladder implied moments (2026-11-02, H-044).** The first H-044 width construction dropped a straddling bucket's whole mass when its lower edge sat below the threshold T, pegging CHI at sigma 5.0 / mu 53.5 (vs NWS 63). Correct construction: a bucket straddling T contributes (hi−T)/2 of its mass above T (uniform-within-bucket); tails are point masses at their centers. Recomputed: CHI mu 63.1, LAX mu 74.30 (matches the h4 mean 74.29). Constrains: any ladder-implied moment fit must state its straddle rule; a fitted mu that disagrees with the NWS forecast by >5°F on a well-populated ladder is a construction bug, not a finding — sanity-check the fitted mu against the forecast before trusting the sigma. Companion: results/h44_weather_width.jsonl is NOT tracked in git and one early row (~−0.12 to −0.15) never landed in the file — untracked result files drift; the ledger's panel baseline (n=7, +0.24F) and the file (n=6, +0.305) disagree, so quote the file's n when reporting the panel.

- **A convergence bar needs a live-quote gate (2026-11-06, H-059).** PMUS's +1.1c residual on the post-call reads was an interpolation over near-zero threshold legs (gte215 1.5 / gte220 0.5) after its control books had already settled to 100/0 — not a live price lag, and the no-lag bar (both ≤0.5c) could never be observed on a settled venue. Constrains: a convergence test scores its bars only on live quotes; a venue that settles mid-window is recorded null and drops out of the panel, never a stale residual. Companion: a 6-hour cadence cannot separate a minutes-scale repricing lag from a settled residual — a lag test that needs minutes needs a minutes owner, not a 3x/day cycle.

- **A difference-of-differences metric can cancel the thing being tested (2026-11-07, H-060).** H-060's metric |GFS-vs-ladder diff − ICON-vs-ladder diff| is algebraically |ICON − GFS| — the ladder cancels out entirely, so the test measured model disagreement (GFS 0.25°F vs ICON 1.42°F sigma on LAX Nov 6), not ladder-vs-model sensitivity. It CONFIRMED on the literal bar (1.17°F ≥ 1.0°F) while proving nothing about the ladder. Constrains: before any panel read lands, expand the metric algebraically and check the tested object survives — if the market's own quantity cancels, the test is a benchmark comparison wearing a market test's name. Companion: the panel was LAX-only (n=2 of 6 city-days) because NYC/CHI never produced a fittable ladder sigma — a thin-book selection effect: only the city whose book is thick enough ever enters the panel, so a "2 of 6" panel is really "2 of 2 computable", and the verdict must say so.

- **Verify the event's close time before time-scaling a benchmark (2026-11-07, H-072).** The Nov 7 BTC read first used a 14:00 ET close (T=1.98h, sigma dev −54.7%, max tail +13.99c) — but the event KXBTCD-26NOV0713 closes 13:00 ET, so T=0.975h, scaled Deribit move $155.2 (not $221), sigma dev −35.6%, max tail +7.69c. Both versions cleared the confirm bar, so the verdict direction survived, but the magnitudes moved by ~20c of sigma dev. Constrains: a time-scaled benchmark needs the event's actual close_time from the market object (there is no 14:00 ET event today; 0717 closes 17:00 ET) — never assume the close from the naming pattern. Companion: Deribit's short-dated IV crushed from ~40–48% (Nov 5 vintage) to 19.43% (8NOV26 ATM) — a weekend IV crush the Kalshi ladder did not match even after the crush; when the benchmark's vol regime changes day to day, the test must use a FRESH IV every read, never a stored vintage.

- **Kalshi trade-tape contracts live in `count_fp`, not `count` (2026-11-07, H-063).** The Nov 6 flow read first summed the absent `count` field and printed 0 contracts; the correct field is `count_fp` (232,011 YES / 97,759 NO contracts, 329,770 total). Constrains: a tape read whose contracts total is 0 while trades number in the hundreds is a field error, not an empty book — sanity-check the totals (contracts should be ≥ trades) before writing the row. Companion: H-063's flow has now landed in the 49–64% YES band on all 4 days (64.1 / 61.5 / 49.4 / 62.9) — none clears the ≥70% trade rule, so the test may close Nov 11 with zero scored observations. A signal test whose trigger never fires is a test of the trigger's base rate, not of the signal; the verdict must say whether the bar was unreachable (no signal days) or the signal failed (signal days, wrong direction) — they are different findings.

---

*Entries below are newest-first. Each: hypothesis, verdict date, one-line
lesson, and what it constrains going forward.*

- **Drafting (2026-11-06, Flash triage): a CPI-ladder test must use data from the PRINT month, not the following month.** The H-058 sibling pitch (CPI T0.3 tail vs November EIA gasoline releases) died at triage because November EIA data cannot retroactively move the October print — the October prices are finalized by month-end, and a November release has zero causal connection to the October ladder's distribution. Constrains: any ladder test's catalyst must fall inside the print month it prices (or before the print); a release dated after the print month is not a trigger, it is a different month's data. The same timeline check applies to any settlement-dated market: verify the catalyst's accrual window against the contract's settlement window before drafting.
- **H-059 INCONCLUSIVE (2026-11-06):** no venue ever reached the ≥2c laggard bar (max dev +1.95c) and the no-lag bar (both ≤0.5c by Nov 4 20:12) was never cleanly observed (PMUS +1.1c on both quotable post-call reads, then settled). Constrains: a convergence test's bars must be scored on LIVE quotes only — a settled venue's near-zero-threshold interpolation (gte215 1.5 / gte220 0.5) is a residual, not a price lag; a venue that settles mid-window drops out of the panel (recorded null) rather than contributing a stale residual. And a 6-hour cadence cannot separate a minutes-scale repricing lag from a settled residual — a lag test that needs minutes needs a minutes owner, not a 3x/day cycle.
- **H-061 INCONCLUSIVE (2026-11-05):** both reads NULL — Kalshi closes Senate race books on call, so no race-leg mid exists to compare against the called outcome at either the 20:12 PT or the 08:46 PT cadence. Constrains: a post-event repricing test needs the book to still be open at the read time — verify the venue's halt/close-on-call behavior at proposal, not after the window opens; a 6-hour cadence cannot observe a lag that resolves in seconds, and a book that closes on the event makes the metric NULL, not zero. A rerun needs a same-second read owner or a pre-call price vs the call timestamp.
- **H-001 INCONCLUSIVE (2026-11-04):** the <2h bucket reached only n=7 of the ~30-leg bar at window close (mean dev_c +0.54c vs >4h +0.85c — direction matches the shortening prediction but the 0.31c gap is ~1.5 SE, noise). Constrains: a bucketed panel is only as good as its collection schedule — the 00:12 PT fix-task cycle that was supposed to own the <2h bucket never ran, and the bucket filled only by accident (Paris R2 commencing 09:00 PT, inside 2h of the morning run). A fix task with no confirmed owner is not a fix; before opening a window that needs an overnight cycle, verify the cycle actually ran at least once.
- **H-050 REJECTED (2026-11-04):** resting paper orders at the PMUS BBO on liquid control books earn −0.39c per filled share (28 fills, design panel) — the ~0.3c maker rebate is swamped by adverse selection on every filled leg except the flat House D. Constrains: quoting is not a standalone edge on liquid books; the maker direction needs a book where adverse selection is measurably smaller, and thin books are worse on that axis, not better. Also: a panel whose books settle mid-window must freeze at the last clean read — resolution-contaminated reads (Nov 3 evening mean −15.6c) measure the election, not quoting economics, and were correctly excluded; a verdict on a complete panel is not an early verdict on thin data.
- **H-004 CONFIRMED (2026-11-03):** the weather ladder prices +1.66°F warmer than the NWS forecast on average over 24 city-days (stable across the panel, roughly the predicted ~2°F). Constrains: the gap is real as a vs-forecast number, but H-046 shows the ladder BEATS the forecast against ASOS actuals (MAE 0.81°F vs 2.17°F, n=6) — the "bias" is mostly NWS underforecasting, worst on LAX, not a market mispricing. A vs-forecast gap is not an edge until the skill read adjudicates it; never trade a forecast-relative bias without the actuals leg.

- **H-044 REJECTED (2026-11-03):** the ladder's implied width tracks the Open-Meteo ICON ensemble width to within +0.22°F on average (n=9 city-days, inside the ≤0.3°F reject bar). Constrains: distribution width is priced on weather ladders — the point-bettor story does not extend to the second moment. OPEN FLAG: the verdict rests on one ensemble model, and the Nov 4 ICON-vs-GFS comparison already shows the models disagree by up to 0.98°F (NYC) — H-060 adjudicates whether the reject is model-robust; a single-model width verdict is provisional until the second model agrees.

- **H-055 REJECTED (2026-11-03):** the MN fundraising residual (−0.43, DEM share 0.48 vs Kalshi P(DEM) 0.91) did not move the race price on either convergence read — Nov 1 unchanged at 91.0c, Nov 2 UP to 92.45c, away from the fundraising-implied ceiling. Constrains: fundraising share is not a win-probability input the race book prices — fundraising != win prob (McGrath/Harrison), partisan gravity, and stale/lumpy filings all stand. The nominee-aware mapping fix itself was valuable (8 of 14 races misidentified by the top-fundraiser heuristic) and stays as S-020 method; a fundamentals screen needs a mapping check before its residuals mean anything.

- **H-057 INCONCLUSIVE (2026-11-03):** the morning panel mean is +1.37c (n=3), between the ≤1c Kalshi-localized bar and the ≥2c shared-view bar — and PMUS's own dev wandered +0.1c to +3.2c intraday, spanning both bars. Constrains: a cross-venue consistency test's bars assume the reference venue's dev is stable; when the reference venue's own dev is unstable intraday, a 3-morning panel cannot adjudicate anything. Future consistency designs need an intraday-stability gate on the reference venue (or tighter bars) before the morning panel is read as evidence.

- **H-047 INCONCLUSIVE (2026-10-29):** the decision-day December-leg speed test required BOTH a +4h and a next-morning read within 1c of baseline, and the +4h read never landed (the 2h watch wrote no Oct 28 afternoon row) — the next-morning read alone (dev −1.0c vs −2.0c baseline, within 1c) is consistent with fast convergence but cannot confirm it. Constrains: a test with a named read owner still fails if the owner never confirms the read — H-041's Nov 17 confirmation gate exists for exactly this reason, and any future intraday design must get the owner's confirmation BEFORE the event, not after.

- **H-043 INCONCLUSIVE (2026-10-29):** zero panel points across Oct 27–29 because Kalshi lists WS game events later in the day than the 8:46am PT read — the series ended (MIL 4-1) before a single game-implied comparison could be computed. Constrains: morning-read designs on same-day-listed markets need a listing-time check at proposal (when does the venue actually list the event?) or an evening read owner; a design that cannot fire its first read in its window is a scheduling error, not a market finding.

- **H-038 REJECTED (2026-10-29, thin-sample caveat):** panel n=2 computable games, mean excess −0.5c (G2 0.0c, G4 −1.0c; G3 partial, G5 void) — meets the pre-registered ≤0 bar, but G4 showed PMUS moving MORE than Kalshi on the TB leg, against the predicted direction. Constrains: a bar-meeting rejection on n=2 is weak evidence about move-size asymmetry — cite it as "rejected on a minimal sample," never as strong evidence, and do not build on its sign.

- **H-037 INCONCLUSIVE (2026-10-29):** panel n=7, mean |dev| 0.93c — between the ≤0.5c reject bar and the ≥1.5c predict bar at window close (October books settled). Constrains: a wobbling ±1–2c gap that never settles is neither segmentation nor agreement — when a panel lands between bars, the honest verdict is INCONCLUSIVE with the panel printed, not a forced lean; and the December HIKE leg (unmeasured by H-037) is where the presser news actually landed, so the hold-leg window closing does not close the December cross-venue question.

- **H-032 REJECTED (2026-10-29):** panel n=4 post-game mornings (G1–G4), mean |dev| 0.25c, inside the ≤0.5c reject bar; the series ended before any gap appeared (largest single morning gap 0.75c on TB after G4). Constrains: with H-030, the cross-venue agreement family now covers hold legs AND series legs — Kalshi and PMUS track each other to the cent on liquid, two-sided books; future cross-venue candidates need an illiquidity or timing reason, not just "different venues."

- **H-030 REJECTED (2026-10-29):** panel n=9 quotable mornings, mean |dev| 0.44c, below the ≤0.5c reject bar; five of the last six reads were exactly 0.0c, and both October books settled before any post-decision quote existed. Constrains: the hold-leg cross-venue gap does not exist into the decision — the two venues' hold books are the same price to the cent, so any December-leg gap (H-037's successor question) must be measured on the hike leg, where the books actually moved.

- **H-020 INCONCLUSIVE (2026-10-29):** no fresh FedWatch settle arrived in 10 days (last trade_date Oct 23) and the Kalshi October book settled, so the blackout-drift dev is permanently uncomputable for this window. Constrains: a test whose benchmark dies mid-window is INCONCLUSIVE, not REJECTED — the market never got to answer; and a benchmark that has failed 10 straight days (CME HTTP/2 scrape breakage) needs a fallback source built BEFORE the next window, not a third week of failed pulls.

- **H-019 INCONCLUSIVE (2026-10-29):** zero WS-game reads across G1–G5 (all quota-blocked) and the series is over; the single ALCS control read (Game 4, TB dev +1.58c) cannot carry a verdict. Constrains: a design that depends on a quota-capped feed with no free fallback is untestable inside a short window — the quota must be verified live at proposal, and a paid-pull design without a quota reserve or free fallback dies at drafting (see the Oct 29 viability-screen rule).

- **H-015 INCONCLUSIVE (2026-10-29):** series concluded Oct 28 with only one panel point (MIL day-1, +3.65c, in the predicted direction); the TB day-1 and MIL day-3 reads never fired (quota-blocked, timings blown). Constrains: a momentum test with a 1–3 day fuse cannot survive a quota outage — the same quota lesson as H-019, on a different test; and a single in-direction read is not a confirm, it is an anecdote.

- **H-014 REJECTED (2026-10-29):** 0/97 eliminated-leg-days with bid ≥2c (≤20% reject bar met), including all three post-clinch eliminations (LAD, CLE, TB) — dead legs are delisted/cleared outright (empty books, not even a 1c wall). Constrains: Kalshi cleans up dead futures legs; there is no stale-bid premium to harvest on this venue, and any future "lingering leg" candidate must first show a leg that actually survives elimination with a quote — the empty-book result is the venue's cleanup behavior, not a data gap.

- **H-016 REJECTED (2026-10-28):** the KXMLB-26 live-leg Σ stayed within 98–102c on all 15 daily reads (Oct 13–28; range 98.0–101.5c, max deviation 2.0c) vs the predicted persistent ≥3c deviation — the World Series futures book adds up. Constrains: paired with H-017's NBA opening-week Σ deviation (a shared book-structure artifact, not executable), the sums family now holds one CONFIRM-with-caveat and one clean REJECT, and neither produced a tradeable edge — the direction is closed (Vinny 2026-10-25) and H-040 runs as the last cheap control. Future adding-up tests need the executability clause (all legs quotable + cross-venue disagreement) before a Σ deviation counts as an edge.

- **H-029 REJECTED (2026-10-27):** top-of-book YES-bid size EXPANDED into the decision week (H25 median +134%, H0 median +25% vs the Oct 20–22 baseline), the opposite of the predicted ≥40% contraction — the size series (H25: 2,702 → 42,000 → 31,624 → 26 → 19,130 → 40,497 → 18,715 → 129,370) is quote churn with a decision-week blowout, not a withdrawal. Constrains: with spreads pinned at the 1c minimum increment, makers manage a binary jump by churning depth, not by pulling it — depth-contraction hypotheses need a churn-aware metric (e.g. time-weighted depth, not top-of-book snapshots) before they can claim a withdrawal.
- **H-018 REJECTED (2026-10-27):** Fed-blackout spreads sat at 1.0c on both two-sided October decision legs for all 11 blackout days (Oct 17–27), identical to the pre-blackout baseline — zero widening vs the predicted ≥1c. Constrains: the information-drought spread story joins H-007/H-008 in the attention-mechanism graveyard (0-3); spread hypotheses on 1c-minimum books need a reason the book would leave the minimum increment, not just "uncertainty rises."
- **H-017 CONFIRMED (2026-10-27, with caveat):** the KXNBA-27 two-sided-leg Σ deviated persistently through opening week (mean deviation 3.36c; 4 of 7 days ≥3c; 5 of 7 days outside 98–102c) — the first adding-up CONFIRM in the ledger. But S-010 shows PMUS legs agree with Kalshi legs leg-by-leg (mean |dev| 0.38c), so the over-round is a SHARED book-structure artifact, and 13/30 legs are unquotable, so the violating basket cannot be executed. Constrains: a Σ deviation counts as an edge only with an executability clause (all legs quotable + cross-venue disagreement); without it, a confirmed Σ deviation is a structural observation, not a trade. This is the last word on the sums direction (Vinny 2026-10-25): no new sum candidates.
- **H-006 REJECTED (2026-10-27):** no divisional underdog premium on Kalshi NFL moneylines — gap +0.03c (latest reads) / −0.15c (~24h-out) / −0.06c (kicked-by-Oct-18 subset) vs the predicted ≥+2c, and divisional underdogs sit BELOW consensus, not above. Companion lesson: the file's dev_c column is consensus-minus-Kalshi, the opposite of the hypothesis's dev definition (Kalshi-minus-consensus) — all prior H-006 interim notes quoted file dev_c, so their signs flip under the Test definition (the gap verdict is sign-robust, but the leg-level signs were backwards). Constrains: recompute dev from kalshi_mid and consensus_p, never trust the column's sign; and rivalry-narrative mechanisms join the 0-3 attention record unless they name a flow the books don't already price.

- **H-034 REJECTED (2026-10-26):** Kalshi vs Polymarket-international NFL game moneylines agree within 0.32c mean |dev| over 11 games (22 legs) — venue segmentation does not show on liquid US-sports moneylines, even with different maker sets and non-fungible contracts. Constrains: no more cross-venue moneyline segmentation tests on liquid game markets without a liquidity or timing reason the NFL sample lacked; the WS-games sample (less liquid, best-of-7 stakes) is the remaining test of the same story, not a repeat of it. Companion lesson (same run): Gamma slug dates are UTC kickoff dates, and the "MNF KC@SEA" anchor was wrong — KC@SEA was the Sunday-night game Oct 25 (SEA won 20-3); verify kickoff dates against a schedule source, never against the prior day's notes.
- **Direction (Vinny, 2026-10-25):** sum-of-legs / adding-up hypotheses are deprioritized as too elementary and not panning out (H-016 WS sum stayed 98-102c for 12 days; H-036 Senate sum decayed 105.5 to 104.0 to 102.5c toward the band; even a real sum gap is fee-negative as a full basket and only actionable as a concentrated subset, which is really a model question about which legs are wrong). Constrains: no new sum/adding-up candidates as main effort; draft relational-model candidates instead - our own model that beats Kalshi on a latent quantity, then a non-1-1 cross-market consistency check (many small markets imply one big market, one market implies another via history, or a shared latent factor is priced inconsistently across markets). A sum candidate only earns a slot if it names the specific model-backed leg it would trade, not the basket. Exception: H-040 runs as a cheap control per Vinny 2026-10-25, and no new sums follow it.
- **H-031 INCONCLUSIVE (2026-10-25):** a treatment that never appears is not a null result — the Ningbo draw contained no Chinese singles player in any paired match across 5 days, so the home-nation mechanism was never testable and the test correctly ends INCONCLUSIVE, not REJECTED. Constrains: cross-venue nationality tests must pre-verify the treatment exists in the draw (entry list check) before the window opens; the control read (Kalshi vs Gamma agree within ~1c on WTA matches) is a venue-agreement datum, not evidence about bias. Carried forward: the Gamma pairing discipline (upcoming-only + main-market filter) and the curl-based PMUS enumeration (urllib truncates ~9–12MB responses) are now the standard paths.
- **S-012 REJECTED (2026-10-24):** the Odds API MLB game-moneylines trial died on the same quota-calendar trap as H-024 — a 7-day trial bar (ALCS Game 5 + WS Game 1 reads) cannot survive a month-bound quota that is already at 0. The source worked (ALCS Game 4 pull succeeded Oct 17); the window didn't. Constrains: trial bars on paid pulls need a quota reserve stated at proposal time, or a free fallback designed in (Gamma, which is free, is today's answer for the WS-game question).
- **H-024 STALE (2026-10-23):** a single-shot test anchored to a fixed calendar date (WS Game 1 pre-game read) died when the paid-pull quota was exhausted — the second live instance of the 2026-10-20 Flash lesson ("a quota-blocked test on a fixed calendar date is dead on arrival"). Constrains: single-shot designs must either be free-to-collect or carry a quota reserve; otherwise they're calendar lottery tickets, not tests.
- **Flash triage 2026-10-20 (B 20/20, E 18/20 win):** (a) venue
  demographics gate behavioral mechanisms — Kalshi is US-only, so no
  "home-nation bias" for non-US athletes (Candidate C, 1/5); (b) a
  quota-blocked test on a fixed calendar date is dead on arrival, not
  "timing-risky" (Candidates C/D — the Ningbo and NBA-opening-night
  designs both needed paid pulls with 0 quota remaining); (c) N=1
  single-shot tests can't distinguish execution latency from signal
  (Candidate A, WS pitcher-announcement lag). Constrains: draft only
  what today's quota and calendar can actually collect; name the
  tradeable population in the mechanism.
- **H-004 day-1 (2026-10-20):** the NWS grid box must match the
  settlement station — downtown-Chicago coords printed +3.68°F but the
  Midway-station correction nearly halved it to +2.18°F (lake-breeze
  artifact). Constrains: every weather read must use the NWS Daily
  Climate Report station, and thin books get error rows, not
  renormalized means (completeness gate: ≥4 truly-two-sided legs).

- **Ningbo venue kill (2026-10-20):** a home-nation-bias candidate was
  killed on "Kalshi US-only" demographics. Vinny's correction: US-only
  describes Kalshi's ACCOUNT base, not which events are listed — Ningbo
  matches trade on Kalshi AND Polymarket, and the demographic mechanism
  belongs on Polymarket's global user base anyway. Constrains: a
  venue-demographic objection retargets a hypothesis to the venue where
  the mechanism can operate; it kills the idea only if NO venue fits.
  Check sibling venues before signing a demographic kill. (Revived as
  H-031, cross-venue design.)
- **H-028 probe miss (2026-10-19):** declared "no Kalshi House market"
  after probing HOUSESEATS/KXHOUSESEATS/HOUSECONTROL/HOUSE — the market
  exists under CONTROLH (the CONTROLS-family pattern). Constrains: probe
  naming-family variants before declaring absence; a "not found" needs the
  same diligence as the Oct 13 absence-of-evidence rule.
- **H-026 baseline (2026-10-18, day-0):** B45 trading 2.5c *below* model —
  if the panel confirms, it extends H-005's "no lottery premium" to Senate
  tails and the longshot-bias story needs rethinking venue-wide.
- **H-008 (REJECTED 2026-10-14):** CPI-week spreads flat — attention does
  not compress spreads. Constrains: no more "attention tightens X" without
  a mechanism beyond eyeballs.
- **H-007 (REJECTED):** primetime ≠ tighter. Constrains: same as above.
- **H-005 (REJECTED 2026-10-14):** no CPI tail premium; book underpriced
  the print. Constrains: H-026 is the direct follow-up on a different
  ladder.
- **H-009 (STALE 2026-10-08):** minutes window needs a read owner.
  Constrains: H-018/H-020 (Fed blackout) must name their read cadence.
- **H-002 (INCONCLUSIVE 2026-10-08):** in-play saturated per Vinny.
  Constrains: no in-play hypotheses without regime-change evidence.

- **H-054 INCONCLUSIVE (2026-10-31):** the E52 leg's persistent -2 to -3c cross-venue discount died on the day-1 settlement-rules gate — Kalshi settles the seats ladder on a Feb 1, 2027 snapshot while PMUS settles on election attribution frozen at the election, so the discount is at least partly the price of post-election vacancy/party-switch risk, not a mispricing. Constrains: read both contracts' rules on day 1 before any panel point counts (see the Structure entry); a dev between non-equivalent contracts is a rules spread, and a test that cannot separate the two closes INCONCLUSIVE rather than collecting to its window.

- **H-051 REJECTED (2026-10-30): Kalshi Liquidity pools are not an edge on liquid control books.** House control (CONTROLH-2026) has no Rewards pool at all (Vinny in-app check Oct 30, no badge), and Senate control (CONTROLS-2026) cannot clear 1c/contract/day even at the $1,000/day program cap because resting depth is 101,669 contracts. Lesson: a pool's existence and size are per-market and only visible in-app, the API carries no pool field, so never cite "liquidity pools" as a generic edge again without checking that market's badge. The quoting direction is not dead — H-050 maker rebate/spread is still testing — but the subsidy leg is.

- **H-049 CONFIRMED (2026-10-30): H-039's X=215 cross-venue dev is a uniform-split artifact, not an edge.** The low-split bound sat below 1c on all four reads (Oct 29 + three Oct 30 reads: low-center +0.17 / −0.82 / +0.84 / +0.14c), so the uniform 0.6 × bucket assumption manufactured the gap. Constrains: any bucket→threshold mapping must report the full split range, never a single uniform-split number — a leg whose dev exists only under the uniform split dies at the mapping check, before any trade-shaped work. Folded into H-039 and closed Oct 30 rather than holding a TESTING slot to Nov 2.

- **H-003 REJECTED (2026-10-30, Vinny): festival-to-release drift.** Phase 1 (a)->(b) printed flat on 13/14 legs, no repricing, so phase 2 give-back was moot from the start. Lesson: do not keep scheduling phase 2 reads on a test whose phase 1 already failed — a fix-or-kill "fix" that only schedules future reads is checklist activity, not a fix, and a verdict beats a schedule to Jan 8, 2027.

- **Settlement timing (2026-10-31, Vinny correction): Feb 1 is the latest date / fallback, not the expected settlement date.** Kalshi election markets settle early on media consensus in a clear result; Feb 1 is the fallback (Speaker / president pro tempore for control). Do not read an expiration date as a settlement date. For seat-count ladders the written test is still seats ON Feb 1 and early close is unverified, so the rules spread is smaller than a Feb-1 reading implies but not zero — check the actual early-close practice, not just the expiration, before calling a cross-venue gap a rules spread or a mispricing.

- **H-053 REJECTED (2026-11-01): the ~10c Dec-hike dev was a stale-benchmark artifact, not a market lag.** The panel showed 7 straight observations above the >=5c bar against the Oct 29 FedWatch settle (hike 79.9%), but the fallback built today (Yahoo Finance ZQ daily closes through the package's own calc.calculate, reproducing Oct 29 exactly) showed futures moved 9.2pp toward hold on Oct 30 (hike 70.7%) while Kalshi's leg sat ~70c — Kalshi was tracking the unobserved futures move all along. Recomputed panel vs the fresh benchmark: mean |dev| 1.0c (n=7), inside the <=2c reject bar. Constrains: see the Method entry — a gap series against a stale benchmark is benchmark staleness, not market evidence; build the fallback before reading the panel. (The fallback, scanner/fedwatch_fallback.py, Argon v4 CLEAN, now serves as the benchmark source while the package's consecutive failures persist.)

- **H-049 CORRECTION (2026-11-01): the X=215 uniform-split artifact finding is read-specific, not structural.** It held Oct 29–31 while PMUS sat higher (low-split bound <1c on all four reads), but failed Oct 31 evening / Nov 1 when PMUS's House thresholds collapsed (Nov 1 split range [+5.55, +10.15], robust above 2c under every split; morning mean |dev| 9.68c). Constrains: a split-artifact verdict is conditional on the venue spread that produced it — when the underlying venue prices move, re-run the split check; the artifact finding does not survive a regime change in the prices, and the leg's dev must be re-adjudicated on the new reads rather than cited as settled.

- **PMUS House-threshold inversion (2026-11-01 evening, TRANSIENT):** PMUS gte210 printed 20/21 above gte205's 18/19 — a CDF-monotonicity violation, confirmed on a second pull 30s later — and had fallen back to 18/19 by a re-pull ~12 min later, moving the H-039 X=210 dev +0.31 -> +2.31 between pulls; gte200's spread widened 8c -> 12c over the same interval (mid 27.0 unchanged). Constrains: a second-pull-confirmed inversion can still be a transient book state, not a persistent mispricing — re-pull before treating it as structural, and a threshold dev computed off a flickering leg is a book artifact on that read. The evening panel mean (7.76c) inherits the flicker; the X=215 leg (robust under every split, three straight reads) is the stabler read.

- **IEM daily API params (2026-11-01):** the daily.py endpoint now rejects year/month/day with "Missing required start time information" — use the range form year1/month1/day1/year2/month2/day2, and the max column is max_temp_f (not max_tmpf). The evening ASOS fetch failed on the old params and the rows were corrected from a range-param re-pull (NYC 59.0 / CHI 62.0 / LAX 71.0, unchanged from midday).

- **Appending-driver discipline (2026-11-01):** re-running a one-off appending driver to view its stdout double-appends every result row. Never re-run to view output — read the results files instead. If a duplicate set lands, delete the second set by ts only after verifying the two sets are identical except ts (verified this run across all 9 files before dropping the 04:21:07 UTC set).

- **H-026 REJECTED (2026-11-02):** the Senate tail legs trade BELOW the copula model's true sim tails on both tails (B45 mean premium −3.34c, A57 −0.64c, n=16) vs the predicted ≥+3c lottery premium. Constrains: with H-005, the lottery-premium story is dead venue-wide — retail does not overpay tail legs on Kalshi; any future tail-premium candidate needs a mechanism other than longshot bias, and a model-vs-market tail test must use true sim tails (the 2026-10-14 lesson), not binned distributions.

- **H-027 REJECTED (2026-11-02):** the Senate control price sits inside the ladder-implied interval on every read (mean |violation| 0.30c, n=18) vs the predicted ≥2c. Constrains: derivative-vs-underlying parity holds on Kalshi when the link is mechanical (VP tiebreak interval) — a segmentation claim needs a reason the package trade is hard, not just different maker sets.

- **H-028 INCONCLUSIVE (2026-11-02):** 1 trigger day (PMUS ≥2c move) in 14 days, 1/1 concordant — the ≥70% concordance bar needs a sample that never materialized. Constrains: a lag test's trigger bar is also a sample-size bar — if the trigger fires once in two weeks, the test is unpowered by design; check the trigger frequency in the first 3 days and close early if the event rate cannot reach the bar.

- **H-035 INCONCLUSIVE (2026-11-02):** morning panel mean |dev| 1.10c (n=11), between the ≤1c reject and ≥2c predict bars, with the persistent E52 −2c / E49 −3c legs at least partly the H-054 rules spread. Constrains: a between-bars close on a rules-contaminated panel is INCONCLUSIVE, not a lean — and a leg-level dev that persists at −2 to −3c while the ladder mean sits at 1.1c is a rules-spread signature, not a segmentation one.

- **H-036 CONFIRMED (2026-11-02, structural only):** the Senate ladder's Σ sits persistently above 100c (morning mean dev +4.77c, n=11; 10 of 11 mornings outside 98–102c). Constrains: a confirmed Σ deviation is a standing property of the ladder's quoting, not a trade — the full 15-leg basket is fee-negative and the dev is spread across thin legs (Vinny's sum control). Do not cite a Σ confirm as an edge without the executability clause.

- **H-039 CONFIRMED (2026-11-02, no arming):** morning panel mean |dev| 3.08c (n=9), above the ≥2c bar, driven by the Oct 31 evening PMUS threshold collapse that persists into Nov 2. Constrains: a confirmed cross-venue dev with an Argon EXIT and unverified settlement equivalence is a measurement, not a trade — bias for action does not override a red-team EXIT. And the X=215 split check flipped back today (not robust to the low bound: [0.95, 1.90, 3.32, 3.80, 5.70]) — the artifact finding is read-specific, re-run it on every read.

- **H-040 CONFIRMED (2026-11-02, cheap control only):** cross-venue Σ gap mean |gap| 5.75c (n=8), but the gap SIGN-FLIPS (Nov 1 evening −3.5c, Nov 2 morning −4.5c after a week of +3 to +9c). Constrains: a Σ gap that flips sign is two independently over-rounding ladders, not a spread — a persistent |gap| with an unstable sign is a control, not an edge; report the sign trajectory, not just the mean |gap|.

- **H-042 CONFIRMED (2026-11-02, no arming):** Kalshi's House control sits persistently above its own seats buckets' implied majority (morning mean dev +4.08c, n=7; invalidation line never fired), and H-057 shows PMUS's own books are consistent (+0.1c) — the inconsistency is Kalshi-localized. Constrains: a rules-timing difference is not automatically material — the day-1 gate was resolved by quantifying it (a post-election seat change moves P(R≤217) by ~1c at ~1–2% probability, ~0.1c expected), so a small rules divergence does not block a verdict. And a confirmed dev with an Argon EXIT (T-014) stays unarmed — the red-team holds.

- **H-048 INCONCLUSIVE (2026-11-02):** panel mean |gap| 1.05c (n=10), between the bars, and the final fit's interior broke (SSE 69.27; E46 fitted 13.43 vs traded 20.5 after a +4c overnight jump). Constrains: a fitted-parameter test is only as good as its interior fit — when a leg jumps 4c overnight, the fitted rho chases it and the tail gaps become model noise; a rho-fit panel needs an interior-SSE gate (if the interior deviates >1c, the read is model noise, not a tail signal) before the tail gaps count.

- **Drafting (2026-11-02, Flash triage): early-month nowcasts are unanchored.** The November CPI nowcast (0.5415% on Nov 2) has almost no November data behind it — the ladder's implied mu ~0.19% is the market pricing the underlying run rate, not a stale October vintage. Flash killed the Nov-CPI-vs-nowcast pitch as lethal model error (1/5 mechanism). Constrains: never use a day-2-of-month nowcast as ground truth for a ladder test; a nowcast-based test needs the nowcast to have a full month of data behind it (the October nowcast, frozen and verified, is the template) or a stability gate that re-bases the dev when the nowcast moves.

- **Drafting (2026-11-02): the October 2025 CPI was never published (shutdown) — FRED returns "." for CPIAUCSL 2025-10-01, so the November YoY base-effect benchmark is uncomputable.** The YoY-ladder pitch died at the day-1 gate. Constrains: any YoY/base-effect design must verify the base month's index exists before drafting; a missing base month is a hard kill, not a data gap to work around.

- **H-064 REJECTED (2026-11-05, Vinny direction):** ladder monotone and unimodal on both reads (no violation, density mode [0.2,0.3) on both). Constrains: nested thresholds on one number are definitionally linked — a monotone/density check on one distribution is a consistency audit, not a component-to-aggregate edge. The T-016 mechanism needs a component outcome that causally determines part of an aggregate priced by a different flow; a single-distribution identity is the wrong generalization.

- **H-065 REJECTED (2026-11-05, Vinny direction):** bound holds with a wide margin on both reads (smallest gap OKC +7.85c, conditionals 37–67%, all plausible). Constrains: a definitional bound (P(title) <= P(conference)) is an implausible mispricing — no market prices a conference leg below the title-implied lower bound by enough to clear fees, because the bound is too obvious and the margin too wide. A cross-venue structure does not create a dislocation when the identity is definitional; the mispricing has to be one a real maker could actually make.

- **H-066 REJECTED (2026-11-05, Vinny direction):** both reads inside the normal vig range (sums 102.5c, ~100c), buy-all-NO fee-negative on both. Constrains: a sum-to-100% check is the sum-of-legs pattern the Oct 25 direction killed (no new sums after H-040, the cheap control). The T-016 generalization was misapplied — a sum is not a component-to-aggregate link.

- **Direction (2026-11-05, Vinny):** the T-016 mechanism is a component outcome causally determining part of an aggregate, priced by a different flow, with the joint consistency unenforced — e.g. a specific Senate race and the seats total, a data print and the policy leg it feeds, a front-month leg and the back-month leg on the same path. Definitional identities (nested thresholds, complementary probabilities, title-vs-conference bounds) and sums are NOT the model; they are the pattern the Oct 25 direction already killed. New hypotheses must name the component, the aggregate, the causal link, and the volatility window (race call, print, release, live game) where the repricing lag is tested — passive daily reads on a fixed clock are not enough; the test fires when the component moves.

- **Call lags market (2026-11-05, Vinny):** the race CALL lags Kalshi — the market moves on vote counts and news before AP/DDHQ calls it, so the call is a lagging confirmation, not the event. A lag test whose vol window is the call measures nothing (by the call the race leg is already at ~100/0 and the race book is closing, per H-061). The vol window is the race leg moving; the call feed is the settlement confirmation. Constrains: never anchor a repricing-lag test to a news-organization call timestamp — anchor it to the market's own price move, and use the call only to confirm the final outcome.

- **H-060 CONFIRMED (2026-11-07):** Nov 6 LAX metric 1.17°F clears the ≥1.0°F bar (Nov 5: 0.90°F), so the H-044 width reject is model-sensitive by the test's literal bar. Constrains: the confirmation is narrow — n=2 of 6 city-days, LAX-only (NYC/CHI never fittable), and the metric collapses to |ICON − GFS| (the ladder cancels), so what confirmed is model disagreement, not ladder sensitivity. A rerun needs a metric that keeps the ladder in it and a thicker book.

- **H-067 REJECTED (2026-11-07):** gap +0.2c on the 3rd read, inside the ±2c bar — the persistent-gap hypothesis fails by its own literal bar. Constrains: the gap series (−16.2 → +10.1 → +0.2) is a 26c whipsaw and H-073 sign agreement is 0/3, so the Nov 5 −16.2c print was a flow overshoot that corrected in 48h, not a tradeable dislocation. A level gap needs a persistence bar AND a sign-agreement check; the successors are the move-correlation test (H-073) and the release-response tests (H-070/H-071).

- **Method (2026-11-07):** verify an event's close_time from the market object before time-scaling a benchmark (H-072: a wrong 14:00 ET close overstated the sigma dev by ~19pp); tape contracts live in `count_fp`, not `count` (H-063: the first write printed 0 contracts on a 483-trade day); and a signal test whose trigger never fires (H-063: 4 days, 0 scored observations, flows 49–64% YES) must report whether the bar was unreachable or the signal failed — different findings. Also: the SOCKS tunnel is healthy — `curl --socks5` resolves locally via sandbox DNS to a dead CGNAT IP and hangs, while `curl --socks5-hostname` works; `kalshi_client.py` already uses `socks5h://`, so only curl probes were misleading (see AGENTS.md).

- **Method (2026-11-08):** the second_opinion.py truncation artifact recurred on T-017 — Argon was fed only the first lines of each thesis bullet plus 'CURRENT STATE: no ledger rows', so its EXIT was driven by artifacts (it read the DRAFT status as a mandate not to trade, saw no panel numbers, saw the N(0,3c) prior but not the two observations updating it). One reason had real substance under the artifact (the Deribit 08:00 UTC expiry vs the Kalshi 17:00 ET close is a genuine basis risk). Constrains: read the transcript in gemini_logs/ before reporting ANY Argon verdict (the poll/delivery payload has contradicted the transcript before); an EXIT driven by truncation is a hold, not a kill — the thesis stays DRAFT and a full-text re-run is a parent decision (T-014 precedent), not an arming step.

- **H-063 (2026-11-09, Method):** never silently change a panel's metric mid-test — the Nov 8 row was first scored on the CONTRACT share (95.9% YES, a would-be signal) while days 1–5 used the TRADE-COUNT share (65.3%, below the ≥70% bar); the contract share is whale-driven (one 21,728-contract YES print = 78.6% of the day's contracts; ex-whale 81.1%), so the panel stands at 0 scored observations in 6 days and the contract share is preserved as a secondary observation for the Nov 11 verdict. Constrains: a panel's metric is fixed at test start; a second metric can be recorded alongside, but it cannot re-score past days or change the verdict bar mid-test — and a count-based flow measure is the right primary on a tape where one print can be 78% of the day's volume.

- **Deribit mark_iv (2026-11-09, Method):** Deribit's `mark_iv` is already in percent (36.17 = 36.17%, not 0.3617) — dividing by 100 understates the IV by 100x and fabricates a compression signal; three bad rows were deleted and re-run corrected. Constrains: verify the units of any options API field against a known value (ATM IV ~35% for BTC) before computing a dev; a unit error on the benchmark is a model error that looks exactly like a market dislocation.

- **Egress tunnel (2026-11-09, Structure):** the CA egress tunnel was down twice on Nov 9 (two agents hit `127.0.0.1:11080 not accepting connections`); `scanner/egress_ensure.sh` self-healed both times. Constrains: the tunnel is the single point of failure for every restricted-category read — the GCP move (watcher runs on kalshi-egress-1, polling directly from the LA IP) removes it for the watcher, but the daily job's reads still route through it; a read that fails on tunnel-not-accepting is a transport error, not a market signal, and must be retried via egress_ensure, not recorded as NULL.

- **Catalyst dates (2026-11-09, Method):** the Nov 7 catalysts note carried TB@CHI as "tonight" when it had already kicked Sun Nov 8 17:23 PT and was finalized on Kalshi (counted in the Nov 8 H-056 panel) — tonight's game is BUF@MIN. Constrains: verify game dates against the live Odds API feed, not a week-old note; a stale catalyst date silently double-counts a game or misses one.

- **H-072 day-3 (2026-11-09, Pricing):** the Monday close compressed +2.1% vs −35.6%/−39.5% on the weekend closes — the compression is day-type-dependent, not persistent; H-078 (weekend-vs-weekday split) is the adjudication. Constrains: a panel that mixes weekend and weekday closes averages two different regimes — split by close day before judging persistence; a "compression" that only appears on weekend closes is a calendar artifact, not a market mispricing.

- **H-045/H-052 INCONCLUSIVE (2026-11-10, Pricing):** both panels closed between bars (headline −0.0233pp n=13, core −0.0264pp n=10) and the print adjudicated the direction: Oct CPI +0.4%/+0.3% vs ladder mus 0.21%/0.18–0.19% and nowcasts 0.2421%/0.2114% — the nowcast was closer on both legs, so the ladders' persistent sub-nowcast dev was in the WRONG direction (the market sat below the nowcast while the print came in above both). The frozen mu is real as a level (9 days unmoved) but it was not a mispricing against the nowcast — both anchors were far below the print, and the Reuters survey consensus (0.3%/0.2%, S-049) missed by the same 0.1pp. Constrains: a between-bars close on a dev-vs-nowcast test means the ladder tracked the nowcast within noise; do not re-run the same design on the Nov ladder — H-068/H-077 already are the Nov version, and their bar is convergence, not a level dev.

- **H-056 REJECTED (2026-11-10, Structure):** injury n=24 mean |dev| 0.78c vs clean n=30 0.38c, gap 0.40c — both bars missed, and the injured team sat below consensus in only 2.5/7 games (no direction). Constrains: a pre-game headline injury is already in the sportsbook consensus by the time the Kalshi book is read; headline-news amplification tests need a stronger trigger (in-game injury, QB out mid-game) or a bigger sample — a headline alone does not move the Kalshi NFL book beyond clean-game noise.

- **H-058 REJECTED (2026-11-10, Pricing):** the headline-core wedge is glued (n=7, mean +0.0007pp, all |dev| ≤0.02pp) through two real energy moves (gasoline −2.6% w/w, WPSR 222 MBBL draw) — both ladders are co-integrated to the same frozen nowcast vintage. Constrains: a wedge between two ladders on the same underlying print is not a pair — both legs price the same nowcast; relative-value needs two legs with independent pricing flows, not two views of one print.

- **H-062 INCONCLUSIVE (2026-11-10, Pricing):** the NBA book trades ~1c wide on average (90 legs, weighted mean 1.02c) but NEVER ≥3.5c in 90 legs — the mean leg cleared and the tail-leg condition never fired. Constrains: a mean-only confirm bar is not enough for a fade hypothesis; the bar must include a tail-leg condition (which it did — and it saved us from trading noise). A ~1c average dev is a measurement of book thinness, not an edge: after the ~1.7c taker fee + 2c spread, nothing is tradeable.

- **H-073 REJECTED (2026-11-10, Method):** Kalshi's Dec leg does not track FedWatch moves same-day (sign agreement 1/4, max 2/5 — arithmetically forced four days early), but the S-043 COT read reframes the 0/3 start: the futures moves Kalshi 'failed to track' were positioning unwinds (speculators slashed net longs 381,747 contracts in the week to Nov 3), not information. Constrains: a move-correlation test needs the benchmark's moves to be information-driven; when the benchmark is a positioning unwind, non-tracking is the right answer, not a dislocation — always check the COT before judging a futures-benchmark gap.

- **H-074 first IV-move day (2026-11-10, Pricing):** Deribit ATM IV moved +6.58pp (36.09% → 42.67%) but the Kalshi sigma over-responded (ratios 142.3% literal / 149.7% T-corrected) — the ladder repriced on the index crash (BTC −$2,045 overnight) and realized vol, not just IV. Constrains: an IV-sensitivity test on a crash day confounds IV with realized vol; the clean IV-move days are the ones WITHOUT a big index move. Also: the first write of the ratios was decimals (1.4/1.5) not percent — corrected in place; ratios are percent, always.

- **Print-window anchoring (2026-11-10, Method):** the 05:35 PT one-time read's H-070/H-071 rows computed deltas vs the Nov 5 baseline (ratio 15.0, betas 0.62/−0.54), not the print window; the corrected print-window rows (pre-print Nov 9 levels → post-print) supersede them (dKalshi +6.5c, Jan beta 2.38, Mar beta 0.31). Constrains: a release-response test must anchor deltas to the PRE-PRINT level (Nov 9 close), not the test baseline — record both the pre-print and post-print levels in the row, and flag any row whose baseline is not the pre-print level.

- **H-075 day-4 (2026-11-10, Structure):** on a shared macro catalyst both venues reprice together — PMUS hike25 +8.0c and Kalshi H25 +6.0c on the hot print, gaps 0.0c on both legs, panel mean |gap| 1.25c over 4 days (inside the ≤2c REJECT bar). Constrains: cross-venue gaps appear on slow drift days, not on print days; the arbitrage window, if any, is in the drift between prints, not the print itself — a same-outcome pair on both venues is a drift test, not a release test.

- **H-046 REJECTED (2026-11-11, Pricing):** the ladder beats the NWS forecast against ASOS actuals by 1.05°F (MAE 0.89 vs 1.94, n=16, ladder wins 13/16) — the prediction (ladder WORSE by ≥0.5°F) inverted. The H-004 warmth bias (+1.66°F vs forecast) is largely forecast error, not market error: NWS underforecasts (worst on LAX, 4–6°F misses) while the ladder tracks actuals. Constrains: a bias-vs-forecast gap is not an edge without a skill read against actuals; any future weather-bias trade needs the H-046-style skill panel first, and a ladder that is warm vs the forecast AND closer to the actuals is a forecast failure, not a market mispricing.

- **H-063 INCONCLUSIVE (2026-11-11, Method):** the ≥70% trigger fired once in 7 days (base rate 1/7), so the 4-of-5 confirm bar was unreachable by design — the verdict is INCONCLUSIVE (unpowered), not signal-failed. Dec-H25 taker flow lives in the 49–66% YES band on ordinary days and only clears 70% on a print day, when the flow IS the repricing. Constrains: a flow test's verdict must state whether the bar was unreachable (no signal days) or the signal failed (signal days, wrong direction) — they are different findings; and a trigger that only fires on the news it would predict cannot be scored cleanly — future flow tests need a lower trigger or a longer window, and must exclude print days from the scored sample. Also: the count-share convention held (Nov 10 flow 66.6% by count vs 74.2% by contracts) — the contract share is whale-driven and stays the secondary.

- **H-080 REJECTED at the gate (2026-11-11, Method):** the Nov 10 ZQ close showed the Dec hold at 0.0% (below the 8% gate), so H0 at 3.5c was fairly priced and the candidate died before capital — the test worked as designed. The stale-benchmark risk (pre-print FedWatch hold 16.0%) was eliminated by the gate, and the "missing 10c" in H25+H0 was H26 all along. Constrains: a candidate built on a pre-event benchmark must carry a conditional gate that re-checks the benchmark after the event, before any entry; a gate REJECT is the test working, not a failure — record it as such and do not re-propose the same leg on the same stale benchmark.
