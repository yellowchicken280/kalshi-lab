#!/usr/bin/env python3
"""pair_trade.py — atomic paired execution for T-003 (Kalshi <-> PMUS).

Executes verified cross-venue pairs with a leg-risk unwind rule.
NEVER legs a pair alone: both legs are placed as one atomic operation.
If the second leg fails after the first filled, the first is unwound
immediately at market.

Requires T-003 LIVE-ARMED (currently NOT armed — this harness is dormant
until the arming decision; the standing rule is "T-003 pairs go live when
a reviewed paired-trade harness exists"). All venue guardrails apply
per-leg through the venue harnesses (live_trade.py, pmus_trade.py);
this file adds only pair orchestration, edge re-verification, and the
unwind rule.

Leg order: PMUS first (less battle-tested venue — fail fast before
touching Kalshi), then Kalshi.

Both legs are BUYs (buy X on one venue, buy not-X on the other), so no
shorting and no pre-existing position is ever needed. Pairs without a
pmus_no_slug are refused unless same_slug_no is set: then the PMUS
no leg is a BUY of NO shares on the yes_slug market (buy NO @
100 - yes_bid, the model pmus_pairs.check_pair screens on) — not a
sale of YES shares we don't hold.

Directions (same math as pmus_pairs.check_pair):
  Dir A: buy Kalshi YES @ ask  +  buy PMUS YES on no_slug @ ask
  Dir B: buy PMUS YES on yes_slug @ ask  +  buy Kalshi NO @ (100 - yes_bid)
Same-slug-no pairs (no pmus_no_slug): Dir A would buy PMUS NO on
yes_slug @ (100 - yes_bid), but pmus_trade buys YES shares only, so
quote_both offers direction B only until NO-side execution exists.

Gates, in order, before any order (all fail closed):
  1. verify_pair(): settlement equivalence must be DOCUMENTED on the
     pair record — both resolution wordings attached plus an explicit
     equivalence verdict — and must not be overturned by the S-039
     rules dataset (results/s39_rules_first.json: 0 EQUIVALENT of 5
     screened; a DIVERGENT verdict there FAILS the pair even if the
     registry still says "Equivalent"). Overlap is not equivalence.
  2. quote_both(): live orderbook read on BOTH venues at the requested
     size — executable bid/ask per leg plus net edge at execution
     (after fees, both legs, fee regime for the trade date). FAILs if
     either leg is not quotable at size (missing price or contra depth
     < size, or depth unknown). The edge is computed from executable
     asks, so spread cost is already inside it; a spread >8c on a leg
     is journaled as a warning.
  3. preflight(): T-003 LIVE-ARMED, kill switch off, edge >= min-edge
     (full FLAG 5c; probationary 3c net at execution only), pair
     premium sanity cap, count 1..10. The venue harnesses re-check
     per-leg sizing (factor buckets), the day-loss kill, and (PMUS)
     the key-rotation interlock at placement time.
  4. Dry preflight of BOTH legs before any capital commits (the
     T-016 lesson: leg 1 must never fill and then find leg 2 refused
     by a sizing bucket).

Refusal re-attempt (Vinny, 2026-11-04 flexibility rule): on a clean
refusal, re-quote at the fresh executable price and re-attempt ONCE
if the recomputed net edge still clears the bar — the FULL entry
bar (min_edge) before any capital commits, RETRY_MIN_EDGE_C (2c)
once leg 1 is filled. Otherwise halt with a journal note. Never
leave a legged exposure as the end state: a leg-2 refusal whose
retry fails (or whose fresh edge is <2c) unwinds leg 1 immediately.

Modes: default is paper/dry-run — no orders are placed without
--live. --live additionally requires T-003 LIVE-ARMED, kill switch
off, and the venue gates. --dry-run is an explicit alias for
omitting --live (same single path: verify + quote + preflight +
dry execution). The recorded Oct 18, 2026 smoke-test books live
only in the selftest (OCT18_FIXTURE_BOOKS via quote_both): there
is no --fixture CLI flag, because the fixture pair is S-039
DIVERGENT and Gate 1 would refuse it before any recorded book
could be used.

Journaling: every attempt (plan, abort, complete, unwind, manual,
retry, halt) is journaled to results/pair_trades.jsonl AND as a note
row to results/live_trades.jsonl (the shared live journal, existing
schema — kind "note", so the P&L reconstruction ignores it; venue
order rows stay in their own journals). Rows carry price, size, fees
per leg, and net edge at execution.

Known limitations (v1):
  - PMUS has no cancel command yet: if the PMUS leg partially fills and
    the remainder rests GTC, the unwind closes only the filled qty and
    journals a loud warning about the remainder. Verify manually.
  - Unwind orders must pass venue guardrails like any order; if an
    unwind is refused, the journal records UNWIND FAILED and the
    operator must intervene manually (chat-report trigger).
  - bidShares/askShares units are unverified (see pmus_trade.py audit
    2026-10-18); the marketability size check is best-effort.
  - The combined pre-placement sizing check is the dry preflight of
    both legs against the pre-leg-1 state; leg 1's fill can dip the
    portfolio (spread + fee) before leg 2's own sizing check runs.
    The unwind is the backstop if leg 2 is then refused.

Usage:
  pair_trade.py verify "<pair name>"
  pair_trade.py pair "<pair name>" --count 5 [--live] [--min-edge 5]
      [--dry-run] [--flag-file FLAG.json]
  pair_trade.py selftest     # synthetic checks, no network, no orders
  pair_trade.py journal      # print pair journal
"""
import argparse
import json
import math
import re
import sys
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import live_trade as kalshi
import pmus_trade as pmus
sys.path.insert(0, str(Path.home() / "workspace" / "polymarket_us"))
try:
    from pmus_client import AmbiguousOrder  # noqa: E402
except ModuleNotFoundError:
    class AmbiguousOrder(RuntimeError):
        pass
from pmus_pairs import pmus_fee_cents

BASE = Path(__file__).resolve().parent
PAIR_JOURNAL = BASE / "results" / "pair_trades.jsonl"
LIVE_JOURNAL = BASE / "results" / "live_trades.jsonl"
PAIRS_FILE = BASE / "pmus_pairs.json"
CANDIDATES_FILE = BASE / "results" / "pair_candidates.jsonl"
S39_FILE = BASE / "results" / "s39_rules_first.json"

THESIS = "T-003"
DEFAULT_MIN_EDGE_C = 5.0
# Nov 4 flexibility rule: a refused leg is re-attempted at the fresh
# executable price only while the recomputed net edge still clears 2c.
RETRY_MIN_EDGE_C = 2.0
MAX_PAIR_PREMIUM_CENTS = 1000  # pair-level sanity: total premium <= $10


def _px(v):
    """Sanitized price: a finite number in (0, 100), else None.
    Strings, bools, NaN, and out-of-bounds prints are not prices."""
    return v if (isinstance(v, (int, float))
                 and not isinstance(v, bool)
                 and math.isfinite(v) and 0 < v < 100) else None


def _sz(v):
    """Sanitized size: a finite number >= 0, else None."""
    return v if (isinstance(v, (int, float))
                 and not isinstance(v, bool)
                 and math.isfinite(v) and v >= 0) else None


def _norm_str(s):
    """Stripped string, or None when absent/blank/non-string."""
    return s.strip() if isinstance(s, str) and s.strip() else None
MAX_SPREAD_WARN_C = 8  # a leg spread wider than this is journaled, not fatal

# Oct 18, 2026 smoke-test fixture — RECORDED books, not live reads.
# Sources: scanner/results/pmus_pairs.jsonl (Senate-control screen rows,
# 2026-10-18: Kalshi CONTROLS-2026-D 62/63; PMUS dem YES 61/61, rep
# no-ask 39) and scanner/results/pmus_trades.jsonl (the smoke fill
# itself: PMUS buy 1x paccc-usse-midterms-2026-11-03-dem YES @ 62c,
# thesis T-001). Depth was NOT recorded that day, so the fixture
# carries depth=None: quote_both() reports the recorded edges
# (dir A -6c, dir B -3c at gross Oct-18 fees) and quotable=False on
# depth-not-recorded. Depths below are NOT recorded data — they exist
# only in the clearly-labeled synthetic dislocated scenario in the
# selftest, which exercises the fill/unwind paths.
OCT18_FIXTURE_PAIR = "US Senate control 2026 — Democrats"
OCT18_FIXTURE_BOOKS = {
    "kalshi": {"yes_bid": 62, "yes_ask": 63,
               "yes_bid_size": None, "yes_ask_size": None},
    "pmus_yes": {"bid": 61, "ask": 61, "bid_size": None, "ask_size": None},
    "pmus_no": {"bid": None, "ask": 39, "bid_size": None, "ask_size": None},
}
OCT18_FIXTURE_DATE = date(2026, 10, 18)
OCT18_SMOKE_FILL = {"slug": "paccc-usse-midterms-2026-11-03-dem",
                    "action": "buy", "side": "yes", "count": 1,
                    "price_c": 62, "thesis": "T-001"}


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(2)


def journal_pair(event):
    PAIR_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    event["ts"] = datetime.now(timezone.utc).isoformat()
    event["kind"] = "pair_" + event.pop("etype")
    event["thesis"] = THESIS
    with open(PAIR_JOURNAL, "a") as f:
        f.write(json.dumps(event) + "\n")


def _load_registry():
    if not PAIRS_FILE.exists():
        return []
    return json.loads(PAIRS_FILE.read_text())


def _load_candidates():
    if not CANDIDATES_FILE.exists():
        return []
    rows = []
    for line in CANDIDATES_FILE.read_text().splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception:
            # A corrupt line is skipped, never fatal: lookup must
            # still resolve the intact rows.
            continue
        # Valid non-object JSON (null, [], 0, "...") parses without
        # raising but is not a pair record — skip it, or _same_identity
        # crashes on r.get(...) with AttributeError.
        if isinstance(obj, dict):
            rows.append(obj)
    return rows


def _norm_ticker(t):
    """Normalized Kalshi ticker for identity matching (strip + upper),
    or None when absent/blank."""
    v = _norm_str(t)
    return v.upper() if v else None


def _norm_name(n):
    """Normalized pair name for identity matching (strip + lower),
    or None when absent/blank."""
    v = _norm_str(n)
    return v.lower() if v else None


def _slugs_conflict(a, b):
    """True when two rows' PMUS slugs prove they are different pairs.

    Same-field slugs must agree when both rows carry them (yes-vs-yes,
    no-vs-no, pmus_slug-vs-pmus_slug). A bare `pmus_slug` (the
    promotion-schema single slug) must equal one of the other row's
    slugs when that row carries any — a candidate naming a third
    contract must not merge its status/verdict onto the registry
    row's slugs. Slugs normalize like names (strip + lower via
    _norm_name): a whitespace-only slug counts as absent, never as
    evidence, and case differences never block a supersession. A row
    carrying no slugs at all never conflicts on slugs (it matches on
    ticker/name alone).
    """
    sa = {k: _norm_name(a.get(k)) for k in
          ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
    sb = {k: _norm_name(b.get(k)) for k in
          ("pmus_slug", "pmus_yes_slug", "pmus_no_slug")}
    for key in ("pmus_slug", "pmus_yes_slug", "pmus_no_slug"):
        va, vb = sa[key], sb[key]
        if va and vb and va != vb:
            return True
    for x, y in ((sa, sb), (sb, sa)):
        px = x["pmus_slug"]
        if px and not y["pmus_slug"]:
            other = {y["pmus_yes_slug"], y["pmus_no_slug"]} - {None}
            if other and px not in other:
                return True
    return False


def _same_identity(a, b):
    """True when two pair records are the same pair (a later row
    supersedes the earlier one). Tickers are the strong identity:
    when both rows carry one, they must agree — and the PMUS slugs
    must not conflict (each slug field compared against ITSELF, plus
    a bare `pmus_slug` must match one of the other row's slugs), so
    a REJECTED row carrying only a no_slug still matches the VERIFIED
    row, while two distinct pairs sharing a ticker but differing on
    either slug stay distinct. When at most one row carries a
    ticker, equal names match (again, unless the slugs conflict).
    A row missing a field never blocks a match on the field it does
    carry."""
    ta, tb = _norm_ticker(a.get("kalshi_ticker")), _norm_ticker(b.get("kalshi_ticker"))
    if ta and tb:
        if ta != tb:
            return False
        return not _slugs_conflict(a, b)
    na, nb = _norm_name(a.get("name")), _norm_name(b.get("name"))
    if na and nb and na == nb:
        return not _slugs_conflict(a, b)
    return False


def _merge_records(old, new):
    """Merge a later row over an earlier one: the later row's present
    fields win; fields it is silent on (missing, None, or blank
    string) keep the earlier row's value. A sparse later row — e.g.
    a promotion-schema candidate carrying only `pmus_slug` and no
    `name`, `resolution`, or yes/no slugs — must not erase the
    registry row's identity fields: wholesale replacement made 6 of
    13 registry pairs unfindable by name (FOMC H25/H0, OH/GA/MN/NH
    Senate) and degraded their verify record to the sparse row.

    One exception: `settlement_equivalence` is a verdict on the
    wording, not an identity field. A later row that CHANGES any
    wording field (resolution / kalshi_rules / pmus_description)
    without re-asserting the verdict drops the old one — the verdict
    was about the old wording, and keeping it would let a stale
    EQUIVALENT survive a rewrite. An explicit None/blank verdict on
    the later row withdraws it outright. (A `divergence` note is
    never cleared by merge: fail-closed.)"""
    merged = dict(old)
    wording_changed = any(
        _norm_str(new.get(k)) is not None
        and _norm_str(new.get(k)) != _norm_str(old.get(k))
        for k in ("resolution", "kalshi_rules", "pmus_description"))
    for k, v in new.items():
        if v is None:
            continue
        if isinstance(v, str) and not v.strip():
            continue
        merged[k] = v
    if ("settlement_equivalence" in new or wording_changed) \
            and _norm_str(new.get("settlement_equivalence")) is None:
        merged.pop("settlement_equivalence", None)
    return merged


def _deduped_records():
    """One row per pair identity, latest row wins — merged, not
    replaced.

    Registry rows first, then candidates in file order (append-only,
    so a later REJECTED row supersedes an earlier VERIFIED one — even
    across a ticker case mismatch or a name-only row). Merge keeps
    the earlier row's fields where the later row is silent, so a
    sparse candidate cannot erase a registry name, slug, or wording;
    the later row's status and any field it does carry still win. A
    ticker that pairs against two different PMUS slugs keeps both
    rows (distinct pairs): a slug-less later row merges into each
    matching row instead of collapsing them into one. Non-VERIFIED
    rows stay in the pool so verify_pair can report their status
    instead of "no record"."""
    records = []
    for row in list(_load_registry()) + _load_candidates():
        matched = False
        merged_records = []
        for r in records:
            if _same_identity(r, row):
                merged_records.append(_merge_records(r, row))
                matched = True
            else:
                merged_records.append(r)
        if not matched:
            merged_records.append(row)
        records = merged_records
    return records


def _lookup_pair(key):
    """Non-dying pair lookup by name (exact, then unique substring) or
    Kalshi ticker. Returns the record dict or None. Single lookup
    implementation (find_pair is the dying wrapper around it).

    Fail-closed on ambiguity: an exact name/ticker or a substring
    matching more than one record returns None (the caller dies
    rather than trading the wrong pair). A VERIFIED record does not
    outrank a REJECTED one on substring match — distinct pairs
    sharing a substring are genuinely ambiguous, and the dedup
    already lets a later REJECTED row supersede the same pair."""
    if not key or not str(key).strip():
        return None
    k = str(key).strip().lower()
    records = _deduped_records()
    exact_name = [p for p in records
                  if _norm_name(p.get("name")) == k]
    if len(exact_name) == 1:
        return exact_name[0]
    if len(exact_name) > 1:
        return None
    exact_ticker = [p for p in records
                    if _norm_ticker(p.get("kalshi_ticker")) == k.upper()]
    if len(exact_ticker) == 1:
        return exact_ticker[0]
    if len(exact_ticker) > 1:
        return None
    subs = [p for p in records
            if k in (_norm_name(p.get("name")) or "")]
    if len(subs) == 1:
        return subs[0]
    return None


def _load_s39():
    """S-039 rules dataset (results/s39_rules_first.json).

    Returns (mapping, status): mapping is normalized kalshi_ticker ->
    (verdict, divergence); status is "ok", "missing", or "corrupt"
    (unparseable, wrong shape, empty, any row lacking a usable
    kalshi_ticker/verdict — a silently dropped row could erase a
    DIVERGENT block — or duplicate tickers with conflicting
    verdicts). Whitespace-only tickers are corrupt, not empty keys;
    verdicts are normalized (strip + upper) so incidental whitespace
    never fails a real EQUIVALENT closed. The caller FAILs closed on
    anything but "ok": the dataset already overturned registry
    "Equivalent" claims, so a missing cross-check cannot be treated
    as a pass.
    """
    if not S39_FILE.exists():
        return None, "missing"
    try:
        d = json.loads(S39_FILE.read_text())
        pairs = d["pairs"]
        if not isinstance(pairs, list) or not pairs:
            return None, "corrupt"
        out = {}
        for p in pairs:
            t = _norm_ticker(p.get("kalshi_ticker"))
            verdict = p.get("verdict")
            if t is None or not isinstance(verdict, str) \
                    or not verdict.strip():
                return None, "corrupt"
            verdict = verdict.strip().upper()
            if t in out and out[t][0] != verdict:
                return None, "corrupt"
            out[t] = (verdict, p.get("divergence") or "")
    except Exception:
        return None, "corrupt"
    return out, "ok"


def _pmus_no_form(pair):
    """Classify a record's PMUS no-leg form.

    Returns ("two-slug", None) when a separate pmus_no_slug names
    the complementary market, ("same-slug", None) when same_slug_no
    says the NO side lives on the yes_slug market, or (None, reason)
    when the form is malformed: same_slug_no is not a bool, both
    forms are set, or neither is. Callers fail closed on (None,
    reason). One definition shared by verify_pair and quote_both.
    """
    same = pair.get("same_slug_no")
    if same is not None and not isinstance(same, bool):
        return None, (f"same_slug_no is {same!r}, not a bool — "
                      "malformed record")
    has_no = bool(pair.get("pmus_no_slug"))
    if has_no and same is True:
        return None, ("pmus_no_slug and same_slug_no both set — "
                      "contradictory record")
    if has_no:
        return "two-slug", None
    if same is True:
        return "same-slug", None
    return None, "no PMUS no leg: need pmus_no_slug or same_slug_no"


def verify_pair(pair_id):
    """Settlement-equivalence gate for one pair. Returns a dict with
    "verdict" PASS/FAIL, "reasons" (every check, pass or fail), and
    "evidence" (what the verdict rests on).

    PASS requires ALL of:
      (a) the pair record exists and is VERIFIED — and, for a dict
          input, no later registry/candidate row supersedes it with
          a non-VERIFIED status;
      (b) BOTH resolution wordings are attached on the record
          (registry `resolution` covering both venues, or a candidate
          record's kalshi_rules + pmus_description);
      (c) an explicit equivalence verdict on the record (the text
          states "Equivalent" and does not state divergence);
      (d) the S-039 dataset, when present, does not overturn the
          claim: a DIVERGENT verdict there FAILs the pair — the
          registry's "Equivalent" was written before the contract
          text was actually compared, and S-039 found 0 EQUIVALENT
          of 5 on that comparison;
      (e) a quotable PMUS no leg exists (see _pmus_no_form):
          two-slug or same-slug-no, never both, never neither;
          without one the pair is unquotable (quote_both fails it
          closed), so verify must not PASS it either. A same-slug
          pair quotes direction B only.
    Overlap (same event, same slug family) is never equivalence: a
    record with matching tickers but no equivalence documentation
    FAILs. `pair_id` may be a pair name, a Kalshi ticker, or a pair
    record dict (for FLAG records / tests carrying their own docs).
    """
    reasons = []
    evidence = {}
    if isinstance(pair_id, dict):
        pair = pair_id
        label = pair.get("name") or pair.get("kalshi_ticker") or "?"
    else:
        pair = _lookup_pair(pair_id)
        label = str(pair_id)
    if pair is None:
        return {"pair": label, "verdict": "FAIL",
                "reasons": [f"no pair record found for {label!r}"],
                "evidence": evidence}
    evidence["name"] = pair.get("name")
    evidence["kalshi_ticker"] = pair.get("kalshi_ticker")

    # (a) VERIFIED status.
    if pair.get("status") != "VERIFIED":
        reasons.append(f"FAIL: status is {pair.get('status')!r}, not "
                       f"'VERIFIED' — unverified pairs never trade")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    reasons.append("status VERIFIED")
    if pair.get("verified"):
        evidence["verified"] = pair.get("verified")
        reasons.append(f"verified {pair.get('verified')}")
    # Divergence / non-equivalence wording anywhere fails closed —
    # compiled once here because the dict-supersession check below
    # scans pool records with the same pattern before step (c)
    # scans the dict's own text. `diverg\w*` is deliberately broad
    # (divergence / diverge / diverges / diverged / divergent):
    # the documented invariant is that ANY divergence wording fails
    # closed, and a bare `divergent`-only pattern let a "material
    # divergence on recount" note PASS. Fail-closed direction: a
    # rules text that legitimately uses the word fails verify with
    # an explicit reason (a missed trade, not a bad one). Checked
    # 2026-11-22: no pair record in pmus_pairs.json or
    # pair_candidates.jsonl contains any diverg* word, so the
    # widening changes no verdict on current data.
    neg = re.compile(r"\b(diverg\w*|non[\s\-]?equivalent"
                     r"|inequivalent|not\s+\w+\s+equivalent"
                     r"|not\s+equivalent|never\s+equivalent"
                     r"|no\s+equivalence|almost\s+equivalent"
                     r"|nearly\s+equivalent|hardly\s+equivalent"
                     r"|barely\s+equivalent|partially\s+equivalent"
                     r"|whether\s+equivalent|unverified\s+whether"
                     r")\b")
    # A dict input carries its own docs — cross-check it against
    # the deduped record pool: a later row for the same pair (same
    # identity, different object) supersedes the dict's claim even
    # if the dict itself still says VERIFIED. (For name/ticker
    # inputs the pair IS a deduped record, so the `is not pair`
    # guard skips the identical object — the loop still runs
    # against the pool's other matches, if any.) EVERY matching
    # pool record is checked — no early break: the dedup can hold
    # two records for one identity, and the first match being
    # VERIFIED must not hide a second REJECTED one. A matching pool
    # record also vetoes on its own fail-closed signals (a
    # divergence note, a non-EQUIVALENT structured verdict, or
    # divergence wording in its text), even when its status is
    # still VERIFIED.
    for _known in _deduped_records():
        if _known is not pair and _same_identity(_known, pair):
            if _known.get("status") != "VERIFIED":
                reasons.append(
                    "FAIL: a later record for this pair has status "
                    f"{_known.get('status')!r} — the dict's VERIFIED "
                    f"claim is superseded")
                return {"pair": label, "verdict": "FAIL",
                        "reasons": reasons, "evidence": evidence}
            if _known.get("divergence"):
                reasons.append(
                    "FAIL: a later record for this pair carries a "
                    "divergence note: "
                    f"{str(_known.get('divergence'))[:160]}")
                return {"pair": label, "verdict": "FAIL",
                        "reasons": reasons, "evidence": evidence}
            _sev = _known.get("settlement_equivalence")
            if _sev is not None and (not isinstance(_sev, str)
                                     or _sev.strip().upper()
                                     != "EQUIVALENT"):
                reasons.append(
                    "FAIL: a later record for this pair has "
                    f"settlement_equivalence {_sev!r} — not an "
                    f"EQUIVALENT verdict")
                return {"pair": label, "verdict": "FAIL",
                        "reasons": reasons, "evidence": evidence}
            _known_raw = " ".join(
                _norm_str(_known.get(k)) or ""
                for k in ("resolution", "kalshi_rules",
                          "pmus_description", "notes")).lower()
            if neg.search(_known_raw):
                reasons.append(
                    "FAIL: a later record for this pair states "
                    "divergence / non-equivalence")
                return {"pair": label, "verdict": "FAIL",
                        "reasons": reasons, "evidence": evidence}

    # (b) Both resolution wordings attached. Non-string values
    # (e.g. a JSON number) and whitespace-only strings are treated
    # as absent, never .lower()'d — a blank wording must not pass
    # step (b) on truthiness alone.
    resolution = _norm_str(pair.get("resolution")) or ""
    kalshi_rules = _norm_str(pair.get("kalshi_rules")) or ""
    pmus_desc = _norm_str(pair.get("pmus_description")) or ""
    notes = _norm_str(pair.get("notes")) or ""
    if kalshi_rules and pmus_desc:
        evidence["wordings"] = "kalshi_rules + pmus_description"
        reasons.append("both resolution wordings attached "
                       "(kalshi_rules + pmus_description)")
    elif resolution and "kalshi" in resolution.lower() \
            and "pmus" in resolution.lower():
        evidence["wordings"] = "resolution (both venues)"
        reasons.append("both resolution wordings attached "
                       "(combined `resolution` text)")
    else:
        reasons.append("FAIL: resolution wordings not attached — need "
                       "both venues' wording (`resolution` covering "
                       "Kalshi + PMUS, or kalshi_rules + "
                       "pmus_description)")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}

    # (c) Explicit equivalence verdict on the record. Free-text
    # substring matching is not a verdict: "non-equivalent",
    # "almost equivalent", or an incidental "equivalent" in other
    # wording would all pass a naive `"equivalent" in text` check.
    # The checks run on the RAW resolution text — parentheticals are
    # never stripped first, because stripping turns a qualified
    # verdict into a bare one ("Equivalent (divergent fallback)."
    # must FAIL, not PASS). In order:
    #   1. a `divergence` field on the record itself FAILs;
    #   2. any negation/divergence wording ANYWHERE in the raw
    #      resolution FAILs (checked in every branch, including
    #      when a structured field says EQUIVALENT);
    #   3. a structured `settlement_equivalence` field (the ONE
    #      structured key), when present, decides exactly — only
    #      the literal "EQUIVALENT" passes; any other value,
    #      including a boolean False, FAILs closed;
    #   4. otherwise the prose must state equivalence as a STANDALONE
    #      sentence ("Equivalent.") — a bare verdict, not a modifier
    #      ("not/almost/nearly equivalent") and not an incidental
    #      mention inside another sentence.
    if pair.get("divergence"):
        reasons.append("FAIL: record carries a divergence note: "
                       f"{str(pair.get('divergence'))[:160]}")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    raw = " ".join([resolution, kalshi_rules, pmus_desc,
                     notes]).lower()
    if neg.search(raw):
        reasons.append("FAIL: record states divergence / "
                       "non-equivalence")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    if "settlement_equivalence" in pair \
            and pair["settlement_equivalence"] is not None:
        sev = pair["settlement_equivalence"]
        if not isinstance(sev, str) or sev.strip().upper() != "EQUIVALENT":
            reasons.append("FAIL: structured equivalence field is "
                           f"{sev!r} — not an EQUIVALENT verdict")
            return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                    "evidence": evidence}
        reasons.append("record states equivalence explicitly "
                       "(structured field)")
    else:
        # The positive verdict sentence is read from `resolution`
        # only — notes/rules/desc are scanned for negations above,
        # but must not mint a verdict on their own.
        sentences = [s.strip()
                     for s in re.split(r"[.;]", resolution.lower())]
        if not any(s == "equivalent" for s in sentences):
            reasons.append("FAIL: no explicit equivalence verdict on "
                           "the record — a standalone 'Equivalent.' "
                           "sentence is required; overlap is not "
                           "equivalence")
            return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                    "evidence": evidence}
        reasons.append("record states equivalence explicitly "
                       "(standalone verdict sentence)")

    # (e) A quotable PMUS no leg (see _pmus_no_form): either a
    # separate complementary no_slug, or same_slug_no — the NO side
    # of the yes_slug market (buy NO @ 100 - yes_bid, the same model
    # pmus_pairs.check_pair screens on). Without a valid form the
    # pair is unquotable at any size — verify must not PASS it.
    # A same-slug pair quotes direction B only (see quote_both).
    form, form_err = _pmus_no_form(pair)
    if form is None:
        reasons.append(f"FAIL: {form_err} — unquotable, never trades")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    if not pair.get("pmus_yes_slug"):
        reasons.append("FAIL: pair record is missing pmus_yes_slug — "
                       "unquotable, never trades")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    reasons.append("both PMUS slugs present" if form == "two-slug"
                   else "same-slug NO: PMUS no leg is the NO side of "
                   "the yes_slug market (buy NO @ 100 - yes_bid; "
                   "direction B only — see quote_both)")

    # (d) S-039 cross-check: a DIVERGENT verdict on the actual
    # contract text overturns the registry claim. Fail closed: a
    # missing/corrupt dataset, a missing ticker, or a present-but-
    # unresolved verdict FAILs — the dataset already overturned
    # registry claims, so an unavailable cross-check cannot be read
    # as a pass. A pair the dataset never screened (it covered 5
    # pairs only) is the one case that passes on the registry
    # record alone.
    ticker = _norm_ticker(pair.get("kalshi_ticker"))
    if ticker is None:
        reasons.append("FAIL: pair record has no kalshi_ticker — the "
                       "S-039 cross-check cannot run; fail closed")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    s39, s39_status = _load_s39()
    if s39_status != "ok":
        reasons.append(f"FAIL: S-039 cross-check unavailable "
                       f"({s39_status}) — cannot confirm the registry "
                       f"claim was not overturned; fail closed")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    verdict, divergence = s39.get(ticker, (None, ""))
    if verdict == "DIVERGENT":
        reasons.append(
            "FAIL: S-039 rules dataset marks this pair DIVERGENT "
            f"({(divergence or '')[:160]}) — the registry "
            "'Equivalent' claim is overturned on the actual "
            "contract text; needs fresh per-pair re-verification")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}
    if verdict == "EQUIVALENT":
        reasons.append("S-039 dataset agrees: EQUIVALENT")
    elif verdict is None:
        reasons.append("note: pair not in the S-039 dataset "
                       "(screened 5 pairs only)")
    else:
        reasons.append(f"FAIL: S-039 verdict for this pair is "
                       f"{verdict!r} — unresolved, not equivalence")
        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
                "evidence": evidence}

    return {"pair": label, "verdict": "PASS", "reasons": reasons,
            "evidence": evidence}


def _attempt(label, fn):
    """Run fn(). Returns (ok, ambiguous, reason).

    - ok=True: the call completed.
    - ok=False, ambiguous=False: clean refusal via die() -> SystemExit,
      raised before any order is placed.
    - ok=False, ambiguous=True: an exception (incl. AmbiguousOrder from
      a POST transport failure) that may have happened AFTER the order
      was sent. Callers must resolve via positions before deciding
      nothing was placed.
    """
    try:
        fn()
        return True, False, ""
    except SystemExit as e:
        return False, False, f"{label}: refused (exit {e.code})"
    except AmbiguousOrder as e:
        return False, True, f"{label}: AMBIGUOUS (may have placed): {e}"
    except Exception as e:
        return False, True, f"{label}: {type(e).__name__}: {e} (MAY HAVE PLACED)"


def _read_or_abort(label, fn):
    """(value, None) on success, (None, reason) on any failure
    (including SystemExit from die()). Verification reads must never
    crash the pair mid-flight with an open leg."""
    try:
        return fn(), None
    except (Exception, SystemExit) as e:
        return None, f"{label}: {type(e).__name__}: {e}"


def find_pair(name):
    """Dying wrapper around _lookup_pair (single lookup
    implementation)."""
    if not name or not name.strip():
        die("pair name required")
    p = _lookup_pair(name)
    if p is None:
        die(f"no pair matching {name!r} (or ambiguous) in {PAIRS_FILE}")
    return p


def quote_both(pair, size, books=None, when=None):
    """Live orderbook read on BOTH venues at the requested size.

    Returns a dict with executable bid/ask per leg, per-direction
    net edge at execution (after fees, both legs — fee regime for
    `when`, default today, via pmus_pairs.pmus_fee_cents), and
    "quotable" True/False with "reasons".

    quotable is False (fail closed) when: either market is not open;
    a needed executable price is missing (one-sided book); or contra
    depth at the executable price is < size — or unknown (a None
    depth is unverifiable, never treated as sufficient). Each
    direction is judged independently: dir A needs Kalshi YES-ask
    depth (size behind the best NO bid) + PMUS no-ask depth; dir B
    needs PMUS yes-ask depth + Kalshi NO-ask depth (size behind the
    best YES bid). At least one direction must be fully quotable.

    Same-slug-no pairs (same_slug_no, no pmus_no_slug) quote
    direction B only: direction A needs a PMUS NO buy, which
    pmus_trade cannot place (YES shares only), so dir A is refused
    and the no-leg prices stay None (edge_a -inf).

    The edge is computed from EXECUTABLE asks only, so spread cost is
    already inside it — there is no separate mid-based spread test.
    A leg spread wider than MAX_SPREAD_WARN_C is reported in
    "wide_spread" and journaled by the caller, not fatal by itself:
    if the spread is too wide to hold the edge, the edge itself falls
    below the bar at preflight.

    `books` injects recorded books instead of live reads (dry-run /
    selftest): {"kalshi": {"yes_bid","yes_ask","yes_bid_size",
    "yes_ask_size"}, "pmus_yes": {"bid","ask","bid_size","ask_size"},
    "pmus_no": {...}} with None for an unrecorded side/size. Never
    dies — read failures, malformed pair records, and out-of-bounds
    prices all come back as quotable=False.
    """
    def _fail(reason):
        return {"quotable": False,
                "pair": pair.get("name", "?")
                if isinstance(pair, dict) else "?",
                "reasons": [reason],
                "edge_a": float("-inf"), "edge_b": float("-inf")}

    if not isinstance(pair, dict):
        return _fail(f"pair record is not a dict "
                     f"({type(pair).__name__}) — cannot quote")
    for _key in ("name", "kalshi_ticker", "pmus_yes_slug"):
        if not pair.get(_key):
            return _fail(f"pair record is missing {_key!r} — cannot "
                         f"quote")
    # No-leg form is one shared definition (see _pmus_no_form).
    _form, _form_err = _pmus_no_form(pair)
    if _form is None:
        return _fail(_form_err)
    same_no = _form == "same-slug"
    if isinstance(size, bool) or not isinstance(size, (int, float)) \
            or not math.isfinite(size) or size < 1:
        return _fail(f"size {size!r} is not a tradeable count "
                     f"(must be >= 1)")
    t = pair["kalshi_ticker"]
    reasons = []
    if books is not None:
        k = books.get("kalshi") or {}
        py = books.get("pmus_yes") or {}
        # Same-slug: ignore any injected no-leg book — there is no
        # separate no-leg market, and its prices must stay None so
        # edge_a stays -inf and direction A can never be picked.
        pn = {} if same_no else (books.get("pmus_no") or {})
        yb_k, ya_k = k.get("yes_bid"), k.get("yes_ask")
        yb_sz, ya_sz = k.get("yes_bid_size"), k.get("yes_ask_size")
        bid_p, ask_p = py.get("bid"), py.get("ask")
        bsz_p, asz_p = py.get("bid_size"), py.get("ask_size")
        bid_no, ask_no = pn.get("bid"), pn.get("ask")
        bsz_no, asz_no = pn.get("bid_size"), pn.get("ask_size")
    else:
        try:
            yb_k, ya_k, yb_sz, ya_sz = kalshi.top_of_book(kalshi.client(), t)
        except (Exception, SystemExit) as e:
            return _fail(f"kalshi book read failed for {t}: "
                         f"{type(e).__name__}: {e}")
        try:
            bid_p, ask_p, bsz_p, asz_p = pmus.bbo(pair["pmus_yes_slug"])
        except (Exception, SystemExit) as e:
            return _fail(f"pmus bbo read failed: {type(e).__name__}: {e}")
        if same_no:
            # No separate no-leg market; direction A is refused
            # below (PMUS NO buys unsupported), so the no-leg
            # prices stay None and direction B is judged alone.
            bid_no, ask_no, bsz_no, asz_no = None, None, None, None
        else:
            no_slug = pair["pmus_no_slug"]
            try:
                bid_no, ask_no, bsz_no, asz_no = pmus.bbo(no_slug)
            except (Exception, SystemExit) as e:
                return _fail(f"pmus no-leg bbo read failed: "
                             f"{type(e).__name__}: {e}")

    # Sanitize with the module-level _px/_sz: only finite numbers
    # in (0, 100) are prices; only finite numbers >= 0 are sizes.
    # Anything else (None, NaN, a string from a malformed book,
    # yb_k == 100) becomes None, so the direction fails quotability
    # instead of feeding fee math a nonsense price or raising
    # TypeError mid-computation.
    yb_k, ya_k = _px(yb_k), _px(ya_k)
    bid_p, ask_p = _px(bid_p), _px(ask_p)
    bid_no, ask_no = _px(bid_no), _px(ask_no)
    yb_sz, ya_sz = _sz(yb_sz), _sz(ya_sz)
    bsz_p, asz_p = _sz(bsz_p), _sz(asz_p)
    bsz_no, asz_no = _sz(bsz_no), _sz(asz_no)

    # Per-direction quotability: price present AND contra depth >= size.
    # Kalshi YES-ask depth is the size behind the best NO bid (ya_sz
    # from top_of_book); Kalshi NO-ask depth is the YES-bid size.
    def _depth_ok(depth):
        return depth is not None and depth >= size

    def _contra_ok(px, sz, label):
        """One contra-leg check: executable price present AND depth
        at size. Returns (ok, reason)."""
        if px is None:
            return False, f"{label}: no executable price"
        if not _depth_ok(sz):
            return False, (f"{label}: depth {sz} < {size} "
                           f"(or unknown)")
        return True, ""

    dir_a_ok, dir_b_ok = True, True
    if same_no:
        # Direction A needs a PMUS NO buy (unsupported — see module
        # docstring). The no-leg prices stay None, so edge_a stays
        # -inf and plan_legs can never pick A.
        dir_a_ok = False
        reasons.append("dir A: same-slug NO — PMUS NO buys "
                       "unsupported; direction B only")
    else:
        for _ok, _why in (
                _contra_ok(ya_k, ya_sz, "dir A: Kalshi YES ask"),
                _contra_ok(ask_no, asz_no, "dir A: PMUS no-leg ask")):
            if not _ok:
                dir_a_ok = False
                reasons.append(_why)
    for _ok, _why in (
            _contra_ok(ask_p, asz_p, "dir B: PMUS yes-leg ask"),
            _contra_ok(yb_k, yb_sz, "dir B: Kalshi NO ask")):
        if not _ok:
            dir_b_ok = False
            reasons.append(_why)
    if bid_no is None and dir_a_ok:
        # Dir A unwinds by selling the no-leg back; a one-sided
        # no-leg book now means a guaranteed unwind problem later.
        # The unwind must also exit at SIZE: a 1x bid cannot unwind
        # a 10x leg (PMUS has no cancel command, so the remainder
        # would rest GTC unhedged). shares() maps <= 0 to None, so
        # None here means unknown or zero — both fail closed.
        dir_a_ok = False
        reasons.append("dir A: PMUS no-leg book one-sided — leg 1 "
                       "would be unwindable")
    if bid_no is not None and not _depth_ok(bsz_no) and dir_a_ok:
        dir_a_ok = False
        reasons.append(f"dir A: PMUS no-leg bid depth {bsz_no} < {size} "
                       f"— leg 1 would be unwindable at size")
    if bid_p is None and dir_b_ok:
        dir_b_ok = False
        reasons.append("dir B: PMUS yes-leg book one-sided — leg 1 "
                       "would be unwindable")
    if bid_p is not None and not _depth_ok(bsz_p) and dir_b_ok:
        dir_b_ok = False
        reasons.append(f"dir B: PMUS yes-leg bid depth {bsz_p} < {size} "
                       f"— leg 1 would be unwindable at size")

    # Edge math (same as pmus_pairs.check_pair), per contract.
    # Kalshi fee is per-order ceil'd, amortized over `size`.
    edge_a = float("-inf")
    fee_a = 0.0
    if ya_k is not None and ask_no is not None:
        kfee_a = kalshi.taker_fee_cents(size, ya_k) / size
        fee_a = kfee_a + pmus_fee_cents(ask_no / 100, when)
        edge_a = round(100 - (ya_k + ask_no) - fee_a, 2)
    edge_b = float("-inf")
    fee_b = 0.0
    if ask_p is not None and yb_k is not None:
        no_k_ask = 100 - yb_k
        fee_b = (pmus_fee_cents(ask_p / 100, when)
                 + kalshi.taker_fee_cents(size, no_k_ask) / size)
        edge_b = round(100 - (ask_p + no_k_ask) - fee_b, 2)

    spreads = {}
    if yb_k is not None and ya_k is not None:
        spreads["kalshi"] = ya_k - yb_k
    if bid_p is not None and ask_p is not None:
        spreads["pmus_yes"] = ask_p - bid_p
    if bid_no is not None and ask_no is not None:
        spreads["pmus_no"] = ask_no - bid_no
    wide = {k: v for k, v in spreads.items() if v > MAX_SPREAD_WARN_C}

    quotable = dir_a_ok or dir_b_ok
    if quotable:
        reasons.append(f"quotable at {size}x via "
                       f"{'A' if dir_a_ok else ''}"
                       f"{' + B' if dir_a_ok and dir_b_ok else ''}"
                       f"{'B' if dir_b_ok and not dir_a_ok else ''}")
    return {
        "quotable": quotable, "reasons": reasons,
        "pair": pair["name"], "size": size,
        "yb_k": yb_k, "ya_k": ya_k, "yb_sz": yb_sz, "ya_sz": ya_sz,
        "bid_p": bid_p, "ask_p": ask_p, "bid_no": bid_no, "ask_no": ask_no,
        "bid_sz_p": bsz_p, "ask_sz_p": asz_p,
        "bid_sz_no": bsz_no, "ask_sz_no": asz_no,
        "dir_a_ok": dir_a_ok, "dir_b_ok": dir_b_ok,
        "edge_a": edge_a, "edge_b": edge_b,
        "fee_a": fee_a, "fee_b": fee_b,
        "spreads": spreads, "wide_spread": wide,
    }


def plan_legs(pair, edge, count, direction=None):
    """Pick direction and build concrete leg specs. Dies if no edge.

    Only directions quote_both() judged quotable at size are eligible:
    a direction whose edge is computable but whose depth failed is
    never planned. `direction` (from a FLAG record) forces that
    direction; otherwise the higher-edge quotable direction wins.
    """
    eligible = []
    # Defaults are False (fail closed): a quote dict that never
    # judged a direction quotable must not plan it. Edges must be
    # finite numbers — a NaN edge would poison max() and pick a
    # dead direction over a live one.
    def _edge_ok(e):
        return (isinstance(e, (int, float)) and not isinstance(e, bool)
                and math.isfinite(e) and e != float("-inf"))

    if edge.get("dir_a_ok", False) and _edge_ok(edge.get("edge_a")):
        eligible.append(("A", edge["edge_a"], edge["fee_a"]))
    if edge.get("dir_b_ok", False) and _edge_ok(edge.get("edge_b")):
        eligible.append(("B", edge["edge_b"], edge["fee_b"]))
    if not eligible:
        die("no quotable direction at size: " + "; ".join(
            edge.get("reasons", ["unknown"])))
    if direction is not None:
        pick = [e for e in eligible if e[0] == direction]
        if not pick:
            die(f"FLAG direction {direction} is not quotable at size")
        direction, edge_c, fee_c = pick[0]
    else:
        direction, edge_c, fee_c = max(eligible, key=lambda e: e[1])
    if direction == "A":
        if edge["bid_no"] is None or edge["ask_no"] is None:
            # Leg 1 buys no_slug; the unwind sells it back. One-sided
            # now = guaranteed problems later.
            die("pmus no-leg book one-sided -- leg 1 would be unwindable")
        if edge["ya_k"] is None:
            die("kalshi book one-sided")
        kalshi_leg = {"venue": "kalshi", "ticker": pair["kalshi_ticker"],
                      "side": "yes", "action": "buy",
                      "price_c": edge["ya_k"]}
        pmus_leg = {"venue": "pmus", "slug": pair["pmus_no_slug"],
                    "action": "buy", "price_c": edge["ask_no"]}
    else:
        if edge["bid_p"] is None or edge["ask_p"] is None:
            die("pmus yes-leg book one-sided -- leg 1 would be unwindable")
        kalshi_leg = {"venue": "kalshi", "ticker": pair["kalshi_ticker"],
                      "side": "no", "action": "buy",
                      "price_c": 100 - edge["yb_k"]}
        pmus_leg = {"venue": "pmus", "slug": pair["pmus_yes_slug"],
                    "action": "buy", "price_c": edge["ask_p"]}
    premium = count * (kalshi_leg["price_c"] + pmus_leg["price_c"])
    return {"direction": direction, "edge_c": edge_c, "fee_c": fee_c,
            "kalshi_leg": kalshi_leg, "pmus_leg": pmus_leg,
            "premium_cents": premium}


def preflight(pair, plan, count, min_edge, check_thesis=True):
    """All checks that can run before any order. Dies on first failure.

    `check_thesis=False` skips the LIVE-ARMED gate: the dry-preflight
    retry inside execute_pair re-runs the kill-switch + edge checks
    on the fresh plan, but a dry/paper run must not newly require
    arming (cmd_pair already checked arming for real runs)."""
    if check_thesis:
        kalshi.check_thesis(THESIS)  # raises SystemExit if not LIVE-ARMED
    if kalshi.KILL_SWITCH.exists():
        die(f"kill switch engaged ({kalshi.KILL_SWITCH} exists) — no orders")
    # Negated comparison: a NaN edge (or NaN bar) fails CLOSED instead
    # of passing a `<` test that is False for NaN.
    if not (plan["edge_c"] >= min_edge):
        die(f"edge {plan['edge_c']}c < min-edge {min_edge}c "
            f"(dir {plan['direction']}) — market moved, aborting")
    if plan["premium_cents"] > MAX_PAIR_PREMIUM_CENTS:
        die(f"pair premium ${plan['premium_cents']/100:.2f} exceeds "
            f"${MAX_PAIR_PREMIUM_CENTS/100:.0f} sanity cap")
    if not (1 <= count <= 10):
        die(f"count {count} outside 1..10")


def pmus_position(slug):
    return pmus.positions_map().get(slug, 0.0)


def kalshi_position(c, ticker):
    pos = kalshi.position_for(c, ticker)
    # position_for returns YES-exposure-signed size; for a NO buy the
    # exposure delta sign differs — here we only need the magnitude
    # delta, computed by the caller per side.
    return kalshi._pos_size(pos) if pos else 0.0


def _poll_fill(read_delta_fn, target, tries=8):
    """Poll a fill-delta read until it reports >= target - 0.01 shares
    or tries run out (1s apart). Returns (filled, None) -- which may be
    a partial fill on timeout -- or (None, reason) if reads failed.
    Waiting for the full target (not just >= 0.5) avoids scaling leg 2
    to the first partial slice of a multi-fill order."""
    import time as _t
    last = 0.0
    for i in range(tries):
        val, err = _read_or_abort("fill poll", read_delta_fn)
        if err:
            return None, err
        last = val
        if val >= target - 0.01:
            break
        _t.sleep(1)
    return last, None


def _live_note_fields(pair, plan, count, outcome, live, extra=None,
                      fee_count=None, extra_fees_c=0.0,
                      executed_count=None, *, run_id):
    """Structured fields for a live-journal note row (price, size,
    fees per leg, net edge at execution), mirrored into the shared
    live journal (results/live_trades.jsonl, existing schema) as a
    kind="note" row. Note rows are ignored by the P&L reconstruction
    in live_trade.py (only kind="order"/"close_pnl" move lots), so
    pair-level rows can never corrupt the Kalshi book — venue order
    rows stay in their own journals.

    Two counts, kept apart on purpose:
    - `fee_count` is the contract count the per-order Kalshi fee
      was ceil'd on (the FILLED leg count on partial fills, not
      the requested count — Kalshi charges on filled contracts).
      It sets the per-pair fee/edge basis: `fees_c_per_pair` and
      `net_edge_c` on one row always describe the same quantity.
      A fee_count below 1 logs a 0.0 Kalshi fee instead of
      dividing by zero.
    - `executed_count` is the contracts actually executed, and is
      the ONLY basis for `fees_c_total`: per-pair fees x
      executed_count, plus extra_fees_c (0.0 when nothing
      executed). It defaults to the fee_count basis (the filled
      count) — callers MUST pass 0 for rows where nothing
      executed (planned / dry-run-ok / abort / manual), or the
      row would claim full-fill fees for zero fills.
    `net_edge_c` is recomputed at the logged fee_count whenever it
    differs from the requested count, so the edge and the fees on
    the same row always describe the same fill (the plan edge was
    computed at the requested count). `fee_count` and
    `executed_count` are both logged on the row so the basis is
    auditable.
    `extra_fees_c` records fees paid beyond the per-pair figure —
    the leg-1 PMUS buy fees on unwound shares plus the unwind sell
    fees — so unwound trades never hide fees paid.
    `run_id` is the per-attempt nonce (execute_pair mints one per
    call, required — there is no process-wide fallback).
    Fees use today's regime (the live trade date)."""
    kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
    fc = fee_count if fee_count is not None else count
    if not isinstance(fc, (int, float)) or isinstance(fc, bool) or fc < 1:
        k_fee = 0.0
        fc_paid = 0
    else:
        k_fee = kalshi.taker_fee_cents(fc, kl["price_c"]) / fc
        fc_paid = fc
    p_fee = pmus_fee_cents(pl["price_c"] / 100)
    if isinstance(fc, (int, float)) and not isinstance(fc, bool) \
            and fc >= 1 and fc != count:
        edge_c = round(100 - (kl["price_c"] + pl["price_c"])
                       - (k_fee + p_fee), 2)
    else:
        edge_c = plan["edge_c"]
    executed = executed_count if executed_count is not None else fc_paid
    fees_total = round((k_fee + p_fee) * executed + extra_fees_c, 2)
    row = {
        "pair_id": f"{pair['name']}|dir{plan['direction']}|{count}x"
                   f"|{run_id}",
        "pair": pair["name"], "direction": plan["direction"],
        "outcome": outcome,
        "kalshi_leg": {"ticker": kl["ticker"], "side": kl["side"],
                       "action": kl["action"], "price_c": kl["price_c"],
                       "fee_c_per_contract": round(k_fee, 2)},
        "pmus_leg": {"slug": pl["slug"], "action": pl["action"],
                     "price_c": pl["price_c"],
                     "fee_c_per_share": p_fee},
        "count": count, "fee_count": fc, "executed_count": executed,
        "net_edge_c": edge_c,
        "fees_c_per_pair": round(k_fee + p_fee, 2),
        "extra_fees_c": round(extra_fees_c, 2),
        "fees_c_total": fees_total,
        "note": (f"pair {pair['name']} dir {plan['direction']} {count}x: "
                 f"{outcome}; K {kl['ticker']} {kl['side']} "
                 f"@{kl['price_c']}c + P {pl['slug']} "
                 f"@{pl['price_c']}c; fees {k_fee:.2f}+{p_fee}c; "
                 f"net edge {edge_c}c"),
    }
    if extra:
        row.update(extra)
    # Mirror into the shared live journal as a kind="note" row.
    # One literal: the event can never clobber the lot-safety
    # fields (only kind="order"/"close_pnl" move lots in
    # live_trade.py's reconstruction; these rows are kind="note").
    note_row = {**row,
                "ts": datetime.now(timezone.utc).isoformat(),
                "kind": "note", "thesis": THESIS,
                "env": "prod" if live else "paper"}
    if "note" not in note_row:
        note_row["note"] = (f"pair {note_row.get('pair_id', '?')}: "
                            f"{note_row.get('outcome', '?')}")
    LIVE_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with open(LIVE_JOURNAL, "a") as f:
        f.write(json.dumps(note_row) + "\n")
    return row


def _retry_edge_now(leg1_price_c, leg2_price_c, leg2_count, when=None):
    """Recomputed net edge (per pair) for a leg-2 retry at a fresh
    price, holding the filled leg-1 price fixed. Same direction, same
    legs — only the leg-2 executable price moves. Leg 1 is the PMUS
    leg, leg 2 the Kalshi leg, in both directions. `when` selects the
    PMUS fee regime (fixture date on replays, today live)."""
    k_fee = kalshi.taker_fee_cents(leg2_count, leg2_price_c) / leg2_count
    p_fee = pmus_fee_cents(leg1_price_c / 100, when)
    return round(100 - (leg1_price_c + leg2_price_c) - (k_fee + p_fee), 2)


def _fresh_kalshi_leg2(c, ticker, direction, leg2_count, leg1_price_c,
                       when=None):
    """Fresh Kalshi leg-2 price + recomputed pair edge for a leg-2
    retry, used by execute_pair (and unit-tested directly in the
    selftest with a fake top_of_book).

    Reads top_of_book directly on the existing client — NO PMUS
    reads while holding unhedged leg-1 exposure (a PMUS outage must
    not veto a Kalshi hedge). Gates ONLY on the Kalshi leg in
    `direction` (contra price present AND contra depth >=
    leg2_count): leg 1 already filled, so the PMUS entry depth is
    not re-required. Every value is sanitized with the module-level
    _px/_sz before ANY arithmetic: a NaN, non-numeric, boolean, or
    out-of-bounds price/depth, a leg2_count < 1, or a read failure
    returns (None, None) — this helper NEVER raises, so it cannot
    kill the process mid-retry and strand an unhedged leg 1.
    Returns (price_c, edge_c), or (None, None) when the Kalshi leg
    is not retryable at size.
    """
    # leg1_price_c is the fixed input to the edge recompute: a
    # None/NaN/bool/string here would raise inside _retry_edge_now
    # while leg 1 is open, breaking the NEVER-raises contract.
    leg1_price_c = _px(leg1_price_c)
    if leg1_price_c is None:
        return None, None
    if not isinstance(leg2_count, (int, float)) \
            or isinstance(leg2_count, bool) \
            or not math.isfinite(leg2_count) or leg2_count < 1:
        return None, None
    try:
        yb, ya, yb_sz, ya_sz = kalshi.top_of_book(c, ticker)
    except (Exception, SystemExit):
        return None, None
    if direction == "A":
        px, depth = _px(ya), _sz(ya_sz)
    else:
        # _px rejects non-numbers/bools/NaN/out-of-bounds first, so
        # 100 - yb can never see a bad value; for yb in (0, 100)
        # the NO ask 100 - yb is already in (0, 100).
        yb_c = _px(yb)
        px = (100 - yb_c) if yb_c is not None else None
        depth = _sz(yb_sz)
    if px is None or depth is None or depth < leg2_count:
        return None, None
    return px, _retry_edge_now(leg1_price_c, px, leg2_count, when=when)


def execute_pair(pair, plan, count, live, direction=None,
                 min_edge=DEFAULT_MIN_EDGE_C):
    """Atomic pair execution with leg-risk unwind.

    Returns (ok, status): ok True only on a hedged fill
    ("complete", "complete-after-unwind") or a clean dry run
    ("dry-run-ok"); ok False on a clean abort ("aborted") or when a
    human must intervene ("manual", never auto-retried). The tuple
    contract is deliberate: a bare truthy "manual" string would let
    a caller mistake an unhedged failure for a fill — callers must
    unpack and check ok.

    `min_edge` is the FULL entry bar: the dry-preflight retry
    re-plans at min_edge, never at the 2c leg-2 concession — the
    concession applies only once leg 1 is filled.

    Invariants:
    - Never place leg 2 unless leg 1's fill is VERIFIED (polled, not a
      single read that could catch settlement lag).
    - A placement exception (vs a clean pre-placement refusal) is
      AMBIGUOUS: resolve via positions before deciding nothing placed.
    - Never leave a placed-but-unverifiable leg without a loud manual
      flag. Every network read is guarded.
    - Refusal re-attempt (Nov 4 rule): a clean refusal is re-attempted
      ONCE at the fresh executable price iff the recomputed net edge
      still clears the bar — min_edge before any capital commits,
      RETRY_MIN_EDGE_C (2c) once leg 1 is filled; otherwise halt
      with a journal note. Pre-placement refusals re-run the dry
      preflight on a fresh plan in the SAME direction (a FLAG-forced
      direction is never flipped on retry); a leg-2 refusal retries
      at the fresh leg-2 price in the SAME direction, then unwinds
      leg 1 if it fails.
    """
    kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
    c = kalshi.client()
    # One nonce per ATTEMPT (not per process): repeated
    # execute_pair calls in one process with the same
    # pair/direction/count must never collide on pair_id.
    run_id = uuid.uuid4().hex[:8]
    pid = (f"{pair['name']}|dir{plan['direction']}|{count}x|{run_id}")

    def _safe_journal(fn, *args, **kwargs):
        """Run a journal write that must never crash the trade path
        (abort / manual / any write after leg 1 has filled, and all
        post-fill terminal writes). A disk failure still warns
        loudly on stderr — a silently missing row on a live fill
        would be worse than the crash it replaces — but the outcome
        print and the (ok, status) return always happen. Pre-capital
        writes (plan / dry-preflight) deliberately do NOT use this:
        a broken audit trail before any capital commits fails loud
        instead of trading blind."""
        try:
            fn(*args, **kwargs)
        except OSError as e:
            print(f"WARNING: journal write failed "
                  f"({type(e).__name__}: {e}) — a live-trade row may "
                  f"be missing from the journal", file=sys.stderr)

    def abort(stage, reason):
        # Print FIRST, like manual(): a journal-write failure must
        # never suppress the outcome line.
        print(f"PAIR ABORTED [{stage}]: {reason}")
        _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
                                     "stage": stage, "reason": reason})
        # executed_count=0: aborts happen before any placement (or
        # with no fill), so no fees were paid on this attempt. The
        # per-pair fee/edge basis stays at the plan count, so the
        # row's fees_c_per_pair and net_edge_c still agree.
        _safe_journal(_live_note_fields, pair, plan, count,
                      f"aborted:{stage}", live, {"reason": reason},
                      executed_count=0, run_id=run_id)
        return False, "aborted"

    def manual(reason):
        # Print FIRST: a journal-write OSError must never suppress
        # the operator alert.
        print(f"MANUAL INTERVENTION REQUIRED: {reason}")
        _safe_journal(journal_pair, {"etype": "UNWIND_FAILED",
                                     "pair_id": pid, "reason": reason})
        # executed_count=0: a manual case is unverifiable by
        # definition, so no fee total is claimed — the pair journal
        # holds the ambiguity, not a made-up number.
        _safe_journal(_live_note_fields, pair, plan, count,
                      "MANUAL_INTERVENTION", live,
                      {"reason": reason}, executed_count=0,
                      run_id=run_id)
        return False, "manual"

    journal_pair({"etype": "plan", "pair_id": pid,
                  "pair": pair["name"], "direction": plan["direction"],
                  "edge_c": plan["edge_c"],
                  "kalshi_leg": kl, "pmus_leg": pl,
                  "live": live})
    _live_note_fields(pair, plan, count, "planned", live,
                      executed_count=0, run_id=run_id)

    # Dry preflight both legs: catches refusals before capital commits.
    # Runs in dry-run mode too (these are dry checks). On a clean
    # refusal, re-quote once and retry on a fresh plan iff the fresh
    # net edge still clears the FULL entry bar min_edge (Nov 4 rule;
    # the 2c concession applies only once leg 1 is filled).
    def _dry_preflight():
        ok, _ambig, reason = _attempt(
            "dry pmus leg",
            lambda: pmus.cmd_trade(pl["slug"], pl["action"], count,
                                   pl["price_c"], THESIS, False, True))
        if not ok:
            return False, "dry_pmus", reason
        ok, _ambig, reason = _attempt(
            "dry kalshi leg",
            lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
                                 count, kl["price_c"], THESIS, False, True))
        if not ok:
            return False, "dry_kalshi", reason
        return True, "", ""

    dry_ok, dry_stage, dry_reason = _dry_preflight()
    if not dry_ok:
        # Rule is "retry once, then halt": exactly one re-attempt,
        # in the SAME direction (a FLAG-forced direction is never
        # flipped; an unforced plan keeps the direction it picked),
        # at the FULL entry bar min_edge. The 2c concession applies
        # only once leg 1 is filled — before any capital commits
        # there is no legged exposure justifying a lower bar.
        # plan_legs is pure/local (no network, no AmbiguousOrder),
        # so it is called directly and a die() becomes a None replan
        # instead of a holder-closure dance.
        target_dir = direction or plan["direction"]
        q = quote_both(pair, count)
        replan = None
        if q["quotable"]:
            try:
                replan = plan_legs(pair, q, count,
                                   direction=target_dir)
            except SystemExit:
                replan = None
        fresh_edge = replan["edge_c"] if replan is not None else None
        # Negated comparison: a NaN edge fails CLOSED instead of
        # passing a `<` test that is False for NaN.
        if replan is None or not (replan["edge_c"] >= min_edge):
            journal_pair({"etype": "retry_declined", "pair_id": pid,
                          "stage": dry_stage, "reason": dry_reason,
                          "fresh_edge_c": fresh_edge,
                          "note": "re-quote edge below "
                                  f"{min_edge}c (or not quotable in "
                                  f"dir {target_dir}) — halting, no "
                                  "re-attempt"})
            return abort(dry_stage,
                         f"{dry_reason}; re-quote edge {fresh_edge}c "
                         f"< {min_edge}c in dir {target_dir}, "
                         f"not retried")
        # Re-run the gates on the fresh plan (kill switch always;
        # thesis only on live runs — a dry/paper run must not newly
        # require arming), then re-run the dry preflight once.
        ok_chk, _a_chk, reason_chk = _attempt(
            "recheck",
            lambda: preflight(pair, replan, count, min_edge,
                              check_thesis=live))
        if not ok_chk:
            return abort(dry_stage,
                         f"{dry_reason}; re-check failed: {reason_chk}")
        plan = replan
        kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
        if q.get("wide_spread"):
            journal_pair({"etype": "note", "pair_id": pid,
                          "note": "retry re-quote wide spread warning: "
                                  f"{q['wide_spread']}"})
        journal_pair({"etype": "retry", "pair_id": pid,
                      "stage": dry_stage, "reason": dry_reason,
                      "fresh_edge_c": plan["edge_c"],
                      "direction": plan["direction"],
                      "kalshi_leg": kl, "pmus_leg": pl,
                      "note": "re-attempting dry preflight at fresh "
                              "executable prices"})
        dry_ok, dry_stage, dry_reason = _dry_preflight()
    if not dry_ok:
        return abort(dry_stage, dry_reason + " (after 1 re-attempt)")
    if not live:
        print(f"DRY RUN (PAIR): {pair['name']} dir {plan['direction']} "
              f"edge {plan['edge_c']}c: "
              f"kalshi {kl['action']} {count}x {kl['ticker']} "
              f"{kl['side'].upper()} @ {kl['price_c']}c + "
              f"pmus {pl['action']} {count}x {pl['slug']} "
              f"@ {pl['price_c']}c")
        _live_note_fields(pair, plan, count, "dry-run-ok", live,
                          executed_count=0, run_id=run_id)
        return True, "dry-run-ok"

    # Unwind headroom: the unwind is a fresh order subject to the
    # day-loss kill. Require $2 of headroom before starting a pair.
    if pmus.day_realized_pnl_cents() <= -800:
        return abort("headroom",
                     "PMUS day realized <= -800c: no headroom for unwind")

    # Pre-reads before any capital commits: fewer round-trips while
    # holding unhedged leg-1 inventory, and a Kalshi read failure aborts
    # before leg 1 (no unwind needed).
    pmus_before, err = _read_or_abort(
        "pmus pre-read", lambda: pmus_position(pl["slug"]))
    if err:
        return abort("leg1_preread", err)
    k_before, err = _read_or_abort(
        "kalshi pre-read", lambda: kalshi_position(c, kl["ticker"]))
    if err:
        return abort("kalshi_preread", err)

    # ---- leg 1: PMUS (fail fast on the less-tested venue) ----
    ok, ambig, reason = _attempt(
        "pmus leg",
        lambda: pmus.cmd_trade(pl["slug"], pl["action"], count,
                               pl["price_c"], THESIS, True, True,
                               verify_fill=False))
    if not ok and not ambig:
        return abort("leg1", reason)
    # ok or ambiguous: resolve via polled positions (tolerates lag).
    pmus_filled, err = _poll_fill(
        lambda: pmus_position(pl["slug"]) - pmus_before, count)
    if err:
        return manual(f"leg 1 {'placed' if ok else 'ambiguous'} but fill "
                      f"unverifiable: {err}")
    if ambig and pmus_filled < 0.5:
        # Ambiguous placement with nothing filled: the order may still
        # be resting GTC unfilled (positions only show fills). Not safe
        # to abort silently.
        return manual(f"leg 1 ambiguous ({reason}) with 0 fill: order may "
                      f"be resting GTC unfilled -- MANUAL CHECK REQUIRED")
    if ambig:
        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
                                     "note": f"leg 1 placement ambiguous "
                                             f"({reason}) but positions "
                                             f"show {pmus_filled:g} filled; "
                                             f"proceeding"})
    _safe_journal(journal_pair, {"etype": "leg1_fill", "pair_id": pid,
                                 "filled_qty": round(pmus_filled, 4)})

    # Scale leg 2 to the VERIFIED leg-1 fill. Never over-hedge.
    # Floor (not round): consistent with unwind_pmus; +1e-9 recovers
    # float dust.
    leg2_count = int(math.floor(pmus_filled + 1e-9))
    if leg2_count < 1:
        return manual(
            f"leg 1 filled ~{pmus_filled:g} < 1 share: the PMUS order may "
            f"be resting GTC unfilled (no PMUS cancel command exists) -- "
            f"leg 2 NOT placed")
    if leg2_count < count:
        # Partial fill: the unfilled (count - leg2_count) may be resting
        # GTC on PMUS, invisible to position limits. Loud warning.
        msg = (f"RESTING_REMAINDER?: leg 1 filled {leg2_count} of {count}; "
               f"the unfilled {count - leg2_count}x may be resting GTC on "
               f"{pl['slug']} and invisible to position limits -- verify "
               f"and cancel manually")
        print(msg)
        _safe_journal(journal_pair, {"etype": "leg2_scaled",
                                     "pair_id": pid,
                                     "from": count, "to": leg2_count,
                                     "note": msg})

    # ---- leg 2: Kalshi ----
    def _place_leg2(price_c):
        return _attempt(
            "kalshi leg",
            lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
                                 leg2_count, price_c, THESIS, True, True))

    ok2, ambig2, reason2 = _place_leg2(kl["price_c"])
    if not ok2 and not ambig2:
        # Clean refusal of leg 2 with leg 1 filled (Nov 4 rule):
        # retry ONCE at the fresh Kalshi leg-2 price in the SAME
        # direction, gated by _fresh_kalshi_leg2 on the Kalshi leg
        # alone (price + depth at size) and the recomputed pair edge
        # (filled leg-1 price + fresh leg-2 price + fees) still
        # clearing RETRY_MIN_EDGE_C. The fresh quote is a direct
        # Kalshi top-of-book read — no PMUS calls while holding
        # unhedged leg-1 exposure (a PMUS outage must not veto a
        # Kalshi hedge). Otherwise fall through to the unified
        # completion, which unwinds leg 1.
        fresh_px, edge_now = _fresh_kalshi_leg2(
            c, kl["ticker"], plan["direction"], leg2_count,
            pl["price_c"])
        if edge_now is not None and edge_now >= RETRY_MIN_EDGE_C:
            _safe_journal(journal_pair, {"etype": "retry", "pair_id": pid,
                                         "stage": "leg2", "reason": reason2,
                                         "fresh_price_c": fresh_px,
                                         "fresh_edge_c": edge_now,
                                         "note": "leg-2 refusal: "
                                                 "re-attempting once at the "
                                                 "fresh executable price"})
            kl = dict(kl, price_c=fresh_px)
            plan = dict(plan, kalshi_leg=kl, edge_c=edge_now)
            ok2, ambig2, reason2 = _place_leg2(fresh_px)
        else:
            _safe_journal(journal_pair, {"etype": "retry_declined",
                                         "pair_id": pid, "stage": "leg2",
                                         "reason": reason2,
                                         "fresh_edge_c": edge_now,
                                         "note": "leg-2 refusal: no retryable "
                                                 "Kalshi leg-2 price/depth at "
                                                 "size, or fresh edge below "
                                                 f"{RETRY_MIN_EDGE_C}c — "
                                                 "unwinding leg 1"})
    _safe_journal(journal_pair, {"etype": "leg2", "pair_id": pid,
                                 "venue": "kalshi",
                                 "ok": ok2, "ambiguous": ambig2,
                                 "reason": reason2})
    # Unified completion: whatever happened on leg 2 (clean, refused,
    # ambiguous), verify what Kalshi actually shows via poll, then tidy
    # any unhedged PMUS excess. End state is fully hedged, fully unwound,
    # or manual -- never silently half-done.
    def k_delta():
        ka = kalshi_position(c, kl["ticker"])
        return (ka - k_before) if kl["side"] == "yes" else (k_before - ka)

    # For a clean refusal there is nothing to wait for; target 0 returns
    # on the first readable poll.
    signed, err = _poll_fill(k_delta, leg2_count if (ok2 or ambig2) else 0.0)
    if err:
        return manual(f"leg 2 fill unverifiable ({reason2}): {err}")
    if ambig2 and signed >= leg2_count - 0.01:
        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
                                     "note": f"leg 2 placement ambiguous "
                                             f"({reason2}) but positions "
                                             f"show {signed:g} filled; pair "
                                             f"stands"})
    # Re-read PMUS fresh: a GTC remainder may have filled during leg 2,
    # so never unwind a stale quantity.
    pmus_now, err = _read_or_abort(
        "pmus re-read", lambda: pmus_position(pl["slug"]))
    if err:
        return manual(f"pmus re-read failed after leg 2: {err}")
    excess = (pmus_now - pmus_before) - signed
    # Resting-remainder flag: if leg 1 filled fewer than intended, the
    # unfilled shares may be resting GTC on PMUS (invisible to position
    # limits), even when the executed pair itself is hedged.
    resting_risk = (pmus_now - pmus_before) < count - 0.01
    if resting_risk:
        msg = (f"RESTING_REMAINDER?: leg 1 filled "
               f"{pmus_now - pmus_before:g} of {count}x; the unfilled "
               f"shares may be resting GTC on {pl['slug']} -- verify and "
               f"cancel manually")
        print(msg)
        _safe_journal(journal_pair, {"etype": "resting_remainder_risk",
                                     "pair_id": pid, "note": msg})
    # Note: kalshi.place() auto-cancels resting marketable orders, so a
    # shortfall normally means partial fill (remainder canceled). If the
    # auto-cancel failed, a Kalshi remainder may be resting; the journal
    # flags it for verification.
    if signed < leg2_count - 0.01:
        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
                                     "note": f"kalshi leg filled {signed:g} "
                                             f"of {leg2_count}; place() "
                                             f"auto-cancels resting orders -- "
                                             f"verify no Kalshi remainder is "
                                             f"live"})
    if excess <= -0.5:
        # Kalshi shows more fill than PMUS: lag, concurrent change, or
        # sign error. Do not declare complete with unhedged Kalshi.
        return manual(f"negative PMUS excess {excess:g}: kalshi filled "
                      f"{signed:g} but PMUS shows "
                      f"{pmus_now - pmus_before:g} -- investigate")
    if excess < 0.5:
        # Fully hedged (within rounding) OR leg 2 failed with a
        # sub-whole-share leg-1 fill (signed < 0.5 with excess < 0.5
        # means the PMUS fill itself is < 1.0 share — fractional
        # dust, not unwindable as whole-share orders). Branch the
        # outcome on signed: the leg-2-failed case must journal an
        # abort, never "complete" — and must not claim "leg 1
        # unwound" when no unwind ran. A non-zero fractional fill
        # IS unhedged exposure with PMUS buy fees paid, so it is
        # logged as a partial fill (never "no-fill") with its
        # residual note and pmus_excess.
        if signed < 0.5:
            outcome = ("aborted:leg2-failed-partial-fill"
                       if excess >= 0.01
                       else "aborted:leg2-failed-no-fill")
            # Print FIRST, like manual(): the outcome line must
            # appear even if a journal write fails oddly.
            print(f"PAIR ABORTED: leg 2 failed, leg-1 fill {excess:g}x "
                  f"(< 1 share, not unwindable); 0x hedged")
            _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
                                         "stage": "leg2",
                                         "reason": f"leg 2 failed; leg-1 "
                                                   f"fill {excess:g}x (< 1 "
                                                   f"share, not unwindable "
                                                   f"as whole shares)",
                                         "pmus_excess": round(excess, 4)})
            if excess >= 0.01:
                _safe_journal(journal_pair, {"etype": "note",
                                             "pair_id": pid,
                                             "note": f"fractional residual "
                                                     f"{excess:g}x unhedged "
                                                     f"(< 1 share, "
                                                     f"no action)"})
            _safe_journal(_live_note_fields, pair, plan, count, outcome,
                          live, executed_count=0, run_id=run_id,
                          extra_fees_c=pmus_fee_cents(
                              pl["price_c"] / 100) * excess)
            return False, "aborted"
        # Fractional dust < 0.5 share is not unwindable (orders are
        # whole shares); noted, not acted on.
        print(f"PAIR COMPLETE: {pid} ({signed:g}x hedged)")
        if excess >= 0.01:
            _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
                                         "note": f"fractional residual "
                                                 f"{excess:g}x unhedged "
                                                 f"(< 1 share, no action)"})
        # Post-fill terminal writes use _safe_journal (never crash
        # the return after fills, but warn loudly on failure).
        _safe_journal(journal_pair, {"etype": "complete",
                                     "pair_id": pid,
                                     "leg2_count": leg2_count,
                                     "leg2_filled": round(signed, 4),
                                     "pmus_excess": round(excess, 4)})
        _safe_journal(_live_note_fields, pair, plan, count, "complete",
                      live,
                      {"leg2_filled": round(signed, 4),
                       "hedged_qty": round(signed, 4)},
                      fee_count=max(1, int(math.floor(signed + 1e-9))),
                      run_id=run_id)
        return True, "complete"
    # Unwind the unhedged PMUS excess (keeps the hedged `signed` shares).
    # Floor, not round, everywhere: banker's rounding (round(2.5) == 2)
    # would under-count a fill and misstate the fee basis.
    uw_ok, uw_reason, uw_px, uw_qty = unwind_pmus(pl["slug"], excess)
    _safe_journal(journal_pair,
                  {"etype": "unwind_done" if uw_ok else "UNWIND_FAILED",
                   "pair_id": pid, "ok": uw_ok, "reason": uw_reason,
                   "unwound_qty": uw_qty if uw_ok else 0})
    if not uw_ok:
        return manual(f"unhedged {excess:g}x on {pl['slug']}: {uw_reason}")
    # Fees actually paid on the unwound part: the leg-1 PMUS buy fees
    # on the excess shares (the per-pair figure covers only the
    # hedged pairs) plus the unwind sell fees. Recorded on every
    # post-unwind note so unwound trades never hide fees paid.
    _uw_fees = (pmus_fee_cents(pl["price_c"] / 100) * excess
                + pmus_fee_cents(uw_px / 100) * uw_qty)
    # Branch on signed AFTER the unwind: a successful unwind with
    # 0x hedged (leg 2 failed entirely) is an abort, not a
    # "complete-after-unwind" — the pair never hedged.
    if signed < 0.5:
        print("PAIR ABORTED: leg 2 failed, leg 1 unwound; 0x hedged")
        _safe_journal(journal_pair, {"etype": "abort", "pair_id": pid,
                                     "stage": "leg2",
                                     "reason": "leg 2 failed; leg 1 "
                                               "unwound, 0x hedged",
                                     "pmus_excess": round(excess, 4)})
        _safe_journal(_live_note_fields, pair, plan, count,
                      "aborted:leg2-failed-unwound", live,
                      {"unwound_qty": uw_qty,
                       "unwind_price_c": uw_px},
                      executed_count=0, run_id=run_id,
                      extra_fees_c=_uw_fees)
        return False, "aborted"
    # The unwind sells whole shares only: a fractional remainder
    # (excess - unwound_qty) stays unhedged as dust — logged, and
    # the print names the whole shares actually unwound.
    print(f"PAIR TIDY: unwound {uw_qty}x PMUS excess, "
          f"{signed:g}x remain hedged")
    _residual = excess - uw_qty
    if _residual >= 0.01:
        _safe_journal(journal_pair, {"etype": "note", "pair_id": pid,
                                     "note": f"fractional residual "
                                             f"{_residual:g}x unhedged "
                                             f"after unwind (< 1 share, "
                                             f"no action)"})
    _safe_journal(_live_note_fields, pair, plan, count,
                  "complete-after-unwind", live,
                  {"leg2_filled": round(signed, 4),
                   "unwound_qty": uw_qty,
                   "unwind_price_c": uw_px},
                  fee_count=max(1, int(math.floor(signed + 1e-9))),
                  run_id=run_id, extra_fees_c=_uw_fees)
    return True, "complete-after-unwind"


def unwind_pmus(slug, filled_qty):
    """Sell the filled PMUS qty back into the bid, marketable.

    Returns (ok, reason, px, qty): (True, ...) only when the unwind
    verifiably reduced the position by the full qty — px/qty are the
    unwind price and whole-share qty, so the caller can journal the
    unwind's fees. px is the OBSERVED bid at unwind time — the
    expected execution price (the order itself is limited 1c under
    it, so the fill takes the best available price, normally the
    bid); returning the limit price would misstate the journaled
    unwind price and its price-dependent fee by a tick. (For an
    unwind larger than the top-of-book bid size the fill may sweep
    toward the limit, so px is an estimate, not a receipt.) Returns
    (False, reason, None, 0) otherwise: partial unwinds,
    unverifiable unwinds, and refusals all need eyes, never a
    silent ok.
    """
    # Floor, not round: never attempt to sell more than held (an
    # over-size unwind would be rejected, leaving the leg open).
    # The +1e-9 recovers float dust (4.9999999999 -> 5).
    qty = int(math.floor(filled_qty + 1e-9))
    if qty < 1:
        return False, (f"filled qty ~{filled_qty:g} < 1 share: the leg-1 "
                       f"order may be resting GTC unfilled (no PMUS cancel "
                       f"command exists) -- MANUAL CHECK REQUIRED"), None, 0
    pos_before, err = _read_or_abort(
        "unwind pre-read", lambda: pmus_position(slug))
    if err:
        return False, f"cannot verify position before unwind: {err}", None, 0
    try:
        bid, _, _, _ = pmus.bbo(slug)
    except (Exception, SystemExit) as e:
        return False, f"bbo read failed: {type(e).__name__}: {e}", None, 0
    if bid is None:
        return False, "no PMUS bid -- cannot unwind cleanly", None, 0
    # Limit 1c under the observed bid: tolerates a 1-tick adverse move
    # between our read and the venue's marketability check. Execution
    # still takes the best available price; max(1, ...) keeps the price
    # valid if the bid is 1c.
    px = max(1, bid - 1)
    ok, ambig, reason = _attempt(
        "pmus unwind",
        lambda: pmus.cmd_trade(slug, "sell", qty, px, THESIS, True, True,
                               verify_fill=False, strict_size=False))
    if not ok and not ambig:
        return False, reason, None, 0
    # Verify the unwind actually reduced the position (also resolves
    # ambiguity). Poll: an ambiguous unwind skips cmd_trade's sleep.
    # A partial unwind is a failure: the remainder may be resting GTC.
    reduced, err = _poll_fill(
        lambda: pos_before - pmus_position(slug), qty)
    if err:
        return False, (f"unwind {'placed' if ok else 'ambiguous'} but "
                       f"unverifiable: {err} -- MANUAL CHECK REQUIRED"), \
            None, 0
    if reduced < qty - 0.01:
        return False, (f"partial unwind: reduced {reduced:g} of {qty} -- "
                       f"remainder may be resting GTC, MANUAL CHECK "
                       f"REQUIRED"), None, 0
    # px returned is the observed bid (expected fill), not the
    # limit sent (bid - 1): the fill takes the best available price.
    return True, f"unwound {qty}x", bid, qty



def cmd_selftest(_a=None):
    """Synthetic checks of pair logic: no network, no orders."""
    fails = []

    def check(name, cond):
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    # The S-039-dependent checks below read the runtime dataset.
    # In a clean checkout without it, point S39_FILE at a minimal
    # fallback (Senate control DIVERGENT, matching the real
    # dataset's verdict) so the suite still runs; restored at the
    # end. The real file, when present, is used as-is.
    _old_s39_self = S39_FILE
    _s39_tmp = None
    if not S39_FILE.exists():
        import tempfile
        _s39_tmp = Path(tempfile.mkdtemp(prefix="pair_trade_s39_"))
        (_s39_tmp / "s39.json").write_text(json.dumps({
            "pairs": [{"kalshi_ticker": "CONTROLS-2026-D",
                       "verdict": "DIVERGENT",
                       "divergence": "fallback (selftest fallback "
                                     "dataset)"}]}))
        globals()["S39_FILE"] = _s39_tmp / "s39.json"

    # direction mapping
    pair = {"name": "TEST", "kalshi_ticker": "KX",
            "pmus_yes_slug": "py", "pmus_no_slug": "pn"}
    edge = {"yb_k": 40, "ya_k": 42, "yb_sz": 100, "ya_sz": 100,
            "bid_p": 55, "ask_p": 57, "bid_no": 43, "ask_no": 44,
            "edge_a": 8.0, "edge_b": 3.0, "fee_a": 2, "fee_b": 2,
            "dir_a_ok": True, "dir_b_ok": True}
    plan = plan_legs(pair, edge, 5)
    check("dir A chosen on higher edge", plan["direction"] == "A")
    check("A: kalshi buys YES @ ask",
          plan["kalshi_leg"] == {"venue": "kalshi", "ticker": "KX",
                                 "side": "yes", "action": "buy",
                                 "price_c": 42})
    check("A: pmus buys no_slug @ ask",
          plan["pmus_leg"] == {"venue": "pmus", "slug": "pn",
                               "action": "buy", "price_c": 44})
    edge2 = dict(edge, edge_a=2.0, edge_b=9.0)
    plan2 = plan_legs(pair, edge2, 5)
    check("dir B chosen on higher edge", plan2["direction"] == "B")
    check("B: kalshi buys NO @ 100-yes_bid",
          plan2["kalshi_leg"]["side"] == "no"
          and plan2["kalshi_leg"]["price_c"] == 60)
    check("B: pmus buys yes_slug @ ask",
          plan2["pmus_leg"]["slug"] == "py"
          and plan2["pmus_leg"]["price_c"] == 57)

    # _attempt catches die() as clean refusal
    def _die():
        die("synthetic refusal")
    ok, ambig, reason = _attempt("t", _die)
    check("_attempt catches SystemExit as clean",
          not ok and not ambig and "refused" in reason)
    ok2, ambig2, _ = _attempt("t", lambda: None)
    check("_attempt passes clean fn", ok2 and not ambig2)
    # _attempt marks unexpected exceptions ambiguous
    def _boom():
        raise RuntimeError("post-send timeout")
    ok3, ambig3, reason3 = _attempt("t", _boom)
    check("_attempt marks Exception ambiguous",
          not ok3 and ambig3 and "MAY HAVE PLACED" in reason3)
    # AmbiguousOrder is ambiguous
    def _amb():
        raise AmbiguousOrder("may have been received")
    ok4, ambig4, _ = _attempt("t", _amb)
    check("_attempt marks AmbiguousOrder ambiguous", not ok4 and ambig4)

    # unwind qty: floor (never exceed held), eps recovers float dust
    check("unwind qty floors 4.9 -> 4",
          int(math.floor(4.9 + 1e-9)) == 4)
    check("unwind qty recovers dust 4.9999999999 -> 5",
          int(math.floor(4.9999999999 + 1e-9)) == 5)
    check("leg2 floors 4.6 -> 4",
          int(math.floor(4.6 + 1e-9)) == 4)

    # ---- verify_pair ----
    equiv = {"name": "SYNTH", "kalshi_ticker": "KX-SYNTH",
             "pmus_yes_slug": "py", "pmus_no_slug": "pn",
             "status": "VERIFIED", "verified": "2026-11-21",
             "resolution": "Kalshi: X happens. PMUS: X happens. "
                           "Equivalent."}
    v = verify_pair(equiv)
    check("verify PASS on documented-equivalent record",
          v["verdict"] == "PASS")
    v_noeq = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                              "PMUS: X happens."))
    check("verify FAIL with no explicit equivalence verdict",
          v_noeq["verdict"] == "FAIL"
          and any("no explicit equivalence" in r
                  for r in v_noeq["reasons"]))
    v_div = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                             "PMUS: X happens. Divergent fallback."))
    check("verify FAIL when record states divergence",
          v_div["verdict"] == "FAIL")
    v_unver = verify_pair(dict(equiv, status="PROPOSED"))
    check("verify FAIL when status is not VERIFIED",
          v_unver["verdict"] == "FAIL")
    v_missing = verify_pair("no such pair at all")
    check("verify FAIL on unknown pair", v_missing["verdict"] == "FAIL")
    # Real registry pairs (read-only): Senate control was overturned
    # by S-039 (DIVERGENT on the actual contract text). The PASS case
    # is chosen DYNAMICALLY — the first registry pair whose ticker
    # the S-039 dataset never screened — so the selftest does not
    # break if the dataset later screens that pair DIVERGENT.
    v_sc = verify_pair("US Senate control 2026 — Democrats")
    check("verify FAIL on S-039-divergent Senate control pair",
          v_sc["verdict"] == "FAIL"
          and any("S-039" in r for r in v_sc["reasons"]))
    _s39map, _s39st = _load_s39()
    _unscreened = [r for r in _load_registry()
                   if r.get("status") == "VERIFIED"
                   and r.get("pmus_yes_slug") and r.get("pmus_no_slug")
                   and _s39st == "ok"
                   and (r.get("kalshi_ticker") or "").strip().upper()
                   not in _s39map]
    if _unscreened:
        check("verify PASS on a registry pair outside S-039",
              verify_pair(_unscreened[0])["verdict"] == "PASS")
    else:
        # Every registry pair screened (or the dataset unreadable):
        # the PASS case cannot be built from the registry, so the
        # check is skipped rather than failing the suite — the
        # synthetic PASS case above still covers the path.
        print("SKIP verify-PASS-on-unscreened: no unscreened "
              "registry pair")
    # Candidate-format record (kalshi_rules + pmus_description) with
    # an explicit equivalence resolution passes.
    cand = {"name": "CAND", "kalshi_ticker": "KX-CAND",
            "pmus_yes_slug": "py", "pmus_no_slug": "pn",
            "status": "VERIFIED", "verified": "2026-11-21",
            "kalshi_rules": "If X, Yes.",
            "pmus_description": "Settles Yes if X.",
            "resolution": "Kalshi: X. PMUS: X. Equivalent."}
    check("verify PASS on candidate-format record",
          verify_pair(cand)["verdict"] == "PASS")

    # ---- quote_both on the Oct 18 smoke-test fixture ----
    # Recorded books reproduce the recorded screen row exactly at
    # gross Oct-18 fees: dir A -6c, dir B -3c. Depth was not recorded,
    # so quotable is False on depth — the honest result for that day.
    q18 = quote_both(
        {"name": OCT18_FIXTURE_PAIR, "kalshi_ticker": "CONTROLS-2026-D",
         "pmus_yes_slug": "paccc-usse-midterms-2026-11-03-dem",
         "pmus_no_slug": "paccc-usse-midterms-2026-11-03-rep"},
        1, books=OCT18_FIXTURE_BOOKS, when=OCT18_FIXTURE_DATE)
    check("Oct 18 fixture dir A edge reproduces recorded -6c",
          q18["edge_a"] == -6)
    check("Oct 18 fixture dir B edge reproduces recorded -3c",
          q18["edge_b"] == -3)
    check("Oct 18 fixture not quotable (depth unrecorded)",
          not q18["quotable"]
          and any("depth" in r for r in q18["reasons"]))
    # The smoke fill is anchored to the RECORDED journal row, not to
    # the constant's own literals: the constant must match what
    # actually filled on Oct 18 (pmus_trades.jsonl line 1). A clean
    # checkout without that journal skips the check; blank lines are
    # skipped, never fatal.
    _smoke_file = (Path(__file__).parent / "results"
                   / "pmus_trades.jsonl")
    _smoke_rows = []
    if _smoke_file.exists():
        for _line in _smoke_file.read_text().splitlines():
            if _line.strip():
                _smoke_rows.append(json.loads(_line))
    if _smoke_rows:
        check("smoke fill matches recorded Oct 18 journal row",
              any(r.get("slug") == OCT18_SMOKE_FILL["slug"]
                  and r.get("count") == OCT18_SMOKE_FILL["count"]
                  and r.get("price_c") == OCT18_SMOKE_FILL["price_c"]
                  and r.get("thesis") == OCT18_SMOKE_FILL["thesis"]
                  for r in _smoke_rows))
    else:
        print("SKIP smoke-fill journal check: no pmus_trades.jsonl")

    # ---- quote_both depth + edge math on synthetic books ----
    # Synthetic dislocated books (labeled synthetic, depths stated):
    # Kalshi 50/52, PMUS yes 60/62, PMUS no 36/38, depth 10 each.
    # At net Nov-21 fees dir A = 100 - (52+38) - (2+1) = +7c.
    syn_books = {
        "kalshi": {"yes_bid": 50, "yes_ask": 52,
                   "yes_bid_size": 10, "yes_ask_size": 10},
        "pmus_yes": {"bid": 60, "ask": 62,
                     "bid_size": 10, "ask_size": 10},
        "pmus_no": {"bid": 36, "ask": 38,
                    "bid_size": 10, "ask_size": 10},
    }
    syn_pair = {"name": "SYNTH", "kalshi_ticker": "KX-SYNTH",
                "pmus_yes_slug": "py", "pmus_no_slug": "pn",
                "status": "VERIFIED", "verified": "2026-11-21",
                "resolution": "Kalshi: X. PMUS: X. Equivalent."}
    qsyn = quote_both(syn_pair, 1, books=syn_books,
                      when=date(2026, 11, 21))
    check("synthetic dir A edge +7c at net fees", qsyn["edge_a"] == 7.0)
    check("synthetic quotable at size 1", qsyn["quotable"])
    qthin = quote_both(syn_pair, 50, books=syn_books,
                       when=date(2026, 11, 21))
    check("quote FAILs when size exceeds contra depth",
          not qthin["quotable"])
    qnod = quote_both(syn_pair, 1, books={
        "kalshi": {"yes_bid": 50, "yes_ask": 52,
                   "yes_bid_size": 10, "yes_ask_size": None},
        "pmus_yes": {"bid": 60, "ask": 62,
                     "bid_size": 10, "ask_size": 10},
        "pmus_no": {"bid": 36, "ask": 38,
                    "bid_size": 10, "ask_size": 10},
    }, when=date(2026, 11, 21))
    check("unknown depth kills only its direction (A dead, B alive)",
          not qnod["dir_a_ok"] and qnod["dir_b_ok"] and qnod["quotable"])
    qnod2 = quote_both(syn_pair, 1, books={
        "kalshi": {"yes_bid": 50, "yes_ask": 52,
                   "yes_bid_size": 10, "yes_ask_size": None},
        "pmus_yes": {"bid": 60, "ask": 62,
                     "bid_size": 10, "ask_size": None},
        "pmus_no": {"bid": 36, "ask": 38,
                    "bid_size": 10, "ask_size": 10},
    }, when=date(2026, 11, 21))
    check("quote FAILs when both directions lose a depth",
          not qnod2["quotable"])

    # ---- same-slug NO quoting (pair [13], FOMC Dec 2026 H25) ----
    # A same-slug pair quotes direction B only: direction A needs a
    # PMUS NO buy, which pmus_trade cannot place (YES shares only).
    # Synthetic books: Kalshi 50/52, PMUS yes 40/42, depth 10.
    # Dir B = 100 - (42 + (100-50)) - fees.
    ss_pair = {"name": "SYNTH-SS", "kalshi_ticker": "KX-SS",
               "pmus_yes_slug": "py", "same_slug_no": True}
    ss_books = {
        "kalshi": {"yes_bid": 50, "yes_ask": 52,
                   "yes_bid_size": 10, "yes_ask_size": 10},
        "pmus_yes": {"bid": 40, "ask": 42,
                     "bid_size": 10, "ask_size": 10},
    }
    qss = quote_both(ss_pair, 1, books=ss_books,
                     when=date(2026, 11, 21))
    check("same-slug quote: direction A refused (NO buys unsupported)",
          not qss["dir_a_ok"] and qss["edge_a"] == float("-inf"))
    check("same-slug quote: direction B quotable on the yes book",
          qss["dir_b_ok"] and qss["quotable"])
    _fee_b = (pmus_fee_cents(0.42, when=date(2026, 11, 21))
              + kalshi.taker_fee_cents(1, 50))
    check("same-slug quote: dir B edge = 100 - (42+50) - fees",
          qss["edge_b"] == round(100 - 92 - _fee_b, 2))
    plan_ss = plan_legs(ss_pair, qss, 1)
    check("same-slug plan picks dir B, PMUS YES on yes_slug",
          plan_ss["direction"] == "B"
          and plan_ss["pmus_leg"] == {"venue": "pmus", "slug": "py",
                                      "action": "buy", "price_c": 42}
          and plan_ss["kalshi_leg"]["side"] == "no")
    ok_ssa, _, _ = _attempt(
        "same-slug dir A forced",
        lambda: plan_legs(ss_pair, qss, 1, direction="A"))
    check("same-slug FLAG direction A is refused", not ok_ssa)
    # A record carrying BOTH a no_slug and same_slug_no fails closed
    # at quote time too (verify refuses it as contradictory data).
    q_conf = quote_both(dict(ss_pair, pmus_no_slug="pn"), 1,
                        books=dict(ss_books,
                                   pmus_no={"bid": 36, "ask": 38,
                                            "bid_size": 10,
                                            "ask_size": 10}),
                        when=date(2026, 11, 21))
    check("quote_both FAILs closed on no_slug + same_slug_no",
          not q_conf["quotable"])
    # A non-bool same_slug_no is malformed data and fails closed.
    q_badflag = quote_both(dict(ss_pair, same_slug_no="true"), 1,
                           books=ss_books, when=date(2026, 11, 21))
    check("quote_both FAILs closed on non-bool same_slug_no",
          not q_badflag["quotable"])

    # plan_legs respects quotability + FLAG direction.
    plan_syn = plan_legs(syn_pair, qsyn, 1)
    check("plan picks dir A on synthetic books",
          plan_syn["direction"] == "A" and plan_syn["edge_c"] == 7.0)
    plan_b = plan_legs(syn_pair, qsyn, 1, direction="B")
    check("FLAG direction B is honored when quotable",
          plan_b["direction"] == "B")
    ok_bad, _, _ = _attempt(
        "bad direction",
        lambda: plan_legs(syn_pair, qsyn, 1, direction="C"))
    check("FLAG direction C is refused", not ok_bad)

    # _retry_edge_now: leg1 38c + fresh leg2 52c, count 1.
    exp_fee = (kalshi.taker_fee_cents(1, 52)
               + pmus_fee_cents(0.38))
    check("_retry_edge_now recomputes 100 - legs - fees",
          _retry_edge_now(38, 52, 1)
          == round(100 - 90 - exp_fee, 2))

    # ---- BLOCKER-fix checks (Carbon review 2026-11-21) ----
    # "non-equivalent" must not pass as "equivalent".
    v_non = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                             "PMUS: X happens. Non-equivalent."))
    check("verify FAIL on 'non-equivalent' wording",
          v_non["verdict"] == "FAIL")
    # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----
    # "divergence" / "diverge" wording anywhere fails closed — the
    # neg regex used to match only "divergent".
    v_divg = verify_pair(dict(
        equiv, notes="material divergence on recount"))
    check("verify FAIL on 'divergence' wording in notes",
          v_divg["verdict"] == "FAIL")
    v_divg2 = verify_pair(dict(
        equiv, resolution="Kalshi: X. PMUS: X. Equivalent. "
                          "Rules diverge on settlement."))
    check("verify FAIL on 'diverge' wording in resolution",
          v_divg2["verdict"] == "FAIL")
    # Whitespace-only wordings are absent, not attached: a record
    # relying on kalshi_rules + pmus_description with blank values
    # (and no both-venues `resolution`) must fail at step (b), not
    # sail through on truthiness and fail later at step (c).
    v_blank = verify_pair(dict(equiv, resolution="Kalshi: X happens.",
                               kalshi_rules="   ",
                               pmus_description="   "))
    check("verify FAIL at step (b) on whitespace-only wordings",
          v_blank["verdict"] == "FAIL"
          and any("resolution wordings not attached" in r
                  for r in v_blank["reasons"]))
    # Missing/corrupt S-039 dataset fails closed (registry claims were
    # already overturned once; an unavailable cross-check is not a pass).
    _old_s39 = S39_FILE
    _missing_s39 = None
    try:
        # Point at a nonexistent path inside a temp dir (never a
        # hardcoded /tmp path, which could exist on a shared host).
        import tempfile as _tf2
        _missing_s39 = _tf2.TemporaryDirectory(
            prefix="pair_trade_s39_missing_")
        globals()["S39_FILE"] = (Path(_missing_s39.name)
                                 / "definitely-not-there-s39.json")
        v_nofile = verify_pair(equiv)
        check("verify FAIL when S-039 dataset is missing",
              v_nofile["verdict"] == "FAIL"
              and any("cross-check unavailable" in r
                      for r in v_nofile["reasons"]))
    finally:
        globals()["S39_FILE"] = _old_s39
        if _missing_s39 is not None:
            _missing_s39.cleanup()
    # size <= 0 never divides by zero or manufactures edge.
    for bad_size in (0, -3):
        qbad = quote_both(syn_pair, bad_size, books=syn_books,
                          when=date(2026, 11, 21))
        check(f"quote_both size {bad_size} fails closed, no exception",
              not qbad["quotable"])
    # plan_legs defaults to NOT quotable (a quote dict that never
    # judged a direction must not plan it).
    bare = {"yb_k": 40, "ya_k": 42, "bid_p": 55, "ask_p": 57,
            "bid_no": 43, "ask_no": 44,
            "edge_a": 8.0, "edge_b": 3.0, "fee_a": 2, "fee_b": 2}
    ok_bare, _, _ = _attempt(
        "bare quote", lambda: plan_legs(syn_pair, bare, 1))
    check("plan_legs refuses a quote without quotability flags",
          not ok_bare)

    # ---- round-3 fixes (Carbon review #2, 2026-11-21) ----
    # Prose modifiers must not pass as equivalence.
    v_almost = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                                "PMUS: X happens. Almost equivalent."))
    check("verify FAIL on 'almost equivalent' wording",
          v_almost["verdict"] == "FAIL")
    v_neq = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                             "PMUS: X happens. Not fully equivalent."))
    check("verify FAIL on 'not fully equivalent' wording",
          v_neq["verdict"] == "FAIL")
    v_divf = verify_pair(dict(equiv, divergence="fallback differs"))
    check("verify FAIL when record carries a divergence field",
          v_divf["verdict"] == "FAIL")
    v_struct = verify_pair(dict(equiv,
                                settlement_equivalence="DIVERGENT"))
    check("verify FAIL on structured DIVERGENT field",
          v_struct["verdict"] == "FAIL")

    # ---- round-4 fixes (Carbon review #3, 2026-11-21) ----
    # Parenthetical qualifications must not be stripped into a pass.
    v_paren = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                               "PMUS: X happens. Equivalent "
                               "(divergent fallback)."))
    check("verify FAIL on 'Equivalent (divergent fallback).'",
          v_paren["verdict"] == "FAIL")
    v_paren2 = verify_pair(dict(equiv, resolution="Kalshi: X happens. "
                                "PMUS: X happens. Equivalent (not "
                                "equivalent on tiebreak)."))
    check("verify FAIL on 'Equivalent (not equivalent on tiebreak).'",
          v_paren2["verdict"] == "FAIL")
    v_struct_neg = verify_pair(dict(
        equiv, settlement_equivalence="EQUIVALENT",
        resolution="Kalshi: X happens. PMUS: X happens. Equivalent "
                   "(divergent fallback)."))
    check("verify FAIL when structured EQUIVALENT contradicts a "
          "divergent resolution",
          v_struct_neg["verdict"] == "FAIL")
    v_bool = verify_pair(dict(equiv, settlement_equivalence=False))
    check("verify FAIL on boolean False equivalence field",
          v_bool["verdict"] == "FAIL")
    v_struct_eq = verify_pair(dict(
        equiv, settlement_equivalence="EQUIVALENT"))
    check("verify PASS on structured EQUIVALENT field",
          v_struct_eq["verdict"] == "PASS")
    # quote_both never dies on malformed pair records / books.
    check("quote_both FAILs closed on a pair missing its name",
          not quote_both({k: v for k, v in syn_pair.items()
                          if k != "name"}, 1, books=syn_books,
                         when=date(2026, 11, 21))["quotable"])
    check("quote_both FAILs closed on a non-dict pair",
          not quote_both("not a dict", 1, books=syn_books,
                         when=date(2026, 11, 21))["quotable"])
    check("quote_both FAILs closed on out-of-bounds Kalshi prices",
          not quote_both(syn_pair, 1, books={
              "kalshi": {"yes_bid": 100, "yes_ask": 100,
                         "yes_bid_size": 10, "yes_ask_size": 10},
              "pmus_yes": {"bid": 60, "ask": 62,
                           "bid_size": 10, "ask_size": 10},
              "pmus_no": {"bid": 36, "ask": 38,
                          "bid_size": 10, "ask_size": 10},
          }, when=date(2026, 11, 21))["quotable"])
    # Count > 1: Kalshi fee is per-ORDER ceil'd, amortized over the
    # count — count 5 edge must be 7.2c, not 7.0c (per-contract
    # ceil) and not 0.0c (unamortized total). PMUS fee 1c/share.
    qsyn5 = quote_both(syn_pair, 5, books=syn_books,
                       when=date(2026, 11, 21))
    check("count-5 edge amortizes the per-order Kalshi fee (7.2c)",
          qsyn5["edge_a"] == 7.2)
    # ---- round-5 fixes (Carbon review #4, 2026-11-21) ----
    # _fresh_kalshi_leg2 reads top_of_book directly (no PMUS calls
    # while holding leg 1) and never raises: a 0c ask, NaN depth, a
    # read failure, or a leg2_count < 1 all return (None, None).
    # The selftest patches kalshi.top_of_book with synthetic books.
    _saved_top = kalshi.top_of_book
    try:
        kalshi.top_of_book = lambda c, t: (50, 0, 10, 10)
        check("_fresh_kalshi_leg2 refuses a 0c Kalshi ask",
              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
              == (None, None))
        kalshi.top_of_book = lambda c, t: (50, 52, 10, 1)
        check("_fresh_kalshi_leg2 refuses thin Kalshi depth",
              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 5, 38)
              == (None, None))
        kalshi.top_of_book = lambda c, t: (50, 52, 10, 10)
        check("_fresh_kalshi_leg2 returns price+edge at depth",
              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)[0] == 52)
        kalshi.top_of_book = lambda c, t: (50, 52, 10, float("nan"))
        check("_fresh_kalshi_leg2 refuses NaN Kalshi depth",
              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
              == (None, None))

        def _boom_top(c, t):
            raise RuntimeError("book down")

        kalshi.top_of_book = _boom_top
        check("_fresh_kalshi_leg2 refuses a failed book read",
              _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1, 38)
              == (None, None))
        # A bad leg-1 price must not raise mid-retry while leg 1 is
        # open: _retry_edge_now does arithmetic on it unchecked.
        kalshi.top_of_book = lambda c, t: (50, 52, 10, 10)
        for _bad_leg1 in (None, float("nan"), "38", True):
            check(f"_fresh_kalshi_leg2 refuses leg-1 price "
                  f"{_bad_leg1!r}",
                  _fresh_kalshi_leg2(None, "KX-SYNTH", "A", 1,
                                     _bad_leg1) == (None, None))
    finally:
        kalshi.top_of_book = _saved_top
    # verify FAILs a record missing its PMUS no_slug (unquotable).
    v_noslug = verify_pair(dict(equiv, pmus_no_slug=None))
    check("verify FAIL on a record missing pmus_no_slug",
          v_noslug["verdict"] == "FAIL")
    # Same-slug NO (pair [13], FOMC Dec 2026 H25): a record with
    # pmus_yes_slug + same_slug_no=True and no pmus_no_slug passes
    # verify — the NO leg is the NO side of the yes_slug market.
    v_sameslug = verify_pair(dict(equiv, pmus_no_slug=None,
                                  same_slug_no=True))
    check("verify PASS on same-slug-no record",
          v_sameslug["verdict"] == "PASS")
    # Same-slug NO still needs its yes_slug: no slug at all is
    # unquotable even with the flag set.
    v_sameslug_noyes = verify_pair(dict(equiv, pmus_yes_slug=None,
                                        pmus_no_slug=None,
                                        same_slug_no=True))
    check("verify FAIL on same-slug-no record missing pmus_yes_slug",
          v_sameslug_noyes["verdict"] == "FAIL")
    # A record carrying BOTH a no_slug and same_slug_no is
    # contradictory data and fails closed.
    v_both = verify_pair(dict(equiv, same_slug_no=True))
    check("verify FAIL when no_slug and same_slug_no both set",
          v_both["verdict"] == "FAIL")
    # A non-bool same_slug_no (e.g. the string "true" from a
    # hand-edited record) is malformed data and fails closed,
    # never silently reinterpreted as either form.
    v_badflag = verify_pair(dict(equiv, same_slug_no="true"))
    check("verify FAIL on non-bool same_slug_no",
          v_badflag["verdict"] == "FAIL")
    # verify FAILs a dict whose identity was later REJECTED in the
    # candidate pool, even though the dict itself says VERIFIED.
    # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----
    # _same_identity must look at `pmus_slug`: a bare promotion
    # slug naming a third contract is a different pair, and a
    # whitespace-only slug is absent, never evidence.
    _reg_row = {"kalshi_ticker": "KX-SYNTH", "pmus_yes_slug": "py",
                "pmus_no_slug": "pn"}
    check("_same_identity: bare pmus_slug equal to yes_slug matches",
          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
                                    "pmus_slug": "py"}))
    check("_same_identity: bare pmus_slug naming a third contract "
          "does not match",
          not _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
                                        "pmus_slug": "other"}))
    check("_same_identity: whitespace-only slug is absent",
          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
                                    "pmus_yes_slug": "   ",
                                    "status": "REJECTED"}))
    # Slugs are case-insensitive: a REJECTED row differing only by
    # case must still match and supersede the VERIFIED row.
    check("_same_identity: slug case does not block a match",
          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
                                    "pmus_slug": "PY"}))
    check("_same_identity: uppercase yes_slug matches lowercase",
          _same_identity(_reg_row, {"kalshi_ticker": "KX-SYNTH",
                                    "pmus_yes_slug": "PY",
                                    "pmus_no_slug": "PN"}))
    # _merge_records: a stale EQUIVALENT verdict does not survive a
    # wording change that fails to re-assert it.
    _m_old = {"resolution": "Kalshi: X. PMUS: X. Equivalent.",
              "settlement_equivalence": "EQUIVALENT",
              "status": "VERIFIED"}
    check("_merge_records drops a stale verdict on changed wording",
          "settlement_equivalence" not in _merge_records(
              _m_old, {"resolution": "Kalshi: Y. PMUS: Y."}))
    check("_merge_records keeps a re-asserted verdict",
          _merge_records(
              _m_old, {"resolution": "Kalshi: Y. PMUS: Y.",
                       "settlement_equivalence": "EQUIVALENT"}
              ).get("settlement_equivalence") == "EQUIVALENT")
    check("_merge_records keeps the verdict on unchanged wording",
          _merge_records(
              _m_old, {"resolution": "Kalshi: X. PMUS: X. "
                                    "Equivalent."}
              ).get("settlement_equivalence") == "EQUIVALENT")
    check("_merge_records drops an explicitly withdrawn verdict",
          "settlement_equivalence" not in _merge_records(
              _m_old, {"settlement_equivalence": None}))
    import tempfile as _tf
    _old_cand = CANDIDATES_FILE
    with _tf.TemporaryDirectory(prefix="pair_trade_cand_") as _cd:
        _cand_file = Path(_cd) / "pair_candidates.jsonl"
        _cand_file.write_text(json.dumps({
            "name": "SYNTH", "kalshi_ticker": "kx-synth",
            "status": "REJECTED"}) + "\n")
        globals()["CANDIDATES_FILE"] = _cand_file
        try:
            v_sup = verify_pair(dict(equiv))
            check("verify FAIL on a dict superseded by a later "
                  "REJECTED row",
                  v_sup["verdict"] == "FAIL")
            check("_lookup_pair finds the REJECTED row by ticker",
                  (_lookup_pair("kx-synth") or {}).get("status")
                  == "REJECTED")
        finally:
            globals()["CANDIDATES_FILE"] = _old_cand
    # Dict supersession checks EVERY matching pool record (no early
    # break) and honors the pool's own fail-closed signals: a second
    # matching REJECTED row vetoes even when the first match is
    # VERIFIED, and a VERIFIED pool record carrying a divergence
    # note vetoes the dict's clean claim.
    with _tf.TemporaryDirectory(prefix="pair_trade_sup2_") as _sd:
        _reg2 = Path(_sd) / "pmus_pairs.json"
        _reg2.write_text(json.dumps([
            {"name": "DUP A", "kalshi_ticker": "KX-DUP",
             "pmus_yes_slug": "pa", "pmus_no_slug": "qa",
             "status": "VERIFIED",
             "resolution": "Kalshi: X. PMUS: X. Equivalent."},
            {"name": "DUP B", "kalshi_ticker": "KX-DUP",
             "pmus_yes_slug": "pb", "pmus_no_slug": "qb",
             "status": "REJECTED",
             "resolution": "Kalshi: X. PMUS: X. Equivalent."}]))
        _cand2 = Path(_sd) / "pair_candidates.jsonl"
        _cand2.write_text("")
        _old_pairs2 = PAIRS_FILE
        globals()["PAIRS_FILE"] = _reg2
        globals()["CANDIDATES_FILE"] = _cand2
        try:
            _dup = {"name": "DUP", "kalshi_ticker": "KX-DUP",
                    "status": "VERIFIED",
                    "resolution": "Kalshi: X. PMUS: X. Equivalent."}
            v_dup = verify_pair(dict(_dup))
            check("verify FAIL when a second matching pool record "
                  "is REJECTED (no early break)",
                  v_dup["verdict"] == "FAIL"
                  and any("superseded" in r for r in v_dup["reasons"]))
            _reg2.write_text(json.dumps([
                {"name": "DUP A", "kalshi_ticker": "KX-DUP",
                 "pmus_yes_slug": "pa", "pmus_no_slug": "qa",
                 "status": "VERIFIED",
                 "divergence": "rules diverge on recount",
                 "resolution": "Kalshi: X. PMUS: X. Equivalent."}]))
            v_div_known = verify_pair(dict(_dup, pmus_yes_slug="pa",
                                           pmus_no_slug="qa"))
            check("verify FAIL when a matching pool record carries "
                  "a divergence note",
                  v_div_known["verdict"] == "FAIL"
                  and any("divergence note" in r
                          for r in v_div_known["reasons"]))
        finally:
            globals()["PAIRS_FILE"] = _old_pairs2
            globals()["CANDIDATES_FILE"] = _old_cand
    # Merge-on-supersede: a sparse later candidate row (promotion
    # schema: pmus_slug only, no name/resolution/slugs) must not
    # erase the registry row's identity fields. Hermetic: both files
    # are synthetic temp files, so this does not depend on live repo
    # data (this exact erasure hit 6 of 13 real registry pairs:
    # FOMC H25/H0, OH/GA/MN/NH Senate).
    _old_pairs = PAIRS_FILE
    with _tf.TemporaryDirectory(prefix="pair_trade_merge_") as _md:
        _reg_file = Path(_md) / "pmus_pairs.json"
        _reg_file.write_text(json.dumps([{
            "name": "SYNTH MERGE", "kalshi_ticker": "KX-MERGE",
            "pmus_yes_slug": "py", "pmus_no_slug": "pn",
            "status": "VERIFIED", "verified": "2026-11-21",
            "resolution": "Kalshi: X happens. PMUS: X happens. "
                          "Equivalent."}]))
        _mrg_cand = Path(_md) / "pair_candidates.jsonl"
        _mrg_cand.write_text(json.dumps({
            "kalshi_ticker": "KX-MERGE", "status": "VERIFIED",
            "pmus_slug": "py"}) + "\n")
        globals()["PAIRS_FILE"] = _reg_file
        globals()["CANDIDATES_FILE"] = _mrg_cand
        try:
            _mrg = _lookup_pair("SYNTH MERGE")
            check("sparse later row keeps the registry name",
                  (_mrg or {}).get("name") == "SYNTH MERGE")
            check("sparse later row keeps the registry slugs",
                  (_mrg or {}).get("pmus_no_slug") == "pn"
                  and (_mrg or {}).get("pmus_yes_slug") == "py")
            check("sparse later row keeps the resolution wording",
                  "Equivalent." in (_mrg or {}).get("resolution", ""))
            check("sparse later row still verifies PASS",
                  verify_pair("SYNTH MERGE")["verdict"] == "PASS")
            # The later row's status still wins on merge: a sparse
            # REJECTED row blocks the pair but keeps its name.
            _mrg_cand.write_text(json.dumps({
                "kalshi_ticker": "KX-MERGE",
                "status": "REJECTED"}) + "\n")
            _mrg_rej = _lookup_pair("SYNTH MERGE")
            check("merged REJECTED row keeps the name",
                  (_mrg_rej or {}).get("name") == "SYNTH MERGE"
                  and (_mrg_rej or {}).get("status") == "REJECTED")
            check("merged REJECTED row still fails verify",
                  verify_pair("SYNTH MERGE")["verdict"] == "FAIL")
            # A later candidate naming a THIRD PMUS contract (bare
            # pmus_slug equal to neither registry slug) must not
            # merge its verdict onto the registry row's slugs: it
            # stays a separate record.
            _mrg_cand.write_text(json.dumps({
                "kalshi_ticker": "KX-MERGE", "status": "VERIFIED",
                "pmus_slug": "foreign-slug",
                "settlement_equivalence": "EQUIVALENT",
                "kalshi_rules": "Kalshi: Y.",
                "pmus_description": "PMUS: Y."}) + "\n")
            _mrg_rows = [r for r in _deduped_records()
                         if _norm_ticker(r.get("kalshi_ticker"))
                         == "KX-MERGE"]
            check("foreign pmus_slug candidate stays a separate "
                  "record",
                  len(_mrg_rows) == 2)
            check("foreign pmus_slug candidate does not touch the "
                  "registry slugs",
                  (_lookup_pair("SYNTH MERGE") or {}).get(
                      "pmus_yes_slug") == "py")
        finally:
            globals()["PAIRS_FILE"] = _old_pairs
            globals()["CANDIDATES_FILE"] = _old_cand
    # _lookup_pair fails closed on ambiguity: "FOMC" matches two
    # registry names; "Senate" matches ten.
    check("_lookup_pair returns None on an ambiguous substring",
          _lookup_pair("FOMC") is None)
    check("_lookup_pair returns None on a broad substring",
          _lookup_pair("Senate") is None)
    # plan_legs never lets a NaN edge poison max(): with edge_a NaN
    # and edge_b finite, the finite direction wins (the old code
    # picked A on the NaN and died at preflight).
    _plan_nan = plan_legs(syn_pair, dict(qsyn, edge_a=float("nan")), 1)
    check("plan_legs picks the finite direction over a NaN edge",
          _plan_nan["direction"] == "B")
    # _fresh_kalshi_leg2 gates on the Kalshi leg alone: depth < size
    # is not retryable even when the other direction is quotable.
    # (Direct top_of_book tests live in the round-4 block below.)
    # load_flag strict validation: NaN, count 0, fractional count,
    # bad direction all die (SystemExit) instead of truncating or
    # failing open. Unknown keys and a missing count die too — a
    # misspelled payload must never silently size to 5 at 5c.
    import tempfile
    with tempfile.TemporaryDirectory(prefix="pair_trade_flag_") as _ftd:
        _flag_tmp = Path(_ftd)

        def _bad_flag(payload):
            p = _flag_tmp / "f.json"
            p.write_text(payload)
            ok_f, _, _ = _attempt("bad flag", lambda: load_flag(p))
            return not ok_f

        check("load_flag rejects NaN min_edge",
              _bad_flag('{"pair": "x", "min_edge": NaN}'))
        check("load_flag rejects count 0",
              _bad_flag('{"pair": "x", "count": 0}'))
        check("load_flag rejects fractional count 2.9",
              _bad_flag('{"pair": "x", "count": 2.9}'))
        check("load_flag rejects direction C",
              _bad_flag('{"pair": "x", "direction": "C"}'))
        check("load_flag rejects null count",
              _bad_flag('{"pair": "x", "count": null}'))
        check("load_flag rejects unknown keys",
              _bad_flag('{"pair": "x", "count": 1, "size": 1}'))
        check("load_flag rejects a missing count",
              _bad_flag('{"pair": "x", "min_edge": 5}'))
        p_ok = _flag_tmp / "ok.json"
        p_ok.write_text('{"pair": "US Senate control 2026 — Democrats",'
                        ' "count": 2, "direction": "A", "min_edge": 5}')
        f_ok = load_flag(p_ok)
        check("load_flag accepts a well-formed flag",
              f_ok["count"] == 2 and f_ok["direction"] == "A"
              and f_ok["min_edge"] == 5.0)

    # ---- execute_pair on fakes (the REAL money path, no network) ----
    # simulate_pair is deleted: its scenario machinery shadowed
    # execute_pair while testing a different state machine. These
    # tests monkeypatch the venue functions and run execute_pair
    # itself (live=True) through fill / leg-2-refuse-retry /
    # leg-2-refuse-unwind, plus the dry-preflight retry at live=False.
    # Journals go to a temp dir; every patch is restored in finally.
    import tempfile
    with tempfile.TemporaryDirectory(prefix="pair_trade_selftest_") as _td:
        _tmp = Path(_td)
        _old_pair_j, _old_live_j = PAIR_JOURNAL, LIVE_JOURNAL
        globals()["PAIR_JOURNAL"] = _tmp / "pair_trades.jsonl"
        globals()["LIVE_JOURNAL"] = _tmp / "live_trades.jsonl"
        _saved = {}
        _state = {"pmus": 0.0, "kalshi": 0.0,
                  "place_calls": 0, "dry_pmus_calls": 0,
                  "leg2_mode": "ok", "top": (50, 52, 10, 10),
                  "dry_refuse_once": False}

        def _fake_client():
            return "fake-client"

        def _fake_cmd_trade(slug, action, count, price_c, thesis,
                            live, marketable, verify_fill=True,
                            strict_size=True):
            if not live:
                # Dry check: no position change. The dry-retry test
                # refuses the first dry PMUS call once.
                _state["dry_pmus_calls"] += 1
                if (_state["dry_refuse_once"]
                        and _state["dry_pmus_calls"] == 1):
                    raise SystemExit(2)
                return True
            if action == "buy":
                _state["pmus"] += count
            else:
                _state["pmus"] -= count
            return True

        def _fake_place(c, ticker, side, action, n, price_c, thesis,
                        live, marketable):
            if not live:
                return True  # dry check, no fill
            _state["place_calls"] += 1
            mode = _state["leg2_mode"]
            if mode == "refuse_once" and _state["place_calls"] == 1:
                raise SystemExit(2)
            if mode == "refuse_always":
                raise SystemExit(2)
            if mode == "partial":
                # Leg 2 fills n-1 of n: exercises the
                # complete-after-unwind path (signed < leg2_count).
                n = max(0, n - 1)
            if side == "yes":
                _state["kalshi"] += n
            else:
                _state["kalshi"] -= n
            return True

        def _fake_top(c, ticker):
            yb, ya, yb_sz, ya_sz = _state["top"]
            return yb, ya, yb_sz, ya_sz

        def _fake_bbo(slug):
            if slug == "pn":
                return 36, 38, 10, 10
            return 60, 62, 10, 10

        def _patch():
            _saved["kalshi_client"] = kalshi.client
            _saved["kalshi_place"] = kalshi.place
            _saved["kalshi_top"] = kalshi.top_of_book
            _saved["kalshi_thesis"] = kalshi.check_thesis
            _saved["pmus_cmd"] = pmus.cmd_trade
            _saved["pmus_bbo"] = pmus.bbo
            _saved["pmus_pnl"] = pmus.day_realized_pnl_cents
            _saved["pmus_position"] = globals()["pmus_position"]
            _saved["kalshi_position"] = globals()["kalshi_position"]
            _saved["quote_both"] = globals()["quote_both"]
            kalshi.client = _fake_client
            kalshi.place = _fake_place
            kalshi.top_of_book = _fake_top
            # Test-only gate bypass: the arming gate is cmd_pair's
            # job, not execute_pair's — patching it here lets the
            # preflight edge-bar check be exercised on its own.
            kalshi.check_thesis = lambda tid: None
            pmus.cmd_trade = _fake_cmd_trade
            pmus.bbo = _fake_bbo
            pmus.day_realized_pnl_cents = lambda: 0
            globals()["pmus_position"] = lambda slug: _state["pmus"]
            globals()["kalshi_position"] = lambda c, t: _state["kalshi"]

        def _unpatch():
            # Defensive: if _patch() raised partway, only the saved
            # attrs exist — restore those, and ALWAYS restore the
            # journals (a partial cleanup must never leave the
            # journals redirected at a temp dir).
            try:
                if "kalshi_client" in _saved:
                    kalshi.client = _saved["kalshi_client"]
                if "kalshi_place" in _saved:
                    kalshi.place = _saved["kalshi_place"]
                if "kalshi_top" in _saved:
                    kalshi.top_of_book = _saved["kalshi_top"]
                if "kalshi_thesis" in _saved:
                    kalshi.check_thesis = _saved["kalshi_thesis"]
                if "pmus_cmd" in _saved:
                    pmus.cmd_trade = _saved["pmus_cmd"]
                if "pmus_bbo" in _saved:
                    pmus.bbo = _saved["pmus_bbo"]
                if "pmus_pnl" in _saved:
                    pmus.day_realized_pnl_cents = _saved["pmus_pnl"]
                if "pmus_position" in _saved:
                    globals()["pmus_position"] = _saved["pmus_position"]
                if "kalshi_position" in _saved:
                    globals()["kalshi_position"] = \
                        _saved["kalshi_position"]
                if "quote_both" in _saved:
                    globals()["quote_both"] = _saved["quote_both"]
            finally:
                globals()["PAIR_JOURNAL"] = _old_pair_j
                globals()["LIVE_JOURNAL"] = _old_live_j

        def _reset(mode="ok", top=(50, 52, 10, 10)):
            _state.update({"pmus": 0.0, "kalshi": 0.0,
                           "place_calls": 0, "dry_pmus_calls": 0,
                           "leg2_mode": mode, "top": top,
                           "dry_refuse_once": False})

        try:
            _patch()
            _plan = plan_legs(syn_pair, qsyn, 1)
            ok_e, _, _ = _attempt(
                "preflight edge",
                lambda: preflight(syn_pair, _plan, 1, 8.0))
            check("preflight refuses an edge below min-edge",
                  not ok_e)
            _reset("ok")
            ok, st = execute_pair(syn_pair, _plan, 1, True,
                                  min_edge=5.0)
            check("execute_pair fill completes",
                  ok is True and st == "complete"
                  and _state["pmus"] == 1 and _state["kalshi"] == 1)
            _reset("refuse_once")
            ok, st = execute_pair(syn_pair, _plan, 1, True,
                                  min_edge=5.0)
            check("execute_pair leg-2 refuse retries and completes",
                  ok is True and st == "complete"
                  and _state["place_calls"] == 2)
            _reset("refuse_always", top=(58, 60, 10, 10))
            ok, st = execute_pair(syn_pair, _plan, 1, True,
                                  min_edge=5.0)
            check("execute_pair leg-2 refuse with edge gone unwinds "
                  "and aborts",
                  ok is False and st == "aborted"
                  and _state["pmus"] == 0 and _state["kalshi"] == 0)
            # Partial leg-2 fill (1 of 2) -> unwind 1 -> complete
            # after unwind, with the unwind's fees on the note.
            # (The leg-2 poll waits out its 8 tries on the shortfall,
            # ~7s — the only slow check in the suite.)
            _reset("partial")
            _plan2 = plan_legs(syn_pair, qsyn, 2)
            ok, st = execute_pair(syn_pair, _plan2, 2, True,
                                  min_edge=5.0)
            check("execute_pair partial leg-2 completes after unwind",
                  ok is True and st == "complete-after-unwind"
                  and _state["pmus"] == 1 and _state["kalshi"] == 1)
            # Fractional leg-1 fill (0.4 shares at completion) with
            # leg 2 failed: the partial-fill abort names the fill,
            # logs pmus_excess, and records the PMUS buy fees —
            # never "no-fill" with zero fees.
            _reset("refuse_always", top=(58, 60, 10, 10))
            _pmus_script = iter([0.0, 1.0, 0.4])
            globals()["pmus_position"] = (
                lambda slug: next(_pmus_script, 0.4))
            ok, st = execute_pair(syn_pair, _plan, 1, True,
                                  min_edge=5.0)
            globals()["pmus_position"] = lambda slug: _state["pmus"]
            check("execute_pair fractional leg-1 aborts as "
                  "partial-fill, not no-fill",
                  ok is False and st == "aborted")
            # Dry-preflight retry: the first dry PMUS check refuses,
            # then re-quote (patched to the synthetic quote) +
            # re-plan at the full 5c bar + re-check, and the dry run
            # succeeds.
            _reset("ok")
            _state["dry_refuse_once"] = True
            globals()["quote_both"] = (
                lambda pair, size, books=None, when=None: qsyn)
            ok, st = execute_pair(syn_pair, _plan, 1, False,
                                  min_edge=5.0)
            check("execute_pair dry-preflight refusal retries once "
                  "and dry-runs ok",
                  ok is True and st == "dry-run-ok")
            # Both journals got rows, and the live-journal rows are notes.
            live_rows = [json.loads(l) for l in
                         (_tmp / "live_trades.jsonl").read_text()
                         .splitlines() if l.strip()]
            check("live journal rows are kind=note with edge + fees",
                  live_rows and all(
                      r.get("kind") == "note"
                      and "net_edge_c" in r and "fees_c_per_pair" in r
                      for r in live_rows))

            def _row(outcome):
                return next((r for r in live_rows
                             if r.get("outcome") == outcome), None)

            _uw = _row("aborted:leg2-failed-unwound")
            check("unwound abort records the fees actually paid "
                  "(leg-1 buy + unwind sell)",
                  _uw is not None and _uw.get("extra_fees_c", 0) > 0
                  and _uw.get("fees_c_total", 0)
                  == _uw.get("extra_fees_c"))
            _cau = _row("complete-after-unwind")
            check("complete-after-unwind records unwind fees and qty",
                  _cau is not None and _cau.get("extra_fees_c", 0) > 0
                  and _cau.get("unwound_qty") == 1)
            _pf = _row("aborted:leg2-failed-partial-fill")
            check("partial-fill abort records pmus buy fees, not zero",
                  _pf is not None and _pf.get("fees_c_total", 0) > 0)
            # ---- round-6 fixes (Carbon review #5, 2026-11-22) ----
            # Rows where nothing executed claim zero total fees
            # (executed_count 0), while keeping the plan's per-pair
            # fee/edge basis — previously "planned" logged full-fill
            # fees and aborts zeroed the Kalshi leg fee.
            _planned = [r for r in live_rows
                        if r.get("outcome") == "planned"]
            check("planned rows claim zero total fees (nothing "
                  "executed)",
                  len(_planned) >= 1 and all(
                      r.get("fees_c_total") == 0.0
                      and r.get("executed_count") == 0
                      for r in _planned))
            _dro = _row("dry-run-ok")
            check("dry-run-ok row claims zero total fees",
                  _dro is not None
                  and _dro.get("fees_c_total") == 0.0
                  and _dro.get("executed_count") == 0)
            check("unwound abort keeps the plan Kalshi fee per "
                  "contract (not 0.0) with the plan edge",
                  _uw is not None
                  and _uw.get("kalshi_leg", {}).get(
                      "fee_c_per_contract", 0) > 0
                  and _uw.get("net_edge_c") == 7.0)
            # The unwind journals the observed bid (expected fill),
            # not the limit sent 1c under it (fake bbo bid is 36).
            check("unwind journals the observed bid, not the limit",
                  _cau is not None
                  and _cau.get("unwind_price_c") == 36)
            # Repeated execute_pair calls in one process mint
            # distinct pair_ids (per-attempt nonce, not per-process).
            check("repeated execute_pair calls mint distinct "
                  "pair_ids",
                  len({r.get("pair_id") for r in _planned})
                  == len(_planned) and len(_planned) >= 2)
            pair_rows = [json.loads(l) for l in
                         (_tmp / "pair_trades.jsonl").read_text()
                         .splitlines() if l.strip()]
            check("pair journal got executed rows",
                  pair_rows and any(
                      r.get("kind") == "pair_complete" for r in pair_rows)
                  and any(r.get("kind") == "pair_abort"
                          for r in pair_rows))
            check("pair journal abort carries pmus_excess on the "
                  "partial fill",
                  any(r.get("kind") == "pair_abort"
                      and r.get("pmus_excess") == 0.4
                      for r in pair_rows))
        finally:
            _unpatch()

    # Restore the S-039 path if the selftest used the fallback.
    globals()["S39_FILE"] = _old_s39_self
    if _s39_tmp is not None:
        import shutil
        shutil.rmtree(_s39_tmp, ignore_errors=True)

    print(f"{len(fails)} failures" if fails else "selftest: all pass")
    sys.exit(1 if fails else 0)



def _validate_sizing(count, min_edge, where):
    """Shared count/min-edge validation (load_flag + cmd_pair).
    count must be an int (not a bool) in 1..10; min_edge a finite
    number in 0..100. Dies with a `where`-prefixed message on any
    violation — a bad size must never silently become a default."""
    if isinstance(count, bool) or not isinstance(count, int) \
            or not (1 <= count <= 10):
        die(f"{where}: 'count' must be an integer in 1..10, "
            f"got {count!r}")
    if isinstance(min_edge, bool) \
            or not isinstance(min_edge, (int, float)) \
            or not math.isfinite(min_edge) \
            or not (0 <= min_edge <= 100):
        die(f"{where}: 'min_edge' must be a finite number in 0..100, "
            f"got {min_edge!r}")


def load_flag(path):
    """Read a FLAG record (pair, legs, sizes, net edge) from JSON.

    Required keys: "pair" (name or ticker), "count" (no silent
    default — a missing count must never size a trade to 5).
    Optional keys: "direction" ("A"/"B" — otherwise best quotable),
    "min_edge" (default 5.0, the full FLAG bar). No other keys are
    accepted: a misspelled key ("size", "min-edge") dies instead of
    silently falling back to defaults. The harness never discovers
    pairs; a FLAG record is the input contract from the
    screen/discovery feed.

    Strict validation — a malformed flag fails CLOSED, never
    truncates silently: NaN/Infinity are rejected (json parses them
    by default, and NaN fails OPEN on a `<` edge test); count must be
    an int (not a bool, not a float like 2.9 that would truncate to
    2); min_edge must be a finite number; direction must be "A"/"B"
    or absent; pair must be a non-empty string.
    """
    def _reject_nan(x):
        die(f"flag file {path} contains a non-finite number ({x!r})")

    try:
        d = json.loads(Path(path).read_text(),
                       parse_constant=_reject_nan)
    except SystemExit:
        raise
    except Exception as e:
        die(f"cannot read flag file {path}: {e}")
    if not isinstance(d, dict):
        die(f"flag file {path} must be a JSON object")
    extra = set(d) - {"pair", "count", "direction", "min_edge"}
    if extra:
        die(f"flag file {path}: unknown keys {sorted(extra)} — "
            f"expected only pair/count/direction/min_edge")
    pair = d.get("pair")
    if not isinstance(pair, str) or not pair.strip():
        die(f"flag file {path} needs a non-empty string 'pair' key")
    if "count" not in d:
        die(f"flag file {path}: 'count' is required — a missing "
            f"count must never silently size a trade")
    count = d["count"]
    direction = d.get("direction")
    if direction is not None and direction not in ("A", "B"):
        die(f"flag file {path}: 'direction' must be 'A' or 'B', "
            f"got {direction!r}")
    min_edge = d.get("min_edge", DEFAULT_MIN_EDGE_C)
    _validate_sizing(count, min_edge, f"flag file {path}")
    return {"pair": pair.strip(), "count": count,
            "direction": direction, "min_edge": float(min_edge)}


def cmd_verify(a):
    v = verify_pair(a.name)
    print(f"verify {v['pair']}: {v['verdict']}")
    for r in v["reasons"]:
        print(f"  - {r}")
    if v.get("evidence"):
        print(f"  evidence: {json.dumps(v['evidence'])}")
    return v["verdict"] == "PASS"


def cmd_journal(a):
    """Print the last 20 pair-journal rows. Returns True (a read-only
    listing is never a trade failure)."""
    if not PAIR_JOURNAL.exists():
        print("(empty)")
        return True
    for line in PAIR_JOURNAL.read_text().splitlines()[-20:]:
        print(line[:220])
    return True


def main():
    ap = argparse.ArgumentParser(description="T-003 atomic pair execution")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pv = sub.add_parser("verify")
    pv.add_argument("name", help="pair name or Kalshi ticker")
    pv.set_defaults(fn=cmd_verify)
    p = sub.add_parser("pair")
    p.add_argument("name", nargs="?", default=None,
                   help="pair name (substring match); or use --flag-file")
    p.add_argument("--count", type=int, default=None,
                   help="contracts per leg (1..10; overrides --flag-file)")
    p.add_argument("--live", action="store_true")
    p.add_argument("--min-edge", type=float, default=None,
                   help="minimum net edge in cents (overrides "
                        "--flag-file)")
    p.add_argument("--dry-run", action="store_true",
                   help="paper mode: verify + quote + preflight + dry "
                        "execution; never places an order (same as "
                        "omitting --live, stated explicitly)")
    p.add_argument("--flag-file", default=None,
                   help="FLAG record JSON (pair, count, direction, "
                        "min_edge)")
    p.set_defaults(fn=cmd_pair)
    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)
    sub.add_parser("journal").set_defaults(fn=cmd_journal)
    a = ap.parse_args()
    # Propagate failure: aborts and manual-intervention runs (both
    # ok=False) must exit nonzero so automation never mistakes them
    # for success. Only an explicit True is success.
    ok = a.fn(a)
    return 0 if ok is True else 1


def cmd_pair(a):
    """`pair` subcommand: verify -> quote -> plan -> preflight ->
    execute_pair, with --live and --dry-run mutually exclusive.
    There is ONE execution path: preflight always runs (only the
    thesis arming gate is live-only, so a dry/paper run still
    enforces kill switch, min-edge, premium, and count), then
    execute_pair with live=a.live. --dry-run is an explicit alias
    for omitting --live (paper mode, no orders).

    The recorded Oct 18 books live ONLY in the selftest
    (OCT18_FIXTURE_BOOKS via quote_both): a --fixture CLI flag
    would be dead code — the fixture pair is S-039 DIVERGENT, so
    Gate 1 refuses it before any recorded book could be used.

    Resolution order for count/min_edge: the FLAG file (if given)
    supplies the base values; explicit --count/--min-edge override
    the flag file; built-in defaults apply last. Direction comes
    ONLY from the flag file (there is no --direction CLI flag).
    The pair itself comes from EITHER the positional name OR the
    flag file, never both: supplying both dies, since the flag's
    direction/count would otherwise silently apply to a different
    pair than the one named. Validation runs AFTER resolution, so a
    flag file can never clobber an explicit CLI value or bypass the
    count/min-edge bounds.
    """
    if a.live and a.dry_run:
        die("--live and --dry-run are mutually exclusive")
    if a.name is not None and a.flag_file is not None:
        die("pair name and --flag-file both given — the flag's "
            "direction/count apply to the flag's pair, not to a "
            "separately named pair; give one or the other")
    direction = None
    count = a.count  # CLI default None = not given
    min_edge = a.min_edge
    if a.flag_file:
        flag = load_flag(a.flag_file)
        a.name = flag["pair"]
        if count is None:
            count = flag["count"]
        if min_edge is None:
            min_edge = flag["min_edge"]
        direction = flag["direction"]
    if count is None:
        count = 5
    if min_edge is None:
        min_edge = DEFAULT_MIN_EDGE_C
    _validate_sizing(count, min_edge, "pair command")
    if not a.name:
        die("pair name required (or --flag-file)")
    pair = find_pair(a.name)
    # Gate 1: settlement equivalence documented for THIS pair.
    v = verify_pair(pair)
    print(f"verify {v['pair']}: {v['verdict']}")
    for r in v["reasons"]:
        print(f"  - {r}")
    if v["verdict"] != "PASS":
        journal_pair({"etype": "abort", "pair_id": pair["name"],
                      "stage": "verify",
                      "reason": "; ".join(v["reasons"]),
                      "simulated": not a.live})
        print("REFUSED: settlement equivalence not documented — no "
              "quote, no trade")
        return False
    # Gate 2: quotable at size on both venues, net edge at execution.
    # Live books in every mode (the recorded Oct 18 books are a
    # selftest fixture only): the quote is current, the execution
    # is paper unless --live.
    q = quote_both(pair, count)
    print(f"quote: dir A {q['edge_a']}c, dir B {q['edge_b']}c; "
          f"quotable={q['quotable']}")
    for r in q["reasons"]:
        print(f"  - {r}")
    if q.get("wide_spread"):
        print(f"  wide spread warning: {q['wide_spread']}")
        journal_pair({"etype": "note", "pair_id": pair["name"],
                      "note": f"wide spread warning: {q['wide_spread']}",
                      "simulated": not a.live})
    if not q["quotable"]:
        journal_pair({"etype": "abort", "pair_id": pair["name"],
                      "stage": "quote",
                      "reason": "; ".join(q["reasons"]),
                      "simulated": not a.live})
        print("REFUSED: not quotable at size — no trade")
        return False
    plan = plan_legs(pair, q, count, direction=direction)
    # One path: preflight always runs; only the thesis arming gate
    # is live-only (check_thesis=a.live), so a dry/paper run still
    # enforces kill switch, min-edge, premium, and count — a dry
    # run must not exit 0 on a negative-edge plan.
    preflight(pair, plan, count, min_edge, check_thesis=a.live)
    ok, _status = execute_pair(pair, plan, count, a.live,
                               direction=direction, min_edge=min_edge)
    return ok


if __name__ == "__main__":
    sys.exit(main())
