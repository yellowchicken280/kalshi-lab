#!/usr/bin/env python3
"""paper_trade.py — demo-account paper trading harness.

DEMO ONLY. Hard-refuses anything but the demo environment. Every order needs
a thesis id (see theses.md), respects hard-coded limits, and is appended to
an append-only journal for P&L tracking.

Limits (hard-coded, change only with Vinny's explicit approval):
  MAX_CONTRACTS_PER_ORDER = 10
  MAX_POSITION_PER_TICKER = 25 contracts
  MAX_DAY_REALIZED_LOSS_CENTS = 1000   ($10 of the $100 demo bankroll)
  Kill switch: if ~/.kalshi/kill_switch exists, no orders are placed.

Fees: Kalshi taker fee = ceil_cents(0.07 * C * P * (1-P)) per order
(verified 2026-10-01 from Kalshi's fee schedule; max ~1.75c/contract at 50c,
~0.33c at 5c/95c). Maker orders are free on most series. Journal records gross;
P&L nets fees.

Usage:
  paper_trade.py balance
  paper_trade.py positions
  paper_trade.py quote TICKER
  paper_trade.py buy TICKER yes 5 42 --thesis T-001 [--live]
  paper_trade.py sell TICKER no 5 58 --thesis T-001 [--live]
  paper_trade.py close TICKER --thesis T-001 [--live]
  paper_trade.py cancel ORDER_ID [--live]
  paper_trade.py journal [--pnl]

Without --live everything is a dry run (prints what WOULD happen).
"""
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kalshi_client import KalshiClient

# ---------------- hard limits ----------------
ENV = "demo"  # NEVER change to prod in this harness
MAX_CONTRACTS_PER_ORDER = 10
MAX_NOTIONAL_PER_ORDER_CENTS = 500
MAX_POSITION_PER_TICKER = 25
MAX_DAY_REALIZED_LOSS_CENTS = 1000
KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"


def taker_fee_cents(count, price_c):
    """Kalshi taker fee, ceil'd to the cent PER ORDER (not per contract):
    ceil(0.07 * C * P * (1-P)) with P in dollars. Max ~1.75c/contract at 50c;
    tiny orders on penny contracts round up to a full cent (worst value)."""
    p = price_c / 100
    return math.ceil(0.07 * count * p * (1 - p) * 100)

BASE = Path(__file__).resolve().parent
JOURNAL = BASE / "results" / "paper_trades.jsonl"
THESES = BASE / "theses.md"
THESIS_RE = re.compile(r"^T-\d{3}$")


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(2)


def client():
    c = KalshiClient(env=ENV)
    # belt-and-suspenders: ensure we are really on demo
    if "demo" not in c.base:
        die(f"client base is not demo: {c.base}")
    # NOTE: the kill switch is checked in place(), NOT here — cancel,
    # positions, balance and journal must stay usable during an emergency.
    return c


def journal_append(entry):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    entry["ts"] = datetime.now(timezone.utc).isoformat()
    with open(JOURNAL, "a") as f:
        f.write(json.dumps(entry) + "\n")


def journal_read():
    if not JOURNAL.exists():
        return []
    return [json.loads(l) for l in JOURNAL.read_text().splitlines() if l.strip()]


def check_thesis(tid):
    if not tid or not THESIS_RE.match(tid):
        die("a --thesis T-NNN id is required for every order")
    if THESES.exists() and tid not in THESES.read_text():
        die(f"{tid} not found in theses.md — write the thesis first")


NY = ZoneInfo("America/New_York")


def trading_today():
    # Trading day in US Eastern: UTC midnight is 7-8pm ET, mid-session.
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


def balance_cents(c):
    b = c.get_balance()
    if b.get("balance") is not None:
        return int(b["balance"])
    return int(round(float(b.get("balance_dollars", 0)) * 100))


def _compute_journal_pnl_events(rows=None):
    """Compute realized P&L events strictly from paper_trades.jsonl."""
    if rows is None:
        rows = journal_read()
    canceled_ids = {
        e.get("order_id") for e in rows
        if e.get("kind") == "cancel" and e.get("order_id")
    }
    explicit_oids = {
        e.get("order_id") for e in rows
        if e.get("kind") == "close_pnl" and e.get("order_id")
    }
    lots = {}
    events = []
    for e in rows:
        kind = e.get("kind")
        if kind == "close_pnl":
            events.append((
                _et_date(e.get("ts", "")),
                e.get("ticker", ""),
                float(e.get("pnl_cents", 0.0)),
                e.get("note", ""),
            ))
            continue
        if kind != "order":
            continue
        oid = e.get("order_id")
        if (oid and oid in canceled_ids) or e.get("status") == "canceled":
            continue
        ticker = e.get("ticker")
        count = float(e.get("count") or 0)
        price_c = float(e.get("price_c") or 0)
        if not ticker or count <= 0 or price_c <= 0:
            continue
        is_yes = (e.get("side") == "yes")
        is_buy = (e.get("action") == "buy")
        dq = count if (is_buy == is_yes) else -count
        yes_px = price_c if is_yes else (100.0 - price_c)
        fee_c = float(
            e.get("est_fee_cents")
            if e.get("est_fee_cents") is not None
            else taker_fee_cents(count, price_c)
        )
        fee_per_c = fee_c / count
        st = lots.setdefault(
            ticker, {"qty": 0.0, "avg_yes_c": 0.0, "fee_per_c": 0.0}
        )
        if st["qty"] != 0.0 and (st["qty"] > 0) != (dq > 0):
            closed = min(abs(st["qty"]), abs(dq))
            gross_per_c = (
                (yes_px - st["avg_yes_c"])
                if st["qty"] > 0
                else (st["avg_yes_c"] - yes_px)
            )
            net_pnl = closed * (gross_per_c - st["fee_per_c"] - fee_per_c)
            if not (oid and oid in explicit_oids):
                events.append((
                    _et_date(e.get("ts", "")),
                    ticker,
                    round(net_pnl, 2),
                    f"auto-computed from order {oid or ''}".strip(),
                ))
            rem_open = abs(st["qty"]) - closed
            rem_new = abs(dq) - closed
            if rem_open > 0:
                st["qty"] = rem_open if st["qty"] > 0 else -rem_open
            elif rem_new > 0:
                st["qty"] = rem_new if dq > 0 else -rem_new
                st["avg_yes_c"] = yes_px
                st["fee_per_c"] = fee_per_c
            else:
                st["qty"] = 0.0
                st["avg_yes_c"] = 0.0
                st["fee_per_c"] = 0.0
        else:
            old_q = abs(st["qty"])
            new_q = old_q + abs(dq)
            st["avg_yes_c"] = (old_q * st["avg_yes_c"] + abs(dq) * yes_px) / new_q
            st["fee_per_c"] = (old_q * st["fee_per_c"] + abs(dq) * fee_per_c) / new_q
            st["qty"] += dq
    return events, lots


def day_realized_pnl_cents(c=None):
    """Realized P&L today (ET) in cents from paper_trades.jsonl."""
    today = trading_today()
    events, _ = _compute_journal_pnl_events()
    return sum(pnl for dt, _, pnl, _ in events if dt == today)


def _pos_size(p):
    """Demo API reports size under 'position_fp' (str), not 'position'."""
    for k in ("position_fp", "position"):
        v = p.get(k)
        if v is not None:
            try:
                return float(v)
            except (TypeError, ValueError):
                continue
    return 0.0


def position_for(c, ticker):
    try:
        d = c.get_positions(ticker=ticker)
    except Exception:
        d = c.get_positions()
    for p in d.get("positions", d.get("market_positions", [])):
        if p.get("ticker") == ticker:
            return p
    return None


def cmd_balance(c):
    b = c.get_balance()
    print(f"demo balance: ${b.get('balance_dollars')}  "
          f"portfolio value: {b.get('portfolio_value')}")


def cmd_positions(c):
    d = c.get_positions()
    poss = d.get("positions", d.get("market_positions", []))
    if not poss:
        print("no open positions")
        return
    for p in poss:
        n = _pos_size(p)
        avg = p.get("average_price_cents") or p.get("avg_price")
        if avg is None and n:
            try:
                cost = float(p.get("total_traded_dollars")
                             or p.get("total_cost_dollars") or 0)
                avg = round(cost / n * 100, 1)
            except (TypeError, ValueError, ZeroDivisionError):
                avg = None
        print(f"{p.get('ticker')}: {n:g} contracts, avg px {avg}c")


def top_of_book(c, ticker):
    """Executable top-of-book from the live orderbook (cents).

    The /markets summary's yes_bid/yes_ask fields are frequently empty even
    when the book is deep, so never use them for executability. orderbook_fp
    holds yes_dollars (resting YES bids) and no_dollars (resting NO bids);
    YES ask is implied as 100 - best NO bid.
    Returns (yes_bid, yes_ask) in cents, either possibly None.
    """
    ob = c.get_orderbook(ticker, depth=5).get("orderbook_fp") or {}
    def best(side):
        lvls = ob.get(side) or []
        px = [float(p) for p, q in lvls if p is not None and float(q or 0) > 0]
        return round(max(px) * 100) if px else None
    yb, nb = best("yes_dollars"), best("no_dollars")
    ya = 100 - nb if nb is not None else None
    return yb, ya


def cmd_quote(c, ticker):
    yb, ya = top_of_book(c, ticker)
    m = c.get_market(ticker)["market"]
    print(f"{ticker}: YES bid {yb} / ask {ya}  "
          f"(spread {ya - yb if yb is not None and ya is not None else '?'}c)")


def place(c, ticker, side, action, count, price_c, thesis, live):
    """side: yes|no ; action: buy|sell ; price_c: limit price in cents."""
    check_thesis(thesis)
    if KILL_SWITCH.exists():
        die(f"kill switch engaged ({KILL_SWITCH} exists) — no orders")
    if count < 1 or count > MAX_CONTRACTS_PER_ORDER:
        die(f"count {count} outside 1..{MAX_CONTRACTS_PER_ORDER}")
    if not (1 <= price_c <= 99):
        die(f"price {price_c}c outside 1..99")
    day_pnl = day_realized_pnl_cents(c)
    if day_pnl < -MAX_DAY_REALIZED_LOSS_CENTS:
        die(f"daily realized loss limit hit "
            f"({day_pnl:.0f}c < -{MAX_DAY_REALIZED_LOSS_CENTS}c)")
    pos = position_for(c, ticker)
    cur_pos = _pos_size(pos) if pos else 0.0
    is_yes = (side == "yes")
    # Signed exposure delta; the limit applies to projected exposure so
    # closes and de-risking are never blocked.
    delta = count if (action == "buy") == is_yes else -count
    projected = cur_pos + delta
    if abs(projected) > MAX_POSITION_PER_TICKER:
        die(f"projected {projected:+g} contracts on {ticker} exceeds "
            f"{MAX_POSITION_PER_TICKER} (have {cur_pos:+g})")
    risk_price_c = price_c if action == "buy" else (100 - price_c)
    notional = count * risk_price_c
    if abs(projected) > abs(cur_pos) and notional > MAX_NOTIONAL_PER_ORDER_CENTS:
        die(f"notional ${notional/100:.2f} exceeds "
            f"${MAX_NOTIONAL_PER_ORDER_CENTS/100:.0f}/order")
    m = c.get_market(ticker)["market"]
    if m.get("status") != "active":
        die(f"market {ticker} status={m.get('status')}")
    kw = {"yes_price": price_c} if side == "yes" else {"no_price": price_c}
    fee = taker_fee_cents(count, price_c)
    desc = (f"{action} {count}x {ticker} {side.upper()} @ {price_c}c "
            f"[thesis {thesis}] notional ${notional/100:.2f} est fee {fee}c")
    if not live:
        print(f"DRY RUN: {desc}")
        return
    _, pre_lots = _compute_journal_pnl_events()
    pre_lot = dict(pre_lots.get(ticker) or {"qty": 0.0, "avg_yes_c": 0.0, "fee_per_c": 0.0})
    o = c.create_order(ticker, side, action, count, type="limit", **kw)
    oo = o.get("order", o)
    oid = oo.get("order_id")
    print(f"PLACED: {desc} -> order {oid} "
          f"status {oo.get('status')}")
    journal_append({"kind": "order", "ticker": ticker, "side": side,
                    "action": action, "count": count, "price_c": price_c,
                    "thesis": thesis, "order_id": oid,
                    "status": oo.get("status"),
                    "notional_cents": notional, "est_fee_cents": fee})
    if pre_lot["qty"] != 0.0 and (pre_lot["qty"] > 0) != (delta > 0):
        closed = min(abs(pre_lot["qty"]), abs(delta))
        yes_px = float(price_c) if is_yes else (100.0 - float(price_c))
        gross_per_c = (
            (yes_px - pre_lot["avg_yes_c"])
            if pre_lot["qty"] > 0
            else (pre_lot["avg_yes_c"] - yes_px)
        )
        net_pnl = round(closed * (gross_per_c - pre_lot["fee_per_c"] - (fee / count)), 2)
        journal_append({
            "kind": "close_pnl",
            "ticker": ticker,
            "order_id": oid,
            "thesis": thesis,
            "closed_contracts": closed,
            "pnl_cents": net_pnl,
            "note": f"closed {closed:g}x vs avg YES {pre_lot['avg_yes_c']:.1f}c",
        })


def cmd_close(c, ticker, thesis, live):
    pos = position_for(c, ticker)
    n = int(abs(_pos_size(pos))) if pos else 0
    if n == 0:
        die(f"no position on {ticker}")
    m = c.get_market(ticker)["market"]
    # exit at the executable price: sell into the bid, buy at the ask
    # (never the /markets summary fields — they're often empty on live books)
    yb, ya = top_of_book(c, ticker)
    if _pos_size(pos) > 0:  # long YES -> sell into bid
        if yb is None:
            die(f"no YES bid on {ticker} — cannot exit cleanly")
        action, px = "sell", int(yb)
    else:  # short YES -> buy at ask
        if ya is None:
            die(f"no YES ask on {ticker} — cannot exit cleanly")
        action, px = "buy", int(ya)
    place(c, ticker, "yes", action, min(n, MAX_CONTRACTS_PER_ORDER),
          px, thesis, live)


def cmd_cancel(c, order_id, live):
    if not live:
        print(f"DRY RUN: cancel {order_id}")
        return
    print(c.cancel_order(order_id))
    journal_append({"kind": "cancel", "order_id": order_id})


def cmd_journal(pnl=False):
    rows = journal_read()
    if not rows:
        print("journal empty")
        return
    for e in rows:
        if e["kind"] == "order":
            print(f"{e['ts'][:16]} {e['action']:4} {e['count']:2}x "
                  f"{e['ticker']} {e['side']} @ {e['price_c']}c "
                  f"[{e['thesis']}] {e.get('order_id','')}")
        elif e["kind"] == "close_pnl":
            print(f"{e['ts'][:16]} CLOSE {e['ticker']}: "
                  f"{e['pnl_cents']:+.0f}c net [{e['thesis']}] {e.get('note','')}")
    if pnl:
        events, _ = _compute_journal_pnl_events(rows)
        tot = sum(p for _, _, p, _ in events)
        today_tot = sum(p for dt, _, p, _ in events if dt == trading_today())
        print(f"total realized: {tot:+.0f}c  (today ET: {today_tot:+.0f}c)")



def main():
    if len(sys.argv) < 2:
        die("usage: balance|positions|quote|buy|sell|close|cancel|journal")
    cmd, args = sys.argv[1], sys.argv[2:]
    live = "--live" in args
    args = [a for a in args if a != "--live"]
    thesis = None
    if "--thesis" in args:
        i = args.index("--thesis")
        thesis = args[i + 1]
        args = args[:i] + args[i + 2:]

    c = client()
    if cmd == "balance":
        cmd_balance(c)
    elif cmd == "positions":
        cmd_positions(c)
    elif cmd == "quote":
        cmd_quote(c, args[0])
    elif cmd in ("buy", "sell"):
        ticker, side, count, price = args[0], args[1], int(args[2]), int(args[3])
        if side not in ("yes", "no"):
            die("side must be yes|no")
        place(c, ticker, side, cmd, count, price, thesis, live)
    elif cmd == "close":
        cmd_close(c, args[0], thesis, live)
    elif cmd == "cancel":
        cmd_cancel(c, args[0], live)
    elif cmd == "journal":
        cmd_journal("--pnl" in args)
    else:
        die(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
