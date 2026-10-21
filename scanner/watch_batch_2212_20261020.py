#!/usr/bin/env python3
"""Watch 2026-10-20 22:12 PT: calibration upserts + paper-Kelly rows (23 each).

T-001: model P(Dem control, rho=0.65)=0.612 vs CONTROLS-2026-D 64/65
(sp1, mid 0.645; gap 3.3c < 8c); Polymarket 64.5 (0c vs Kalshi mid < 5c,
no cross-check note); all races on market quotes (missing=[]) - no fire.
T-002: 13/15 two-sided (E56/E57 ask-only excluded; spreads 1-4c, all
<=8c). Exact-leg fairs from this run's senate_model.py --dist (rho=0.65);
tails B45/A57 from TRUE sim totals (n=40000, seed=7, live probs via
assemble_probs; B45=R<=44 -> 0.1234, A57=R>=58 -> 0.0248 per AGENTS.md).
*** FIRST-EVER 10c SCREEN HIT: E48 mid 21.0 (19/23, sp4) vs fair 0.1086
-> gap 10.14c >= 10c. NO TRADE: T-002 entry trigger was never defined in
writing ("TBD pending a real 10c+ dislocation"); conservative resolution
per methodology s6 -> HOLD + digest line, no live/demo order. Executable
edge at YES bid 19 is only 8.14c pre-fee (~7c post-fee), book thin
(13 @ 19), mid moved 19.5->21.0 in 2h; model (rho=0.65) could be the
error, not the market. Next step is defining the entry trigger in
writing, not trading into an undefined one. All other legs max gap
2.84c (B45).
T-005: DHENRY 7/16 (sp9, mid 11.5) - bid 7c, no trigger (needs >=30c).
T-007: 80-leg screen, ZERO qualifying pairs (vs 1 pair at 18:12). Live
+5 29FEB01-T1.5 @ ~68.6 HOLDS per 2026-10-12 EXIT standing (exit only if
gap <10c or pair-avg fair converges). Mark: bid 43 / ask 70 (sp27, wide),
mid 56.5 -> -12.1c/ct mid-mark.
T-009: (a) FIRED mechanically on T0.1 (rich, gap 9.09c), T0.3 (cheap,
gap 17.96c), T0.4 (cheap, gap 14.51c) - NO ADD per 2026-10-12 EXIT
standing; live +5 T0.3 / -5 T0.4 at thesis max, demo -2 T0.2 / -5 T0.3.
Ladder kept repricing down: T0.3 mid 17.5->15.5, T0.4 mid 3.0->2.5
(nowcast unchanged - pure market move). Vinny standing close-trigger on
+5 T0.3 (YES bid >= fair 33.46): bid 15, not met, HOLDS. T0.0 gap 6.97c
<8c no fire; T0.6-T0.8 and T1.0 bidless (no mid) - excluded from
calibration. Mids monotone - no (b) inversion. Invalidation not tripped
(nowcast unchanged) - all positions hold. Live marks: T0.3 -8.5c/ct
mid-mark, T0.4 short +18.9c/ct (deep in the money).
T-003 PMUS screen: 13/13 pairs ok, edges -1..-7c - no FLAG/NOTE;
read-only, no action.
T-008 CLV: skipped (Odds API quota exhausted, resets Nov 1).
Nowcast unchanged (changed=false) - the stale-nowcast no-add rule applies
normally.
kelly side = "yes" if fair > market else "no" (yes-space; kelly.py
complements internally). T0.9 fair 0.0002 raw (nonzero, log-loss safe).
No trades this run; Kelly stays paper-only.
"""
import subprocess, sys

V = sys.executable
NOTE = "watch 2026-10-20 22:12 PT; no trades; Kelly stays paper-only"
CAL = "calibration.py"
KELLY = "kelly.py"

# (thesis, ticker, event, event_date, fair, market, fair_source)
rows = [
    ("T-001", "CONTROLS-2026-D", "Dem control Senate 2026", "2026-11-03",
     0.612, 0.645, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-B45", "R seats<=44", "2026-11-03",
     0.1234, 0.095, "copula rho=0.65 true-sim tails seed7"),
    ("T-002", "RSENATESEATS-27-E45", "R seats=45", "2026-11-03", 0.0684, 0.085, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E46", "R seats=46", "2026-11-03", 0.1012, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E47", "R seats=47", "2026-11-03", 0.1101, 0.125, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E48", "R seats=48", "2026-11-03", 0.1086, 0.210, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E49", "R seats=49", "2026-11-03", 0.1002, 0.095, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E50", "R seats=50", "2026-11-03", 0.0883, 0.115, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E51", "R seats=51", "2026-11-03", 0.0755, 0.065, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E52", "R seats=52", "2026-11-03", 0.0617, 0.055, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E53", "R seats=53", "2026-11-03", 0.0491, 0.035, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E54", "R seats=54", "2026-11-03", 0.0362, 0.025, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-E55", "R seats=55", "2026-11-03", 0.0248, 0.015, "copula rho=0.65"),
    ("T-002", "RSENATESEATS-27-A57", "R seats>=58", "2026-11-03",
     0.0248, 0.015, "copula rho=0.65 true-sim tails seed7"),
    ("T-005", "KXNFLCAREERRSHYDS-DHENRY-18356", "Derrick Henry 18356+ career rush yds",
     "2029-01-01", 0.08, 0.115, "comp-based upper bound"),
    ("T-009", "KXCPI-26OCT-T-0.1", "Oct CPI m/m > -0.1%", "2026-11-10", 0.9533, 0.955, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.0", "Oct CPI m/m > 0.0%", "2026-11-10", 0.8753, 0.945, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.1", "Oct CPI m/m > 0.1%", "2026-11-10", 0.7341, 0.825, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.2", "Oct CPI m/m > 0.2%", "2026-11-10", 0.5394, 0.530, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.3", "Oct CPI m/m > 0.3%", "2026-11-10", 0.3346, 0.155, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.4", "Oct CPI m/m > 0.4%", "2026-11-10", 0.1701, 0.025, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.5", "Oct CPI m/m > 0.5%", "2026-11-10", 0.0694, 0.015, "nowcast 0.2688 2026-10-20"),
    ("T-009", "KXCPI-26OCT-T0.9", "Oct CPI m/m > 0.9%", "2026-11-10", 0.0002, 0.015, "nowcast 0.2688 2026-10-20"),
]

def run(*args):
    r = subprocess.run([V, args[0], *args[1:]], capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", args[1:], r.stderr.strip()[:200])
        sys.exit(1)

n = 0
for th, tk, ev, evd, f, m, src in rows:
    run(CAL, "record", "--thesis", th, "--ticker", tk, "--event", ev,
        "--event-date", evd, "--fair", str(f), "--market", str(m),
        "--fair-source", src)
    side = "yes" if f > m else "no"
    run(KELLY, "log", "--thesis", th, "--ticker", tk, "--side", side,
        "--fair", str(f), "--market", str(m),
        "--actual-contracts", "0", "--actual-notional-cents", "0.0",
        "--note", NOTE)
    n += 1
print(f"OK: {n} calibration rows upserted, {n} paper-Kelly rows logged")
