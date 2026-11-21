# H-105 early-morning read — CRON JOB DRAFT (not created, not applied)

Status: **DRAFT for sprint-coordinator review.** No cron job has been created
from this file. The coordinator applies it with `cron.add` (or an equivalent
approved step) after reviewing; this file is the complete spec.

## Why this job exists

H-105's trade leg enters in the **08:30–09:30 ET** window, which is BEFORE
the daily hypothesis job's 11:46 ET morning read (`kalshi-hypothesis-daily`,
daily 08:46 PT). As written, the trade leg cannot be entered on the daily
job's cadence — a thesis needs an earlier read owner. This job is that
owner: it runs `scanner/h105_morning_read.py` at 05:45 PT (08:45 ET, inside
the window) and owns the modal-bracket price capture the H-105 test scores.

## Proposed job

- **Job id:** `kalshi-h105-morning-read`
- **Title:** `H-105 early-morning read (KXHIGH modal bracket)`
- **Owner:** `goal:kalshi-prediction-market-experiments` (same as
  `kalshi-hypothesis-daily`)
- **Schedule:** daily, `05:45`, timezone `America/Los_Angeles`
  (= 08:45 ET, inside the 08:30–09:30 ET entry window; both zones are on
  standard time for the whole window, so the offset is stable)
- **Mode:** `task`, **enabled:** `true` on creation
- **Timeout:** default (the read takes ~30s live: 4 stations x NWS pull +
  market list + ~6 orderbooks each)
- **Lifetime:** Nov 22 – Dec 17, 2026 (the H-105 test window; verdict Dec 18).
  Cron has no end date — **the coordinator must disable/remove this job on
  Dec 18, 2026** after the verdict, or sooner if H-105 goes BLOCKED/STALE.
  First run should be Nov 22, 2026 (the Nov 21 window already passed when
  this draft was written; the Nov 21 read was validated by --dry-run replay
  of the Nov 20 day-0 data, not by a live panel row).
- **First-run baseline (seeded):** the forecast store
  (`scanner/results/h105_nws_forecasts.jsonl`) was seeded 2026-11-21 with
  a midday NWS pull for all 4 stations (generatedAt recorded per station),
  because no 05:45 PT run existed on Nov 21. The Nov 22 run will therefore
  use exact-date `stored_forecast` baselines (Nov 22 highs as forecast
  Nov 21: NYC 61, CHI 60, MIA 85, LAX 67), not the H-100 fallback.

## Steps (what each run does)

1. Run in `~/workspace/kalshi/scanner`:
   `../.venv/bin/python h105_morning_read.py`
   (paper-only: reads NWS + public Kalshi orderbooks; places NO orders,
   uses NO keys, no signed client, no order path.)
2. The script appends one row to
   `scanner/results/h105_whiplash_sigma.jsonl` (same panel format as the
   day-0 row) and one forecast row per station to
   `scanner/results/h105_nws_forecasts.jsonl`, and prints a one-line
   verdict per station. Exit codes: 0 = all 4 stations scored; 2 =
   window-guard refusal or dry-run failure (nothing written); 3 =
   partial station errors (row written with error flags).
3. Commit ONLY those two result files — from the repo root
   (`cd ~/workspace/kalshi` first; the `git add` paths below are
   repo-root-relative):
   `git add scanner/results/h105_whiplash_sigma.jsonl scanner/results/h105_nws_forecasts.jsonl && git commit -m "..." && git push`.
   Commit on exit 0 AND on exit 3 (a partial-error row still carries
   the forecast store, which is tomorrow's baseline — skipping the
   commit would break the next morning's ΔF). On exit 2 nothing was
   written, so there is nothing to commit. Check `git status` first;
   never sweep another agent's files. Do NOT commit per-run scripts.
4. Report per the silent-unless conditions below.

## Silent-unless conditions

Stay silent on a clean run: all 4 stations read, no station qualifying
with the gate met, no errors. Report in chat
when ANY of these holds:

- **>= 1 station gate-met (BUY NO candidate):** a qualifying unstable
  city-day whose modal bracket has NO ask <= 64c and spread <= 5c. Report
  the station, |ΔF|, modal ticker, YES bid / NO ask / spread, and the
  running counts (qualifying scored of 20 needed; total city-days scored
  of 80 needed). This is a CANDIDATE for the thesis owner to decide on —
  the script places no orders and the run must not arm or place anything.
- **Any station error:** NWS fetch failure, Kalshi 403, event not listed,
  aborted leg (one-sided-live / interior zero-bid / empty book), mode
  censored in the tail, or no stored prior-day forecast. Report the
  station and the exact error. A 403 is reported exactly as returned —
  never worked around by changing categories, keys, or routes.
  (KXHIGH reads have passed on the direct path so far, verified
  2026-11-21.) A missing stored forecast means a run was missed the
  day before — there is deliberately no fallback to any other panel
  (a day-over-day baseline is not a revision); report it as a data gap.
- **Thin-wing mornings:** a wing/tail leg with a >10c spread (or a lone
  1c YES bid) aborts the whole station under the h4 completeness
  discipline, even when the modal bracket itself is 2c wide. If stations
  error repeatedly at 05:45 PT on thin wings, the coordinator revisits
  the gate — do not weaken it in-script without a review.
- **Window-guard refusal** (exit 2, "outside the 08:30–09:30 ET entry
  window"): the run fired late — report it; do NOT rerun with --force
  except as a manual, explicitly-approved repair, since a forced poll
  records prices outside the scored window.
- **Counts cross a verdict-relevant threshold:** qualifying scored reaches
  20, or total scored reaches 80 — the H-105 verdict bar is then
  reachable and the hypothesis job should be told the same day.
- **Script crash / non-zero exit for any other reason:** report the
  stderr tail.

## Proposed cron body (paste into `cron.add` as `body`)

> H-105 early-morning read — entry-window owner for the weather-whiplash
> trade leg (H-105, TESTING, verdict Dec 18, 2026).
>
> 1. Run `../.venv/bin/python h105_morning_read.py` in
>    ~/workspace/kalshi/scanner. Paper-only: reads NWS forecasts + public
>    Kalshi KXHIGH orderbooks; places NO orders, uses NO keys.
> 2. The script appends one row to
>    scanner/results/h105_whiplash_sigma.jsonl and forecast rows to
>    scanner/results/h105_nws_forecasts.jsonl, and prints a one-line
>    verdict per station (NYC/CHI/MIA/LAX). Exit codes: 0 = all 4
>    stations scored; 2 = window-guard refusal (nothing written);
>    3 = partial station errors (row written with error flags).
> 3. Commit ONLY those two result files, from the repo root
>    (`cd ~/workspace/kalshi`, then `git add
>    scanner/results/h105_whiplash_sigma.jsonl
>    scanner/results/h105_nws_forecasts.jsonl`, commit, push). Commit on
>    exit 0 AND on exit 3 (a partial-error row still carries the forecast
>    store, which is tomorrow's baseline). On exit 2 nothing was written.
>    Check git status first; never sweep another agent's files.
> 4. Stay silent on a clean run (all 4 stations read, no gate-met station,
>    no errors). Report in chat when: >= 1
>    station is gate-met (qualifying |ΔF| >= 3°F with modal NO ask <= 64c
>    and spread <= 5c — a BUY NO candidate for the thesis owner to decide
>    on; do NOT place or arm anything yourself), any station errors
>    (report the exact error; a 403 is reported exactly, never worked
>    around), the window guard refused the run, the scored counts reach 20
>    qualifying / 80 total, or the script crashes.
> 5. Lifetime: remove/disable this job on Dec 18, 2026 (H-105 verdict day).

## Pre-apply checklist (coordinator)

- [ ] `scanner/h105_morning_read.py` is committed on origin/main
      (Carbon-reviewed; see the review transcripts in `gemini_logs/` —
      three rounds: BLOCKER, BLOCKER, MINOR — all BLOCKERs fixed, MINORs
      triaged, final verdict MINOR before commit).
- [ ] `--dry-run` replay of the Nov 20 day-0 data passes
      (3 qualifying: NYC/CHI/MIA; LAX not qualifying) — verified 2026-11-21.
- [ ] Live read path tested 2026-11-21 (direct `read_station` calls, no
      panel writes): all 4 stations read; NYC modal B64.5 YES 79c /
      NO ask 21c spread 1c, GATE MET (true NO ask = 100 − YES bid).
- [ ] Forecast-store seed verified: `results/h105_nws_forecasts.jsonl`
      holds Nov 21 rows for all 4 stations (Nov 22 baselines NYC 61,
      CHI 60, MIA 85, LAX 67).
- [ ] No schedule overlap: `kalshi-hypothesis-daily` runs 08:46 PT; this
      job runs 05:45 PT. Different job, no shared files except the H-105
      panel (append-only; the hypothesis job reads it, this job writes it).
- [ ] Removal scheduled: Dec 18, 2026 (H-105 verdict day).
- [ ] Do NOT apply before the Nov 22 morning — the Nov 21 window has
      already passed; a same-day forced run would record an out-of-window
      poll.

## Design notes (for the reviewer)

- **NO ask is 100 − YES bid** (buying NO lifts the resting YES bid).
  The first Carbon review caught the v1 script recording the YES ask
  (1 − best NO bid) as the NO ask — a ~60c mislabel on the Nov 21 NYC
  modal bracket (recorded 82c, true 21c). Fixed and verified live.
- **Modal pick vs mu gate:** a station scores its modal bracket whenever
  the ladder's total probability mass covers [0.85, 1.35], even if
  `mu_kalshi` is None under h4's stricter gate (>= 4 two-sided legs).
  Evidence: 2026-11-21 NYC's 6-leg ladder had only 3 two-sided legs
  (mu None) and a sound 2c-wide modal quote. The modal price is a single
  leg's market quote, not a fitted mean; discarding it would starve the
  test (20 qualifying / 80 total in 27 days).
- **Rerun semantics:** a rerun for the same date SUPERSEDES the day's
  morning-poll panel row (replace, not a second row); counts dedupe by
  (date, station), last row wins, and rerun counts exclude today's
  first run. A rerun re-reads ALL stations fresh, so it can also
  discard a station that scored cleanly on the first run if that
  station errors on the rerun — check the new row before assuming the
  repair helped.
- **Settlement rows:** when the hypothesis job later scores realized
  hits, it must append rows with a DIFFERENT "read" value (never
  "morning poll (08:30-09:30 ET window)") — this script only supersedes
  and counts morning-poll rows, so settlement rows are never clobbered
  or counted.
- **No fallback baseline:** v2 deleted the H-100 fallback — a missing
  stored forecast errors the station unscored instead of scoring a
  day-over-day change as a revision.

## Out of scope for this job

- No order placement, no thesis arming, no changes to hypotheses.md /
  sources.md / methodology.md / theses.md / any cron body.
- No scoring of realized hits (settlement vs the NWS Daily Climate
  Report) — that is a separate scoring step owned by the hypothesis job.
- No changes to the evidence bar (20 qualifying / 80 total) or any risk
  limit.
