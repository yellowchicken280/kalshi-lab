# Code review — revamp-4e-print-time-read-v3 (2026-11-21)

- model: gemini-4-carbon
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
diff --git a/scanner/print_time_read.py b/scanner/print_time_read.py
new file mode 100644
index 0000000..009706b
--- /dev/null
+++ b/scanner/print_time_read.py
@@ -0,0 +1,921 @@
+#!/usr/bin/env python3
+"""print_time_read.py — the print-time read protocol (revamp §4E item 14).
+
+Ungates H-096 (and the whole print-response family: H-070/H-071/H-082/H-090/
+H-098): it captures orderbook-verified Kalshi leg quotes at T+2m and T+120m
+after a Tier-1 release, plus the ZQ benchmark move over the same window,
+and appends one row per window to results/print_time_reads.jsonl.
+
+Why this exists
+---------------
+H-096's archive gate is UNSCOREABLE in its specified form: no intraday ZQ
+was held and no T+2m/T+120m Jan quotes were held (the Nov 10 read is T+6m,
+the next Jan read is Nov 13). The weakened gate (close-to-close ZQ vs a
+T+6m Kalshi read) scored the lag as real (pass-through 0.27) but cannot
+score the forward prints. This script is the harness the forward leg was
+gated on: run it at each window time (pre-print, T+2m, T+120m) and the
+panel becomes scoreable the same day.
+
+The benchmark, and its honest limits
+-------------------------------------
+Intraday ZQ IS available from Yahoo's 5m bars for the ZQ strip (ZQZ26.CBT
+etc. — the 2-digit-year form; the 1-digit form 404s since ~2026-11-19, see
+fedwatch_fallback.py). intraday_probs() runs the same cme_fedwatch calc on
+the last 5m-bar close per contract, so the benchmark is a genuine
+same-window read, not a close proxy. Its limits, labeled on every row:
+
+* 5m granularity + bar-end close: the "T+2m" benchmark is the 5m bar
+  STARTING at the release minute (the 08:30 bar for an 08:30 print), and
+  its close is the last trade in [08:30, 08:35) — effectively the ~T+5m
+  price, not a T+2m tick. The bar timestamps are recorded (bar_ts), so
+  the reader can see exactly which bars the snapshot rests on.
+* Last-trade prices, not settlements: an intraday bar is the market's
+  current expectation of the month's average rate, measured mid-session.
+  Same object as the settlement-implied average, but not a settlement.
+* Yahoo serves CME futures on a delay (exchange delay ~10 min, and the
+  overnight Globex bars backfill hours later — verified Nov 20 22:52 ET:
+  the freshest ZQ 5m bar was 16:59:58 ET, a ~6h lag overnight). So a
+  live read at the window time CANNOT yet see that window's bars. The
+  benchmark for the window is therefore recorded PENDING (kind
+  "zq_intraday_pending") whenever the bars have not caught up to the
+  window — never a stale bar relabeled fresh, never the daily close —
+  and filled in later with --refresh, once Yahoo serves the bars. The
+  Kalshi legs are still captured at the window time (legs first — they
+  are the time-critical read); legs and benchmark arrive on different
+  clocks, and each row records both (legs_read_ts + bar_ts).
+* Freshness rule: a benchmark is fresh only when EVERY leg's bar is
+  within 10 min of the window time. A post-print benchmark additionally
+  rejects any leg whose bar predates the release (min_bar_et).
+* Pass-through is computed only when the pre and post rows carry the
+  SAME benchmark kind (both zq_intraday_5m) AND the Dec modal did not
+  move between them (a Dec-modal move means the realized Dec outcome
+  differs from the pre-print modal the thresholds assume — the
+  threshold basis is stale and no ratio is scored).
+* There is NO daily-close fallback in this protocol: a close is a
+  pre-print number, so it can never benchmark a post-print window, and
+  using it for `pre` would hand the post windows thresholds computed
+  from the wrong strip. A missing benchmark stays pending until
+  --refresh fills it.
+
+Front meeting: one front per RELEASE, taken from the pre-print time.
+Before the Dec 9 14:00 ET decision the front is Dec (Jan/Mar hike % are
+conditioned on the Dec modal); from Dec 9 the front is Jan (the Jan hike
+% is the single bucket above the current range, Mar is conditioned on
+the Jan modal). The front does NOT flip mid-release: fomc-dec scores
+its t2m/t120m windows under the pre-decision front. MEETING/MEETING2/
+MEETING3 in fedwatch_fallback.py are STATIC dates and do not roll.
+Post-Dec-9 scoring depends on FRED's target-range series updating the
+morning after the decision (target_source is recorded on every row —
+verify it reads "fred" on Dec 10, not "estimated").
+
+Kalshi legs are orderbook-verified ONLY (hypothesis_reads.book: best YES
+bid = max yes_dollars, best YES ask = 100 - max no_dollars, all in
+cents). Market-object BBOs are stubs on many BTC legs and are never
+used; a one-sided leg records mid None, never a stub mid. If NO leg
+fetches OK (outage / bad ticker) the window is not written at all — a
+failed read must not lock the window. A fetch that succeeds on an empty
+book is a real observation (one-sided), not a failure.
+
+Usage (run at/after the window time; the script refuses to read a window
+that has not arrived yet unless --force, and labels forced-early reads):
+  python print_time_read.py --release payrolls-nov --window pre \
+      --legs KXFEDDECISION-26DEC-H25 KXFEDDECISION-27JAN-H25 \
+             KXFEDDECISION-27MAR-H25 --benchmark-leg jan --hypothesis H-096
+  python print_time_read.py --release payrolls-nov --window t2m --legs ...   # T+2m
+  python print_time_read.py --release payrolls-nov --window t120m --legs ... # T+120m
+  python print_time_read.py --refresh payrolls-nov t2m --hypothesis H-096  # fill a pending benchmark
+  python print_time_read.py --schedule payrolls-nov   # print read times
+  python print_time_read.py --dry-run                 # replay Nov 10 CPI
+  python print_time_read.py --selftest                # no-network checks
+
+Release times are ET (BLS 08:30 ET; FOMC decision/minutes 14:00 ET).
+Read-only: no orders placed. The Kalshi client is prod (live_trade.client)
+because the demo book is empty on thin legs — same rule as every other
+hypothesis read. The live_trade / hypothesis_reads imports are lazy
+(inside do_read) so --selftest / --schedule / --dry-run work with no
+Kalshi keys present.
+"""
+import argparse
+import json
+import os
+import sys
+from datetime import date, datetime, time, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import fedwatch_fallback as fb  # noqa: E402
+
+BASE = Path(__file__).resolve().parent
+OUT = BASE / "results" / "print_time_reads.jsonl"
+OUT_DRYRUN = BASE / "results" / "print_time_reads_dryrun.jsonl"
+
+ET = ZoneInfo("America/New_York")
+PT = ZoneInfo("America/Los_Angeles")
+# The Dec 9 FOMC decision (14:00 ET) is the front-meeting boundary.
+DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
+# A benchmark is fresh only when every leg's bar is within this long of
+# the window time (two 5m bars — the feed must have caught up to the
+# window, not merely to the release).
+FRESH_TOL_MIN = 10
+
+# (label, date, release time ET). BLS prints 08:30 ET; FOMC 14:00 ET.
+RELEASES = {
+    "cpi-oct": ("Oct CPI", date(2026, 11, 10), time(8, 30)),
+    "fomc-minutes-nov": ("Nov FOMC minutes", date(2026, 11, 18), time(14, 0)),
+    "core-pce-oct": ("Oct Core PCE", date(2026, 11, 25), time(8, 30)),
+    "payrolls-nov": ("Nov Payrolls", date(2026, 12, 4), time(8, 30)),
+    "fomc-dec": ("Dec FOMC decision", date(2026, 12, 9), time(14, 0)),
+    "cpi-nov": ("Nov CPI", date(2026, 12, 10), time(8, 30)),
+    "ppi-nov": ("Nov PPI", date(2026, 12, 11), time(8, 30)),
+}
+# minutes after the release each window is read at
+WINDOWS = {"pre": -1, "t2m": 2, "t120m": 120}
+# Which ZQ meeting the benchmark leg maps to for the pass-through ratio.
+BENCH_MEETING = {"dec": fb.MEETING, "jan": fb.MEETING2, "mar": fb.MEETING3}
+
+# Held Nov 10 CPI archive values (results/h96_jan_print_response.jsonl,
+# day-1 row): the only Kalshi Jan levels held for the print. The T+6m read
+# stands in for the T+2m leg in --dry-run and is labeled as a proxy, never
+# presented as a T+2m quote.
+DRY_RUN_LEG = {"ticker": "KXFEDDECISION-27JAN-H25",
+               "pre_c": 20.0, "t6m_c": 35.5}
+
+
+def release_dt(release_key):
+    """Release moment as a tz-aware ET datetime."""
+    _, d, t = RELEASES[release_key]
+    return datetime.combine(d, t, tzinfo=ET)
+
+
+def window_dt(release_key, window):
+    """When a window is read: release ET + WINDOWS[window] minutes."""
+    return release_dt(release_key) + timedelta(minutes=WINDOWS[window])
+
+
+def release_front(release_key):
+    """The release's front meeting, from its PRE-print time: Dec before
+    the Dec 9 decision, Jan from Dec 9. One front per release — it does
+    not flip mid-release (see module docstring)."""
+    return "dec" if window_dt(release_key, "pre") < DECISION_ET else "jan"
+
+
+def _bucket_lower(label):
+    """Lower bound of a '4.25%-4.50%' bucket label, or None if unparseable."""
+    try:
+        return float(label.split("%")[0])
+    except (ValueError, AttributeError):
+        return None
+
+
+def _meeting_probs(computed, meeting_date):
+    """Probability dict for one meeting out of a compute()/intraday dict."""
+    m = next((x for x in computed.get("meetings", [])
+              if x["date"] == meeting_date.isoformat()), None)
+    return (m or {}).get("probabilities")
+
+
+def _modal_lower(probs):
+    """Lower bound of the modal bucket of a probability dict, or None."""
+    if not probs:
+        return None
+    return _bucket_lower(max(probs, key=lambda k: probs[k]))
+
+
+def _hike_thresholds(probs_by_meeting, front):
+    """Fixed hike thresholds (pp) for the jan/mar meetings: the previous
+    meeting's modal bucket + 25bp. Computed once per release (from the
+    pre-print strip) and HELD FIXED across the release's windows — the
+    modal can flip mid-window (Nov 10: Jan modal 4.00-4.25 at 08:29,
+    4.25-4.50 at 08:32), and a threshold that follows the flip makes the
+    hike % fall while the underlying distribution rises. When the front
+    meeting is Jan (post-Dec-9), Jan has no threshold — its hike % is the
+    single bucket above the current range. Returns {"jan": ...|None,
+    "mar": ...|None}."""
+    out = {}
+    if front == "dec":
+        dec_modal = _modal_lower((probs_by_meeting or {}).get("dec"))
+        out["jan"] = (round(dec_modal + 0.25, 2)
+                      if dec_modal is not None else None)
+    else:
+        out["jan"] = None
+    jan_modal = _modal_lower((probs_by_meeting or {}).get("jan"))
+    out["mar"] = (round(jan_modal + 0.25, 2)
+                  if jan_modal is not None else None)
+    return out
+
+
+def _hike_pct(meeting_key, probs_by_meeting, current_range, thresholds,
+              front):
+    """P(hike at this meeting), in percent — the family's modal-conditioned
+    reading, one definition per meeting so the number stays comparable to
+    the Kalshi H25 leg that pays on exactly a 25bp hike at that meeting:
+
+    * the FRONT meeting (dec pre-Dec-9, jan post-Dec-9): the single
+      bucket one above the current range (H-070/H-090 usage: Dec hike
+      93.9% on Nov 19). Caveat: on a hot print mass can shift into the
+      +50bp bucket, so the single bucket can FALL while the hike-side
+      move rises — the full distribution is in the row, and 100 - hold
+      is the "at least one hike" check. A 0% bucket reads as 0.0, not
+      None.
+    * jan (front is Dec): P(Jan terminal >= Dec modal + 25bp) (H-096
+      usage: Jan hike 75.2% = 70.4 + 4.8 on Nov 18).
+    * mar: P(Mar terminal >= Jan modal + 25bp) (same construction as the
+      fallback's mar27_hike).
+
+    A missing threshold is NOT the front meeting: it means the previous
+    meeting's modal is unknown, and the result is None — never the
+    single bucket (which would return the hold bucket as the hike %).
+    The full distributions are kept in the row alongside, so the number
+    can be recomputed under a different definition.
+    """
+    probs = (probs_by_meeting or {}).get(meeting_key)
+    if not probs:
+        return None
+    if meeting_key == front:
+        if current_range is None:
+            return None
+        _lo, hi = current_range
+        return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)
+    thresh = (thresholds or {}).get(meeting_key)
+    if thresh is None:
+        return None
+    total = 0.0
+    for label, p in probs.items():
+        lower = _bucket_lower(label)
+        if lower is not None and lower >= thresh - 1e-9:
+            total += p
+    return round(total, 1)
+
+
+def _score(probs, cur_range, thresholds, front):
+    """(thresholds, hike_pct) for one strip snapshot."""
+    return thresholds, {k: _hike_pct(k, probs, cur_range, thresholds, front)
+                        for k in probs}
+
+
+def _parse_bar_ts(ts):
+    """Bar timestamp string -> tz-aware ET datetime (naive strings are
+    read as ET — the fallback always writes aware ET, this is defense)."""
+    dt = datetime.fromisoformat(ts)
+    return dt if dt.tzinfo is not None else dt.replace(tzinfo=ET)
+
+
+def benchmark_at(at_et, thresholds="auto", min_bar_et=None, front="dec"):
+    """ZQ benchmark for one moment. Always returns a benchmark dict.
+
+    `thresholds`: "auto" computes them from this strip's own modals
+    (the pre window only); a dict holds the release's pre-print
+    thresholds fixed; None means no thresholds are available (jan/mar
+    hike % read None until a pre refresh supplies them). `front` is the
+    RELEASE's front meeting (see release_front), not the window's.
+    `min_bar_et` (post-print windows): every leg's bar must be at or
+    after it, or the benchmark is pending.
+
+    Freshness: the benchmark is fresh only when every leg's bar is
+    within FRESH_TOL_MIN of at_et. Otherwise kind is
+    "zq_intraday_pending" with the bar timestamps recorded — never a
+    stale bar relabeled fresh, never the daily close. There is no
+    daily-close fallback in this protocol (see module docstring).
+    """
+    try:
+        out = fb.intraday_probs(at_et)
+    except Exception as e:  # noqa: BLE001 - pending, never fabricated
+        return {"kind": "zq_intraday_pending", "at_et": at_et.isoformat(),
+                "bar_ts": None, "front_meeting": front,
+                "note": ("intraday ZQ fetch failed (" + str(e) +
+                         "); re-run --refresh once Yahoo serves the bars")}
+    probs = {k: _meeting_probs(out, v) for k, v in BENCH_MEETING.items()}
+    th = (_hike_thresholds(probs, front) if thresholds == "auto"
+          else thresholds)
+    th, hike = _score(probs, out["current_range"], th, front)
+    meta = {"bar_ts": out["bar_ts"],
+            "target_source": out.get("target_source")}
+    stale = []
+    if min_bar_et is not None:
+        stale = [m for m, ts in out["bar_ts"].items()
+                 if _parse_bar_ts(ts) < min_bar_et]
+    lagging = [m for m, ts in out["bar_ts"].items()
+               if _parse_bar_ts(ts) < at_et - timedelta(minutes=FRESH_TOL_MIN)]
+    if stale or lagging:
+        reasons = []
+        if stale:
+            reasons.append("bars for " + ", ".join(stale) +
+                           " predate the release")
+        if lagging:
+            reasons.append("bars for " + ", ".join(lagging) +
+                           " have not caught up to the window (Yahoo delay)")
+        meta["note"] = ("; ".join(reasons) +
+                        "; re-run --refresh once the bars arrive")
+        return _assemble("zq_intraday_pending", at_et, probs,
+                         out["current_range"], th, hike, front, meta)
+    return _assemble("zq_intraday_5m", at_et, probs, out["current_range"],
+                     th, hike, front, meta)
+
+
+def _assemble(kind, at_et, probs, cur_range, thresholds, hike, front, meta):
+    bench = {"kind": kind, "at_et": at_et.isoformat(),
+             "current_range": cur_range, "front_meeting": front,
+             "meetings": probs, "hike_thresholds_pp": thresholds,
+             "hike_pct": hike}
+    bench.update(meta or {})
+    return bench
+
+
+def read_legs(c, tickers):
+    """Orderbook-verified BBO per leg. Returns (legs, n_fetch_ok).
+
+    fetched_ok tracks the FETCH (try/except), not the book: a fetch that
+    succeeds on an empty book is a real one-sided observation (mid None),
+    while a failed fetch records fetched_ok False. The caller refuses to
+    write a row when n_fetch_ok is 0, so a failed read never locks the
+    window.
+    """
+    from hypothesis_reads import book  # noqa: E402 (lazy: no keys at import)
+    ts = datetime.now(timezone.utc).isoformat()
+    out = []
+    n_ok = 0
+    for t in tickers:
+        ok = True
+        try:
+            yb, ya = book(c, t)
+            n_ok += 1
+        except Exception as e:  # noqa: BLE001
+            print(f"  !! {t}: orderbook fetch failed: {e}", file=sys.stderr)
+            yb, ya = None, None
+            ok = False
+        out.append({"ticker": t, "ts": ts,
+                    "bid_c": yb, "ask_c": ya,
+                    "mid_c": (round((yb + ya) / 2, 2)
+                              if (yb is not None and ya is not None) else None),
+                    "spread_c": (round(ya - yb, 2)
+                                 if (yb is not None and ya is not None)
+                                 else None),
+                    "two_sided": yb is not None and ya is not None,
+                    "fetched_ok": ok,
+                    "source": "orderbook"})
+    return out, n_ok
+
+
+def _load_rows(path):
+    if not path.exists():
+        return []
+    rows = []
+    for line in path.read_text().splitlines():
+        if not line.strip():
+            continue
+        try:
+            rows.append(json.loads(line))
+        except json.JSONDecodeError:
+            print(f"  !! skipping unparseable line in {path.name}: "
+                  f"{line[:80]}", file=sys.stderr)
+    return rows
+
+
+def _find_row(rows, release, window, hypothesis, dry_run):
+    """Latest row for (release, window, hypothesis, dry_run), or None."""
+    for r in reversed(rows):
+        if (r.get("release") == release and r.get("window") == window
+                and r.get("hypothesis") == hypothesis
+                and r.get("dry_run", False) == dry_run):
+            return r
+    return None
+
+
+def _append_row(path, row):
+    path.parent.mkdir(parents=True, exist_ok=True)
+    with open(path, "a") as f:
+        f.write(json.dumps(row) + "\n")
+
+
+def _rewrite_rows(path, rows):
+    """Atomic whole-file rewrite (refresh path). Unique tmp name so two
+    concurrent refreshes cannot share one."""
+    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
+    with open(tmp, "w") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+    os.replace(tmp, path)
+
+
+def passthroughs(pre_row, row, bench_key):
+    """Per-leg ΔKalshi mid (c) / Δbenchmark (pp) vs the pre-print row.
+
+    Returns (entries, note). One entry per leg with a mid in both rows.
+    Requires the pre and post rows to carry the SAME benchmark kind
+    (both zq_intraday_5m) and the Dec modal to be unchanged between
+    them (a moved Dec modal means the realized Dec outcome differs from
+    the pre-print modal the thresholds assume). Anything else scores
+    nothing — never a cross-kind subtraction, never inf on a zero
+    benchmark move.
+    """
+    if pre_row is None or row is None:
+        return [], "no pre row"
+    pre_kind = (pre_row.get("benchmark") or {}).get("kind")
+    kind = (row.get("benchmark") or {}).get("kind")
+    if pre_kind != kind or kind != "zq_intraday_5m":
+        return [], "benchmark kinds differ or not intraday"
+    pre_dec = _modal_lower((pre_row.get("benchmark") or {})
+                           .get("meetings", {}).get("dec"))
+    dec = _modal_lower((row.get("benchmark") or {})
+                       .get("meetings", {}).get("dec"))
+    if pre_dec is not None and dec is not None and pre_dec != dec:
+        return [], "dec modal moved — threshold basis stale"
+    pre_b = (pre_row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
+    b = (row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
+    if pre_b is None or b is None:
+        return [], "benchmark hike % missing"
+    d_bench = round(b - pre_b, 2)
+    if d_bench == 0:
+        return [], "zero benchmark move"
+    pre_legs = {l["ticker"]: l for l in pre_row.get("legs", [])}
+    out = []
+    for leg in row.get("legs", []):
+        pre_leg = pre_legs.get(leg["ticker"])
+        if not pre_leg:
+            continue
+        if pre_leg.get("mid_c") is None or leg.get("mid_c") is None:
+            continue
+        d_kalshi = round(leg["mid_c"] - pre_leg["mid_c"], 2)
+        out.append({"leg": leg["ticker"], "benchmark_meeting": bench_key,
+                    "d_kalshi_c": d_kalshi, "d_benchmark_pp": d_bench,
+                    "ratio": round(d_kalshi / d_bench, 3)})
+    if not out:
+        return [], "no leg with a mid in both rows"
+    return out, None
+
+
+def do_read(release, window, tickers, bench_key, hypothesis, force):
+    """Capture one window and append its row. Returns the row.
+
+    Legs are read FIRST (time-critical); the benchmark is historical by
+    window time and follows. The front meeting and the hike thresholds
+    come from the release's pre-print strip, held fixed across windows.
+    """
+    rows = _load_rows(OUT)
+    if _find_row(rows, release, window, hypothesis, False) is not None \
+            and not force:
+        raise SystemExit(
+            f"{release} {window} (hypothesis {hypothesis}) already recorded "
+            f"in {OUT.name} (re-run with --force to append a second read)")
+    wdt = window_dt(release, window)
+    now_et = datetime.now(ET)
+    forced_early = False
+    if now_et < wdt - timedelta(seconds=60):
+        if not force:
+            raise SystemExit(
+                f"window {window} for {release} is at "
+                f"{wdt.strftime('%H:%M')} ET "
+                f"({wdt.astimezone(PT).strftime('%H:%M')} PT); it is now "
+                f"{now_et.strftime('%H:%M')} ET — run at/after the window "
+                "time (or --force to read early and label it so)")
+        forced_early = True
+    # Legs first: the book at the window time cannot be re-queried later.
+    from live_trade import client  # noqa: E402 (lazy: no keys at import)
+    legs, n_ok = read_legs(client(), tickers)
+    legs_read_ts = datetime.now(timezone.utc).isoformat()
+    window_lag_min = round((datetime.now(ET) - wdt).total_seconds() / 60.0, 1)
+    if n_ok == 0:
+        raise SystemExit(
+            "no leg fetched OK — not writing a row (the window stays open "
+            "for a retry)")
+    front = release_front(release)
+    pre = (_find_row(rows, release, "pre", hypothesis, False)
+           if window in ("t2m", "t120m") else None)
+    if window == "pre":
+        th = "auto"
+    else:
+        th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
+    min_bar = release_dt(release) if window in ("t2m", "t120m") else None
+    bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar, front=front)
+    pts, pts_note = ([], None)
+    if window in ("t2m", "t120m"):
+        pts, pts_note = passthroughs(pre, {"legs": legs, "benchmark": bench},
+                                     bench_key)
+    row = {"ts": datetime.now(timezone.utc).isoformat(),
+           "release": release,
+           "release_label": RELEASES[release][0],
+           "release_et": release_dt(release).isoformat(),
+           "window": window,
+           "window_et": wdt.isoformat(),
+           "legs_read_ts": legs_read_ts,
+           "window_lag_min": window_lag_min,
+           "forced_early": forced_early,
+           "hypothesis": hypothesis,
+           "benchmark_leg": bench_key,
+           "dry_run": False,
+           "legs": legs,
+           "benchmark": bench,
+           "benchmark_pending": bench.get("kind") == "zq_intraday_pending",
+           "passthrough": pts,
+           "passthrough_note": pts_note}
+    _append_row(OUT, row)
+    return row
+
+
+def _rescore_row(row, thresholds, front, bench_key, pre_row):
+    """Re-score one row's benchmark + pass-through under `thresholds`
+    (used when a pre refresh supplies the yardstick the row lacked).
+    Mutates the row in place; returns True if anything changed."""
+    bench = row.get("benchmark") or {}
+    if bench.get("kind") != "zq_intraday_5m":
+        return False
+    probs = bench.get("meetings") or {}
+    th, hike = _score(probs, bench.get("current_range"), thresholds, front)
+    changed = (bench.get("hike_thresholds_pp") != th
+               or bench.get("hike_pct") != hike)
+    bench["hike_thresholds_pp"] = th
+    bench["hike_pct"] = hike
+    if pre_row is not None and row.get("window") in ("t2m", "t120m"):
+        pts, note = passthroughs(pre_row, row, bench_key)
+        if pts != row.get("passthrough") or note != row.get("passthrough_note"):
+            changed = True
+        row["passthrough"] = pts
+        row["passthrough_note"] = note
+    return changed
+
+
+def do_refresh(release, window, hypothesis, bench_key_arg):
+    """Fill in a pending benchmark for an already-recorded window.
+
+    Re-reads the benchmark for the window time (from Yahoo history, now
+    that the bars have arrived) and rewrites the row in place. Refreshing
+    `pre` also re-scores the release's t2m/t120m rows under the fresh
+    pre thresholds and recomputes their pass-throughs. The file is
+    re-loaded AFTER the Yahoo fetch, so rows appended by a concurrent
+    read during the fetch are not clobbered. Exits 1 without touching
+    the file when the benchmark is still pending or the row is missing.
+    """
+    rows = _load_rows(OUT)
+    row = _find_row(rows, release, window, hypothesis, False)
+    if row is None:
+        raise SystemExit(f"no {release} {window} row for hypothesis "
+                         f"{hypothesis} in {OUT.name} — read the window "
+                         "first")
+    bench_key = row.get("benchmark_leg") or bench_key_arg
+    front = row.get("benchmark", {}).get("front_meeting") \
+        or release_front(release)
+    if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m" \
+            and window != "pre":
+        print(f"{release} {window}: benchmark already fresh "
+              "(zq_intraday_5m) — nothing to do")
+        return 0
+    wdt = window_dt(release, window)
+    if window == "pre":
+        th = "auto"
+        min_bar = None
+    else:
+        pre = _find_row(rows, release, "pre", hypothesis, False)
+        th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
+        min_bar = release_dt(release)
+    bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar, front=front)
+    if bench.get("kind") != "zq_intraday_5m":
+        print(f"{release} {window}: benchmark still pending "
+              f"({bench.get('note', 'unavailable')}) — re-run --refresh "
+              "later")
+        return 1
+    # Re-load AFTER the Yahoo fetch: a concurrent do_read may have
+    # appended rows during it, and they must survive the rewrite.
+    rows = _load_rows(OUT)
+    row = _find_row(rows, release, window, hypothesis, False)
+    if row is None:
+        print(f"{release} {window}: row vanished during refresh — "
+              "re-run --refresh")
+        return 1
+    row["benchmark"] = bench
+    row["benchmark_pending"] = False
+    pre = _find_row(rows, release, "pre", hypothesis, False)
+    if window == "pre":
+        # The fresh pre strip is the release's yardstick: re-score the
+        # post windows under its thresholds and recompute pass-throughs.
+        th = (bench.get("hike_thresholds_pp") or {})
+        for r in rows:
+            if (r.get("release") == release
+                    and r.get("hypothesis") == hypothesis
+                    and r.get("window") in ("t2m", "t120m")):
+                _rescore_row(r, th, front,
+                             r.get("benchmark_leg") or bench_key_arg, row)
+    elif pre is not None:
+        pts, note = passthroughs(pre, row, bench_key)
+        row["passthrough"] = pts
+        row["passthrough_note"] = note
+    _rewrite_rows(OUT, rows)
+    print(json.dumps(row, indent=1))
+    return 0
+
+
+def dry_run():
+    """Replay the Nov 10 CPI print: pre / T+2m / T+120m benchmarks from
+    Yahoo intraday history + the held H-096 leg values. Proves the
+    benchmark path end to end on a real print; the Kalshi side is a
+    labeled archive proxy, not a fresh read. Rows go to the SEPARATE
+    dry-run file (OUT_DRYRUN), never the production log."""
+    print("dry-run: replaying the Nov 10 CPI print (held H-096 archive)")
+    front = release_front("cpi-oct")
+    rows_out = []
+    pre_row = None
+    for window in ("pre", "t2m", "t120m"):
+        wdt = window_dt("cpi-oct", window)
+        th = "auto" if window == "pre" else (
+            (pre_row or {}).get("benchmark") or {}).get("hike_thresholds_pp")
+        min_bar = release_dt("cpi-oct") if window in ("t2m", "t120m") else None
+        bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar,
+                             front=front)
+        leg = {"ticker": DRY_RUN_LEG["ticker"],
+               "ts": datetime.now(timezone.utc).isoformat(),
+               "bid_c": None, "ask_c": None,
+               "mid_c": (DRY_RUN_LEG["pre_c"] if window == "pre"
+                         else DRY_RUN_LEG["t6m_c"] if window == "t2m"
+                         else None),
+               "spread_c": None, "two_sided": False, "fetched_ok": True,
+               "source": ("held_h96_archive (pre-print level)"
+                          if window == "pre"
+                          else "held_h96_archive (T+6m proxy, NOT a "
+                          "T+2m quote)" if window == "t2m"
+                          else "held_h96_archive (no T+120m quote held)"),
+               "note": ("No T+2m/T+120m Jan quotes were held for Nov 10; "
+                        "the T+6m read is the closest held leg quote.")}
+        row = {"ts": datetime.now(timezone.utc).isoformat(),
+               "release": "cpi-oct", "release_label": RELEASES["cpi-oct"][0],
+               "release_et": release_dt("cpi-oct").isoformat(),
+               "window": window, "window_et": wdt.isoformat(),
+               "legs_read_ts": None, "window_lag_min": None,
+               "forced_early": False, "hypothesis": "H-096",
+               "benchmark_leg": "jan", "dry_run": True, "legs": [leg],
+               "benchmark": bench,
+               "benchmark_pending": bench.get("kind")
+               == "zq_intraday_pending",
+               "passthrough": [], "passthrough_note": None}
+        if window in ("t2m", "t120m"):
+            pts, note = passthroughs(pre_row, row, "jan")
+            row["passthrough"] = pts
+            row["passthrough_note"] = note
+        if window == "pre":
+            pre_row = row
+        rows_out.append(row)
+        hk = (bench.get("hike_pct") or {}).get("jan")
+        print(f"  {window}: benchmark {bench.get('kind')} Jan hike {hk}% | "
+              f"leg mid {leg['mid_c']}c ({leg['source']}) | "
+              f"passthrough {row['passthrough']}")
+    for r in rows_out:
+        _append_row(OUT_DRYRUN, r)
+    print(f"rows appended to {OUT_DRYRUN}")
+
+
+def schedule(release):
+    """Print when each window for a release is read, ET and PT."""
+    rdt = release_dt(release)
+    print(f"{RELEASES[release][0]} ({release}): release "
+          f"{rdt.strftime('%a %Y-%m-%d %H:%M')} ET / "
+          f"{rdt.astimezone(PT).strftime('%H:%M')} PT")
+    for w in ("pre", "t2m", "t120m"):
+        wdt = window_dt(release, w)
+        print(f"  {w:6s} {wdt.strftime('%H:%M')} ET / "
+              f"{wdt.astimezone(PT).strftime('%H:%M')} PT — "
+              f"python print_time_read.py --release {release} "
+              f"--window {w} --legs <TICKERS> --benchmark-leg jan")
+    print("Run each window at/after its time (a one-time job or manual "
+          "run); the script refuses to read a window early. The ZQ "
+          "benchmark arrives on Yahoo's delay — if a row lands with "
+          "benchmark_pending, re-run --refresh for that window ~15 min "
+          "later to fill it in.")
+
+
+def selftest():
+    """No-network unit checks: window math, bar selection, pass-through."""
+    ok = True
+
+    def check(name, cond):
+        nonlocal ok
+        print(f"  {'ok' if cond else 'FAIL'} {name}")
+        ok = ok and bool(cond)
+
+    # Window math: CPI 08:30 ET -> pre 08:29, T+2m 08:32, T+120m 10:30 ET.
+    # Nov 10 2026 is EST (UTC-5); 08:30 ET == 13:30 UTC.
+    check("pre is release - 1m",
+          window_dt("cpi-oct", "pre") == datetime(2026, 11, 10, 8, 29,
+                                                  tzinfo=ET))
+    check("t2m is release + 2m",
+          window_dt("cpi-oct", "t2m") == datetime(2026, 11, 10, 8, 32,
+                                                  tzinfo=ET))
+    check("t120m is release + 120m",
+          window_dt("cpi-oct", "t120m") == datetime(2026, 11, 10, 10, 30,
+                                                    tzinfo=ET))
+    check("ET->UTC is EST in November",
+          window_dt("cpi-oct", "t2m").astimezone(timezone.utc).hour == 13)
+    # FOMC decision 14:00 ET -> T+120m 16:00 ET.
+    check("fomc t120m is 16:00 ET",
+          window_dt("fomc-dec", "t120m") == datetime(2026, 12, 9, 16, 0,
+                                                     tzinfo=ET))
+    # The four forward prints are in the table.
+    check("forward prints present",
+          all(k in RELEASES for k in
+              ("core-pce-oct", "payrolls-nov", "cpi-nov", "ppi-nov")))
+    # One front per release, from the pre-print time: fomc-dec's pre is
+    # 13:59 Dec 9 (front dec), cpi-nov's pre is Dec 10 (front jan).
+    check("fomc-dec front is dec (pre 13:59 Dec 9)",
+          release_front("fomc-dec") == "dec")
+    check("cpi-nov front is jan (pre Dec 10)",
+          release_front("cpi-nov") == "jan")
+    # Bar selection: last bar at or before the target (5m bars).
+    bars = {datetime(2026, 11, 10, 8, 25, tzinfo=ET): 96.10,
+            datetime(2026, 11, 10, 8, 30, tzinfo=ET): 96.12,
+            datetime(2026, 11, 10, 8, 35, tzinfo=ET): 96.15}
+    got = fb._last_bar_at(bars, datetime(2026, 11, 10, 8, 32, tzinfo=ET))
+    check("last bar <= T+2m is the 08:30 bar",
+          got is not None and got[0].minute == 30 and got[1] == 96.12)
+    check("bar >30 min stale is None",
+          fb._last_bar_at(bars, datetime(2026, 11, 10, 9, 6, tzinfo=ET))
+          is None)
+    check("bar exactly 30 min old is still usable",
+          fb._last_bar_at(bars, datetime(2026, 11, 10, 9, 5, tzinfo=ET))
+          is not None)
+    check("no bar at/before target is None",
+          fb._last_bar_at(bars, datetime(2026, 11, 10, 8, 20, tzinfo=ET))
+          is None)
+    # Hike-% definitions pinned on the Nov 19 strip (fedwatch_fallback
+    # row trade_date 2026-11-19): dec is the single bucket, jan/mar are
+    # the modal-conditioned sums.
+    nov19 = {"dec": {"4.00%-4.25%": 93.9, "4.25%-4.50%": 6.1},
+             "jan": {"4.00%-4.25%": 29.2, "4.25%-4.50%": 66.6,
+                     "4.50%-4.75%": 4.2},
+             "mar": {"4.00%-4.25%": 9.8, "4.25%-4.50%": 41.8,
+                     "4.50%-4.75%": 45.6, "4.75%-5.00%": 2.8}}
+    check("dec hike is the single bucket (93.9, not 100.0)",
+          _hike_pct("dec", nov19, (3.75, 4.00), {"jan": 4.25, "mar": 4.50},
+                    "dec") == 93.9)
+    check("jan hike is Dec-modal+25bp (66.6+4.2 = 70.8)",
+          _hike_pct("jan", nov19, (3.75, 4.00), {"jan": 4.25, "mar": 4.50},
+                    "dec") == 70.8)
+    check("mar hike is Jan-modal+25bp (45.6+2.8 = 48.4, matches fallback)",
+          _hike_pct("mar", nov19, (3.75, 4.00), {"jan": 4.25, "mar": 4.50},
+                    "dec") == 48.4)
+    check("hike thresholds pinned (jan 4.25, mar 4.50)",
+          _hike_thresholds(nov19, "dec") == {"jan": 4.25, "mar": 4.50})
+    # A 0% dec bucket reads as 0.0, not None.
+    check("dec hike is 0.0 when the +25bp bucket is present at 0.0",
+          _hike_pct("dec", {"dec": {"4.00%-4.25%": 0.0}}, (3.75, 4.00),
+                    {"jan": 4.25, "mar": 4.50}, "dec") == 0.0)
+    check("dec hike is 0.0 when calc omits the +25bp bucket",
+          _hike_pct("dec", {"dec": {"3.75%-4.00%": 100.0}}, (3.75, 4.00),
+                    {"jan": 4.25, "mar": 4.50}, "dec") == 0.0)
+    # A missing threshold is None, never the single bucket: with no Dec
+    # distribution the Jan hike is unknown, not the hold bucket.
+    check("missing dec modal -> jan hike None (not hold)",
+          _hike_pct("jan", {"jan": {"4.00%-4.25%": 50.0,
+                                    "4.25%-4.50%": 50.0}},
+                    (3.75, 4.00), {"jan": None, "mar": 4.50}, "dec") is None)
+    check("missing jan modal -> mar hike None",
+          _hike_pct("mar", {"mar": {"4.25%-4.50%": 50.0,
+                                    "4.50%-4.75%": 50.0}},
+                    (3.75, 4.00), {"jan": 4.25, "mar": None}, "dec") is None)
+    # Modal-flip guard: Nov 10 pre -> T+2m. The Jan modal flips
+    # 4.00-4.25 -> 4.25-4.50 while the Mar distribution shifts UP
+    # (4.50-4.75: 19.0 -> 29.5). With the pre-print threshold held
+    # fixed (>= 4.25), the Mar hike rises 69.0 -> 79.5; with a
+    # re-computed threshold (>= 4.50) it would wrongly fall to 32.6.
+    nov10_pre = {"dec": {"3.75%-4.00%": 2.7, "4.00%-4.25%": 97.3},
+                 "jan": {"3.75%-4.00%": 1.7, "4.00%-4.25%": 62.5,
+                         "4.25%-4.50%": 35.7},
+                 "mar": {"3.75%-4.00%": 0.8, "4.00%-4.25%": 30.2,
+                         "4.25%-4.50%": 50.0, "4.50%-4.75%": 19.0}}
+    nov10_t2m = {"dec": {"4.00%-4.25%": 88.5, "4.25%-4.50%": 11.5},
+                 "jan": {"4.00%-4.25%": 43.8, "4.25%-4.50%": 50.4,
+                         "4.50%-4.75%": 5.8},
+                 "mar": {"4.00%-4.25%": 20.5, "4.25%-4.50%": 46.9,
+                         "4.50%-4.75%": 29.5, "4.75%-5.00%": 3.1}}
+    th_pre = _hike_thresholds(nov10_pre, "dec")
+    check("pre thresholds are jan 4.25 / mar 4.25",
+          th_pre == {"jan": 4.25, "mar": 4.25})
+    check("fixed-threshold Mar hike rises pre -> T+2m (69.0 -> 79.5)",
+          _hike_pct("mar", nov10_pre, (3.75, 4.00), th_pre, "dec") == 69.0
+          and _hike_pct("mar", nov10_t2m, (3.75, 4.00), th_pre, "dec")
+          == 79.5)
+    check("recomputed threshold would wrongly fall to 32.6",
+          _hike_pct("mar", nov10_t2m, (3.75, 4.00),
+                    _hike_thresholds(nov10_t2m, "dec"), "dec") == 32.6)
+    # Post-Dec-9 front meeting: Jan is the single bucket above the NEW
+    # current range (4.00-4.25 after a Dec hike); Mar is conditioned on
+    # the Jan modal.
+    post_dec = {"dec": {"4.00%-4.25%": 100.0},
+                "jan": {"4.00%-4.25%": 30.0, "4.25%-4.50%": 65.0,
+                        "4.50%-4.75%": 5.0},
+                "mar": {"4.25%-4.50%": 40.0, "4.50%-4.75%": 50.0,
+                        "4.75%-5.00%": 10.0}}
+    check("post-Dec-9 thresholds are jan None / mar 4.50",
+          _hike_thresholds(post_dec, "jan") == {"jan": None, "mar": 4.50})
+    check("post-Dec-9 jan hike is the single bucket (65.0)",
+          _hike_pct("jan", post_dec, (4.00, 4.25),
+                    _hike_thresholds(post_dec, "jan"), "jan") == 65.0)
+    check("post-Dec-9 mar hike is Jan-modal+25bp (50.0+10.0)",
+          _hike_pct("mar", post_dec, (4.00, 4.25),
+                    _hike_thresholds(post_dec, "jan"), "jan") == 60.0)
+    # Pass-through (per leg): Nov 10 archive numbers (pre 20.0c,
+    # T+6m 35.5c; Jan hike 19.3% -> 65.1%) give 15.5 / 45.8 = 0.338.
+    # Both rows must carry the same benchmark kind, and the Dec modal
+    # must not move between them.
+    pre = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 36.0}],
+           "benchmark": {"kind": "zq_intraday_5m",
+                         "meetings": {"dec": {"4.00%-4.25%": 97.3}},
+                         "hike_pct": {"jan": 19.3}}}
+    row = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 38.0}],
+           "benchmark": {"kind": "zq_intraday_5m",
+                         "meetings": {"dec": {"4.00%-4.25%": 88.5}},
+                         "hike_pct": {"jan": 65.1}}}
+    pts, note = passthroughs(pre, row, "jan")
+    check("archive pass-through is per leg (Jan 0.338, Mar 0.044)",
+          len(pts) == 2 and note is None
+          and pts[0] == {"leg": "KXFEDDECISION-27JAN-H25",
+                         "benchmark_meeting": "jan", "d_kalshi_c": 15.5,
+                         "d_benchmark_pp": 45.8, "ratio": 0.338}
+          and pts[1]["leg"] == "KXFEDDECISION-27MAR-H25"
+          and pts[1]["ratio"] == 0.044)
+    check("mixed benchmark kinds score nothing",
+          passthroughs(pre, {**row, "benchmark": {"kind": "zq_daily_close",
+                                                  "meetings": {
+                                                      "dec": {
+                                                          "4.00%-4.25%": 88.5}},
+                                                  "hike_pct": {"jan": 65.1}}},
+                       "jan")[0] == [])
+    check("moved dec modal scores nothing (threshold basis stale)",
+          passthroughs(pre, {**row, "benchmark": {
+              "kind": "zq_intraday_5m",
+              "meetings": {"dec": {"3.75%-4.00%": 90.0}},
+              "hike_pct": {"jan": 65.1}}}, "jan")[0] == [])
+    check("zero benchmark move scores nothing, not inf",
+          passthroughs(pre, {"legs": [{"ticker":
+                                       "KXFEDDECISION-27JAN-H25",
+                                       "mid_c": 21.0}],
+                            "benchmark": {"kind": "zq_intraday_5m",
+                                         "meetings": {
+                                             "dec": {"4.00%-4.25%": 88.5}},
+                                         "hike_pct": {"jan": 19.3}}},
+                       "jan")[0] == [])
+    check("one-sided leg (mid None) scores nothing",
+          passthroughs({"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
+                                  "mid_c": None}],
+                        "benchmark": {"kind": "zq_intraday_5m",
+                                      "meetings": {
+                                          "dec": {"4.00%-4.25%": 97.3}},
+                                      "hike_pct": {"jan": 19.3}}},
+                       row, "jan")[0] == [])
+    check("missing pre row scores nothing",
+          passthroughs(None, row, "jan") == ([], "no pre row"))
+    print("selftest: " + ("ALL OK" if ok else "FAILURES — see above"))
+    return 0 if ok else 1
+
+
+def main(argv):
+    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
+    ap.add_argument("--release", choices=sorted(RELEASES),
+                    help="release to read")
+    ap.add_argument("--window", choices=sorted(WINDOWS),
+                    help="pre | t2m | t120m")
+    ap.add_argument("--legs", nargs="*", default=[],
+                    help="Kalshi tickers to read (orderbook-verified)")
+    ap.add_argument("--benchmark-leg", choices=sorted(BENCH_MEETING),
+                    default="jan",
+                    help="ZQ meeting the pass-through is scored against")
+    ap.add_argument("--hypothesis", default=None,
+                    help="e.g. H-096 (recorded on the row)")
+    ap.add_argument("--force", action="store_true",
+                    help="read a window early / re-read an existing window")
+    ap.add_argument("--refresh", nargs=2, metavar=("RELEASE", "WINDOW"),
+                    help="fill a pending benchmark for a recorded window")
+    ap.add_argument("--schedule", metavar="RELEASE",
+                    help="print read times for a release and exit")
+    ap.add_argument("--dry-run", action="store_true",
+                    help="replay the Nov 10 CPI print from held data")
+    ap.add_argument("--selftest", action="store_true",
+                    help="no-network unit checks (window math, bars, ratio)")
+    a = ap.parse_args(argv)
+    if a.selftest:
+        return selftest()
+    if a.schedule:
+        if a.schedule not in RELEASES:
+            ap.error(f"unknown release {a.schedule}")
+        schedule(a.schedule)
+        return 0
+    if a.refresh:
+        release, window = a.refresh
+        if release not in RELEASES or window not in WINDOWS:
+            ap.error(f"unknown release/window {a.refresh}")
+        return do_refresh(release, window, a.hypothesis, a.benchmark_leg)
+    if a.dry_run:
+        dry_run()
+        return 0
+    if not a.release or not a.window:
+        ap.error("--release and --window are required (or --dry-run / "
+                 "--selftest / --schedule / --refresh)")
+    if not a.legs:
+        ap.error("--legs needs at least one Kalshi ticker")
+    row = do_read(a.release, a.window, a.legs, a.benchmark_leg,
+                  a.hypothesis, force=a.force)
+    print(json.dumps(row, indent=1))
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

* **Zero-volume 5m ZQ bars permanently lock windows in `zq_intraday_pending`** (`benchmark_at`, lines 115–118, 294–309):
  ```python
  FRESH_TOL_MIN = 10
  ...
      if min_bar_et is not None:
          stale = [m for m, ts in out["bar_ts"].items()
                   if _parse_bar_ts(ts) < min_bar_et]
      lagging = [m for m, ts in out["bar_ts"].items()
                 if _parse_bar_ts(ts) < at_et - timedelta(minutes=FRESH_TOL_MIN)]
  ```
  Yahoo omits 5m bars with zero trades. Requiring **every** contract in `out["bar_ts"]` to print inside the single `08:30` bar at `t2m` (`min_bar_et = 08:30`, `at_et = 08:32`) and inside `[at_et - 10m, at_et]` at `pre`/`t120m` conflates "Yahoo feed is delayed" with "contract had no trades in those 1–2 bars" (contradicting `fb._last_bar_at`'s 30-min tolerance on lines 725–730). On `cpi-nov` (Dec 10) and `ppi-nov` (Dec 11), static `fb.MEETING` (Dec 9) is already in the past, so spot-month `ZQZ26` has no remaining FOMC sensitivity and routinely prints zero trades in `[08:30, 08:35)`; likewise deferred/anchor ZQ months often go >10m without a trade before `08:29` or `10:30`/`16:00`. `--refresh` will exit 1 forever because those bars will never exist. Check feed catch-up via the max bar timestamp across the strip (or wall-clock > `at_et` + exchange delay), not per-leg volume in a 10m slice, and do not apply `min_bar_et` to meetings already past.

* **No late-read guard on `do_read` — a delayed `pre` read captures post-print Kalshi quotes as the pre-print baseline** (`do_read`, lines 462–475):
  ```python
      if now_et < wdt - timedelta(seconds=60):
          if not force:
              raise SystemExit(...)
          forced_early = True
      # Legs first: the book at the window time cannot be re-queried later.
      from live_trade import client  # noqa: E402 (lazy: no keys at import)
      legs, n_ok = read_legs(client(), tickers)
  ```
  `pre` is `release - 1m` (`08:29:00` for an `08:30:00` print), and `schedule()` tells the operator *"Run each window at/after its time; the script refuses to read a window early."* There is no upper-bound check before or after `read_legs()`. If `pre` runs >=60s late (cron lag, slow auth, manual delay -> `>= 08:30:00 ET`), `do_read` writes **post-release** Kalshi quotes as `window: "pre"` with `forced_early: False`, causing `passthroughs()` to score `d_kalshi_c` against an already-repriced baseline (false ~0 pass-through). Similarly, running `t2m` 30m late records a T+32m book as `t2m`. Gate `pre` strictly on `post_fetch_et < release_dt(release)` (and bound `window_lag_min` on `t2m`/`t120m`), refusing to score contaminated reads.

* **Post-Dec-9 `current_range` lag inverts `jan` hike % sign, and `passthroughs()` lacks a `current_range` consistency check + mis-guards modal moves** (`_hike_pct`, lines 232–237; `passthroughs`, lines 418–427):
  ```python
      if meeting_key == front:
          if current_range is None:
              return None
          _lo, hi = current_range
          return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)
  ```
  ```python
      if pre_dec is not None and dec is not None and pre_dec != dec:
          return [], "dec modal moved — threshold basis stale"
  ```
  1. On `cpi-nov` (`2026-12-10 08:30 ET`, 18.5h after the Dec 9 FOMC decision), `release_front` flips to `"jan"`. FRED's `DFEDTARU`/`DFEDTARL` (H.15 publishes 16:15 ET; NY Fed publishes Dec 10 effective rate on Dec 11 morning) is frequently not updated by 08:29 ET the next morning. If Dec hiked 25bp to `4.00%-4.25%` while `current_range` still reads `(3.75, 4.00)` (or `"estimated"`), `_hike_pct("jan", ...)` looks up `"4.00%-4.25%"` — now the **Jan HOLD** bucket — silently inverting the sign of `d_benchmark_pp` ($\Delta P(\text{Hold}) \approx -\Delta P(\text{Hike})$).
  2. If FRED updates *between* `pre`/`t2m` and `t120m` (or a later `--refresh`), `passthroughs()` does not check `pre_row["benchmark"].get("current_range") == row["benchmark"].get("current_range")`, subtracting pre-print `P(Hold)` from post-print `P(Hike)`. Also refuse to score post-Dec-9 rows unless `target_source == "fred"` and `current_range` matches the post-Dec-9 rate.
  3. `pre_dec != dec` unconditionally blocks `bench_key == "dec"` (H-070/H-090) whenever Dec flips across 50%, even though `front == "dec"` uses **no** modal threshold at all; conversely, post-Dec-9 (`front == "jan"`) with `bench_key == "mar"` conditions on `jan` modal, which is never checked.

* **Stale `zq_intraday_pending` `pre` thresholds leak into finalized `t2m`/`t120m` rows** (`benchmark_at`, lines 287–309; `do_read`, line 487; `do_refresh`, line 567):
  ```python
      th = (_hike_thresholds(probs, front) if thresholds == "auto"
            else thresholds)
      th, hike = _score(probs, out["current_range"], th, front)
      ...
      if stale or lagging:
          return _assemble("zq_intraday_pending", at_et, probs,
                           out["current_range"], th, hike, front, meta)
  ```
  ```python
      th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
  ```
  On a live `pre` read at `08:29`, Yahoo's ~10m-delayed bars (~`08:15`, `<30m` old so `fb.intraday_probs` does not raise) hit `lagging` and write `"kind": "zq_intraday_pending"` **with non-null `hike_thresholds_pp` computed from stale bars** (contradicting line 268: *"jan/mar hike % read None until a pre refresh supplies them"*). If `t120m` runs (or `t2m` is refreshed) before `pre` is refreshed, `do_read`/`do_refresh` pulls `th` from that pending `pre` row without checking `pre["benchmark"]["kind"] == "zq_intraday_5m"`, writing `t2m`/`t120m` with `"kind": "zq_intraday_5m"` (`benchmark_pending: False`) scored on stale thresholds.

* **Pulled Kalshi orderbooks with 1c/99c GTC dust score as `mid_c = 50.0c`** (`read_legs`, lines 346–353; `passthroughs`, lines 436–441):
  ```python
                    "mid_c": (round((yb + ya) / 2, 2)
                              if (yb is not None and ya is not None) else None),
  ```
  At `T+2m` after CPI/Payrolls/FOMC, market makers routinely pull quotes on thin `KXFEDDECISION` legs while retail 1c YES / 1c NO (`ask_c = 99c`) stubs remain. With no max-spread check in `read_legs` or `passthroughs`, a `1c / 99c` (`spread_c = 98`) stub book records `two_sided: True, mid_c: 50.0` and produces a bogus `d_kalshi_c` and pass-through `ratio`.

* **Cumulative modal-tail formula `_hike_pct` for non-front meetings conflates prior-meeting moves with that meeting's Kalshi `H25` leg** (`_hike_pct`, lines 238–246; `selftest`, lines 774–791):
  ```python
      for label, p in probs.items():
          lower = _bucket_lower(label)
          if lower is not None and lower >= thresh - 1e-9:
              total += p
  ```
  `KXFEDDECISION-27MAR-H25` pays on a +25bp hike **at the March meeting** ($R_{\text{Mar}} - R_{\text{Jan}} = +25\text{bp}$), not on cumulative terminal rate $R_{\text{Mar}} \ge \text{Jan\_modal} + 25\text{bp}$. In `selftest`'s own Nov 10 data (`nov10_pre` -> `nov10_t2m`), expected cumulative hikes by Jan rose `1.340 -> 1.620` (+28.0pp = +7.0bp) and by Mar rose `1.872 -> 2.152` (+28.0pp = +7.0bp) — so ZQ's implied **March meeting hike probability moved `0.0 pp`** (`53.2% -> 53.2%`), yet fixed-threshold `_hike_pct("mar")` reports **`+10.5 pp`** (`69.0% -> 79.5%`) purely because January shifted the base distribution up. Using this as `d_benchmark_pp` for `--benchmark-leg mar` fabricates a benchmark move where none occurred (same issue affects `jan` whenever `dec` shifts materially without flipping modal, e.g. `97.3% -> 88.5%` + `11.5%` at +50bp = +3.55bp in Dec on Nov 10).

* **`--hypothesis` mismatch between docstring/`schedule()` and `_find_row` breaks `pre` lookup on live reads** (lines 81–86, 373–380, 673–677):
  Docstring lines 81–86 pass `--hypothesis H-096` on `pre` and `--refresh` while omitting it on `t2m`/`t120m`, and `schedule()` omits `--hypothesis` on all commands. Because `_find_row` matches `r.get("hypothesis") == hypothesis` (`"H-096"` vs `None`), running the printed `schedule()` command for `t2m` after `pre --hypothesis H-096` fails to find `pre`, locking the live `t2m` row with `hike_thresholds_pp: None` and `passthrough_note: "no pre row"`.

---

### 2. MINORs

* **`core-pce-oct` release time on pre-Thanksgiving Wednesday (`2026-11-25`)** (line 125):
  `("Oct Core PCE", date(2026, 11, 25), time(8, 30))`. Nov 25, 2026 is the Wednesday before Thanksgiving; when BEA bundles Q3 GDP (2nd estimate, 08:30 ET) and Personal Income & Outlays onto pre-Thanksgiving Wednesday, BEA typically moves Core PCE to **10:00 ET** (e.g. Nov 27, 2024). Verify BEA's 2026 schedule so `pre`/`t2m` are not captured 90m before the actual release.
* **In-progress `08:30` 5m bar locked permanently if `--refresh` runs mid-bar** (lines 298–311, 556–560):
  With a ~10m CME delay, running `--refresh <rel> t2m` at `08:41 ET` sees Yahoo's partial `08:30` bar (as of `08:31 ET`), marks it `zq_intraday_5m` (`bar_ts == 08:30`), and future `--refresh` calls exit early (`"benchmark already fresh"`) without ever capturing the full `[08:30, 08:35)` bar close.
* **Race in `_rewrite_rows` / `_append_row` without `fcntl.flock`** (lines 385–399, 576–600):
  Per-PID temp filenames prevent temp-file collision, not lost updates: two concurrent `--refresh` processes (`pre` and `t2m`) both call `_load_rows(OUT)` and the second `os.replace` clobbers the first; a concurrent `do_read` appending to the unlinked inode loses an irreplaceable live Kalshi book read. Guard both `_append_row` and the reload-rewrite critical section in `do_refresh` with `fcntl.flock` on a sidecar `.lock` file.
* **Partial leg fetch failure locks the window** (lines 336–345, 477–480):
  If `--legs DEC JAN MAR` gets a transient HTTP error on `JAN` while `DEC` succeeds (`n_ok == 1`), `do_read` writes the row and prevents an immediate retry without `--force`.
* **60-second early grace on `t2m`** (line 462):
  `now_et < wdt - timedelta(seconds=60)` allows `t2m` (`T+120s`) to run at `T+61s` with `forced_early: False`.
* **Unguarded `out["bar_ts"]` in `benchmark_at`** (lines 295–299):
  `_parse_bar_ts(ts)` is outside the `try/except`; a `None` timestamp raises `TypeError`, and an empty `out["bar_ts"] == {}` silently passes both `stale` and `lagging` as `zq_intraday_5m`.

---

### 2b. PONYTAIL Pass

* **Per-window `--refresh RELEASE WINDOW` + `_rescore_row` (BLOCKER-inducing complexity)** (lines 482–492, 515–602):
  As the docstring itself notes (lines 32–42), CME's 10m delay means a live read at the window time *never* sees fresh Yahoo bars. Allowing `--refresh` per-window out of order (`t2m` before `pre`) required three `thresholds` modes (`"auto"` / `dict` / `None`), `_rescore_row` mutation, and caused the stale-pending-threshold leak above. **Simpler alternative:** make `--refresh RELEASE` (single arg) refresh `pre` -> `t2m` -> `t120m` in chronological order in one pass (and only mark `hike_thresholds_pp` / `hike_pct` when fresh), deleting `_rescore_row` (lines 515–535) and all cross-window threshold state management.
* **`_assemble` and `_score` single-purpose wrappers** (lines 250–253, 307–321):
  `_assemble` takes 8 positional arguments solely to merge two dicts at lines 308 and 310 that differ only in `kind`; inline `kind = "zq_intraday_pending" if (stale or lagging) else "zq_intraday_5m"` and return one dict literal (~12 lines saved). `_score` takes `thresholds` and returns `(thresholds, {k: _hike_pct(...) ...})` unchanged; replace both call sites with the 1-line dict comprehension and delete `_score`.
* **Dead `dry_run` parameter on `_find_row` & unreachable `or bench_key_arg` fallback** (lines 373–380, 538, 553, 595):
  Every caller of `_find_row` passes `False` for `dry_run` (because `dry_run()` writes to `OUT_DRYRUN` and never calls `_find_row`); delete the parameter. `do_read` always writes a non-empty `benchmark_leg` (`choices={"dec","jan","mar"}`), so `or bench_key_arg` in `do_refresh` is dead; delete `bench_key_arg` from `do_refresh`.
* **Keying rows by `--hypothesis` instead of `(release, window)`** (lines 373–380, 455, 548, 590–592):
  A single `(release, window)` call already captures all Kalshi legs (`DEC`, `JAN`, `MAR`) and all 3 ZQ meetings (`dec`, `jan`, `mar`). Keying `_find_row` by `(release, window)` (and computing `passthrough` per leg's meeting or on demand) removes `--hypothesis` lookup mismatches and avoids having to run multiple live reads at `T+2m` to score multiple hypotheses in the family (H-070..H-098).

---

### 3. Cannot Judge From the Diff Alone

* **`fedwatch_fallback.py` (`intraday_probs`, static `MEETING`/`MEETING2`/`MEETING3`, `_last_bar_at`)**:
  Line 63 states `MEETING/MEETING2/MEETING3` are static dates and do not roll. Need `fedwatch_fallback.py` to verify how `intraday_probs(at_et)` behaves **after Dec 9 14:00 ET** (`fomc-dec` `t2m`/`t120m`, `cpi-nov` Dec 10, `ppi-nov` Dec 11): if `cme_fedwatch` still includes `MEETING = 2026-12-09` while `current_range` updates to the post-Dec-9 target on Dec 10, comparing `ZQZ26`'s full-month average EFFR (blending Dec 1–9 pre-hike days with Dec 10–31 post-hike days) against the new `current_range` as the pre-meeting base will infer a bogus Dec cut and corrupt the entire Jan/Mar probability tree. Also need to verify `out["bar_ts"]` keys/nullability.
* **`hypothesis_reads.py` (`book`) and `live_trade.py` (`client`)**:
  Need `hypothesis_reads.py` to confirm `book(c, t)` returns integer/float cents in `[0, 100]` (docstring line 71 says `max yes_dollars`), returns `(None, None)` on empty books without raising, and whether existing spread-gate or JSONL helpers already exist there.
* **Revamp §4E item 14 / `results/h96_jan_print_response.jsonl` specification**:
  Need the protocol spec to confirm whether scoring cross-meeting legs (e.g. `KXFEDDECISION-27MAR-H25` divided by `jan` benchmark move in `selftest` lines 814–831) and using cumulative modal-tail probabilities instead of marginal meeting-step probabilities are required by an existing frozen hypothesis definition or unintended.

VERDICT: BLOCKER
