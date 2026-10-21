# T-012 red-team resolution — 2026-10-21

**Red-team:** `second_opinion.py --mode redteam --thesis T-012`
(gemini-4-argon, high). Verdict: **EXIT**. Transcript:
`gemini_logs/2026-10-21_160849_redteam-T-012.md`.

**Resolution: flags resolved in writing; thesis proceeds.** Per lab
discipline, Argon's claims are verified against the documents and the
arithmetic before they bind (precedent: 2026-10-16 BLOCKER overruled
after code verification). Here two of the three arguments rest on false
premises and the third double-counts costs against a bar Vinny
explicitly replaced today.

## Argument 1 — "thesis text truncated, parameters unspecified, no ledger rows"
**Does not survive verification.** The T-012 entry in theses.md is
complete: hypothesis, counterparty, timestamped reads, a 4-part entry
trigger, size, and 3 exit conditions are all written in full. The
fragments Argon quotes end mid-sentence because the red-team tool's
context extraction clipped the lines, not because the document is
incomplete. "No ledger rows" is true and immaterial: T-012's fair is a
live market price (Polymarket mid, quoted with timestamp), not a model
estimate with a track record to validate; calibration rows are recorded
by the watch once the thesis is armed, same as every other thesis.

## Argument 2 — "2.3c EV erased by taker fees and spread on a marketable order"
**Double-count; arithmetic verified.** The +2.3c is already post-fee and
post-spread: fair NO 82.5c (PM mid 17.5%) minus the executable Kalshi NO
ask 79c (the ask IS the marketable price — spread cost is inside it)
minus the Kalshi taker fee ~1.17c/contract = +2.33c. Argon charges the
fee and spread a second time. Under the required-return bar Vinny set
today (methodology §2c: +EV after fees), +2.3c post-fee passes. Argon
was not given the policy change; its "unviable" is the retired
worth-it standard.

## Argument 3 — "naked binary risk, no invalidation, full loss if polls shift"
**Premise false; residual point accepted and already priced.** The
entry carries three explicit early-exit conditions (gap closed on two
consecutive runs; PM mid ≥ 20% = reference venue repricing against us;
resolution-rule ambiguity). The residual truth: it is a defined-risk
binary held toward settlement, max loss $4.74 (6 contracts), which is
0.9% of the combined books and inside the probationary cap. That is
the position's design, sized accordingly — deliberately NOT a hedged
pair (Kalshi↔PM-intl legs cannot both be executed from here; PM-intl
is reference-only per methodology §6).

## What would change this call
A substantive argument that Polymarket's exact-48 price is itself the
wrong fair (e.g. resolution mismatch between the two markets, or PM
leg manipulation/thinness — it carries ~$195k liquidity and $110k
volume, checked at writing) would reopen the verdict. None was offered.
Execution still requires the written trigger to print at order time and
the harness sizing update to be landed and verified.
