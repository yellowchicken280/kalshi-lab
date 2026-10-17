#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 14:12 PT 2026-10-17 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 59.1% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1; gap 3.4c < 8c; Polymarket 64.5, 2c off
  Kalshi mid < 5c -> no cross-check note). 31/35 races on quotes; ALL 14
  competitive on market quotes (>=10/14 OK). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14).
  Mids from 2113Z reads; spreads 1-3c all <=8c; E56/E57 ask-only ->
  excluded. Max |model-mid| = 6.41c on E48 (0.1059 vs 17.0) -- no 10c
  flag. Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9).
  No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.0 (96/97 sp1 mid 96.5 vs fair
  87.53, gap 8.97c rich) and T0.1 (83/87 sp4 mid 85.0 vs fair 73.41,
  gap 11.59c rich) -- NO ADD: 2026-10-12 EXIT standing decision; live
  2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48,
  -5 T0.3 @ -53). T0.2 (61/62 sp1 mid 61.5 vs fair 53.94, gap 7.56c) no
  fire. T0.3 (26/32 sp6, mid 29.0 vs fair 33.46) and T0.4 (8/17 sp9,
  mid 12.5 vs fair 17.01) spread-invalid, excluded from calibration,
  HOLD per precedent. Vinny 08:41 PT standing close-trigger on +5 T0.3
  (executable YES bid >= fair 33.46): bid is 26 - not met, HOLDS.
  Mids monotone - no (b) inversion. Invalidation not tripped
  (nowcast unchanged) - all positions hold.
- T-007 pair: 80-leg screen, ONE qualifying pair (28-T1.5 89.0 sp16 vs
  29-T1.5 68.5 sp3, gap 20.5c < 25c, only qualifying pair) -> no fire;
  live +5 29FEB01-T1.5 @ ~68.6 HOLDS (exit only if gap <10c or
  pair-avg fair converges); unrealized vs 68.5 mid: ~-0.1c.
- T-003 PMUS screen 13/13 ok, all edges -2..-8c (books aligned) -
  no FLAG/NOTE; read-only.
- T-008 CLV snapshot OK (24 legs, 1 Odds API credit) - measurement only.
- Step 6b H-011 read landed (14:xx run): KXBTCD-26OCT1817 spot ~$81500,
  implied 0.99 vs realized 1.48, diff -0.50 vol pts; row appended to
  results/h11_btc_vol.jsonl - measurement only.
Quotes: prod top-of-book this run (results/watch-reads-20261017-2113Z.json).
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
              "T0.0/T0.1 (rich); NO ADD per 2026-10-12 standing - live 2/2 "
              "legs at thesis max, demo 2/2; T0.3 sp6 / T0.4 sp9 "
              "spread-invalid, HOLD per precedent; Vinny close-trigger "
              "(bid>=33.46) not met on T0.3 (bid 26); T-007 gap 20.5c no "
              "fire, live +5 29FEB01-T1.5 holds; all hold")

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
R = {45: 0.0628, 46: 0.0913, 47: 0.1047, 48: 0.1059, 49: 0.1004,
     50: 0.0895, 51: 0.0815, 52: 0.0679, 53: 0.0524, 54: 0.0388,
     55: 0.0270}
# batch mids (2113Z), spreads 1-3c all <=8c; E56/E57 ask-only -> excluded
M = {"B45": 0.095, "E45": 0.075, "E46": 0.095, "E47": 0.145, "E48": 0.170,
     "E49": 0.115, "E50": 0.135, "E51": 0.085, "E52": 0.055, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 2113Z; spread<=5c legs recorded
# (T0.3 sp6, T0.4 sp9, T0.8+ ask-only -> excluded)
T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.965),
      ("T0.1", 0.7341, 0.850), ("T0.2", 0.5394, 0.615),
      ("T0.5", 0.0694, 0.025), ("T0.6", 0.0224, 0.025),
      ("T0.7", 0.0057, 0.025)]

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.591, 0.625,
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
                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-17"))

for thesis, ticker, side, fair, market, event, event_date, src in rows:
    calibration.cmd_record(SimpleNamespace(
        thesis=thesis, ticker=ticker, event=event, event_date=event_date,
        fair=fair, market=market, fair_source=src, force=False))
    kelly.cmd_log(SimpleNamespace(
        thesis=thesis, ticker=ticker, side=side, fair=fair, market=market,
        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))

print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")
