#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 22:12 PT 2026-10-18 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 59.7% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1; gap 2.8c < 8c; Polymarket 64.5, 2c off
  Kalshi mid < 5c -> no cross-check note). 14/14 competitive races on
  market quotes (>=10/14 OK). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14).
  Mids from 0514Z reads; E56/E57 ask-only -> excluded. Spreads 1-3c all
  <=8c. Max |model-mid| = 6.30c on E48 (0.1070 vs 17.0) -- no 10c flag.
  Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.0 (7/15, sp8).
  No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.0 (95/97 sp2 mid 96.0 vs fair
  87.53, gap 8.47c rich) and T0.1 (84/87 sp3 mid 85.5 vs fair 73.41,
  gap 12.09c rich) -- NO ADD anywhere: 2026-10-12 EXIT standing decision;
  live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2
  (-2 T0.2 @ -48, -5 T0.3 @ -53). T0.2 sp6, T0.3 sp17, T0.4 sp8 ->
  spread-invalid, excluded from calibration. T-0.1 (gap 3.17c),
  T0.5 (mid 1.5 vs fair 6.94, gap 5.44c), T1.0 included.
  Vinny 08:41 PT standing close-trigger on +5 T0.3 (executable YES bid >=
  fair 33.46): bid is 17 - not met, HOLDS.
  Mids monotone - no (b) inversion. Invalidation not tripped
  (nowcast unchanged) - all positions hold.
- T-007 pair: 80-leg screen, ONE qualifying pair (28-T1.5 88.0 sp12 vs
  29-T1.5 64.5 sp11, gap 23.5c) -> NO ADD: live +5 29FEB01-T1.5 @ ~68.6
  at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit only if
  gap <10c or pair-avg fair converges). Unrealized vs 64.5 mid: -20.5c.
- T-003 PMUS screen 13/13 ok, all edges -2..-8c (books aligned) -
  no FLAG/NOTE; read-only.
- T-008 CLV snapshot SKIPPED: Odds API quota exhausted (OUT_OF_USAGE_CREDITS)
  - measurement paused until quota resets; settle/report deferred.
- Step 6b H-011 skipped (22:xx, not 14:xx).
Quotes: prod top-of-book this run (results/watch-reads-20261019-0514Z.json).
No trades, no fills, no cancels. No new LIVE-ARMED theses, no new sprints
-> step 10 skip. Realized P&L unchanged (live +$1.02, demo +$4.92; no
close_pnl rows today -> $10/day kill not tripped).
Infra note: the 0513Z reads attempt was killed by a runtime restart; its
orphan python child raced the 0514Z rerun and corrupted the reads file
(two JSON docs concatenated). Repaired by truncating to the first
complete doc; no quote reads were lost. Lesson: thesis_watch_reads.py
writes its own timestamped file AND the wrapper redirects stdout to a
same-minute name - collision when a stale child is still alive.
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
              "legs at thesis max, demo 2/2; Vinny close-trigger on +5 T0.3 "
              "(YES bid>=fair 33.46) not met (bid 17), HOLDS; T-007 gap 23.5c "
              "no fire, live +5 29FEB01-T1.5 holds; T-008 CLV skipped "
              "(Odds API quota exhausted); all hold")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
# seat_distribution only bins Dem 40..60; ~2.9% of sims fall outside.
probs, _, _ = senate_model.assemble_probs()
# seed=7: same RNG as senate_model --dist (seat_distribution default),
# so B45/A57 tails are draw-consistent with the R[45..56] bins above.
totals = senate_model.simulate(probs, rho=0.65, seed=7)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0664, 46: 0.0946, 47: 0.1054, 48: 0.1070, 49: 0.0995,
     50: 0.0894, 51: 0.0781, 52: 0.0664, 53: 0.0509, 54: 0.0384,
     55: 0.0268}  # E56 (0.0180) ask-only -> excluded from legs
# batch mids (0514Z), spreads 1-3c all <=8c; E56/E57 ask-only -> excluded
M = {"B45": 0.075, "E45": 0.075, "E46": 0.095, "E47": 0.125, "E48": 0.170,
     "E49": 0.105, "E50": 0.115, "E51": 0.085, "E52": 0.075, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 0514Z; spread<=5c legs only
# (T0.2 sp6, T0.3 sp17, T0.4 sp8 -> excluded; T0.6-T0.9 one-sided -> excluded)
T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.960),
      ("T0.1", 0.7341, 0.855), ("T0.5", 0.0694, 0.015),
      ("T1.0", 0.00002, 0.015)]  # true tail Phi((0.2688-1.05)/0.19)~1.96e-5;
# unclamped 0.0 would raise math domain error in logloss() at settlement

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.597, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
]
for leg, fair in [("B45", round(B45, 4))] + [(f"E{k}", R[k]) for k in range(45, 56)] + [("A57", round(A57, 4))]:
    mid = M[leg]
    side = "yes" if fair > mid else "no"  # direction a trigger would imply
    rows.append(("T-002", f"RSENATESEATS-27-{leg}", side, fair, mid,
                 f"R seats {leg}", "2026-11-03", "copula rho=0.65 + true sim tails"))
rows.append(
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.11,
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
