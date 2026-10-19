#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 18:12 PT 2026-10-18 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 59.4% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1; gap 3.1c < 8c; Polymarket 64.5, 2c off
  Kalshi mid < 5c -> no cross-check note). 14/14 competitive races on
  market quotes (>=10/14 OK). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14).
  Mids from 0115Z reads; E57 ask-only -> excluded; spreads 1-2c all <=8c.
  Max |model-mid| = 7.91c on E48 (0.1059 vs 18.5) -- no 10c flag.
  Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9).
  No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19).
  Trigger (a) FIRED mechanically on T0.0 (95/97 sp2 mid 96.0 vs fair
  87.53, gap 8.47c rich), T0.1 (85/87 sp2 mid 86.0 vs fair 73.41, gap
  12.59c rich), T0.2 (66/71 sp5 mid 68.5 vs fair 53.94, gap 14.56c rich)
  -- NO ADD anywhere: 2026-10-12 EXIT standing decision; live 2/2 legs at
  thesis max (+5 T0.3, -5 T0.4), demo 2/2 (-2 T0.2 @ -48, -5 T0.3 @ -53).
  T0.3 (30/34 sp4 mid 32.0 vs fair 33.46, gap 1.46c) no fire; Vinny 08:41 PT
  standing close-trigger on +5 T0.3 (executable YES bid >= fair 33.46):
  bid is 30 - not met, HOLDS. T0.4 (5/15, sp10) spread-invalid this run -
  excluded from calibration. T0.6-T0.9 one-sided -> excluded.
  Mids monotone - no (b) inversion. Invalidation not tripped
  (nowcast unchanged) - all positions hold.
- T-007 pair: 80-leg screen, ONE qualifying pair (28FEB01-T1.5 88.0 sp12
  vs 29FEB01-T1.5 61.0 sp18, gap 27.0c) -> NO ADD: live +5 29FEB01-T1.5
  @ ~68.6 at thesis max + 2026-10-12 EXIT standing decision; HOLDS (exit
  only if gap <10c or pair-avg fair ~77.75 converges).
- T-003 PMUS screen 13/13 ok, all edges -2..-8c (books aligned) -
  no FLAG/NOTE; read-only.
- T-008 CLV snapshot ERRORED: Odds API monthly quota exhausted
  (x-requests-remaining 0, used 500/500) - paid /odds returns an error
  dict, unhandled in cmd_snapshot (TypeError at line 221 on the dict's
  str keys). Measurement only; retried x3. Snaps resume at quota reset.
- Step 6b H-011 skipped (18:xx, not 14:xx).
Quotes: prod top-of-book this run (results/watch-reads-20261019-0115Z.json).
No trades, no fills, no cancels. No new LIVE-ARMED theses, no new sprints
-> step 10 skip. Realized P&L unchanged (live +$1.02, demo +$4.92; no
new close_pnl rows -> $10/day kill not tripped).
NOTE: the 14:12 and 16:12 runs today executed (14:12 left its batch
script + 2113Z reads file; 16:12 left a journal note) but neither appended
its run-log line to theses.md - their states are otherwise recoverable;
this run resumes the log.
"""
import sys
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibration, kelly
import senate_model

KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
              "nowcast unchanged 0.2688 -> T-009 (a) mechanical fire on "
              "T0.0/T0.1/T0.2 (rich); NO ADD per 2026-10-12 standing - live 2/2 "
              "legs at thesis max, demo 2/2; Vinny close-trigger on +5 T0.3 "
              "(YES bid>=fair 33.46) not met (bid 30), HOLDS; T-007 gap 27.0c "
              "no fire, live +5 29FEB01-T1.5 holds; CLV snapshot errored "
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
R = {45: 0.0662, 46: 0.0937, 47: 0.1051, 48: 0.1059, 49: 0.0998,
     50: 0.0892, 51: 0.0787, 52: 0.0671, 53: 0.0514, 54: 0.0388,
     55: 0.0271, 56: 0.0181}
# batch mids (0115Z), spreads 1-2c all <=8c; E57 ask-only -> excluded
M = {"B45": 0.090, "E45": 0.075, "E46": 0.095, "E47": 0.135, "E48": 0.185,
     "E49": 0.105, "E50": 0.125, "E51": 0.085, "E52": 0.070, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "E56": 0.015, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 0115Z; spread<=5c legs only
# (T0.4 sp10 -> excluded; T0.6-T0.9 one-sided -> excluded)
T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.960),
      ("T0.1", 0.7341, 0.860), ("T0.2", 0.5394, 0.685),
      ("T0.3", 0.3346, 0.320), ("T0.5", 0.0694, 0.015),
      ("T1.0", 0.00002, 0.015)]  # true tail Phi((0.2688-1.05)/0.19)~1.96e-5;
# unclamped 0.0 would raise math domain error in logloss() at settlement

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.594, 0.625,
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
