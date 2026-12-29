# Kalshi Lab Methodology

Operating methodology for the prediction-market experiments. Rigor scales
with dollars at risk. Adopted 2026-10-12.

## 0. Principles

1. **Pre-register decisions before data.** Write down what would confirm,
   reject, or kill an idea *before* running the numbers.
2. **Rigor scales with stakes.** A PROPOSED hypothesis costs nothing; a
   live dollar needs evidence.
3. **Kill fast, graduate deliberately.** Most ideas die; the process should
   make dying cheap and graduation meaningful.
4. **Every edge decays.** Track viability continuously. The market learning
   your trick is the default outcome, not a surprise.
5. **One ledger of truth.** hypotheses.md, theses.md, calibration.jsonl,
   the journals. If it isn't written down, it didn't happen.
6. **Vinny can override any gate.** He's the PM. The methodology advises;
   it doesn't veto him. Overrides get a note and still get scored.
7. **The market is efficient until proven otherwise (2026-10-21).** The
   default explanation for an apparent dislocation is that our model is
   wrong or the price is fair — not that free money is sitting there.
   Ideas are screened for *viable, profit-plausible* edges at proposal
   time, not collected on speculation and sorted out later. Firm evidence
   still gates every real-money trade; the viability screen gates what
   earns the evidence-gathering effort. Deadlines and iteration over
   churn: work ships against dated deliverables (sprints), not open-ended
   accumulation.
8. **Fix first (2026-11-21, Vinny).** When something fails, the first
   instinct is to fix it — diagnose + one bounded repair attempt — not
   just record the miss. Record only after a fix attempt fails, with the
   diagnosis and what was tried.
   - *Scope: infrastructure failures only* — call failures, script
     crashes, stale feeds, broken scrapes, missing data, timeouts. A
     `second_opinion.py` run that returns NO VERDICT because the call
     itself failed (crash, timeout, unparseable reply) is an
     infrastructure failure; a returned verdict is not.
   - *Bounds, per failure, in-run:* one bounded repair attempt —
     diagnose the cause, apply the smallest fix addressing that cause,
     verify the fix worked. Transient failures (rate limit, timeout,
     empty response) get one retry with backoff before the repair
     attempt counts as spent. Do not loop retries; do not escalate a
     repair into a redesign mid-run.
   - *If the fix needs Vinny:* ask him that same run with the exact
     action and time estimate (same rule as §1 fix-or-kill).
   - *If unfixable in the run:* record the diagnosis + the attempted
     fix + a fix-or-kill deadline (≤3 days; benchmark fallbacks 48h) —
     the §1 "No limbo" rule. The entry goes BLOCKED, never silently
     TESTING.
   - *Never retried until green:* red-team verdicts (KILL / REVISE /
     PASS) and harness gate refusals are RESULTS, not failures. A
     verdict is never re-run to shop for a better one (the §2
     one-revision rule and the arming journal enforce this;
     `--allow-fresh` is only for a genuinely revised thesis or a fresh
     check, recorded in the journal). The T-018 full-text re-runs were
     Vinny-approved exceptions, not the norm. A gate refusal is
     reported with its reason, never worked around.

## 1. Hypothesis lifecycle (research — no money)

Triage winner → TESTING (same run) → CONFIRMED / REJECTED / INCONCLUSIVE

**No waiting room (2026-10-28, Vinny).** The old PROPOSED stage is
retired. A triage winner enters TESTING in the same run that triages
it, and the first read is attempted in that same run. If the first
read cannot be collected, the entry records the failure and stays
TESTING with a blocker flag. The only honest pre-verdict states
besides TESTING are QUEUED (test window opens on a named future
date, with a named read owner and a confirmation deadline) and
BLOCKED (a needed data source is unavailable, with a kill date
after which it goes STALE). PROPOSED was a stage with no gate
behind it: it cost every winner a day, and it parked blocked and
blown-window items (H-025 sat PROPOSED for 10 days after its
window blew) where nobody had to kill them.

**PROPOSED requires:** mechanism (who misprices and why), falsifiable
metric + window + sample size, catalyst anchor 1–4 weeks out, credit cost
if any. Plus two new lines:
- *Pre-registered decision rule:* "CONFIRMED if ___, REJECTED if ___."
- *Base rate:* one sentence on how often this kind of edge is real.

**Viability screen (2026-10-21 — Vinny: "is this likely to be a real
viable edge that we can profit from," asked at proposal time, not after
a week of collection).** Every drafted candidate must carry three extra
lines before it may enter triage:
- *Counterparty:* who is on the other side paying us, and why do they
  persistently accept the losing side (flow, hedging, attention,
  constraints) rather than correcting the price?
- *Why it survives:* why hasn't this been arbed away — name our
  structural angle (data nobody cross-checks, venue pair nobody wires
  together, model-vs-ladder consistency, speed, patience/capital
  lockup others won't bear). "Nobody noticed" is not an answer on a
  listed, liquid market.
- *Economics:* expected edge vs round-trip fees + spread, in cents, and
  the rough capacity. If the honest expected edge is inside the fee
  floor, the candidate dies at drafting.
A candidate that cannot fill in all three gets exactly one same-run
revision to fill the gap (constructive red-team, §2): a pitch that
fails the screen gets a one-line "what's missing" note with it, so the
drafter can make that one revision in the same run. If it still cannot
fill all three after that revision, it dies at drafting and is noted
in one line in the daily report (dead, not recycled). The same bar
applies to source proposals: a source must name the profitable edge it
feeds, not just data we lack.

**Trade-shaped drafting (2026-10-28).** A trade-track candidate must
also name, at drafting, the exact leg(s) and side it would trade, the
current spread, the taker fee at that price, the size at the
probationary cap, and the execution route (marketable, or a quoting
plan if the edge is maker-only). A candidate that cannot fill that in
dies at the viability screen. Epistemic / validation candidates are
welcome on a separate validation track, but they do not count toward
sprint trade slots and do not delay a trade-track graduation.

**Executability-first triage gates (2026-11-20, Vinny-approved revamp).**
A trade-track pitch must carry, at entry, as numbers, not prose: leg
ticker, side, live ask/bid, spread, fee, size at the probationary
cap, net edge in cents, and execution route. A pitch missing any of
these is validation-track only, or dies at triage — the drafting bar
above is enforced as numbers, not as a prose claim that the numbers
exist. Net edge floor (revised 2026-11-23, Vinny): trade-track requires
net edge >0c at execution — +EV after fees, the same bar as live
entries (2026-10-21). The 5c floor is retired: it killed a +4.7c +EV
candidate (the Nov 22 Sunday wings fade) at triage. Thin edges are
screened by the arming gates instead (bayes posterior mean >0,
P(θ>0) ≥ 0.70, fresh executable read at graduation, clean red-team),
not by a triage floor. Infrastructure check at
triage: if the trade needs a harness, protocol, or feed that does not
exist yet, the entry is QUEUED behind the build — with a named owner
and a date — not TESTING on a hope; the build becomes the deliverable.

**Catalyst coverage (2026-11-20, Vinny-approved revamp).** The 2/day
floor stays: five pitches, top two enter TESTING. Alongside it, every
dated catalyst in the next 14 days (catalysts.md) must be covered by
≥1 entry, and an uncovered catalyst gets a pitch slot. Pattern-mining
from panels is a secondary source; the catalyst calendar is the
primary one.

**Pitch slots serve the catalyst calendar first (SPR-004, 2026-11-21).**
At least 1 of the 2 daily entries must be trade-track with a recurring
trigger or a dated catalyst within 14 days. The other slot may be
validation-track, but only if it names the trade-track entry it
adjudicates (H-089/H-101/H-102 style). Validation-track work that
cannot produce a trade within 28 days is time-boxed to 1 entry/day
and never displaces a trade-track slot.

**Pause new entries in dead families (SPR-004, 2026-11-21).** No new
entries in sums, sports level gaps, or cpi-ladder as currently framed
— unless new evidence revives them. The daily job's triage already
enforces the dead list from learnings.md / the scoreboard (DEAD:
sums, attention); a pitch in a dead family must name the reviving
evidence at drafting — what changed in the regime or the design since
the family died — or it dies at triage.

**Graduation ownership (2026-10-28).** A passing panel with no thesis
draft is a process defect, not a quiet ledger note. Any TESTING
hypothesis with >=2 observations above its bar and a catalyst within
14 days, or whose stated pre-arm bar is met (below), gets, that same
day, a thesis draft + bayes_arm plan + Argon red-team queued, checked
by the hypothesis cron. The Oct 28 miss is the standing example:
H-042 passed the probationary numeric gates on 2 observations and no
draft, plan, or red-team was ever run.

**Pre-arm bars and contingent theses (SPR-004, 2026-11-21).** Every
trade-track entry must name a **pre-arm bar**: the evidence threshold
that, if met before the catalyst, triggers a same-day thesis draft +
bayes_arm plan + red-team — the graduation check above is extended
from "2+ observations above its bar" to "the entry's stated pre-arm
bar". **Contingent theses** (pre-registered trigger + design
red-team, reviewed before the catalyst) are the mechanism for
single-event catalysts (prints, FOMC) where the trade window IS the
event. The bayes gates and the red-team PASS still apply at arming;
the change is WHEN the thesis can be drafted, not the bar it must
clear. This is the structural fix for the §2.2 finding in
`scanner/sprints/spr004-alignment-2026-11-21.md`: every trade-track
hypothesis's trade window preceded its verdict, so by the time a
thesis armed, the catalyst had passed. Pre-arm bars written
2026-11-21: H-088 (Dec 1), H-090/H-098 (Dec 4), H-096 (Nov 25 /
Dec 4).

**Graduation fresh-executable-read rule (2026-11-20, Vinny-approved
revamp).** When a hypothesis CONFIRMS, the thesis draft re-derives
the trade economics from that morning's books — ask, size, fee, net
edge — before anything is armed. Entry-time numbers do not carry
forward: a CONFIRMED panel says the effect is real, not that the edge
is still harvestable at size after fees.

**Benchmark fallback trigger (2026-10-28).** Any benchmark source
failing 3 consecutive days automatically becomes a fallback-build
task due within 48 hours, owned by the hypothesis cron,
Argon-reviewed before commit. A note in a memo is not a fallback plan.

**Quota guard (2026-10-28).** No quota-dependent candidate enters
triage while the paid quota is under 20% or at 0; free sources fill
the gap until a reset is verified live, not assumed.

**WIP discipline (2026-10-30, Vinny: cap lifted).** The 10-entry
trade-track TESTING cap from 2026-10-28 is REMOVED — Vinny called it
arbitrary, and the Oct 30 run's 15 TESTING entries are no longer a
violation. No count cap on TESTING entries; the binding discipline is
hard windows with a verdict at close, graduation the same day a panel
clears, and fix-or-kill for broken tests, not a number.

**Triage reweight (2026-10-28).** Flash scoring puts executability,
catalyst proximity, and dollars at the probationary cap first;
novelty and falsifiability stay, but they no longer outrank a
candidate that cannot be traded. A winner that is not trade-shaped
is reported as a validation winner, not a trade candidate.

**Quick wins, implemented 2026-10-28 (Vinny approved).**
- Shared snapshot: scanner/shared_snapshot.py fetches the Senate
  seats ladder, House seats buckets, Senate/House control, World
  Series legs, and Fed decision legs ONCE per cycle into
  results/snapshot_latest.json; every panel derives from it
  instead of re-fetching. Argon-reviewed (v1 BLOCKERs fixed, v2
  MINOR with no BLOCKERs, MINOR fixes applied) and test-run
  2026-10-28 (70 books, 0 errors).
- No per-run scripts: watch runs must not create
  scanner/watch_batch_*.py files, commit per-run scripts, or
  Argon-review them. Reusable scripts only, reviewed before commit.
- Logs out of definition files: theses.md holds definitions,
  verdicts, and arming decisions only; hypotheses.md holds current
  state, latest numbers, panel summaries, and verdicts only.
  Run details live in results/*.jsonl and the memory one-liner.
- FedWatch failure cache: results/fedwatch_status.json, owned by
  the shared snapshot's one FedWatch attempt per morning cycle.
  At 3+ consecutive failures under 24h old, panels skip the pull
  and use last_good_* fields labeled stale, instead of retrying.
- Two-stage drafting: five one-paragraph pitches to Flash first,
  full ledger entries only for the top two, entered as TESTING
  the same run.
- Staggered mornings: daily scan moved to about 08:00 PT, before
  the 08:46 hypothesis job, so the hypothesis job reads the
  scan's snapshot instead of racing it.
Deferred items, addressed 2026-10-28 (Vinny: "lets address what
changes u deferred and whats the blocker on each").
- Calibration / Kelly / CLV cadence. Blocker was not a tool limit,
  it was an unspecified sampling resolution: the designs never
  said what resolution the November comparison or the CLV
  measurement actually needs. Resolution, now in the watch body:
  calibration upserts and Kelly rows only on the 14:12 PT run
  daily, on any run where an order was actually placed, and on
  any run where a thesis is within 24h of settlement (so the
  pre-settlement row is captured). Calibration upserts overwrite
  each other, so 11 of 12 daily upserts were never scored; Kelly
  rows at 2h are autocorrelated, daily plus trade-day rows are
  the honest November sample. CLV snapshots only on the 14:12
  PT run daily plus the watch run immediately before a listed
  game's kickoff on game days; that keeps the kickoff-proximate
  snapshots CLV actually needs and cuts the quota burn from up
  to 12 credits/day to roughly 46/month.
- Source PROPOSED cap. Blocker was not the cap number, it was
  disposition plus ownership: a cap alone would freeze proposals
  and leave the 14-source backlog untouched, the same waiting-room
  disease. Resolution, now in the hypothesis job body: cap is 5,
  zero new proposals while at or over cap, trial-first order
  S-034, S-020, S-036, S-022, S-029, the rest kept PROPOSED with
  a named consumer, S-019 and S-014 flagged no-consumer and
  quota-blocked respectively, every PROPOSED entry carries a
  Nov 4 disposition deadline, and past deadline with no trial
  started it goes to DEPRECATED, not left PROPOSED.
- Weekly red-team scope. Blocker was the script, not the job
  body: second_opinion.py weekly hard-codes a full pass over
  every LIVE-ARMED thesis plus a high-thinking fair call on every
  unsettled absolute row, so a body instruction to "scope it"
  would have been ignored. Resolution, now in the weekly job
  body: do not run the weekly command; run per-thesis redteam
  and per-row fair calls only for theses and rows that changed
  since the last pass (open live position, newly armed, gate
  change, trigger fired, or row settled). Other live-armed
  theses get a one-line skipped_weekly note in the run log and
  stay tracked by the 2h watch. Correction: the old pass did
  NOT include T-012; its waste was 6 live-armed redteams plus
  fair calls on every unsettled absolute row, most for theses
  with no open position.
No gate, cap, or kill switch was changed in any of these three.

**Hard windows (2026-10-29, Vinny).** Every TESTING hypothesis now
carries a hard window end date in its ledger Status line. At window
close, the next hypothesis run must give a verdict or move it to
STALE, with a learnings entry — no silent extensions, no
continuations without a named new end date. A future proposal
without a hard window end date, a verdict bar, and a sample size
does not enter TESTING. QUEUED and BLOCKED entries carry
confirmation and kill dates under the same enforcement. This
closed H-010 (INCONCLUSIVE, thin kink), H-011 (REJECTED, no vol
premium), and H-033 (INCONCLUSIVE, benchmark dead), and bounded
the remaining open-ended entries: H-001 to Nov 8, H-003 to Nov 4
(schedule wide-release reads or STALE), H-004 to Nov 3 collection
with a Nov 4 verdict, and the Senate/House cluster to Nov 2.

**No limbo: fix-or-kill (2026-10-29, Vinny).** The old 10-day
STALLED / 21-day STALE passive path is retired because it let
broken tests sit for three weeks. Now a missed read is classified
the same run as NULL (expected, stays TESTING) or BROKEN (goes
BLOCKED with a diagnosis, a proposed solution, a named owner,
and a fix-or-kill deadline of at most 3 days; benchmark
fallbacks stay at 48 hours). If the fix needs Vinny, the job
asks him that same run with the exact action and time estimate,
and the test waits only as "waiting on Vinny: <action>" with a
kill date (its hard window, or 7 days after the ask, whichever
is earlier). At the deadline it is fixed and back to TESTING,
or unfixable and thrown away with a writeoff memo. A test is
collecting, being fixed with a deadline, or thrown away. It is
never in limbo. Applied Oct 29: H-001 BLOCKED (crash fix by
Oct 30, quota reset Nov 1, kill Nov 4), H-003 BLOCKED (schedule
wide-release reads by Nov 4, or STALE Nov 4).

**Bias for action and autonomous inputs (2026-10-29, Vinny).** If the
red-team is clean and the numeric gates pass, even if borderline,
ARM probationary — do not hold for more evidence. Hold only if the
red-team is EXIT or flags are unresolved, or a gate fails
mechanically. T-014 stays blocked because its red-team was EXIT.

**Gemini-nice-to-have rule (2026-12-29, Vinny).** Gemini review /
red-team / triage is a nice-to-have, never a blocker: when Gemini is
out of budget or otherwise unavailable, testing, code fixes, arming
(gate_check + Bayes), and execution proceed to the best of our ability
with self-review and tests standing in, and the Gemini review is owed
retroactively when budget/credit returns. Nothing dies on a Gemini
blocker alone (first application: PMUS NO-route + gate venue-blindness
fix Dec 29, H-211 kill date Dec 30). This supersedes any
review-before-commit precondition during an outage; the review itself
is not waived, only deferred.

**Red-team-later rule (2026-12-15, Vinny).** The red-team no longer
blocks arming: a thesis that passes gate_check (pre-redteam checks) +
Bayes arms and trades right away, and the red-team runs after — at the
next weekly pass, or when Gemini credit returns if it is out. A
post-trade red-team EXIT means exit the position; REVISE flags get
resolved in writing or the position comes off. This supersedes the
red-team-PASS precondition in §2 bar 5 / §2b(b) and the Dec 3 outage
arming block. First application: T-023 armed and filled Dec 15 (10x
Mar H25 YES @57c, probationary), red-team owed Dec 21.
T-003 arming is autonomous on a FLAG >=5c with settlement
equivalence and the paired harness, never legged alone; it is not
armed Oct 29 because its latest edges are -7c to -2c, no FLAG.
Senate model inputs are autonomous: expand senate_model.py to
consume polling, ratings, fundraising, or spending without
Vinny's permission, and tell him only if an external API, key,
or account action is needed. Supporting sources that feed a
current TESTING hypothesis or LIVE-ARMED thesis bypass the
PROPOSED cap of 5. Two new exploration directions per day is the
daily FLOOR, not a cap (2026-11-02, Vinny) — find two every day,
more when the material allows. Nov 4 deadline stands,
no extension assumed.

**Brainstorm triage (2026-10-16):** before anything is PROPOSED, draft
five candidates and run them past gemini-3.8-flash in one red-team pass
(mechanism plausibility, falsifiability, novelty vs the ledger, edge per
unit of collection effort, viability under the efficiency prior — Flash
is instructed to argue the market is right and the dislocation is our
error). The top TWO are PROPOSED; the rest are logged
in one line each so they aren't recycled. Transcript saved to
gemini_logs/YYYY-MM-DD_brainstorm-triage.md. Cheap skepticism up front
beats a week of collection on a weak idea. Breadth still matters, but
it is breadth across *viable* candidates: range widely among ideas that
clear the viability screen, and let the verdict bar do the rest of the
killing.

**TESTING:** collect data per the registered plan. Progress notes only —
no verdict-shopping, no moving the goalposts mid-stream.

**Verdict bar:**
- CONFIRMED: pre-registered metric met at pre-registered sample size,
  effect in the predicted direction, AND economically meaningful. For
  trading-relevant claims that means ≥2c after realistic fees —
  statistical significance without economic significance doesn't graduate.
- REJECTED: adequate sample, effect absent or wrong-signed. Dead is dead;
  don't re-run the same test hoping for a different answer.
- INCONCLUSIVE: underpowered or confounded. May re-test with a *better
  design*, not by repeating the same test until it passes.
- Multiple comparisons: we run ~15 hypotheses at once; at p<0.05 expect
  ~1 false CONFIRMED by luck. A lone marginal CONFIRMED needs a big
  effect or an out-of-sample repeat before it becomes a thesis.

**Daily pair discovery (2026-11-21, Vinny):** the Kalshi↔PMUS pair
registry is a feed, not a fixed list — it exhausts as events resolve
(the 13-pair registry built Oct 18–22 was entirely CLOSED by Nov 21).
Discovery runs daily: kalshi-daily-scan step 0a runs pair_discover.py
--refresh every morning after the market-index refresh; new candidates
append to results/pair_candidates.jsonl with a timestamp and status
PROPOSED, both resolution wordings attached. Discovery never writes
pmus_pairs.json. Promotion happens only in kalshi-hypothesis-daily
step 2d, via pair_review.py, and only after actually reading both the
Kalshi rules_primary and the PMUS description and judging them the same
resolvable event — overlap is not equivalence (S-039: 0 of 5 equivalent
on the first screen). The equivalence reasoning is recorded in
--resolution as the audit trail; divergent pairs are rejected with the
reason recorded. A day with 0 new candidates is a null result, a
finding, not a failure. Known limitation: pair_discover.py's structured
matchers are hardcoded to 2026 (SENATE-26, CONTROLS-2026, KXGOV-26)
while Kalshi's 2028 races live under KXSENATE*/CONTROLS-2028-* — the
fuzzy fallback is the only 2028 path until the matchers are generalized
(follow-up code change, Gemini-reviewed before commit).

**Verification standard (SPR-004, 2026-11-21).** A strategy is
VERIFIABLY profitable only if all five hold: (a) the thesis was
pre-registered with a bar before the trade; (b) the trade executed at
a recorded price/size with fees; (c) realized P&L is journaled in
`live_trades.jsonl`; (d) the outcome is scored against the
pre-registered fair (calibration); (e) the edge is reproducible — the
same mechanism produces repeated trades, not a one-off. Every trade's
verification status (which of (a)–(e) is satisfied) is recorded in the
daily report's sprint scoreboard (kalshi-hypothesis-daily step 5).
The sprint's 95% deadline is Sat Feb 27, 2027: P(at least one live
trade executes under the gates) >= 0.95 by then; full reasoning, path
audit, and milestones in
`scanner/sprints/spr004-alignment-2026-11-21.md`.

## 2. Thesis lifecycle (strategies — money)

IDEA → PAPER → ARMED → SCALED

**IDEA → PAPER:** written trigger rule (exact entry conditions),
invalidation rule (exact exit conditions), max size. A thesis without an
invalidation rule doesn't paper trade. (This is already our practice.)

**PAPER → ARMED** — all six must hold:
1. ≥10 paper trades on the exact trigger rule, or ≥20 trading days of
   signal data.
2. Net paper P&L positive after realistic fees (taker fees modeled on
   both legs wherever the strategy crosses the spread).
3. Concentration: no single trade >40% of total paper P&L.
4. Mechanism intact: the "why" hasn't been explained away.
5. Gemini red-team returns PASS (independent validator; constructive
   red-team, §2 — a REVISE is a hold, not a clean pass; verify its
   claims against code/data before acting).
6. Average edge positive after round-trip fees — the +EV bar
   (2026-10-21, see §2c: required return is plus-EV after fees, not a
   multiple of fee drag).

**Constructive red-team (2026-11-20, Vinny-approved revamp).** The
red-team is a substantive gate, but its old job was only to kill — and
its instrument was broken: `second_opinion.py` fed Gemini a truncated
caricature of the thesis (header + ~14 lines), and three of the four
red-team EXITs (T-014, T-015, T-017) were artifacts of that truncation.
Two fixes, both live in `scanner/second_opinion.py`:
- *Full text.* The red-team (and fair) prompt now carries the entire
  thesis section, untruncated. The truncation question is retired
  permanently — no more full-text re-runs to second-guess a verdict.
- *Three-way verdict.* KILL | REVISE | PASS (old EXIT = KILL, old clean
  KEEP = PASS). The critic must (a) name the fatal flaw that kills a
  dead idea, (b) steelman the live core of a salvageable idea, and (c)
  name the exact repair that would make it testable. On REVISE it gives
  a structured repair list — each repair with PROBLEM (what is wrong),
  FIX (the exact change to the thesis, numbers, or evidence), and
  VERIFY (how the re-check will confirm the fix: which number, read,
  or ledger row). The verdict and the repair list are read from a
  fenced ```json block at the end of the reply
  (`{"verdict": ..., "repairs": [...]}`), never from
  prose: quoted verdicts in the critique ("VERDICT: PASS" in a quote,
  "KEEP in PAPER") cannot be mistaken for the verdict. Only the block
  whose closing fence ends the reply is parsed — never an earlier
  quoted block — which is why the parser is stdlib `json.loads` plus
  validation and nothing else. That three-way verdict is the ARMING
  verdict. A live-position check (scope "position", e.g. the weekly
  check) is binary — KILL | PASS only, single-round, no repair list
  and no re-score: a position either still has edge or it doesn't,
  and a REVISE reply to a position check is NO VERDICT.
  `parse_redteam_verdict()` parses that block and logs verdict + repairs
  to `results/second_opinion.jsonl`; a reply with no valid JSON block,
  or a verdict outside KILL/REVISE/PASS, is NO VERDICT, never a pass
  — do not arm on it.
- *One-revision rule.* Round 1 REVISE → the proposer revises ONCE per
  the repair list → round 2 re-scores (`--redteam-round 2`, where
  REVISE is not available). Round 2 (arming scope) is gated on the
  journal: it only runs after a logged round-1 REVISE for that thesis, and Gemini
  re-checks each round-1 repair's VERIFY item against the revised
  thesis — a blind re-check, or re-running round 2 after a KILL until
  a stochastic PASS lands, is not a re-score. A second failure is
  KILL. No third round. The arming journal gates both directions: round 1
  refuses to re-run after a REVISE (revise, then run round 2) or after
  a KILL (the thesis is closed), so no verdict can be shopped for.
  `--allow-fresh` bypasses either round-1 guard (after a REVISE or
  after a KILL) for a genuinely revised thesis or a fresh check, and
  the bypass is recorded in the journal. A REVISE with no complete
  repairs is NO VERDICT, not a verdict — it cannot unlock round 2.
  A failed run (NO VERDICT) never blocks a retry *by itself*: the gate
  reads the latest *decisive* record — so after a failed --allow-fresh
  re-run, the prior REVISE still governs; retry round 1 with
  --allow-fresh again, and do not run round 2 against the pre-rewrite
  repair list (the round-2 gate refuses it). (PASS is the only verdict
  that clears the bar; see (i) and §2b.)

Where it applies:
- (i) *Thesis red-team before arming.* §2 bar 5 and §2b(b) now read
  "PASS", not just "no fatal flaw": a REVISE is a hold, not a clean
  pass, until the one revision clears round 2. A PASS clears the bar
  only as the latest raw arming row for the current thesis text — an
  older PASS does not survive a rewrite, and a fresh check that
  returns NO VERDICT leaves the thesis uncleared until a fresh PASS
  lands. (Whether the text changed since the PASS is judged by the
  operator reading the journal against theses.md — the gate is
  operator-enforced: no arming or order-execution code reads the
  journal, only second_opinion.py itself, to enforce its own
  round-1/round-2 gates.)
- (ii) *Role-swap loop.* Muse red-teams Carbon's proposals with
  repairs on the (a)–(g) rubric; Carbon revises once; Muse re-scores.
  The daily job's role-swap step (step 3c) is updated to this
  one-revision loop — a Carbon proposal that fails its re-score is
  dead for the run, not re-proposed with a friendlier framing.
- (iii) *Flash triage.* Flash keeps ranking pitches; it does not run
  the repair loop. A pitch failing the viability screen gets the
  one-line "what's missing" note (§1) so the drafter can revise it
  once in the same run.
- *Weekly check.* The weekly red-team on LIVE-ARMED theses is a
  position check: KILL | PASS only, single-round (no REVISE, no round
  2, never journal-gated). KILL on an open position means the position
  has lost its edge and the thesis's own invalidation/exit rules govern
  (per §6 T2) — it does not require the idea itself to be wrong.
  Weekly and other live-position checks are logged with scope
  "position" (`--scope position`): a position KILL never closes the
  thesis and never blocks a later arming round — only "arming"-scope
  verdicts gate arming. The weekly check refreshes each ledger
  ticker's YES mid live before judging edge; theses with no ledger
  rows (e.g. pair theses) get no live-price context and the check
  leans on the run notes in the full thesis text instead. A weekly run
  with any failed or NO VERDICT red-team check exits non-zero.
- *Planned companion (revamp item 12a, not yet built):* a mechanical
  gate check by script — bayes math, cap math, guard consistency —
  that runs BEFORE Gemini sees the thesis. A thesis failing the
  mechanical gate goes back for revision without spending a red-team
  run. Until it exists, the red-team prompt's citation requirement
  (every reason must cite a ledger row, thesis line, or context quote)
  is the backstop against unverified numbers.

**ARMED:** live trading inside the hard guardrails (§6: 5%-of-portfolio
position cap with factor buckets, daily loss kill (max($10, 10% of portfolio)), kill switch).
Every order needs the thesis id; the thesis must be listed LIVE-ARMED.

**ARMED → SCALED:** not before calibration scores land (~November).
Sizing ramps on calibration evidence only (Brier/log-loss vs market,
realized edge per trade), phased, never on a calendar.

**Quoting rule (revised 2026-10-14, approved for live 2026-10-16 —
Vinny's direction).** Marketable-only is the DEFAULT for autonomous
execution, not a hard ban on resting orders. A thesis may quote (resting
orders) IFF it carries a written quoting plan: the fair-value source,
spread policy, per-side inventory cap, and stale-quote cancel conditions.
The plan clears the normal arming gates like any other strategy change —
no separate permission needed. The hard risk guardrails (§6:
5%-of-portfolio cap with factor buckets, daily loss kill, kill
switch) apply to quoting too. Template: `scanner/quoting.md` — copy it per thesis, fill in every
section, get it reviewed before the first resting order.
Rationale: "marketable-only" was a capability gap (no quoting engine,
no real-time fair-value feed, no inventory controls), not a principle.
Real-time fair-value feeds are an open exploration track, not a
written-off direction. The daily hypothesis engine already ranges over
any Kalshi market; execution flexibility should match that range as the
infra catches up.

## 2b. Probationary arming — short-fuse catalysts (ACTIVE since 2026-10-12)

The six-bar path needs ≥10 paper trades, which is infeasible when the
catalyst is under ~4 weeks out (the Nov 3 midterms are 3 weeks away as
of this writing). A methodology that can't touch the highest-value
near-term opportunities is incomplete. But "not enough time for 10
paper trades" must not become "trade on vibes." The probationary path
keeps every §1 requirement (mechanism, falsifiable metric, named
catalyst, pre-registered rule, base-rate sentence, invalidation rule)
and replaces only the *evidence bar* — with a Bayesian one.

**Eligibility.** Named catalyst <28 days out AND the full 10-trade path
is infeasible before it. (If 10 paper trades fit, use the full path.)

**The Bayesian bar** (`scanner/bayes_arm.py`):
- Parameter: edge θ in cents/contract, net of realistic fees.
- Prior: skeptical N(0, 3²), pre-registered. The market is efficient
  until data says otherwise; a 6¢ edge is a 2-sigma surprise, allowed
  but not assumed. An empirical-Bayes prior taken from a RELATED
  thesis's calibration history is permitted, but it must be named and
  justified in writing. "Strong conviction" is not a prior.
- Likelihood: paper edge observations (realized or marked-to-market,
  net of fees), each N(θ, σᵢ²) with declared measurement noise
  (default 2¢ for spread-crossing screens).
- Posterior: conjugate normal-normal update. With n=2 noisy
  observations the posterior barely moves off zero — that is the
  point. You cannot manufacture confidence; you can only fail to
  earn it, cheaply.
- Arm requires ALL of:
  1. posterior mean > 0¢ net of fees (the +EV bar, 2026-10-21 — see §2c),
  2. P(θ > 0) ≥ 0.70,
  3. Monte Carlo over the planned book (20k paths; each path draws θ
     from the posterior, converts to a true win probability, then
     draws the binary outcome — outcome variance, the dominant risk,
     is honestly represented): P(total probationary loss > 5% of
     portfolio value) ≤ 5%,
  4. Correlation control (below).

**Correlation control — the implosion guard.** The danger isn't one
unproven small trade losing; it's five unproven trades sharing one
hidden factor losing together. Every probationary position is tagged
with risk factors (e.g. `midterm-2026-poll-error`, `fomc-2026-10`,
`t003-pairs`). Within a factor we assume ρ = 1 — no diversification
credit without data. Caps (2026-10-21, unified with §6): a probationary
position's max loss ≤ max(2.5% of the venue's portfolio value, $2.50)
(half the standard cap, same floor shape), and it draws from the SAME 5% factor bucket as any armed
position in that factor — probationary and armed exposure to one
factor never stack past 5% combined. The daily loss kill (max($10,
10% of portfolio)) applies.

**Expiry and learning.** Probationary status dies at the catalyst —
no extensions, no "one more week." The realized edge is scored into
the calibration ledger and becomes the empirical prior for the next
thesis in the same family. Each election is unique; the prior is where
the lessons live. A probationary thesis that fails to clear the bar
twice in the same family is retired, not re-proposed with a friendlier
prior.

**Authority.** Activated by Vinny 2026-10-12; widened 2026-10-16:
a probationary thesis arms WITHOUT Vinny's tap iff (a) every numeric
gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
fees, P(theta>0) >=70%, Monte Carlo P(loss>5% of portfolio) <=5%,
factor-bucket/half-size gates), AND (b) a fresh Gemini red-team pass on the thesis finds no
fatal flaw (via `second_opinion.py`, full transcript in `gemini_logs/`,
verdict journaled) — under the constructive red-team (§2), PASS is the
only clearing verdict; a REVISE holds the thesis in PAPER until the one
revision is re-scored PASS, and a KILL closes it as not armed. Borderline gates don't block and don't queue —
they downshift: a narrowly-missed numeric gate keeps the thesis in
PAPER while more observations accrue and re-evaluates each run; a
red-team flag short of clean keeps it in PAPER until the flag is
resolved in writing. Every autonomous arming or hold gets one line in
the daily digest with the brief attached. The scoring machinery
resolves ambiguity, conservatively, in the open — nothing waits on
Vinny. Expiry and post-mortem rules unchanged.

## 2c. Required return: +EV after fees (hurdle retired as a gate,
## 2026-10-21 — Vinny)

**Current rule.** The required return for a live entry is simply:
expected edge positive after realistic fees (+EV bar). No cent floor,
no annualized hurdle gate. Executable trades have been so scarce that
a higher bar was rationing learning, not risk; the controls that carry
the safety load are the ones Vinny kept: mechanism + viability screen
up front, red-team, evidence gates for arming, factor-bucket sizing
(§6), and the $10/day kill.

**ARR is an outcome, not a gate.** 25% annualized is the portfolio
goal, deliberately NOT a per-trade requirement today. The mechanism
that gets us there is selection pressure later: while edges are
scarce we take every honest +EV trade; when candidate trades compete
for the same factor bucket or the same attention, we take the higher
expected-return ones first, and the portfolio's realized ARR rises
toward (and past) 25% on its own. `scanner/hurdle.py` survives as a
*measurement and ranking* tool — it computes the annualized figure
used for that ranking — but its output no longer vetoes a trade.

**History (kept for the record).** From 2026-10-12 to 2026-10-21 new
theses set triggers from a hurdle rate:

  required_edge = max(noise_floor, (price + fee) x hurdle x T / 365)

with hurdle 25% and a 2.0c noise floor. The reasoning (fixed cent
triggers ignore lockup time) remains true as far as it goes; Vinny's
2026-10-21 judgment is that at our scale the binding constraints are
edge scarcity, model risk, and correlation — not capital rationing —
so the hurdle retires to a ranking device.

Existing LIVE thesis triggers written under the hurdle convention are
re-based to the +EV bar at their next monthly viability review; open
positions are never re-judged mid-hold (no mid-position goalpost
moves: T-007/T-009's exit rules stay exactly as written).

## 3. Viability monitoring (does the edge still exist?)

Every live thesis gets a monthly health check on four dials:

- **Trigger rate** (triggers/week, trend). Zero triggers in 4 weeks →
  auto-demote to WATCH. A dead trigger rate is the market telling you
  it learned. (This is where T-009 sits right now.)
- **Realized edge per trade** (rolling mean net P&L per live trade).
  ≤0 over the last 10 trades → pause new entries, review. Distinguish
  "no edge" from "bad luck" with the calibration data, not vibes.
- **Calibration drift.** Our fair's Brier score vs the market's, over
  time. If we no longer beat the market's implied probs, the model is
  stale — update it or demote.
- **Spread regime.** Median spread on traded legs vs the paper period.
  >2x wider → the edge may exist but be unharvestable. Demote to WATCH.

Demotion isn't death: WATCH theses keep their data pipelines. Re-arming
needs fresh evidence, not a re-vote.

## 4. Anti-overfitting rules

- Pre-registration (§1). No changing the metric after seeing the data;
  if the design must change, it becomes a NEW hypothesis.
- Backtest standard (2026-10-08): lookahead audit, realistic slippage,
  walk-forward, doubled-cost survival, multiple regimes, stress test.
  Small-money forward testing preferred over backtests.
- One dataset, one conclusion: don't test five variants on the same data
  and report the best.
- Independent validation: Gemini red-team before arming; the us-vs-Gemini
  scoreboard (gemini_disagreements.jsonl + calibration ledger) keeps
  score on who's right.
- Journal everything: paper_trades, live_trades, calibration,
  disagreements. The November review scores all of it.

## 5. Deliberately lightweight (what we DON'T do)

- No committee reviews. Vinny + the ledger + Gemini is the review.
- No formal power calculations for exploratory work; "adequate sample"
  is judged honestly at verdict time.
- No ban on intuition-led ideas. A hunch with a mechanism becomes a
  PROPOSED hypothesis like anything else — it just has to survive the
  same gates.
- Process never blocks a Vinny override (§0.6).

## 6. Decision authority (who decides what, especially when Vinny's away)

Authority follows reversibility x stakes, not task type. Four tiers:

**T0 — Autonomous, silent.** Read-only research, data pulls, bug fixes,
hypothesis proposals, journaling, Gemini consults. Logged, not reported.

**T1 — Autonomous, logged.** Demo-money actions. New PAPER theses, paper
trades, parameter tweaks inside guardrails, new data reads. One line in
the daily digest.

**T2 — Autonomous within bounds.** Real money inside the pre-approved
hard guardrails (sizing rule below, daily loss kill at max($10, 10%
of portfolio),
kill switch armed; marketable-only by default per the quoting rule). This is the tier that lets the lab
run while Vinny's out:
- Live trades on already-armed theses: autonomous, as today.
- Arming a NEW thesis (paper -> live): autonomous IFF all six §2
  graduation bars clear mechanically (10+ paper trades, fee-adjusted
  profit, concentration <40%, edge +EV after fees, Gemini red-team clean) AND
  the "mechanism intact" call is unambiguous AND it's on an approved
  venue inside that venue's guardrails. The §2b probationary path is
  likewise autonomous IFF all its numeric gates pass mechanically AND
  a fresh Gemini red-team pass is clean. Judgment calls don't queue —
  they resolve conservatively and in the open: a bar that's a close
  call keeps the thesis in PAPER while more evidence accrues (never
  silently, always with a digest line saying which bar and why); a
  red-team flag keeps it in PAPER until resolved in writing. The
  direction of every close call is toward less risk, and the ledger
  shows the work.
- Demoting a thesis to WATCH via the §3 viability dials: autonomous.
- Red-team EXIT on an OPEN position: follow the thesis's own
  invalidation rules mechanically. Invalidation tripped -> exit per the
  written rule. Not tripped -> hold. No improvisation.

**Sizing rule (2026-10-21 — Vinny, replacing the founding static
caps).** Position size is a percentage of the portfolio, not a
contract count or a fixed dollar amount:
- **Per-position cap:** a position's max loss ≤ 5% of the venue's
  portfolio value (Kalshi cash + position value on Kalshi; PMUS balance
  + position value on PMUS), marked at order time. Cheap contracts
  therefore mean more contracts; the cap scales as the portfolio grows
  or shrinks.
- **$5 floor, both venues (2026-10-21):** the cap is max(5% of the
  venue's portfolio value, $5) on Kalshi AND PMUS alike — one rule,
  consistent. The floor exists because the PMUS book is small
  nominally (~$41, so 5% alone would be ~$2); on Kalshi the 5% already
  exceeds $5, so the floor changes nothing there today. It keeps a
  small book tradeable, and the 5% takes over as a book grows. This is
  a sizing accommodation only: PMUS is an equal venue (same tiers,
  graduation bars, thesis gate, red-team standard). Probationary caps
  inherit the same shape: max(2.5%, $2.50).
- **Factor buckets:** positions that share a settlement driver AND
  direction (e.g. four positions that all pay on higher-than-expected
  CPI) aggregate into ONE 5% bucket — within a factor, ρ=1, no
  diversification credit. Uncorrelated positions (different drivers)
  each get their own bucket. Every thesis declares its factor in
  `scanner/factors.json`; the harnesses enforce per-position and
  per-factor caps from the journals.
- **5% is a ceiling, not a target.** Actual size scales with relative
  attractiveness (edge per unit risk, evidence quality) and total
  factor exposure; the thesis entry states its intended size and why.
  Most positions should be well under the cap.
- Probationary positions (§2b) cap at half: 2.5%, inside the same
  factor bucket.
- **Daily loss kill (revised 2026-10-21):** max($10, 10% of the
  venue's portfolio value) of realized losses per venue journal per
  day trips the kill. Rationale (Vinny): with a max position of ~$13,
  one full-size position resolving against us must not trip the kill —
  the kill exists to stop a bleeding day, not a single loss. On Kalshi
  today the threshold is ~$26; on PMUS the $10 floor binds. The kill
  switch itself is UNCHANGED.

**Venues (treated at the same level).** Kalshi and Polymarket US
operate at the same level: same tiers, same graduation bars, same
thesis gate. Per-venue guardrails mirror each other: the sizing rule
above (per-venue portfolio denominators; both venues use
max(5%, $5)),
$10/day
realized-loss kill per venue
journal, marketable-only by default per the quoting rule (resting
orders allowed under a written quoting plan). One kill switch
(~/.kalshi/kill_switch) halts every venue. Each venue has its own
limit-enforcing harness (`live_trade.py`, `pmus_trade.py`) and its own
journal; the books never mix. New venues don't need permission — they
need infrastructure: a venue goes live autonomously once it has a
limit-enforcing harness, its own journal, mirrored guardrails, and
working keys. Until then it's paper-only, which is autonomous too.
(International polymarket.com stays reference-only: no trading infra
exists and none is planned.) PMUS live orders additionally require the
key-rotation interlock (`~/.polymarket_us/key_rotated`): no live PMUS
trading until the exposed Oct-2026 key is rotated.

**T3 — Vinny only.** Three things, and only these: anything sent,
filed, or posted under his name; widening the hard risk limits beyond
the current envelope (5%-of-portfolio position cap with factor
buckets, daily loss kill at max($10, 10% of portfolio) — the envelope as reset by Vinny on
2026-10-21) — tightening them is autonomous any time; removing or weakening
the kill switch. Everything else — ambiguous arming calls, new venues,
quoting plans, thesis graduation, pair execution — resolves through
the scoring machinery above, conservatively and in the open. While
he's away the remaining T3 items queue in the digest; the default is
deny-and-wait.

**Absence protocol.** When Vinny says he's out (a trip, a dead week,
whatever), set `~/workspace/user/absence.json` to `{"away": true,
"until": "YYYY-MM-DD"}` and the lab switches modes:
- No per-event chat reports at all. The 2h watch still runs every cycle;
  non-urgent output goes to a daily digest file instead of chat.
- Urgent (always reported, even in absence mode): kill-switch trip,
  daily loss kill hit, watch script failure, credential/security issue.
- T2 decisions made while he's away are logged with their evidence and
  flagged in the digest; nothing T2 is hidden.
- T3 items queue in the digest under "needs you."
- On his return: a "while you were out" briefing — P&L delta, every
  autonomous T2 decision with evidence, queued T3 items. Then
  `away: false`.

The design goal: a week of absence should look like a week of normal
operation in the ledger, plus a clean catch-up brief. If it doesn't —
if anything happened that the brief can't explain — that's a process
bug, fix it.
