#!/usr/bin/env python3
"""H-004: daily weather-ladder warm-bias read.

Each morning: NWS forecast high (api.weather.gov, keyless) vs the
probability-weighted mean of Kalshi's KXHIGH* daily high-temp ladder,
for NYC / CHI / LAX. Tracks the ladder's warm bias across ~14 days.

Method (same as S-002's 2026-10-07/08 validation): bucket legs
KXHIGH{XX}-{date}-B{c} cover 2-degree ranges centered at c
(e.g. B74.5 = 74-75F); tail legs -T{lo} / -T{hi} with the direction
parsed from the leg TITLE ("< 72" / "> 79") and centers lo-1 / hi+1.
Leg mid = (YES bid + (1 - NO bid)) / 2 from the order book (per the
2026-10-19 orderbook_fp parse lesson: yes/no arrays are BIDS ascending,
best bid = LAST element; YES ask = 1 - best NO bid).

COMPLETENESS GATE (Argon BLOCKERs 2026-10-20): the mean is only computed
when >= 4 legs are TRULY two-sided ("ok" status — zero-bid tails do NOT
count), at most 1 leg is completely empty, and 0.85 <= total_prob <= 1.35.
A leg with a live one-sided quote, a fetch error, a bad spread, or an
unparseable title ABORTS the city read — dropping it and renormalizing
would fabricate the mean. On a thin morning book the row is written with
an error flag and null bias.

NWS coordinates are the Kalshi SETTLEMENT stations (NWS Daily Climate
Report sites), not city centers: NYC = Central Park (KNYC
40.7829,-73.9654), CHI = Midway (KMDW 41.7841,-87.7551), LAX = LAX
airport (KLAX 33.9416,-118.4085). The downtown-Chicago grid box runs
3-8F cooler on lake-breeze days and would manufacture a fake warm bias.
(Station mapping assumed from market-rules convention 2026-10-20;
re-verify against rules_primary when not rate-limited.)

"Today" is defined per city in its own timezone (ET/CT/PT), matching
both the Kalshi event date and the NWS forecast period.

Appends one row per city per run to results/h4_weather_bias.jsonl.
Free (Kalshi + NWS). Fail-loud: unlisted event, NWS failure, or a
failed completeness gate writes an error row with null fields, never a
fabricated bias.
"""
import json, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "h4_weather_bias.jsonl"

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
NWS = "https://api.weather.gov"

CITIES = {
    # lat/lon = NWS Daily Climate Report settlement station per market rules
    "NYC": {"series": "KXHIGHNY", "lat": 40.7829, "lon": -73.9654,
            "tz": "America/New_York"},
    "CHI": {"series": "KXHIGHCHI", "lat": 41.7841, "lon": -87.7551,
            "tz": "America/Chicago"},
    "LAX": {"series": "KXHIGHLAX", "lat": 33.9416, "lon": -118.4085,
            "tz": "America/Los_Angeles"},
}

MIN_TWO_SIDED = 4
TOTAL_LO, TOTAL_HI = 0.85, 1.35


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def leg_mid(ticker):
    """Return (mid_cents|None, status, note).

    status: "ok" (two-sided, spread <= 10c) | "zero-bid" (no YES bid,
    tight NO bid >= 0.90 -> priced zero, contributes 0.0 mass; interior
    zero-bid aborts) | "one-sided-live" (a live one-sided quote or a
    spread > 10c — the leg carries price information that cannot be
    fairly mid-priced, so the city read must ABORT rather than drop it) |
    "empty" (no quotes either side) | "fetch-error".
    """
    try:
        ob = get_json(f"{KALSHI}/markets/{ticker}/orderbook", timeout=30)
    except Exception as e:
        return None, "fetch-error", f"fetch error: {type(e).__name__}"
    fp = ob.get("orderbook_fp") or {}
    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or []) if float(c) > 0]
    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or []) if float(c) > 0]
    if not yes and not no:
        return None, "empty", "empty book both sides"
    if not yes:
        best_no_bid = max(p for p, _ in no)
        if best_no_bid < 0.90:
            return None, "one-sided-live", (
                f"no YES levels but live no-bid {best_no_bid:.2f} "
                "(YES ask > 10c carries price info)")
        mid = round(((0.0 + (1 - best_no_bid)) / 2) * 100, 2)
        return mid, "zero-bid", f"zero YES bid / no-bid {best_no_bid:.2f}"
    if not no:
        return None, "one-sided-live", "live YES bid, no NO levels"
    best_bid = max(p for p, _ in yes)
    best_no_bid = max(p for p, _ in no)
    spread = round((1 - best_no_bid) - best_bid, 4)  # round FIRST: IEEE-754
    # makes exact-10c spreads read 0.10000000000000003 and locked books
    # -2.78e-17, which would falsely trip the guard below.
    # Tight guard: a 1c stub YES bid against a 50c-wide book is not a
    # quotable two-sided market (mid would be a fabricated 25.5c).
    if not (0 <= spread <= 0.10):
        return None, "one-sided-live", (
            f"wide spread {spread*100:.1f}c (bid {best_bid:.2f} / "
            f"no-bid {best_no_bid:.2f}) carries price info")
    return round(((best_bid + (1 - best_no_bid)) / 2) * 100, 2), "ok", "ok"


def parse_leg(ticker, title):
    """Return (center_f|None, is_tail). Tail direction from the title."""
    m = re.search(r"-B([\d.]+)$", ticker)
    if m:
        return float(m.group(1)), False
    m = re.search(r"-T(\d+)$", ticker)
    if m:
        t = int(m.group(1))
        if title and "<" in title:
            return float(t - 1), True
        if title and ">" in title:
            return float(t + 1), True
        return None, True  # unresolvable tail: excluded
    return None, False


def nws_high(lat, lon, date_iso):
    """Daytime forecast high (F) for date_iso from api.weather.gov."""
    pt = get_json(f"{NWS}/points/{lat},{lon}", timeout=30)
    fc = get_json(pt["properties"]["forecast"], timeout=30)
    for p in fc["properties"]["periods"]:
        if p.get("startTime", "")[:10] == date_iso and p.get("isDaytime"):
            return int(p["temperature"])
    raise RuntimeError(f"no daytime period for {date_iso} in NWS forecast")


def read_city(name, cfg):
    local = datetime.now(timezone.utc).astimezone(ZoneInfo(cfg["tz"]))
    date_iso = local.date().isoformat()
    date_tag = f"{local.strftime('%y')}{local.strftime('%b').upper()}{local.day:02d}"
    event = f"{cfg['series']}-{date_tag}"
    row = {"ts": datetime.now(timezone.utc).isoformat(), "city": name,
           "event": event}
    try:
        mk = get_json(f"{KALSHI}/markets?event_ticker={event}&limit=200&status=open",
                      timeout=30).get("markets", [])
    except Exception as e:
        row.update({"error": f"market list fetch: {type(e).__name__}"})
        return row
    legs = [(m["ticker"], m.get("title", ""))
            for m in mk if m.get("event_ticker") == event]
    if not legs:
        row.update({"error": "event not listed"})
        return row
    probs, n_two, n_zero, n_empty = [], 0, 0, 0
    # First pass: classify every leg (a fetch/parse problem aborts
    # immediately — it is a data error, not a thin book).
    classified = []
    for ticker, title in legs:
        mid, status, note = leg_mid(ticker)
        center, is_tail = parse_leg(ticker, title)
        if status in ("fetch-error", "one-sided-live") or center is None:
            row.update({"error": (
                f"aborted: leg {ticker} status={status} "
                f"center={center} note={note}")})
            return row
        classified.append((ticker, center, is_tail, mid, status))
    # A zero-bid BUCKET is only a priced zero when it sits on the wing —
    # outside the contiguous quotable range (tails count: an "ok" tail next
    # to a zero-bid bucket makes that bucket an interior hole, not a wing).
    # A zero-bid bucket strictly between two quotable legs -> abort.
    ok_centers = [c for _, c, _, _, s in classified if s == "ok"]
    lo_ok = min(ok_centers) if ok_centers else None
    hi_ok = max(ok_centers) if ok_centers else None
    for ticker, center, is_tail, mid, status in classified:
        if status == "zero-bid" and not is_tail:
            if lo_ok is None or not (center < lo_ok or center > hi_ok):
                row.update({"error": (
                    f"aborted: bucket {ticker} is zero-bid inside the "
                    f"quotable range [{lo_ok}, {hi_ok}]")})
                return row
            # Wing zero-bid: priced zero, contributes 0.0 mass (a resting
            # 5-10c ask stub on a dead wing would otherwise pull the mean
            # toward the ladder midpoint).
            n_zero += 1
            probs.append((0.0, center))
            continue
        if status == "empty":
            # An empty INTERIOR bucket aborts: its 15-30% mass cannot be
            # renormalized away. An empty tail is survivable (bounded mass)
            # only if the TOTAL gate still holds.
            if not is_tail:
                row.update({"error": (
                    f"aborted: interior leg {ticker} has an empty book")})
                return row
            n_empty += 1
            continue
        if status == "zero-bid":  # tail: priced zero
            n_zero += 1
            probs.append((0.0, center))
            continue
        n_two += 1
        probs.append((mid / 100.0, center))
    total = sum(p for p, _ in probs)
    row.update({"n_two_sided": n_two, "n_zero_bid": n_zero,
                "n_empty": n_empty, "n_legs": len(legs),
                "overround": round(total - 1, 4)})
    if n_two < MIN_TWO_SIDED or n_empty > 1 or not (TOTAL_LO <= total <= TOTAL_HI):
        row.update({"error": (
            f"completeness gate failed: {n_two} two-sided legs "
            f"(need >={MIN_TWO_SIDED}), {n_zero} zero-bid, "
            f"{n_empty} empty (max 1), "
            f"total_prob {total:.3f} (need {TOTAL_LO}-{TOTAL_HI}) — "
            "bias not computed")})
        return row
    mean = sum(p * c for p, c in probs) / total
    try:
        h = nws_high(cfg["lat"], cfg["lon"], date_iso)
    except Exception as e:
        row.update({"error": f"nws fetch: {type(e).__name__}"})
        return row
    row.update({"nws_high_f": h, "kalshi_mean_f": round(mean, 2),
                "bias_f": round(mean - h, 2)})
    return row


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for name, cfg in CITIES.items():
        row = read_city(name, cfg)
        with open(OUT, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(name, row.get("bias_f"), row.get("error", "ok"))


if __name__ == "__main__":
    main()
