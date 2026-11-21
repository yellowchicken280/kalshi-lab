# Code review — revamp-4e-print-time-read-v2 (2026-11-21)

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
index 0000000..9ae43e1
--- /dev/null
+++ b/scanner/print_time_read.py
@@ -0,0 +1,791 @@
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
+  the freshest ZQ 5m bar was 16:59:58 ET, a ~6h lag overnight). So a live
+  T+2m run at 08:32 wall-clock CANNOT yet see the post-print bars: the
+  benchmark for that window is recorded PENDING (kind
+  "zq_intraday_pending", never a stale pre-print bar, never the daily
+  close) and filled in later with --refresh, once Yahoo serves the bars.
+  The Kalshi legs are still captured at the window time — legs and
+  benchmark are allowed to arrive on different clocks, and each row
+  records both (legs_read_ts + bar_ts).
+* A post-print benchmark REJECTS any leg whose bar predates the release
+  (min_bar_et): a pre-print bar is not a post-print benchmark.
+* The daily-close fallback (S-047, results/fedwatch_fallback.jsonl)
+  applies to the PRE window only — a close is the pre-print level. It is
+  never used post-print: today's close does not exist yet at T+2m, and
+  yesterday's close is a pre-print number.
+* Pass-through is computed only when the pre and post rows carry the
+  SAME benchmark kind (both zq_intraday_5m). Mixed kinds give no ratio,
+  never a cross-kind subtraction.
+
+Front meeting: the Dec 9 FOMC decision is the boundary. Before Dec 9
+14:00 ET the front meeting is Dec (Jan/Mar hike % are conditioned on the
+Dec modal). From Dec 9 14:00 ET the front meeting is Jan: the Jan hike %
+is the single bucket above the (new) current range, and Mar is
+conditioned on the Jan modal. MEETING/MEETING2/MEETING3 in
+fedwatch_fallback.py are STATIC dates and do not roll.
+
+Kalshi legs are orderbook-verified ONLY (hypothesis_reads.book: best YES
+bid = max yes_dollars, best YES ask = 100 - max no_dollars). Market-object
+BBOs are stubs on many BTC legs and are never used; a one-sided leg
+records mid None, never a stub mid. If NO leg fetches OK (outage / bad
+ticker) the window is not written at all — a failed read must not lock
+the window.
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
+FALLBACK_LOG = BASE / "results" / "fedwatch_fallback.jsonl"
+
+ET = ZoneInfo("America/New_York")
+PT = ZoneInfo("America/Los_Angeles")
+# The Dec 9 FOMC decision (14:00 ET) is the front-meeting boundary.
+DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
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
+def front_meeting(at_et):
+    """Which meeting is the front one at this moment: Dec before the
+    Dec 9 decision, Jan after it (see module docstring)."""
+    return "dec" if at_et < DECISION_ET else "jan"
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
+def _hike_pct(meeting_key, probs_by_meeting, current_range, thresholds=None):
+    """P(hike at this meeting), in percent — the family's modal-conditioned
+    reading, one definition per meeting so the number stays comparable to
+    the Kalshi H25 leg that pays on exactly a 25bp hike at that meeting:
+
+    * dec (and jan when it is the front meeting): the single bucket one
+      above the current range (H-070/H-090 usage: Dec hike 93.9% on
+      Nov 19). Caveat: on a hot print mass can shift into the +50bp
+      bucket, so the single bucket can FALL while the hike-side move
+      rises — the full distribution is in the row, and 100 - hold is
+      the "at least one hike" check. A 0% bucket reads as 0.0, not None.
+    * jan (front is Dec): P(Jan terminal >= Dec modal + 25bp) (H-096
+      usage: Jan hike 75.2% = 70.4 + 4.8 on Nov 18).
+    * mar: P(Mar terminal >= Jan modal + 25bp) (same construction as the
+      fallback's mar27_hike).
+
+    Each conditions on the previous meeting landing on its modal bucket,
+    so each is an approximation of the true P(hike at the meeting). The
+    jan/mar thresholds come from `thresholds` when given (the pre-print
+    strip's modals, held fixed across a release's windows — see
+    _hike_thresholds); otherwise from the current strip's modals. The
+    full distributions are kept in the row alongside, so the number can
+    be recomputed under a different definition.
+    """
+    probs = (probs_by_meeting or {}).get(meeting_key)
+    if not probs:
+        return None
+    if meeting_key == "dec":
+        if current_range is None:
+            return None
+        _lo, hi = current_range
+        return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)
+    if thresholds is None:
+        thresholds = _hike_thresholds(probs_by_meeting, "dec")
+    thresh = thresholds.get(meeting_key)
+    if thresh is None:
+        # No threshold (front meeting): the single bucket above the
+        # current range.
+        if current_range is None:
+            return None
+        _lo, hi = current_range
+        return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)
+    total = 0.0
+    for label, p in probs.items():
+        lower = _bucket_lower(label)
+        if lower is not None and lower >= thresh - 1e-9:
+            total += p
+    return round(total, 1)
+
+
+def _assemble_benchmark(kind, at_et, probs, cur_range, thresholds, meta=None):
+    """One benchmark dict: meetings + fixed thresholds + hike %s."""
+    bench = {"kind": kind, "at_et": at_et.isoformat(),
+             "current_range": cur_range,
+             "meetings": probs,
+             "hike_thresholds_pp": thresholds,
+             "hike_pct": {k: _hike_pct(k, probs, cur_range, thresholds)
+                          for k in probs}}
+    if meta:
+        bench.update(meta)
+    return bench
+
+
+def _daily_close_row(at_date):
+    """Last fallback-log row with trade_date <= at_date, or None. The
+    daily close is the pre-print benchmark only; for a post-print window
+    there is no same-day close yet, so the caller must not use this."""
+    if not FALLBACK_LOG.exists():
+        return None
+    rows = []
+    for line in FALLBACK_LOG.read_text().splitlines():
+        if not line.strip():
+            continue
+        try:
+            rows.append(json.loads(line))
+        except json.JSONDecodeError:
+            continue
+    dated = [r for r in rows
+             if r.get("trade_date") and r["trade_date"] <= at_date.isoformat()]
+    return dated[-1] if dated else None
+
+
+def benchmark_at(at_et, thresholds=None, min_bar_et=None):
+    """ZQ benchmark for one moment. Returns a benchmark dict, never raises
+    for a missing benchmark (the row records the failure instead).
+
+    * Intraday 5m strip first. For a post-print window (min_bar_et given)
+      every leg's bar must be at or after min_bar_et — a pre-print bar is
+      not a post-print benchmark. If the bars are not there yet (Yahoo
+      delay — see module docstring) the result is kind
+      "zq_intraday_pending" with the bar timestamps (or none) recorded,
+      and NO fallback to the daily close: a pending benchmark is honest,
+      a close proxy post-print is not.
+    * The daily-close fallback applies to the PRE window only
+      (min_bar_et None): the last S-047 close on or before the date.
+      It is labeled "zq_daily_close" (the weakened form).
+    * None only when nothing is available at all.
+    """
+    front = front_meeting(at_et)
+    try:
+        out = fb.intraday_probs(at_et)
+        probs = {k: _meeting_probs(out, v) for k, v in BENCH_MEETING.items()}
+        th = (thresholds if thresholds is not None
+              else _hike_thresholds(probs, front))
+        if min_bar_et is not None:
+            stale = [m for m, ts in out["bar_ts"].items()
+                     if datetime.fromisoformat(ts) < min_bar_et]
+            if stale:
+                return _assemble_benchmark(
+                    "zq_intraday_pending", at_et, probs,
+                    out["current_range"], th,
+                    {"bar_ts": out["bar_ts"],
+                     "note": ("bars for " + ", ".join(stale) +
+                              " predate the release — Yahoo has not served "
+                              "the post-print bars yet; re-run --refresh "
+                              "once they arrive")})
+        return _assemble_benchmark("zq_intraday_5m", at_et, probs,
+                                   out["current_range"], th,
+                                   {"bar_ts": out["bar_ts"]})
+    except Exception as e:  # noqa: BLE001 - pending, or pre-window fallback
+        intraday_err = str(e)
+    if min_bar_et is not None:
+        return {"kind": "zq_intraday_pending", "at_et": at_et.isoformat(),
+                "bar_ts": None,
+                "note": ("intraday ZQ fetch failed (" + intraday_err +
+                         "); re-run --refresh once Yahoo serves the bars")}
+    last = _daily_close_row(at_et.date())
+    if last is None:
+        return None
+    probs = {"dec": last.get("probabilities"),
+             "jan": last.get("jan27"),
+             "mar": last.get("mar27")}
+    cur = last.get("current_target") or ""
+    try:
+        lo, hi = [float(x) for x in cur.replace("%", "").split("-")]
+        cur_range = (lo, hi)
+    except ValueError:
+        cur_range = None
+    th = (thresholds if thresholds is not None
+          else _hike_thresholds(probs, front))
+    return _assemble_benchmark(
+        "zq_daily_close", at_et, probs, cur_range, th,
+        {"trade_date": last.get("trade_date"),
+         "note": ("WEAKENED benchmark: daily close, not the "
+                  "same-window move")})
+
+
+def read_legs(c, tickers):
+    """Orderbook-verified BBO per leg. Returns (legs, n_fetch_ok).
+
+    A one-sided leg (fetch OK, empty side) records mid None; a failed
+    fetch records fetched_ok False. The caller refuses to write a row
+    when n_fetch_ok is 0, so a failed read never locks the window.
+    """
+    from hypothesis_reads import book  # noqa: E402 (lazy: no keys at import)
+    ts = datetime.now(timezone.utc).isoformat()
+    out = []
+    n_ok = 0
+    for t in tickers:
+        try:
+            yb, ya = book(c, t)
+            n_ok += 1
+        except Exception as e:  # noqa: BLE001
+            print(f"  !! {t}: orderbook fetch failed: {e}", file=sys.stderr)
+            yb, ya = None, None
+        out.append({"ticker": t, "ts": ts,
+                    "bid_c": yb, "ask_c": ya,
+                    "mid_c": (round((yb + ya) / 2, 2)
+                              if (yb is not None and ya is not None) else None),
+                    "spread_c": (round(ya - yb, 2)
+                                 if (yb is not None and ya is not None)
+                                 else None),
+                    "two_sided": yb is not None and ya is not None,
+                    "fetched_ok": yb is not None or ya is not None,
+                    "source": "orderbook"})
+    return out, n_ok
+
+
+def _load_rows(path):
+    if not path.exists():
+        return []
+    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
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
+def passthroughs(pre_row, row, bench_key):
+    """Per-leg ΔKalshi mid (c) / Δbenchmark (pp) vs the pre-print row.
+
+    One entry per leg present two-sided in both rows. Requires the pre
+    and post rows to carry the SAME benchmark kind (both zq_intraday_5m)
+    and a hike % for bench_key in both; anything else scores nothing
+    (never a cross-kind subtraction, never inf on a zero benchmark move).
+    """
+    if pre_row is None or row is None:
+        return []
+    pre_kind = (pre_row.get("benchmark") or {}).get("kind")
+    kind = (row.get("benchmark") or {}).get("kind")
+    if pre_kind != kind or kind != "zq_intraday_5m":
+        return []
+    pre_b = (pre_row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
+    b = (row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
+    if pre_b is None or b is None:
+        return []
+    d_bench = round(b - pre_b, 2)
+    if d_bench == 0:
+        return []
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
+    return out
+
+
+def _append_row(path, row):
+    path.parent.mkdir(parents=True, exist_ok=True)
+    with open(path, "a") as f:
+        f.write(json.dumps(row) + "\n")
+
+
+def do_read(release, window, tickers, bench_key, hypothesis, dry_run,
+            force):
+    """Capture one window and append its row. Returns the row."""
+    out_path = OUT_DRYRUN if dry_run else OUT
+    rows = _load_rows(out_path)
+    if _find_row(rows, release, window, hypothesis, dry_run) is not None \
+            and not force:
+        raise SystemExit(
+            f"{release} {window} (hypothesis {hypothesis}) already recorded "
+            f"in {out_path.name} (re-run with --force to append a second "
+            "read)")
+    wdt = window_dt(release, window)
+    now_et = datetime.now(ET)
+    forced_early = False
+    if not dry_run and now_et < wdt - timedelta(seconds=60):
+        if not force:
+            raise SystemExit(
+                f"window {window} for {release} is at "
+                f"{wdt.strftime('%H:%M')} ET "
+                f"({wdt.astimezone(PT).strftime('%H:%M')} PT); it is now "
+                f"{now_et.strftime('%H:%M')} ET — run at/after the window "
+                "time (or --force to read early and label it so)")
+        forced_early = True
+    pre = (_find_row(rows, release, "pre", hypothesis, dry_run)
+           if window in ("t2m", "t120m") else None)
+    th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
+    min_bar = release_dt(release) if window in ("t2m", "t120m") else None
+    bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar)
+    legs_read_ts = datetime.now(timezone.utc).isoformat()
+    if dry_run:
+        legs = [{"ticker": DRY_RUN_LEG["ticker"],
+                 "ts": legs_read_ts,
+                 "bid_c": None, "ask_c": None,
+                 "mid_c": (DRY_RUN_LEG["pre_c"] if window == "pre"
+                           else DRY_RUN_LEG["t6m_c"] if window == "t2m"
+                           else None),
+                 "spread_c": None, "two_sided": False, "fetched_ok": True,
+                 "source": ("held_h96_archive (pre-print level)"
+                            if window == "pre"
+                            else "held_h96_archive (T+6m proxy, NOT a "
+                            "T+2m quote)" if window == "t2m"
+                            else "held_h96_archive (no T+120m quote held)"),
+                 "note": ("No T+2m/T+120m Jan quotes were held for Nov 10; "
+                          "the T+6m read is the closest held leg quote.")}]
+    else:
+        from live_trade import client  # noqa: E402 (lazy: no keys at import)
+        legs, n_ok = read_legs(client(), tickers)
+        if n_ok == 0:
+            raise SystemExit(
+                "no leg fetched OK — not writing a row (the window stays "
+                "open for a retry)")
+    row = {"ts": datetime.now(timezone.utc).isoformat(),
+           "release": release,
+           "release_label": RELEASES[release][0],
+           "release_et": release_dt(release).isoformat(),
+           "window": window,
+           "window_et": wdt.isoformat(),
+           "legs_read_ts": legs_read_ts,
+           "window_lag_min": round(
+               (datetime.now(ET) - wdt).total_seconds() / 60.0, 1)
+           if not dry_run else None,
+           "forced_early": forced_early,
+           "hypothesis": hypothesis,
+           "dry_run": dry_run,
+           "legs": legs,
+           "benchmark": bench,
+           "benchmark_pending": (bench or {}).get("kind")
+           == "zq_intraday_pending",
+           "passthrough": (passthroughs(pre, {"legs": legs,
+                                              "benchmark": bench}, bench_key)
+                           if window in ("t2m", "t120m") else [])}
+    _append_row(out_path, row)
+    return row
+
+
+def do_refresh(release, window, hypothesis, bench_key):
+    """Fill in a pending benchmark for an already-recorded window.
+
+    Re-reads the benchmark for the window time (from Yahoo history, now
+    that the bars have arrived) and rewrites the row in place, with the
+    pass-through recomputed. Exits 1 without touching the file when the
+    benchmark is still pending or the row does not exist.
+    """
+    rows = _load_rows(OUT)
+    row = _find_row(rows, release, window, hypothesis, False)
+    if row is None:
+        raise SystemExit(f"no {release} {window} row for hypothesis "
+                         f"{hypothesis} in {OUT.name} — read the window "
+                         "first")
+    if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
+        print(f"{release} {window}: benchmark already fresh "
+              "(zq_intraday_5m) — nothing to do")
+        return 0
+    wdt = window_dt(release, window)
+    pre = _find_row(rows, release, "pre", hypothesis, False)
+    th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
+    min_bar = release_dt(release) if window in ("t2m", "t120m") else None
+    bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar)
+    if bench is None or bench.get("kind") == "zq_intraday_pending":
+        print(f"{release} {window}: benchmark still pending "
+              f"({(bench or {}).get('note', 'unavailable')}) — re-run "
+              "--refresh later")
+        return 1
+    row["benchmark"] = bench
+    row["benchmark_pending"] = False
+    if window in ("t2m", "t120m") and pre is not None:
+        row["passthrough"] = passthroughs(pre, row, bench_key)
+    tmp = OUT.with_suffix(".jsonl.tmp")
+    with open(tmp, "w") as f:
+        for r in rows:
+            f.write(json.dumps(r) + "\n")
+    os.replace(tmp, OUT)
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
+    for window in ("pre", "t2m", "t120m"):
+        row = do_read("cpi-oct", window, [], "jan", "H-096", dry_run=True,
+                      force=True)
+        b = row["benchmark"] or {}
+        hk = (b.get("hike_pct") or {}).get("jan")
+        leg = row["legs"][0]
+        print(f"  {window}: benchmark {b.get('kind')} Jan hike {hk}% | "
+              f"leg mid {leg['mid_c']}c ({leg['source']}) | "
+              f"passthrough {row['passthrough']}")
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
+    # Front meeting flips at the Dec 9 14:00 ET decision.
+    check("front is dec before Dec 9 14:00 ET",
+          front_meeting(datetime(2026, 12, 9, 13, 59, tzinfo=ET)) == "dec")
+    check("front is jan from Dec 9 14:00 ET",
+          front_meeting(datetime(2026, 12, 9, 14, 0, tzinfo=ET)) == "jan")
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
+          _hike_pct("dec", nov19, (3.75, 4.00)) == 93.9)
+    check("jan hike is Dec-modal+25bp (66.6+4.2 = 70.8)",
+          _hike_pct("jan", nov19, (3.75, 4.00)) == 70.8)
+    check("mar hike is Jan-modal+25bp (45.6+2.8 = 48.4, matches fallback)",
+          _hike_pct("mar", nov19, (3.75, 4.00)) == 48.4)
+    check("hike thresholds pinned (jan 4.25, mar 4.50)",
+          _hike_thresholds(nov19, "dec") == {"jan": 4.25, "mar": 4.50})
+    # A 0% dec bucket reads as 0.0, not None — both when the bucket is
+    # present at 0.0 and when calc omits it entirely.
+    check("dec hike is 0.0 when the +25bp bucket is present at 0.0",
+          _hike_pct("dec", {"dec": {"4.00%-4.25%": 0.0}}, (3.75, 4.00))
+          == 0.0)
+    check("dec hike is 0.0 when calc omits the +25bp bucket",
+          _hike_pct("dec", {"dec": {"3.75%-4.00%": 100.0}}, (3.75, 4.00))
+          == 0.0)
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
+          _hike_pct("mar", nov10_pre, (3.75, 4.00), th_pre) == 69.0
+          and _hike_pct("mar", nov10_t2m, (3.75, 4.00), th_pre) == 79.5)
+    check("recomputed threshold would wrongly fall to 32.6",
+          _hike_pct("mar", nov10_t2m, (3.75, 4.00)) == 32.6)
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
+                    _hike_thresholds(post_dec, "jan")) == 65.0)
+    check("post-Dec-9 mar hike is Jan-modal+25bp (50.0+10.0)",
+          _hike_pct("mar", post_dec, (4.00, 4.25),
+                    _hike_thresholds(post_dec, "jan")) == 60.0)
+    # Pass-through (per leg): Nov 10 archive numbers (pre 20.0c,
+    # T+6m 35.5c; Jan hike 19.3% -> 65.1%) give 15.5 / 45.8 = 0.338.
+    # Both rows must carry the same benchmark kind.
+    pre = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 36.0}],
+           "benchmark": {"kind": "zq_intraday_5m",
+                         "hike_pct": {"jan": 19.3}}}
+    row = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5},
+                    {"ticker": "KXFEDDECISION-27MAR-H25", "mid_c": 38.0}],
+           "benchmark": {"kind": "zq_intraday_5m",
+                         "hike_pct": {"jan": 65.1}}}
+    pts = passthroughs(pre, row, "jan")
+    check("archive pass-through is per leg (Jan 0.338, Mar 0.044)",
+          len(pts) == 2
+          and pts[0] == {"leg": "KXFEDDECISION-27JAN-H25",
+                         "benchmark_meeting": "jan", "d_kalshi_c": 15.5,
+                         "d_benchmark_pp": 45.8, "ratio": 0.338}
+          and pts[1]["leg"] == "KXFEDDECISION-27MAR-H25"
+          and pts[1]["ratio"] == 0.044)
+    check("mixed benchmark kinds score nothing",
+          passthroughs(pre, {**row, "benchmark": {"kind": "zq_daily_close",
+                                                  "hike_pct": {"jan": 65.1}}},
+                       "jan") == [])
+    check("zero benchmark move scores nothing, not inf",
+          passthroughs(pre, {"legs": [{"ticker":
+                                       "KXFEDDECISION-27JAN-H25",
+                                       "mid_c": 21.0}],
+                              "benchmark": {"kind": "zq_intraday_5m",
+                                            "hike_pct": {"jan": 19.3}}},
+                         "jan") == [])
+    check("one-sided leg (mid None) scores nothing",
+          passthroughs({"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
+                                  "mid_c": None}],
+                        "benchmark": {"kind": "zq_intraday_5m",
+                                      "hike_pct": {"jan": 19.3}}},
+                       row, "jan") == [])
+    check("missing pre row scores nothing",
+          passthroughs(None, row, "jan") == [])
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
+                  a.hypothesis, dry_run=False, force=a.force)
+    print(json.dumps(row, indent=1))
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))

```


## Review

### 1. BLOCKERs

1. **No Yahoo exchange-delay guard on `t120m` (or `pre`) — live runs permanently lock in 10–30m stale ZQ bars as `"zq_intraday_5m"`**
   ```python
   min_bar = release_dt(release) if window in ("t2m", "t120m") else None
   bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar)
   ```
   ```python
   if min_bar_et is not None:
       stale = [m for m, ts in out["bar_ts"].items()
                if datetime.fromisoformat(ts) < min_bar_et]
   ```
   ```python
   if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
       print(f"{release} {window}: benchmark already fresh "
             "(zq_intraday_5m) — nothing to do")
       return 0
   ```
   Because Yahoo serves CME futures on a ~10m delay and `fb._last_bar_at` accepts bars up to 30m before `wdt`, running `--window t120m` at `T+120m` (e.g. `10:30 ET` for an `08:30` release) cannot see `[10:20, 10:30]` bars yet, picks up `10:00–10:15 ET` (`T+90m..T+105m`) bars, passes `ts >= 08:30 ET` (`release_dt`), and stamps the row `"zq_intraday_5m"` (`benchmark_pending: False`). That pairs live `T+120m` Kalshi quotes against `T+90m..T+105m` ZQ bars, and `do_refresh` refuses to update `"zq_intraday_5m"` later when the `10:25`/`10:30` bars arrive. The same happens on `pre` (`08:29 ET` locks in `~08:15 ET` bars). Any run where `now_et` is still inside Yahoo's delay window for `wdt` must record `"zq_intraday_pending"`.

2. **`pre` fallback to `"zq_daily_close"` / `None` breaks modal-flip protection and permanently deadlocks `passthrough` in `do_refresh`**
   ```python
   if min_bar_et is not None:
       return {"kind": "zq_intraday_pending", "at_et": at_et.isoformat(), ...}
   last = _daily_close_row(at_et.date())
   ```
   ```python
   if (row.get("benchmark") or {}).get("kind") == "zq_intraday_5m":
       ...
       return 0
   wdt = window_dt(release, window)
   pre = _find_row(rows, release, "pre", hypothesis, False)
   th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
   ```
   When `fb.intraday_probs` fails at `08:29 ET` (e.g. the multi-hour overnight Globex backfill lag documented at lines 36–38, or a >30m early-morning gap on one contract), `pre` does not record `"zq_intraday_pending"` — it records `"zq_daily_close"` (or `None` if `FALLBACK_LOG` is missing):
   - If `pre.benchmark` is `None`, `t2m`/`t120m` receive `th = None` and compute thresholds from the **post-print** modal, defeating the modal-flip guard.
   - If `pre.benchmark` is `"zq_daily_close"`, refreshing `t2m` sets `t2m` to `"zq_intraday_5m"` with `passthrough = []` (`pre_kind != kind`). If the operator then refreshes `pre`: (a) `do_refresh` sets `pre = row` (missing `if window in ("t2m", "t120m") else None`), so `pre` retains yesterday's `zq_daily_close` `hike_thresholds_pp` instead of recomputing from the 5m pre-print strip; and (b) `do_refresh` does not recompute `t2m`/`t120m`, while re-running `--refresh <release> t2m` exits early at `kind == "zq_intraday_5m"`, leaving `passthrough: []` stuck permanently.

3. **`_hike_pct` conflates missing prior-meeting modal (`thresh is None`) with "front meeting", returning the wrong bucket (e.g. hold instead of hike)**
   ```python
   thresh = thresholds.get(meeting_key)
   if thresh is None:
       # No threshold (front meeting): the single bucket above the
       # current range.
       if current_range is None:
           return None
       _lo, hi = current_range
       return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)
   ```
   In `_hike_thresholds`, `out["jan"]` is `None` both when `front == "jan"` AND when `front == "dec"` with missing/empty `probs["dec"]`; `out["mar"]` is `None` whenever `probs["jan"]` is missing/empty (e.g. older `fedwatch_fallback.jsonl` rows). Whenever a prior meeting's probabilities are missing, `_hike_pct` treats `jan` or `mar` as the front meeting and returns `probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%", 0.0)` — for pre-Dec-9 `jan` (`current_range = (3.75, 4.00)`), that returns `4.00%-4.25%` (**Jan hold after Dec hike**, i.e. `1 - hike`) instead of `None`. Likewise, on `cpi-nov`/`ppi-nov` (post-Dec-9, `front == "jan"`), `_daily_close_row` has no staleness bound (`r["trade_date"] <= at_date.isoformat()`), so falling back to a pre-Dec-9 row (`current_target: "3.75%-4.00%"`) silently scores the `4.00%-4.25%` hold bucket as Jan hike %.

4. **`do_refresh` loses `--benchmark-leg` and silently defaults to `"jan"`**
   ```python
   ap.add_argument("--benchmark-leg", choices=sorted(BENCH_MEETING),
                   default="jan",
                   help="ZQ meeting the pass-through is scored against")
   ...
   if a.refresh:
       ...
       return do_refresh(release, window, a.hypothesis, a.benchmark_leg)
   ```
   `do_read` does not persist `bench_key` on `row` (when `benchmark_pending` is `True`, `row["passthrough"]` is `[]`). Running `--refresh <release> <window> --hypothesis H-090` (matching the documented usage at line 76, without `--benchmark-leg`) for any `dec` or `mar` hypothesis silently computes `passthrough` against `"jan"` ZQ moves. Store `"benchmark_leg": bench_key` on the row in `do_read` and use it in `do_refresh`.

5. **`fomc-dec` crosses `DECISION_ET` mid-release, breaking `jan` hike definition on a hold surprise or missing `pre` threshold**
   ```python
   DECISION_ET = datetime(2026, 12, 9, 14, 0, tzinfo=ET)
   ...
   "fomc-dec": ("Dec FOMC decision", date(2026, 12, 9), time(14, 0)),
   ```
   For `fomc-dec`, `pre` (`13:59 ET`) has `front == "dec"` (`th["jan"] = 4.25` when Dec hike to `4.00%-4.25%` is modal), while `t2m` (`14:02 ET`) and `t120m` (`16:00 ET`) have `front == "jan"`. If the FOMC surprises with a Dec **hold** at `3.75%-4.00%`, `t2m`/`t120m` inherit `th["jan"] = 4.25` (now a +50bp Jan move, crashing toward 0%) while Kalshi `KXFEDDECISION-27JAN-H25` (+25bp in Jan, now `4.00%-4.25%`) can rally — inverting the sign of `ratio`. And if `th` is not inherited, `pre` uses the tail sum `>= 4.25` while `t2m` (`front == "jan"`) uses the single bucket `4.25%-4.50%`, subtracting two different definitions in `passthroughs`.

6. **Lost-update race in `do_refresh` across Yahoo HTTP I/O**
   ```python
   rows = _load_rows(OUT)
   ...
   bench = benchmark_at(wdt, thresholds=th, min_bar_et=min_bar)
   ...
   tmp = OUT.with_suffix(".jsonl.tmp")
   with open(tmp, "w") as f:
       for r in rows:
           f.write(json.dumps(r) + "\n")
   os.replace(tmp, OUT)
   ```
   `OUT` is loaded *before* the multi-ticker Yahoo HTTP calls in `benchmark_at`, then rewritten via a single shared `.jsonl.tmp` path with no file lock. Any scheduled `do_read` (e.g. another `--hypothesis` firing on the same release) or parallel `do_refresh` completing during the Yahoo fetch has its appended row silently clobbered — permanently losing live Kalshi orderbook quotes that cannot be re-queried retroactively.

---

### 2. MINORs

- **`benchmark_at` runs before `read_legs` in `do_read` (lines 459–476, 488–490)**: At `T+2m` live, `read_legs` is time-critical while `benchmark_at` queries historical bars by `wdt` (and is guaranteed stale at `T+2m`). Calling Yahoo HTTP *before* `read_legs` lets Yahoo latency/429s delay the `T+2m` Kalshi book snapshot, stamps `legs_read_ts` before `client()`/`read_legs`, and stamps `window_lag_min` after both fetches. Read Kalshi legs first, then fetch ZQ.
- **`read_legs` conflates an empty two-sided orderbook with a failed fetch (lines 354–370)**: When `book(c, t)` succeeds on a leg where MMs pulled all quotes at `T+2m` (`yb is None and ya is None`), `n_ok` increments (locking the window in `OUT`) while `"fetched_ok": yb is not None or ya is not None` records `False`, contradicting the docstring. Track `ok = True/False` from the `try/except` block.
- **`_load_rows` (line 375) has no `json.JSONDecodeError` guard** (unlike `_daily_close_row` at line 266); one partial line in `OUT` breaks all subsequent reads and refreshes.
- **`_daily_close_row` (lines 270–272)** takes `dated[-1]` assuming strict file ordering instead of `max(..., key=lambda r: r["trade_date"])`, and enforces no max-age limit on stale fallback rows.
- **Misleading comments**: Line 62 mixes dollars and cents (`best YES ask = 100 - max no_dollars`); `passthroughs` docstring (line 392) says `"two-sided in both rows"`, whereas the code checks `mid_c is not None` (which passes `--dry-run` rows that have `two_sided: False`).

---

### 2b. PONYTAIL Pass

- **Collapse duplicate front-meeting logic + dead `thresholds is None` fallback in `_hike_pct` (lines 222–237) [hides BLOCKER 3]**: Lines 222–227 and 231–237 are identical 5-line single-bucket lookups, and `if thresholds is None: thresholds = _hike_thresholds(probs_by_meeting, "dec")` (lines 229–230) is only hit by one `selftest` call (`benchmark_at` always passes `th`). Passing `front` to `_hike_pct` collapses lines 222–237 into a single `if meeting_key == front:` block and makes `thresh is None` unambiguously return `None`.
- **Drop `--dry-run` plumbing through `do_read`, `_find_row`, and `OUT_DRYRUN` (lines 101, 127–129, 378–385, 433, 444, 455, 461–474, 490, 493, 546–562)**: `_find_row`'s `r.get("dry_run", False) == dry_run` check (line 383) is dead code because `dry_run` already writes to a separate file (`OUT_DRYRUN`). Having `dry_run()` call `benchmark_at` and `passthroughs` directly in memory without writing `OUT_DRYRUN` removes the `dry_run` parameter from `do_read`/`_find_row` and cuts ~40 lines.
- **Deduplicate JSONL reading in `_daily_close_row` vs `_load_rows` (lines 260–269 vs 373–376)**: Move the `json.JSONDecodeError` guard into `_load_rows(path)` and replace lines 260–269 with `rows = _load_rows(FALLBACK_LOG)`.

---

### 3. Cannot Judge From Diff Alone

- **`fedwatch_fallback.py` (`fb.intraday_probs`, `fb._last_bar_at`)**:
  - How `fb.intraday_probs(at_et)` sets `out["current_range"]` after `DECISION_ET` (`2026-12-09 14:00 ET`). Because the docstring notes `MEETING/MEETING2/MEETING3` in `fedwatch_fallback.py` are static and do not roll, if `out["current_range"]` also stays at `(3.75, 4.00)` on Dec 10–11 (`cpi-nov`, `ppi-nov`), `_hike_pct("jan", ...)` will return the Jan **hold** bucket (`4.00%-4.25%`) instead of Jan hike (`4.25%-4.50%`); conversely, changing `current_range` without rolling `MEETING` off Dec 9 will corrupt the ZQ implied tree over Dec 1–9 settled days.
  - Whether `out["bar_ts"]` strings are always timezone-aware ISO timestamps; a naive ISO string makes `datetime.fromisoformat(ts) < min_bar_et` (line 300) raise `TypeError`, caught by `except Exception` and stuck as `"zq_intraday_pending"` forever.
- **`hypothesis_reads.book(c, t)`**:
  - Units returned: `read_legs` assumes cents (`0..100`), whereas line 62 mentions `yes_dollars` / `no_dollars`. If `book()` returns dollars (`0.00..1.00`), `mid_c`, `d_kalshi_c`, and `ratio` are off by 100x.
  - Error contract: `read_legs` assumes `book()` raises on HTTP/auth/ticker errors and returns `(None, None)` only on an empty orderbook. If `book()` swallows exceptions and returns `(None, None)`, `n_ok` increments on outages and locks the window with empty quotes.

VERDICT: BLOCKER
