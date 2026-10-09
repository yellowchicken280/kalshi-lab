#!/usr/bin/env python3
"""Daily FedWatch-vs-Kalshi read for S-003 (cme-fedwatch trial).

Appends one row per run to results/fedwatch_daily.jsonl:
  {ts, trade_date, meeting, fedwatch_hold, fedwatch_hike, kalshi_h25_mid, dev_c}
dev_c = Kalshi-implied P(25bp hike) - FedWatch P(hike), in cents.
Feeds T-010's daily FedWatch side and the H-009 retrospective dev series.
Free: cme-fedwatch (CME settlements + FRED) + Kalshi public book.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cme_fedwatch import get_probabilities
from live_trade import client
from hypothesis_reads import book

MEETING = "2026-10-28"
H25 = "KXFEDDECISION-26OCT-H25"

probs = get_probabilities(MEETING)
meet = [m for m in probs["meetings"] if m["date"] == MEETING][0]
p = meet["probabilities"]
hold = p.get("3.75%-4.00%")
hike = p.get("4.00%-4.25%")

c = client()
yb, ya = book(c, H25)
mid = (yb + ya) / 200 if (yb is not None and ya is not None) else None
dev_c = round((mid * 100 - hike), 2) if (mid is not None and hike is not None) else None

row = {"ts": datetime.now(timezone.utc).isoformat(),
       "trade_date": probs.get("trade_date"), "meeting": MEETING,
       "fedwatch_hold": hold, "fedwatch_hike": hike,
       "kalshi_h25_mid": mid, "dev_c": dev_c}
with open("results/fedwatch_daily.jsonl", "a") as f:
    f.write(json.dumps(row) + "\n")
print(json.dumps(row))
