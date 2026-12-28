# 2026-12-28 weekly Gemini red-team pass — BLOCKED (budget gate)

Last weekly pass: 2026-12-21 (T-023/T-024/T-027 REVISE, T-026 KILL+exited,
T-002/T-007 position KILL reported, standing holds).

Changed since Dec 21 (per scanner/jobs/gemini-redteam-weekly.md scope rule):
open live positions T-002 (+7 RSENATESEATS-27-B45), T-007 (+5
KXUSCPIYEAR-29FEB01-T1.5), T-024 (+19 KXCPI-26DEC-T0.0). T-023 closed
Dec 26 date exit and T-027 closed Dec 27 invalidation exit — flat
(T-023 0.01 PMUS dust), no re-entry, nothing to red-team. No newly armed
theses (T-028/T-029 Bayes FAIL drafts, T-030 killed unarmed). Calibration:
no rows settled since Dec 21; only open-ticker row is T-002 B45, fair
skipped for the same reason as Dec 21 (pre-election forecast kept for
settlement scoring; a fair call would overwrite the T-002-gemini row).

Fresh public-API quotes Dec 28 16:57 UTC: B45 97/98, 29FEB01-T1.5 79/85,
KXCPI-26DEC-T0.0 9/10, core T0.1 60/61, DHENRY ask-only 9.

Attempted (position scope, high thinking, weekly-pass context with the
quotes/positions above):
- second_opinion.py --mode redteam --scope position --thesis T-024
- second_opinion.py --mode redteam --scope position --thesis T-002
- second_opinion.py --mode redteam --scope position --thesis T-007

## Result
All three exited 1: Gemini estimated Dec spend $9.01 hit the ~$9 budget
gate (gemini_logs/gemini_spend.json), so gemini_ask.py routed to the Meta
Model API fallback, which failed egress: `FALLBACK FAILED:
meta-model-api: <urlopen error Tunnel connection failed: 403 Forbidden>`
(known unverified fallback, AGENTS.md Nov 21). No verdicts, no Gemini
spend. skipped_weekly entries for T-001/T-002/T-005/T-007/T-008/T-009/
T-023/T-024/T-027 plus the B45 fair skip appended to
scanner/results/second_opinion.jsonl (gitignored).

Owed when budget resets Jan 1, 2027 (next weekly pass Jan 4, or sooner
if Vinny raises the budget): position red-teams for T-002/T-007/T-024.
T-024's Dec 21 REVISE repairs (rounding cutoff, sigma, Bayes
pseudo-replication) are still owed in the thesis text; its leg now trades
9/10 (entry 15c) with sister T-027 already invalidated on that same
headline T0.0 <10c cross-check.
