# ZQ strip, post-Dec-9 window (Dec 10, 2026 – Jan 27, 2027)

Derived 2026-11-21 by `scanner/zq_strip_post_dec9.py`. The Dec 9 FOMC
decision sunsets the main strip (`fedwatch_fallback.py`); this strip
takes over for Dec 10 onward so the Dec 10 CPI / Dec 11 PPI prints (and
later prints) stay scorable for the print-response family (H-096).

## Validity window / sunset

- First valid `trade_date`: **Dec 10, 2026** (first daily row written by
  the daily job on Dec 11). Before Dec 10 the script refuses to write a
  row — the Dec 9 step is unrealized, and a pre-Dec-9 run would produce
  increment-only buckets anchored one bucket low.
- Sunset: **Jan 27, 2027 14:00 ET** (the Jan decision). Last valid daily
  row is `trade_date` Jan 26. After the Jan decision the strip needs
  re-derivation again (drop Jan; meetings Mar/Apr/Jun).
- The strip log (`zq_strip_post_dec9.jsonl`) holds **no rows** until the
  first real row lands (trade_date Dec 10, written Dec 11). The Nov 20
  overlap numbers below live in this note and in `--overlap-check`
  stdout only — deliberately NOT in the log, so no consumer can mistake
  conditional step distributions for terminal probabilities.

## Methodology (same as the existing strip)

Same `cme_fedwatch.calc.calculate` bootstrap, same Yahoo ZQ closes as
the settlement source (S-047, 2-digit-year symbols), same FRED EFFR /
target-range inputs, same session rules (midnight bars only, completed
sessions only, newest-day completeness, expected-weekday rule). Only the
meeting set and validity window differ:

- Meetings: Jan 27, Mar 17, Apr 28, 2027. Contracts: DEC 26 .. MAY 27.
- `current_range` is the range in effect at the trade date — post-Dec-9
  that is the range the Dec 9 decision set, so the Jan distribution is
  anchored at the realized Dec outcome.
- `jan27_hike` = P(Jan step == +25bp) EXACTLY — the exact +25bp bucket
  of the Jan step distribution, not a ≥ sum (a Kalshi H25 leg settles
  Yes only on exactly +25bp; H26 is >25bp). The two coincide while no
  +50bp mass is priced.
- `mar27_hike` = P(Mar step == +25bp) EXACTLY and UNCONDITIONALLY,
  from a standalone March solve (`calculate()` on meetings [Mar 17,
  Apr 28]; FEB 27 is the meeting-free anchor before March, so the Mar
  entry IS the step distribution). **Definition change vs the old
  strip:** the old strip's `mar27_hike` is P(Mar terminal ≥ Jan modal
  + 25bp) — a modal-conditioned JOINT (23.8% on Nov 20 = 0.886 × 0.574
  × 0.469, omitting the 20.0pp where Jan holds and Mar hikes), which
  also jumps ~50pp in the WRONG direction if Jan crosses 50/50 and
  the modal flips. Do NOT compare this strip's `mar27_hike` (46.9% on
  Nov 20) with the old strip's 23.8%: different quantities.
- Intraday path included (`intraday_probs`, 5m bars, same shape as
  `fb.intraday_probs`) so the print-time protocol can switch to this
  strip for Dec 10+ windows with an import change. The 5m lookback is
  clamped at the Dec 9 14:00 ET decision and bars at/before it are
  rejected — a pre-decision bar mixed into a post-decision read would
  corrupt the implied start rate by ~11pp (hike) to ~89pp (hold) on a
  sparse deferred leg.

## The Dec 9 → Dec 10 transition: DEC 26 needs NO back-out

S-047's sunset note worried DEC 26 is not a clean anchor (December
straddles the Dec 9 decision: 9 pre-decision days + 22 post-decision
days, so 100 − P_DEC26 is offset ~7.26bp from the post-decision EFFR)
and proposed backing out the 9 pre-decision days before using DEC 26 as
the Jan start-rate anchor. That back-out is **unnecessary**: the
solver's backward chain derives the Jan meeting's start rate from
JAN 27 + FEB 27 alone (`start[Jan] = (31·A_jan − 4·A_feb)/27`, with
`end[Jan] = A_feb` from the Feb anchor). DEC 26's price never enters
the Jan/Mar/Apr solve. Verified by perturbation on the Nov 20
settlements (±50bp per contract): DEC 26 and MAR 27 move NOTHING;
JAN 27 / FEB 27 move all three meetings; APR 27 / MAY 27 move Mar+Apr.
The Dec 9 step can leak nowhere — it is simply not in the meeting list,
and no contract in the solve spans it. The new strip's Jan distribution
is the Jan **increment** distribution (the step from the post-Dec-9
rate), anchored at the post-decision range — exactly what the
print-response family needs for Dec 10/11.

## Overlap sanity check (Nov 20, 2026 — run live 2026-11-21)

Source: the logged Nov 20 old-strip row (`fedwatch_fallback.jsonl`),
re-fetched live from Yahoo the same day.

1. **Live vs logged settlements:** all 7 contracts match exactly
   (max diff 0.000). NOV 26 96.120, DEC 26 95.960, JAN 27 95.880,
   FEB 27 95.755, MAR 27 95.700, APR 27 95.635, MAY 27 95.595.
2. **Old-strip reproduction:** `fb.compute` on those settlements
   reproduces the logged Nov 20 Dec/Jan/Mar/Apr distributions exactly
   (0.0pp on every bucket). No environment/solver drift.
3. **New-strip conditional step distributions** (anchored at the
   pre-decision 3.75–4.00% range — increments only, NOT terminal
   distributions):
   - Jan 27: {3.75–4.00%: 42.6, 4.00–4.25%: 57.4} → conditional Jan
     hold 42.6% / one-more-hike 57.4%.
   - Mar 17: {3.75–4.00%: 22.6, 4.00–4.25%: 50.5, 4.25–4.50%: 26.9}.
   - Apr 28: {3.75–4.00%: 18.8, 4.00–4.25%: 45.7, 4.25–4.50%: 30.9,
     4.50–4.75%: 4.6}.
   EFFR 3.88, current target 3.75–4.00%.
4. **Convolution identity:** each new step distribution convolved with
   the old strip's Dec step ({0 moves: 11.4%, 1 move: 88.6%})
   reproduces the old strip's Jan/Mar/Apr distributions — max diff
   **0.1pp** (Apr 4.00–4.25% bucket, rounding). The two strips agree
   where they overlap, once the Dec step both strips price is accounted
   for.
5. **Perturbation:** ±50bp on DEC 26 / MAR 27 moves nothing; ±50bp on
   JAN 27 / FEB 27 moves all three meetings; ±50bp on APR 27 / MAY 27
   moves Mar+Apr. (Full table in `--overlap-check` stdout.)
6. **Placeholder path:** omitting the inert DEC 26 / MAR 27 contracts
   entirely (the `INERT_PLACEHOLDER` fill) reproduces the step
   distributions exactly — the path intraday reads and late-Jan daily
   rows rely on.

## Range verification (why the Dec 10 08:30 ET read may stay pending)

The anchor (the target range in effect at the trade date) comes from
FRED's DFEDTARU/L series. FRED carries daily observations through the
current day -- but that proves the DATE, not the VALUE. Checked
2026-11-21: DFEDTAR's latest observation is dated Nov 21 (today, value
4.00/3.75 -- unchanged since Oct 30), while EFFR's latest FRED
observation is Nov 19 even though the Nov 20 EFFR published ~09:00 ET
Nov 21 -- FRED ingestion lags real time by ~1 day for H.15-derived
series, so the Dec 10 DFEDTAR value may not flip until Dec 11
(afternoon at the earliest). A date guard therefore cannot detect a
stale range: on Dec 10 the Dec 10 observation exists with the OLD
value. Instead `compute()` cross-checks the resolved range against the
ZQ-implied Jan start rate S_jan = (31*A_jan - 4*A_feb)/27 (the realized
post-Dec-9 EFFR level, from the JAN 27 + FEB 27 settlements, recorded
as `jan_start_rate` in each row): if S_jan sits more than 1bp outside
the FRED range the strip refuses to compute. (1bp, not 5bp: adjacent
25bp target ranges share a boundary, so a 5bp outward tolerance would
let a post-hike S_jan in [old_upper, old_upper + 5bp) pass against a
stale range and permanently write 25bp-shifted labels; 1bp covers ZQ
tick rounding while the stale-range gap is ~10-13bp.) This catches a
stale anchor in both directions (hike or cut) while passing a hold
(stale value == true value). The hike numbers are anchor-invariant
anyway -- the step probabilities come from the settlements, and the
anchor only sets which LABEL each bucket carries -- so a stale anchor
corrupts the bucket labels only, never `jan27_hike` / `mar27_hike`.
Consequence for go-live: the Dec 10 08:30 ET CPI intraday read may
stay pending until FRED posts the Dec 10 range value (afternoon Dec
10 at the earliest, possibly Dec 11); the Dec 11 08:30 ET PPI read
works once it posts. The Dec 10 daily row (written by the Dec 11
morning run) is the one row at risk: if FRED has not posted the Dec 10
value by then, the run fails the S_jan guard and the row must be
retried later or backfilled with `--date 2026-12-10`. Later daily rows
are unaffected: the Dec 10 value will have posted by Dec 12. A guarded
read FAILS LOUD (intraday degrades to pending, the daily row is
skipped, never mislabeled); a missed row can be backfilled with
`--date YYYY-MM-DD` (explicit date, no expected-weekday rule). A backfilled row is
INSERTED in `trade_date` order, never appended after a later row --
otherwise a `rows[-1]` consumer would silently price against the
older day's probabilities until the next daily row lands. Writes are
atomic (temp file + `os.replace` under a separate `.lock` file) so an
unlocked reader never sees a truncated or half-written file.
`effr_date` (the date of the EFFR observation the estimate/range
rests on) so a stale-`effr` read is visible in the log. One known
instance: the Dec 10 row (written Dec 11 morning) may pair
`current_target: "4.00%-4.25%"` with `effr: 3.88` (the Dec 9 EFFR) if
FRED has not yet ingested the Dec 10 EFFR -- the range is the posted
post-decision range, the EFFR is one day stale. It does not affect
`calculate()`; consumers reading `row["effr"]` numerically must check
`effr_date >= "2026-12-10"` on post-decision rows.

## Cross-check vs Nov 20 Kalshi Fed legs

ZQ (this strip's conditional Nov 20 solve — step probabilities, the
quantities the Kalshi legs actually price) vs Kalshi (Nov 20 morning
snapshot):

| Leg | Kalshi | ZQ-implied | Gap (Kalshi − ZQ) |
|-----|--------|------------|-------------------|
| Dec H25 | 90.5c | Dec step hike 88.6% | +1.9pp |
| Jan H25 | 58.5c | Jan step hike 57.4% (conditional) | +1.1pp |
| Mar H25 | 50.0c (6c spread) | Mar step hike 46.9% (unconditional) | +3.1pp |

All three legs sit within ~3pp of the ZQ-implied step probabilities —
no dislocation on Nov 20 once like-for-like quantities are compared.
The earlier gaps were definition artifacts, not market moves: the old
strip's Jan hike (50.9%) is P(Jan terminal ≥ 4.25%) — a JOINT Dec+Jan
probability (0.886 × 0.574) — while Kalshi H25 prices the Jan STEP
alone (57.4%); likewise the old Mar hike (23.8%) is a three-hike joint
vs the Mar step (46.9%). The H-096 notes' 75.2% benchmark was the same
joint quantity on the Nov 18 close, so the "Kalshi 13.7–16.7pp BELOW"
reading and the apparent sign flip on Nov 20 were both artifacts of
comparing a marginal (Kalshi) to a joint (old-strip benchmark). The
Dec 10 read must use this strip's step-hike probabilities, not the
old strip's terminal-joint ones.

Context for H-096 consumers (from the Nov 21 build, not re-derived
here): the Nov 10 Jan-leg pass-through is ~1.13 on a same-window
incremental basis. Do NOT reuse the archive's 0.27 figure; the forward
prints are comparable to each other, not to 0.27.

## What this strip makes scorable

- Nov CPI Dec 10, 08:30 ET (Jan H25 vs the new-strip Jan hike prob;
  Mar H25 vs `mar27_hike`) — daily close-to-close, and intraday via
  `intraday_probs` once the print-time protocol switches over.
- Nov PPI Dec 11, 08:30 ET — same legs.
- Jan CPI ~Jan 12, 2027 — same legs.
- Jan FOMC Jan 26–27 — pre-decision window only (strip sunsets at the
  Jan 27 14:00 ET decision).

## Go-live sequence (remaining wiring — coordinator)

1. **Daily job:** from Dec 10, call `zq_strip_post_dec9.py` (no args)
   alongside/instead of `fedwatch_fallback.py` for the daily row. The
   first real row is `trade_date` Dec 10, written Dec 11. (The script
   exits 1 with "not live yet" before Dec 10 — that is correct, not a
   failure.) It never touches `fedwatch_status.json`.
2. **Print-time protocol:** `print_time_read.benchmark_at` must switch
   to this strip's `intraday_probs` for `at_et` >= Dec 10 00:00 ET —
   the old strip raises post-Dec-9, so Dec 10/11 windows would
   otherwise stay pending. Same return shape as `fb.intraday_probs`
   EXCEPT there is no `"dec"` key: read `"jan27_hold"` /
   `"jan27_hike"` / `"mar27_hike"` (already in the returned dict)
   instead of deriving them from `out["dec"]`.
3. **Dec 10 continuity check (runtime):** if Dec 9 hikes as expected,
   the Dec 10 row's Jan distribution should read ≈ {4.00–4.25%: 42.6,
   4.25–4.50%: 57.4} (the conditional step distribution re-anchored at
   the new 4.00–4.25% range) with Jan hike ≈ 57.4%. A larger jump means
   the Dec 10 print itself moved the Jan increment — that is the
   scorable signal, not a strip error.

## Files

- `scanner/zq_strip_post_dec9.py` — derivation script (daily +
  intraday + `--overlap-check` + `--date` backfill). Gemini-reviewed
  (Carbon) before commit; see `gemini_logs/` for the round 1–7
  transcripts and the fixes each round forced (round 7 fixed the
  convolution origin, the 1bp S_jan tolerance, the Dec 11 morning
  docstring contradiction, the ET date, the pre-fetch window guard,
  the `fb` bucket helpers, and added `jan27_hold` to `compute()`; the
  round-6 relative-import suggestion was tried and reverted — it
  cannot resolve `fedwatch_fallback`'s own bare `shared_snapshot`
  import, so the `sys.path.append` bootstrap stays).
- `scanner/results/zq_strip_post_dec9.jsonl` — strip log, created on
  the first real write (trade_date Dec 10). Row shape mirrors
  `fedwatch_fallback.jsonl` (`trade_date`, `probabilities` =
  front-meeting distribution, `jan27`/`mar27`/`apr28`,
  `jan27_hike`/`mar27_hike` + bases, `settlements`, `effr`,
  `current_target`, `source`), plus `strip: "post_dec9"`,
  `meeting: "2027-01-27"`, `sunset`, `effr_date`, `jan_start_rate`.
- `scanner/results/zq_strip_post_dec9.md` — this note.
