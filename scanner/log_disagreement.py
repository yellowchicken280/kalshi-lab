"""Log a pre-trade Gemini disagreement for the us-vs-Gemini scoreboard.

When the 2h watch's pre-trade Gemini fair check disagrees with our fair by
>=10c, the trade still goes through (Vinny 2026-10-12: keep it automated),
but the disagreement is recorded here. Resolution comes from the calibration
ledger: both fairs are recorded via `calibration.py record` (ours as T-NNN,
Gemini's as T-NNN-gemini), and `calibration.py settle --auto` + `report`
score them at settlement.

Usage:
  python log_disagreement.py --thesis T-009 --ticker KXCPI-26OCT-T0.3 \\
      --side yes --our-fair 0.22 --gemini-fair 0.35 --market 0.30 \\
      --contracts 5 --note "trigger (a) fired"
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
OUT = RESULTS / "gemini_disagreements.jsonl"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thesis", required=True)
    ap.add_argument("--ticker", required=True)
    ap.add_argument("--side", required=True, choices=["yes", "no"])
    ap.add_argument("--our-fair", required=True, type=float,
                    help="our P(YES) 0-1")
    ap.add_argument("--gemini-fair", required=True, type=float,
                    help="Gemini's P(YES) 0-1")
    ap.add_argument("--market", required=True, type=float,
                    help="YES price 0-1 at decision time")
    ap.add_argument("--contracts", required=True, type=int)
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "thesis": a.thesis,
        "ticker": a.ticker,
        "side": a.side,
        "our_fair": a.our_fair,
        "gemini_fair": a.gemini_fair,
        "market": a.market,
        "contracts": a.contracts,
        "disagreement_c": round(abs(a.gemini_fair - a.our_fair) * 100, 2),
        "note": a.note,
        "resolved": False,
    }
    RESULTS.mkdir(exist_ok=True)
    with open(OUT, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"logged disagreement: {a.thesis} {a.ticker} "
          f"ours={a.our_fair:.3f} gemini={a.gemini_fair:.3f} "
          f"(gap {row['disagreement_c']:.1f}c) -> {OUT.name}")


if __name__ == "__main__":
    main()
