#!/usr/bin/env python3
"""watch_batch.py — Single reusable calibration + paper-Kelly recorder for the 2h watch.

Replaces the 17 one-off watch_batch_<HHMM>_<YYYYMMDD>.py scripts.
Reads a watch-reads-<ts>.json file (defaulting to the latest in scanner/results/),
computes T-001 and T-002 fairs from a single consistent senate_model simulation
(including exact B45 and A57 tails), and records all qualifying T-001, T-002,
T-005, and T-009 legs into calibration.jsonl and kelly_log.jsonl. Also appends
a structured summary row to results/thesis_watch_log.jsonl (and optional markdown
bullet to thesis_watch_log.md).

Usage:
  python3 scanner/watch_batch.py [--reads results/watch-reads-YYYYMMDD-HHMMZ.json] [--note "..."]
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import calibration  # noqa: E402
import kelly  # noqa: E402
import senate_model  # noqa: E402

RESULTS_DIR = BASE / "results"
WATCH_LOG_JSONL = RESULTS_DIR / "thesis_watch_log.jsonl"
WATCH_LOG_MD = BASE / "thesis_watch_log.md"
PT = ZoneInfo("America/Los_Angeles")

T005_FAIR = 0.08
T002_MAX_SPREAD_C = 8
T009_MAX_SPREAD_C = 5


def latest_reads_file():
    files = sorted(RESULTS_DIR.glob("watch-reads-*.json"))
    if not files:
        raise FileNotFoundError(f"no watch-reads-*.json found in {RESULTS_DIR}")
    return files[-1]


def record_from_reads(reads_path=None, note="", rho=0.65, log_md=None):
    if reads_path is None:
        reads_path = latest_reads_file()
    else:
        reads_path = Path(reads_path)
    data = json.loads(reads_path.read_text())
    nowcast = data.get("nowcast")
    if nowcast is None:
        nowcast_file = RESULTS_DIR / "nowcast_state.json"
        nowcast = float(json.loads(nowcast_file.read_text())["cpi_mom"])
    today_iso = datetime.now(timezone.utc).date().isoformat()
    kelly_note = note or (
        f"auto-recorded from {reads_path.name}; Kelly stays paper-only "
        f"(nowcast {nowcast:.4f})"
    )

    # Single simulation draw for both T-001 control and T-002 ladder (including B45/A57 tails)
    probs, detail, missing = senate_model.assemble_probs()
    ctrl_fair, ladder_fairs = senate_model.r_seat_ladder_fairs(probs, rho=rho)

    rows = []

    # 1. T-001: Senate Control
    c1 = data.get("t001_ctrl") or {}
    if c1.get("mid") is not None and c1.get("sp") is not None and 0 <= c1["sp"] <= 8:
        mkt1 = round(c1["mid"] / 100.0, 4)
        fair1 = round(ctrl_fair, 4)
        side1 = "yes" if fair1 > mkt1 else "no"
        rows.append((
            "T-001",
            "CONTROLS-2026-D",
            side1,
            fair1,
            mkt1,
            "2026 Senate control",
            "2026-11-03",
            f"copula rho={rho}",
        ))

    # 2. T-002: R Senate Seats Ladder
    t002_quotes = data.get("t002") or {}
    slegs = ["B45"] + [f"E{k}" for k in range(45, 58)] + ["A57"]
    for leg in slegs:
        ticker = f"RSENATESEATS-27-{leg}"
        q = t002_quotes.get(ticker) or {}
        if q.get("mid") is None or q.get("sp") is None:
            continue
        if not (0 <= q["sp"] <= T002_MAX_SPREAD_C):
            continue
        fair = round(ladder_fairs[leg], 4)
        mid = round(q["mid"] / 100.0, 4)
        side = "yes" if fair > mid else "no"
        rows.append((
            "T-002",
            ticker,
            side,
            fair,
            mid,
            f"R seats {leg}",
            "2026-11-03",
            f"copula rho={rho} + true sim tails",
        ))

    # 3. T-005: Derrick Henry Career Rushing Yards
    q5 = data.get("t005") or {}
    if q5.get("mid") is not None and q5.get("sp") is not None and 0 <= q5["sp"] <= 40:
        mid5 = round(q5["mid"] / 100.0, 4)
        side5 = "yes" if T005_FAIR > mid5 else "no"
        rows.append((
            "T-005",
            "KXNFLCAREERRSHYDS-DHENRY-18356",
            side5,
            T005_FAIR,
            mid5,
            "Derrick Henry 18356 rush yds",
            "2028-01-01",
            f"comp-based upper bound {T005_FAIR}",
        ))

    # 4. T-009: Oct 2026 CPI m/m Ladder
    t009_quotes = data.get("t009") or {}
    for ticker, q in t009_quotes.items():
        if q.get("mid") is None or q.get("sp") is None or q.get("fair") is None:
            continue
        if not (0 <= q["sp"] <= T009_MAX_SPREAD_C):
            continue
        fair9 = round(q["fair"] / 100.0, 4)
        mid9 = round(q["mid"] / 100.0, 4)
        side9 = "yes" if fair9 > mid9 else "no"
        rows.append((
            "T-009",
            ticker,
            side9,
            fair9,
            mid9,
            "Oct 2026 CPI m/m",
            "2026-11-10",
            f"nowcast {nowcast:.4f} {today_iso}",
        ))

    for thesis, ticker, side, fair, market, event, event_date, src in rows:
        calibration.cmd_record(SimpleNamespace(
            thesis=thesis,
            ticker=ticker,
            event=event,
            event_date=event_date,
            fair=fair,
            market=market,
            fair_source=src,
            force=False,
        ))
        kelly.cmd_log(SimpleNamespace(
            thesis=thesis,
            ticker=ticker,
            side=side,
            fair=fair,
            market=market,
            actual_contracts=0,
            actual_notional_cents=0.0,
            note=kelly_note,
        ))

    # Append structured watch run record to results/thesis_watch_log.jsonl
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    now_utc = datetime.now(timezone.utc)
    now_pt = now_utc.astimezone(PT).strftime("%Y-%m-%d %H:%M PT")
    log_entry = {
        "ts": now_utc.isoformat(),
        "pt": now_pt,
        "reads_file": reads_path.name,
        "nowcast": nowcast,
        "t001_fair": round(ctrl_fair, 4),
        "t002_b45": round(ladder_fairs["B45"], 4),
        "t002_a57": round(ladder_fairs["A57"], 4),
        "rows_recorded": len(rows),
        "note": kelly_note,
    }
    with open(WATCH_LOG_JSONL, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

    if log_md:
        with open(WATCH_LOG_MD, "a") as f:
            f.write(f"- {now_pt}: {log_md.strip()}\n")

    print(f"\nDONE: {len(rows)} calibration rows upserted, {len(rows)} kelly rows logged")
    return rows


def main():
    ap = argparse.ArgumentParser(
        description="Reusable calibration + paper-Kelly recorder for the 2h watch"
    )
    ap.add_argument(
        "--reads",
        default=None,
        help="Path to watch-reads-*.json (defaults to latest in scanner/results/)",
    )
    ap.add_argument("--note", default="", help="Note for kelly_log.jsonl")
    ap.add_argument(
        "--log-md",
        default=None,
        help="Optional markdown bullet summary to append to scanner/thesis_watch_log.md",
    )
    ap.add_argument("--rho", type=float, default=0.65, help="Senate copula rho (default 0.65)")
    args = ap.parse_args()
    record_from_reads(reads_path=args.reads, note=args.note, rho=args.rho, log_md=args.log_md)


if __name__ == "__main__":
    main()
