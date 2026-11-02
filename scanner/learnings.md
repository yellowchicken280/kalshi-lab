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
- **The book can underprice the realized outcome (H-005).** Sept CPI
  printed 0.59% vs 0.52% fit-implied mu. Fitted-distribution fairs are
  only as good as the interior legs' information.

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

---

*Entries below are newest-first. Each: hypothesis, verdict date, one-line
lesson, and what it constrains going forward.*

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
