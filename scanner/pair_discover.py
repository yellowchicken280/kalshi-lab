#!/usr/bin/env python3
"""pair_discover.py — GENERAL cross-venue pair discovery (Kalshi <-> PMUS).

Supersedes the politics-only pmus_discover.py. Rule-based structured
matchers per category plus a generic fuzzy fallback. Every candidate is
written to results/pair_candidates.jsonl with BOTH resolution wordings
attached (Kalshi rules_primary + PMUS description) and status PROPOSED.

Nothing is auto-promoted: pair_review.py shows the wordings side by side
and a human (or an agent that actually read both) promotes only pairs
whose resolutions are genuinely equivalent.

Usage:
  pair_discover.py [--refresh] [--fuzzy-threshold 0.55]
"""
import difflib
import json
import re
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parent))
from live_trade import client  # noqa: E402
import pmus_markets  # noqa: E402

CANDIDATES = BASE / "results" / "pair_candidates.jsonl"
REGISTRY = BASE / "pmus_pairs.json"

STATES_2 = ["AK", "IA", "ME", "MI", "TX", "GA", "NC", "MN", "NH", "VA",
            "CO", "NM", "OH", "FL", "AZ", "WI", "PA", "NV"]

# Series to probe on the Kalshi side (series_ticker= probes; the open-market
# sweep is unreliable for discovery, see AGENTS.md).
KALSHI_SERIES = (
    ["CONTROLS"]
    + [f"SENATE{s}" for s in STATES_2] + ["SENATEFLS", "SENATEOHS"]
    + [f"KXGOV{s}" for s in STATES_2]
    + ["KXFEDDECISION"]
)

FED_LEG_MAP = {  # Kalshi leg -> PMUS slug suffix
    "H0": "nochng",
    "H25": "hike25",
    "C25": "cut25",
    "H26": "hike50",
    "C26": "cut50",
}
FED_PMus_RE = re.compile(r"^rdc-usfed-fomc-(\d{4})-(\d{2})-(\d{2})-([a-z0-9]+)$")
FED_KAL_RE = re.compile(r"^KXFEDDECISION-(\d{2})([A-Z]{3})-(H\d+|C\d+)$")
MON2NUM = {"JAN": "01", "FEB": "02", "MAR": "03", "APR": "04", "MAY": "05",
           "JUN": "06", "JUL": "07", "AUG": "08", "SEP": "09", "OCT": "10",
           "NOV": "11", "DEC": "12"}


def norm(s):
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def kalshi_universe(kc):
    import time
    out = []
    for series in KALSHI_SERIES:
        markets = []
        for attempt in range(3):
            try:
                r = kc.list_markets(series_ticker=series, status="open",
                                    limit=200)
                markets = r.get("markets", [])
                break
            except Exception as e:
                if attempt == 2:
                    print(f"series {series} failed after 3 tries: {e}",
                          file=sys.stderr)
                time.sleep(2 * (attempt + 1))
        for m in markets:
            out.append({"ticker": m["ticker"],
                        "title": m.get("title", ""),
                        "subtitle": m.get("subtitle", ""),
                        "rules": "",  # enriched later, only for candidates
                        "nq": norm(m.get("title", ""))})
    return out


def enrich_rules(kc, kal_by_ticker):
    """Fetch rules_primary only for candidate tickers (cheap)."""
    import time
    for t, k in kal_by_ticker.items():
        for attempt in range(3):
            try:
                det = kc.get_market(t)
                k["rules"] = (det.get("market", det)).get("rules_primary", "")
                break
            except Exception:
                time.sleep(2 * (attempt + 1))


def pmus_universe(refresh):
    if refresh or not pmus_markets.OUT.exists():
        print("pulling fresh PMUS snapshot...", file=sys.stderr)
        pmus_markets.snapshot(top=2000)
    snap = json.loads(pmus_markets.OUT.read_text())
    pmus = [m for m in snap["open"]]
    for m in pmus:
        m["nq"] = norm(m.get("question", ""))
    return pmus


def structured_candidates(kal, pmus):
    """Yield (score, kal, pmus, rule_name, category) for templated markets."""
    pmap = {}
    for p in pmus:
        pmap.setdefault(p["slug"], p)
    out = []

    # 1. Senate races (regular + specials): SENATE<ST>[-S]-YY-D/R <->
    #    ewc-usse-<st>-2026-11-03-(dem|rep)
    sen_k = re.compile(r"^SENATE([A-Z]{2,3})-(\d{2})-([DR])$")
    sen_p = re.compile(r"^ewc-usse-([a-z]{2})-2026-11-03-(dem|rep)$")
    pmap_sen = {}
    for p in pmus:
        m = sen_p.match(p["slug"] or "")
        if m:
            pmap_sen.setdefault((m.group(1).upper(), m.group(2)), []).append(p)
    for k in kal:
        m = sen_k.match(k["ticker"] or "")
        if not m or m.group(2) != "26":
            continue
        st = m.group(1)[:2]  # SENATEOHS -> OH without corrupting KS/MS
        key = (st, {"D": "dem", "R": "rep"}[m.group(3)])
        for p in pmap_sen.get(key, []):
            out.append((1.0, k, p, "senate", "politics"))

    # 2. Governor: KXGOV<ST>-26-<CAND> <-> ewc-usgub-<st>-2026-11-03-<candslug>
    gov_k = re.compile(r"^KXGOV([A-Z]{2})-(\d{2})-([A-Z]+)$")
    gov_p = re.compile(r"^ewc-usgub-([a-z]{2})-2026-11-03-([a-z]+)$")
    pmap_gov = {}
    for p in pmus:
        m = gov_p.match(p["slug"] or "")
        if m:
            pmap_gov.setdefault(m.group(1).upper(), []).append((m.group(2), p))
    for k in kal:
        m = gov_k.match(k["ticker"] or "")
        if not m or m.group(2) != "26":
            continue
        cands = pmap_gov.get(m.group(1), [])
        kn = norm(k["subtitle"] + " " + k["title"] + " " + k["rules"][:200])
        best, bs = None, 0.0
        for cslug, p in cands:
            r = difflib.SequenceMatcher(None, kn, norm(cslug)).ratio()
            # also try matching against the PMUS description name
            r2 = difflib.SequenceMatcher(
                None, kn, norm(p.get("description", "")[:80])).ratio()
            r = max(r, r2)
            if r > bs:
                bs, best = r, p
        if best and bs >= 0.35:
            out.append((round(bs, 2), k, best, "governor", "politics"))

    # 3. Fed decisions: KXFEDDECISION-YYMON-LEG <->
    #    rdc-usfed-fomc-YYYY-MM-DD-<legslug>
    pmap_fed = {}
    for p in pmus:
        m = FED_PMus_RE.match(p["slug"] or "")
        if m:
            pmap_fed.setdefault((m.group(1), m.group(2)), []).append(
                (m.group(4), p))
    for k in kal:
        m = FED_KAL_RE.match(k["ticker"] or "")
        if not m:
            continue
        yy, mon, leg = m.group(1), m.group(2), m.group(3)
        yyyy, mm = "20" + yy, MON2NUM.get(mon, "??")
        legslug = FED_LEG_MAP.get(leg)
        if not legslug:
            continue
        for fslug, p in pmap_fed.get((yyyy, mm), []):
            if fslug == legslug:
                out.append((1.0, k, p, "fed", "macro"))

    # 4. Senate control: CONTROLS-2026-D <-> paccc-usse-midterms-2026-11-03-dem
    ctl_p = re.compile(r"^paccc-usse-midterms-2026-11-03-(dem|rep)$")
    pmap_ctl = {}
    for p in pmus:
        m = ctl_p.match(p["slug"] or "")
        if m:
            pmap_ctl[m.group(1)] = p
    for k in kal:
        m = re.match(r"^CONTROLS-2026-([DR])$", k["ticker"] or "")
        if m and {"D": "dem", "R": "rep"}[m.group(1)] in pmap_ctl:
            out.append((1.0, k,
                        pmap_ctl[{"D": "dem", "R": "rep"}[m.group(1)]],
                        "senate_control", "politics"))
    return out


def fuzzy_candidates(kal, pmus, threshold, seen):
    out = []
    for k in kal:
        for p in pmus:
            key = (k["ticker"], p["slug"])
            if key in seen:
                continue
            r = difflib.SequenceMatcher(None, k["nq"], p["nq"]).ratio()
            if r >= threshold:
                out.append((round(r, 2), k, p, "fuzzy",
                            p.get("category", "uncategorized")))
    return out


def main():
    args = sys.argv[1:]
    refresh = "--refresh" in args
    thr = 0.55
    if "--fuzzy-threshold" in args:
        thr = float(args[args.index("--fuzzy-threshold") + 1])

    kc = client()
    kal = kalshi_universe(kc)
    pmus = pmus_universe(refresh)
    print(f"kalshi: {len(kal)} markets probed, pmus open: {len(pmus)}",
          file=sys.stderr)

    # The governor rule matches on candidate names in Kalshi rules text,
    # so enrich rules for the (few) KXGOV tickers before matching.
    gov_ticks = {k["ticker"]: k for k in kal
                 if k["ticker"].startswith("KXGOV")}
    if gov_ticks:
        enrich_rules(kc, gov_ticks)

    registered = set()
    if REGISTRY.exists():
        for p in json.loads(REGISTRY.read_text()):
            registered.add((p["kalshi_ticker"], p.get("pmus_yes_slug")))

    seen, cands = set(), []
    for score, k, p, rule, cat in structured_candidates(kal, pmus):
        key = (k["ticker"], p["slug"])
        if key in registered:
            continue
        seen.add(key)
        cands.append({"rule": rule, "category": cat, "score": score,
                      "kalshi_ticker": k["ticker"], "kalshi_title": k["title"],
                      "kalshi_subtitle": k["subtitle"],
                      "kalshi_rules": k["rules"],
                      "pmus_slug": p["slug"],
                      "pmus_question": p.get("question", ""),
                      "pmus_description": p.get("description", "")})
    for score, k, p, rule, cat in fuzzy_candidates(kal, pmus, thr, seen):
        key = (k["ticker"], p["slug"])
        if key in registered:
            continue
        seen.add(key)
        cands.append({"rule": rule, "category": cat, "score": score,
                      "kalshi_ticker": k["ticker"], "kalshi_title": k["title"],
                      "kalshi_subtitle": k["subtitle"],
                      "kalshi_rules": k["rules"],
                      "pmus_slug": p["slug"],
                      "pmus_question": p.get("question", ""),
                      "pmus_description": p.get("description", "")})

    # drop candidates already in the review queue (keep their status)
    existing = set()
    if CANDIDATES.exists():
        for line in CANDIDATES.read_text().splitlines():
            try:
                d = json.loads(line)
                existing.add((d["kalshi_ticker"], d["pmus_slug"]))
            except Exception:
                pass
    new = [c for c in cands if (c["kalshi_ticker"], c["pmus_slug"]) not in existing]

    # Enrich rules text for the audit record (only candidate tickers not yet enriched).
    enrich_rules(kc, {k["ticker"]: k for k in kal
                      if k["ticker"] in {c["kalshi_ticker"] for c in new}
                      and not k["rules"]})
    for c in new:
        for k in kal:
            if k["ticker"] == c["kalshi_ticker"]:
                c["kalshi_rules"] = k["rules"]
                break

    ts = datetime.now(timezone.utc).isoformat()
    CANDIDATES.parent.mkdir(parents=True, exist_ok=True)
    with open(CANDIDATES, "a") as f:
        for c in new:
            c["ts"] = ts
            c["status"] = "PROPOSED"
            f.write(json.dumps(c) + "\n")

    cands_sorted = sorted(cands, key=lambda c: -c["score"])
    print(f"{len(new)} new candidates ({len(cands)} total incl. already-queued)")
    for c in cands_sorted[:30]:
        print(f"{c['score']:.2f} [{c['rule']}/{c['category']}] "
              f"KALSHI {c['kalshi_ticker']}: {c['kalshi_title'][:50]}")
        print(f"            PMUS   {c['pmus_slug']}: "
              f"{c['pmus_question'][:50]}")


if __name__ == "__main__":
    main()
