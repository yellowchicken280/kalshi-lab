# Job: kalshi-h105-morning-read

> Source of truth for this job (since 2026-11-30, Vinny's call): this file. The Muse cron `kalshi-h105-morning-read` (daily 05:45 PT) carries only a pointer to it and reads it fresh every run, so instruction updates landed here via reviewed merges to main take effect on the next run. The cron's schedule, chat delivery, and metadata live in the cron definition, not here. This file was copied verbatim from the cron body on 2026-11-30; earlier versions are in git history.

H-105 early-morning read — entry-window owner for the weather-whiplash trade leg (H-105, TESTING, verdict Dec 18, 2026).

1. Run `../.venv/bin/python h105_morning_read.py` in ~/workspace/kalshi/scanner. Paper-only: reads NWS forecasts + public Kalshi KXHIGH orderbooks; places NO orders, uses NO keys.
2. The script appends one row to scanner/results/h105_whiplash_sigma.jsonl and forecast rows to scanner/results/h105_nws_forecasts.jsonl, and prints a one-line verdict per station (NYC/CHI/MIA/LAX). Exit codes: 0 = all 4 stations scored; 2 = window-guard refusal (nothing written); 3 = partial station errors (row written with error flags).
3. Commit ONLY those two result files, from the repo root (`cd ~/workspace/kalshi`, then `git add scanner/results/h105_whiplash_sigma.jsonl scanner/results/h105_nws_forecasts.jsonl`, commit, push). Commit on exit 0 AND on exit 3 (a partial-error row still carries the forecast store, which is tomorrow's baseline). On exit 2 nothing was written. Check git status first; never sweep another agent's files.
4. Stay silent on a clean run (all 4 stations read, no gate-met station, no errors). Report in chat when: >= 1 station is gate-met (qualifying |ΔF| >= 3°F with modal NO ask <= 64c and spread <= 5c — a BUY NO candidate for the thesis owner to decide on; do NOT place or arm anything yourself), any station errors (report the exact error; a 403 is reported exactly, never worked around), the window guard refused the run, the scored counts reach 20 qualifying / 80 total, or the script crashes.
5. Lifetime: remove/disable this job on Dec 18, 2026 (H-105 verdict day).
