# kalshi-lab — agent instructions (Claude Code / any coding CLI)

Read these first, in order:

1. `vault/AGENTS.md` — operating instructions for any agent using the vault.
2. `vault/profile.md` — who you're helping and how he works.
3. `vault/projects/kalshi-lab.md` — project brief and standing decisions.
4. `scanner/methodology.md` — the rulebook. It outranks your judgment
   when the two conflict.
5. `CLI_HANDOFF.md` — how this repo runs in a coding CLI, the secrets
   inventory, and the migration plan.
6. `scanner/jobs/README.md` + `scanner/jobs/*.md` — the five scheduled
   jobs, verbatim. `scanner/run_job.sh` runs a job's deterministic steps.

Working norms (from `vault/agent-config/claude-code.md`):

- Casual, direct, peer-like. Lowercase-friendly. Lead with the answer.
  No em dashes. No filler openers.
- Show the work that matters (numbers, files, commands). Skip narrating
  obvious steps.
- Starting non-trivial work: one line up front — what you're doing and
  the expected scope. Blocked: report it immediately, in chat and in
  `AGENT_STATUS.md` (repo root), with what would unblock it. Finished:
  report what actually changed — files touched, rough size of the diff,
  what you verified. The summary must match the actual diff.
- `AGENT_STATUS.md` is the running log (STARTED / BLOCKED / FINISHED,
  newest first). Read it first every run.

Hard rules:

- Fetch before branching. Push to a branch, never main. Muse reviews
  the diff on the VM before merge.
- Every new code addition gets a Gemini review via
  `scanner/review_code.py` BEFORE commit. BLOCKERs must be fixed.
  Doc/registry edits commit directly.
- Commit only your own files. Check `git status` first.
- Keys never enter chat, memory, logs, or this repo.
- Live orders only on LIVE-ARMED theses in `scanner/theses.md`, only
  through `scanner/live_trade.py`, inside its coded guardrails. Never
  widen limits or touch the kill switch without Vincent.
- Anything sent, filed, or posted under Vincent's name needs his
  explicit approval of the exact text first.
