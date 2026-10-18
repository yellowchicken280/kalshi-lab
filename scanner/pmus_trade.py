#!/usr/bin/env python3
"""pmus_trade.py — REAL-MONEY Polymarket US trading harness.

PRODUCTION ONLY. Every order moves real dollars on Vinny's funded
Polymarket US account (QCX LLC, CFTC DCM — a separate exchange from
polymarket.com with its own books, USD settlement).

This is the PMUS counterpart to live_trade.py: same guardrails, same
thesis gate, same kill switch, separate journal. Venues are treated at
the same level (methodology.md section 6).

Key material (NEVER in the repo, NEVER in chat):
  ~/.polymarket_us/key_id     (API key id, chmod 600)
  ~/.polymarket_us/secret.key (Ed25519 secret, base64, chmod 600)
Revoke/rotate from Polymarket US account settings at any time.

KEY-ROTATION INTERLOCK: --live refuses unless
  ~/.polymarket_us/key_rotated exists. The Oct-2026 key was exposed in a
tool log, so live orders stay disabled until Vinny confirms rotation and
the file is touched (after re-testing auth).

Limits (hard-coded, change only with Vinny's explicit approval):
  MAX_CONTRACTS_PER_ORDER = 10
  MAX_NOTIONAL_PER_ORDER_USD = 5.00   ($5 per order)
  MAX_POSITION_PER_SLUG = 15 shares
  MAX_DAY_REALIZED_LOSS_CENTS = 1000  ($10/day, per PMUS journal)
  Kill switch: the SAME ~/.kalshi/kill_switch file gates PMUS too —
  one switch halts every venue.

Fees: PMUS taker = ceil_cents(0.0695 * C * P * (1-P)) per order
(near-identical to Kalshi's 0.07). Maker rebate -0.0125*C*P*(1-P)
is NOT modeled — this harness only crosses the spread (taker).

Each binary outcome is its own market slug on PMUS
(e.g. ewc-usse-tx-2026-11-03-dem). This harness trades YES shares per
slug; "buy NO on X" = buy YES on X's complementary slug.

Safety rules:
  - Dry-run by default; pass --live to submit a real order.
  - EVERY order needs --thesis T-NNN, listed under LIVE-ARMED in
    theses.md. Bullets mentioning PAIR do not arm (paired execution
    needs its own harness; never leg a pair alone).
  - --marketable (used by automation): refuse unless the public BBO
    shows a contra price at-or-better than the limit right now.
    No blind resting orders in auto mode.
  - If the positions endpoint can't be parsed, --live refuses: position
    limits must be verifiable.

Usage:
  pmus_trade.py balance
  pmus_trade.py positions
  pmus_trade.py bbo SLUG
  pmus_trade.py buy SLUG 5 42 --thesis T-003 [--live] [--marketable]
  pmus_trade.py sell SLUG 5 42 --thesis T-003 [--live] [--marketable]
  pmus_trade.py journal [--pnl]
"""
import argparse
import json
import math
import re
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

import os
from zoneinfo import ZoneInfo

sys.path.insert(
    0,
    os.environ.get("PMUS_CLIENT_DIR", str(Path.home() / "workspace" / "polymarket_us")),
)
from pmus_client import _signed_request, _public  # noqa: E402

MAX_CONTRACTS_PER_ORDER = 10
MAX_NOTIONAL_PER_ORDER_CENTS = 500
MAX_POSITION_PER_SLUG = 15
MAX_DAY_REALIZED_LOSS_CENTS = 1000
KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"  # global: all venues
KEY_ROTATED = Path.home() / ".polymarket_us" / "key_rotated"
NY = ZoneInfo("America/New_York")

BASE = Path(__file__).resolve().parent
JOURNAL = BASE / "results" / "pmus_trades.jsonl"
THESES = BASE / "theses.md"
THESIS_RE = re.compile(r"^T-\d{3}$")


def taker_fee_cents(count, price_c):
    """PMUS taker fee, ceil'd to the cent PER ORDER:
    ceil(0.0695 * C * P * (1-P)) with P in dollars."""
    p = price_c / 100
    return math.ceil(0.0695 * count * p * (1 - p) * 100)


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(2)


def journal_append(entry):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    entry["ts"] = datetime.now(timezone.utc).isoformat()
    entry["venue"] = "pmus"
    with open(JOURNAL, "a") as f:
        f.write(json.dumps(entry) + "\n")


def journal_read():
    if not JOURNAL.exists():
        return []
    return [json.loads(l) for l in JOURNAL.read_text().splitlines() if l.strip()]


def live_armed():
    """Thesis ids under LIVE-ARMED in theses.md; PAIR bullets don't arm."""
    if not THESES.exists():
        return set()
    txt = THESES.read_text()
    m = re.search(r"^#+\s*LIVE-ARMED.*?$", txt, re.MULTILINE | re.IGNORECASE)
    if not m:
        return set()
    rest = txt[m.end():]
    end = re.search(r"^(?:#+\s|\s*---\s*$)", rest, re.MULTILINE)
    section = rest[:end.start()] if end else rest
    armed = set()
    for line in section.splitlines():
        if re.match(r"\s*[-*]\s", line) and "pair" not in line.lower():
            armed.update(re.findall(r"T-\d{3}", line))
    return armed


def check_thesis(tid):
    if not tid or not THESIS_RE.match(tid):
        die(f"thesis {tid!r} must look like T-NNN")
    if tid not in live_armed():
        die(f"thesis {tid} is not LIVE-ARMED (see theses.md)")


def trading_today():
    return datetime.now(NY).date().isoformat()


def _et_date(ts_str):
    if not ts_str:
        return ""
    try:
        dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(NY).date().isoformat()
    except Exception:
        return ts_str[:10]


def _compute_journal_pnl_events(rows=None):
    """Compute realized P&L events from pmus_trades.jsonl ('order' + 'close_pnl')."""
    if rows is None:
        rows = journal_read()
    lots = {}  # slug -> {"qty": float, "avg_px_c": float, "fee_per_c": float}
    events = []
    for e in rows:
        kind = e.get("kind")
        if kind == "close_pnl":
            events.append((
                _et_date(e.get("ts", "")),
                e.get("slug", ""),
                float(e.get("pnl_cents", 0.0)),
                e.get("note", ""),
            ))
            continue
        if kind != "order":
            continue
        slug = e.get("slug")
        count = float(e.get("count") or 0)
        price_c = float(e.get("price_c") or 0)
        if not slug or count <= 0 or price_c <= 0:
            continue
        dq = count if e.get("action") == "buy" else -count
        fee_c = float(
            e.get("est_fee_cents")
            if e.get("est_fee_cents") is not None
            else taker_fee_cents(count, price_c)
        )
        fee_per_c = fee_c / count
        st = lots.setdefault(slug, {"qty": 0.0, "avg_px_c": 0.0, "fee_per_c": 0.0})
        if st["qty"] != 0.0 and (st["qty"] > 0) != (dq > 0):
            closed = min(abs(st["qty"]), abs(dq))
            gross_per_c = (
                (price_c - st["avg_px_c"])
                if st["qty"] > 0
                else (st["avg_px_c"] - price_c)
            )
            net_pnl = closed * (gross_per_c - st["fee_per_c"] - fee_per_c)
            events.append((
                _et_date(e.get("ts", "")),
                slug,
                round(net_pnl, 2),
                "auto-computed from order",
            ))
            rem_open = abs(st["qty"]) - closed
            rem_new = abs(dq) - closed
            if rem_open > 0:
                st["qty"] = rem_open if st["qty"] > 0 else -rem_open
            elif rem_new > 0:
                st["qty"] = rem_new if dq > 0 else -rem_new
                st["avg_px_c"] = price_c
                st["fee_per_c"] = fee_per_c
            else:
                st["qty"] = 0.0
                st["avg_px_c"] = 0.0
                st["fee_per_c"] = 0.0
        else:
            old_q = abs(st["qty"])
            new_q = old_q + abs(dq)
            st["avg_px_c"] = (old_q * st["avg_px_c"] + abs(dq) * price_c) / new_q
            st["fee_per_c"] = (old_q * st["fee_per_c"] + abs(dq) * fee_per_c) / new_q
            st["qty"] += dq
    return events, lots


def day_realized_pnl_cents():
    today = trading_today()
    events, _ = _compute_journal_pnl_events()
    return sum(pnl for dt, _, pnl, _ in events if dt == today)


def positions_map():
    """slug -> signed share count. Dies on unparseable (safe default)."""
    try:
        d = _signed_request("GET", "/v1/portfolio/positions")
    except Exception as e:
        die(f"cannot read positions: {e}")
    raw = d.get("positions", d)
    if isinstance(raw, dict):
        items = list(raw.values())
    elif isinstance(raw, list):
        items = raw
    else:
        die(f"positions response unparseable, refusing: {json.dumps(d)[:200]}")
    out = {}
    for p in items:
        if not isinstance(p, dict):
            continue
        slug = p.get("marketSlug") or p.get("slug")
        qty = None
        for k in ("quantity", "size", "shares"):
            if p.get(k) is not None:
                qty = p.get(k)
                break
        if slug is None or qty is None:
            continue
        try:
            out[slug] = out.get(slug, 0) + float(qty)
        except (TypeError, ValueError):
            continue
    return out


def bbo(slug):
    """(bid_c, ask_c, bid_sz, ask_sz) in cents; sizes may be None."""
    d = _public(f"/v1/markets/{slug}/bbo")
    md = d.get("marketData") if isinstance(d.get("marketData"), dict) else d

    def cents(x):
        if x is None:
            return None
        if isinstance(x, dict):
            x = x.get("value") or x.get("price")
        return None if x is None else round(float(x) * 100)

    def size_val(x):
        if x is None:
            return None
        if isinstance(x, dict):
            x = x.get("value") or x.get("size") or x.get("quantity")
        try:
            return float(x) if x is not None else None
        except (TypeError, ValueError):
            return None

    bid = md.get("bestBid") or md.get("bid") or (md.get("bids") or [{}])[0].get("price")
    ask = md.get("bestAsk") or md.get("ask") or (md.get("asks") or [{}])[0].get("price")
    bsz = md.get("bestBidSize") or md.get("bidSize") or md.get("bid_size")
    asz = md.get("bestAskSize") or md.get("askSize") or md.get("ask_size")
    return cents(bid), cents(ask), size_val(bsz), size_val(asz)


def place_order(slug, action, count, price_c):
    body = {
        "marketSlug": slug,
        "type": "ORDER_TYPE_LIMIT",
        "price": {"value": f"{price_c / 100:.2f}", "currency": "USD"},
        "quantity": count,
        "intent": ("ORDER_INTENT_BUY_LONG" if action == "buy"
                   else "ORDER_INTENT_SELL_LONG"),
        "tif": "TIME_IN_FORCE_GOOD_TILL_CANCELLED",
        "synchronousExecution": True,
        "maxBlockTime": "5",
        "manualOrderIndicator": "MANUAL_ORDER_INDICATOR_MANUAL",
    }
    return _signed_request("POST", "/v1/orders", body)


def cmd_balance():
    d = _signed_request("GET", "/v1/account/balances")
    print(json.dumps(d.get("balances", d), indent=1))


def cmd_positions():
    d = _signed_request("GET", "/v1/portfolio/positions")
    print(json.dumps(d, indent=1))


def cmd_bbo(slug):
    bid, ask, bsz, asz = bbo(slug)
    print(f"{slug}: YES bid {bid} x{bsz} / ask {ask} x{asz} (cents)")


def cmd_trade(slug, action, count, price_c, thesis, live, marketable):
    check_thesis(thesis)
    if KILL_SWITCH.exists():
        die(f"kill switch engaged ({KILL_SWITCH} exists) — no orders")
    if live and not KEY_ROTATED.exists():
        die("key rotation not confirmed: create "
            f"{KEY_ROTATED} after Vinny rotates the PMUS API key "
            "(Oct-2026 key was exposed in a tool log)")
    if count < 1 or count > MAX_CONTRACTS_PER_ORDER:
        die(f"count {count} outside 1..{MAX_CONTRACTS_PER_ORDER}")
    if not (1 <= price_c <= 99):
        die(f"price {price_c}c outside 1..99")
    pos = positions_map().get(slug, 0)
    # YES shares only: buy adds, sell reduces.
    projected = pos + count if action == "buy" else pos - count
    if abs(projected) > MAX_POSITION_PER_SLUG:
        die(f"projected {projected:+g} shares on {slug} exceeds "
            f"{MAX_POSITION_PER_SLUG} (have {pos:+g})")
    risk_price_c = price_c if action == "buy" else (100 - price_c)
    notional = count * risk_price_c
    if abs(projected) > abs(pos) and notional > MAX_NOTIONAL_PER_ORDER_CENTS:
        die(f"notional ${notional/100:.2f} exceeds "
            f"${MAX_NOTIONAL_PER_ORDER_CENTS/100:.0f}/order")
    day_pnl = day_realized_pnl_cents()
    if day_pnl < -MAX_DAY_REALIZED_LOSS_CENTS:
        die(f"daily realized loss limit hit "
            f"({day_pnl:.0f}c < -{MAX_DAY_REALIZED_LOSS_CENTS}c)")
    contra = None
    if marketable:
        bid, ask, bsz, asz = bbo(slug)
        if action == "buy":
            sz_ok = (asz is None) or (asz >= count)
            ok = ask is not None and ask <= price_c and sz_ok
            contra = ask
        else:
            sz_ok = (bsz is None) or (bsz >= count)
            ok = bid is not None and bid >= price_c and sz_ok
            contra = bid
        if not ok:
            die(f"not marketable: {action} {count}x {slug} @ {price_c}c "
                f"vs BBO {bid}x{bsz}/{ask}x{asz}")
    fee = taker_fee_cents(count, price_c)
    desc = (f"{action} {count}x {slug} YES @ {price_c}c "
            f"[thesis {thesis}] notional ${notional/100:.2f} est fee {fee}c"
            + (f" vs contra {contra}c" if contra is not None else ""))
    if not live:
        print(f"DRY RUN (PMUS PROD): {desc}")
        return
    resp = place_order(slug, action, count, price_c)
    print(f"PLACED REAL ORDER (PMUS): {desc} -> {json.dumps(resp)[:300]}")
    journal_append({"kind": "order", "slug": slug, "action": action,
                    "count": count, "price_c": price_c, "thesis": thesis,
                    "notional_cents": notional, "est_fee_cents": fee,
                    "marketable": marketable,
                    "pre_trade_contra_cents": contra,
                    "response": json.dumps(resp)[:500]})


def cmd_journal(pnl=False):
    rows = journal_read()
    if pnl:
        events, _ = _compute_journal_pnl_events(rows)
        total = sum(p for _, _, p, _ in events)
        today_tot = sum(p for dt, _, p, _ in events if dt == trading_today())
        print(f"PMUS realized total: {total:+.0f}c  (today ET: {today_tot:+.0f}c) over "
              f"{len(events)} closes")
        return
    for e in rows[-20:]:
        print(json.dumps(e)[:220])



def main():
    ap = argparse.ArgumentParser(description="Polymarket US live harness")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("balance").set_defaults(fn=lambda a: cmd_balance())
    sub.add_parser("positions").set_defaults(fn=lambda a: cmd_positions())
    p = sub.add_parser("bbo")
    p.add_argument("slug")
    p.set_defaults(fn=lambda a: cmd_bbo(a.slug))
    for name in ("buy", "sell"):
        p = sub.add_parser(name)
        p.add_argument("slug")
        p.add_argument("count", type=int)
        p.add_argument("price_c", type=int, help="limit price in cents")
        p.add_argument("--thesis", required=True)
        p.add_argument("--live", action="store_true")
        p.add_argument("--marketable", action="store_true")
        p.set_defaults(fn=lambda a, n=name: cmd_trade(
            a.slug, n, a.count, a.price_c, a.thesis, a.live, a.marketable))
    p = sub.add_parser("journal")
    p.add_argument("--pnl", action="store_true")
    p.set_defaults(fn=lambda a: cmd_journal(a.pnl))
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
