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

# All 50 states: which states hold Senate / governor races rotates every
# cycle (Senate Class I/II/III + specials), so the probe list is cycle-proof
# by construction instead of tracking one cycle's competitive states.
ALL_STATES = ["AK", "AL", "AR", "AZ", "CA", "CO", "CT", "DE", "FL", "GA",
              "HI", "IA", "ID", "IL", "IN", "KS", "KY", "LA", "MA", "MD",
              "ME", "MI", "MN", "MO", "MS", "MT", "NC", "ND", "NE", "NH",
              "NJ", "NM", "NV", "NY", "OH", "OK", "OR", "PA", "RI", "SC",
              "SD", "TN", "TX", "UT", "VA", "VT", "WA", "WI", "WV", "WY"]

# Series to probe on the Kalshi side (series_ticker= probes; the open-market
# sweep is unreliable for discovery, see AGENTS.md). Specials are probed
# directly as SENATE<ST>S for every state: the sweep cannot be trusted to
# surface a special in a double-barrel state, and the structured matcher
# needs both legs present to detect the ambiguity.
KALSHI_SERIES = (
    ["CONTROLS"]
    + [f"SENATE{s}" for s in ALL_STATES]
    + [f"SENATE{s}S" for s in ALL_STATES]
    + [f"KXGOV{s}" for s in ALL_STATES]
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

# Whole-word "special": a substring test false-positives on "especially" /
# "specialist" in resolution-rules boilerplate. Applied to question +
# description (the real OH 2026 special says it only in the description).
SPECIAL_RE = re.compile(r"\bspecial\b")


def norm(s):
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def kalshi_universe(kc):
    """Probe every series in KALSHI_SERIES. Returns (markets, failed):
    failed is the set of series whose probe errored after 3 tries.
    A failed probe is NOT the same as "no markets listed" — callers must
    fail closed on it (see structured_candidates' probe_failed)."""
    import time
    out = []
    failed = set()
    for series in KALSHI_SERIES:
        markets = []
        ok = False
        for attempt in range(3):
            try:
                r = kc.list_markets(series_ticker=series, status="open",
                                    limit=200)
                markets = r.get("markets", [])
                ok = True
                break
            except Exception as e:
                if attempt == 2:
                    print(f"series {series} failed after 3 tries: {e}",
                          file=sys.stderr)
                time.sleep(2 * (attempt + 1))
        if not ok:
            failed.add(series)
        for m in markets:
            out.append({"ticker": m["ticker"],
                        "title": m.get("title") or "",
                        "subtitle": m.get("subtitle") or "",
                        "rules": "",  # enriched later, only for candidates
                        "nq": norm(m.get("title") or "")})
    return out, failed


def enrich_rules(kc, kal_by_ticker):
    """Fetch rules_primary only for candidate tickers (cheap)."""
    import time
    for t, k in kal_by_ticker.items():
        for attempt in range(3):
            try:
                det = kc.get_market(t)
                k["rules"] = (det.get("market", det)).get("rules_primary") or ""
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


def structured_candidates(kal, pmus, probe_failed=()):
    """Return a list of (score, kal, pmus, rule_name, category) for
    templated markets.

    probe_failed: series tickers whose Kalshi probe errored after retries
    (from kalshi_universe). A failed SENATE<ST> or SENATE<ST>S probe is
    treated as double-barrel for that state: the leg that could not be
    fetched may exist, so neither leg may match on a snapshot that
    cannot see both sides of the ambiguity."""
    out = []
    PARTY = {"D": "dem", "R": "rep"}

    # 1. Senate races (regular + specials): SENATE<ST>[S]-YY-D/R <->
    #    ewc-usse-<st>-YYYY-MM-DD-(dem|rep). Years must agree (26 <-> 2026,
    #    28 <-> 2028): the PMUS date is that cycle's election day. No cycle
    #    is hardcoded, so the next election needs no code change.
    #    Fail-closed guards: the PMUS slug carries no regular/special
    #    marker (the OH 2026 special used the same ewc-usse-oh shape), so
    #    a 1.0 match requires (a) no double-barrel state/year (both a
    #    regular and a special leg on Kalshi, or a failed SENATE<ST> /
    #    SENATE<ST>S probe for that state), (b) exactly one PMUS slug surviving the
    #    filters, and (c) the election to be the same one: regular legs
    #    only match November general-election slugs (Nov 2-8) whose text
    #    does not say "special"; special legs only match November (Nov
    #    2-8) PMUS markets worded as a special — a May special primary or
    #    August special runoff is a different election. "Special" is a
    #    whole-word match on question + description: the real OH 2026
    #    special says it only in the description ("midterm special
    #    election"), while a substring match would false-positive on
    #    "especially" / "specialist" in rules boilerplate. Anything else
    #    is left to the fuzzy fallback + human review (e.g. GA 2020,
    #    OK 2022, NE 2024).
    sen_k = re.compile(r"^SENATE([A-Z]{2})(S)?-(\d{2})-([DR])$")
    sen_p = re.compile(
        r"^ewc-usse-([a-z]{2})-(\d{4})-(\d{2})-(\d{2})-(dem|rep)$")
    pmap_sen = {}
    for p in pmus:
        m = sen_p.match(p["slug"] or "")
        if m:
            txt = ((p.get("question") or "") + " " +
                   (p.get("description") or "")).lower()
            pmap_sen.setdefault(
                (m.group(1).upper(), m.group(2), m.group(5)),
                []).append((m.group(3), m.group(4),
                            bool(SPECIAL_RE.search(txt)), p))
    sen_legs = []
    sen_flags = {}
    for k in kal:
        m = sen_k.match(k["ticker"] or "")
        if not m:
            continue
        key = (m.group(1), "20" + m.group(3), PARTY[m.group(4)])
        sen_legs.append((key, m.group(2) == "S", k))
        sen_flags.setdefault((m.group(1), "20" + m.group(3)),
                             set()).add(m.group(2) == "S")
    sen_ambig = {key for key, v in sen_flags.items() if len(v) > 1}
    # A failed SENATE<ST> or SENATE<ST>S probe leaves `kal` silent
    # about one side of the ambiguity: fail closed for that state in
    # every year present, as if both legs were listed. Either leg alone
    # cannot tell a regular slug from a special one (B2).
    failed_sen = {m.group(1) for s in probe_failed
                  if (m := re.match(r"^SENATE([A-Z]{2})S?$", s or ""))}
    sen_ambig |= {key for key in sen_flags if key[0] in failed_sen}
    for key, special, k in sen_legs:
        if (key[0], key[1]) in sen_ambig:
            continue
        cands = [c for c in pmap_sen.get(key, [])
                 if c[0] == "11" and "02" <= c[1] <= "08"
                 and c[2] == special]
        if len(cands) == 1:
            out.append((1.0, k, cands[0][3], "senate", "politics"))

    # 2. Governor: KXGOV<ST>-YY-<CAND> <-> ewc-usgub-<st>-YYYY-MM-DD-<candslug>.
    #    Years must agree, as in rule 1. The PMUS slug must be the single
    #    November general-election date (Nov 2-8) for that state/year: an
    #    October primary and a November runoff in the same year (LA) are
    #    different elections, so multiple dates mean no structured match.
    #    Kalshi has no KXGOV<ST>S series, so KXGOV legs are regular-race
    #    legs: if PMUS lists ANY special-worded governor slug for this
    #    state/year, fail closed for the whole state/year rather than
    #    guessing which slug is which — a special primary in October
    #    next to a regular November general (or two November slugs)
    #    must not let the date-uniqueness guard be computed over a
    #    filtered subset. A genuine special pair goes to the fuzzy
    #    fallback + human review.
    gov_k = re.compile(r"^KXGOV([A-Z]{2})-(\d{2})-([A-Z]+)$")
    gov_p = re.compile(
        r"^ewc-usgub-([a-z]{2})-(\d{4})-(\d{2})-(\d{2})-([a-z]+(?:-[a-z]+)*)$")
    pmap_gov = {}
    for p in pmus:
        m = gov_p.match(p["slug"] or "")
        if m:
            txt = ((p.get("question") or "") + " " +
                   (p.get("description") or "")).lower()
            pmap_gov.setdefault(
                (m.group(1).upper(), m.group(2)),
                []).append((m.group(3), m.group(4), m.group(5),
                            bool(SPECIAL_RE.search(txt)), p))
    for k in kal:
        m = gov_k.match(k["ticker"] or "")
        if not m:
            continue
        raw = pmap_gov.get((m.group(1), "20" + m.group(2)), [])
        if any(r[3] for r in raw):
            continue
        dates = {(mo, dy) for mo, dy, _, _, _ in raw}
        if len(dates) != 1:
            continue
        mo, dy = next(iter(dates))
        if not (mo == "11" and "02" <= dy <= "08"):
            continue
        cands = [(cslug, p) for _, _, cslug, _, p in raw]
        kn = norm(" ".join([(k.get("subtitle") or ""),
                            (k.get("title") or ""),
                            (k.get("rules") or "")[:200]]))
        best, bs = None, 0.0
        for cslug, p in cands:
            r = difflib.SequenceMatcher(None, kn, norm(cslug)).ratio()
            # also try matching against the PMUS description name
            r2 = difflib.SequenceMatcher(
                None, kn,
                norm((p.get("description") or "")[:80])).ratio()
            r = max(r, r2)
            if r > bs:
                bs, best = r, p
        if best and bs >= 0.35 and kn:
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

    # 4. Senate control: CONTROLS-YYYY-D/R <->
    #    paccc-usse-(midterms|general)-YYYY-MM-DD-(dem|rep). Years must agree.
    #    "midterms" is the observed 2026 shape; "general" is the token PMUS
    #    uses in its 2028 general Senate slug, so the 2028 control slug may
    #    use either. Both are accepted; the first daily run will show which
    #    one PMUS actually lists.
    ctl_p = re.compile(
        r"^paccc-usse-(midterms|general)-(\d{4})-(\d{2})-(\d{2})-(dem|rep)$")
    pmap_ctl = {}
    for p in pmus:
        m = ctl_p.match(p["slug"] or "")
        if m:
            # Control is decided at the November general election only.
            if not (m.group(3) == "11" and "02" <= m.group(4) <= "08"):
                continue
            pmap_ctl.setdefault((m.group(2), m.group(5)), []).append(p)
    for k in kal:
        m = re.match(r"^CONTROLS-(\d{4})-([DR])$", k["ticker"] or "")
        if not m:
            continue
        cands = pmap_ctl.get((m.group(1), PARTY[m.group(2)]), [])
        if len(cands) == 1:
            out.append((1.0, k, cands[0], "senate_control", "politics"))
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


def selftest():
    """Targeted matcher test: real 2028 tickers from market_index.json
    (2026-11-21 build) + 2026 regression cases. No network, no writes.
    PMUS has not listed per-state 2028 race slugs yet (verified in the
    index), so the 2028 PMUS entries are synthetic, following the 2026
    slug shape with the 2028 election date (2028-11-07)."""
    fails = []
    total = [0]

    def check(name, cond):
        total[0] += 1
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    def kal(ticker, title="", subtitle="", rules=""):
        return {"ticker": ticker, "title": title, "subtitle": subtitle,
                "rules": rules, "nq": norm(title)}

    def pm(slug, question="", description=""):
        return {"slug": slug, "question": question,
                "description": description, "nq": norm(question),
                "category": "politics"}

    kal28 = [
        kal("SENATEKS-28-D", "Will Democrats win the Senate race in Kansas?"),
        kal("SENATEKS-28-R", "Will Republicans win the Senate race in Kansas?"),
        kal("SENATEIN-28-D", "Will Democrats win the Senate race in Indiana?"),
        kal("SENATEAK-28-R", "Will Republicans win the Senate race in Alaska?"),
        kal("SENATEOH-28-D", "Will Democrats win the Senate race in Ohio?"),
        kal("CONTROLS-2028-D", "Will Democrats control the Senate in 2028?"),
        kal("CONTROLS-2028-R", "Will Republicans control the Senate in 2028?"),
        # Special-only case (synthetic; no 2028 special exists yet, follows
        # the 2026 OH pattern): TX is Class I + Class II only, so it has no
        # 2028 regular race and the special leg alone must match.
        kal("SENATETXS-28-D",
            "Will Democrats win the special Senate race in Texas?"),
        # Nominee markets are NOT party-wins races and must not match.
        kal("KXSENATEIAR-28-AHIN",
            "Will Ashley Hinson be the Republican nominee in Iowa?"),
        kal("KXSENATENYD-28-RTOR",
            "Will Ritchie Torres be the Democratic nominee in New York?"),
    ]
    pmus28 = [
        pm("ewc-usse-ks-2028-11-07-dem", "Kansas Senate race: Democrat wins"),
        pm("ewc-usse-ks-2028-11-07-rep", "Kansas Senate race: Republican wins"),
        pm("ewc-usse-in-2028-11-07-dem", "Indiana Senate race: Democrat wins"),
        pm("ewc-usse-ak-2028-11-07-rep", "Alaska Senate race: Republican wins"),
        pm("ewc-usse-oh-2028-11-07-dem", "Ohio Senate race: Democrat wins"),
        pm("paccc-usse-midterms-2028-11-07-dem",
           "Democrats control the Senate after 2028"),
        pm("paccc-usse-midterms-2028-11-07-rep",
           "Republicans control the Senate after 2028"),
        pm("ewc-usse-tx-2028-11-07-dem",
           "Texas Senate special election: Democrat wins"),
    ]
    got = {(k["ticker"], p["slug"], rule)
           for _, k, p, rule, _ in structured_candidates(kal28, pmus28)}
    for t, s in [("SENATEKS-28-D", "ewc-usse-ks-2028-11-07-dem"),
                 ("SENATEKS-28-R", "ewc-usse-ks-2028-11-07-rep"),
                 ("SENATEIN-28-D", "ewc-usse-in-2028-11-07-dem"),
                 ("SENATEAK-28-R", "ewc-usse-ak-2028-11-07-rep"),
                 ("SENATEOH-28-D", "ewc-usse-oh-2028-11-07-dem"),
                 ("SENATETXS-28-D", "ewc-usse-tx-2028-11-07-dem")]:
        check(f"2028 senate {t} <-> {s}", (t, s, "senate") in got)
    check("2028 control D",
          ("CONTROLS-2028-D", "paccc-usse-midterms-2028-11-07-dem",
           "senate_control") in got)
    check("2028 control R",
          ("CONTROLS-2028-R", "paccc-usse-midterms-2028-11-07-rep",
           "senate_control") in got)
    check("KXSENATE nominee markets not matched as senate",
          not any(t.startswith("KXSENATE") for t, _, _ in got))

    # Control accepts the "general" prefix too, tested in a separate call
    # (the matcher emits at most one candidate per CONTROLS ticker).
    got_gen = {(k["ticker"], p["slug"], rule)
               for _, k, p, rule, _ in structured_candidates(
                   [kal("CONTROLS-2028-D",
                        "Will Democrats control the Senate in 2028?")],
                   [pm("paccc-usse-general-2028-11-07-dem",
                       "Democrats control the Senate after 2028")])}
    check("2028 control D accepts general prefix",
          ("CONTROLS-2028-D", "paccc-usse-general-2028-11-07-dem",
           "senate_control") in got_gen)

    # Double-barrel: a state with BOTH a regular and a special leg in the
    # same year must match neither (the PMUS slug cannot tell them apart).
    dbl = {(k["ticker"], p["slug"], rule)
           for _, k, p, rule, _ in structured_candidates(
               [kal("SENATEOH-28-D",
                    "Will Democrats win the Senate race in Ohio?"),
                kal("SENATEOHS-28-D",
                    "Will Democrats win the special Senate race in Ohio?")],
               [pm("ewc-usse-oh-2028-11-07-dem",
                   "Ohio Senate race: Democrat wins")])}
    check("double-barrel regular+special matches neither", len(dbl) == 0)

    # One party leg missing on either side must not unblock the other:
    # (OH, 2028) is ambiguous as a state/year even though only the D
    # regular and the R special legs are present.
    dbl_one = structured_candidates(
        [kal("SENATEOH-28-D",
             "Will Democrats win the Senate race in Ohio?"),
         kal("SENATEOHS-28-R",
             "Will Republicans win the special Senate race in Ohio?")],
        [pm("ewc-usse-oh-2028-11-07-dem",
            "Ohio Senate race: Democrat wins"),
         pm("ewc-usse-oh-2028-11-07-rep",
            "Ohio Senate special election: Republican wins")])
    check("one-party-missing double-barrel matches neither",
          len(dbl_one) == 0)

    # Fail-closed negatives, each in its own call so the fixtures cannot
    # interact with the main sets above.
    neg_cases = [
        ("regular vs May special slug",
         [kal("SENATEAK-28-D",
              "Will Democrats win the Senate race in Alaska?")],
         [pm("ewc-usse-ak-2028-05-02-dem",
             "Alaska Senate special election: Democrat wins")]),
        ("regular vs December runoff slug",
         [kal("SENATEGA-28-D",
              "Will Democrats win the Senate race in Georgia?")],
         [pm("ewc-usse-ga-2028-12-05-dem",
             "Georgia Senate runoff: Democrat wins")]),
        ("regular vs special-worded November slug",
         [kal("SENATEAK-28-D",
              "Will Democrats win the Senate race in Alaska?")],
         [pm("ewc-usse-ak-2028-11-07-dem",
             "Alaska Senate special election: Democrat wins")]),
        ("special vs non-special-worded slug",
         [kal("SENATETXS-28-D",
              "Will Democrats win the special Senate race in Texas?")],
         [pm("ewc-usse-tx-2028-11-07-dem",
             "Texas Senate race: Democrat wins")]),
        ("two PMUS slugs, same key",
         [kal("SENATEAK-28-D",
              "Will Democrats win the Senate race in Alaska?")],
         [pm("ewc-usse-ak-2028-11-07-dem",
             "Alaska Senate race: Democrat wins"),
          pm("ewc-usse-ak-2028-11-05-dem",
             "Alaska Senate race: Democrat wins")]),
        ("control vs May slug",
         [kal("CONTROLS-2028-D",
              "Will Democrats control the Senate in 2028?")],
         [pm("paccc-usse-midterms-2028-05-02-dem",
             "Democrats control the Senate")]),
        ("governor vs October primary only",
         [kal("KXGOVLA-28-XCAND", "", "Cand", "Cand wins")],
         [pm("ewc-usgub-la-2028-10-10-cand",
             "Louisiana governor primary: Cand wins", "Cand")]),
        ("governor vs primary+runoff dates",
         [kal("KXGOVLA-28-XCAND", "", "Cand", "Cand wins")],
         [pm("ewc-usgub-la-2028-10-10-cand",
             "Louisiana governor primary: Cand wins", "Cand"),
          pm("ewc-usgub-la-2028-11-07-cand",
             "Louisiana governor: Cand wins", "Cand")]),
        ("special vs May special-primary slug",
         [kal("SENATETXS-28-D",
              "Will Democrats win the special Senate race in Texas?")],
         [pm("ewc-usse-tx-2028-05-02-dem",
             "Texas Senate special election: Democrat wins")]),
        ("special vs August special-runoff slug",
         [kal("SENATETXS-28-D",
              "Will Democrats win the special Senate race in Texas?")],
         [pm("ewc-usse-tx-2028-08-15-dem",
             "Texas Senate special election: Democrat wins")]),
        ("governor vs special-worded November slug",
         [kal("KXGOVCA-28-XBEC", "", "Becerra", "Xavier Becerra")],
         [pm("ewc-usgub-ca-2028-11-07-becerra",
             "California governor special election: Becerra wins",
             "Xavier Becerra")]),
        ("governor vs special October + regular November",
         [kal("KXGOVCA-28-XBEC", "", "Becerra", "Xavier Becerra")],
         [pm("ewc-usgub-ca-2028-10-10-becerra",
             "California governor special election: Becerra wins",
             "Xavier Becerra"),
          pm("ewc-usgub-ca-2028-11-07-becerra",
             "California governor: Becerra wins", "Xavier Becerra")]),
    ]
    for name, kk, pp in neg_cases:
        check("no match: " + name, len(structured_candidates(kk, pp)) == 0)

    # Whole-word "special": "specialist" in rules boilerplate must not
    # flip a regular race into a special (substring "special" in txt did).
    wb = {(k["ticker"], p["slug"], rule)
          for _, k, p, rule, _ in structured_candidates(
              [kal("SENATEAK-28-D",
                   "Will Democrats win the Senate race in Alaska?")],
              [pm("ewc-usse-ak-2028-11-07-dem",
                  "Alaska Senate race: Democrat wins",
                  "Settled by an election specialist panel")])}
    check("word-boundary special: specialist text still matches regular",
          ("SENATEAK-28-D", "ewc-usse-ak-2028-11-07-dem", "senate") in wb)

    # 2026 OH special, real PMUS wording (snapshot 2026-10-13): the
    # question never says "special" — only the description does
    # ("midterm special election"). Question-only detection would miss it.
    oh26 = {(k["ticker"], p["slug"], rule)
            for _, k, p, rule, _ in structured_candidates(
                [kal("SENATEOHS-26-D",
                     "Will Democrats win the special Senate race in Ohio?")],
                [pm("ewc-usse-oh-2026-11-03-dem",
                    "Ohio Senate Election Winner",
                    "This market will settle to Yes if the Democratic Party "
                    "nominee wins the 2026 midterm special election for US "
                    "Senator from Ohio.")])}
    check("2026 OH special, real wording",
          ("SENATEOHS-26-D", "ewc-usse-oh-2026-11-03-dem",
           "senate") in oh26)

    # Governor: hyphenated candidate slugs (st-clair) and None text
    # fields (API nulls) must not break matching.
    hyph = {(k["ticker"], p["slug"], rule)
            for _, k, p, rule, _ in structured_candidates(
                [kal("KXGOVVA-29-XSTCLAIR", "", "St. Clair",
                     "St. Clair wins")],
                [pm("ewc-usgub-va-2029-11-06-st-clair",
                    "Virginia governor: St. Clair wins", "St. Clair")])}
    check("governor hyphenated slug",
          ("KXGOVVA-29-XSTCLAIR", "ewc-usgub-va-2029-11-06-st-clair",
           "governor") in hyph)
    nones = {(k["ticker"], p["slug"], rule)
             for _, k, p, rule, _ in structured_candidates(
                 [kal("KXGOVCA-28-XBEC", "Becerra wins", None, None)],
                 [pm("ewc-usgub-ca-2028-11-07-becerra",
                     "California governor: Becerra wins", None)])}
    check("governor None title/subtitle/rules/description",
          ("KXGOVCA-28-XBEC", "ewc-usgub-ca-2028-11-07-becerra",
           "governor") in nones)

    # Failed SENATE<ST>S probe fails closed: the regular leg must not
    # match when the special leg could not be fetched (B2).
    pf = structured_candidates(
        [kal("SENATEOH-28-D",
             "Will Democrats win the Senate race in Ohio?")],
        [pm("ewc-usse-oh-2028-11-07-dem",
            "Ohio Senate race: Democrat wins")],
        {"SENATEOHS"})
    check("failed special probe blocks regular leg", len(pf) == 0)
    pf_other = structured_candidates(
        [kal("SENATEOH-28-D",
             "Will Democrats win the Senate race in Ohio?")],
        [pm("ewc-usse-oh-2028-11-07-dem",
            "Ohio Senate race: Democrat wins")],
        {"SENATEAKS"})
    check("unrelated failed probe does not block", len(pf_other) == 1)
    # Failed REGULAR probe blocks the special leg too: with SENATEOH
    # unfetched, the special leg alone cannot tell a regular slug from
    # a special one.
    pf_reg = structured_candidates(
        [kal("SENATEOHS-28-D",
             "Will Democrats win the special Senate race in Ohio?")],
        [pm("ewc-usse-oh-2028-11-07-dem",
            "Ohio Senate special election: Democrat wins")],
        {"SENATEOH"})
    check("failed regular probe blocks special leg", len(pf_reg) == 0)

    # 2026 regression: the closed registry pairs must still match.
    kal26 = [kal("SENATEAK-26-D",
                 "Will Democrats win the Senate race in Alaska?"),
             kal("CONTROLS-2026-D",
                 "Will Democrats control the Senate in 2026?"),
             kal("KXGOVCA-26-XBEC", "", "Becerra", "Xavier Becerra")]
    pmus26 = [pm("ewc-usse-ak-2026-11-03-dem",
                 "Alaska Senate race: Democrat wins"),
              pm("paccc-usse-midterms-2026-11-03-dem",
                 "Democrats control the Senate after 2026"),
              pm("ewc-usgub-ca-2026-11-03-becerra",
                 "California governor: Becerra wins", "Xavier Becerra")]
    got26 = {(k["ticker"], p["slug"], rule)
             for _, k, p, rule, _ in structured_candidates(kal26, pmus26)}
    for t, s, rule in [("SENATEAK-26-D", "ewc-usse-ak-2026-11-03-dem",
                       "senate"),
                      ("CONTROLS-2026-D",
                       "paccc-usse-midterms-2026-11-03-dem",
                       "senate_control"),
                      ("KXGOVCA-26-XBEC", "ewc-usgub-ca-2026-11-03-becerra",
                       "governor")]:
        check(f"2026 regression {t}", (t, s, rule) in got26)

    # 2028 governor, synthetic (no 2028 gov market exists on either side yet).
    got_gov = {(k["ticker"], p["slug"], rule)
               for _, k, p, rule, _ in structured_candidates(
                   [kal("KXGOVCA-28-XBEC", "", "Becerra", "Becerra wins")],
                   [pm("ewc-usgub-ca-2028-11-07-becerra",
                       "California governor: Becerra wins",
                       "Xavier Becerra")])}
    check("2028 governor synthetic",
          ("KXGOVCA-28-XBEC", "ewc-usgub-ca-2028-11-07-becerra",
           "governor") in got_gov)

    # Cross-year must not match: a 2028 Kalshi leg against a 2026 PMUS slug
    # (and vice versa) is a different election.
    cross = {(k["ticker"], p["slug"], rule)
             for _, k, p, rule, _ in structured_candidates(
                 [kal("SENATEAK-28-D",
                      "Will Democrats win the Senate race in Alaska?"),
                  kal("CONTROLS-2028-D",
                      "Will Democrats control the Senate in 2028?")],
                 [pm("ewc-usse-ak-2026-11-03-dem",
                     "Alaska Senate race: Democrat wins"),
                  pm("paccc-usse-midterms-2026-11-03-dem",
                     "Democrats control the Senate after 2026")])}
    check("no cross-year match (2028 leg vs 2026 slug)", len(cross) == 0)

    # Probe list covers the 2028 race states (regular + special series)
    # and has no duplicates.
    for s in ["KS", "IN", "AK", "OH", "CA", "TX"]:
        check(f"probe list has SENATE{s}", f"SENATE{s}" in KALSHI_SERIES)
        check(f"probe list has SENATE{s}S", f"SENATE{s}S" in KALSHI_SERIES)
    check("probe list covers controls + fed",
          "CONTROLS" in KALSHI_SERIES and "KXFEDDECISION" in KALSHI_SERIES)
    check("probe list has no duplicates",
          len(KALSHI_SERIES) == len(set(KALSHI_SERIES)))

    print(f"selftest: {total[0] - len(fails)}/{total[0]} passed"
          if not fails else f"selftest: {len(fails)} FAILURES: {fails}")
    return not fails


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        raise SystemExit(0 if selftest() else 1)
    refresh = "--refresh" in args
    thr = 0.55
    if "--fuzzy-threshold" in args:
        thr = float(args[args.index("--fuzzy-threshold") + 1])

    kc = client()
    kal, probe_failed = kalshi_universe(kc)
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
    for score, k, p, rule, cat in structured_candidates(kal, pmus,
                                                       probe_failed):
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

    # Enrich rules text for the audit record (only candidate tickers).
    new_by_ticker = {k["ticker"]: k for k in kal
                     if k["ticker"] in {c["kalshi_ticker"] for c in new}}
    enrich_rules(kc, new_by_ticker)
    for c in new:
        if c["kalshi_ticker"] in new_by_ticker:
            c["kalshi_rules"] = new_by_ticker[c["kalshi_ticker"]]["rules"]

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
