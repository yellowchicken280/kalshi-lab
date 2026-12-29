# scanner/jobs — the daily harness, portable

The five scheduled jobs that run the lab. Since 2026-11-30 (Vinny's
call) these files are the single source of truth for the job
procedures: the Muse crons carry only a pointer to the matching file
and read it fresh every run, so instruction updates landed here via
reviewed merges to main take effect on the next run. `run_job.sh`
(same directory) runs the deterministic script steps for a job and
then points the agent at the job file for the judgment calls.

| Job file | Schedule (Muse cron) | What it does |
| --- | --- | --- |
| `daily-scan.md` | daily 08:00 PT | Market index refresh, pair discovery, snapshot, scan, linkcheck, Senate model, odds + polymarket cross-checks. Read-only. |
| `hypothesis-daily.md` | daily 08:46 PT | Hypothesis engine: verdicts, scoreboard, pair review, five pitches, Hydrogen triage, Neon role-swap proposals, source proposals. |
| `h105-morning-read.md` | daily 05:45 PT | H-105 weather-whiplash morning read (4 stations). Read-only; commits its two result files. Ends Dec 18, 2026. |
| `thesis-watch.md` | every 2h at :12 PT | Intraday thesis watch. **The only job that can place real-money orders** (LIVE-ARMED theses only, inside coded guardrails). |
| `gemini-redteam-weekly.md` | weekly Mon 09:00 PT | Red-team pass on changed theses + fair-value checks on changed calibration rows. |

## Running a job outside Muse

```bash
cd ~/workspace/kalshi
scanner/run_job.sh <scan|hypothesis|h105|watch|redteam>   # deterministic steps, then the job file
scanner/run_job.sh --list
```

The runner only executes the read-only script steps. Everything that
needs judgment (verdicts, triage ranking, red-team interpretation,
trade decisions, report wording) stays with the agent running the job,
exactly as the job file describes.

## What changes outside Muse

The job files are the single source of truth (see above) — the only
Muse-specific parts of a run are the schedule itself, the chat
delivery, and the memory log, which translate as follows when another
agent runs them:

1. **Paths.** `~/workspace/kalshi` is this repo's checkout. On another
   machine it is wherever the repo is cloned. `~/.kalshi/`,
   `~/.polymarket_us/`, `~/.gcp/sa-key.json`, `~/.ssh/id_ed25519` are
   the secret locations the job bodies assume — see `CLI_HANDOFF.md`
   for provisioning them on a new machine. Never copy a secret into
   the repo or into a job file.
2. **Chat reports.** "Report to the chat ONLY if …" becomes: write the
   report to the run log (`scanner/results/run-log-YYYY-MM-DD.md`,
   newest first) and surface it to Vinny through whatever channel the
   agent has (chat, email, PR comment). The report *conditions* do not
   change — silence is still the default on a quiet run.
3. **Memory log.** "Log a one-line observation to ~/memory/YYYY-MM-DD.md"
   becomes: append the line to `scanner/results/run-log-YYYY-MM-DD.md`
   (the repo-local run log) when there is no `~/memory/` on the machine.
   Do not invent a memory directory.
4. **Absence mode.** The watch reads `~/workspace/user/absence.json`.
   On a machine without it, treat absence as false and note that in
   the run log.
5. **Gemini calls.** `second_opinion.py`, `review_code.py`, and the
   triage/proposer steps shell out to `gemini_ask.py` at
   `~/workspace/skills/gemini/bin/gemini_ask.py`, which authenticates
   through Muse's Secure Vault surrogate. That path does not exist on
   another machine. Until the env-override change lands (see
   `CLI_HANDOFF.md` §4), run Gemini-dependent jobs on this VM, or set
   up the script at the same path with a `GEMINI_API_KEY` env var
   (the script will need the plain-key auth patch described there).

## Rules that do not change with the runner

- The rulebook is `scanner/methodology.md`. Read it before touching
  how any job operates.
- Live orders only on theses listed LIVE-ARMED in `scanner/theses.md`,
  only through `live_trade.py`, only inside its coded guardrails.
  The kill switch (`~/.kalshi/kill_switch`) halts both books.
- Every new code addition gets a Gemini review via
  `scanner/review_code.py` BEFORE commit when Gemini is available.
  When Gemini is out of budget/unavailable, it does NOT block work
  (Vinny 2026-12-29): proceed with self-review + tests, commit, and
  owe the review retroactively when budget returns. Doc/registry
  edits commit directly.
- Commit only your own files. Check `git status` first; never sweep
  another agent's staged or untracked files. External agents work on
  a branch, never main.
- `scanner/results/` is gitignored. Commit result files only when the
  job body says to (and then with `git add -f`).
