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


def book(c, ticker):
    ob = c.get_orderbook(ticker, depth=10).get("orderbook_fp", {})

    def best(side):
        lvls = ob.get(side) or []
        px = [(float(p), float(q)) for p, q in lvls if p is not None]
        if not px:
            return None
        return round(max(p for p, _ in px) * 100)

    yb = best("yes_dollars")
    nb = best("no_dollars")
    ya = 100 - nb if nb is not None else None
    return yb, ya


def append(path, rows):
    with open(path, "a") as f:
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


def fit_normal(points):
    """points: [(threshold_T, mid_prob)]. Model P(CPI >= T) = 1 - Phi((T-mu)/sig).
    Grid search, least squares. Returns (mu, sigma, sse)."""
    best = (0.0, 0.2, float("inf"))
    for mu_i in range(-20, 121):
        mu = mu_i / 100.0
        for sig_i in range(5, 61):
            sig = sig_i / 100.0
            sse = sum((p - (1.0 - norm_cdf((T - mu) / sig))) ** 2 for T, p in points)
            if sse < best[2]:
                best = (mu, sig, sse)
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
    row = {"ts": datetime.now(timezone.utc).isoformat(), "event": event,
           "round_k": rnd, "spot_proxy": spot,
           "mid_lo": round(need[rnd - 100], 4), "mid_round": round(need[rnd], 4),
           "mid_hi": round(need[rnd + 100], 4), "kink_c": round(kink_c, 2)}
    append("results/h10_btc_kink.jsonl", [row])
    print(f"H-010 [{event}]: round ${rnd}: kink {kink_c:+.2f}c "
          f"(lo {need[rnd-100]:.3f} / round {need[rnd]:.3f} / hi {need[rnd+100]:.3f})")
    return kink_c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h8", action="store_true")
    ap.add_argument("--h5", action="store_true")
    ap.add_argument("--h9", metavar="LABEL", default=None)
    ap.add_argument("--h10", action="store_true",
                    help="KXBTCD round-thousand kink -> h10_btc_kink.jsonl")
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


if __name__ == "__main__":
    main()
