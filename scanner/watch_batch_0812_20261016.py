#!/usr/bin/env python3
"""Batch calibration + paper-Kelly rows for the 08:12 PT 2026-10-16 watch run.

Fairs computed fresh this run:
- T-001: senate_model.py live (rho=0.65) -> 58.5% vs control mid 62.5
  (CONTROLS-2026-D 62/63, sp1 <= 6c; gap 4.0c < 8c; Polymarket 64.5, 2c off
  Kalshi mid < 5c -> no cross-check note). 31/35 races on market quotes,
  ALL 14 competitive on market quotes (missing competitive: []). No fire.
- T-002: senate_model.py --dist (rho=0.65) printout, exact P(R seats=k);
  TRUE sim tails via raw simulate() totals (AGENTS.md lesson 2026-10-14):
  B45 = P(R<=44), A57 = P(R>=58). 13/15 legs two-sided (E56/E57 one-sided
  -> excluded; spreads 1-2c all <=8c). Max |model-mid| = 4.29c on E48
  (0.1071 vs 15.0) -- no 10c flag. Stays research.
- T-005: comp-based upper bound 0.08 (standing) vs mid 11.5 (7/16, sp9).
  No trigger (needs bid >= 30c).
- T-009: nowcast UNCHANGED 0.2688 (changed=false; sigma 0.19). Trigger (a)
  FIRED mechanically on T0.0 (98/99 sp1 mid 98.5 vs fair 87.53, gap
  10.97c, rich side) and T0.1 (83/87 sp4 mid 85.0 vs fair 73.41, gap
  11.59c, rich side) -- NO ADD per 2026-10-12 no-new-entries standing
  decision; live 2/2 legs at thesis max (+5 T0.3, -5 T0.4), demo 2/2
  (-2 T0.2 @ -48, -5 T0.3 @ -53). NOTE: T0.3 repriced 21/23 -> 28/40
  (sp12, size 1/3, mid 34.0) vs fair 33.46 -- gap collapsed to 0.54c;
  the leg CONVERGED to the nowcast fair. Written invalidation rules do
  not strictly fire (nowcast unchanged, no methodology change) and the
  2026-10-12 standing decision says exit per invalidation rules only,
  while the 2026-10-07 precedent exited demo on convergence (gap 1.2c) --
  ambiguous real-money call -> default-deny: HOLD +5 T0.3 long (avg ~24,
  now +10c/contract at mid) and -5 T0.4 short (avg ~21.4, bid 10, now
  +11c/contract), QUEUED for Vinny. T0.4 gap 6.01c < 8c, spread 2c tight.
  Mids monotone -- no (b) inversion. Live realized P&L unchanged (+$1.02).
- T-007 pair: 80-leg screen, ONE qualifying pair (28-T1.5 87.0 sp12 vs
  29-T1.5 68.5 sp3, gap 18.5c, both <=25c) -> FIRED (96th). NO ADD:
  live +5 29FEB01-T1.5 @ ~68.6 at thesis max + 2026-10-12 EXIT standing
  decision; HOLDS (exit only if gap <10c or spreads >25c; pair-avg fair
  ~77.75 vs entry ~68.6).
- T-003 PMUS screen 13/13 ok, all edges -2..-7c (books aligned) -
  no FLAG/NOTE; read-only.
- T-008 CLV snapshot OK (24 legs, 1 Odds API credit; 0 flags >=6c, 0 in
  learning band, max abs dev 2.07c; measurement only).
- Step 6b H-011 skipped (08:12 hour, not 14:12).
Quotes: prod top-of-book this run (results/watch-reads-20261016-1514Z.json).
No trades, no fills, no cancels. No new LIVE-ARMED theses, no new sprints
-> step 10 skip.
"""
import sys
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibration, kelly
import senate_model

KELLY_NOTE = ("no trade this run; Kelly stays paper-only (2026-10-07 decision); "
              "nowcast unchanged 0.2688 -> T-009 (a) mechanical fire on "
              "T0.0/T0.1 (rich, gaps 11/11.6c); NO ADD per 2026-10-12 standing "
              "decision - live 2/2 legs at thesis max, demo 2/2; T0.3 converged "
              "to nowcast fair (gap 0.54c) - ambiguous exit -> HOLD per "
              "default-deny, queued for Vinny; T-007 pair FIRED 96th time, "
              "live +5 29FEB01-T1.5 holds; all other positions hold")

# TRUE sim tails (rho=0.65): sum raw simulate() totals, R<=44 / R>=58.
# seat_distribution only bins Dem 40..60; ~2.9% of sims fall outside.
probs, _, _ = senate_model.assemble_probs()
totals = senate_model.simulate(probs, rho=0.65)
n = len(totals)
B45 = sum(1 for k in totals if 100 - k <= 44) / n
A57 = sum(1 for k in totals if 100 - k >= 58) / n
print(f"B45 P(R<=44)={B45:.4f}  A57 P(R>=58)={A57:.4f}", file=sys.stderr)

# R-seats fairs (rho=0.65) from this run's --dist printout (exact P(R=k))
R = {45: 0.0604, 46: 0.0904, 47: 0.1031, 48: 0.1071, 49: 0.1004,
     50: 0.0909, 51: 0.0824, 52: 0.0680, 53: 0.0525, 54: 0.0388,
     55: 0.0278}
# batch mids (1514Z), spreads 1-2c all <=8c; E56/E57 one-sided -> excluded
M = {"B45": 0.095, "E45": 0.075, "E46": 0.085, "E47": 0.140, "E48": 0.150,
     "E49": 0.125, "E50": 0.120, "E51": 0.075, "E52": 0.055, "E53": 0.045,
     "E54": 0.025, "E55": 0.025, "A57": 0.025}

# T-009 fairs: N(nowcast=0.2688, 0.19^2); mids 1514Z; spread<=5c legs recorded
# (T0.3 sp12 -> excluded; T0.8+ one-sided -> excluded)
T9 = [("T-0.1", 0.9533, 0.985), ("T0.0", 0.8753, 0.985),
      ("T0.1", 0.7341, 0.850), ("T0.2", 0.5394, 0.560),
      ("T0.4", 0.1701, 0.110), ("T0.5", 0.0694, 0.025),
      ("T0.6", 0.0224, 0.025), ("T0.7", 0.0057, 0.025)]

rows = [
    ("T-001", "CONTROLS-2026-D", "no", 0.585, 0.625,
     "2026 Senate control", "2026-11-03", "copula rho=0.65"),
]
for leg, fair in [("B45", round(B45, 4))] + [(f"E{k}", R[k]) for k in range(45, 56)] + [("A57", round(A57, 4))]:
    mid = M[leg]
    side = "yes" if fair > mid else "no"  # direction a trigger would imply
    rows.append(("T-002", f"RSENATESEATS-27-{leg}", side, fair, mid,
                 "2027 Senate R seats", "2026-11-03", "copula rho=0.65"))
rows.append(
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "no", 0.08, 0.115,
     "Derrick Henry 18356+ career rush yds", "2030-01-01",
     "comp-based upper bound 0.08"),
)
for sfx, fair, mid in T9:
    side = "yes" if fair > mid else "no"
    rows.append(("T-009", f"KXCPI-26OCT-{sfx}", side, fair, mid,
                 "Oct 2026 CPI m/m", "2026-11-10", "nowcast 0.2688 2026-10-14"))

for thesis, ticker, side, fair, market, event, event_date, src in rows:
    calibration.cmd_record(SimpleNamespace(
        thesis=thesis, ticker=ticker, event=event, event_date=event_date,
        fair=fair, market=market, fair_source=src, force=False))
    kelly.cmd_log(SimpleNamespace(
        thesis=thesis, ticker=ticker, side=side, fair=fair, market=market,
        actual_contracts=0, actual_notional_cents=0.0, note=KELLY_NOTE))

print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")
