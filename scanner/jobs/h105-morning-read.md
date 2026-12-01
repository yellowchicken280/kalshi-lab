# Job: kalshi-h105-morning-read (portable copy)

> Source: Muse cron `kalshi-h105-morning-read` (daily 05:45 PT). This is a verbatim copy of the job body, kept in the repo so any AI coding agent can run the job. The cron frontmatter (schedule, chat delivery, metadata) is intentionally omitted — see `scanner/jobs/README.md` and `CLI_HANDOFF.md` for how this job is scheduled and reported outside Muse.
> Last synced from the cron definition: 2026-11-30. While Muse still runs the cron, the cron is the source of truth — re-sync this file if the cron body changes. Do not edit the body here to change the job; change the cron (or, after migration, this file) and keep the two in sync.

H-105 early-morning read — entry-window owner for the weather-whiplash trade leg (H-105, TESTING, verdict Dec 18, 2026).

1. Run `../.venv/bin/python h105_morning_read.py` in ~/workspace/kalshi/scanner. Paper-only: reads NWS forecasts + public Kalshi KXHIGH orderbooks; places NO orders, uses NO keys.
2. The script appends one row to scanner/results/h105_whiplash_sigma.jsonl and forecast rows to scanner/results/h105_nws_forecasts.jsonl, and prints a one-line verdict per station (NYC/CHI/MIA/LAX). Exit codes: 0 = all 4 stations scored; 2 = window-guard refusal (nothing written); 3 = partial station errors (row written with error flags).
3. Commit ONLY those two result files, from the repo root (`cd ~/workspace/kalshi`, then `git add scanner/results/h105_whiplash_sigma.jsonl scanner/results/h105_nws_forecasts.jsonl`, commit, push). Commit on exit 0 AND on exit 3 (a partial-error row still carries the forecast store, which is tomorrow's baseline). On exit 2 nothing was written. Check git status first; never sweep another agent's files.
4. Stay silent on a clean run (all 4 stations read, no gate-met station, no errors). Report in chat when: >= 1 station is gate-met (qualifying |ΔF| >= 3°F with modal NO ask <= 64c and spread <= 5c — a BUY NO candidate for the thesis owner to decide on; do NOT place or arm anything yourself), any station errors (report the exact error; a 403 is reported exactly, never worked around), the window guard refused the run, the scored counts reach 20 qualifying / 80 total, or the script crashes.
5. Lifetime: remove/disable this job on Dec 18, 2026 (H-105 verdict day).
