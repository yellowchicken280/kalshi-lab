#!/usr/bin/env python3
"""S-017: Kalshi vs PMUS midterm control markets, daily comparison.

Reads Kalshi CONTROLH-2026-D/R (House) and CONTROLS-2026-R/D (Senate)
YES mids from the order books, plus PMUS public-gateway BBOs for the
four control slugs resolved 2026-10-20:
  paccc-usho-midterms-2026-11-03-dem / -rep   (House)
  paccc-usse-midterms-2026-11-03-rep / -dem   (Senate)
Appends one row per run to results/s17_control_compare.jsonl.
Feeds H-028 (Kalshi-vs-PMUS House-control lag) and T-001 (Senate
cross-venue check with executable quotes).

Free: Kalshi public API + PMUS keyless gateway (tiny /bbo responses,
robust to the gateway's Cloudflare flakiness that breaks big searches).
Fail-loud: any leg that cannot produce a mid is recorded as None with a
note; the comparison row is still written so gaps are visible.

Caveats (review 2026-10-20): legs are sampled SEQUENTIALLY, so the
per-leg `ts_leg` timestamps matter for any intraday-lag analysis
(H-028's design is daily-cadence, where ~1 min of skew is immaterial).
Kalshi vs PMUS settlement rules are NOT verified equivalent here —
see pair_review for resolution-equivalence notes before trading any
cross-venue gap.
"""
import json, sys, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "s17_control_compare.jsonl"
sys.path.insert(0, str(ROOT))

from h27_control_read import yes_mid  # Kalshi orderbook YES mid (fail-loud)
from pmus_pairs import pmus_bbo       # PMUS /bbo (bid/ask in CENTS), with retry+throttle

KALSHI_LEGS = {
    "house_d": "CONTROLH-2026-D",
    "house_r": "CONTROLH-2026-R",
    "senate_r": "CONTROLS-2026-R",
    "senate_d": "CONTROLS-2026-D",
}
PMUS_SLUGS = {
    "house_d": "paccc-usho-midterms-2026-11-03-dem",
    "house_r": "paccc-usho-midterms-2026-11-03-rep",
    "senate_r": "paccc-usse-midterms-2026-11-03-rep",
    "senate_d": "paccc-usse-midterms-2026-11-03-dem",
}


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def pmus_mid(slug, attempts=4):
    """Return (mid_cents|None, bid, ask, note). Rejects stub/wide books."""
    note = "no attempts made"
    bid = ask = None
    for i in range(attempts):
        try:
            bid, ask = pmus_bbo(slug)
        except Exception as e:
            note = f"fetch error attempt {i+1}: {type(e).__name__}"
            time.sleep(3 * (i + 1))
            continue
        if bid is None or ask is None:
            return None, None, None, "one side of book empty (illiquid or halted)"
        if bid > ask:
            return None, None, None, f"crossed book: bid {bid} > ask {ask}"
        if bid <= 0 or ask >= 100:
            # Stub walls (0/1, 0/100, 99/100) are not executable quotes.
            return None, None, None, f"stub book: bid {bid} / ask {ask}"
        if round(ask - bid, 2) > 10:
            return None, None, None, f"wide spread {round(ask-bid,2)}c: bid {bid} / ask {ask}"
        return round((bid + ask) / 2, 2), bid, ask, f"bid {bid} / ask {ask}"
    return None, None, None, note


def kalshi_mid(ticker):
    """Wrap yes_mid so one bad leg can never abort the row.

    Returns (mid|None, bid_c|None, ask_c|None, note). bid/ask are parsed
    out of yes_mid's structured note format ("bid 0.90 / no-bid 0.10").
    A zero-YES-bid leg is VOIDED (not imputed): on 10-90c control markets
    it is a transient book state, and imputing a ~5c mid would fabricate
    a cross-venue divergence.
    """
    import re
    try:
        mid, note, zero_bid = yes_mid(ticker)
    except Exception as e:  # noqa: BLE001 - fail-loud by design
        return None, None, None, f"unexpected error: {type(e).__name__}: {e}"
    note = note or ""
    if zero_bid:
        return None, None, None, note + " [zero-YES-bid: voided, not imputed]"
    if mid is None:
        # yes_mid rejected this book: no executable quotes, no mid.
        return None, None, None, note
    bid_c = ask_c = None
    m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
    if m:
        bid_c = round(float(m.group(1)) * 100, 2)
        ask_c = round((1 - float(m.group(2))) * 100, 2)
    # Self-consistency: a valid mid must come with parseable, matching
    # bid/ask (guards against note-format drift silently breaking the parse).
    if bid_c is None or ask_c is None:
        return None, None, None, f"bid/ask parse failed on note: {note!r}"
    if abs(round((bid_c + ask_c) / 2, 2) - mid) > 0.51:
        return None, None, None, f"parse/mid mismatch (mid {mid} vs bid {bid_c}/ask {ask_c})"
    return mid, bid_c, ask_c, note


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": utcnow(), "kalshi": {}, "pmus": {}}
    # Interleave per key so each cross-venue pair is sampled back-to-back
    # (minimizes cross-venue timestamp skew on PMUS retries).
    for key in KALSHI_LEGS:
        km, kb, ka, knote = kalshi_mid(KALSHI_LEGS[key])
        row["kalshi"][key] = {
            "ticker": KALSHI_LEGS[key], "mid_c": km, "bid_c": kb, "ask_c": ka,
            "note": knote, "ts_leg": utcnow(),
        }
        time.sleep(0.4)
        pm, pb, pa, pnote = pmus_mid(PMUS_SLUGS[key])
        row["pmus"][key] = {
            "slug": PMUS_SLUGS[key], "mid_c": pm, "bid_c": pb, "ask_c": pa,
            "note": pnote, "ts_leg": utcnow(),
        }
        time.sleep(0.4)
    # cross-venue devs (Kalshi mid - PMUS mid), both D and R legs
    for key in KALSHI_LEGS:
        km = row["kalshi"][key]["mid_c"]
        pm = row["pmus"][key]["mid_c"]
        row.setdefault("dev_kalshi_minus_pmus_c", {})[key] = (
            round(km - pm, 2) if (km is not None and pm is not None) else None
        )
    with open(OUT, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row["dev_kalshi_minus_pmus_c"], indent=1))
    print("appended", OUT)


if __name__ == "__main__":
    main()
