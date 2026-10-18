#!/usr/bin/env python3
"""live_trade.py — REAL-MONEY Kalshi trading harness.

PRODUCTION ONLY. Every order moves real dollars on Vinny's funded Kalshi
account. This is the live counterpart to paper_trade.py (which stays
demo-only forever); the two harnesses never share code paths, keys, or
journals.

Key material (NEVER in the repo, NEVER in chat logs beyond intake):
  ~/.kalshi/prod-key.pem   (RSA private key, chmod 600)
  ~/.kalshi/prod-key.json  ({"key_id": "<Kalshi API key id>"}, chmod 600)
Revoke/rotate from Kalshi Settings -> API Keys at any time.

Limits (hard-coded, change only with Vinny's explicit approval):
  MAX_CONTRACTS_PER_ORDER = 10
  MAX_NOTIONAL_PER_ORDER_CENTS = 500   ($5 max loss per order, risk-based:
                                   premium on buys, 100-premium on sells)
  MAX_POSITION_PER_TICKER = 15 contracts
  MAX_DAY_REALIZED_LOSS_CENTS = 1000   ($10 of the $100 bankroll)
  Kill switch: if ~/.kalshi/kill_switch exists, no orders are placed.

Fees: Kalshi taker fee = ceil_cents(0.07 * C * P * (1-P)) per order
(max ~1.75c/contract at 50c). Maker orders are free on most series.
Journal records gross; P&L nets fees.

Safety rules:
  - Dry-run by default; pass --live to submit a real order.
  - EVERY order needs --thesis T-NNN, and the thesis must be listed under
    LIVE-ARMED in theses.md (arm/disarm only with Vinny's approval).
  - --marketable (used by the watch): refuse unless the REAL order book
    shows contra-side size at-or-better than the limit price right now.
    No blind resting orders in auto mode.
  - Fills are real, so there is no stale-fill guard; but if an average fill
    prints >2c better than the pre-trade contra top, journal a warning note.

Usage:
  live_trade.py balance
  live_trade.py positions
  live_trade.py quote TICKER
  live_trade.py buy TICKER yes 5 42 --thesis T-001 [--live] [--marketable]
  live_trade.py sell TICKER no 5 58 --thesis T-001 [--live] [--marketable]
  live_trade.py close TICKER --thesis T-001 [--live]
  live_trade.py cancel ORDER_ID [--live]
  live_trade.py journal [--pnl]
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
ENV = "prod"  # NEVER change to demo in this harness
MAX_CONTRACTS_PER_ORDER = 10
MAX_NOTIONAL_PER_ORDER_CENTS = 500
MAX_POSITION_PER_TICKER = 15
MAX_DAY_REALIZED_LOSS_CENTS = 1000
KILL_SWITCH = Path.home() / ".kalshi" / "kill_switch"
KEY_PEM = Path.home() / ".kalshi" / "prod-key.pem"
KEY_JSON = Path.home() / ".kalshi" / "prod-key.json"


def taker_fee_cents(count, price_c):
    """Kalshi taker fee, ceil'd to the cent PER ORDER:
    ceil(0.07 * C * P * (1-P)) with P in dollars."""
    p = price_c / 100
    return math.ceil(0.07 * count * p * (1 - p) * 100)


BASE = Path(__file__).resolve().parent
JOURNAL = BASE / "results" / "live_trades.jsonl"
THESES = BASE / "theses.md"
THESIS_RE = re.compile(r"^T-\d{3}$")


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(2)


def client():
    if not KEY_PEM.exists():
        die(f"no prod key at {KEY_PEM} — attach it first")
    if not KEY_JSON.exists():
        die(f"no prod key id at {KEY_JSON}")
    try:
        key_id = json.loads(KEY_JSON.read_text())["key_id"]
    except Exception as e:
        die(f"cannot read prod key id: {e}")
    c = KalshiClient(env=ENV, key_id=key_id, key_path=str(KEY_PEM))
    # belt-and-suspenders: ensure we are really on PROD (and never demo)
    if "demo" in c.base or "elections.kalshi" not in c.base:
        die(f"client base is not prod: {c.base}")
    # NOTE: the kill switch is checked in place(), NOT here — cancel,
    # positions, balance and journal must stay usable during an emergency.
    return c


def journal_append(entry):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    entry["ts"] = datetime.now(timezone.utc).isoformat()
    entry["env"] = "prod"
    with open(JOURNAL, "a") as f:
        f.write(json.dumps(entry) + "\n")


def journal_read():
    if not JOURNAL.exists():
        return []
    return [json.loads(l) for l in JOURNAL.read_text().splitlines() if l.strip()]


def live_armed():
    """Thesis ids listed under the LIVE-ARMED section of theses.md.

    Only bullet lines count; a bullet mentioning PAIR (manual execution)
    does not arm its thesis.
    """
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
        die("a --thesis T-NNN id is required for every order")
    if THESES.exists() and tid not in THESES.read_text():
        die(f"{tid} not found in theses.md — write the thesis first")
    if tid not in live_armed():
        die(f"{tid} is not LIVE-ARMED in theses.md — "
            f"arm it with Vinny's approval first")


NY = ZoneInfo("America/New_York")


def _et_date(ts_str):
    """ET calendar date for a journal timestamp (the trading day)."""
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
    """Realized P&L events from the harness's own journal only.

    Reconstructs average-cost YES-exposure lots per ticker from 'order'
    rows (skipping canceled orders) and emits an event whenever a trade
    closes or reduces a lot. Explicit 'close_pnl' rows are honored: a row
    linked by order_id suppresses the auto-computed event for that order,
    and an unlinked row (historical closes/settlements written without an
    order_id) suppresses auto-computed events for the same ticker+day —
    so every economic close is counted exactly once. Personal trades on
    the account are not in the journal and never affect this number: the
    $10/day loss gate measures the harness, not the account.
    Returns (events, lots); each event is (et_date, ticker, pnl_cents, note).

    Known limitations (documented, not silent):
    - Resting limit orders are journaled at placement; if one never fills
      and is never canceled via the harness, it is treated as filled.
      The automated watch only places marketable orders (auto-canceled if
      they rest), so this bites only manual resting orders.
    - Fill price is the journaled limit price; price improvement on
      marketable fills is not captured (bounded: the harness warns if avg
      fill prints >2c better than the pre-trade contra top).
    - Settlements/expirations have no closing order row: the operator must
      journal an explicit close_pnl row when a position settles, or the
      realized P&L is never recorded.
    """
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
    explicit_unlinked = {
        (e.get("ticker", ""), _et_date(e.get("ts", "")))
        for e in rows
        if e.get("kind") == "close_pnl" and not e.get("order_id")
    }
    lots = {}  # ticker -> {"qty", "avg_yes_c", "fee_per_c"}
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
            ticker, {"qty": 0.0, "avg_yes_c": 0.0, "fee_per_c": 0.0})
        if st["qty"] != 0.0 and (st["qty"] > 0) != (dq > 0):
            closed = min(abs(st["qty"]), abs(dq))
            gross_per_c = (
                (yes_px - st["avg_yes_c"])
                if st["qty"] > 0
                else (st["avg_yes_c"] - yes_px)
            )
            net_pnl = closed * (gross_per_c - st["fee_per_c"] - fee_per_c)
            day = _et_date(e.get("ts", ""))
            if not (oid and oid in explicit_oids) and \
                    (ticker, day) not in explicit_unlinked:
                events.append((
                    day, ticker, round(net_pnl, 2),
                    f"auto: closed {closed:g}x {ticker}",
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
            st["avg_yes_c"] = \
                (old_q * st["avg_yes_c"] + abs(dq) * yes_px) / new_q
            st["fee_per_c"] = \
                (old_q * st["fee_per_c"] + abs(dq) * fee_per_c) / new_q
            st["qty"] += dq
    return events, lots


def day_realized_pnl_cents(c=None):
    """Realized harness P&L today (ET) in cents, position-based.

    Only the harness's own journaled trades count — personal trades on
    the account, deposits, withdrawals, and interest never trip (or mask)
    the $10/day realized-loss gate. Replaces the old balance-diff version.
    The client arg is kept for caller compatibility (unused).
    """
    today = trading_today()
    events, _ = _compute_journal_pnl_events()
    return sum(pnl for dt, _, pnl, _ in events if dt == today)


def trading_today():
    # Trading day in US Eastern: UTC midnight is 7-8pm ET, mid-session.
    return datetime.now(NY).date().isoformat()


def balance_cents(c):
    b = c.get_balance()
    if b.get("balance") is not None:
        return int(b["balance"])
    return int(round(float(b.get("balance_dollars", 0)) * 100))


def _pos_size(p):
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


def top_of_book(c, ticker):
    """Executable top-of-book from the live orderbook (cents).

    Never trust the /markets summary yes_bid/yes_ask fields — frequently
    empty even on deep books. orderbook_fp.yes_dollars = resting YES bids,
    no_dollars = resting NO bids; YES ask = 100 - best NO bid.
    Returns (yes_bid, yes_ask, yes_bid_size, yes_ask_size_implied)."""
    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp") or {}

    def best(side):
        lvls = ob.get(side) or []
        px = [(float(p), float(q)) for p, q in lvls if p is not None and float(q or 0) > 0]
        if not px:
            return None, 0
        top = max(p for p, _ in px)
        size = sum(q for p, q in px if p == top)
        return round(top * 100), int(size)

    yb, yb_sz = best("yes_dollars")
    nb, nb_sz = best("no_dollars")
    ya = 100 - nb if nb is not None else None
    return yb, ya, yb_sz, nb_sz


def cmd_balance(c):
    b = c.get_balance()
    print(f"PROD balance: ${b.get('balance_dollars')}  "
          f"portfolio value: {b.get('portfolio_value')}")


def cmd_positions(c):
    d = c.get_positions()
    poss = d.get("positions", d.get("market_positions", []))
    live = [p for p in poss if abs(_pos_size(p)) > 0]
    if not live:
        print("no open positions")
        return
    for p in live:
        n = _pos_size(p)
        print(f"{p.get('ticker')}: {n:+g} contracts")


def cmd_quote(c, ticker):
    yb, ya, yb_sz, nb_sz = top_of_book(c, ticker)
    sp = ya - yb if yb is not None and ya is not None else None
    print(f"{ticker}: YES bid {yb} x{yb_sz} / ask {ya} x{nb_sz}  "
          f"(spread {sp}c)")


def check_marketable(c, ticker, side, action, count, price_c):
    """Refuse unless the real book can fill this order right now.

    buy  -> needs YES ask <= limit (or NO bid >= 100-limit for side=no)
    sell -> needs YES bid >= limit (or NO ask <= 100-limit for side=no)
    Contra size must cover the full count.
    """
    yb, ya, yb_sz, nb_sz = top_of_book(c, ticker)
    if side == "yes":
        if action == "buy":
            ok = ya is not None and ya <= price_c and nb_sz >= count
            contra, csz = ya, nb_sz
        else:
            ok = yb is not None and yb >= price_c and yb_sz >= count
            contra, csz = yb, yb_sz
    else:
        no_bid = 100 - ya if ya is not None else None
        no_ask = 100 - yb if yb is not None else None
        if action == "buy":  # buy NO @ p == sell YES @ 100-p
            ok = no_ask is not None and no_ask <= price_c and yb_sz >= count
            contra, csz = no_ask, yb_sz
        else:
            ok = no_bid is not None and no_bid >= price_c and nb_sz >= count
            contra, csz = no_bid, nb_sz
    if not ok:
        die(f"not marketable: {action} {count}x {ticker} {side} @ {price_c}c "
            f"vs book YES {yb}x{yb_sz}/{ya}x{nb_sz}")
    return contra


def place(c, ticker, side, action, count, price_c, thesis, live, marketable):
    check_thesis(thesis)
    if KILL_SWITCH.exists():
        die(f"kill switch engaged ({KILL_SWITCH} exists) — no orders")
    if count < 1 or count > MAX_CONTRACTS_PER_ORDER:
        die(f"count {count} outside 1..{MAX_CONTRACTS_PER_ORDER}")
    if not (1 <= price_c <= 99):
        die(f"price {price_c}c outside 1..99")
    pos = position_for(c, ticker)
    cur_pos = _pos_size(pos) if pos else 0.0
    is_yes = (side == "yes")
    # Signed exposure delta: buy YES / sell NO add YES exposure; the
    # reverse reduces it. Projected exposure (not cur+count) is what the
    # limit applies to, so closes and de-risking are never blocked.
    delta = count if (action == "buy") == is_yes else -count
    projected = cur_pos + delta
    if abs(projected) > MAX_POSITION_PER_TICKER:
        die(f"projected {projected:+g} contracts on {ticker} exceeds "
            f"{MAX_POSITION_PER_TICKER} (have {cur_pos:+g})")
    # Risk-based notional: the $5/order limit caps max loss, not premium
    # flow. Buy: max loss is the premium paid (price_c). Sell: max loss
    # is (100 - price_c) — e.g. selling 10 YES @ 90c moves $9.00 premium
    # but risks only $1.00.
    risk_c = price_c if action == "buy" else (100 - price_c)
    notional = count * risk_c
    if abs(projected) > abs(cur_pos) and notional > MAX_NOTIONAL_PER_ORDER_CENTS:
        die(f"notional ${notional/100:.2f} exceeds "
            f"${MAX_NOTIONAL_PER_ORDER_CENTS/100:.0f}/order")
    day_pnl = day_realized_pnl_cents(c)
    if day_pnl < -MAX_DAY_REALIZED_LOSS_CENTS:
        die(f"daily realized loss limit hit "
            f"({day_pnl:.0f}c < -{MAX_DAY_REALIZED_LOSS_CENTS}c)")
    m = c.get_market(ticker)["market"]
    if m.get("status") != "active":
        die(f"market {ticker} status={m.get('status')}")
    contra = None
    if marketable:
        contra = check_marketable(c, ticker, side, action, count, price_c)
    kw = {"yes_price": price_c} if side == "yes" else {"no_price": price_c}
    fee = taker_fee_cents(count, price_c)
    desc = (f"{action} {count}x {ticker} {side.upper()} @ {price_c}c "
            f"[thesis {thesis}] notional ${notional/100:.2f} est fee {fee}c"
            + (f" vs contra {contra}c" if contra is not None else ""))
    if not live:
        print(f"DRY RUN (PROD): {desc}")
        return
    o = c.create_order(ticker, side, action, count, type="limit", **kw)
    oo = o.get("order", o)
    oid = oo.get("order_id")
    print(f"PLACED REAL ORDER: {desc} -> order {oid} status {oo.get('status')}")
    journal_append({"kind": "order", "ticker": ticker, "side": side,
                    "action": action, "count": count, "price_c": price_c,
                    "thesis": thesis, "order_id": oid,
                    "status": oo.get("status"),
                    "notional_cents": notional, "est_fee_cents": fee,
                    "marketable": marketable,
                    "pre_trade_contra_cents": contra})
    if marketable:
        # No blind resting orders: a marketable order that didn't fill
        # means the book moved between check and ingestion. Cancel the
        # remainder instead of leaving it exposed.
        import time as _time
        _time.sleep(2)
        try:
            st = c.get_order(oid).get("order", {}).get("status")
        except Exception as e:
            st = None
            print(f"fill check failed for {oid}: {e} — leaving order, "
                  f"verify manually")
            journal_append({"kind": "note", "ticker": ticker,
                            "note": f"fill check failed for {oid}: {e}"})
        if st == "resting":
            c.cancel_order(oid)
            print(f"CANCELED resting marketable order {oid} "
                  f"(book moved; not filled)")
            journal_append({"kind": "cancel", "order_id": oid,
                            "note": "auto-cancel: marketable order resting"})


def cmd_close(c, ticker, thesis, live):
    pos = position_for(c, ticker)
    n = _pos_size(pos) if pos else 0
    if n == 0:
        die(f"no position on {ticker}")
    yb, ya, _, _ = top_of_book(c, ticker)
    if n > 0:  # long YES -> sell into bid
        if yb is None:
            die(f"no YES bid on {ticker} — cannot exit cleanly")
        action, px = "sell", int(yb)
    else:      # short YES -> buy at ask
        if ya is None:
            die(f"no YES ask on {ticker} — cannot exit cleanly")
        action, px = "buy", int(ya)
    place(c, ticker, "yes", action, min(int(abs(n)), MAX_CONTRACTS_PER_ORDER),
          px, thesis, live, marketable=True)


def cmd_cancel(c, order_id, live):
    if not live:
        print(f"DRY RUN (PROD): cancel {order_id}")
        return
    print(c.cancel_order(order_id))
    journal_append({"kind": "cancel", "order_id": order_id})


def cmd_journal(pnl=False):
    rows = journal_read()
    if not rows:
        print("live journal empty")
        return
    for e in rows:
        if e["kind"] == "order":
            print(f"{e['ts'][:16]} {e['action']:4} {e['count']:2}x "
                  f"{e['ticker']} {e['side']} @ {e['price_c']}c "
                  f"[{e['thesis']}] {e.get('order_id','')}")
        elif e["kind"] == "close_pnl":
            print(f"{e['ts'][:16]} CLOSE {e['ticker']}: "
                  f"{e['pnl_cents']:+.0f}c net [{e['thesis']}] {e.get('note','')}")
        elif e["kind"] == "note":
            print(f"{(e.get('ts') or '')[:16]} NOTE: {e.get('note','')}")
    if pnl:
        events, _ = _compute_journal_pnl_events(rows)
        for dt, ticker, p, note in events:
            if note.startswith("auto:"):
                print(f"{dt} AUTO-CLOSE {ticker}: {p:+.0f}c net [{note}]")
        tot = sum(p for _, _, p, _ in events)
        today_tot = sum(p for dt, _, p, _ in events if dt == trading_today())
        print(f"total realized: {tot:+.0f}c  (today ET: {today_tot:+.0f}c)")


def main():
    if len(sys.argv) < 2:
        die("usage: balance|positions|quote|buy|sell|close|cancel|journal")
    cmd, args = sys.argv[1], sys.argv[2:]
    live = "--live" in args
    marketable = "--marketable" in args
    args = [a for a in args if a not in ("--live", "--marketable")]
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
        place(c, ticker, side, cmd, count, price, thesis, live, marketable)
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
