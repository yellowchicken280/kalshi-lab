# 2026-11-29 brainstorm triage — Hydrogen call FAILED (Gemini budget gate)

## Prompt (sent via stdin to gemini_ask.py --model gemini-4-hydrogen --thinking-level low --retry)
See /tmp/triage_prompt_1129.md (five pitches: P1 clean-IV-rise wing buy, P2 fixed-expiry R_rise, P3 H-126 close-dev correction, P4 quiet-day tail fade trade with ≥1.5σ filter, P5 warm-trigger modal YES buy).

## Response
NONE — the call failed. Exit 1. stderr: `FALLBACK FAILED: meta-model-api: <urlopen error Tunnel connection failed: 403 Forbidden>`.

## Diagnosis
The primary Gemini call hit the November budget gate: estimated spend $9.1977 (> ~$9 cap), 79 Gemini calls in November, updated 2026-11-29T17:32:49Z (gemini_spend.json; fallback_calls_budget incremented to 2 by this call). The Muse fallback (Meta Model API) then failed on the known egress block (api.meta.ai does not resolve on this VM; egress proxy 403) — the same failure as the Nov 28 Neon revise round. NOT a new failure: same gate, same egress block. Fix: the budget resets Dec 1; retry the proposer/triage then. No fix-or-kill deadline beyond the Dec 1 reset (already known). One retry was built into the call (--retry) and it did not clear the gate — the gate is deterministic, not transient, so no further in-run retry was attempted.

## Muse self-triage (in place of Hydrogen, per the body: propose my own top two)
Ranked on the (a)–(g) rubric:
1. **P5 warm-trigger modal YES buy — WINNER #1 → H-131.** (a)4 (b)5 (c)4 (d)4 (e)3 (f)3 (g)5. The modal is quotable at a 1c spread where H-129's above-bracket is unquotable — executability is the differentiator; recurring warm trigger (2 today); largest net edge per contract (+11c).
2. **P1 clean-IV-rise wing buy — WINNER #2 → H-132.** (a)4 (b)4 (c)4 (d)3 (e)3 (f)2 (g)3. Strongest numeric signal today (R_rise 0.082, 0.433) but tiny dollars at the cap and the intraday convergence is unproven (pre-arm bar handles that).
3. P2 fixed-expiry R_rise — triaged out as an ENTRY (not as work): the recomputation is a one-off analysis on H-110, not a new hypothesis; recorded as a task on H-110 instead. Validation-track, and the second slot is already trade-track.
4. P4 quiet-day tail fade trade — triaged out: premature (H-126 hasn't confirmed) and no leg meets the ≥1.5σ filter yet; the design is recorded for after H-126's verdict (Dec 11).
5. P3 H-126 close-dev correction — triaged out: restates H-126's own carried red-team flag (low novelty); the correction is recorded as a note on H-126 instead.
