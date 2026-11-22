# Code review — pair-trade-harness-v5-codereview (2026-11-22)

- model: gemini-4-carbon
- thinking: medium

## Prompt (diff reviewed)

You are reviewing a code diff for a small quantitative-trading lab
(Kalshi/Polymarket US prediction markets, Python). Real money is on the line,
so correctness matters more than style.

For the diff below, report:
1. BLOCKERs: bugs, logic errors, wrong formulas, off-by-one / sign errors,
   race conditions, unhandled exceptions on plausible inputs, security issues
   (key handling, injection), or anything that would silently produce wrong
   numbers in a trading context. Quote the offending lines.
2. MINORs: edge cases worth handling, misleading comments/naming, dead code.
2b. PONYTAIL pass (simplicity audit — Vinny 2026-10-21: the laziest
   solution that works wins; less code is the feature):
   - Does every added function, class, parameter, or abstraction earn its
     existence? Flag speculative generality: options/config/wrappers built
     for a single use site, or for a future that has not arrived.
   - Is anything re-implemented that this codebase or the Python stdlib
     already provides? Name the existing helper to call instead.
   - Dead code, unused imports/params, unreachable branches, debug
     leftovers: flag for deletion, not improvement.
   - Could the same behavior be a smaller diff? Say how, concretely
     (which lines collapse into what).
   Report these as PONYTAIL items, each with the simpler alternative.
   They count as MINOR-class unless the excess complexity sits on the
   money path (order placement, sizing, P&L, kill switch) or hides a
   correctness risk — then say so explicitly and treat as a BLOCKER.
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/pair_trade.py b/scanner/pair_trade.py
index f48f49a..5746913 100644
--- a/scanner/pair_trade.py
+++ b/scanner/pair_trade.py
@@ -25,6 +25,54 @@ Directions (same math as pmus_pairs.check_pair):
   Dir A: buy Kalshi YES @ ask  +  buy PMUS YES on no_slug @ ask
   Dir B: buy PMUS YES on yes_slug @ ask  +  buy Kalshi NO @ (100 - yes_bid)
 
+Gates, in order, before any order (all fail closed):
+  1. verify_pair(): settlement equivalence must be DOCUMENTED on the
+     pair record — both resolution wordings attached plus an explicit
+     equivalence verdict — and must not be overturned by the S-039
+     rules dataset (results/s39_rules_first.json: 0 EQUIVALENT of 5
+     screened; a DIVERGENT verdict there FAILS the pair even if the
+     registry still says "Equivalent"). Overlap is not equivalence.
+  2. quote_both(): live orderbook read on BOTH venues at the requested
+     size — executable bid/ask per leg plus net edge at execution
+     (after fees, both legs, fee regime for the trade date). FAILs if
+     either leg is not quotable at size (missing price or contra depth
+     < size, or depth unknown). The edge is computed from executable
+     asks, so spread cost is already inside it; a spread >8c on a leg
+     is journaled as a warning.
+  3. preflight(): T-003 LIVE-ARMED, kill switch off, edge >= min-edge
+     (full FLAG 5c; probationary 3c net at execution only), pair
+     premium sanity cap, count 1..10. The venue harnesses re-check
+     per-leg sizing (factor buckets), the day-loss kill, and (PMUS)
+     the key-rotation interlock at placement time.
+  4. Dry preflight of BOTH legs before any capital commits (the
+     T-016 lesson: leg 1 must never fill and then find leg 2 refused
+     by a sizing bucket).
+
+Refusal re-attempt (Vinny, 2026-11-04 flexibility rule): on a clean
+refusal, re-quote at the fresh executable price and re-attempt ONCE
+if the recomputed net edge still clears the bar — the FULL entry
+bar (min_edge) before any capital commits, RETRY_MIN_EDGE_C (2c)
+once leg 1 is filled. Otherwise halt with a journal note. Never
+leave a legged exposure as the end state: a leg-2 refusal whose
+retry fails (or whose fresh edge is <2c) unwinds leg 1 immediately.
+
+Modes: default is paper/dry-run — no orders are placed without
+--live. --live additionally requires T-003 LIVE-ARMED, kill switch
+off, and the venue gates. --dry-run is an explicit alias for
+omitting --live (same single path: verify + quote + preflight +
+dry execution). The recorded Oct 18, 2026 smoke-test books live
+only in the selftest (OCT18_FIXTURE_BOOKS via quote_both): there
+is no --fixture CLI flag, because the fixture pair is S-039
+DIVERGENT and Gate 1 would refuse it before any recorded book
+could be used.
+
+Journaling: every attempt (plan, abort, complete, unwind, manual,
+retry, halt) is journaled to results/pair_trades.jsonl AND as a note
+row to results/live_trades.jsonl (the shared live journal, existing
+schema — kind "note", so the P&L reconstruction ignores it; venue
+order rows stay in their own journals). Rows carry price, size, fees
+per leg, and net edge at execution.
+
 Known limitations (v1):
   - PMUS has no cancel command yet: if the PMUS leg partially fills and
     the remainder rests GTC, the unwind closes only the filled qty and
@@ -34,17 +82,25 @@ Known limitations (v1):
     operator must intervene manually (chat-report trigger).
   - bidShares/askShares units are unverified (see pmus_trade.py audit
     2026-10-18); the marketability size check is best-effort.
+  - The combined pre-placement sizing check is the dry preflight of
+    both legs against the pre-leg-1 state; leg 1's fill can dip the
+    portfolio (spread + fee) before leg 2's own sizing check runs.
+    The unwind is the backstop if leg 2 is then refused.
 
 Usage:
+  pair_trade.py verify "<pair name>"
   pair_trade.py pair "<pair name>" --count 5 [--live] [--min-edge 5]
+      [--dry-run] [--flag-file FLAG.json]
   pair_trade.py selftest     # synthetic checks, no network, no orders
   pair_trade.py journal      # print pair journal
 """
 import argparse
 import json
 import math
+import re
 import sys
-from datetime import datetime, timezone
+import uuid
+from datetime import date, datetime, timezone
 from pathlib import Path
 
 sys.path.insert(0, str(Path(__file__).resolve().parent))
@@ -60,12 +116,66 @@ from pmus_pairs import pmus_fee_cents
 
 BASE = Path(__file__).resolve().parent
 PAIR_JOURNAL = BASE / "results" / "pair_trades.jsonl"
+LIVE_JOURNAL = BASE / "results" / "live_trades.jsonl"
 PAIRS_FILE = BASE / "pmus_pairs.json"
+CANDIDATES_FILE = BASE / "results" / "pair_candidates.jsonl"
+S39_FILE = BASE / "results" / "s39_rules_first.json"
 
 THESIS = "T-003"
 DEFAULT_MIN_EDGE_C = 5.0
+# Nov 4 flexibility rule: a refused leg is re-attempted at the fresh
+# executable price only while the recomputed net edge still clears 2c.
+RETRY_MIN_EDGE_C = 2.0
 MAX_PAIR_PREMIUM_CENTS = 1000  # pair-level sanity: total premium <= $10
 
+# One nonce per process run, stamped into every pair_id so repeated
+# runs of the same pair/direction/size never collide in the journal.
+_RUN_ID = uuid.uuid4().hex[:8]
+
+
+def _px(v):
+    """Sanitized price: a finite number in (0, 100), else None.
+    Strings, bools, NaN, and out-of-bounds prints are not prices."""
+    return v if (isinstance(v, (int, float))
+                 and not isinstance(v, bool)
+                 and math.isfinite(v) and 0 < v < 100) else None
+
+
+def _sz(v):
+    """Sanitized size: a finite number >= 0, else None."""
+    return v if (isinstance(v, (int, float))
+                 and not isinstance(v, bool)
+                 and math.isfinite(v) and v >= 0) else None
+
+
+def _norm_str(s):
+    """Stripped string, or None when absent/blank/non-string."""
+    return s.strip() if isinstance(s, str) and s.strip() else None
+MAX_SPREAD_WARN_C = 8  # a leg spread wider than this is journaled, not fatal
+
+# Oct 18, 2026 smoke-test fixture — RECORDED books, not live reads.
+# Sources: scanner/results/pmus_pairs.jsonl (Senate-control screen rows,
+# 2026-10-18: Kalshi CONTROLS-2026-D 62/63; PMUS dem YES 61/61, rep
+# no-ask 39) and scanner/results/pmus_trades.jsonl (the smoke fill
+# itself: PMUS buy 1x paccc-usse-midterms-2026-11-03-dem YES @ 62c,
+# thesis T-001). Depth was NOT recorded that day, so the fixture
+# carries depth=None: quote_both() reports the recorded edges
+# (dir A -6c, dir B -3c at gross Oct-18 fees) and quotable=False on
+# depth-not-recorded. Depths below are NOT recorded data — they exist
+# only in the clearly-labeled synthetic dislocated scenario in the
+# selftest, which exercises the fill/unwind paths.
+OCT18_FIXTURE_PAIR = "US Senate control 2026 — Democrats"
+OCT18_FIXTURE_BOOKS = {
+    "kalshi": {"yes_bid": 62, "yes_ask": 63,
+               "yes_bid_size": None, "yes_ask_size": None},
+    "pmus_yes": {"bid": 61, "ask": 61, "bid_size": None, "ask_size": None},
+    "pmus_no": {"bid": None, "ask": 39, "bid_size": None, "ask_size": None},
+}
+OCT18_FIXTURE_DATE = date(2026, 10, 18)
+OCT18_SMOKE_FILL = {"slug": "paccc-usse-midterms-2026-11-03-dem",
+                    "action": "buy", "side": "yes", "count": 1,
+                    "price_c": 62, "thesis": "T-001"}
+
 
 def die(msg):
     print(f"REFUSED: {msg}", file=sys.stderr)
@@ -81,6 +191,438 @@ def journal_pair(event):
         f.write(json.dumps(event) + "\n")
 
 
+def journal_live_note(event, live):
+    """Mirror a pair attempt into the shared live journal
+    (results/live_trades.jsonl, existing schema) as a kind="note" row.
+
+    Note rows are ignored by the P&L reconstruction in live_trade.py
+    (only kind="order"/"close_pnl" move lots), so pair-level rows can
+    never corrupt the Kalshi book — venue order rows stay in their own
+    journals. Every attempt (success, refusal, halt) gets TWO rows:
+    "planned" at the start plus the terminal outcome, with price,
+    size, fees per leg, and net edge at execution. `live`
+    selects the env tag: "prod" for real orders, "paper" otherwise.
+    """
+    # One literal: the caller's event can never clobber the
+    # lot-safety fields (only kind="order"/"close_pnl" move lots in
+    # live_trade.py's reconstruction; these rows are kind="note").
+    row = {**event,
+           "ts": datetime.now(timezone.utc).isoformat(),
+           "kind": "note", "thesis": THESIS,
+           "env": "prod" if live else "paper"}
+    if "note" not in row:
+        row["note"] = (f"pair {row.get('pair_id', '?')}: "
+                       f"{row.get('outcome', '?')}")
+    LIVE_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
+    with open(LIVE_JOURNAL, "a") as f:
+        f.write(json.dumps(row) + "\n")
+
+
+def _load_registry():
+    if not PAIRS_FILE.exists():
+        return []
+    return json.loads(PAIRS_FILE.read_text())
+
+
+def _load_candidates():
+    if not CANDIDATES_FILE.exists():
+        return []
+    rows = []
+    for line in CANDIDATES_FILE.read_text().splitlines():
+        if not line.strip():
+            continue
+        try:
+            obj = json.loads(line)
+        except Exception:
+            # A corrupt line is skipped, never fatal: lookup must
+            # still resolve the intact rows.
+            continue
+        # Valid non-object JSON (null, [], 0, "...") parses without
+        # raising but is not a pair record — skip it, or _same_identity
+        # crashes on r.get(...) with AttributeError.
+        if isinstance(obj, dict):
+            rows.append(obj)
+    return rows
+
+
+def _norm_ticker(t):
+    """Normalized Kalshi ticker for identity matching (strip + upper),
+    or None when absent/blank."""
+    v = _norm_str(t)
+    return v.upper() if v else None
+
+
+def _norm_name(n):
+    """Normalized pair name for identity matching (strip + lower),
+    or None when absent/blank."""
+    v = _norm_str(n)
+    return v.lower() if v else None
+
+
+def _same_identity(a, b):
+    """True when two pair records are the same pair (a later row
+    supersedes the earlier one). Tickers are the strong identity:
+    when both rows carry one, they must agree — and each PMUS slug
+    field is compared against ITSELF (yes-vs-yes, no-vs-no), so a
+    REJECTED row carrying only a no_slug still matches the VERIFIED
+    row, while two distinct pairs sharing a ticker but differing on
+    either slug stay distinct. When at most one row carries a
+    ticker, equal names match. A row missing a field never blocks a
+    match on the field it does carry."""
+    ta, tb = _norm_ticker(a.get("kalshi_ticker")), _norm_ticker(b.get("kalshi_ticker"))
+    if ta and tb:
+        if ta != tb:
+            return False
+        for key in ("pmus_yes_slug", "pmus_no_slug"):
+            va, vb = a.get(key), b.get(key)
+            if va and vb and va != vb:
+                return False
+        return True
+    na, nb = _norm_name(a.get("name")), _norm_name(b.get("name"))
+    if na and nb and na == nb:
+        return True
+    return False
+
+
+def _merge_records(old, new):
+    """Merge a later row over an earlier one: the later row's present
+    fields win; fields it is silent on (missing, None, or blank
+    string) keep the earlier row's value. A sparse later row — e.g.
+    a promotion-schema candidate carrying only `pmus_slug` and no
+    `name`, `resolution`, or yes/no slugs — must not erase the
+    registry row's identity fields: wholesale replacement made 6 of
+    13 registry pairs unfindable by name (FOMC H25/H0, OH/GA/MN/NH
+    Senate) and degraded their verify record to the sparse row."""
+    merged = dict(old)
+    for k, v in new.items():
+        if v is None:
+            continue
+        if isinstance(v, str) and not v.strip():
+            continue
+        merged[k] = v
+    return merged
+
+
+def _deduped_records():
+    """One row per pair identity, latest row wins — merged, not
+    replaced.
+
+    Registry rows first, then candidates in file order (append-only,
+    so a later REJECTED row supersedes an earlier VERIFIED one — even
+    across a ticker case mismatch or a name-only row). Merge keeps
+    the earlier row's fields where the later row is silent, so a
+    sparse candidate cannot erase a registry name, slug, or wording;
+    the later row's status and any field it does carry still win. A
+    ticker that pairs against two different PMUS slugs keeps both
+    rows (distinct pairs): a slug-less later row merges into each
+    matching row instead of collapsing them into one. Non-VERIFIED
+    rows stay in the pool so verify_pair can report their status
+    instead of "no record"."""
+    records = []
+    for row in list(_load_registry()) + _load_candidates():
+        matched = False
+        merged_records = []
+        for r in records:
+            if _same_identity(r, row):
+                merged_records.append(_merge_records(r, row))
+                matched = True
+            else:
+                merged_records.append(r)
+        if not matched:
+            merged_records.append(row)
+        records = merged_records
+    return records
+
+
+def _lookup_pair(key):
+    """Non-dying pair lookup by name (exact, then unique substring) or
+    Kalshi ticker. Returns the record dict or None. Single lookup
+    implementation (find_pair is the dying wrapper around it).
+
+    Fail-closed on ambiguity: an exact name/ticker or a substring
+    matching more than one record returns None (the caller dies
+    rather than trading the wrong pair). A VERIFIED record does not
+    outrank a REJECTED one on substring match — distinct pairs
+    sharing a substring are genuinely ambiguous, and the dedup
+    already lets a later REJECTED row supersede the same pair."""
+    if not key or not str(key).strip():
+        return None
+    k = str(key).strip().lower()
+    records = _deduped_records()
+    exact_name = [p for p in records
+                  if _norm_name(p.get("name")) == k]
+    if len(exact_name) == 1:
+        return exact_name[0]
+    if len(exact_name) > 1:
+        return None
+    exact_ticker = [p for p in records
+                    if _norm_ticker(p.get("kalshi_ticker")) == k.upper()]
+    if len(exact_ticker) == 1:
+        return exact_ticker[0]
+    if len(exact_ticker) > 1:
+        return None
+    subs = [p for p in records if k in (p.get("name") or "").lower()]
+    if len(subs) == 1:
+        return subs[0]
+    return None
+
+
+def _load_s39():
+    """S-039 rules dataset (results/s39_rules_first.json).
+
+    Returns (mapping, status): mapping is normalized kalshi_ticker ->
+    (verdict, divergence); status is "ok", "missing", or "corrupt"
+    (unparseable, wrong shape, empty, any row lacking a usable
+    kalshi_ticker/verdict — a silently dropped row could erase a
+    DIVERGENT block — or duplicate tickers with conflicting
+    verdicts). Whitespace-only tickers are corrupt, not empty keys;
+    verdicts are normalized (strip + upper) so incidental whitespace
+    never fails a real EQUIVALENT closed. The caller FAILs closed on
+    anything but "ok": the dataset already overturned registry
+    "Equivalent" claims, so a missing cross-check cannot be treated
+    as a pass.
+    """
+    if not S39_FILE.exists():
+        return None, "missing"
+    try:
+        d = json.loads(S39_FILE.read_text())
+        pairs = d["pairs"]
+        if not isinstance(pairs, list) or not pairs:
+            return None, "corrupt"
+        out = {}
+        for p in pairs:
+            t = _norm_ticker(p.get("kalshi_ticker"))
+            verdict = p.get("verdict")
+            if t is None or not isinstance(verdict, str) \
+                    or not verdict.strip():
+                return None, "corrupt"
+            verdict = verdict.strip().upper()
+            if t in out and out[t][0] != verdict:
+                return None, "corrupt"
+            out[t] = (verdict, p.get("divergence") or "")
+    except Exception:
+        return None, "corrupt"
+    return out, "ok"
+
+
+def verify_pair(pair_id):
+    """Settlement-equivalence gate for one pair. Returns a dict with
+    "verdict" PASS/FAIL, "reasons" (every check, pass or fail), and
+    "evidence" (what the verdict rests on).
+
+    PASS requires ALL of:
+      (a) the pair record exists and is VERIFIED — and, for a dict
+          input, no later registry/candidate row supersedes it with
+          a non-VERIFIED status;
+      (b) BOTH resolution wordings are attached on the record
+          (registry `resolution` covering both venues, or a candidate
+          record's kalshi_rules + pmus_description);
+      (c) an explicit equivalence verdict on the record (the text
+          states "Equivalent" and does not state divergence);
+      (d) the S-039 dataset, when present, does not overturn the
+          claim: a DIVERGENT verdict there FAILs the pair — the
+          registry's "Equivalent" was written before the contract
+          text was actually compared, and S-039 found 0 EQUIVALENT
+          of 5 on that comparison;
+      (e) both PMUS slugs are present — without a complementary
+          no_slug the pair is unquotable (quote_both fails it
+          closed), so verify must not PASS it either.
+    Overlap (same event, same slug family) is never equivalence: a
+    record with matching tickers but no equivalence documentation
+    FAILs. `pair_id` may be a pair name, a Kalshi ticker, or a pair
+    record dict (for FLAG records / tests carrying their own docs).
+    """
+    reasons = []
+    evidence = {}
+    if isinstance(pair_id, dict):
+        pair = pair_id
+        label = pair.get("name") or pair.get("kalshi_ticker") or "?"
+    else:
+        pair = _lookup_pair(pair_id)
+        label = str(pair_id)
+    if pair is None:
+        return {"pair": label, "verdict": "FAIL",
+                "reasons": [f"no pair record found for {label!r}"],
+                "evidence": evidence}
+    evidence["name"] = pair.get("name")
+    evidence["kalshi_ticker"] = pair.get("kalshi_ticker")
+
+    # (a) VERIFIED status.
+    if pair.get("status") != "VERIFIED":
+        reasons.append(f"FAIL: status is {pair.get('status')!r}, not "
+                       f"'VERIFIED' — unverified pairs never trade")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    reasons.append("status VERIFIED")
+    if pair.get("verified"):
+        evidence["verified"] = pair.get("verified")
+        reasons.append(f"verified {pair.get('verified')}")
+    # A dict input carries its own docs — cross-check it against
+    # the deduped record pool: a later REJECTED row for the same
+    # pair (same identity, different object) supersedes the dict's
+    # claim even if the dict itself still says VERIFIED. (For
+    # name/ticker inputs the pair IS the deduped record, so the
+    # `is not pair` guard skips this.)
+    for _known in _deduped_records():
+        if _known is not pair and _same_identity(_known, pair):
+            if _known.get("status") != "VERIFIED":
+                reasons.append(
+                    "FAIL: a later record for this pair has status "
+                    f"{_known.get('status')!r} — the dict's VERIFIED "
+                    f"claim is superseded")
+                return {"pair": label, "verdict": "FAIL",
+                        "reasons": reasons, "evidence": evidence}
+            break
+
+    # (b) Both resolution wordings attached. Non-string values
+    # (e.g. a JSON number) are treated as absent, never .lower()'d.
+    def _str_field(key):
+        v = pair.get(key)
+        return v if isinstance(v, str) else ""
+
+    resolution = _str_field("resolution")
+    kalshi_rules = _str_field("kalshi_rules")
+    pmus_desc = _str_field("pmus_description")
+    notes = _str_field("notes")
+    if kalshi_rules and pmus_desc:
+        evidence["wordings"] = "kalshi_rules + pmus_description"
+        reasons.append("both resolution wordings attached "
+                       "(kalshi_rules + pmus_description)")
+    elif resolution and "kalshi" in resolution.lower() \
+            and "pmus" in resolution.lower():
+        evidence["wordings"] = "resolution (both venues)"
+        reasons.append("both resolution wordings attached "
+                       "(combined `resolution` text)")
+    else:
+        reasons.append("FAIL: resolution wordings not attached — need "
+                       "both venues' wording (`resolution` covering "
+                       "Kalshi + PMUS, or kalshi_rules + "
+                       "pmus_description)")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+
+    # (c) Explicit equivalence verdict on the record. Free-text
+    # substring matching is not a verdict: "non-equivalent",
+    # "almost equivalent", or an incidental "equivalent" in other
+    # wording would all pass a naive `"equivalent" in text` check.
+    # The checks run on the RAW resolution text — parentheticals are
+    # never stripped first, because stripping turns a qualified
+    # verdict into a bare one ("Equivalent (divergent fallback)."
+    # must FAIL, not PASS). In order:
+    #   1. a `divergence` field on the record itself FAILs;
+    #   2. any negation/divergence wording ANYWHERE in the raw
+    #      resolution FAILs (checked in every branch, including
+    #      when a structured field says EQUIVALENT);
+    #   3. a structured `settlement_equivalence` field (the ONE
+    #      structured key), when present, decides exactly — only
+    #      the literal "EQUIVALENT" passes; any other value,
+    #      including a boolean False, FAILs closed;
+    #   4. otherwise the prose must state equivalence as a STANDALONE
+    #      sentence ("Equivalent.") — a bare verdict, not a modifier
+    #      ("not/almost/nearly equivalent") and not an incidental
+    #      mention inside another sentence.
+    if pair.get("divergence"):
+        reasons.append("FAIL: record carries a divergence note: "
+                       f"{str(pair.get('divergence'))[:160]}")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    raw = " ".join([resolution, kalshi_rules, pmus_desc,
+                     notes]).lower()
+    neg = re.compile(r"\b(divergent|non[\s\-]?equivalent"
+                     r"|inequivalent|not\s+\w+\s+equivalent"
+                     r"|not\s+equivalent|never\s+equivalent"
+                     r"|no\s+equivalence|almost\s+equivalent"
+                     r"|nearly\s+equivalent|hardly\s+equivalent"
+                     r"|barely\s+equivalent|partially\s+equivalent"
+                     r"|whether\s+equivalent|unverified\s+whether"
+                     r")\b")
+    if neg.search(raw):
+        reasons.append("FAIL: record states divergence / "
+                       "non-equivalence")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    if "settlement_equivalence" in pair \
+            and pair["settlement_equivalence"] is not None:
+        sev = pair["settlement_equivalence"]
+        if not isinstance(sev, str) or sev.strip().upper() != "EQUIVALENT":
+            reasons.append("FAIL: structured equivalence field is "
+                           f"{sev!r} — not an EQUIVALENT verdict")
+            return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                    "evidence": evidence}
+        reasons.append("record states equivalence explicitly "
+                       "(structured field)")
+    else:
+        # The positive verdict sentence is read from `resolution`
+        # only — notes/rules/desc are scanned for negations above,
+        # but must not mint a verdict on their own.
+        sentences = [s.strip()
+                     for s in re.split(r"[.;]", resolution.lower())]
+        if not any(s == "equivalent" for s in sentences):
+            reasons.append("FAIL: no explicit equivalence verdict on "
+                           "the record — a standalone 'Equivalent.' "
+                           "sentence is required; overlap is not "
+                           "equivalence")
+            return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                    "evidence": evidence}
+        reasons.append("record states equivalence explicitly "
+                       "(standalone verdict sentence)")
+
+    # (e) Both PMUS slugs present: without a complementary no_slug
+    # the PMUS leg would require shorting YES, so the pair is
+    # unquotable at any size — verify must not PASS it.
+    if not pair.get("pmus_yes_slug") or not pair.get("pmus_no_slug"):
+        reasons.append("FAIL: pair record is missing a PMUS slug "
+                       "(need pmus_yes_slug + pmus_no_slug) — "
+                       "unquotable, never trades")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    reasons.append("both PMUS slugs present")
+
+    # (d) S-039 cross-check: a DIVERGENT verdict on the actual
+    # contract text overturns the registry claim. Fail closed: a
+    # missing/corrupt dataset, a missing ticker, or a present-but-
+    # unresolved verdict FAILs — the dataset already overturned
+    # registry claims, so an unavailable cross-check cannot be read
+    # as a pass. A pair the dataset never screened (it covered 5
+    # pairs only) is the one case that passes on the registry
+    # record alone.
+    ticker = _norm_ticker(pair.get("kalshi_ticker"))
+    if ticker is None:
+        reasons.append("FAIL: pair record has no kalshi_ticker — the "
+                       "S-039 cross-check cannot run; fail closed")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    s39, s39_status = _load_s39()
+    if s39_status != "ok":
+        reasons.append(f"FAIL: S-039 cross-check unavailable "
+                       f"({s39_status}) — cannot confirm the registry "
+                       f"claim was not overturned; fail closed")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    verdict, divergence = s39.get(ticker, (None, ""))
+    if verdict == "DIVERGENT":
+        reasons.append(
+            "FAIL: S-039 rules dataset marks this pair DIVERGENT "
+            f"({(divergence or '')[:160]}) — the registry "
+            "'Equivalent' claim is overturned on the actual "
+            "contract text; needs fresh per-pair re-verification")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+    if verdict == "EQUIVALENT":
+        reasons.append("S-039 dataset agrees: EQUIVALENT")
+    elif verdict is None:
+        reasons.append("note: pair not in the S-039 dataset "
+                       "(screened 5 pairs only)")
+    else:
+        reasons.append(f"FAIL: S-039 verdict for this pair is "
+                       f"{verdict!r} — unresolved, not equivalence")
+        return {"pair": label, "verdict": "FAIL", "reasons": reasons,
+                "evidence": evidence}
+
+    return {"pair": label, "verdict": "PASS", "reasons": reasons,
+            "evidence": evidence}
+
+
 def _attempt(label, fn):
     """Run fn(). Returns (ok, ambiguous, reason).
 
@@ -113,94 +655,237 @@ def _read_or_abort(label, fn):
         return None, f"{label}: {type(e).__name__}: {e}"
 
 
-def load_pairs():
-    if not PAIRS_FILE.exists():
-        die(f"no pairs file at {PAIRS_FILE}")
-    return json.loads(PAIRS_FILE.read_text())
-
-
-def find_pair(pairs, name):
+def find_pair(name):
+    """Dying wrapper around _lookup_pair (single lookup
+    implementation)."""
     if not name or not name.strip():
         die("pair name required")
-    nl = name.strip().lower()
-    exact = [p for p in pairs if p["name"].lower() == nl]
-    if exact:
-        return exact[0]
-    subs = [p for p in pairs if nl in p["name"].lower()]
-    if len(subs) == 1:
-        return subs[0]
-    if subs:
-        die(f"ambiguous {name!r}: matches "
-            f"{[p['name'] for p in subs]} -- be more specific")
-    die(f"no pair matching {name!r} in {PAIRS_FILE}")
-
-
-def fresh_edge(pair, count):
-    """Recompute the pair edge from live books on both venues.
-
-    Returns dict with dir edges, leg quotes, and fees, or dies with the
-    reason (book not open, one-sided, fetch failure).
+    p = _lookup_pair(name)
+    if p is None:
+        die(f"no pair matching {name!r} (or ambiguous) in {PAIRS_FILE}")
+    return p
+
+
+def quote_both(pair, size, books=None, when=None):
+    """Live orderbook read on BOTH venues at the requested size.
+
+    Returns a dict with executable bid/ask per leg, per-direction
+    net edge at execution (after fees, both legs — fee regime for
+    `when`, default today, via pmus_pairs.pmus_fee_cents), and
+    "quotable" True/False with "reasons".
+
+    quotable is False (fail closed) when: either market is not open;
+    a needed executable price is missing (one-sided book); or contra
+    depth at the executable price is < size — or unknown (a None
+    depth is unverifiable, never treated as sufficient). Each
+    direction is judged independently: dir A needs Kalshi YES-ask
+    depth (size behind the best NO bid) + PMUS no-ask depth; dir B
+    needs PMUS yes-ask depth + Kalshi NO-ask depth (size behind the
+    best YES bid). At least one direction must be fully quotable.
+
+    The edge is computed from EXECUTABLE asks only, so spread cost is
+    already inside it — there is no separate mid-based spread test.
+    A leg spread wider than MAX_SPREAD_WARN_C is reported in
+    "wide_spread" and journaled by the caller, not fatal by itself:
+    if the spread is too wide to hold the edge, the edge itself falls
+    below the bar at preflight.
+
+    `books` injects recorded books instead of live reads (dry-run /
+    selftest): {"kalshi": {"yes_bid","yes_ask","yes_bid_size",
+    "yes_ask_size"}, "pmus_yes": {"bid","ask","bid_size","ask_size"},
+    "pmus_no": {...}} with None for an unrecorded side/size. Never
+    dies — read failures, malformed pair records, and out-of-bounds
+    prices all come back as quotable=False.
     """
+    def _fail(reason):
+        return {"quotable": False,
+                "pair": pair.get("name", "?")
+                if isinstance(pair, dict) else "?",
+                "reasons": [reason],
+                "edge_a": float("-inf"), "edge_b": float("-inf")}
+
+    if not isinstance(pair, dict):
+        return _fail(f"pair record is not a dict "
+                     f"({type(pair).__name__}) — cannot quote")
+    for _key in ("name", "kalshi_ticker", "pmus_yes_slug",
+                 "pmus_no_slug"):
+        if not pair.get(_key):
+            return _fail(f"pair record is missing {_key!r} — cannot "
+                         f"quote")
+    if isinstance(size, bool) or not isinstance(size, (int, float)) \
+            or not math.isfinite(size) or size < 1:
+        return _fail(f"size {size!r} is not a tradeable count "
+                     f"(must be >= 1)")
     t = pair["kalshi_ticker"]
-    try:
-        yb_k, ya_k, yb_sz, ya_sz = kalshi.top_of_book(kalshi.client(), t)
-    except SystemExit as e:
-        die(f"kalshi book read failed for {t} (exit {e.code})")
-    except Exception as e:
-        die(f"kalshi book read failed for {t}: {type(e).__name__}: {e}")
-    if yb_k is None or ya_k is None:
-        die(f"kalshi book one-sided on {t}")
-    try:
-        bid_p, ask_p, _, _ = pmus.bbo(pair["pmus_yes_slug"])
-    except Exception as e:
-        die(f"pmus bbo read failed: {type(e).__name__}: {e}")
-    # One-sidedness is checked direction-aware below: each direction
-    # only needs its own two legs tradeable.
-    no_slug = pair.get("pmus_no_slug")
-    if not no_slug:
-        die(f"pair {pair['name']!r} has no pmus_no_slug — "
-            f"PMUS leg would require shorting YES")
-    try:
-        bid_no, ask_no, _, _ = pmus.bbo(no_slug)
-    except Exception as e:
-        die(f"pmus no-leg bbo read failed: {type(e).__name__}: {e}")
-    if ask_no is None:
-        die("pmus no-leg book not open")
-    # bid_no checked direction-aware in plan_legs: only Direction A
-    # unwinds via no_slug.
-
-    # Dir A: buy Kalshi YES @ ask + buy PMUS not-X @ ask
-    # Kalshi fee uses the real count: the per-order ceiling makes the
-    # per-contract fee lower for larger counts.
-    kfee_a = kalshi.taker_fee_cents(count, ya_k) / count
-    cost_a = ya_k + ask_no
-    fee_a = kfee_a + pmus_fee_cents(ask_no / 100)
-    edge_a = round(100 - cost_a - fee_a, 2)
-    # Dir B: buy PMUS YES @ ask + buy Kalshi NO @ (100 - yes_bid)
-    # If the yes-leg book is one-sided, direction B is unavailable.
-    if ask_p is None:
-        edge_b = float("-inf")
-        fee_b = 0.0
+    reasons = []
+    if books is not None:
+        k = books.get("kalshi") or {}
+        py = books.get("pmus_yes") or {}
+        pn = books.get("pmus_no") or {}
+        yb_k, ya_k = k.get("yes_bid"), k.get("yes_ask")
+        yb_sz, ya_sz = k.get("yes_bid_size"), k.get("yes_ask_size")
+        bid_p, ask_p = py.get("bid"), py.get("ask")
+        bsz_p, asz_p = py.get("bid_size"), py.get("ask_size")
+        bid_no, ask_no = pn.get("bid"), pn.get("ask")
+        bsz_no, asz_no = pn.get("bid_size"), pn.get("ask_size")
     else:
+        try:
+            yb_k, ya_k, yb_sz, ya_sz = kalshi.top_of_book(kalshi.client(), t)
+        except (Exception, SystemExit) as e:
+            return _fail(f"kalshi book read failed for {t}: "
+                         f"{type(e).__name__}: {e}")
+        try:
+            bid_p, ask_p, bsz_p, asz_p = pmus.bbo(pair["pmus_yes_slug"])
+        except (Exception, SystemExit) as e:
+            return _fail(f"pmus bbo read failed: {type(e).__name__}: {e}")
+        no_slug = pair["pmus_no_slug"]
+        try:
+            bid_no, ask_no, bsz_no, asz_no = pmus.bbo(no_slug)
+        except (Exception, SystemExit) as e:
+            return _fail(f"pmus no-leg bbo read failed: "
+                         f"{type(e).__name__}: {e}")
+
+    # Sanitize with the module-level _px/_sz: only finite numbers
+    # in (0, 100) are prices; only finite numbers >= 0 are sizes.
+    # Anything else (None, NaN, a string from a malformed book,
+    # yb_k == 100) becomes None, so the direction fails quotability
+    # instead of feeding fee math a nonsense price or raising
+    # TypeError mid-computation.
+    yb_k, ya_k = _px(yb_k), _px(ya_k)
+    bid_p, ask_p = _px(bid_p), _px(ask_p)
+    bid_no, ask_no = _px(bid_no), _px(ask_no)
+    yb_sz, ya_sz = _sz(yb_sz), _sz(ya_sz)
+    bsz_p, asz_p = _sz(bsz_p), _sz(asz_p)
+    bsz_no, asz_no = _sz(bsz_no), _sz(asz_no)
+
+    # Per-direction quotability: price present AND contra depth >= size.
+    # Kalshi YES-ask depth is the size behind the best NO bid (ya_sz
+    # from top_of_book); Kalshi NO-ask depth is the YES-bid size.
+    def _depth_ok(depth):
+        return depth is not None and depth >= size
+
+    def _contra_ok(px, sz, label):
+        """One contra-leg check: executable price present AND depth
+        at size. Returns (ok, reason)."""
+        if px is None:
+            return False, f"{label}: no executable price"
+        if not _depth_ok(sz):
+            return False, (f"{label}: depth {sz} < {size} "
+                           f"(or unknown)")
+        return True, ""
+
+    dir_a_ok, dir_b_ok = True, True
+    for _ok, _why in (
+            _contra_ok(ya_k, ya_sz, "dir A: Kalshi YES ask"),
+            _contra_ok(ask_no, asz_no, "dir A: PMUS no-leg ask")):
+        if not _ok:
+            dir_a_ok = False
+            reasons.append(_why)
+    for _ok, _why in (
+            _contra_ok(ask_p, asz_p, "dir B: PMUS yes-leg ask"),
+            _contra_ok(yb_k, yb_sz, "dir B: Kalshi NO ask")):
+        if not _ok:
+            dir_b_ok = False
+            reasons.append(_why)
+    if bid_no is None and dir_a_ok:
+        # Dir A unwinds by selling the no-leg back; a one-sided
+        # no-leg book now means a guaranteed unwind problem later.
+        # The unwind must also exit at SIZE: a 1x bid cannot unwind
+        # a 10x leg (PMUS has no cancel command, so the remainder
+        # would rest GTC unhedged). shares() maps <= 0 to None, so
+        # None here means unknown or zero — both fail closed.
+        dir_a_ok = False
+        reasons.append("dir A: PMUS no-leg book one-sided — leg 1 "
+                       "would be unwindable")
+    if bid_no is not None and not _depth_ok(bsz_no) and dir_a_ok:
+        dir_a_ok = False
+        reasons.append(f"dir A: PMUS no-leg bid depth {bsz_no} < {size} "
+                       f"— leg 1 would be unwindable at size")
+    if bid_p is None and dir_b_ok:
+        dir_b_ok = False
+        reasons.append("dir B: PMUS yes-leg book one-sided — leg 1 "
+                       "would be unwindable")
+    if bid_p is not None and not _depth_ok(bsz_p) and dir_b_ok:
+        dir_b_ok = False
+        reasons.append(f"dir B: PMUS yes-leg bid depth {bsz_p} < {size} "
+                       f"— leg 1 would be unwindable at size")
+
+    # Edge math (same as pmus_pairs.check_pair), per contract.
+    # Kalshi fee is per-order ceil'd, amortized over `size`.
+    edge_a = float("-inf")
+    fee_a = 0.0
+    if ya_k is not None and ask_no is not None:
+        kfee_a = kalshi.taker_fee_cents(size, ya_k) / size
+        fee_a = kfee_a + pmus_fee_cents(ask_no / 100, when)
+        edge_a = round(100 - (ya_k + ask_no) - fee_a, 2)
+    edge_b = float("-inf")
+    fee_b = 0.0
+    if ask_p is not None and yb_k is not None:
         no_k_ask = 100 - yb_k
-        cost_b = ask_p + no_k_ask
-        fee_b = (pmus_fee_cents(ask_p / 100)
-                 + kalshi.taker_fee_cents(count, no_k_ask) / count)
-        edge_b = round(100 - cost_b - fee_b, 2)
+        fee_b = (pmus_fee_cents(ask_p / 100, when)
+                 + kalshi.taker_fee_cents(size, no_k_ask) / size)
+        edge_b = round(100 - (ask_p + no_k_ask) - fee_b, 2)
+
+    spreads = {}
+    if yb_k is not None and ya_k is not None:
+        spreads["kalshi"] = ya_k - yb_k
+    if bid_p is not None and ask_p is not None:
+        spreads["pmus_yes"] = ask_p - bid_p
+    if bid_no is not None and ask_no is not None:
+        spreads["pmus_no"] = ask_no - bid_no
+    wide = {k: v for k, v in spreads.items() if v > MAX_SPREAD_WARN_C}
+
+    quotable = dir_a_ok or dir_b_ok
+    if quotable:
+        reasons.append(f"quotable at {size}x via "
+                       f"{'A' if dir_a_ok else ''}"
+                       f"{' + B' if dir_a_ok and dir_b_ok else ''}"
+                       f"{'B' if dir_b_ok and not dir_a_ok else ''}")
     return {
+        "quotable": quotable, "reasons": reasons,
+        "pair": pair["name"], "size": size,
         "yb_k": yb_k, "ya_k": ya_k, "yb_sz": yb_sz, "ya_sz": ya_sz,
         "bid_p": bid_p, "ask_p": ask_p, "bid_no": bid_no, "ask_no": ask_no,
+        "bid_sz_p": bsz_p, "ask_sz_p": asz_p,
+        "bid_sz_no": bsz_no, "ask_sz_no": asz_no,
+        "dir_a_ok": dir_a_ok, "dir_b_ok": dir_b_ok,
         "edge_a": edge_a, "edge_b": edge_b,
         "fee_a": fee_a, "fee_b": fee_b,
+        "spreads": spreads, "wide_spread": wide,
     }
 
 
-def plan_legs(pair, edge, count):
-    """Pick direction and build concrete leg specs. Dies if no edge."""
-    if edge["edge_a"] >= edge["edge_b"]:
-        direction, edge_c, fee_c = "A", edge["edge_a"], edge["fee_a"]
+def plan_legs(pair, edge, count, direction=None):
+    """Pick direction and build concrete leg specs. Dies if no edge.
+
+    Only directions quote_both() judged quotable at size are eligible:
+    a direction whose edge is computable but whose depth failed is
+    never planned. `direction` (from a FLAG record) forces that
+    direction; otherwise the higher-edge quotable direction wins.
+    """
+    eligible = []
+    # Defaults are False (fail closed): a quote dict that never
+    # judged a direction quotable must not plan it. Edges must be
+    # finite numbers — a NaN edge would poison max() and pick a
+    # dead direction over a live one.
+    def _edge_ok(e):
+        return (isinstance(e, (int, float)) and not isinstance(e, bool)
+                and math.isfinite(e) and e != float("-inf"))
+
+    if edge.get("dir_a_ok", False) and _edge_ok(edge.get("edge_a")):
+        eligible.append(("A", edge["edge_a"], edge["fee_a"]))
+    if edge.get("dir_b_ok", False) and _edge_ok(edge.get("edge_b")):
+        eligible.append(("B", edge["edge_b"], edge["fee_b"]))
+    if not eligible:
+        die("no quotable direction at size: " + "; ".join(
+            edge.get("reasons", ["unknown"])))
+    if direction is not None:
+        pick = [e for e in eligible if e[0] == direction]
+        if not pick:
+            die(f"FLAG direction {direction} is not quotable at size")
+        direction, edge_c, fee_c = pick[0]
     else:
-        direction, edge_c, fee_c = "B", edge["edge_b"], edge["fee_b"]
+        direction, edge_c, fee_c = max(eligible, key=lambda e: e[1])
     if direction == "A":
         if edge["bid_no"] is None or edge["ask_no"] is None:
             # Leg 1 buys no_slug; the unwind sells it back. One-sided
@@ -227,12 +912,20 @@ def plan_legs(pair, edge, count):
             "premium_cents": premium}
 
 
-def preflight(pair, plan, count, min_edge):
-    """All checks that can run before any order. Dies on first failure."""
-    kalshi.check_thesis(THESIS)  # raises SystemExit if not LIVE-ARMED
+def preflight(pair, plan, count, min_edge, check_thesis=True):
+    """All checks that can run before any order. Dies on first failure.
+
+    `check_thesis=False` skips the LIVE-ARMED gate: the dry-preflight
+    retry inside execute_pair re-runs the kill-switch + edge checks
+    on the fresh plan, but a dry/paper run must not newly require
+    arming (cmd_pair already checked arming for real runs)."""
+    if check_thesis:
+        kalshi.check_thesis(THESIS)  # raises SystemExit if not LIVE-ARMED
     if kalshi.KILL_SWITCH.exists():
         die(f"kill switch engaged ({kalshi.KILL_SWITCH} exists) — no orders")
-    if plan["edge_c"] < min_edge:
+    # Negated comparison: a NaN edge (or NaN bar) fails CLOSED instead
+    # of passing a `<` test that is False for NaN.
+    if not (plan["edge_c"] >= min_edge):
         die(f"edge {plan['edge_c']}c < min-edge {min_edge}c "
             f"(dir {plan['direction']}) — market moved, aborting")
     if plan["premium_cents"] > MAX_PAIR_PREMIUM_CENTS:
@@ -273,8 +966,137 @@ def _poll_fill(read_delta_fn, target, tries=8):
     return last, None
 
 
-def execute_pair(pair, plan, count, live):
-    """Atomic pair execution with leg-risk unwind. Returns True on fill.
+def _live_note_fields(pair, plan, count, outcome, live, extra=None,
+                      fee_count=None, extra_fees_c=0.0):
+    """Structured fields for a live-journal note row (price, size,
+    fees per leg, net edge at execution). `fee_count` is the contract
+    count the per-order Kalshi fee was ceil'd on (the FILLED leg
+    count on partial fills, not the requested count — Kalshi charges
+    on filled contracts). A fee_count below 1 logs a 0.0 Kalshi fee
+    instead of dividing by zero (an aborted/zero-fill row has no
+    Kalshi fee to report).
+    `net_edge_c` is recomputed at the logged fee_count whenever it
+    differs from the requested count, so the edge and the fees on
+    the same row always describe the same fill (the plan edge was
+    computed at the requested count). `fee_count` is logged on the
+    row so the basis is auditable.
+    `extra_fees_c` records fees paid beyond the per-pair figure —
+    the leg-1 PMUS buy fees on unwound shares plus the unwind sell
+    fees — so unwound trades never hide fees paid. `fees_c_total`
+    is the total fees actually paid on the executed quantity:
+    per-pair fees x fee_count, plus extra_fees_c (0.0 when nothing
+    executed). Fees use today's regime (the live trade date)."""
+    kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
+    fc = fee_count if fee_count is not None else count
+    if not isinstance(fc, (int, float)) or isinstance(fc, bool) or fc < 1:
+        k_fee = 0.0
+        fc_paid = 0
+    else:
+        k_fee = kalshi.taker_fee_cents(fc, kl["price_c"]) / fc
+        fc_paid = fc
+    p_fee = pmus_fee_cents(pl["price_c"] / 100)
+    if isinstance(fc, (int, float)) and not isinstance(fc, bool) \
+            and fc >= 1 and fc != count:
+        edge_c = round(100 - (kl["price_c"] + pl["price_c"])
+                       - (k_fee + p_fee), 2)
+    else:
+        edge_c = plan["edge_c"]
+    fees_total = round((k_fee + p_fee) * fc_paid + extra_fees_c, 2)
+    row = {
+        "pair_id": f"{pair['name']}|dir{plan['direction']}|{count}x"
+                   f"|{_RUN_ID}",
+        "pair": pair["name"], "direction": plan["direction"],
+        "outcome": outcome,
+        "kalshi_leg": {"ticker": kl["ticker"], "side": kl["side"],
+                       "action": kl["action"], "price_c": kl["price_c"],
+                       "fee_c_per_contract": round(k_fee, 2)},
+        "pmus_leg": {"slug": pl["slug"], "action": pl["action"],
+                     "price_c": pl["price_c"],
+                     "fee_c_per_share": p_fee},
+        "count": count, "fee_count": fc, "net_edge_c": edge_c,
+        "fees_c_per_pair": round(k_fee + p_fee, 2),
+        "extra_fees_c": round(extra_fees_c, 2),
+        "fees_c_total": fees_total,
+        "note": (f"pair {pair['name']} dir {plan['direction']} {count}x: "
+                 f"{outcome}; K {kl['ticker']} {kl['side']} "
+                 f"@{kl['price_c']}c + P {pl['slug']} "
+                 f"@{pl['price_c']}c; fees {k_fee:.2f}+{p_fee}c; "
+                 f"net edge {edge_c}c"),
+    }
+    if extra:
+        row.update(extra)
+    journal_live_note(row, live)
+    return row
+
+
+def _retry_edge_now(leg1_price_c, leg2_price_c, leg2_count, when=None):
+    """Recomputed net edge (per pair) for a leg-2 retry at a fresh
+    price, holding the filled leg-1 price fixed. Same direction, same
+    legs — only the leg-2 executable price moves. Leg 1 is the PMUS
+    leg, leg 2 the Kalshi leg, in both directions. `when` selects the
+    PMUS fee regime (fixture date on replays, today live)."""
+    k_fee = kalshi.taker_fee_cents(leg2_count, leg2_price_c) / leg2_count
+    p_fee = pmus_fee_cents(leg1_price_c / 100, when)
+    return round(100 - (leg1_price_c + leg2_price_c) - (k_fee + p_fee), 2)
+
+
+def _fresh_kalshi_leg2(c, ticker, direction, leg2_count, leg1_price_c,
+                       when=None):
+    """Fresh Kalshi leg-2 price + recomputed pair edge for a leg-2
+    retry, used by execute_pair (and unit-tested directly in the
+    selftest with a fake top_of_book).
+
+    Reads top_of_book directly on the existing client — NO PMUS
+    reads while holding unhedged leg-1 exposure (a PMUS outage must
+    not veto a Kalshi hedge). Gates ONLY on the Kalshi leg in
+    `direction` (contra price present AND contra depth >=
+    leg2_count): leg 1 already filled, so the PMUS entry depth is
+    not re-required. Every value is sanitized with the module-level
+    _px/_sz before ANY arithmetic: a NaN, non-numeric, boolean, or
+    out-of-bounds price/depth, a leg2_count < 1, or a read failure
+    returns (None, None) — this helper NEVER raises, so it cannot
+    kill the process mid-retry and strand an unhedged leg 1.
+    Returns (price_c, edge_c), or (None, None) when the Kalshi leg
+    is not retryable at size.
+    """
+    if not isinstance(leg2_count, (int, float)) \
+            or isinstance(leg2_count, bool) \
+            or not math.isfinite(leg2_count) or leg2_count < 1:
+        return None, None
+    try:
+        yb, ya, yb_sz, ya_sz = kalshi.top_of_book(c, ticker)
+    except (Exception, SystemExit):
+        return None, None
+    if direction == "A":
+        px, depth = _px(ya), _sz(ya_sz)
+    else:
+        # 100 - yb only after confirming yb is a real number: a
+        # string/bool/NaN must never reach the subtraction.
+        yb_num = yb if (isinstance(yb, (int, float))
+                        and not isinstance(yb, bool)
+                        and math.isfinite(yb)) else None
+        px = _px(100 - yb_num) if yb_num is not None else None
+        depth = _sz(yb_sz)
+    if px is None or depth is None or depth < leg2_count:
+        return None, None
+    return px, _retry_edge_now(leg1_price_c, px, leg2_count, when=when)
+
+
+def execute_pair(pair, plan, count, live, direction=None,
+                 min_edge=DEFAULT_MIN_EDGE_C):
+    """Atomic pair execution with leg-risk unwind.
+
+    Returns (ok, status): ok True only on a hedged fill
+    ("complete", "complete-after-unwind") or a clean dry run
+    ("dry-run-ok"); ok False on a clean abort ("aborted") or when a
+    human must intervene ("manual", never auto-retried). The tuple
+    contract is deliberate: a bare truthy "manual" string would let
+    a caller mistake an unhedged failure for a fill — callers must
+    unpack and check ok.
+
+    `min_edge` is the FULL entry bar: the dry-preflight retry
+    re-plans at min_edge, never at the 2c leg-2 concession — the
+    concession applies only once leg 1 is filled.
 
     Invariants:
     - Never place leg 2 unless leg 1's fill is VERIFIED (polled, not a
@@ -283,43 +1105,130 @@ def execute_pair(pair, plan, count, live):
       AMBIGUOUS: resolve via positions before deciding nothing placed.
     - Never leave a placed-but-unverifiable leg without a loud manual
       flag. Every network read is guarded.
+    - Refusal re-attempt (Nov 4 rule): a clean refusal is re-attempted
+      ONCE at the fresh executable price iff the recomputed net edge
+      still clears the bar — min_edge before any capital commits,
+      RETRY_MIN_EDGE_C (2c) once leg 1 is filled; otherwise halt
+      with a journal note. Pre-placement refusals re-run the dry
+      preflight on a fresh plan in the SAME direction (a FLAG-forced
+      direction is never flipped on retry); a leg-2 refusal retries
+      at the fresh leg-2 price in the SAME direction, then unwinds
+      leg 1 if it fails.
     """
     kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
     c = kalshi.client()
-    pid = f"{pair['name']}|dir{plan['direction']}|{count}x"
+    pid = (f"{pair['name']}|dir{plan['direction']}|{count}x|{_RUN_ID}")
 
     def abort(stage, reason):
         journal_pair({"etype": "abort", "pair_id": pid,
                       "stage": stage, "reason": reason})
+        # fee_count=0: aborts happen before any placement (or with
+        # no fill), so no fees were paid on this attempt.
+        _live_note_fields(pair, plan, count, f"aborted:{stage}", live,
+                          {"reason": reason}, fee_count=0)
         print(f"PAIR ABORTED [{stage}]: {reason}")
-        return False
+        return False, "aborted"
 
     def manual(reason):
+        # Print FIRST: a journal-write OSError must never suppress
+        # the operator alert.
+        print(f"MANUAL INTERVENTION REQUIRED: {reason}")
         journal_pair({"etype": "UNWIND_FAILED", "pair_id": pid,
                       "reason": reason})
-        print(f"MANUAL INTERVENTION REQUIRED: {reason}")
-        return False
+        # fee_count=0: a manual case is unverifiable by definition,
+        # so no fee total is claimed — the pair journal holds the
+        # ambiguity, not a made-up number.
+        _live_note_fields(pair, plan, count, "MANUAL_INTERVENTION", live,
+                          {"reason": reason}, fee_count=0)
+        return False, "manual"
 
     journal_pair({"etype": "plan", "pair_id": pid,
                   "pair": pair["name"], "direction": plan["direction"],
                   "edge_c": plan["edge_c"],
                   "kalshi_leg": kl, "pmus_leg": pl,
                   "live": live})
+    _live_note_fields(pair, plan, count, "planned", live)
 
     # Dry preflight both legs: catches refusals before capital commits.
-    # Runs in dry-run mode too (these are dry checks).
-    ok, ambig, reason = _attempt(
-        "dry pmus leg",
-        lambda: pmus.cmd_trade(pl["slug"], pl["action"], count,
-                               pl["price_c"], THESIS, False, True))
-    if not ok:
-        return abort("dry_pmus", reason)
-    ok, ambig, reason = _attempt(
-        "dry kalshi leg",
-        lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
-                             count, kl["price_c"], THESIS, False, True))
-    if not ok:
-        return abort("dry_kalshi", reason)
+    # Runs in dry-run mode too (these are dry checks). On a clean
+    # refusal, re-quote once and retry on a fresh plan iff the fresh
+    # net edge still clears the FULL entry bar min_edge (Nov 4 rule;
+    # the 2c concession applies only once leg 1 is filled).
+    def _dry_preflight():
+        ok, _ambig, reason = _attempt(
+            "dry pmus leg",
+            lambda: pmus.cmd_trade(pl["slug"], pl["action"], count,
+                                   pl["price_c"], THESIS, False, True))
+        if not ok:
+            return False, "dry_pmus", reason
+        ok, _ambig, reason = _attempt(
+            "dry kalshi leg",
+            lambda: kalshi.place(c, kl["ticker"], kl["side"], kl["action"],
+                                 count, kl["price_c"], THESIS, False, True))
+        if not ok:
+            return False, "dry_kalshi", reason
+        return True, "", ""
+
+    dry_ok, dry_stage, dry_reason = _dry_preflight()
+    if not dry_ok:
+        # Rule is "retry once, then halt": exactly one re-attempt,
+        # in the SAME direction (a FLAG-forced direction is never
+        # flipped; an unforced plan keeps the direction it picked),
+        # at the FULL entry bar min_edge. The 2c concession applies
+        # only once leg 1 is filled — before any capital commits
+        # there is no legged exposure justifying a lower bar.
+        # plan_legs is pure/local (no network, no AmbiguousOrder),
+        # so it is called directly and a die() becomes a None replan
+        # instead of a holder-closure dance.
+        target_dir = direction or plan["direction"]
+        q = quote_both(pair, count)
+        replan = None
+        if q["quotable"]:
+            try:
+                replan = plan_legs(pair, q, count,
+                                   direction=target_dir)
+            except SystemExit:
+                replan = None
+        fresh_edge = replan["edge_c"] if replan is not None else None
+        # Negated comparison: a NaN edge fails CLOSED instead of
+        # passing a `<` test that is False for NaN.
+        if replan is None or not (replan["edge_c"] >= min_edge):
+            journal_pair({"etype": "retry_declined", "pair_id": pid,
+                          "stage": dry_stage, "reason": dry_reason,
+                          "fresh_edge_c": fresh_edge,
+                          "note": "re-quote edge below "
+                                  f"{min_edge}c (or not quotable in "
+                                  f"dir {target_dir}) — halting, no "
+                                  "re-attempt"})
+            return abort(dry_stage,
+                         f"{dry_reason}; re-quote edge {fresh_edge}c "
+                         f"< {min_edge}c in dir {target_dir}, "
+                         f"not retried")
+        # Re-run the gates on the fresh plan (kill switch always;
+        # thesis only on live runs — a dry/paper run must not newly
+        # require arming), then re-run the dry preflight once.
+        ok_chk, _a_chk, reason_chk = _attempt(
+            "recheck",
+            lambda: preflight(pair, replan, count, min_edge,
+                              check_thesis=live))
+        if not ok_chk:
+            return abort(dry_stage,
+                         f"{dry_reason}; re-check failed: {reason_chk}")
+        plan = replan
+        kl, pl = plan["kalshi_leg"], plan["pmus_leg"]
+        if q.get("wide_spread"):
+            journal_pair({"etype": "note", "pair_id": pid,
+                          "note": "retry re-quote wide spread warning: "
+                                  f"{q['wide_spread']}"})
+        journal_pair({"etype": "retry", "pair_id": pid,
+                      "stage": dry_stage, "reason": dry_reason,
+                      "fresh_edge_c": plan["edge_c"],
+                      "direction": plan["direction"],
+                      "note": "re-attempting dry preflight at fresh "
+                              "executable prices"})
+        dry_ok, dry_stage, dry_reason = _dry_preflight()
+    if not dry_ok:
+        return abort(dry_stage, dry_reason + " (after 1 re-attempt)")
     if not live:
         print(f"DRY RUN (PAIR): {pair['name']} dir {plan['direction']} "
               f"edge {plan['edge_c']}c: "
@@ -327,7 +1236,8 @@ def execute_pair(pair, plan, count, live):
               f"{kl['side'].upper()} @ {kl['price_c']}c + "
               f"pmus {pl['action']} {count}x {pl['slug']} "
               f"@ {pl['price_c']}c")
-        return True
+        _live_note_fields(pair, plan, count, "dry-run-ok", live)
+        return True, "dry-run-ok"
 
     # Unwind headroom: the unwind is a fresh order subject to the
     # day-loss kill. Require $2 of headroom before starting a pair.

```


## Review

### 1. BLOCKERs

1. **`_same_identity` ignores `pmus_slug` (and unstripped slugs), allowing cross-pair contamination across distinct PMUS contracts sharing a `kalshi_ticker` (Gate 1 bypass)**
   ```python
   for key in ("pmus_yes_slug", "pmus_no_slug"):
       va, vb = a.get(key), b.get(key)
       if va and vb and va != vb:
           return False
   return True
   ```
   (lines 269–275, called by `_deduped_records` lines 321–333)
   - `_merge_records`'s own docstring notes that promotion-schema rows in `pair_candidates.jsonl` carry `pmus_slug` and no `pmus_yes_slug`/`pmus_no_slug`. Because `_same_identity` never inspects `pmus_slug`:
     - A `VERIFIED` / `EQUIVALENT` candidate row for `(kalshi_ticker="KXT", pmus_slug="slug-A")` matches a registry row for `(kalshi_ticker="KXT", pmus_yes_slug="slug-B-yes", pmus_no_slug="slug-B-no")` and merges `slug-A`'s `status="VERIFIED"`, `kalshi_rules`, `pmus_description`, and `settlement_equivalence="EQUIVALENT"` onto `slug-B`'s tradable slugs — causing `verify_pair()` to PASS the wrong contract.
     - Two promotion-schema candidates sharing `kalshi_ticker` with different `pmus_slug`s collapse into one record and overwrite each other.
   - `va, vb` are not passed through `_norm_str`, so a whitespace-only slug (`"   "`) is truthy and blocks a `REJECTED` row from matching and superseding an earlier `VERIFIED` row.

2. **`verify_pair` and `_merge_records` have four Gate 1 equivalence/supersession holes**
   - **Missing `"divergence"` / `"diverge*"` in `neg` regex** (lines 530–538):
     ```python
     neg = re.compile(r"\b(divergent|non[\s\-]?equivalent"
                      ...
     ```
     Matches `\bdivergent\b` only — NOT `divergence`, `diverge`, `diverges`, `diverged`. A record with `"Kalshi X. PMUS Y. Equivalent."` plus `notes: "material divergence on recount"` (or `settlement_equivalence: "EQUIVALENT"` plus a prose `"rules diverge"` note) returns `verdict: "PASS"`, violating the documented invariant that any divergence wording anywhere fails closed. Use `diverg\w*`.
   - **Whitespace-only resolution wordings pass step `(b)`** (lines 480–490):
     ```python
     def _str_field(key):
         v = pair.get(key)
         return v if isinstance(v, str) else ""
     ...
     if kalshi_rules and pmus_desc:
     ```
     `_str_field` does not `.strip()`, so `"   "` in `kalshi_rules` and `pmus_description` is truthy and passes step `(b)` when `settlement_equivalence == "EQUIVALENT"`.
   - **Stale equivalence survives `_merge_records`** (lines 292–300):
     ```python
     merged = dict(old)
     for k, v in new.items():
         if v is None:
             continue
     ```
     If `old` had `"settlement_equivalence": "EQUIVALENT"` (or `"resolution": "... Equivalent."`) and a later row updates `resolution` or `kalshi_rules`/`pmus_description` without repeating `"settlement_equivalence"` (or sets it to `None`), `merged` keeps `old`'s `EQUIVALENT` verdict.
   - **`dict` supersession check `break`s early and ignores non-status fields** (lines 465–475):
     ```python
     for _known in _deduped_records():
         if _known is not pair and _same_identity(_known, pair):
             if _known.get("status") != "VERIFIED":
                 ...
             break
     ```
     `break` exits on the first matching `_known` record (missing any second matching record with `status != "VERIFIED"`), and when `_known` is still `"VERIFIED"`, ignores any `divergence` or negative `notes`/`settlement_equivalence` added on `_known` that the `--flag-file` dict lacks.

3. **`_live_note_fields` writes wrong fee totals and inconsistent per-leg fees to `results/live_trades.jsonl`**
   ```python
   fc = fee_count if fee_count is not None else count
   if not isinstance(fc, (int, float)) or isinstance(fc, bool) or fc < 1:
       k_fee = 0.0
       fc_paid = 0
   else:
       k_fee = kalshi.taker_fee_cents(fc, kl["price_c"]) / fc
       fc_paid = fc
   p_fee = pmus_fee_cents(pl["price_c"] / 100)
   ...
   fees_total = round((k_fee + p_fee) * fc_paid + extra_fees_c, 2)
   ```
   (lines 990–1003; called at lines 1126, 1139, 1150, 1239)
   - `"planned"` (line 1150) and `"dry-run-ok"` (line 1239) omit `fee_count`, so `fc_paid = count` and `fees_c_total` logs full-fill fees even though 0 contracts executed (directly contradicting its docstring: `"0.0 when nothing executed"`).
   - `"aborted:..."` (line 1126) and `"MANUAL_INTERVENTION"` (line 1139) pass `fee_count=0`, which zeroes `k_fee` (`kalshi_leg.fee_c_per_contract = 0.0`, `fees_c_per_pair = p_fee`) while leaving `p_fee > 0` and `net_edge_c = plan["edge_c"]` (which subtracted `k_fee`). Separate `quote_count` (for per-pair fee/edge) from `executed_count` (for `fees_c_total`).

4. **`_fresh_kalshi_leg2` can raise `TypeError` mid-retry while holding unhedged leg-1 exposure**
   ```python
   def _retry_edge_now(leg1_price_c, leg2_price_c, leg2_count, when=None):
       k_fee = kalshi.taker_fee_cents(leg2_count, leg2_price_c) / leg2_count
       p_fee = pmus_fee_cents(leg1_price_c / 100, when)
       return round(100 - (leg1_price_c + leg2_price_c) - (k_fee + p_fee), 2)
   ```
   (lines 1032–1040, called at line 1082)
   - `_fresh_kalshi_leg2` documents that every input is sanitized with `_px`/`_sz` and that it *"NEVER raises, so it cannot kill the process mid-retry and strand an unhedged leg 1"*, but never passes `leg1_price_c` through `_px`. A `None`, `NaN`, bool, or string `leg1_price_c` raises `TypeError`/`ValueError` while leg 1 is open. Check `leg1_price_c = _px(leg1_price_c)` up front and return `(None, None)` if `None`.

---

### 2. MINORs

1. **`_lookup_pair` crashes with `AttributeError` if a candidate row has a non-string `"name"`**
   - Line 363: `subs = [p for p in records if k in (p.get("name") or "").lower()]` calls `.lower()` without checking `isinstance(..., str)` (unlike line 353's `_norm_name`). Use `(_norm_name(p.get("name")) or "")`.

2. **Dry-preflight retry does not journal updated leg prices before live execution**
   - Lines 1217–1228: When `plan = replan` updates `kl`/`pl`, `journal_pair({"etype": "retry", ...})` logs `fresh_edge_c` and `direction` but omits the new `kalshi_leg` / `pmus_leg` prices. If execution then faults or enters manual intervention, `pair_trades.jsonl` only shows the superseded prices from `"etype": "plan"`.

3. **`_RUN_ID` is per-process, not per-attempt**
   - Lines 133, 1005–1006, 1120: `_RUN_ID = uuid.uuid4().hex[:8]` is evaluated once at import time; multiple `execute_pair` calls in one process (e.g. `selftest` or scripted retries) with the same `(pair, direction, count)` still collide on `pair_id`.

4. **Unprotected journal writes in `manual()`**
   - Lines 1134–1140: Printing first prevents suppressing stdout, but an `OSError` in `journal_pair` skips `_live_note_fields` and propagates out of `manual()` instead of returning `(False, "manual")`. Catch `OSError` around each journal write inside `manual()`.

---

### 2b. PONYTAIL pass

1. **Inline `_px` re-implementation in `_fresh_kalshi_leg2`** (lines 1075–1079):
   ```python
   yb_num = yb if (isinstance(yb, (int, float))
                   and not isinstance(yb, bool)
                   and math.isfinite(yb)) else None
   px = _px(100 - yb_num) if yb_num is not None else None
   ```
   For `yb` in `(0, 100)`, `100 - yb` is already in `(0, 100)`. Collapse to:
   `yb_c = _px(yb); px = (100 - yb_c) if yb_c is not None else None`.

2. **Five copies of finite-number guards** (`_px` line 139, `_sz` line 146, `quote_both` line 715, `plan_legs._edge_ok` lines 872–874 where `and e != float("-inf")` is redundant with `math.isfinite`, and `_fresh_kalshi_leg2` lines 1062 & 1075):
   - Define `def _num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)` once; each caller becomes a one-liner (`_num(v) and 0 < v < 100`, `_num(v) and v >= 0`, `_num(size) and size >= 1`, `_num(e)`).

3. **Delete `_str_field` inside `verify_pair`** (lines 480–482):
   - Replace `_str_field(k)` with `_norm_str(pair.get(k)) or ""` — removes a local helper and fixes the whitespace wording bug in BLOCKER 2.

4. **Single `pid` source + inline `journal_live_note`** (lines 133, 194–219, 1005–1006, 1120):
   - Mint `pid` once per `execute_pair` call (`uuid.uuid4().hex[:8]`) and pass `pid` into `_live_note_fields` instead of maintaining module-global `_RUN_ID` and duplicating the format string; fold `journal_live_note` into `_live_note_fields` if `_live_note_fields` is its sole caller.

---

### 3. Cannot judge from the diff alone

1. **Remainder of `scanner/pair_trade.py` past line 1242**: The diff stops at `# Unwind headroom:` inside `execute_pair` (`@@ -327,7 +1236,8 @@`). Cannot verify:
   - Live leg-1 placement, fill polling, leg-2 retry invocation (`_fresh_kalshi_leg2` / `RETRY_MIN_EDGE_C`), and unwind handling in `execute_pair`. *(If this diff was NOT truncated and is the full commit, `execute_pair` now returns `(bool, str)` on abort/manual/dry-run but still returns bare `bool` on all live paths below line 1242 — which is an immediate **BLOCKER** on the live money path.)*
   - Whether live fill/partial-fill/unwind paths pass accurate `fee_count` and `extra_fees_c` to `_live_note_fields`.
   - `cmd_verify`, `cmd_pair` (`--dry-run`, `--flag-file`, initial `wide_spread` journaling, probationary 3c vs 5c `min_edge` enforcement), and `selftest`.
2. **External callers of removed `load_pairs()` and changed `find_pair(name)`**: `load_pairs()` was deleted and `find_pair` changed from `(pairs, name)` to `(name)`; need the rest of the repo to confirm nothing imports the old signatures.
3. **Helper contracts in `pmus_pairs.py`, `pmus_trade.py`, and `live_trade.py`**: Cannot verify that `pmus_fee_cents(price, when)` accepts the new second `when` parameter (lines 819, 825, 1039), whether `kalshi.place` / `pmus.cmd_trade` require integer `price_c` when `_px` permits `float`, or that `ya_sz` from `kalshi.top_of_book` is contra YES-ask depth (NO-bid size).

VERDICT: BLOCKER
