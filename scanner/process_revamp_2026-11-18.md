# Bird's-eye view: why the lab isn't producing executable hypotheses, and a revamp

Date: 2026-11-18. Basis: full audit of the hypothesis ledger, H-001 through H-100
(97 entries; H-021/22/23 never entered). Prepared at Vinny's request after
T-018 was killed by its second Carbon EXIT and the Friday Nov 20 live-trade
deadline was missed on the evidence.

## 1. The funnel

| Stage | n | Conversion |
|---|---:|---|
| Entries | 97 | — |
| Reached TESTING | 91 | 94% (6 still QUEUED) |
| Closed | 76 | 84% of TESTING (72 verdicts + 4 STALE); 21 still open |
| CONFIRMED | 9 | 12.5% of the 72 verdicts (REJECTED 36 / 50%, INCONCLUSIVE 27 / 37.5%) |
| CONFIRMED → thesis | 3 | 33% of CONFIRMED (H-039→T-015, H-042→T-014, H-072→T-017) |
| All graduated theses | 5 | + T-013 (from INCONCLUSIVE H-033), T-018 (from TESTING H-092) |
| Graduated → LIVE-ARMED | 0 | **0%** |
| Live trades via the pipeline | 0 | **0% end-to-end** |

Live trades overall: 4 distinct theses in `live_trades.jsonl` — T-007, T-009,
T-012, T-016. All four predate the H pipeline or were Vinny-directed (T-016).
The 6 CONFIRMED entries that never graduated: H-017/H-036/H-040 (sums,
direction-dead), H-004/H-060 (weather, confirms not tradeable), H-049
(validation robustness check).

## 2. Where each entry died

67 dead H entries + 5 unarmed theses, classified by what actually killed them:

| Bucket | H entries | Thesis deaths | IDs |
|---|---:|---:|---|
| (a) data rejected the claim | 34 (51%) | — | H-003, 005, 006, 007, 008, 011, 012, 013, 014, 016, 018, 026, 027, 029, 030, 032, 034, 038, 044, 046, 050, 051, 053, 055, 056, 058, 067, 073, 074, 075, 077, 079, 080, 085 |
| (b) test never fired / unpowered | 9 (13%) | — | H-001, 002, 010, 028, 031, 061, 063, 069, 086 |
| (c) edge inside fee+spread floor | 1 (1%) | — | H-062 (mean dev 1.02c real, 0 legs ≥3.5c in 90 legs) |
| (d) red-team EXIT | 0 | 4 | T-014, T-015, T-017, T-018 |
| (e) execution / infrastructure gate | 8 (12%) | — | H-015, 019, 020, 024, 033, 041, 043, 047 |
| (f) window expired / stale | 2 (3%) | 1 | H-009, H-025; thesis T-013 (EXPIRED) |
| (g) other (between-bars, confounded, settlement gate) | 13 (19%) | — | H-035, 037, 045, 048, 052, 054, 057, 059, 064, 065, 066, 076, 078 |

Notes: H-074 is (a) — closed INCONCLUSIVE on a bar technicality, but the data
contradicted the claim (ladder over-responded 140%+ vs predicted
under-response). H-064/65/66 are (g) "Vinny's Nov 5 direction kill" — data
also showed no violation. H-015/019/024 are (e) (Odds quota exhausted, reads
attempted and blocked), not (b). T-015 is (d) with a §2b FAIL (posterior
−4.04c) in the clause; T-013 is (f) with the Oct 28 graduation defect (no
draft/plan/red-team ever run).

## 3. Diagnosis: six reasons we don't get executable hypotheses

**1. The arming gate is the binding constraint, and its instrument was
broken.** The funnel's narrowest point is CONFIRMED→armed: 0/5. Four of five
unarmed theses died on red-team EXIT, and three of those four EXITs were the
`second_opinion.py` truncation artifact — Carbon judged a truncated caricature
of the thesis, not the thesis. A known defect in the gate instrument survived
four arming attempts (T-014, T-015, T-017, T-018's first EXIT). The one
substantive re-check (T-018's second, full-text EXIT) still killed the trade,
so the red-team concept is sound — but the process kept re-running a
known-broken instrument instead of fixing it once.

**2. The pipeline optimizes for hypotheses, not trades.** Only 38/97 entries
carry a track label at all. Of the 22 trade-track entries, only 3 name an
explicit net edge in cents (H-091, H-096, H-097) and only 1 names a live ask
(H-068). The methodology's drafting bar (leg/side/spread/fee/size/route)
exists as prose but is not enforced as numbers. A hypothesis that can't name
its leg, price, size, fee, and edge at entry time is a research note, not a
trade candidate.

**3. Generation is pattern-mining, not catalyst-anchored.** Two new directions
a day, mined from panels and the mechanism library, produces a stream of
small backward-looking patterns. The edges found are mostly 1–3c, inside the
~3–3.5c fee+spread floor — real in the data, unharvestable at size. The
market is efficient at the scale the lab can measure, which is the default
prior Vinny stated; the edges that survive are either measurement artifacts
or need infrastructure that doesn't exist yet.

**4. Infrastructure debt blocks the trade cohort.** 7 of the 16 open
trade-track entries wait on named gates: H-096 (print-time read protocol +
intraday ZQ — forward leg GATED, archive gate UNSCOREABLE), H-097 (BTC-ladder
maker quoting harness — maker leg conditional, no live harness), H-098/H-090
(ZQ Mar strip — fallback file ends FEB 27), H-093/H-099 (5-day ladder listing),
H-081 (PMUS Nov CPI listing), H-100 (S-064 NWS feed, PROPOSED not trialed).
Screen-level: the `pmus_pairs` writer is stale (12/13 pairs, "kalshi book
one-sided"), so T-003 FLAG detection is blind. The pipeline generates trade
ideas faster than it builds the machinery to execute them, and the
executability check keeps arriving at entry time instead of triage time.

**5. Confirmation and arming measure different things.** A hypothesis
CONFIRMS on a statistical bar (e.g. |dev| ≥20% on 3 of 5 reads) that says
nothing about whether the edge is harvestable at size after fees. H-072
CONFIRMED and graduated T-017, but the trade died on basis risk the test
never measured. Graduation carries the entry-time economics forward instead
of re-deriving them from fresh books.

**6. The volume floor buys entries, not confirms.** Early cohort H-001–H-048
(45 entries, ~1.7/day): 14.6% confirm on closed. Recent cohort H-049–H-100
(52 entries, ~3/day): 9.7% confirm on closed — censored (40% still open), so
not a clean causal read; what is not censored is that the recent 52 produced
exactly 1 trade-track confirm (H-072) and 0 armed theses. Throughput doubled;
trade output stayed zero.

Two more patterns worth naming. **Effort is inverted against yield:** the two
largest families, cpi-ladder (10 entries) and sports (9), have 0 confirms
between them (0/15 closed); weather is the best family (40%, 2/5) but has 0
theses because its confirms aren't tradeable. **Every live trade bypassed
this pipeline** — and the working trades share a template the generation step
doesn't start from: a dated catalyst, a computable fair from an independent
model, an executable leg at size, and a mechanism (T-009: nowcast vs ladder;
T-016: component outcome determines the aggregate).

The data deaths (51%) are not the failure — they are the screen working
against an efficient market. The failure is the other 43%: entries that died
without the market cleanly answering (unpowered 13% + infrastructure 12% +
stale 3% + between-bars/confounded 15%), plus a 0% arming rate on the five
theses that survived the screen.

## 4. The revamp

### A. Fix the broken instruments first (this week, before any new generation)

1. **Fix `second_opinion.py` truncation** — full thesis text in the red-team
   prompt (and fair calls). Code change, Gemini-reviewed before commit per
   the standing rule, then committed. This retires the recurring full-text
   re-run question permanently. Highest-leverage single fix.
2. **Fix `calibration.py` settle --auto** "finalized" status (already queued
   since Nov 10).
3. **Fix the `pmus_pairs` writer staleness** — the T-003 FLAG detector is
   blind until 12/13 pairs are fresh.
4. **Verify the S-043 Socrata dataset id** (already queued).
5. **Fix the scoreboard's `parse_graduations`** — it misses T-018 because
   "Tracking" ends one line and "hypothesis: H-092" starts the next; the
   committed `family_scoreboard.md` is also one run stale.

### B. Executability-first, enforced as numbers

6. **Triage gate:** a trade-track pitch must carry, at entry: leg ticker,
   side, live ask/bid, spread, fee, size at the probationary cap, net edge in
   cents, and route. No numbers → validation-track only, or killed.
7. **Edge floor:** trade-track requires net edge ≥5c at execution (the FLAG
   bar). 2–3c edges are inside the fee+spread floor and get killed at triage,
   not tested.
8. **Infrastructure check at triage:** if the trade needs a harness, protocol,
   or feed that doesn't exist, the entry is QUEUED behind the build (named
   owner + date) — not TESTING on a hope. The build becomes the deliverable.

### C. Catalyst-anchored generation

9. **Replace the 2/day floor with a catalyst calendar.** The daily job starts
   from dated catalysts in the next 14 days (CPI, PPI, payrolls, FOMC,
   earnings, listings) and works backward to the leg. Pattern-mining from
   panels becomes a secondary source, not the primary one.
10. **Every new direction names:** catalyst + date, leg, mechanism (from the
    library, or a new one with a falsification condition), and edge size. No
    catalyst → no trade-track entry.

### D. Realign confirmation with arming

11. **Graduation requires a fresh executable read.** When a hypothesis
    CONFIRMS, the thesis draft re-derives the trade economics from that
    morning's books (ask, size, fee, net edge) — entry-time numbers do not
    carry forward.
12. **Split the red-team in two.** (a) A mechanical gate check by script:
    bayes math, cap math, guard consistency (the T-018 guard bug and the
    pseudoreplication issue are both checkable mechanically). (b) Gemini's
    substantive red-team on the full text. A thesis failing the mechanical
    gate never reaches Gemini — it goes back for revision without spending a
    red-team run.
13. **Raise triage thinking level.** Flash at low thinking is noisy on this
    prompt (the Nov 17 triage rerun ranked the same pitches differently);
    use Carbon for triage on close calls.

### E. Build the missing execution machinery

14. **Print-time read protocol** — ungates H-096 and the whole print-response
    family (7 entries, 0 closed). The single most valuable build: it turns a
    validation family into a trade-track family.
15. **Maker quoting harness** — ungates H-097 and the maker-fade family.
16. **ZQ Mar strip** (S-047 extension) — ungates H-098/H-090. Small.

### F. Measure the funnel, not the ledger

17. **Daily report adds a funnel line:** entries → TESTING → closed →
    CONFIRMED → theses → armed → traded, with the bottleneck named. The
    scoreboard already exists; add the funnel to it.
18. **Kill the volume metric.** Report confirms-per-direction and
    trades-per-month, not entries-per-day. The 2/day floor becomes a catalyst
    coverage check: every dated catalyst in the next 14 days covered by at
    least one entry.

### G. What stays

- The red-team as a substantive gate — it earned its keep on T-018's second
  EXIT.
- The probationary bayes path and the hard guardrails (unchanged).
- The learnings loop and the mechanism library — the audit shows the dead
  list does constrain triage.
- The role-swap experiment — judge it at month end on confirm rates by
  proposer, as planned.
- The bias for action — arm on a clean red-team plus passing gates.

## 5. What I need from Vinny

1. Approve the revamp as a whole, or say which parts to cut.
2. The 2/day floor: replace with catalyst coverage, or keep it alongside?
3. Build order: print-time protocol first, or the `second_opinion.py` fix
   plus the triage gates first (they're cheaper and unblock the next arming
   attempt immediately)?
4. Whether to implement now — the code fixes need a Gemini review before
   commit (standing rule), and the daily-job rewiring + methodology update
   are process changes I'm not making unilaterally.

Bottom line: the lab is a research engine that produces patterns, and it has
been treating patterns as trades. The revamp makes the trade the unit of
work — every trade-track entry is a trade first (leg, price, size, fee, edge,
catalyst, route) and a pattern second.

## Implementation status (Vinny approved 2026-11-20; keep 2/day floor + add catalyst coverage; constructive red team added)

- **A. Cheap instrument fixes — FINISHED 2026-11-21, commit a05d38b** (pushed).
  calibration.py settle --auto accepts "finalized" (verified live:
  CONTROLS-2026-D settled outcome 1); family_scoreboard.py
  parse_graduations counts T-018 (5 graduations) and family_scoreboard.md
  regenerated. Gemini review MINOR, no BLOCKERs
  (gemini_logs/2026-11-21_calibration-scoreboard-codereview.md).
  S-043 Socrata id VERIFIED: legacy COT futures-only is dataset `6dca-aqww`
  on publicreporting.cftc.gov (code 045601); the Nov 20 pull is retrievable
  from it (Nov 17 positions, net long +5,759). sources.md recording pending
  (deferred to avoid a file race with the PMUS workstream).
- **B. Constructive red team — FINISHED 2026-11-21, commit 82e8eae** (pushed).
  second_opinion.py: full-text red-team/fair prompts (T-009 full text
  30,529 chars vs 929 truncated) + KILL/REVISE/PASS with structured
  repairs {problem, fix, verify} parsed only from a trailing fenced JSON
  block; one revision round, second failure is KILL; arming scope is
  journal-gated, position scope (weekly) is single-round KILL|PASS and
  never closes a thesis; NO VERDICT fails closed (non-zero exit).
  methodology.md: constructive red-team subsection under §2; §2 bar 5
  and §2b(b) now read PASS. Mechanical gate check (item 12a) NOT
  implemented — described in methodology as the planned next step
  (deliberate scope call, not a blockage). Gemini review: 18 Carbon
  high-thinking rounds, BLOCKERs in r1–r9/r15 all fixed; final r18
  MINOR, zero BLOCKERs. Note for C: wrappers/cron must handle non-zero
  exits from second_opinion.py and must not retry-loop on gate refusals.
- **C. Executability-first triage gates + catalyst coverage — FINISHED 2026-11-21, commit ff249f1** (pushed) + daily-job body rewired (cron.update verified via cron.view; next run Sat Nov 21 08:46 PT, schedule unchanged).
  methodology.md: triage gates as numbers (leg/side/live ask-bid/spread/
  fee/size/net edge/route; >=5c net floor; infra check -> QUEUED behind
  the build with owner + date); catalyst coverage alongside the 2/day
  floor (every dated catalyst in the next 14 days covered by >=1 entry);
  graduation fresh-executable-read rule. family_scoreboard.py: funnel
  line — current: 102 entries -> 97 TESTING -> 83 closed -> 9 CONFIRMED
  -> 5 theses -> 0 armed -> 0 traded; bottleneck theses -> armed.
  Gemini review: 8 Carbon rounds on the scoreboard change; final v8
  MINOR, zero BLOCKERs. Cron body: steps 3/3a/3c/5 only (+ two stale
  Argon refs corrected to Neon: step 2 graduation check, step 3c cost
  note). Deferred flags: theses.md "Ever armed" normalization (reviewer
  preference, outside scope); write_text encoding="utf-8" latent item
  (non-UTF-8 locale only, left unfixed).
- **D. Execution machinery — FINISHED 2026-11-21, commit 9e09e72** (pushed).
  scanner/print_time_read.py (new): per-release x window (pre/t2m/t120m)
  orderbook-verified reads + intraday-ZQ benchmark from Yahoo 5m bars;
  dry-run replays Nov 10 CPI. scanner/maker_quote.py (new): paper-only
  quoting harness (PaperQuoter: fair input, spread policy, inventory
  caps, stale-quote cancels, kill switch + paper-loss cap; no live order
  path). scanner/fedwatch_fallback.py: ZQ Mar strip (contracts Nov 2026–
  May 2027, 2-digit-year Yahoo symbols, Nov anchor frozen after Nov 30
  expiry, Dec 9 sunset). sources.md S-047 recorded separately
  (commit d7fc43e). Selftests re-run by coordinator: print ALL OK,
  maker ALL OK (162 checks), fedwatch self-check Dec + Mar exact.
  Gemini review: print 20 rounds final v20 MINOR; maker 14 rounds +
  v14-delta re-review MINOR; fedwatch rounds 7–8 MINOR; zero BLOCKERs
  in any final round. NOTE: print v20-delta and fedwatch round-8
  post-MINOR fixes were verified by selftest/dry-run/self-check, not
  re-reviewed.
  HEADLINE FINDING (print-time dry-run): on a proper same-window
  incremental basis the Nov 10 Jan leg did NOT lag at T+2m
  (pass-through ~1.13) vs the archive's 0.27 close-to-close — the
  archive overstated lag (~25pp overnight drift); exact construction
  gives 0.40 on the archive print, not 0.27 (single-bucket
  approximation). Forward prints are comparable to each other, not to
  0.27. This reframes H-096's archive gate (stays UNSCOREABLE).
  LIMITATION: Dec 9 sunset means Nov CPI Dec 10 and Nov PPI Dec 11 are
  UNSCORABLE on this strip; only Nov 25 / Dec 4 prints are scorable.
  Post-Dec-9 strip re-derivation is a follow-up build (meetings Jan/Mar/
  Apr, DEC 26 anchor; DEC 26 straddles Dec 9 so 100 − P_DEC26 is offset
  ~7.26bp from post-decision EFFR). Other known limitations: no live-BBO
  smoke on a live ticker yet; no fair-file producer yet; settlement
  marking halts at pre-close mark (not 100/0); 404/typo'd ticker fails
  open at startup; re-fetched prints can rarely fill a new quote.
- **E. Funnel reporting — FINISHED with C** (commit ff249f1; funnel line
  in the daily report from the Nov 21 run).

## All workstreams FINISHED 2026-11-21. Head: 748b2cf.

Open follow-ups (not blockers): mechanical gate check (item 12a,
described in methodology as next step); post-Dec-9 ZQ strip
re-derivation (needed before Dec 10/11 prints); live-BBO smoke on a
live KXBTCD leg for the maker harness; theses.md "Ever armed"
normalization (reviewer preference); H-093/H-099 BLOCKED kill Nov 23
(daily job owns); S-067 registry refresh (screen cannot FLAG until live
pairs exist).
- **F. PMUS 70% taker rebate — FINISHED 2026-11-21, commit da76e45** (pushed).
  pmus_pairs.py picks net (0.02085) vs gross (0.0695) PMUS taker fee from
  the date inside the Nov 21–Dec 31 2026 rebate window; rows carry
  pmus_fee_coef. Stale-writer root cause found: not a bug — all 13 pairs'
  Kalshi legs SETTLED post-election, so the writer now emits CLOSED rows
  instead of the misleading "kalshi book one-sided" error. Screen rerun:
  13/13 CLOSED, no FLAG, no NOTE (net fees change nothing on last good
  rows, all -3c..-1c with the fee already at the 1c floor); FLAG bar
  unchanged at >=5c net. Gemini review: v1 BLOCKER fixed, v2–v5 MINOR,
  final staged review MINOR, no BLOCKERs. sources.md S-069 recording
  held for a separate commit (sources.md also carries the in-flight
  S-047 Mar-strip edit — hunk-split on landing).

Coordination note (2026-11-21): a sibling workstream stashed another
workstream's files mid-task ("temp-hold-other-workstream-calib-scoreboard");
recovered via stash pop, no data lost. Rule going forward: never stash or
checkout files outside your own assigned set; isolate diffs with
`git diff -- <own files>` or /tmp copies.
