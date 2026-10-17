#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 18:12 PT 2026-10-16 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 59.0% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1; gap 3.5c < 8c; Polymarket 64.5, 2c off
  Kalshi mid < 5c -> no cross-check note). 31/35 races on quotes; ALL 14
  competitive on market quotes (>=10/14 OK). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14).
  Mids from 0113Z reads; all 13 two-sided legs spread 1-2c <=8c;
  E56/E57 ask-only -> excluded. Max |model-mid| = 4.03c on E50
  (0.0897 vs 13.0) -- no 10c flag. Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9).
  No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.0 (96/99 sp3 mid 97.5 vs fair
  87.53, gap 9.97c rich), T0.1 (83/87 sp4 mid 85.0 vs fair 73.41, gap
  11.59c rich), T0.2 (63/64 sp1 mid 63.5 vs fair 53.94, gap 9.56c rich)
  -- NO ADD anywhere: 2026-10-12 EXIT standing decision; live 2/2 legs
  at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @
  -53). T0.3 (21/31 sp10, tiny size 1.0/1.98ct) and T0.4 (12/27 sp15)
  spread-invalid -> excluded this run. Vinny 08:41 PT standing
  close-trigger on +5 T0.3 (executable YES bid >= fair 33.46): bid is
  21 - not met, HOLDS (book pulled again 23/24 -> 21/31; exiting into
  the stub would be punting per 10-13 precedent). Mids monotone -
  no (b) inversion. Invalidation not tripped (nowcast unchanged,
  core-leg spreads 1-4c) - all positions hold.
- T-007 pair: 80-leg screen, ONE qualifying pair (28FEB01-T1.5 87.0 sp12
  vs 29FEB01-T1.5 68.5 sp3, gap 18.5c) -> FIRED mechanically, NO ADD:
  live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing
  decision; HOLDS (exit only if gap <10c or pair-avg fair converges).
- T-003 PMUS screen 13/13 ok, all edges -2..-7c (books aligned) -
  no FLAG/NOTE; read-only.
- T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only.
- Step 6b H-011 skipped (18:xx, not 14:xx).
Quotes: prod top-of-book this run (results/watch-reads-20261017-0113Z.json).
No trades, no fills, no cancels. No new LIVE-ARMED theses, no new sprints
-> step 10 skip. Realized P&L unchanged (live +$1.02, demo +$4.92; no
close_pnl rows today -> $10/day kill not tripped).
"""
import sys
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibration, kelly
import senate_model

KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
              "nowcast unchanged 0.2688 -> T-009 (a) mechanical fire on "
              "T0.0/T0.1/T0.2 (rich); NO ADD per 2026-10-12 EXIT - live 2/2 "
              "legs at thesis max, demo 2/2; T0.3 (sp10) + T0.4 (sp15) "
              "spread-invalid; T-007 gap 18.5c no fire, live +5 29FEB01-T1.5 "
              "holds; Vinny close-trigger (bid>=33.46) not met on T0.3 "
              "(bid 21); all hold; T-007 FIRED mechanically, NO ADD")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
# seat_distribution only bins Dem 40..60; ~2.9% of sims fall outside.
probs, _, _ = senate_model.assemble_probs()
# seed=7: same RNG as senate_model --dist (seat_distribution default),
# so B45/A57 tails are draw-consistent with the R[45..55] bins above.
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0609, 46: 0.0935, 47: 0.1071, 48: 0.1076, 49: 0.1017,
     50: 0.0897, 51: 0.0812, 52: 0.0676, 53: 0.0524, 54: 0.0381,
     55: 0.0274}
# batch mids (0113Z), spreads 1-2c all <=8c; E56/E57 ask-only -> excluded
M = {"B45": 0.085, "E45": 0.075, "E46": 0.095, "E47": 0.145, "E48": 0.145,
     "E49": 0.125, "E50": 0.130, "E51": 0.085, "E52": 0.055, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 0113Z; spread<=5c legs recorded
# (T0.3 sp10, T0.4 sp15, T0.8+ ask-only -> excluded)
T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.975),
      ("T0.1", 0.7341, 0.850), ("T0.2", 0.5394, 0.635),
      ("T0.5", 0.0694, 0.025), ("T0.6", 0.0224, 0.025),
      ("T0.7", 0.0057, 0.025)]

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.590, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
]
for leg, fair in [("B45", round(B45, 4))] + [(f"E{k}", R[k]) for k in range(45, 56)] + [("A57", round(A57, 4))]:
    mid = M[leg]
    side = "yes" if fair > mid else "no"  # direction a trigger would imply
    rows.append(("T-002", f"RSENATESEATS-27-{leg}", side, fair, mid,
                 f"R seats {leg}", "2026-11-03", "copula rho=0.65 + true sim tails"))
rows.append(
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.115,
     "Derrick Henry 18356 rush yds", "2028-01-01",
     "comp-based upper bound 0.08"),
)
for sfx, fair, mid in T9:
    side = "yes" if fair > mid else "no"
    rows.append(("T-009", f"KXCPI-26OCT-{sfx}", side, fair, mid,
                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-16"))

for thesis, ticker, side, fair, market, event, event_date, src in rows:
    calibration.cmd_record(SimpleNamespace(
        thesis=thesis, ticker=ticker, event=event, event_date=event_date,
        fair=fair, market=market, fair_source=src, force=False))
    kelly.cmd_log(SimpleNamespace(
        thesis=thesis, ticker=ticker, side=side, fair=fair, market=market,
        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))

print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")
