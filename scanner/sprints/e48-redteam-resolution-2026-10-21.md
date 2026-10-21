# E48 red-team resolution — 2026-10-21 (SPR-002)

Argon red-team on T-002 (run after the entry trigger was written,
context: sprints/e48-audit-2026-10-21.md) returned **VERDICT: EXIT**
with three arguments. Per methodology §6, red-team flags hold until
resolved in writing; per Vinny's standing rule, Gemini claims are
verified against code/data before acting. Point-by-point:

**1. "Smooth copulas smear probability; E48 may be a discrete structural
outcome." — Partially valid, answered by the audit it cites.**
The copula is not incapable of pricing E48 at market: at rho=0 its fair
IS 23.0c. The dispute is empirical (what rho is true), not functional
form. No rho in [0, 0.8] reproduces the market's needle: at rho=0 the
model puts E49 (23.5c) ABOVE E48 (23.0c), while the market has E48 at
2x E49. Neighbor interpolation (E47 12.5 / E49 10.5 → E48 ≈ 11.5c) is
rho-free and agrees with the model. A genuine "all favorites hold"
structural effect would lift the whole modal region (E47+E48+E49), not
spike a single leg in the exact window when "52-48" point estimates
dominated the news. Finally, the market's own other prices (ladder sd
≈2.8 seats, CONTROLS-2026-D at 65.5c) imply rho≈0.15-0.25 — which is
exactly the stressed world the written trigger prices (gate 3: post-fee
edge ≥4c at rho=0.25; measured +4.35c, breakeven rho≈0.07). The red-team
never engaged the rho sweep, the breakeven, or the interpolation.

**2. "No other leg clears 3c — naked single-leg bet." — Misreads the
thesis.** The 3c figure is the early-exit rule for a held leg, not an
entry or diversification requirement. T-002 is a per-leg dislocation
strategy by written design (≤5 contracts/leg, ≤3 legs/thesis); the other
legs sitting within 3c of fair is the normal state of an efficient-ish
ladder and is precisely why only E48 qualifies. Concentration is bounded
by size: 5 contracts, $3.95 premium at risk, inside the $5/order and
$10/day-kill guardrails.

**3a. "Counterparty is a sharp market maker (1c spreads), not narrative
retail." — Noted; does not break the gate.** Uniform 1-2c spreads across
all 15 legs, including 1.5c tail legs, is mechanical quoting — and a
model-driven quoter is exactly how a needle survives un-arbed: its own
smooth distribution never flags one leg for correction. The trade's
claim never required a naive quoter; it requires the flow imbalance that
moved E48 15.5→22c during the Oct 19-20 "52-48" news window, shaded into
the quote. Execution is marketable against a 2,011-contract YES bid at
21c (the NO ask at 79c), not against a stale or indicative price.

**3b. "Ledger omits E57, relies on stale E56." — Factually true,
immaterial.** E55-E57 were unquotable in today's fresh ladder read and
E56's last calibration row is 2026-10-20. But ladder-leg quotes are
comparison outputs, not model inputs: E48's fair is computed from
race-level markets (audit verified 33/35 live quotes, all 14 competitive
races market-sourced). Missing 1.5-2.5c tail-leg quotes cannot move
E48's fair. The ladder-sum caveat (≈109-111c estimated full sum) was
already disclosed in the audit.

**Disposition:** flags 2 and 3b resolved as misread/immaterial on the
evidence; flags 1 and 3a resolved by the trigger's stressed-rho gate,
which prices the red-team's own preferred world and still clears.
One confirmation red-team pass with THIS resolution as context runs
before any order. If it returns EXIT again on substantive grounds that
survive verification, candidate A is dead for SPR-002 and the sprint
pivots to the FOMC/WS backups. No order before that pass completes.
