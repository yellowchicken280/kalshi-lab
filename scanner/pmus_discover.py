#!/usr/bin/env python3
"""pmus_discover.py — propose NEW T-003 pair candidates (human review required).

Matches Kalshi open politics markets against the PMUS open-markets snapshot
(results/pmus_markets.json) by normalized question text (difflib ratio).

Candidates print with tickers + slugs; a human must read BOTH resolution
wordings and judge them equivalent before the pair is added to
pmus_pairs.json. Never auto-promote.

Usage:
  pmus_discover.py [--refresh] [--min-ratio 0.55]
  --refresh: re-pull the PMUS snapshot first (default: reuse existing file)
"""
import difflib
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
from live_trade import client  # noqa: E402
import pmus_markets  # noqa: E402

# Kalshi series that carry the politics markets we care about. Per-race
# Senate series are SENATE<ST> (e.g. SENATETX); specials SENATEFLS/SENATEOHS.
STATES = ["AK", "IA", "ME", "MI", "TX", "GA", "NC", "MN", "NH", "VA",
          "CO", "NM", "OH", "FL", "AZ", "WI", "PA", "NV"]
SERIES = ["CONTROLS"] + [f"SENATE{s}" for s in STATES] + ["SENATEFLS", "SENATEOHS"]


def norm(s):
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def kalshi_universe(kc):
    out = []
    for series in SERIES:
        try:
            r = kc.list_markets(series_ticker=series, status="open", limit=100)
        except Exception:
            continue
        for m in r.get("markets", []):
            out.append({"ticker": m["ticker"],
                        "title": m.get("title", ""),
                        "nq": norm(m.get("title", ""))})
    return out


STATE_RE_K = re.compile(r"^SENATE([A-Z]{2,3})-(\d+)-([DR])$")
STATE_RE_P = re.compile(r"^ewc-usse-([a-z]{2})-2026-11-03-(dem|rep)$")
PARTY = {"D": "dem", "R": "rep"}


def structured_matches(kal, pmus):
    """Exact state+party+cycle matching for templated Senate race markets."""
    pmap = {}
    for p in pmus:
        m = STATE_RE_P.match(p["slug"] or "")
        if m:
            pmap.setdefault((m.group(1).upper(), m.group(2)), []).append(p)
    out = []
    for k in kal:
        m = STATE_RE_K.match(k["ticker"] or "")
        if not m or m.group(2) != "26":
            continue
        key = (m.group(1), PARTY[m.group(3)])
        for p in pmap.get(key, []):
            out.append((1.0, k, p))
    return out


def main():
    args = sys.argv[1:]
    min_ratio = 0.55
    if "--min-ratio" in args:
        min_ratio = float(args[args.index("--min-ratio") + 1])
    if "--refresh" in args or not pmus_markets.OUT.exists():
        print("pulling fresh PMUS snapshot...", file=sys.stderr)
        pmus_markets.snapshot(top=2000)
    snap = json.loads(pmus_markets.OUT.read_text())
    pmus = [m for m in snap["open"] if m["category"] == "politics"]
    for m in pmus:
        m["nq"] = norm(m["question"])

    kc = client()
    kal = kalshi_universe(kc)
    print(f"kalshi candidates: {len(kal)}, pmus open politics: {len(pmus)}",
          file=sys.stderr)

    seen, cands = set(), []
    for r, k, p in structured_matches(kal, pmus):
        key = (k["ticker"], p["slug"])
        seen.add(key)
        cands.append((r, k, p, "STRUCTURED"))
    for k in kal:
        for p in pmus:
            r = difflib.SequenceMatcher(None, k["nq"], p["nq"]).ratio()
            if r >= min_ratio:
                key = (k["ticker"], p["slug"])
                if key in seen:
                    continue
                seen.add(key)
                cands.append((r, k, p, "fuzzy"))
    cands.sort(key=lambda x: x[0], reverse=True)
    for r, k, p, how in cands[:40]:
        print(f"{r:.2f} [{how}] KALSHI {k['ticker']}: {k['title'][:55]}")
        print(f"            PMUS   {p['slug']}: {p['question'][:55]}")
    if not cands:
        print("no candidates at threshold", min_ratio)


if __name__ == "__main__":
    main()
