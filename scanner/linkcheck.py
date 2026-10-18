#!/usr/bin/env python3
"""
linkcheck.py — cross-market linkage screens on Kalshi public data.

Mechanical consistency checks BETWEEN related markets (complements scan.py's
within-market arb check):

  A. Bracket sums. Legs like "CPI between 2% and 3%" / "between 3% and 4%" are
     mutually exclusive AND exhaustive: YES midpoints should sum to ~100c.
  B. Mutually-exclusive sum cap. Legs like "which season will the Jets next make
     the playoffs?" (one season per leg) can't sum above ~100c; the remainder
     is the implicit "never/none of the above".
  C. Threshold monotonicity. Nested legs ("18,000+ yards" vs "18,356+ yards",
     "CPI above 2%" vs "above 3%", "out before Jan 2027" vs "...2028") must have
     YES midpoints monotone in the threshold.

Liquidity filter: a leg only counts with a two-sided quote and spread <= 30c.
Wide-spread zombie books produce garbage mids; size is not filtered (fine at
small bankroll, but don't assume depth).

Reads the newest results/scan-*.json. Read-only, no auth, no orders.
"""
import json, glob, os, re, sys
from datetime import datetime, timezone
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")

MAX_SPREAD_C = 30
BRACKET_TOL_C = 12   # |sum - 100| above this gets flagged
SUMCAP_TOL_C = 12    # sum above 100 + this gets flagged
MONO_TOL_C = 5       # adjacent-leg inversion above this gets flagged

MONTHS = {m: i for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
     "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], start=1)}

DATE_RE = re.compile(
    r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+"
    r"(\d{1,2}),?\s+(\d{4})", re.IGNORECASE)
TICKER_DATE_RE = re.compile(
    r"-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})$", re.IGNORECASE)
SEASON_RE = re.compile(r"(\d{2})(\d{2})$")  # e.g. 2627 -> 2026-27 season


def parse_threshold(title):
    """Return (value, increasing) or None.
    increasing=True: P(YES) should rise as value rises (cumulative dates,
    'below X'). increasing=False: P(YES) falls as value rises ('N+', 'above X')."""
    t = title or ""
    m = re.search(r"[Bb]elow\s+([\d,.]+)%?", t)
    if m:
        return (float(m.group(1).replace(",", "")), True)
    m = re.search(r"[Aa]bove\s+([\d,.]+)%?", t)
    if m:
        return (float(m.group(1).replace(",", "")), False)
    m = re.search(r"[Oo]ver\s+([\d,.]+)", t)
    if m:
        return (float(m.group(1).replace(",", "")), False)
    m = re.search(r"([\d,]+)\+", t)
    if m:
        return (float(m.group(1).replace(",", "")), False)
    m = DATE_RE.search(t)
    if m:
        v = int(m.group(3)) * 10000 + MONTHS[m.group(1)[:3].upper()] * 100 + int(m.group(2))
        return (v, True)
    return None


def ticker_date_value(ticker):
    m = TICKER_DATE_RE.search(ticker or "")
    if not m:
        return None
    yy, mon, dd = int(m.group(1)), MONTHS[m.group(2).upper()], int(m.group(3))
    year = 2000 + yy if yy < 50 else 1900 + yy
    return year * 10000 + mon * 100 + dd


def is_bracket(title):
    return bool(re.search(r"[Bb]etween\s+[\S]+\s+and\s+[\S]+", title or ""))


def liquid(m):
    try:
        b, a = m["yes_bid"], m["yes_ask"]
        return b is not None and a is not None and (a - b) <= MAX_SPREAD_C
    except (TypeError, KeyError):
        return False


def mid(m):
    return (m["yes_bid"] + m["yes_ask"]) / 2


def main():
    scans = sorted(glob.glob(os.path.join(RESULTS, "scan-*.json")))
    if not scans:
        print("no scan-*.json found; run scan.py first")
        sys.exit(1)
    data = json.load(open(scans[-1]))
    by_event = defaultdict(list)
    for m in data["markets"]:
        by_event[m["event_ticker"]].append(m)

    flags, notes = [], []
    stats = {"events": len(by_event), "bracket": 0, "sumcap": 0,
             "threshold": 0, "ambiguous": 0, "illiquid": 0}

    for et, legs in by_event.items():
        if len(legs) < 2:
            continue
        titles = [l.get("title") or "" for l in legs]
        liq = [l for l in legs if liquid(l)]
        if len(liq) < 2:
            stats["illiquid"] += 1
            continue

        # --- A: bracket sums (mutually exclusive + exhaustive) ---
        # Only valid when EVERY leg is liquid: summing a liquid subset of
        # an illiquid-winged bracket (e.g. CPI prints) false-flags.
        if all(is_bracket(t) for t in titles):
            stats["bracket"] += 1
            if len(liq) == len(legs):
                s = sum(mid(l) for l in liq)
                if abs(s - 100) > BRACKET_TOL_C:
                    flags.append({"check": "bracket_sum", "event": et,
                                  "legs": len(liq), "yes_mid_sum_c": round(s, 1),
                                  "legs_detail": [(l["ticker"], round(mid(l), 1)) for l in liq]})
            else:
                stats["illiquid"] += 1
            continue

        # --- C: threshold monotonicity from titles ---
        parsed = [(p[0], p[1], l) for l in liq
                  for p in [parse_threshold(l.get("title"))] if p]
        if len(parsed) >= 2 and len({p[0] for p in parsed}) == len(parsed) \
                and len({p[1] for p in parsed}) == 1:
            stats["threshold"] += 1
            increasing = parsed[0][1]
            parsed.sort(key=lambda x: x[0])
            for (v0, _, l0), (v1, _, l1) in zip(parsed, parsed[1:]):
                d = mid(l1) - mid(l0)
                bad = (d > MONO_TOL_C) if not increasing else (d < -MONO_TOL_C)
                if bad:
                    flags.append({"check": "monotonicity", "event": et,
                                  "leg_lo": [l0["ticker"], v0, round(mid(l0), 1)],
                                  "leg_hi": [l1["ticker"], v1, round(mid(l1), 1)],
                                  "inversion_c": round(abs(d), 1)})
            continue

        # --- identical titles: date legs (cumulative) or season legs (exclusive) ---
        if len(set(titles)) == 1:
            tickers = [l.get("ticker") or "" for l in liq]
            dates = [ticker_date_value(t) for t in tickers]
            if all(d is not None for d in dates) and len(set(dates)) == len(dates):
                stats["threshold"] += 1
                ordered = sorted(zip(dates, liq), key=lambda x: x[0])
                for (d0, l0), (d1, l1) in zip(ordered, ordered[1:]):
                    dd = mid(l1) - mid(l0)  # later date should cost >= earlier
                    if dd < -MONO_TOL_C:
                        flags.append({"check": "monotonicity", "event": et,
                                      "leg_lo": [l0["ticker"], d0, round(mid(l0), 1)],
                                      "leg_hi": [l1["ticker"], d1, round(mid(l1), 1)],
                                      "inversion_c": round(abs(dd), 1)})
                continue
            seasons = [SEASON_RE.search(t) for t in tickers]
            if all(s for s in seasons):
                stats["sumcap"] += 1
                s = sum(mid(l) for l in liq)
                if s > 100 + SUMCAP_TOL_C:
                    flags.append({"check": "exclusive_sum_cap", "event": et,
                                  "legs": len(liq), "yes_mid_sum_c": round(s, 1),
                                  "legs_detail": [(l["ticker"], round(mid(l), 1)) for l in liq]})
                continue
            stats["ambiguous"] += 1
            notes.append(f"{et}: identical titles, leg structure unclear "
                         f"(e.g. {tickers[0][-12:]}); needs rules review")

    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = {"timestamp": ts, "source_scan": os.path.basename(scans[-1]),
           "stats": stats, "flags": flags, "notes": notes}
    with open(os.path.join(RESULTS, f"linkcheck-{ts}.json"), "w") as f:
        json.dump(out, f, indent=2)

    lines = [
        f"Linkage screen — {ts} UTC (from {os.path.basename(scans[-1])})",
        f"events: {stats['events']} | bracket: {stats['bracket']} | exclusive-season: "
        f"{stats['sumcap']} | threshold: {stats['threshold']} | illiquid: {stats['illiquid']} | "
        f"ambiguous: {stats['ambiguous']}",
        f"flags: {len(flags)}",
        "",
    ]
    for fl in flags:
        if fl["check"] == "bracket_sum":
            lines.append(f"  BRACKET {fl['event']}: YES-mid sum {fl['yes_mid_sum_c']}c "
                         f"over {fl['legs']} legs (expected ~100c)")
        elif fl["check"] == "exclusive_sum_cap":
            lines.append(f"  SUMCAP {fl['event']}: YES-mid sum {fl['yes_mid_sum_c']}c "
                         f"over {fl['legs']} legs (mutually exclusive, expected <= ~100c)")
        else:
            lo, hi = fl["leg_lo"], fl["leg_hi"]
            lines.append(f"  MONO {fl['event']}: {lo[0]} {lo[2]}c vs {hi[0]} {hi[2]}c "
                         f"(inversion {fl['inversion_c']}c)")
    for n in notes:
        lines.append(f"  NOTE {n}")
    summary = "\n".join(lines)
    with open(os.path.join(RESULTS, f"linkcheck-summary-{ts}.txt"), "w") as f:
        f.write(summary + "\n")
    print(summary)


if __name__ == "__main__":
    main()
