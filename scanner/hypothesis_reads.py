"""Daily order-book reads for the hypotheses ledger (H-005, H-008, H-009).

Uses live_trade.client() (PROD) — never the demo default.
Read-only: no orders placed.

Usage:
  python hypothesis_reads.py --h8        # KXCPI-26OCT spreads -> cpi_ladder_spreads.jsonl
  python hypothesis_reads.py --h5        # KXCPI-26SEP book -> h5_cpi_book.jsonl + fit -> h5_cpi_residuals.jsonl
  python hypothesis_reads.py --h9 LABEL  # KXFEDDECISION-26OCT book -> h9_fed_reads.jsonl (LABEL=t0|+15m|+1h|+4h|nextday)
"""
import argparse
import json
import math
import sys
from datetime import datetime, timezone

sys.path.insert(0, ".")
from live_trade import client  # noqa: E402  (prod-only client)

OCT26 = [f"KXCPI-26OCT-T{t}" for t in
         ["-0.1", "0.0", "0.1", "0.2", "0.3", "0.4", "0.5",
          "0.6", "0.7", "0.8", "0.9", "1.0"]]
SEP26 = [f"KXCPI-26SEP-T{t}" for t in
         ["-0.4", "-0.3", "-0.2", "-0.1", "0.0", "0.1", "0.2", "0.3",
          "0.4", "0.5", "0.6", "0.7", "0.8", "0.9"]]
FED26 = {"H26": "KXFEDDECISION-26OCT-H26", "H25": "KXFEDDECISION-26OCT-H25",
         "H0": "KXFEDDECISION-26OCT-H0", "C25": "KXFEDDECISION-26OCT-C25",
         "C26": "KXFEDDECISION-26OCT-C26"}


YOY26 = [f"KXCPIYOY-26SEP-T{t/10:.1f}" for t in range(30, 51)]  # 3.0..5.0

WS26 = [f"KXMLB-26-{t}" for t in ["TB", "SD", "NYY", "MIL", "LAD", "CWS", "CLE", "ATL"]]
# Elimination dates verified 2026-10-12 (ESPN/NBC bracket): Rays swept NYY
# Oct 7; Dodgers took ATL Oct 7; Brewers took SD Oct 7; Guardians took CWS
# in ALDS Game 5 Oct 10; Brewers swept Dodgers in NLCS Game 4 Oct 15;
# Rays clinched the AL pennant over Cleveland in ALCS Game 6 Oct 19 (7-3).
# Brewers beat Rays 4-1 in WS Game 5 Oct 28, winning the World Series 4-1.
WS26_ELIM = {"NYY": "2026-10-07", "ATL": "2026-10-07", "SD": "2026-10-07",
             "CWS": "2026-10-10", "LAD": "2026-10-15", "CLE": "2026-10-19",
             "TB": "2026-10-28"}


def h17_nba(c):
    """NBA champion futures adding-up read for H-017. Daily ~9am PT Oct 20-26.

    Enumerates KXNBA-27 legs via the public markets endpoint and records YES
    bid/ask on every leg. Rows -> results/h17_nba_sum.jsonl.
    """
    import urllib.request
    # event_ticker= (not series_ticker=) so a large KXNBA series can never
    # truncate the KXNBA-27 leg set off the end of a paginated series query.
    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
           "?event_ticker=KXNBA-27&limit=200&status=open")
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        mk = json.load(resp).get("markets", [])
    tickers = [m["ticker"] for m in mk if m["event_ticker"] == "KXNBA-27"]
    if len(tickers) != 30:
        print(f"H-017: WARNING expected 30 KXNBA-27 legs, got {len(tickers)}")
    if not tickers:
        print("H-017: no legs found for event KXNBA-27")
        return None
    rows = read_event(c, tickers)
    out = [{"ts": ts, "event": "KXNBA-27", "ticker": t,
            "bid_c": b, "ask_c": a,
            "mid_c": None if b is None or a is None else round((b + a) / 2, 2)}
           for ts, t, b, a in rows]
    append("results/h17_nba_sum.jsonl", out)
    mids = [r["mid_c"] for r in out if r["mid_c"] is not None]
    not_two_sided = sum(1 for r in out if r["mid_c"] is None)
    # Sum covers two-sided legs only; one-sided legs are excluded and
    # counted explicitly so a thin book cannot read as a low sum.
    print(f"H-017: {len(mids)}/{len(out)} legs two-sided"
          f" ({not_two_sided} not two-sided, excluded), sum of mids = {sum(mids):.1f}c")
    return out


def h14_dead(c):
    """WS winner dead-leg reads for H-014. Daily ~9am PT Oct 12-24.

    Records YES bid on every KXMLB-26 leg; eliminated legs flagged with
    their elimination date. Rows -> results/h14_ws_dead.jsonl.
    """
    rows = read_event(c, WS26)
    out = [{"ts": ts, "event": "KXMLB-26", "ticker": t,
            "team": t.split("-")[-1],
            "bid_c": b, "ask_c": a,
            "eliminated_on": WS26_ELIM.get(t.split("-")[-1])}
           for ts, t, b, a in rows]
    append("results/h14_ws_dead.jsonl", out)
    for r in out:
        tag = f" (eliminated {r['eliminated_on']})" if r["eliminated_on"] else ""
        print(f"H-014 {r['team']}: bid={r['bid_c']}c ask={r['ask_c']}c{tag}")
    return out


def book(c, ticker):
    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})

    def best(side):
        lvls = ob.get(side) or []
        px = [(float(p), float(q)) for p, q in lvls if p is not None and float(q or 0) > 0]
        if not px:
            return None
        return round(max(p for p, _ in px) * 100)

    yb = best("yes_dollars")
    nb = best("no_dollars")
    ya = 100 - nb if nb is not None else None
    return yb, ya


def book_depth(c, ticker):
    """(best YES bid cents|None, contracts at best YES bid, best YES ask
    cents|None, fetched_ok).

    Used by H-029 (FOMC size-withdrawal): top-of-book YES-bid size is the
    depth metric. A COMPLETE withdrawal of YES bids (fetch succeeded, YES
    side empty) records size 0 — that is the signal, not missing data —
    while a failed fetch records (None, None, None, False). Qty is summed
    across levels at the best price (defensive; books rarely stack the
    same price twice).
    """
    try:
        ob = (c.get_orderbook(ticker, depth=10).get("orderbook_fp") or {})
    except Exception:
        return None, None, None, False

    def best_bid(side):
        lvls = [(float(p), float(q)) for p, q in (ob.get(side) or [])
                if p is not None and float(q or 0) > 0]
        if not lvls:
            return None, None
        bp = max(p for p, _ in lvls)
        q = sum(q for p, q in lvls if p == bp)
        return round(bp * 100), int(round(q))

    yb, ybq = best_bid("yes_dollars")
    nb, _ = best_bid("no_dollars")
    ya = 100 - nb if nb is not None else None
    if yb is None and ybq is None:
        # Fetch succeeded but the YES-bid side is empty: complete
        # withdrawal — size 0 is the H-029 signal, not missing data.
        ybq = 0
    return yb, ybq, ya, True


def append(path, rows):
    from pathlib import Path
    p = Path(path)
    if not p.is_absolute():
        p = Path(__file__).resolve().parent / p
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def read_event(c, tickers):
    ts = datetime.now(timezone.utc).isoformat()
    rows = []
    for t in tickers:
        try:
            yb, ya = book(c, t)
        except Exception as e:  # noqa: BLE001
            yb, ya = None, None
            print(f"  !! {t}: {e}", file=sys.stderr)
        rows.append((ts, t, yb, ya))
    return rows


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def fit_normal(points, mu_lo=-0.2, mu_hi=1.2, mu_step=0.01,
               sig_lo=0.05, sig_hi=0.6, sig_step=0.01):
    """points: [(threshold_T, mid_prob)]. Model P(X >= T) = 1 - Phi((T-mu)/sig).
    Grid search, least squares. Returns (mu, sigma, sse).
    mu/sigma ranges MUST bracket the threshold scale (CPI ~0-1, YoY ~3-5,
    BTC ~$80k) or the fit pegs at the grid edge."""
    best = (mu_lo, sig_lo, float("inf"))
    mu = mu_lo
    while mu <= mu_hi + 1e-12:
        sig = sig_lo
        while sig <= sig_hi + 1e-12:
            sse = sum((p - (1.0 - norm_cdf((T - mu) / sig))) ** 2 for T, p in points)
            if sse < best[2]:
                best = (mu, sig, sse)
            sig += sig_step
        mu += mu_step
    return best


def thresh_of(ticker):
    return float(ticker.rsplit("-T", 1)[1])


def h10_kink(c):
    """Round-thousand kink for today's KXBTCD ladder (H-010).

    Enumerates today's event legs via the public markets endpoint, finds the
    round thousand nearest spot, and returns the kink:
        mid(T_round) - (mid(T_round-100) + mid(T_round+100)) / 2   (in cents)
    Positive = round-thousand threshold leg trades rich vs neighbors.
    """
    import urllib.request
    from zoneinfo import ZoneInfo
    et = datetime.now(ZoneInfo("America/New_York"))
    event = f"KXBTCD-26{et.strftime('%b%d').upper()}12"
    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
           f"?series_ticker=KXBTCD&limit=200&status=open")
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
    mk = json.load(urllib.request.urlopen(req, timeout=20)).get("markets", [])
    legs = {}
    for m in mk:
        if m["event_ticker"] != event or "-T" not in m["ticker"]:
            continue
        legs[thresh_of(m["ticker"])] = m["ticker"]
    if not legs:
        print(f"H-010: no legs found for event {event}")
        return None
    # spot proxy: threshold with mid nearest 50c
    mids = {}
    for T, t in sorted(legs.items()):
        yb, ya = book(c, t)
        if yb is not None and ya is not None:
            mids[T] = (yb + ya) / 200
    if not mids:
        print(f"H-010: no two-sided legs on {event}")
        return None
    spot = min(mids, key=lambda T: abs(mids[T] - 0.50))
    rnd = round(spot / 1000) * 1000

    def leg_for(target):
        # legs are struck at X99.99 (e.g. 80999.99 for the ~$81k leg); match
        # the threshold within 50c of the round target to dodge float keys
        cands = [k for k in legs if abs(k - target) < 50]
        return legs[cands[0]] if cands else None

    need = {rnd - 100: None, rnd: None, rnd + 100: None}
    for T in need:
        t = leg_for(T)
        if t is None:
            print(f"H-010: missing leg near T={T} on {event}")
            return None
        yb, ya = book(c, t)
        need[T] = (yb + ya) / 200 if (yb is not None and ya is not None) else None
    if any(v is None for v in need.values()):
        print(f"H-010: thin book on {event} near ${rnd}")
        return None
    kink_c = (need[rnd] - (need[rnd - 100] + need[rnd + 100]) / 2) * 100
    # Curvature-corrected kink: residual of the round leg vs a normal CDF fit
    # to ALL two-sided legs (the raw neighbor-kink is mechanically negative
    # on a normal CDF above spot, so the verdict metric is kink_fit_c).
    pts = [(T, m) for T, m in mids.items()]
    kink_fit_c = None
    if len(pts) >= 4:
        mu, sig, _ = fit_normal(pts, mu_lo=spot - 10000, mu_hi=spot + 10000,
                                mu_step=100, sig_lo=100, sig_hi=8000,
                                sig_step=100)
        fitted = 1.0 - norm_cdf((rnd - mu) / sig)
        kink_fit_c = round((need[rnd] - fitted) * 100, 2)
    row = {"ts": datetime.now(timezone.utc).isoformat(), "event": event,
           "round_k": rnd, "spot_proxy": spot,
           "mid_lo": round(need[rnd - 100], 4), "mid_round": round(need[rnd], 4),
           "mid_hi": round(need[rnd + 100], 4), "kink_c": round(kink_c, 2),
           "kink_fit_c": kink_fit_c}
    append("results/h10_btc_kink.jsonl", [row])
    print(f"H-010 [{event}]: round ${rnd}: raw kink {kink_c:+.2f}c, "
          f"fit-residual kink {kink_fit_c:+.2f}c" if kink_fit_c is not None
          else f"H-010 [{event}]: round ${rnd}: raw kink {kink_c:+.2f}c")
    return kink_c


def h11_pick_event():
    """Tomorrow's KXBTCD daily-close event (~24h to close), or (None, None).

    Event tickers are KXBTCD-26{MonDD}{HH} with HH = close hour ET
    (13/17 in practice; the series has no noon close). Picks the open
    event closing 16-30h out, nearest to 24h. Returns (event_ticker,
    hours_to_close). Self-skips (None, None) when tomorrow's ladder is
    not listed yet — the normal case before ~evening ET.
    """
    import re
    import urllib.request
    from datetime import timedelta
    from zoneinfo import ZoneInfo
    et = datetime.now(ZoneInfo("America/New_York"))
    url = ("https://api.elections.kalshi.com/trade-api/v2/events"
           "?series_ticker=KXBTCD&status=open&limit=50")
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
    events = json.load(urllib.request.urlopen(req, timeout=20)).get("events", [])
    best, best_h = None, None
    for e in events:
        t = e.get("event_ticker", "")
        m = re.match(r"KXBTCD-\d{2}([A-Z]{3})(\d{2})(\d{2})$", t)
        if not m:
            continue
        mon, day, hh = m.group(1), int(m.group(2)), int(m.group(3))
        try:
            close = datetime.strptime(f"{mon}{day:02d}", "%b%d").replace(
                year=et.year, hour=hh, minute=0,
                tzinfo=ZoneInfo("America/New_York"))
        except ValueError:
            continue
        if close <= et:
            continue
        h = (close - et).total_seconds() / 3600
        if 16 <= h <= 30 and (best_h is None or abs(h - 24) < abs(best_h - 24)):
            best, best_h = t, h
    return best, best_h


def h11_vol(c):
    """ATM implied daily vol vs trailing realized vol (H-011).

    Reads TOMORROW's KXBTCD ladder (~24h to close) each afternoon: fit a
    normal CDF to two-sided legs within +-1500 of the spot proxy ->
    implied sigma over the event's remaining life, scaled to a 24h daily
    vol via sqrt(24/hours_to_close) (vol points = pct). Trailing 7-day
    std of daily log returns from the Coinbase public spot API (keyless)
    -> realized vol. Rows -> results/h11_btc_vol.jsonl. Self-skips when
    tomorrow's event is not listed yet.
    """
    import urllib.request
    from zoneinfo import ZoneInfo
    event, hours_out = h11_pick_event()
    if not event:
        print("H-011: no KXBTCD event 16-30h out (tomorrow's ladder not "
              "listed yet) — self-skip")
        return None
    url = ("https://api.elections.kalshi.com/trade-api/v2/markets"
           f"?series_ticker=KXBTCD&limit=200&status=open")
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
    mk = json.load(urllib.request.urlopen(req, timeout=20)).get("markets", [])
    legs = {}
    for m in mk:
        if m["event_ticker"] != event or "-T" not in m["ticker"]:
            continue
        legs[thresh_of(m["ticker"])] = m["ticker"]
    if not legs:
        print(f"H-011: no legs found for event {event}")
        return None
    mids = {}
    for T, t in sorted(legs.items()):
        yb, ya = book(c, t)
        if yb is not None and ya is not None:
            mids[T] = (yb + ya) / 200
    if not mids:
        print(f"H-011: no two-sided legs on {event}")
        return None
    spot = min(mids, key=lambda T: abs(mids[T] - 0.50))
    atm = [(T, m) for T, m in mids.items() if abs(T - spot) <= 1500]
    if len(atm) < 4:
        print(f"H-011: only {len(atm)} ATM legs on {event} — too thin")
        return None
    mu, sig, _ = fit_normal(atm, mu_lo=spot - 10000, mu_hi=spot + 10000,
                            mu_step=100, sig_lo=100, sig_hi=8000, sig_step=100)
    # sigma is over the event's remaining life; scale to a 24h daily vol
    impl_pts = sig / spot * 100.0 * math.sqrt(24.0 / hours_out)
    # realized: trailing 7 daily log returns, Coinbase public candles
    url = ("https://api.exchange.coinbase.com/products/BTC-USD/candles"
           "?granularity=86400")
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab"})
    candles = json.load(urllib.request.urlopen(req, timeout=20))
    closes = sorted(candles, key=lambda x: x[0])[-8:]
    closes = [c[4] for c in closes]
    rets = [math.log(closes[i + 1] / closes[i]) for i in range(len(closes) - 1)]
    if len(rets) < 7:
        print(f"H-011: only {len(rets)} daily returns from Coinbase")
        return None
    rets = rets[-7:]
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)
    real_pts = math.sqrt(var) * 100.0
    row = {"ts": datetime.now(timezone.utc).isoformat(), "event": event,
           "hours_to_close": round(hours_out, 2),
           "spot_proxy": spot, "n_atm": len(atm),
           "implied_vol_pts": round(impl_pts, 3),
           "realized_vol_pts": round(real_pts, 3),
           "diff_pts": round(impl_pts - real_pts, 3)}
    append("results/h11_btc_vol.jsonl", [row])
    print(f"H-011 [{event}]: spot~${spot}, implied {impl_pts:.2f} vs "
          f"realized {real_pts:.2f} -> diff {impl_pts - real_pts:+.2f} vol pts")
    return row


def h12_yoy(c):
    """YoY CPI ladder read for H-012 (Sep CPI print Oct 14).

    Reads all 21 KXCPIYOY-26SEP legs, fits a normal CDF to two-sided mids ->
    implied_yoy_mu, plus the Cleveland Fed nowcast m/m for context. Rows ->
    results/h12_yoy_reads.jsonl.
    """
    from nowcast_watch import fetch_nowcast  # noqa: E402
    rows = read_event(c, YOY26)
    out = [{"ticker": t, "mid": ((a + b) / 200 if (a is not None and b is not None) else None)}
           for _, t, b, a in rows]
    pts = [(thresh_of(t), r["mid"]) for t, r in zip([t for _, t, _, _ in rows], out)
           if r["mid"] is not None]
    two = len(pts)
    mu = sig = None
    if two >= 4:
        mu, sig, _ = fit_normal(pts, mu_lo=2.5, mu_hi=5.5)
    try:
        nc = fetch_nowcast("2026-10")
        nc_mom = nc.get("cpi_mom")
    except Exception as e:  # noqa: BLE001
        nc_mom = None
        print(f"  !! nowcast fetch failed: {e}", file=sys.stderr)
    row = {"ts": rows[0][0], "event": "KXCPIYOY-26SEP",
           "n_two_sided": two,
           "implied_yoy_mu": (round(mu, 3) if mu is not None else None),
           "sigma": (round(sig, 3) if sig is not None else None),
           "nowcast_mom": nc_mom}
    append("results/h12_yoy_reads.jsonl", [row])
    print(f"H-012: {two}/21 two-sided, implied y/y {mu}, nowcast m/m {nc_mom}")
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h8", action="store_true")
    ap.add_argument("--h5", action="store_true")
    ap.add_argument("--h9", metavar="LABEL", default=None)
    ap.add_argument("--h10", action="store_true",
                    help="KXBTCD round-thousand kink -> h10_btc_kink.jsonl")
    ap.add_argument("--h11", action="store_true",
                    help="KXBTCD ATM implied vol vs Coinbase realized -> h11_btc_vol.jsonl")
    ap.add_argument("--h12", action="store_true",
                    help="KXCPIYOY-26SEP ladder -> h12_yoy_reads.jsonl")
    ap.add_argument("--h14", action="store_true",
                    help="KXMLB-26 WS winner legs -> h14_ws_dead.jsonl")
    ap.add_argument("--h17", action="store_true",
                    help="KXNBA-27 champion futures -> h17_nba_sum.jsonl")
    ap.add_argument("--h18", action="store_true",
                    help="KXFEDDECISION-26OCT decision-leg spreads -> h18_fed_spreads.jsonl")
    args = ap.parse_args()
    c = client()

    if args.h8:
        rows = read_event(c, OCT26)
        out = [{"ts": ts, "event": "KXCPI-26OCT", "ticker": t,
                "bid": (b / 100 if b is not None else None),
                "ask": (a / 100 if a is not None else None),
                "spread_c": (a - b if (a is not None and b is not None) else None)}
               for ts, t, b, a in rows]
        append("results/cpi_ladder_spreads.jsonl", out)
        sp = sorted(r["spread_c"] for r in out if r["spread_c"] is not None)
        two = len(sp)
        med = sp[len(sp) // 2] if sp else None
        print(f"H-008: {two}/12 two-sided, median spread {med}c")

    if args.h5:
        rows = read_event(c, SEP26)
        out = [{"ts": ts, "ticker": t,
                "bid": (b / 100 if b is not None else None),
                "ask": (a / 100 if a is not None else None),
                "mid": ((a + b) / 200 if (a is not None and b is not None) else None)}
               for ts, t, b, a in rows]
        append("results/h5_cpi_book.jsonl", out)
        pts = [(thresh_of(t), r["mid"]) for (_, t, _, _), r in zip(rows, out)
               if r["mid"] is not None]
        two = len(pts)
        if two >= 4:
            mu, sig, _ = fit_normal(pts)
            # refit on interior (fitted IQR) legs
            q25, q75 = mu - 0.6745 * sig, mu + 0.6745 * sig
            inner = [(T, p) for T, p in pts if q25 <= T <= q75]
            if len(inner) >= 4:
                mu, sig, _ = fit_normal(inner)
                q25, q75 = mu - 0.6745 * sig, mu + 0.6745 * sig
            resid = []
            for T, p in pts:
                fitted = 1.0 - norm_cdf((T - mu) / sig)
                tail = "high" if T > q75 else ("low" if T < q25 else "interior")
                resid.append({"T": T, "obs": round(p, 4),
                              "fitted": round(fitted, 4),
                              "resid_c": round((p - fitted) * 100, 2),
                              "tail": tail})
            append("results/h5_cpi_residuals.jsonl",
                   [{"ts": out[0]["ts"], "mu": round(mu, 3), "sigma": round(sig, 3),
                     "n_fit": two, "residuals": resid}])
            hi = [r["resid_c"] for r in resid if r["tail"] == "high"]
            lo = [r["resid_c"] for r in resid if r["tail"] == "low"]
            print(f"H-005: {two}/14 two-sided, mu={mu:.3f} sigma={sig:.3f}")
            print(f"  high-tail residuals (c): {hi}  low-tail: {lo}")
        else:
            print(f"H-005: only {two}/14 two-sided — too thin to fit")

    if args.h9:
        rows = read_event(c, list(FED26.values()))
        inv = {v: k for k, v in FED26.items()}
        out = [{"ts": ts, "label": args.h9, "leg": inv[t], "ticker": t,
                "bid": (b / 100 if b is not None else None),
                "ask": (a / 100 if a is not None else None),
                "mid": ((a + b) / 200 if (a is not None and b is not None) else None)}
               for ts, t, b, a in rows]
        append("results/h9_fed_reads.jsonl", out)
        for r in out:
            print(f"H-009 [{args.h9}] {r['leg']}: bid={r['bid']} ask={r['ask']} mid={r['mid']}")

    if args.h10:
        h10_kink(c)

    if args.h11:
        h11_vol(c)

    if args.h12:
        h12_yoy(c)

    if args.h14:
        h14_dead(c)

    if args.h17:
        h17_nba(c)

    if args.h18:
        # H-018: Fed-blackout spread read on the Oct FOMC decision legs.
        # Records bid/ask/spread on all 5 legs (H26/C25/C26 tails are
        # ask-only 1c walls -> spread_c None); the metric uses only the
        # two-sided legs (H25, H0).
        # H-029 (added 2026-10-20): also records top-of-book YES-bid size
        # (bid_size contracts) on every leg — the size-withdrawal metric.
        # Single orderbook fetch per leg via book_depth (price + size from
        # the same snapshot).
        inv = {v: k for k, v in FED26.items()}
        out = []
        for t in FED26.values():
            ts = datetime.now(timezone.utc).isoformat()
            b, q, a, ok = book_depth(c, t)
            if not ok:
                print(f"  !! {t}: orderbook fetch failed", file=sys.stderr)
                # Complete YES-bid withdrawal (fetch ok, YES side empty):
                # q is already 0 from book_depth — the H-029 signal.
            out.append({"ts": ts, "leg": inv[t], "ticker": t,
                        "bid": (b / 100 if b is not None else None),
                        "ask": (a / 100 if a is not None else None),
                        "mid": ((a + b) / 200 if (a is not None and b is not None) else None),
                        "spread_c": (round((a - b), 2) if (a is not None and b is not None) else None),
                        "bid_size": (q if ok else None)})
        append("results/h18_fed_spreads.jsonl", out)
        for r in out:
            print(f"H-018 {r['leg']}: bid={r['bid']} ask={r['ask']} spread={r['spread_c']}c size={r['bid_size']}")


if __name__ == "__main__":
    main()
