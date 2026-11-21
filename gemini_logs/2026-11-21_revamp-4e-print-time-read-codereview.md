# Code review — revamp-4e-print-time-read (2026-11-21)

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
index 0000000..78bf25d
--- /dev/null
+++ b/scanner/print_time_read.py
@@ -0,0 +1,582 @@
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
+The benchmark question, answered honestly
+------------------------------------------
+Intraday ZQ IS available: Yahoo serves 5m bars for the ZQ strip
+(ZQZ26.CBT etc. — the 2-digit-year form; the 1-digit form 404s since
+~2026-11-19, see fedwatch_fallback.py). intraday_probs() runs the same
+cme_fedwatch calc on the last 5m-bar close per contract, so the T+2m
+benchmark is a genuine same-window read, not a close proxy. Its limits,
+labeled on every row:
+
+* 5m granularity: the "T+2m" benchmark is the last 5m bar at or before
+  T+2m (the 08:30 bar for an 08:30 print), not a 08:32 tick.
+* Last-trade prices, not settlements: an intraday bar is the market's
+  current expectation of the month's average rate, measured mid-session.
+  Same object as the settlement-implied average, but not a settlement.
+* Staleness cap: any leg whose last bar is >30 min old fails the whole
+  benchmark loudly — never a partial strip.
+* If the intraday fetch fails, the script falls back to the S-047 daily
+  close (last row of results/fedwatch_fallback.jsonl) with
+  benchmark_kind="zq_daily_close" — the weakened, close-to-close form —
+  and says so in the row. If that is unavailable too, the benchmark is
+  null and the Kalshi legs are still recorded.
+
+Kalshi legs are orderbook-verified ONLY (hypothesis_reads.book: best YES
+bid = max yes_dollars, best YES ask = 100 - max no_dollars). Market-object
+BBOs are stubs on many BTC legs and are never used; a one-sided leg
+records mid None, never a stub mid.
+
+Usage (run at/after the window time; the script refuses to read a window
+that has not arrived yet unless --force):
+  python print_time_read.py --release payrolls-nov --window pre \
+      --legs KXFEDDECISION-26DEC-H25 KXFEDDECISION-27JAN-H25 \
+             KXFEDDECISION-27MAR-H25 --benchmark-leg jan --hypothesis H-096
+  python print_time_read.py --release cpi-nov --window t2m --legs ...   # T+2m
+  python print_time_read.py --release cpi-nov --window t120m --legs ... # T+120m
+  python print_time_read.py --schedule payrolls-nov   # print read times
+  python print_time_read.py --dry-run                 # replay Nov 10 CPI
+  python print_time_read.py --selftest                # no-network checks
+
+Release times are ET (BLS 08:30 ET; FOMC decision/minutes 14:00 ET).
+Read-only: no orders placed. The Kalshi client is prod (live_trade.client)
+because the demo book is empty on thin legs — same rule as every other
+hypothesis read.
+"""
+import argparse
+import json
+import sys
+from datetime import date, datetime, time, timedelta, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import fedwatch_fallback as fb  # noqa: E402
+from hypothesis_reads import book  # noqa: E402  (orderbook-verified BBO)
+from live_trade import client  # noqa: E402  (prod read-only client)
+
+BASE = Path(__file__).resolve().parent
+OUT = BASE / "results" / "print_time_reads.jsonl"
+FALLBACK_LOG = BASE / "results" / "fedwatch_fallback.jsonl"
+H96_LOG = BASE / "results" / "h96_jan_print_response.jsonl"
+
+ET = ZoneInfo("America/New_York")
+PT = ZoneInfo("America/Los_Angeles")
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
+    modal = max(probs, key=lambda k: probs[k])
+    try:
+        return float(modal.split("%")[0])
+    except (ValueError, AttributeError, IndexError):
+        return None
+
+
+def _hike_thresholds(probs_by_meeting):
+    """Fixed hike thresholds (pp) for the jan/mar meetings: the previous
+    meeting's modal bucket + 25bp. Computed once per release (from the
+    pre-print strip) and HELD FIXED across the release's windows — the
+    modal can flip mid-window (Nov 10: Jan modal 4.00-4.25 at 08:29,
+    4.25-4.50 at 08:32), and a threshold that follows the flip makes the
+    hike % fall while the underlying distribution rises. Returns
+    {"jan": ..., "mar": ...} with None for any uncomputable leg."""
+    out = {}
+    dec_modal = _modal_lower((probs_by_meeting or {}).get("dec"))
+    jan_modal = _modal_lower((probs_by_meeting or {}).get("jan"))
+    out["jan"] = round(dec_modal + 0.25, 2) if dec_modal is not None else None
+    out["mar"] = round(jan_modal + 0.25, 2) if jan_modal is not None else None
+    return out
+
+
+def _hike_pct(meeting_key, probs_by_meeting, current_range, thresholds=None):
+    """P(hike at this meeting), in percent — the family's modal-conditioned
+    reading, one definition per meeting so the number stays comparable to
+    the Kalshi H25 leg that pays on exactly a 25bp hike at that meeting:
+
+    * dec: the single bucket one above the current range (H-070/H-090
+      usage: Dec hike 93.9% on Nov 19). Caveat: on a hot print mass can
+      shift into the +50bp bucket, so the single bucket can FALL while
+      the hike-side move rises — the full distribution is in the row,
+      and 100 - hold is the "at least one hike" check.
+    * jan: P(Jan terminal >= Dec modal + 25bp) (H-096 usage: Jan hike
+      75.2% = 70.4 + 4.8 on Nov 18).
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
+        return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%")
+    if thresholds is None:
+        thresholds = _hike_thresholds(probs_by_meeting)
+    thresh = thresholds.get(meeting_key)
+    if thresh is None:
+        return None
+    total = 0.0
+    for label, p in probs.items():
+        try:
+            lower = float(label.split("%")[0])
+        except (ValueError, AttributeError, IndexError):
+            continue
+        if lower >= thresh - 1e-9:
+            total += p
+    return round(total, 1)
+
+
+def benchmark_at(at_et, prefer="intraday", thresholds=None):
+    """ZQ benchmark at one moment.
+
+    Returns (benchmark_dict, kind). Tries the intraday 5m strip first;
+    on any failure falls back to the S-047 daily close (weakened form);
+    returns (None, "unavailable") only when both are missing. The kind
+    is recorded on every row so a reader can tell a same-window read
+    from a close proxy. `thresholds` (from the release's pre-print strip)
+    holds the jan/mar hike thresholds fixed across the release's windows;
+    without it they are computed from this strip's own modals.
+    """
+    if prefer == "intraday":
+        try:
+            out = fb.intraday_probs(at_et)
+            probs = {k: _meeting_probs(out, v)
+                     for k, v in BENCH_MEETING.items()}
+            th = (thresholds if thresholds is not None
+                  else _hike_thresholds(probs))
+            return {"kind": "zq_intraday_5m", "at_et": at_et.isoformat(),
+                    "bar_ts": out["bar_ts"],
+                    "current_range": out["current_range"],
+                    "meetings": probs,
+                    "hike_thresholds_pp": th,
+                    "hike_pct": {k: _hike_pct(k, probs, out["current_range"],
+                                              th)
+                                 for k in probs}}, "zq_intraday_5m"
+        except Exception as e:  # noqa: BLE001 - fall back, but say so
+            print(f"  !! intraday ZQ failed ({e}); falling back to daily "
+                  "close", file=sys.stderr)
+    try:
+        lines = FALLBACK_LOG.read_text().splitlines()
+        last = json.loads(lines[-1])
+        probs = {"dec": last.get("probabilities"),
+                 "jan": last.get("jan27"),
+                 "mar": last.get("mar27")}
+        lo, hi = None, None
+        cur = last.get("current_target", "")
+        try:
+            lo, hi = [float(x) for x in cur.replace("%", "").split("-")]
+        except ValueError:
+            pass
+        th = (thresholds if thresholds is not None
+              else _hike_thresholds(probs))
+        return {"kind": "zq_daily_close", "at_et": at_et.isoformat(),
+                "trade_date": last.get("trade_date"),
+                "current_range": (lo, hi) if lo is not None else None,
+                "meetings": probs,
+                "hike_thresholds_pp": th,
+                "hike_pct": {k: _hike_pct(k, probs,
+                                          (lo, hi) if lo is not None
+                                          else None, th)
+                             for k in probs},
+                "note": ("WEAKENED benchmark: daily close, not the "
+                         "same-window move")}, "zq_daily_close"
+    except Exception as e:  # noqa: BLE001
+        print(f"  !! daily-close fallback also failed ({e})",
+              file=sys.stderr)
+        return None, "unavailable"
+
+
+def read_legs(c, tickers):
+    """Orderbook-verified BBO per leg. One-sided legs get mid None."""
+    ts = datetime.now(timezone.utc).isoformat()
+    out = []
+    for t in tickers:
+        try:
+            yb, ya = book(c, t)
+        except Exception as e:  # noqa: BLE001
+            print(f"  !! {t}: orderbook fetch failed: {e}", file=sys.stderr)
+            yb, ya = None, None
+        out.append({"ticker": t, "ts": ts,
+                    "bid_c": yb, "ask_c": ya,
+                    "mid_c": (round((yb + ya) / 2, 2)
+                              if (yb is not None and ya is not None) else None),
+                    "spread_c": (ya - yb
+                                 if (yb is not None and ya is not None)
+                                 else None),
+                    "two_sided": yb is not None and ya is not None,
+                    "source": "orderbook"})
+    return out
+
+
+def _load_rows():
+    if not OUT.exists():
+        return []
+    return [json.loads(l) for l in OUT.read_text().splitlines() if l.strip()]
+
+
+def _already_read(release, window, dry_run):
+    return any(r.get("release") == release and r.get("window") == window
+               and r.get("dry_run", False) == dry_run for r in _load_rows())
+
+
+def _pre_row(release, dry_run):
+    for r in reversed(_load_rows()):
+        if (r.get("release") == release and r.get("window") == "pre"
+                and r.get("dry_run", False) == dry_run):
+            return r
+    return None
+
+
+def passthrough(pre_row, row, leg_ticker, bench_key):
+    """ΔKalshi mid (c) / Δbenchmark (pp) vs the pre-print row, or None.
+
+    Needs a two-sided mid in both rows and a benchmark hike % in both.
+    A zero benchmark move returns None (unscoreable), never inf.
+    """
+    if pre_row is None:
+        return None
+    pre_leg = next((l for l in pre_row.get("legs", [])
+                    if l["ticker"] == leg_ticker), None)
+    leg = next((l for l in row.get("legs", []) if l["ticker"] == leg_ticker),
+               None)
+    if not pre_leg or not leg:
+        return None
+    if pre_leg.get("mid_c") is None or leg.get("mid_c") is None:
+        return None
+    pre_b = (pre_row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
+    b = (row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
+    if pre_b is None or b is None:
+        return None
+    d_bench = round(b - pre_b, 2)
+    if d_bench == 0:
+        return None
+    d_kalshi = round(leg["mid_c"] - pre_leg["mid_c"], 2)
+    return {"leg": leg_ticker, "benchmark_meeting": bench_key,
+            "d_kalshi_c": d_kalshi, "d_benchmark_pp": d_bench,
+            "ratio": round(d_kalshi / d_bench, 3)}
+
+
+def do_read(release, window, tickers, bench_key, hypothesis, dry_run,
+            force):
+    """Capture one window and append its row. Returns the row."""
+    if _already_read(release, window, dry_run) and not force:
+        raise SystemExit(
+            f"{release} {window} already recorded in {OUT.name} "
+            "(re-run with --force to append a second read)")
+    wdt = window_dt(release, window)
+    now_et = datetime.now(ET)
+    if not dry_run and now_et < wdt - timedelta(seconds=60):
+        raise SystemExit(
+            f"window {window} for {release} is at "
+            f"{wdt.strftime('%H:%M')} ET ({wdt.astimezone(PT).strftime('%H:%M')} PT); "
+            f"it is now {now_et.strftime('%H:%M')} ET — run at/after the "
+            "window time (or --force to read early and label it so)")
+    bench, _kind = None, None
+    if window in ("t2m", "t120m"):
+        # Hold the pre-print hike thresholds fixed across the release's
+        # windows (see _hike_thresholds): a modal flip mid-window must
+        # not move the yardstick between the pre and post reads.
+        pre = _pre_row(release, dry_run)
+        th = (pre or {}).get("benchmark", {}).get("hike_thresholds_pp")
+        bench, _kind = benchmark_at(wdt, thresholds=th)
+    else:
+        bench, _kind = benchmark_at(wdt)
+    if dry_run:
+        legs = [{"ticker": DRY_RUN_LEG["ticker"],
+                 "ts": datetime.now(timezone.utc).isoformat(),
+                 "bid_c": None, "ask_c": None,
+                 "mid_c": (DRY_RUN_LEG["pre_c"] if window == "pre"
+                           else DRY_RUN_LEG["t6m_c"] if window == "t2m"
+                           else None),
+                 "spread_c": None, "two_sided": False,
+                 "source": ("held_h96_archive (pre-print level)"
+                            if window == "pre"
+                            else "held_h96_archive (T+6m proxy, NOT a "
+                            "T+2m quote)" if window == "t2m"
+                            else "held_h96_archive (no T+120m quote held)"),
+                 "note": ("No T+2m/T+120m Jan quotes were held for Nov 10; "
+                          "the T+6m read is the closest held leg quote.")}]
+    else:
+        legs = read_legs(client(), tickers)
+    row = {"ts": datetime.now(timezone.utc).isoformat(),
+           "release": release,
+           "release_label": RELEASES[release][0],
+           "release_et": release_dt(release).isoformat(),
+           "window": window,
+           "window_et": wdt.isoformat(),
+           "hypothesis": hypothesis,
+           "dry_run": dry_run,
+           "legs": legs,
+           "benchmark": bench,
+           "passthrough": None}
+    if window in ("t2m", "t120m"):
+        pre = _pre_row(release, dry_run)
+        leg_ticker = (DRY_RUN_LEG["ticker"] if dry_run
+                      else (tickers[0] if tickers else None))
+        if leg_ticker:
+            row["passthrough"] = passthrough(pre, row, leg_ticker, bench_key)
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    with open(OUT, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    return row
+
+
+def dry_run():
+    """Replay the Nov 10 CPI print: pre / T+2m / T+120m benchmarks from
+    Yahoo intraday history + the held H-096 leg values. Proves the
+    benchmark path end to end on a real print; the Kalshi side is a
+    labeled archive proxy, not a fresh read."""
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
+    print(f"rows appended to {OUT}")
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
+          "run); the script refuses to read a window early.")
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
+          _hike_thresholds(nov19) == {"jan": 4.25, "mar": 4.50})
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
+    th_pre = _hike_thresholds(nov10_pre)
+    check("pre thresholds are jan 4.25 / mar 4.25",
+          th_pre == {"jan": 4.25, "mar": 4.25})
+    check("fixed-threshold Mar hike rises pre -> T+2m (69.0 -> 79.5)",
+          _hike_pct("mar", nov10_pre, (3.75, 4.00), th_pre) == 69.0
+          and _hike_pct("mar", nov10_t2m, (3.75, 4.00), th_pre) == 79.5)
+    check("recomputed threshold would wrongly fall to 32.6",
+          _hike_pct("mar", nov10_t2m, (3.75, 4.00)) == 32.6)
+    # Pass-through: Nov 10 archive numbers (pre 20.0c, T+6m 35.5c;
+    # Jan hike 19.3% -> 65.1%) give 15.5 / 45.8 = 0.338.
+    pre = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 20.0}],
+           "benchmark": {"hike_pct": {"jan": 19.3}}}
+    row = {"legs": [{"ticker": "KXFEDDECISION-27JAN-H25", "mid_c": 35.5}],
+           "benchmark": {"hike_pct": {"jan": 65.1}}}
+    pt = passthrough(pre, row, "KXFEDDECISION-27JAN-H25", "jan")
+    check("archive pass-through is 15.5/45.8 = 0.338",
+          pt is not None and pt["d_kalshi_c"] == 15.5
+          and pt["d_benchmark_pp"] == 45.8 and pt["ratio"] == 0.338)
+    check("zero benchmark move is None, not inf",
+          passthrough(pre, {"legs": [{"ticker":
+                                      "KXFEDDECISION-27JAN-H25",
+                                      "mid_c": 21.0}],
+                             "benchmark": {"hike_pct": {"jan": 19.3}}},
+                        "KXFEDDECISION-27JAN-H25", "jan") is None)
+    check("one-sided leg (mid None) is None",
+          passthrough({"legs": [{"ticker": "KXFEDDECISION-27JAN-H25",
+                                 "mid_c": None}],
+                       "benchmark": {"hike_pct": {"jan": 19.3}}},
+                      row, "KXFEDDECISION-27JAN-H25", "jan") is None)
+    check("missing pre row is None",
+          passthrough(None, row, "KXFEDDECISION-27JAN-H25", "jan") is None)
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
+    if a.dry_run:
+        dry_run()
+        return 0
+    if not a.release or not a.window:
+        ap.error("--release and --window are required (or --dry-run / "
+                 "--selftest / --schedule)")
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

1. **Wrong Kalshi leg scored when multiple `--legs` are passed (`tickers[0]` hardcoded against `--benchmark-leg`).**
   ```python
   # Usage docstring (lines 48-50):
     python print_time_read.py --release payrolls-nov --window pre \
         --legs KXFEDDECISION-26DEC-H25 KXFEDDECISION-27JAN-H25 \
                KXFEDDECISION-27MAR-H25 --benchmark-leg jan --hypothesis H-096
   ```
   ```python
   # do_read (lines 380-383):
           leg_ticker = (DRY_RUN_LEG["ticker"] if dry_run
                         else (tickers[0] if tickers else None))
           if leg_ticker:
               row["passthrough"] = passthrough(pre, row, leg_ticker, bench_key)
   ```
   Following the file's own invocation passes `KXFEDDECISION-26DEC-H25` as `tickers[0]` with `bench_key="jan"`, silently computing `ΔKalshi(26DEC) / ΔZQ(Jan)`. Either require an explicit `--passthrough-leg` (validated to be in `--legs`), match the leg ticker to `bench_key`, or compute passthrough per leg.

2. **Pre-release ZQ bars silently accepted as the post-print `T+2m` / `T+120m` benchmark (30-min staleness window + Yahoo CME 10-min delay).**
   ```python
           try:
               out = fb.intraday_probs(at_et)
               ...
               return {"kind": "zq_intraday_5m", "at_et": at_et.isoformat(),
                       "bar_ts": out["bar_ts"],
   ```
   ```python
       check("bar >30 min stale is None",
             fb._last_bar_at(bars, datetime(2026, 11, 10, 9, 6, tzinfo=ET))
             is None)
   ```
   Neither `benchmark_at`, `do_read`, nor `passthrough` checks `bar_ts >= release_dt(release)` on `t2m` / `t120m`. Because `_last_bar_at` accepts any bar up to 30 minutes old, at `T+2m` (`08:32 ET`) any bar in `[08:02 ET, 08:30 ET)` passes. Worse: Yahoo Finance delays CME `.CBT` futures by 10 minutes in real time. In `--dry-run` (historical replay) the `08:30` bar is already settled, hiding the bug; live at wall-clock `08:32 ET`, Yahoo only serves bars up to `~08:20 ET` (12 min old < 30 min cap), so `pre` (`08:29`) reads `08:15` ZQ and `t2m` (`08:32`) reads `08:20` ZQ — dividing the real post-print Kalshi move by pre-print ZQ noise. Post-print windows must reject any ZQ leg with `bar_ts < release_dt(release)`.

3. **Daily-close fallback corrupts `passthrough` (pre-print close used post-print; mixed benchmark kinds; `at_et` date ignored).**
   ```python
       try:
           lines = FALLBACK_LOG.read_text().splitlines()
           last = json.loads(lines[-1])
   ```
   ```python
       pre_b = (pre_row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
       b = (row.get("benchmark") or {}).get("hike_pct", {}).get(bench_key)
       if pre_b is None or b is None:
           return None
       d_bench = round(b - pre_b, 2)
   ```
   - Live at `T+2m` (`08:32 ET`) or `T+120m` (`10:30 ET`), today's CME daily close does not exist yet; `FALLBACK_LOG` `lines[-1]` is **yesterday's (pre-print) close**.
   - If `pre` gets `zq_intraday_5m` (`08:29` today) and `t2m` hits a Yahoo failure and falls back to `zq_daily_close` (`lines[-1]` = yesterday's close), `passthrough` mixes benchmark kinds and computes `yesterday_close - today_0829` as `d_benchmark_pp` (wrong magnitude and often inverted sign).
   - For any historical `at_et` (e.g., `--dry-run`), `lines[-1]` ignores `at_et.date()` and grabs whatever latest date is in `FALLBACK_LOG`.
   `passthrough` must require matching benchmark kinds and, for `zq_daily_close` on post-print windows, `trade_date >= release_date` (while `pre` requires `trade_date < release_date`).

4. **Unhandled `AttributeError` on `t2m` / `t120m` when `pre` benchmark was unavailable (`None`).**
   ```python
           pre = _pre_row(release, dry_run)
           th = (pre or {}).get("benchmark", {}).get("hike_thresholds_pp")
   ```
   When both benchmark sources fail on `pre`, `pre["benchmark"]` is stored as `None` (documented degraded mode, lines 38–39). Because `"benchmark"` is a present key with value `None`, `(pre or {}).get("benchmark", {})` evaluates to `None`, crashing `t2m`/`t120m` with `AttributeError: 'NoneType' object has no attribute 'get'` before `read_legs` can record the Kalshi quotes. Use `((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")`.

5. **Post-Dec-9 forward releases (`cpi-nov`, `ppi-nov`, and `fomc-dec` post-14:00) break `"dec"`-conditioned `jan`/`mar` benchmarks.**
   ```python
       "fomc-dec": ("Dec FOMC decision", date(2026, 12, 9), time(14, 0)),
       "cpi-nov": ("Nov CPI", date(2026, 12, 10), time(8, 30)),
       "ppi-nov": ("Nov PPI", date(2026, 12, 11), time(8, 30)),
   ...
   BENCH_MEETING = {"dec": fb.MEETING, "jan": fb.MEETING2, "mar": fb.MEETING3}
   ...
       dec_modal = _modal_lower((probs_by_meeting or {}).get("dec"))
       out["jan"] = round(dec_modal + 0.25, 2) if dec_modal is not None else None
   ```
   Two of the four forward prints (`cpi-nov` Dec 10, `ppi-nov` Dec 11) occur **after** the Dec 9 FOMC decision. Once Dec 9 14:00 ET passes, Jan 2027 is the front meeting (conditioned on the realized post-Dec-9 `current_range`, not a hypothetical Dec 9 modal):
   - If `intraday_probs` omits/fails on past meeting `2026-12-09`, `dec_modal` is `None` -> `out["jan"]` is `None` -> H-096 is unscoreable on Dec 10–11.
   - If `fb.MEETING`/`MEETING2`/`MEETING3` roll forward in `fedwatch_fallback.py` after Dec 9, `BENCH_MEETING["jan"]` (`fb.MEETING2`) silently points to **March 2027**.
   - If `intraday_probs` still evaluates `2026-12-09` against an updated post-hike `current_range`, `dec_modal + 0.25` shifts by +25bp too high.

6. **`_hike_pct("dec", ...)` returns `None` instead of `0.0` when the +25bp bucket has 0% mass.**
   ```python
       if meeting_key == "dec":
           if current_range is None:
               return None
           _lo, hi = current_range
           return probs.get(f"{hi:.2f}%-{hi + 0.25:.2f}%")
   ```
   `cme_fedwatch` omits zero-probability buckets (visible in `nov10_pre` / `nov10_t2m` in `selftest`). When `probs` is non-empty (checked on line 174) and the `+25bp` bucket has `0.0%` mass, `probs.get(...)` returns `None` instead of `0.0` (unlike `jan`/`mar`, which return `0.0`), dropping real moves to or from `0%` as unscoreable (`passthrough` -> `None`). Use `probs.get(..., 0.0)`.

7. **`--force` does not bypass the early-window guard (and early reads are not labeled).**
   ```python
       if not dry_run and now_et < wdt - timedelta(seconds=60):
           raise SystemExit(
               ...
               "window time (or --force to read early and label it so)")
   ```
   `and not force` is missing from the condition, so `--force` still exits with the message telling the operator to pass `--force`. Additionally, `row` never records an `early` / `forced` flag when read before `wdt`.

---

### 2. MINORs

1. **Multi-hypothesis collision on the same release (lines 284–294):** `_already_read(release, window, dry_run)` and `_pre_row(release, dry_run)` ignore `hypothesis` and `tickers`. Running separate commands for multiple hypotheses in the family (H-070/H-071/H-082/H-090/H-096/H-098) on the same release blocks the second `pre` without `--force`; with `--force`, `_pre_row` returns only the last `pre` row, returning `passthrough: None` for earlier hypotheses whose tickers aren't in that last row.
2. **`--dry-run` mutates production `OUT` (`results/print_time_reads.jsonl`) (lines 384–386, 396–398):** Every `--dry-run` appends 3 synthetic Nov 10 rows to `OUT` (`force=True`). Any downstream consumer reading `OUT` without filtering `not r.get("dry_run")` will ingest duplicate archive proxies.
3. **Unrounded `spread_c` float subtraction (line 270):** `ya - yb` is not rounded (`round(ya - yb, 2)`), producing IEEE-754 float noise (e.g. `1.4000000000000057`) when `book()` returns fractional cents, whereas `mid_c` on line 268 is rounded.
4. **All-failed Kalshi fetches still lock the window (lines 260–264, 327–330, 384–385):** If `book()` raises on every ticker (transient outage/auth failure or ticker typo), `do_read` still writes the `mid_c: None` row to `OUT`, blocking an immediate retry unless `--force` is added.
5. **Fragile `FALLBACK_LOG` parsing (lines 227, 233–236):** `FALLBACK_LOG.read_text().splitlines()` does not filter blank lines (`[l for l in ... if l.strip()]`, unlike `_load_rows()`), and `cur = last.get("current_target", "")` raises `AttributeError` if `"current_target"` is JSON `null` (use `last.get("current_target") or ""`).
6. **Live late-read clock skew between Kalshi and ZQ (lines 258, 348, 367):** Running a window late (e.g. at `08:45 ET` for `t2m`, allowed by "run at/after the window time") pairs `read_legs` at wall-clock `now` (`08:45`) with `benchmark_at(wdt)` at `08:32`, without recording the wall-clock lag or matching ZQ to the actual Kalshi read timestamp.

---

### 2b. PONYTAIL pass

1. **Dead constant `H96_LOG` (line 77):** `H96_LOG = BASE / "results" / "h96_jan_print_response.jsonl"` is never referenced. Delete line 77.
2. **Speculative `prefer="intraday"` param and unused `(bench, kind)` tuple return on `benchmark_at` (lines 196, 207, 214–253, 341, 348, 350):** `prefer` is never passed by any caller, and every caller unpacks `bench, _kind` and discards `_kind` (`kind` is already `bench["kind"]`). Drop `prefer` and return `bench` (or `None`) directly.
3. **Triple JSONL file read + redundant `if/else` in `do_read` (lines 284–294, 327, 341–350, 377–379):** `do_read` reads and JSON-parses `OUT` up to 3 times (`_already_read`, `_pre_row` at line 346, `_pre_row` at line 378) and initializes dead `bench, _kind = None, None` on line 341. Load `rows = _load_rows()` once at the start of `do_read`, look up `pre` once (`None` when `window == "pre"`), and collapse lines 341–350 to:
   ```python
   th = ((pre or {}).get("benchmark") or {}).get("hike_thresholds_pp")
   bench = benchmark_at(wdt, thresholds=th)
   ```
4. **Duplicated benchmark dict assembly and bucket-lower parser (lines 127–130, 187–190, 212–221, 237–249):** Both branches of `benchmark_at` repeat identical `th` and `hike_pct` dict construction; build the shared fields once after obtaining `(probs, cur_range, meta)`. Extract `_bucket_lower(label)` (removing unreachable `IndexError` on `str.split("%")[0]`) and call it in both `_modal_lower` and `_hike_pct`.

---

### 3. Cannot judge from the diff alone

1. **`fedwatch_fallback.py` (`intraday_probs`, `_last_bar_at`, `MEETING*`):**
   - Data source for `intraday_probs`: if it hits public Yahoo Finance (`*.CBT`), CME futures carry a 10-minute live exchange delay (making live `T+2m` ZQ reads impossible at `T+2m` wall-clock), AND in historical replay (`--dry-run`) the `08:30` 5m bar's close is the `08:34:59` (`T+5m`) price, not `T+2m` (lookahead vs live forming bar).
   - Shape/type of `out["bar_ts"]` (single timestamp vs per-contract dict) needed to assert `bar_ts >= release_dt`.
   - Whether `MEETING` / `MEETING2` / `MEETING3` are static dates or roll after `2026-12-09`.
2. **`live_trade.client` and `hypothesis_reads.book`:**
   - Whether `from live_trade import client` at import time checks prod API credentials/env vars (which would break `--selftest` and `--schedule` in environments without prod keys; if so, import lazily inside `do_read`).
   - Exact return types of `book(c, t)` (int vs float cents, and whether crossed/locked books are filtered).

VERDICT: BLOCKER
