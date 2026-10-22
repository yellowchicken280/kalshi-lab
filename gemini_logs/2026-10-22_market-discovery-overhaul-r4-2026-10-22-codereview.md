# Code review — market-discovery-overhaul-r4-2026-10-22 (2026-10-22)

- model: gemini-4-argon
- thinking: high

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
diff --git a/scanner/market_discovery_overhaul.md b/scanner/market_discovery_overhaul.md
new file mode 100644
index 0000000..4fc630e
--- /dev/null
+++ b/scanner/market_discovery_overhaul.md
@@ -0,0 +1,107 @@
+# Market-discovery overhaul — 2026-10-22
+
+## What was wrong
+
+Existence claims ("market X doesn't exist on venue Y") were being made
+from **hand-built registries and single search calls**:
+
+- The T-003 `pmus_pairs.json` registry (13 hand-verified pairs) was
+  treated as if it were the PMUS catalog. It is a pair list, not a
+  catalog. On 2026-10-22 Muse told Vinny Polymarket US "doesn't even
+  list" an exact-Senate-seats market; PMUS lists the full ladder
+  (event 59842) — Vinny's screenshot caught it.
+- PMUS `/v1/search` was used as an existence test. It is **incomplete**:
+  it missed the Senate-seats event entirely.
+- Kalshi existence was probed one `series_ticker=` at a time, and the
+  unfiltered `/markets` cursor sweep is unreliable (silent cursor
+  loops/truncation — AGENTS.md), so "probe returned empty" kept being
+  read as "doesn't exist."
+- Same failure family three times before: CONTROLH (Kalshi), the
+  Ningbo Open (sibling venue unchecked), a World Series leg
+  (Cleveland) written up as missing before mundane explanations were
+  exhausted.
+
+## The new design
+
+**`scanner/market_index.py`** builds **`scanner/results/market_index.json`**
+by full enumeration, never search:
+
+- **PMUS:** `GET gateway.polymarket.us/v1/events?closed=false&limit=100
+  &offset=N` until a short page (the `category` param is ignored by the
+  gateway; `active=true` is unreliable; `closed=false` is the correct
+  filter). Events embed their markets. The gateway cuts large urllib
+  responses mid-stream (IncompleteRead at ~9 MB), so pages are fetched
+  via curl with `--retry 5 --retry-all-errors`, and every page is
+  checkpointed (`results/.market_index_work/`) so a killed run resumes
+  with `--resume`.
+- **Kalshi:** `GET /series` returns **all series in one call** (no
+  cursor) — the deterministic skeleton. Market level comes from
+  `GET /events?status=open&with_nested_markets=true` cursor pagination
+  with guards learned from the /markets sweep failures: repeat-cursor
+  break, dedup by event ticker, page cap, wall-time budget, per-page
+  checkpoint + resume. The multivariate parlay universe does not flow
+  through `/events` at all (zero KXMV* events in the sweep) — see
+  blind spots.
+
+**`scanner/market_find.py`** is the only sanctioned existence check.
+It queries the index with normalized fuzzy matching (case/punctuation
+insensitive, GOP↔Republican / Dem↔Democratic synonyms, whole-token
+number matching) and prints matches with venue + identifiers + **index
+age**. `--live` fetches current BBOs for top matches (PMUS gateway BBO;
+Kalshi orderbook via the live client through the CA tunnel).
+
+## Index stats (build of 2026-10-22)
+
+<!-- STATS -->
+- **PMUS:** 4,516 open events, 27,155 markets — complete (empty final
+  page), 70 s.
+- **Kalshi:** 15,337 series (one `/series` call), 15,533 open events,
+  162,728 market records — events sweep **complete** (78 pages, cursor
+  exhausted, no repeats), 220 s.
+- **Total:** 220,753 records, 124 MB JSON; full refresh ≈ 4.9 min.
+  Counts drift by small amounts between builds (venue churn); two
+  independent full builds agreed to within ~0.3%.
+- Verification anecdote: "world series champion" returns the PMUS
+  outright legs and Kalshi WS markets; a direct `series_ticker=KXMLBWS`
+  probe confirms Kalshi currently has **0 open** WS-outright markets
+  (it runs the TB–MIL matchup-outcome event instead) — the index's
+  silence and a direct venue probe agree, which is what a trustworthy
+  "not there" looks like.
+
+## How existence questions are answered from now on
+
+1. Query `market_find.py` first. Quote its result **with the index
+   age**.
+2. No match → say **"not found in index as of \<build time\>"** —
+   never "doesn't exist." Then either refresh the index
+   (`market_index.py`, resumable) or probe the venue directly
+   (PMUS: enumerate/filter events, never `/v1/search`; Kalshi:
+   `GET /series` for the series list, then a per-series
+   `series_ticker=` market probe — a single empty probe is evidence
+   about the probe, not the venue).
+3. For a specific Kalshi ticker, a direct `GET /markets/{ticker}` read
+   settles it — enumeration gaps do not apply to direct reads.
+
+## Remaining blind spots
+
+- **Kalshi market level is bounded by the events sweep.** If a run
+  hits its page cap / time budget, meta flags `kalshi.complete=false`
+  and the tail of the event ordering is unindexed; `market_find`
+  prints INCOMPLETE next to the venue. Series level is always complete
+  (single call), so "does a series exist" is never a blind spot.
+- **The parlay universe is outside this index.** The `/events` sweep
+  returned zero KXMV* events: the millions of multivariate parlay legs
+  behind the 5M+ `/markets` count are not exposed as nested event
+  markets. Existence questions about a specific parlay leg can only be
+  settled by a direct `GET /markets/{ticker}` read.
+- **PMUS events that are open but `closed=false`-filtered oddly**: the
+  enumeration trusts the gateway's `closed` flag; an event mislabeled
+  closed would be missed. Mitigation is the direct slug/id fetch,
+  which bypasses listing filters entirely.
+- **Index staleness**: markets open/close between builds. `market_find`
+  prints the index age and warns past 24h; `--live` BBO fetches are
+  the freshness check for anything that matters.
+- **Kalshi categories with no series at all** (ad-hoc markets not under
+  a series) would not appear even in a complete events sweep if the
+  events endpoint also omits them; none are known, and the direct
+  ticker read remains the fallback.
diff --git a/scanner/market_find.py b/scanner/market_find.py
new file mode 100644
index 0000000..6b91886
--- /dev/null
+++ b/scanner/market_find.py
@@ -0,0 +1,258 @@
+#!/usr/bin/env python3
+"""market_find.py — THE sanctioned existence check for Kalshi-lab markets.
+
+Queries scanner/results/market_index.json (built by market_index.py from
+FULL venue enumeration, never from search or hand registries).
+
+Rules of use (2026-10-22 overhaul):
+  * A match prints with venue + identifiers + the index's age.
+  * NO match prints "NOT FOUND in index as of <build time>" — that is NOT
+    proof a market does not exist. Refresh the index or probe the venue
+    live (--live, or a direct per-ticker read) before saying so.
+
+  market_find.py "senate seats 48 republican"
+  market_find.py "world series" --venue pmus
+  market_find.py RSENATESEATS-27-E48 --live
+
+Fuzzy matching: case/punctuation-insensitive; party synonyms
+(gop<->republican, dem<->democrat/democratic); bare numbers match as whole
+tokens (a "48" query boosts the 48 leg, not 148/480).
+--live fetches current BBO for the top matches: PMUS via the public
+gateway /v1/markets/{slug}/bbo, Kalshi via live_trade.client() orderbook
+(prod through the CA egress tunnel; clear error if the tunnel is down).
+"""
+from __future__ import annotations
+
+import argparse
+import json
+import re
+import sys
+import time
+import urllib.request
+from pathlib import Path
+
+HERE = Path(__file__).resolve().parent
+sys.path.insert(0, str(HERE))  # for `from live_trade import client`
+INDEX = HERE / "results" / "market_index.json"
+PMUS = "https://gateway.polymarket.us"
+
+SYNONYMS = {
+    "gop": {"gop", "republican", "republicans"},
+    "republican": {"gop", "republican", "republicans"},
+    "republicans": {"gop", "republican", "republicans"},
+    "dem": {"dem", "dems", "democrat", "democrats", "democratic"},
+    "dems": {"dem", "dems", "democrat", "democrats", "democratic"},
+    "democrat": {"dem", "dems", "democrat", "democrats", "democratic"},
+    "democrats": {"dem", "dems", "democrat", "democrats", "democratic"},
+    "democratic": {"dem", "dems", "democrat", "democrats", "democratic"},
+    # venues label outrights interchangeably: "World Series Champion" (PMUS)
+    # vs "World Series Winner" (Kalshi), "Super Bowl Champion" vs "Winner"
+    "champion": {"champion", "champions", "winner", "winners"},
+    "champions": {"champion", "champions", "winner", "winners"},
+    "winner": {"winner", "winners", "champion", "champions"},
+    "winners": {"winner", "winners", "champion", "champions"},
+}
+
+
+def norm(s: str) -> str:
+    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()
+
+
+def tokens(s: str) -> list[str]:
+    return norm(s).split()
+
+
+def expand(tok: str) -> set[str]:
+    out = set(SYNONYMS.get(tok, {tok}))
+    # light plural handling: control<->controls, seat<->seats
+    for t in list(out):
+        out.add(t + "s")
+        if t.endswith("s") and len(t) > 3:
+            out.add(t[:-1])
+    return out
+
+
+def haystack(rec: dict) -> str:
+    return norm(" ".join(str(rec.get(k) or "") for k in
+                         ("event_title", "question", "label", "event_slug",
+                          "market", "desc")))
+
+
+def score(rec: dict, q_norm: str, q_tokens: list[str],
+          q_exp: list[set]) -> float:
+    """q_exp: precomputed expand() sets, parallel to q_tokens."""
+    if not q_norm:
+        return 0.0
+    hay = haystack(rec)
+    hay_tok = set(hay.split())
+    mkt_compact = norm(rec.get("market") or "").replace(" ", "")
+    q_compact = q_norm.replace(" ", "")
+    s = 0.0
+    # Ticker-level signals are computed FIRST: the coverage gate below
+    # must never veto an exact/fragment ticker hit (a fragment query like
+    # SENATESEATS whole-token-matches nothing, yet is a precise search).
+    exact = bool(q_compact) and mkt_compact == q_compact
+    fragment = bool(q_compact) and len(q_compact) >= 4 \
+        and q_compact in mkt_compact
+    if exact:
+        s += 500
+    elif q_norm and q_norm in hay:
+        s += 120
+    if fragment:
+        s += 200
+    matched = 0
+    for t, ex in zip(q_tokens, q_exp):
+        # a long token may match inside the compact ticker instead of as
+        # a whole word (query "SENATESEATS 48" vs ticker RSENATESEATS-27-E48)
+        if (ex & hay_tok) or (len(t) >= 4 and t in mkt_compact):
+            matched += 1
+            s += 30
+            if t.isdigit():
+                s += 40  # numeric token present as a whole token
+        elif t.isdigit():
+            s -= 25  # a number was asked for and this record lacks it
+    if q_exp and matched / len(q_exp) < 0.6 \
+            and not (exact or fragment):
+        return 0.0
+    if len(q_tokens) >= 2 and matched == len(q_tokens):
+        s += 40  # every query word present somewhere (any order/phrasing)
+    # all query tokens inside the event title alone = the market IS this
+    title_tok = set(tokens(rec.get("event_title") or ""))
+    if q_exp and all(ex & title_tok for ex in q_exp):
+        s += 80
+    # combo/parlay wrappers embed plain-market phrases as components and
+    # bury the real market; bury them instead unless the query asks.
+    if "combo" not in q_tokens and ("combo" in norm(rec.get("market") or "")
+                                    or "combo" in norm(rec.get("event_title")
+                                                       or "")):
+        s -= 150
+    if rec.get("kind") == "market":
+        s += 5
+    return s
+
+
+def fetch_pmus_bbo(slug: str) -> str:
+    url = f"{PMUS}/v1/markets/{slug}/bbo"
+    last = None
+    for i in range(4):
+        try:
+            req = urllib.request.Request(url, headers={
+                "User-Agent": "pmus-lab/1.0"})
+            with urllib.request.urlopen(req, timeout=30) as r:
+                d = json.load(r)["marketData"]
+            bid = (d.get("bestBid") or {}).get("value")
+            ask = (d.get("bestAsk") or {}).get("value")
+            return (f"bid {bid} / ask {ask} "
+                    f"(bidSz {d.get('bidShares')}, askSz {d.get('askShares')})")
+        except Exception as e:
+            last = e
+            time.sleep(1.5 * (i + 1))
+    return f"BBO fetch failed: {last!r}"
+
+
+_KALSHI_CLIENT = None
+
+
+def fetch_kalshi_book(ticker: str) -> str:
+    global _KALSHI_CLIENT
+    try:
+        if _KALSHI_CLIENT is None:
+            from live_trade import client
+            _KALSHI_CLIENT = client()
+        ob = _KALSHI_CLIENT.get_orderbook(ticker)["orderbook_fp"]
+        yb = ob["yes_dollars"][-1] if ob["yes_dollars"] else None
+        nb = ob["no_dollars"][-1] if ob["no_dollars"] else None
+        if not yb and not nb:
+            return "empty book"
+        yes_bid = float(yb[0]) if yb else None
+        yes_ask = round(1 - float(nb[0]), 4) if nb else None
+        return (f"YES bid {yes_bid} x {yb[1] if yb else 0} / "
+                f"YES ask {yes_ask} (implied by NO bid {nb[0] if nb else '-'})")
+    except Exception as e:
+        return f"book fetch failed: {e}"
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser(description=__doc__)
+    ap.add_argument("query")
+    ap.add_argument("--venue", choices=["pmus", "kalshi"])
+    ap.add_argument("--limit", type=int, default=30)
+    ap.add_argument("--per-event", type=int, default=8,
+                    help="max records shown per event (0 = no cap); a "
+                         "30-leg outright event must not bury other venues")
+    ap.add_argument("--live", action="store_true",
+                    help="fetch live BBO for the top matches")
+    ap.add_argument("--live-limit", type=int, default=5)
+    a = ap.parse_args()
+
+    if not INDEX.exists():
+        print(f"index missing: {INDEX} — run market_index.py first",
+              file=sys.stderr)
+        return 2
+    blob = json.loads(INDEX.read_text())
+    meta = blob.get("meta", {})
+    gen = meta.get("generated_at")
+    age_h = None
+    if gen:
+        try:
+            import calendar
+            gt = time.strptime(gen, "%Y-%m-%dT%H:%M:%SZ")
+            age_h = (time.time() - calendar.timegm(gt)) / 3600.0
+        except Exception:
+            pass
+    age_s = f"{age_h:.1f}h old" if age_h is not None else "age unknown"
+    print(f"index built {gen} ({age_s}); venues: "
+          + ", ".join(f"{v}={i.get('markets', i.get('series', '?'))} mkts"
+                      f"{'' if i.get('complete', True) else ' INCOMPLETE'}"
+                      for v, i in meta.get("venues", {}).items()))
+    if age_h is not None and age_h > 24:
+        print("WARNING: index is stale (>24h) — refresh before relying "
+              "on absence.")
+
+    q_norm = norm(a.query)
+    q_tokens = tokens(a.query)
+    if not q_tokens:
+        print("empty query — nothing to search for.")
+        return 2
+    q_exp = [expand(t) for t in q_tokens]
+    scored = []
+    for rec in blob.get("records", []):
+        if a.venue and rec.get("venue") != a.venue:
+            continue
+        sc = score(rec, q_norm, q_tokens, q_exp)
+        if sc > 0:
+            scored.append((sc, rec))
+    scored.sort(key=lambda x: -x[0])
+
+    if not scored:
+        print(f'NOT FOUND in index as of {gen} for query "{a.query}". '
+              "This is not proof the market does not exist — refresh the "
+              "index (market_index.py) or probe the venue directly.")
+        return 3
+
+    print(f'{len(scored)} match(es), top {min(a.limit, len(scored))}:')
+    live_done = 0
+    shown = 0
+    per_event: dict = {}
+    for sc, rec in scored:
+        if shown >= a.limit:
+            break
+        key = (rec["venue"], rec.get("event_slug") or rec.get("event_id"))
+        if a.per_event and per_event.get(key, 0) >= a.per_event:
+            continue
+        per_event[key] = per_event.get(key, 0) + 1
+        shown += 1
+        print(f"  [{rec['venue']}/{rec['kind']}] {rec.get('market')}  "
+              f"<- {rec.get('event_title')} :: {rec.get('label')} "
+              f"(event {rec.get('event_id')}, ends {rec.get('end_date')})")
+        if a.live and rec.get("kind") == "market" and live_done < a.live_limit:
+            live_done += 1
+            if rec["venue"] == "pmus":
+                print(f"      live BBO: {fetch_pmus_bbo(rec['market'])}")
+            else:
+                print(f"      live book: {fetch_kalshi_book(rec['market'])}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scanner/market_index.py b/scanner/market_index.py
new file mode 100644
index 0000000..aa26b1f
--- /dev/null
+++ b/scanner/market_index.py
@@ -0,0 +1,389 @@
+#!/usr/bin/env python3
+"""market_index.py — full-venue market catalog for the Kalshi lab.
+
+WHY THIS EXISTS (2026-10-22): existence claims were repeatedly made from
+hand-built registries and single search calls, producing false "market
+doesn't exist" conclusions (CONTROLH, Ningbo, the PMUS Senate-seats ladder).
+This builder replaces that with FULL ENUMERATION of both venues:
+
+  PMUS   GET gateway.polymarket.us/v1/events?closed=false&limit=100&offset=N
+         (category param is ignored; /v1/search is INCOMPLETE and is never
+         used here). Events embed their markets.
+  Kalshi GET api.elections.kalshi.com/trade-api/v2/series  (one call, all
+         series — deterministic) plus GET /events?status=open&
+         with_nested_markets=true cursor pagination for event/market level
+         (the /markets cursor sweep is unreliable per AGENTS.md; the events
+         sweep is guarded: repeat-cursor break, page cap, time budget,
+         per-page checkpoint + --resume).
+
+Output: scanner/results/market_index.json
+  {"meta": {...counts, completeness, wall time...}, "records": [...]}
+Record fields: venue, kind (series|event|market), event_id, event_slug,
+event_title, market (market slug or ticker), label (outcome/question label),
+category, end_date, fetched_at.
+
+KXMV* parlay legs are counted in meta but NOT stored as market records:
+they are combinatorial (millions) and no existence question in this lab is
+about an individual parlay leg; market_find --live probes a Kalshi ticker
+directly for those. Everything else is stored.
+
+Usage:
+  market_index.py [--venues pmus,kalshi] [--max-pages N] [--time-budget S]
+                  [--resume] [--out PATH]
+Checkpoints live in results/.market_index_work/ and survive interruption.
+"""
+from __future__ import annotations
+
+import argparse
+import json
+import random
+import sys
+import time
+import urllib.error
+import urllib.parse
+import urllib.request
+from pathlib import Path
+
+HERE = Path(__file__).resolve().parent
+RESULTS = HERE / "results"
+WORK = RESULTS / ".market_index_work"
+DEFAULT_OUT = RESULTS / "market_index.json"
+
+PMUS = "https://gateway.polymarket.us"
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+UA = {"User-Agent": "pmus-lab/1.0"}
+
+
+def fetch_json(url: str, retries: int = 6, timeout: int = 60):
+    """GET JSON with exponential backoff + jitter (PMUS gateway drops
+    connections in bursts; same discipline as pmus_client._public)."""
+    last = None
+    for i in range(retries):
+        req = urllib.request.Request(url, headers=UA)
+        try:
+            with urllib.request.urlopen(req, timeout=timeout) as resp:
+                return json.load(resp)
+        except Exception as e:  # IncompleteRead, RemoteDisconnected, 5xx...
+            last = e
+            time.sleep(min(24.0, 1.0 * 2 ** i) + random.uniform(0, 1.0))
+    raise RuntimeError(f"GET {url} failed after {retries} retries: {last!r}")
+
+
+def now_iso() -> str:
+    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
+
+
+def fetch_json_curl(url: str, rounds: int = 3):
+    """GET JSON via curl — the PMUS gateway cuts large urllib responses
+    mid-stream (IncompleteRead at ~9MB, seen 2026-10-22); curl with
+    --retry-all-errors proved reliable against it."""
+    import subprocess
+    last = None
+    for _ in range(rounds):
+        p = subprocess.run(
+            ["curl", "-sf", "--retry", "5", "--retry-all-errors",
+             "--retry-delay", "2", "--max-time", "180",
+             "-H", "User-Agent: pmus-lab/1.0", url],
+            capture_output=True, text=True)
+        try:
+            if p.returncode != 0:
+                raise RuntimeError(f"curl exit {p.returncode}")
+            return json.loads(p.stdout)
+        except Exception as e:
+            last = e
+            time.sleep(3)
+    raise RuntimeError(f"curl GET {url} failed: {last!r}")
+
+
+# ---------------------------------------------------------------- PMUS ----
+
+def build_pmus(state: dict, fetched_at: str) -> dict:
+    """Paginate all open PMUS events; checkpoint records per page."""
+    rec_path = WORK / "pmus.jsonl"
+    counts = state.get("pmus_counts", {"events": 0, "markets": 0})
+    if state.get("pmus_done"):
+        return {"events": counts["events"], "markets": counts["markets"],
+                "complete": True}
+    mode = "a" if (state.get("resume") and "pmus_counts" in state) else "w"
+    offset = state.get("pmus_offset", 0)
+    seen_events = set(state.get("pmus_seen", []))
+    done = False
+    with open(rec_path, mode, encoding="utf-8") as fh:
+        while not done:
+            url = f"{PMUS}/v1/events?closed=false&limit=100&offset={offset}"
+            page = fetch_json_curl(url)
+            if "events" not in page:
+                # An error body must never read as end-of-pagination:
+                # that is how a truncated catalog gets marked complete.
+                raise RuntimeError(f"PMUS page at offset {offset} has no "
+                                   f"'events' key: {str(page)[:200]}")
+            events = page.get("events") or []
+            if not events:
+                done = True
+                state["pmus_done"] = True
+                state["pmus_counts"] = counts
+                save_state(state)
+                break
+            for ev in events:
+                eid = str(ev.get("id"))
+                if eid in seen_events:
+                    continue
+                seen_events.add(eid)
+                counts["events"] += 1
+                for m in ev.get("markets") or []:
+                    label = (m.get("titleShort") or m.get("title")
+                             or m.get("question") or "")
+                    rec = {
+                        "venue": "pmus", "kind": "market",
+                        "event_id": eid,
+                        "event_slug": ev.get("slug"),
+                        "event_title": ev.get("title"),
+                        "market": m.get("slug"),
+                        "label": label,
+                        "question": m.get("question"),
+                        "desc": (m.get("description") or "")[:400],
+                        "category": m.get("category") or ev.get("category"),
+                        "end_date": m.get("endDate") or ev.get("endDate"),
+                        "fetched_at": fetched_at,
+                    }
+                    fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
+                    counts["markets"] += 1
+            fh.flush()
+            offset += len(events)
+            state.update({"pmus_offset": offset, "pmus_counts": counts,
+                          "pmus_seen": list(seen_events)})
+            save_state(state)
+            if len(events) < 100:
+                done = True
+    if done:
+        state["pmus_done"] = True
+        state["pmus_counts"] = counts
+        save_state(state)
+    return {"events": counts["events"], "markets": counts["markets"],
+            "complete": done}
+
+
+# -------------------------------------------------------------- Kalshi ----
+
+def kalshi_series_records(fetched_at: str) -> list[dict]:
+    d = fetch_json(f"{KALSHI}/series", retries=4)
+    out = []
+    for s in d.get("series") or []:
+        out.append({
+            "venue": "kalshi", "kind": "series",
+            "event_id": None,
+            "event_slug": s.get("ticker"),
+            "event_title": s.get("title"),
+            "market": s.get("ticker"),
+            "label": s.get("title"),
+            "question": s.get("title"),
+            "category": s.get("category"),
+            "end_date": None,
+            "fetched_at": fetched_at,
+        })
+    return out
+
+
+def build_kalshi_events(state: dict, fetched_at: str, max_pages: int,
+                        deadline: float) -> dict:
+    """Cursor-paginate open events with nested markets, checkpointed."""
+    rec_path = WORK / "kalshi.jsonl"
+    mode = "a" if (state.get("resume")
+                   and "kalshi_counts" in state) else "w"
+    cursor = state.get("kalshi_cursor")
+    counts = state.get("kalshi_counts",
+                       {"events": 0, "markets": 0, "parlay_legs_skipped": 0,
+                        "pages": 0})
+    seen_events = set(state.get("kalshi_seen", []))
+    seen_cursors = set(state.get("kalshi_cursors", []))
+    complete = False
+    if state.get("kalshi_done"):
+        return {"events": counts["events"], "markets": counts["markets"],
+                "parlay_legs_skipped": counts["parlay_legs_skipped"],
+                "pages": counts["pages"], "complete": True}
+    with open(rec_path, mode, encoding="utf-8") as fh:
+        while counts["pages"] < max_pages:
+            if time.time() > deadline:
+                break
+            url = (f"{KALSHI}/events?status=open&limit=200"
+                   f"&with_nested_markets=true")
+            if cursor:
+                url += f"&cursor={urllib.parse.quote(cursor)}"
+            page = fetch_json(url, retries=5)
+            if "events" not in page:
+                # Same guard as PMUS: an error body must never read as
+                # a valid (empty) page and mark the sweep complete.
+                raise RuntimeError(f"Kalshi events page has no 'events' "
+                                   f"key: {str(page)[:200]}")
+            events = page.get("events") or []
+            if not events:
+                complete = True
+                break
+            for ev in events:
+                et = ev.get("event_ticker")
+                if et in seen_events:
+                    continue
+                seen_events.add(et)
+                counts["events"] += 1
+                series = ev.get("series_ticker") or ""
+                markets = ev.get("markets") or []
+                end = None
+                for m in markets:
+                    end = m.get("expiration_time") or end
+                fh.write(json.dumps({
+                    "venue": "kalshi", "kind": "event",
+                    "event_id": et, "event_slug": et,
+                    "event_title": ev.get("title"),
+                    "market": et,
+                    "label": ev.get("sub_title") or ev.get("title"),
+                    "question": ev.get("title"),
+                    "category": ev.get("category"),
+                    "end_date": end,
+                    "fetched_at": fetched_at,
+                }, separators=(",", ":")) + "\n")
+                if series.startswith("KXMV"):
+                    counts["parlay_legs_skipped"] += len(markets)
+                    continue
+                for m in markets:
+                    counts["markets"] += 1
+                    fh.write(json.dumps({
+                        "venue": "kalshi", "kind": "market",
+                        "event_id": et, "event_slug": et,
+                        "event_title": ev.get("title"),
+                        "market": m.get("ticker"),
+                        "label": (m.get("yes_sub_title")
+                                  or m.get("title") or ""),
+                        "question": m.get("title"),
+                        "desc": (m.get("rules_primary") or "")[:400],
+                        "category": ev.get("category"),
+                        "end_date": (m.get("expiration_time")
+                                     or m.get("close_time")),
+                        "fetched_at": fetched_at,
+                    }, separators=(",", ":")) + "\n")
+            fh.flush()
+            counts["pages"] += 1
+            new_cursor = page.get("cursor")
+            state.update({"kalshi_cursor": new_cursor,
+                          "kalshi_counts": counts,
+                          "kalshi_seen": list(seen_events),
+                          "kalshi_cursors": list(seen_cursors)})
+            save_state(state)
+            if not new_cursor:
+                complete = True
+                state["kalshi_done"] = True
+                save_state(state)
+                break
+            if new_cursor in seen_cursors:  # cursor loop guard (AGENTS.md)
+                break
+            seen_cursors.add(new_cursor)
+            cursor = new_cursor
+    return {"events": counts["events"], "markets": counts["markets"],
+            "parlay_legs_skipped": counts["parlay_legs_skipped"],
+            "pages": counts["pages"], "complete": complete}
+
+
+# --------------------------------------------------------------- state ----
+
+def state_path() -> Path:
+    return WORK / "state.json"
+
+
+def load_state(resume: bool) -> dict:
+    if resume and state_path().exists():
+        s = json.loads(state_path().read_text())
+        s["resume"] = True
+        return s
+    return {"resume": False}
+
+
+def save_state(state: dict) -> None:
+    tmp = state_path().with_suffix(".tmp")
+    tmp.write_text(json.dumps(state))
+    tmp.replace(state_path())
+
+
+def read_jsonl(path: Path) -> list[dict]:
+    if not path.exists():
+        return []
+    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
+
+
+# ---------------------------------------------------------------- main ----
+
+def main() -> int:
+    ap = argparse.ArgumentParser(description=__doc__)
+    ap.add_argument("--venues", default="pmus,kalshi")
+    ap.add_argument("--max-pages", type=int, default=6000,
+                    help="Kalshi events page cap (200 events/page)")
+    ap.add_argument("--time-budget", type=int, default=3300,
+                    help="seconds for the Kalshi events sweep")
+    ap.add_argument("--resume", action="store_true")
+    ap.add_argument("--out", default=str(DEFAULT_OUT))
+    a = ap.parse_args()
+
+    WORK.mkdir(parents=True, exist_ok=True)
+    fetched_at = now_iso()
+    t0 = time.time()
+    state = load_state(a.resume)
+    venues = [v.strip() for v in a.venues.split(",") if v.strip()]
+    meta: dict = {"generated_at": fetched_at, "venues": {}}
+    records: list[dict] = []
+
+    if "pmus" in venues:
+        t = time.time()
+        info = build_pmus(state, fetched_at)
+        info["wall_secs"] = round(time.time() - t, 1)
+        meta["venues"]["pmus"] = info
+        pmus_recs = read_jsonl(WORK / "pmus.jsonl")
+        if info.get("markets", 0) > 0 and not pmus_recs:
+            raise SystemExit("PMUS state claims markets but pmus.jsonl "
+                             "is empty — refusing to write a lying index; "
+                             "rerun without --resume")
+        records += pmus_recs
+        print(f"PMUS: {info}", flush=True)
+
+    if "kalshi" in venues:
+        t = time.time()
+        series = kalshi_series_records(fetched_at)
+        info = build_kalshi_events(state, fetched_at, a.max_pages,
+                                   t0 + a.time_budget)
+        info["series"] = len(series)
+        info["wall_secs"] = round(time.time() - t, 1)
+        meta["venues"]["kalshi"] = info
+        kalshi_recs = read_jsonl(WORK / "kalshi.jsonl")
+        if info.get("markets", 0) > 0 and not kalshi_recs:
+            raise SystemExit("Kalshi state claims markets but "
+                             "kalshi.jsonl is empty — refusing to write "
+                             "a lying index; rerun without --resume")
+        records = series + records + kalshi_recs
+        print(f"Kalshi: {info}", flush=True)
+
+    meta["total_records"] = len(records)
+    meta["wall_secs"] = round(time.time() - t0, 1)
+    out = Path(a.out)
+    # A single-venue run must not wipe the other venue from the index:
+    # carry forward its records + meta from the existing index file.
+    missing = [v for v in ("pmus", "kalshi") if v not in venues]
+    if missing and out.exists():
+        old = json.loads(out.read_text())
+        for v in missing:
+            old_recs = [r for r in old.get("records", [])
+                        if r.get("venue") == v]
+            records += old_recs
+            if v in old.get("meta", {}).get("venues", {}):
+                meta["venues"][v] = old["meta"]["venues"][v]
+                meta["venues"][v]["carried_forward"] = True
+        meta["total_records"] = len(records)
+    out.parent.mkdir(parents=True, exist_ok=True)
+    tmp = out.with_suffix(".tmp.json")
+    with open(tmp, "w", encoding="utf-8") as fh:
+        json.dump({"meta": meta, "records": records}, fh,
+                  separators=(",", ":"))
+    tmp.replace(out)
+    print(f"Wrote {out} ({out.stat().st_size/1e6:.1f} MB, "
+          f"{len(records)} records, {meta['wall_secs']}s)")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scanner/pmus_pair_candidates.md b/scanner/pmus_pair_candidates.md
new file mode 100644
index 0000000..12de7af
--- /dev/null
+++ b/scanner/pmus_pair_candidates.md
@@ -0,0 +1,145 @@
+# PMUS pair candidates — from full catalog enumeration (2026-10-22)
+
+**Status: CANDIDATES ONLY for T-003 review.** Nothing in this file is
+VERIFIED and `pmus_pairs.json` is deliberately untouched. These candidates
+exist because the 2026-10-22 discovery overhaul enumerated the full PMUS
+catalog (`scanner/results/market_index.json`) instead of trusting the
+hand-built 13-pair registry — the registry had none of these.
+
+All rule texts below were fetched live from both venues on 2026-10-22.
+
+---
+
+## 1. GOP Senate seats — exact-count ladder (headline candidate)
+
+- **Kalshi:** `RSENATESEATS-27` — 15 legs: B45 (below 45), E45–E57 (exact),
+  A57 (above 57).
+- **PMUS:** event 59842 `senate-gop-2026-11-03` — 13 markets:
+  `scc-senate-gop-2026-11-03-{lte45,46,47,48,49,50,51,52,53,54,55,56,gte57}`.
+
+### Leg map
+
+| PMUS leg | Kalshi leg | Relation |
+|---|---|---|
+| 46 … 56 (exact) | E46 … E56 | **1:1 exact** (11 legs) |
+| lte45 (≤45) | B45 (≤44) + E45 | synthetic (2 Kalshi legs) |
+| gte57 (≥57) | E57 + A57 (≥58) | synthetic (2 Kalshi legs) |
+
+### Resolution-equivalence note (both rule texts read in full)
+
+- **Same underlying:** Republican seat count in the 120th Congress arising
+  from the Nov 3, 2026 midterms.
+- **Kalshi rule (per leg):** "If the Republican party has exactly N Senate
+  seats on **Feb 1, 2027**, then the market resolves to Yes." A
+  point-in-time holdings test on Feb 1, 2027 (close 2027-02-01T15:00Z).
+  No attribution machinery in the rule text.
+- **PMUS rule:** settles on the seat count "as a result of the 2026 United
+  States midterm election," sourced from state electoral authorities and
+  the U.S. Senate, with explicit attribution rules: seats are attributed
+  to the party **under which the member was elected** (a member-elect who
+  switches party or vacates between election day and the organization of
+  Congress still counts for the elected party); runoffs determine
+  attribution even after November; seats not contested count for the
+  party holding them on election day; vacant seats with no scheduled
+  election count for the most recent holder's party; independents count
+  if they caucus or announce intent to caucus, with a Jan 4 fallback
+  after which an unannounced independent counts for nobody. Market end
+  2027-01-15.
+- **Where they can diverge** (small probability, real basis): (a) a
+  senator-elect switches party before Feb 1, 2027 — PMUS counts the
+  elected party, Kalshi counts whoever holds the seat on Feb 1; (b) a
+  seat is vacant on Feb 1, 2027 (death/resignation, no special election
+  yet) — PMUS still attributes it, Kalshi's "has N seats" plausibly does
+  not count a vacant seat; (c) an independent announces caucus intent
+  between Jan 4 and Feb 1 — PMUS excludes (post-deadline), Kalshi
+  includes.
+- **Assessment for the reviewer:** identical in every ordinary outcome;
+  divergence needs a switch/vacancy edge case in a ~3-month window.
+  Near-equivalent, NOT identical. Recommend T-003 decides whether the
+  edge-case basis is acceptable; do not assume VERIFIED.
+
+### Snapshot at discovery (2026-10-22)
+
+<!-- SNAPSHOT -->
+Snapshot of the 11 exact pairs, fetched 2026-10-22 ~07:45 PT (PMUS
+gateway BBO; Kalshi public orderbook):
+
+| Leg | PMUS bid/ask | Kalshi bid/ask | Mid gap (PMUS − Kalshi) |
+|---|---|---|---|
+| 46 | 0.09/0.10 | 0.09/0.10 | 0.0c |
+| 47 | 0.11/0.12 | 0.12/0.13 | −1.0c |
+| 48 | 0.20/0.21 | 0.20/0.23 | −1.0c |
+| 49 | 0.11/0.12 | 0.09/0.11 | +1.5c |
+| 50 | 0.11/0.12 | 0.11/0.12 | 0.0c |
+| 51 | 0.06/0.07 | 0.06/0.07 | 0.0c |
+| 52 | 0.05/0.06 | 0.05/0.06 | 0.0c |
+| 53 | 0.04/0.05 | 0.03/0.04 | +1.0c |
+| 54 | 0.02/0.03 | 0.01/0.02 | +1.0c |
+| 55 | 0.02/0.03 | 0.01/0.02 | +1.0c |
+| 56 | 0.01/0.02 | —/0.01 | n/a (no Kalshi bid) |
+
+The two books are tightly aligned — no executable cross-venue gap on
+any exact leg at snapshot time (consistent with the lab's pair
+literature: post-fee gaps are usually ≤0). Checked on the correct
+sides: a lock-in costs PMUS ask + Kalshi NO ask (= 1 − Kalshi YES
+bid), or Kalshi YES ask + PMUS NO ask (= 1 − PMUS bid); computing
+both directions for all 11 legs gives a cheapest lock-in of
+**1.00–1.02 per pair everywhere** — no gross arb even before fees.
+For the E48 leg specifically: PMUS ask 21c + Kalshi NO ask 80c =
+101c at snapshot time. (At T-012's entry the night before, the NO
+fill was 79c against a 21c PMUS ask = 100c gross — still no hedge
+profit after fees.) Careful with sides: 77c on the Kalshi book is
+the NO *bid* (1 − YES ask 23c), not the ask a hedge would pay.
+T-012's reference remains the deeper PM *global* book (17.5c mid at
+entry), not PMUS.
+
+---
+
+## 2. Dem Senate seats — cumulative strikes vs exact legs (synthetic)
+
+- **PMUS:** event 122145 `senate-demst-2026-11-03` — 7 markets, all
+  **cumulative ≥ strikes**: `gte45, gte47, gte49, gte51, gte53, gte55,
+  gte57` (odd strikes only).
+- **Kalshi:** `KXDSENATESEATS-27` — 10 legs: exact 45–52 (tickers
+  `-45`…`-52`, no E prefix), `ABOVE52` (≥53), `BELOW45` (≤44).
+- **Relation:** no 1:1 legs. Each PMUS ≥k leg equals the sum of the
+  Kalshi exact legs ≥ k (the Kalshi ladder partitions the outcome
+  space, modulo overround): e.g. PMUS ≥45 ↔ 1 − Kalshi BELOW45;
+  PMUS ≥51 ↔ Kalshi exact 51 + 52 + ABOVE52.
+- **Rules basis:** same structural difference as §1 — Kalshi is a
+  Feb 1, 2027 point-in-time test ("exactly N Senate seats on Feb 1,
+  2029" template, 2027 for this event); the PMUS demst description was
+  verified to use the same elected-party attribution template as §1.
+- **Assessment:** usable only as synthetic (multi-leg) pairs; hedging
+  one PMUS leg needs up to 3 Kalshi legs. Weaker candidate than §1.
+
+## 3. House Republican seats — range buckets vs cumulative strikes
+
+- **PMUS:** event 59841 `hrep-rep-2026-11-03` — 12 markets, cumulative
+  ≥ strikes 180–235 in steps of 5.
+- **Kalshi:** `KXRHOUSESEATS-27` — 11 legs: Below 193, 5-wide buckets
+  193-197 … 233-237, Above 237. (The plain `RHOUSESEATS` series exists
+  but had **0 open markets** when probed 2026-10-22.)
+- **Relation:** strikes fall *inside* Kalshi buckets (≥195 splits the
+  193-197 bucket; ≥200 splits 198-202, …), so every synthetic pair
+  straddles a bucket boundary. No clean synthetic either.
+- **Rules basis:** Kalshi legs resolve on seats held Feb 1, 2027;
+  PMUS hrep text uses the same attribution template (verified for the
+  gte180 leg: elected-party attribution, runoff attribution, Jan 4
+  independent-caucus fallback; sourced from state authorities and the
+  U.S. House).
+- **Assessment:** weakest of the three. Listed for completeness; a pair
+  here needs bucket-splitting assumptions, not just fee math.
+
+## 4. Also surfaced by the enumeration (no action proposed)
+
+- `usse-midterms-2026-11-03` (PMUS Senate control) — already a VERIFIED
+  T-003 pair against Kalshi CONTROLS-2026. No change.
+- Turnout / margin-of-victory events exist on PMUS for every Senate
+  race (`usseto-*`, `ussemov-*`). No Kalshi counterpart series was
+  found in the full Kalshi series enumeration as of the 2026-10-22
+  index build — phrased deliberately: not in index, not "doesn't
+  exist"; a direct series probe is the check if this ever matters.
+- PMUS also lists a Democratic House seats event alongside
+  `KXDHOUSESEATS` on Kalshi — same bucket/strike mismatch family as
+  §3; not written up in detail.

```


## Review

### 1. BLOCKERs

None. (These are offline discovery/indexing CLI scripts and documentation, not on the live order-placement, sizing, P&L, or kill-switch path.)

---

### 2. MINORs

- **`--resume` and single-venue runs stamp a fresh `generated_at` over stale records, defeating the index-age check (`scanner/market_index.py:104-106, 200-203, 329, 366-376`, `scanner/market_find.py:194-210, 228`):**
  ```python
  if state.get("pmus_done"):
      return {"events": counts["events"], "markets": counts["markets"],
              "complete": True}
  ```
  ```python
  meta: dict = {"generated_at": fetched_at, "venues": {}}
  ```
  If `market_index.py --resume` is run after a completed build (where `pmus_done` and `kalshi_done` are already `True` in `results/.market_index_work/state.json`), both builders return immediately without fetching any event/market pages, re-read the old `.jsonl` files from `.market_index_work/`, and write a new `market_index.json` with `meta.generated_at` set to `now_iso()`. Likewise, running `market_index.py --venues pmus` carries forward old Kalshi records while resetting the top-level `generated_at` to `now_iso()`. `market_find.py` only inspects `meta["generated_at"]`, so it will report `0.0h old` (suppressing the >24h staleness warning) and print `NOT FOUND in index as of <now>` against stale data.
  - Record `generated_at` per venue in `meta["venues"][v]` (preserving the carried-forward or checkpointed timestamp), and have `market_find.py` report/warn on the age of the queried venue(s) (or the oldest venue). If all requested venues are already `*_done` when `--resume` is passed, either refuse or start a fresh build.

- **Kalshi checkpoint state is saved before updating `seen_cursors` / checking the cursor-loop guard (`scanner/market_index.py:265-278`):**
  ```python
  new_cursor = page.get("cursor")
  state.update({"kalshi_cursor": new_cursor,
                "kalshi_counts": counts,
                "kalshi_seen": list(seen_events),
                "kalshi_cursors": list(seen_cursors)})
  save_state(state)
  if not new_cursor:
      complete = True
      state["kalshi_done"] = True
      save_state(state)
      break
  if new_cursor in seen_cursors:  # cursor loop guard (AGENTS.md)
      break
  seen_cursors.add(new_cursor)
  ```
  `state.json` is written before `seen_cursors.add(new_cursor)` and before the `new_cursor in seen_cursors` loop break. If a cursor loop occurs (or the run exits at the page/time cap on the next iteration), `state.json` has `kalshi_cursor = new_cursor` without `new_cursor` in `kalshi_cursors`, so `--resume` will re-fetch the looping page. Check `not new_cursor` and `new_cursor in seen_cursors` and add to `seen_cursors` before calling `save_state(state)` once.

- **Single-venue non-resume run clobbers the other venue's checkpoint state (`scanner/market_index.py:291-302, 327`):**
  Running `market_index.py --venues pmus` (without `--resume`) starts with `state = {"resume": False}` and overwrites `WORK / "state.json"`, wiping any in-progress Kalshi checkpoint state.

- **Misleading `--live` docstrings for unindexed / `KXMV*` tickers (`scanner/market_index.py:25-28`, `scanner/market_find.py:9-11`):**
  ```python
  KXMV* parlay legs are counted in meta but NOT stored as market records:
  they are combinatorial (millions) and no existence question in this lab is
  about an individual parlay leg; market_find --live probes a Kalshi ticker
  directly for those.
  ```
  `market_find.py` exits at `if not scored: return 3` before `--live` is ever reached, and only runs `--live` on index hits where `rec.get("kind") == "market"`. Because `KXMV*` market records are omitted from the index, `market_find.py --live` will never probe them. Either remove that claim from the docstrings or make `--live` fall back to a direct ticker/slug fetch when `scored` is empty.

---

### 2b. PONYTAIL pass

- **Redundant regex normalizations and invariant work inside the 220k-record loop (`scanner/market_find.py:81-130`):**
  `score()` runs on all ~220k records per query. Inside `score()`, `q_compact = q_norm.replace(" ", "")` is recomputed 220k times, `norm(rec.get("market") or "")` is called twice (lines 88 and 125) despite `"market"` already being normalized in `haystack(rec)`, and `norm(rec.get("event_title") or "")` is called twice (lines 120 and 126).
  - Precompute `q_compact` once in `main()`, reuse the normalized `mkt_norm = norm(rec.get("market") or "")` for `mkt_compact = mkt_norm.replace(" ", "")`, and replace lines 125-127 with:
    ```python
    if "combo" not in q_tokens and "combo" in hay_tok:
        s -= 150
    ```

- **Duplicate `save_state` calls in `build_pmus` (`scanner/market_index.py:120-162`):**
  When `not events` or `len(events) < 100`, `save_state(state)` is called twice in a row with identical data. Collapse lines 120-126 and 153-162 by setting `done = len(events) < 100` and `state["pmus_done"] = done` before a single `save_state(state)`.

- **One-liner wrappers with single/trivial use (`scanner/market_index.py:287-288`, `scanner/market_find.py:61-62`):**
  - `state_path()` in `market_index.py` just returns `WORK / "state.json"`; replace with a module constant `STATE = WORK / "state.json"`.
  - `tokens(s)` in `market_find.py` is `norm(s).split()`, called twice (while line 87 already uses `hay.split()`); inline `.split()`.

- **Unnecessary full-file string + list copy in `read_jsonl` (`scanner/market_index.py:305-308`):**
  ```python
  return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
  ```
  On a ~100 MB JSONL file, `read_text().splitlines()` holds the raw file string, the 162k-element `splitlines()` list, and the parsed dicts in RAM simultaneously. Stream the file iterator instead:
  ```python
  with open(path, encoding="utf-8") as fh:
      return [json.loads(l) for l in fh if l.strip()]
  ```

- **Re-implemented HTTP retry loops (`scanner/market_index.py:57-69`, `scanner/market_find.py:134-150`):**
  `market_index.py` notes `fetch_json` is the "same discipline as `pmus_client._public`", and `market_find.py` writes yet another `urllib.request.urlopen` retry loop in `fetch_pmus_bbo`. Reuse the existing client helper if available in `scanner/`.

---

### 3. Cannot judge from the diff alone

- **`live_trade.client().get_orderbook(ticker)` response shape (`scanner/market_find.py:159-169`):** Cannot verify from the diff that `["orderbook_fp"]["yes_dollars"]` and `["no_dollars"]` are always non-`None` lists (vs. `None` when a side of the book is empty) or whether `pmus_client` already exposes a public BBO/GET helper that `market_find.py` and `market_index.py` should call directly.

VERDICT: MINOR
