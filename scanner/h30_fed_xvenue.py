#!/usr/bin/env python3
"""H-030: Kalshi vs PMUS October-FOMC hold-leg cross-venue gap.

Daily ~9am PT Oct 20-28: Kalshi KXFEDDECISION-26OCT-H0 YES mid (order
book) vs PMUS rdc-usfed-fomc-2026-10-28-nochng BBO mid (public gateway).
Metric: dev = Kalshi H0 mid - PMUS no-change mid; predicts persistent
|mean dev| >= 1.5c over ~9 days; REJECT if <= 0.5c.

Free (Kalshi + PMUS keyless gateway; the /bbo endpoint is robust to the
gateway's large-response flakiness). Appends one row per run to
results/h30_fed_xvenue.jsonl. Fail-loud: any unquotable leg voids the
day's dev (recorded None with a note).

Flash-triage winner #2, 2026-10-20 (18/20): unblocked cross-venue
basis test on proven /bbo infrastructure. Different cut from H-018
(Kalshi-internal spreads), H-020 (Kalshi-internal dovish drift), and
T-010 (Kalshi vs professional FedWatch): this is retail-venue parity.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "h30_fed_xvenue.jsonl"
sys.path.insert(0, str(ROOT))

from h27_control_read import yes_mid      # Kalshi orderbook YES mid (fail-loud)
from s17_control_compare import pmus_mid  # PMUS /bbo mid with stub/wide guards

KALSHI_H0 = "KXFEDDECISION-26OCT-H0"
PMUS_NOCHG = "rdc-usfed-fomc-2026-10-28-nochng"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()
    try:
        km, knote, kzero = yes_mid(KALSHI_H0)
    except Exception as e:  # noqa: BLE001
        km, knote, kzero = None, f"unexpected error: {type(e).__name__}", False
    if kzero:
        km, knote = None, (knote or "") + " [zero-YES-bid: voided]"
    pm, _, _, pnote = pmus_mid(PMUS_NOCHG)
    dev = round(km - pm, 2) if (km is not None and pm is not None) else None
    row = {"ts": ts,
           "kalshi_h0_mid_c": km, "kalshi_note": knote,
           "pmus_nochg_mid_c": pm, "pmus_note": pnote,
           "dev_kalshi_minus_pmus_c": dev}
    with open(OUT, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"H-030: Kalshi H0 {km} vs PMUS no-change {pm} -> dev {dev}")
    print("appended", OUT)


if __name__ == "__main__":
    main()
