#!/usr/bin/env python3
"""btc_daily_read.py — one driver for the daily BTC ladder reads.

Covers the live BTC hypotheses that share one morning read:
  H-084  daily ladder ATM leg vs the Deribit smile (dev_smile)
  H-086  Deribit weekend IV, fixed-expiry track (16NOV26)
  H-087  next 5-day ladder listing check (consumed separately via
         market_find.py; this script only reports the daily fit)

H-085's IV-crush fade exit is scored separately (settlement read), not here.

Method (matches the Nov 7-13 reads in results/h72_btc_deribit.jsonl):
  - Deribit public API (keyless): get_index_price + get_book_summary_by_currency.
    ATM IV = mark_iv of the call nearest the index for the expiry after the
    close (Deribit daily expiries 08:00 UTC; Deribit does NOT zero-pad
    single-digit days — BTC-8NOV26, not BTC-08NOV26). mark_iv is in PERCENT.
  - Kalshi prod client via live_trade.client() (never demo). Event
    KXBTCD-<YY><MON><DD>17 closes 17:00 ET; close_time verified from the
    market object, never assumed from the naming pattern.
  - Orderbook-verified two-sided legs only: get_orderbook returns
    orderbook_fp yes_dollars/no_dollars, both YES/NO BIDS sorted ASCENDING;
    best bid = LAST element; YES ask = 1 - best NO bid. Market-object BBOs
    are stubs on most legs and are NOT used. Books wider than 10c (incl.
    1c-stub books, which print bid 1 / ask 99) are skipped, not fitted.
  - Normal fit via hypothesis_reads.fit_normal on (threshold, mid_prob)
    points, dollar-scale grid. Deribit daily move = index * IV * sqrt(1/365);
    time-scaled by sqrt(T_hours/24) where T is read -> close.
  - H-084 smile-implied P: Black d2 with the smile IV linearly interpolated
    at the strike, T in years (hours/8760), r=0: P = N(d2).

Kalshi reads are paced (0.6s between orderbook fetches) with a hard stop on
HTTP 429: any 429 aborts remaining Kalshi calls immediately.

Writes rows to results/h84_atm_smile.jsonl and results/h86_deribit_weekend_iv.jsonl
(H-086 rows only while the 16NOV26 expiry is live). Prints a JSON summary to
stdout; never re-run to view output (appending drivers double-append — read
the results files instead).
"""
import json
import math
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from hypothesis_reads import fit_normal, norm_cdf, thresh_of  # noqa: E402
from live_trade import client as prod_client  # noqa: E402

DERIBIT = "https://www.deribit.com/api/v2/public"
ET = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")
MAX_SPREAD_C = 10.0  # skip books wider than this (incl. 1c-stub books)


def deribit(query):
    url = DERIBIT + query
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())["result"]


def call_smile(chain, expiry):
    """Sorted (strike, mark_iv_pct) calls for an expiry from the chain.

    Skips rows with a null mark_iv (illiquid/newly listed strikes).
    """
    prefix = f"BTC-{expiry}-"
    pts = []
    for row in chain:
        name = row.get("instrument_name", "")
        iv = row.get("mark_iv")
        if not name.startswith(prefix) or not name.endswith("-C") or iv is None:
            continue
        pts.append((float(name.split("-")[2]), float(iv)))
    pts.sort()
    return pts


def atm_iv_for(pts, index):
    """(distance, strike, iv_pct) of the call nearest the index, or None."""
    if not pts:
        return None
    strike, iv = min(pts, key=lambda p: abs(p[0] - index))
    return (abs(strike - index), strike, iv)


def smile_iv_at(pts, strike_target):
    """Linearly interpolated IV (percent) at a strike, or None."""
    if not pts:
        return None
    if strike_target <= pts[0][0]:
        return pts[0][1]
    if strike_target >= pts[-1][0]:
        return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= strike_target <= x1:
            return y0 + (y1 - y0) * (strike_target - x0) / (x1 - x0)
    return None


def black_p_ge(index, strike, iv_pct, hours):
    """P(close >= strike) under Black lognormal, r=0, T in years."""
    sig = iv_pct / 100.0
    t_years = hours / 8760.0
    if t_years <= 0 or sig <= 0:
        return None
    d2 = (math.log(index / strike) - 0.5 * sig * sig * t_years) / (sig * math.sqrt(t_years))
    return norm_cdf(d2)


def yes_bid_ask(ob):
    """Best YES bid / YES ask in cents from an orderbook_fp payload.

    Returns (None, None) for one-sided books and for books wider than
    MAX_SPREAD_C — a 1c-stub book (bid 1 / ask 99) is a stub, not a quote.
    """
    fp = ob.get("orderbook_fp") or {}
    yes = fp.get("yes_dollars") or []
    no = fp.get("no_dollars") or []
    if not yes or not no:
        return None, None
    # Round to cents: float noise (0.29*100 = 28.999...) would otherwise
    # falsely reject an exact-10c-spread book (10.000000000000004 > 10.0).
    bid = round(float(yes[-1][0]) * 100.0, 2)
    ask = round((1.0 - float(no[-1][0])) * 100.0, 2)
    if ask <= bid or (ask - bid) > MAX_SPREAD_C:
        return None, None
    return bid, ask


def append_jsonl(path, row):
    with open(path, "a") as f:
        f.write(json.dumps(row) + "\n")


def main():
    today = datetime.now(ET).date()
    tomorrow = today + timedelta(days=1)
    # Deribit does NOT zero-pad single-digit days: BTC-8NOV26, not BTC-08NOV26.
    expiry_after_close = f"{tomorrow.day}{tomorrow.strftime('%b%y').upper()}"
    event = f"KXBTCD-{today.strftime('%y%b%d').upper()}17"

    # --- Deribit ---
    index = float(deribit("/get_index_price?index_name=btc_usd")["index_price"])
    chain = deribit("/get_book_summary_by_currency?currency=BTC&kind=option")
    pts = call_smile(chain, expiry_after_close)
    atm = atm_iv_for(pts, index)
    if atm is None:
        print(json.dumps({"error": f"no Deribit calls for expiry {expiry_after_close}",
                          "index": index}))
        return 1
    _, atm_strike, atm_iv = atm
    daily_move = index * (atm_iv / 100.0) / math.sqrt(365.0)

    # Fixed-expiry track for H-086 (16NOV26).
    fixed = atm_iv_for(call_smile(chain, "16NOV26"), index)
    fixed_iv = fixed[2] if fixed else None

    # --- Kalshi daily ladder ---
    c = prod_client()
    markets = c.list_markets(event_ticker=event).get("markets", [])
    if not markets:
        print(json.dumps({"error": f"no markets for event {event}", "index": index}))
        return 1
    close_time = markets[0].get("close_time")
    close_dt = datetime.fromisoformat(close_time.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    hours_to_close = (close_dt - now).total_seconds() / 3600.0
    if hours_to_close <= 0:
        print(json.dumps({"error": "event already closed", "event": event,
                          "close_time": close_time, "index": index}))
        return 1

    legs = []
    for m in markets:
        t = thresh_of(m["ticker"])
        if abs(t - index) <= 2500:
            legs.append((t, m["ticker"]))
    legs.sort()

    points, two_sided = [], []
    for t, ticker in legs:
        try:
            ob = c.get_orderbook(ticker, depth=10)
        except RuntimeError as e:
            if "429" in str(e):
                print(json.dumps({"error": "Kalshi 429 hard stop", "legs_done": len(two_sided)}))
                return 1
            raise
        bid, ask = yes_bid_ask(ob)
        time.sleep(0.6)
        if bid is None or ask is None:
            continue
        mid = (bid + ask) / 2.0
        two_sided.append({"ticker": ticker, "threshold": t, "bid": bid, "ask": ask, "mid": mid})
        points.append((t, mid / 100.0))
    if len(points) < 4:
        print(json.dumps({"error": "too few two-sided legs", "n": len(points),
                          "event": event, "index": index}))
        return 1

    mu_lo, mu_hi = index - 2000, index + 2000
    mu, sigma, sse = fit_normal(points, mu_lo=mu_lo, mu_hi=mu_hi, mu_step=25,
                                sig_lo=100, sig_hi=3000, sig_step=25)
    scaled = daily_move * math.sqrt(hours_to_close / 24.0)
    sigma_dev = (sigma - scaled) / scaled * 100.0

    # ATM leg (threshold nearest the index) for H-084.
    atm_leg = min(two_sided, key=lambda l: abs(l["threshold"] - index))
    k = atm_leg["threshold"]
    fit_p = 1.0 - norm_cdf((k - mu) / sigma)
    dev_fit = atm_leg["mid"] - fit_p * 100.0
    iv_at_k = smile_iv_at(pts, k)
    smile_p = black_p_ge(index, k, iv_at_k, hours_to_close) if iv_at_k else None
    dev_smile = atm_leg["mid"] - smile_p * 100.0 if smile_p is not None else None

    ts = datetime.now(timezone.utc).isoformat()
    run_label = datetime.now(PT).strftime("morning-%H%M")
    out = {
        "date": str(today), "ts": ts, "run": run_label, "event": event,
        "close_time": close_time, "hours_to_close": round(hours_to_close, 3),
        "deribit_index": index, "deribit_expiry": expiry_after_close,
        "deribit_atm_iv_pct": atm_iv, "deribit_atm_strike": atm_strike,
        "deribit_daily_move_usd": round(daily_move, 1),
        "deribit_daily_move_scaled_usd": round(scaled, 1),
        "n_two_sided": len(two_sided), "n_legs": len(markets),
        "kalshi_mu_usd": mu, "kalshi_sigma_usd": sigma, "sse": round(sse, 4),
        "sigma_dev_pct": round(sigma_dev, 1),
        "atm_leg": atm_leg["ticker"], "atm_leg_mid_c": atm_leg["mid"],
        "atm_fit_implied_c": round(fit_p * 100, 2), "dev_fit_c": round(dev_fit, 2),
        "atm_smile_iv_pct": iv_at_k,
        "atm_smile_implied_c": round(smile_p * 100, 2) if smile_p is not None else None,
        "dev_smile_c": round(dev_smile, 2) if dev_smile is not None else None,
        "fixed_16nov26_iv_pct": fixed_iv,
    }
    append_jsonl(BASE / "results" / "h84_atm_smile.jsonl",
                 dict(out, hypothesis="H-084"))
    if fixed_iv is not None:
        # H-086 window runs to Nov 16; the 16NOV26 expiry leaves the chain
        # after that, so fixed_iv is None and no row is appended from Nov 17.
        append_jsonl(BASE / "results" / "h86_deribit_weekend_iv.jsonl",
                     {"date": str(today), "ts": ts, "run": run_label,
                      "hypothesis": "H-086", "read": "live weekend, fixed expiry 16NOV26",
                      "expiry": "16NOV26", "atm_iv_pct": fixed_iv,
                      "deribit_index": index,
                      "note": f"Fixed-expiry track for 16NOV26 on {today}. "
                              "No Fri Nov 13 16NOV26 baseline was captured, so the "
                              "fixed-expiry comparison is Sat/Sun vs Mon Nov 16."})
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
