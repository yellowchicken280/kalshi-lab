#!/usr/bin/env python3
"""calibration.py — Brier / log-loss / ECE scoring of our models' fair values.

Our absolute-probability theses produce fair values (senate_model copula,
Cleveland Fed nowcast mapping, comp-based bounds). This ledger records
(fair_prob, market_prob) per (thesis, ticker) and, once events settle, scores
whether OUR model was better calibrated than the market price:

  Brier score = mean((p - outcome)^2)            (lower is better)
  Log loss    = -mean(o*log p + (1-o)*log(1-p))  (lower is better)
  ECE         = sum_b (|bin|/n) * |acc_b - conf_b|, 10 equal-width bins

Each metric is computed for our fair values AND for the market price recorded
at the same timestamp, so the report answers "was our model better calibrated
than the market?"

Ledger: results/calibration.jsonl (gitignored, like other results files).
Upsert key: (thesis, ticker). Re-recording before settlement updates the row
in place (keeps the latest fair+market pair); setting an outcome freezes it.

Covered theses (absolute-probability only):
  T-001  senate_model implied P(Dem Senate control) vs CONTROLS-2026-D mid
  T-002  senate_model --dist P(R seats = k) vs each RSENATESEATS-27 leg mid
  T-005  comp-based fair upper bound (0.08) vs Henry record-leg YES mid
  T-009  nowcast-implied P(CPI m/m > X%) vs each KXCPI-26OCT leg mid
Excluded: T-003 (cross-venue pair, no absolute fair), T-007 (relative-value
pair; fair is the pair average, i.e. market-derived), T-008 (covered by
clv_tracker.py settle/report).

Usage:
  calibration.py record --thesis T-009 --ticker KXCPI-26OCT-T0.3 \\
      --event "October 2026 CPI m/m > 0.3%" --event-date 2026-11-10 \\
      --fair 0.247 --market 0.42 \\
      --fair-source "Cleveland Fed nowcast 0.22 (2026-10-02) -> P(X>=0.35) under N(0.22, 0.19^2)"
  calibration.py settle --ticker KXCPI-26OCT-T0.3 --outcome 1 [--note ...]
  calibration.py settle --auto        # poll Kalshi public API for settled legs
  calibration.py report
"""
import argparse
import json
import math
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
LEDGER = BASE / "results" / "calibration.jsonl"
KALSHI_PUBLIC = "https://api.elections.kalshi.com/trade-api/v2"


def load():
    rows = []
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def save(rows):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def check_prob(name, v):
    if not (0.0 <= v <= 1.0):
        raise SystemExit(f"{name} must be in [0,1], got {v}")


def cmd_record(a):
    check_prob("--fair", a.fair)
    check_prob("--market", a.market)
    rows = load()
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    row = {
        "thesis": a.thesis,
        "ticker": a.ticker,
        "event": a.event,
        "event_date": a.event_date,
        "fair_prob": round(a.fair, 6),
        "fair_source": a.fair_source,
        "market_prob": round(a.market, 6),
        "recorded_at": now,
        "outcome": None,
        "settled_at": None,
        "note": "",
    }
    for i, r in enumerate(rows):
        if r["thesis"] == a.thesis and r["ticker"] == a.ticker:
            if r.get("outcome") is not None and not a.force:
                raise SystemExit(
                    f"refusing: {a.thesis} {a.ticker} already settled "
                    f"(outcome={r['outcome']}); use --force to overwrite"
                )
            row["outcome"] = r.get("outcome")
            row["settled_at"] = r.get("settled_at")
            row["note"] = r.get("note", "")
            rows[i] = row
            save(rows)
            print(f"updated {a.thesis} {a.ticker}: fair={a.fair:.4f} market={a.market:.4f}")
            return
    rows.append(row)
    save(rows)
    print(f"recorded {a.thesis} {a.ticker}: fair={a.fair:.4f} market={a.market:.4f}")


def fetch_market(ticker):
    req = urllib.request.Request(
        f"{KALSHI_PUBLIC}/markets/{ticker}", headers={"User-Agent": "kalshi-lab/1.0"}
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())["market"]


def cmd_settle(a):
    rows = load()
    if a.auto:
        changed = 0
        for r in rows:
            if r.get("outcome") is not None:
                continue
            try:
                m = fetch_market(r["ticker"])
            except Exception as e:
                print(f"{r['ticker']}: lookup failed ({e})")
                continue
            result = (m.get("result") or "").lower()
            # Kalshi markets land in "finalized" with the result populated
            # (Oct CPI legs verified 2026-11-20: status "finalized",
            # result "yes"/"no"); accept both terminal states, mirroring
            # clv_tracker.kalshi_result.
            if m.get("status") in ("settled", "finalized") and result in ("yes", "no"):
                r["outcome"] = 1 if result == "yes" else 0
                r["settled_at"] = datetime.now(timezone.utc).astimezone().isoformat(
                    timespec="seconds"
                )
                r["note"] = (r.get("note", "") + " auto-settled from Kalshi API").strip()
                changed += 1
                print(f"{r['ticker']}: settled -> outcome {r['outcome']}")
        save(rows)
        print(f"auto-settle done: {changed} newly settled")
        return
    if a.outcome not in (0, 1):
        raise SystemExit("--outcome must be 0 or 1")
    # Settle EVERY matching row (a ticker can have companion -gemini rows);
    # the old code returned after the first match and orphaned the rest.
    matched = 0
    now_str = datetime.now(timezone.utc).astimezone().isoformat(
        timespec="seconds"
    )
    for r in rows:
        if r["ticker"] == a.ticker and (a.thesis is None or r["thesis"] == a.thesis):
            r["outcome"] = a.outcome
            r["settled_at"] = now_str
            if a.note:
                r["note"] = a.note
            matched += 1
            print(f"settled {r['thesis']} {r['ticker']}: outcome={a.outcome}")
    if matched == 0:
        raise SystemExit(f"no ledger row for ticker {a.ticker}")
    save(rows)


def brier(ps, os_):
    return sum((p - o) ** 2 for p, o in zip(ps, os_)) / len(ps)


def logloss(ps, os_):
    eps = 1e-9
    tot = 0.0
    for p, o in zip(ps, os_):
        p = min(max(p, eps), 1 - eps)
        tot += -(o * math.log(p) + (1 - o) * math.log(1 - p))
    return tot / len(ps)


def ece(ps, os_, n_bins=10):
    n = len(ps)
    err = 0.0
    for b in range(n_bins):
        lo, hi = b / n_bins, (b + 1) / n_bins
        idx = [i for i, p in enumerate(ps) if (lo < p <= hi) or (b == 0 and p == 0.0)]
        if not idx:
            continue
        conf = sum(ps[i] for i in idx) / len(idx)
        acc = sum(os_[i] for i in idx) / len(idx)
        err += (len(idx) / n) * abs(acc - conf)
    return err


def cmd_report(_a):
    rows = load()
    settled = [r for r in rows if r.get("outcome") is not None]
    pending = [r for r in rows if r.get("outcome") is None]
    print(f"calibration ledger: {len(rows)} predictions, "
          f"{len(settled)} settled, {len(pending)} pending")
    if not settled:
        print("nothing settled yet — scores appear once events resolve "
              "(Oct CPI ~Nov 10, Senate ~Nov 3).")
    else:
        by_thesis = {}
        for r in settled:
            by_thesis.setdefault(r["thesis"], []).append(r)
        print(f"\n{'thesis':<8}{'n':>4}{'base':>7}  "
              f"{'brier_m':>8}{'brier_k':>8}  {'ll_m':>7}{'ll_k':>7}  {'ece_m':>7}")
        print("-" * 62)
        for th in sorted(by_thesis):
            rs = by_thesis[th]
            pm = [r["fair_prob"] for r in rs]
            pk = [r["market_prob"] for r in rs]
            o = [r["outcome"] for r in rs]
            base = sum(o) / len(o)
            print(f"{th:<8}{len(rs):>4}{base:>7.3f}  "
                  f"{brier(pm, o):>8.4f}{brier(pk, o):>8.4f}  "
                  f"{logloss(pm, o):>7.4f}{logloss(pk, o):>7.4f}  "
                  f"{ece(pm, o):>7.4f}")
        print("\nm = our model fair, k = Kalshi market price at record time; "
              "lower is better.")
        # overall
        pm = [r["fair_prob"] for r in settled]
        pk = [r["market_prob"] for r in settled]
        o = [r["outcome"] for r in settled]
        print(f"\nALL ({len(settled)}): brier m={brier(pm, o):.4f} k={brier(pk, o):.4f} | "
              f"logloss m={logloss(pm, o):.4f} k={logloss(pk, o):.4f} | "
              f"ece m={ece(pm, o):.4f}")
    if pending:
        print("\npending:")
        for r in sorted(pending, key=lambda r: (r.get("event_date") or "9999", r["ticker"])):
            ed = r.get("event_date") or "no date"
            print(f"  {r['thesis']:<6} {r['ticker']:<32} fair={r['fair_prob']:.3f} "
                  f"mkt={r['market_prob']:.3f} event {ed}")


def main():
    ap = argparse.ArgumentParser(description="calibration ledger: Brier/logloss/ECE")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("record", help="upsert a (fair, market) prediction")
    r.add_argument("--thesis", required=True)
    r.add_argument("--ticker", required=True)
    r.add_argument("--event", required=True)
    r.add_argument("--event-date", default=None)
    r.add_argument("--fair", type=float, required=True)
    r.add_argument("--market", type=float, required=True)
    r.add_argument("--fair-source", default="")
    r.add_argument("--force", action="store_true")
    r.set_defaults(fn=cmd_record)

    s = sub.add_parser("settle", help="mark outcomes (manual or --auto via API)")
    s.add_argument("--ticker", default=None)
    s.add_argument("--thesis", default=None)
    s.add_argument("--outcome", type=int, choices=[0, 1], default=None)
    s.add_argument("--note", default="")
    s.add_argument("--auto", action="store_true")
    s.set_defaults(fn=cmd_settle)

    rp = sub.add_parser("report", help="Brier / log-loss / ECE per thesis")
    rp.set_defaults(fn=cmd_report)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
