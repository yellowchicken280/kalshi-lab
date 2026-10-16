#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 04:12 PT 2026-10-16 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 58.2% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1; gap 4.3c < 8c; Polymarket 64.5, 2c off
  Kalshi < 5c -> no cross-check note). Live run this run.
- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14):
  B45 P(R<=44)=0.0853, A57 P(R>=58)=0.0260 (n=40000, seed 7, live probs).
  Mids from 1114Z reads; spreads 1-2c all <=8c; E56/E57 one-sided ->
  excluded. Max |model-mid| = 4.33c on E48 (0.1067 vs 15.0) -- no 10c
  flag. Stays research (not LIVE-ARMED).
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9,
  two-sided). No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.0 (95/97, sp2, mid 96.0 vs fair
  87.53, gap 8.47c, rich side), T0.1 (84/87, sp3, mid 85.5 vs fair
  73.41, gap 12.09c, rich side), T0.3 (20/22, sp2, mid 21.0 vs fair
  33.46, gap 12.46c, cheap side) and T0.4 (8/10, sp2, mid 9.0 vs fair
  17.01, gap 8.01c, cheap side) -- NO ADD: 2026-10-12 EXIT standing
  decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4); demo 2/2
  (-2 T0.2 @ -48, -5 T0.3 @ -53). Mids monotone -- no (b) inversion.
  Invalidation not tripped (nowcast unchanged) -- all positions hold.
  T0.4 spread now VALID (sp2, was sp6) -> included in calibration this
  run. T0.8/T0.9/T1.0 one-sided -> excluded.
- T-007 pair: FIRED again (28-T1.5 87.0 sp12 vs 29-T1.5 68.5 sp3,
  gap 18.5, only qualifying pair in 80-leg screen) -- NO ADD: live +5
  29FEB01-T1.5 @ 68.6 at thesis max + 2026-10-12 EXIT standing decision;
  HOLDS (exit only if gap <10c or pair-avg fair ~77.75 converges to
  entry); live unrealized vs 68.5 mid: ~0.0c.
- T-003 PMUS screen: 13/13 pairs read OK, all tagged ok (edges -2..-7c,
  books aligned) -- no FLAG/NOTE.
- T-008 CLV snapshot - measurement only (bg).
- Step 6b H-011: not 14:xx local, skipped per schedule.
- Step 10: no new LIVE-ARMED theses, no new sprints -> skipped.
Quotes: prod top-of-book this run (watch-reads-20261016-1114Z.json).
No trades this run. No live/demo orders, fills, or cancels; realized
P&L unchanged (live +$1.02, demo +$4.92; daily-loss kill not tripped).
No new series.
"""
import sys
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibration, kelly

KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
              "nowcast unchanged 0.2688 -> T-009 (a) mechanical fires on T0.0 "
              "(rich, gap 8.47c), T0.1 (rich, gap 12.09c), T0.3 (cheap, gap "
              "12.46c), T0.4 (cheap, gap 8.01c) only; NO ADD per 2026-10-12 "
              "EXIT standing decision - live 2/2 legs at thesis max (+5 T0.3, "
              "-5 T0.4), demo 2/2; T0.4 spread valid again (sp2), included; "
              "T-007 pair FIRED (gap 18.5), live +5 29FEB01-T1.5 @ 68.6 HOLDS; "
              "T-003 PMUS 13/13 ok, no FLAG/NOTE; H-011 n/a (04:xx); all "
              "positions hold")

# T-002 fairs (rho=0.65 --dist printout, this run): exact P(R seats=k)
R = {45: 0.0606, 46: 0.0901, 47: 0.1025, 48: 0.1067, 49: 0.1003,
     50: 0.0920, 51: 0.0828, 52: 0.0689, 53: 0.0527, 54: 0.0393,
     55: 0.0277}
B45, A57 = 0.0853, 0.0260  # TRUE sim tails, n=40000 seed 7, live probs
# batch mids (1114Z), spreads 1-2c all <=8c; E56/E57 one-sided -> excluded
M = {"B45": 0.095, "E45": 0.075, "E46": 0.085, "E47": 0.140, "E48": 0.150,
     "E49": 0.125, "E50": 0.110, "E51": 0.075, "E52": 0.055, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 1114Z; spread<=5c legs only
# (T0.8/T0.9/T1.0 one-sided -> excluded)
T9 = [("T-0.1", 0.9533, 0.975), ("T0.0", 0.8753, 0.960),
      ("T0.1", 0.7341, 0.855), ("T0.2", 0.5394, 0.545),
      ("T0.3", 0.3346, 0.210), ("T0.4", 0.1701, 0.090),
      ("T0.5", 0.0694, 0.035), ("T0.6", 0.0224, 0.025),
      ("T0.7", 0.0057, 0.025)]

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.582, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
]
for leg, fair in [("B45", B45)] + [(f"E{k}", R[k]) for k in range(45, 56)] + [("A57", A57)]:
    mid = M[leg]
    side = "yes" if fair > mid else "no"
    rows.append(("T-002", f"RSENATESEATS-27-{leg}", side, round(fair, 4), mid,
                 f"R seats {leg}", "2026-11-03", "copula rho=0.65 + true sim tails"))
rows.append(("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.115,
             "Derrick Henry 18356 rush yds", "2028-01-01", "comp-based upper bound 0.08"))
for leg, fair, mid in T9:
    side = "yes" if fair > mid else "no"
    rows.append(("T-009", f"KXCPI-26OCT-{leg}", side, fair, mid,
                 f"Oct CPI m/m > {leg}", "2026-11-10",
                 "nowcast 0.2688 2026-10-16"))

for th, tick, side, fair, market, ev, evdate, src in rows:
    calibration.cmd_record(SimpleNamespace(
        thesis=th, ticker=tick, event=ev, event_date=evdate,
        fair=fair, market=market, fair_source=src, force=False))
    kelly.cmd_log(SimpleNamespace(
        thesis=th, ticker=tick, side=side, fair=fair, market=market,
        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))
print(f"recorded {len(rows)} calibration rows + kelly rows")
