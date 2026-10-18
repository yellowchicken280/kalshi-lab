#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 12:12 PT 2026-10-18 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 59.2% vs CONTROLS-2026-D mid
  62.5 (62/63, sp1; gap 3.3c < 8c; Polymarket Senate-2026 Dem 64.5, 2c off
  Kalshi mid < 5c -> no cross-check note). 32/35 races on market quotes;
  ALL 14 competitive on market quotes (>=10/14 OK). No fire.
- T-002: single assemble_probs() snapshot this run; R45..56 via
  seat_distribution(d)[100-k] (rho=0.65); TRUE sim tails via raw
  simulate() totals, seed=7 (fresh Random(7) per call, draw-consistent):
  B45=0.1266, A57=0.0246. Mids from the 1914Z prod reads (all spreads
  1-2c <= 8c; E57 ask-only -> excluded). Max |model-mid| = 8.03c on E48
  (0.1047 vs 18.5) -- no 10c flag. Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9).
  No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false, delta 0bp; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.0 (96/97 sp1 mid 96.5 vs fair
  87.53, gap 8.97c rich), T0.1 (83/85 sp2 mid 84.0 vs fair 73.41, gap
  10.59c rich), T0.2 (68/69 sp1 mid 68.5 vs fair 53.94, gap 14.56c rich)
  -- NO ADD anywhere: 2026-10-12 EXIT standing decision; live 2/2 legs at
  thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53).
  T0.3 (32/34 sp2 mid 33.0 vs fair 33.46, gap 0.46c) no fire; Vinny
  08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >= fair
  33.46): bid is 32 - not met, HOLDS. T0.4 (8/15 sp7) spread-invalid ->
  excluded from calibration. Mids monotone - no (b) inversion.
  Invalidation not tripped (nowcast unchanged) - all positions hold.
- T-007 pair: 80-leg screen, ONE qualifying pair (28-T1.5 87.5 sp13 vs
  29-T1.5 62.0 sp16, gap 25.5c) -> NO ADD: live +5 29FEB01-T1.5 @ ~68.6
  at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if
  gap <10c or pair-avg fair converges). Unrealized vs 62.0 mid: -33c.
- T-003 PMUS screen 13/13 ok, all edges -2..-8c (books aligned) -
  no FLAG/NOTE; read-only.
- T-008 CLV snapshot OK (22 legs, 1 Odds API credit) - measurement only;
  weekend slate in progress (Sunday games today), settle after.
- Step 6b H-011 skipped (12:xx, not 14:xx).
"""
import sys
sys.path.insert(0, ".")
import calibration
import kelly
from argparse import Namespace as SimpleNamespace

KELLY_NOTE = "2026-10-18 12:12 PT watch; 0 contracts actual (no trades)"

# R-seats fairs (rho=0.65) from this run's single assemble_probs() snapshot
# (1918Z): R[k] = seat_distribution(d)[100-k]; tails = raw simulate() totals
# with seed=7 (fresh Random(7) per call -> draw-consistent with the bins).
R = {45: 0.0650, 46: 0.0928, 47: 0.1036, 48: 0.1047, 49: 0.0995,
     50: 0.0887, 51: 0.0795, 52: 0.0677, 53: 0.0519, 54: 0.0389,
     55: 0.0274, 56: 0.0182}
B45, A57 = 0.1266, 0.0246
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)
# batch mids (1914Z prod reads): spreads 1-2c all <=8c; E57 ask-only excluded
M = {"B45": 0.090, "E45": 0.075, "E46": 0.095, "E47": 0.135, "E48": 0.185,
     "E49": 0.105, "E50": 0.125, "E51": 0.085, "E52": 0.070, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "E56": 0.015, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2), P(X >= K+0.05); mids 1914Z;
# spread<=5c legs only (T0.4 sp7 -> excluded; T0.6-T0.9 one-sided -> excluded)
T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.965),
      ("T0.1", 0.7341, 0.840), ("T0.2", 0.5394, 0.685),
      ("T0.3", 0.3346, 0.330), ("T0.5", 0.0694, 0.015),
      ("T1.0", 0.00002, 0.015)]  # true tail Phi((0.2688-1.05)/0.19)~1.96e-5;
# unclamped 0.0 would raise math domain error in logloss() at settlement

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.592, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
]
for leg, fair in [("B45", round(B45, 4))] + [(f"E{k}", R[k]) for k in range(45, 57)] + [("A57", round(A57, 4))]:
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
                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-18"))

for thesis, ticker, side, fair, market, event, event_date, src in rows:
    calibration.cmd_record(SimpleNamespace(
        thesis=thesis, ticker=ticker, event=event, event_date=event_date,
        fair=fair, market=market, fair_source=src, force=False))
    kelly.cmd_log(SimpleNamespace(
        thesis=thesis, ticker=ticker, side=side, fair=fair, market=market,
        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))

print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")
