# Code review — h4-weather-read (2026-10-20)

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
3. Anything you cannot judge from the diff alone (say what context is missing).

Be concrete and terse. Do not praise. If the diff is clean, say CLEAN and
stop. End with one line: VERDICT: CLEAN | MINOR | BLOCKER.

Diff:
```diff
diff --git a/scanner/h4_weather_read.py b/scanner/h4_weather_read.py
new file mode 100644
index 0000000..ac3036f
--- /dev/null
+++ b/scanner/h4_weather_read.py
@@ -0,0 +1,159 @@
+#!/usr/bin/env python3
+"""H-004: daily weather-ladder warm-bias read.
+
+Each morning: NWS forecast high (api.weather.gov, keyless) vs the
+probability-weighted mean of Kalshi's KXHIGH* daily high-temp ladder,
+for NYC / CHI / LAX. Tracks the ladder's warm bias across ~14 days.
+
+Method (same as S-002's 2026-10-07/08 validation): bucket legs
+KXHIGH{XX}-{date}-B{c} cover 2-degree ranges centered at c
+(e.g. B74.5 = 74-75F); tail legs -T{lo} (< lo) and -T{hi} (> hi).
+Leg mid = (YES bid + (1 - NO bid)) / 2 from the order book (per the
+2026-10-19 orderbook_fp parse lesson: yes/no arrays are BIDS ascending,
+best bid = LAST element; YES ask = 1 - best NO bid).
+Prob-weighted mean = sum(prob_i * center_i) / sum(prob_i); tails use
+center lo-1 / hi+1 (documented assumption). Overround = sum(prob_i) - 1
+is recorded so thin-book days are interpretable.
+
+Appends one row per city per run to results/h4_weather_bias.jsonl.
+Free (Kalshi + NWS). Fail-loud: unlisted event or NWS failure writes an
+error row with null fields, never a fabricated zero bias.
+"""
+import json, re, urllib.request
+from datetime import datetime, timezone
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT / "results" / "h4_weather_bias.jsonl"
+
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+NWS = "https://api.weather.gov"
+
+CITIES = {
+    "NYC": {"series": "KXHIGHNY", "lat": 40.7128, "lon": -74.0060},
+    "CHI": {"series": "KXHIGHCHI", "lat": 41.8781, "lon": -87.6298},
+    "LAX": {"series": "KXHIGHLAX", "lat": 33.9416, "lon": -118.4085},
+}
+
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+
+def leg_mid(ticker):
+    """Return (mid_cents|None, note). Mirrors h27_control_read.yes_mid."""
+    try:
+        ob = get_json(f"{KALSHI}/markets/{ticker}/orderbook", timeout=30)
+    except Exception as e:
+        return None, f"fetch error: {type(e).__name__}"
+    fp = ob.get("orderbook_fp") or {}
+    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or []) if float(c) > 0]
+    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or []) if float(c) > 0]
+    if not yes or not no:
+        return None, "one-sided or empty book"
+    best_bid = max(p for p, _ in yes)
+    best_no_bid = max(p for p, _ in no)
+    spread = (1 - best_no_bid) - best_bid
+    if not (0 <= spread <= 0.50):
+        return None, f"bad spread (bid {best_bid:.2f} / no-bid {best_no_bid:.2f})"
+    return round(((best_bid + (1 - best_no_bid)) / 2) * 100, 2), "ok"
+
+
+def nws_high(lat, lon):
+    """Today's daytime forecast high (F) from api.weather.gov."""
+    pt = get_json(f"{NWS}/points/{lat},{lon}", timeout=30)
+    fc = get_json(pt["properties"]["forecast"], timeout=30)
+    today = datetime.now(timezone.utc).astimezone().date().isoformat()
+    for p in fc["properties"]["periods"]:
+        if p.get("startTime", "")[:10] == today and p.get("isDaytime"):
+            return int(p["temperature"])
+    raise RuntimeError(f"no daytime period for {today} in NWS forecast")
+
+
+def bucket_center(ticker):
+    """(center_f, is_tail). B74.5 -> 74.5; T72 -> (71, tail); T79 -> (80, tail)."""
+    m = re.search(r"-B([\d.]+)$", ticker)
+    if m:
+        return float(m.group(1)), False
+    m = re.search(r"-T(\d+)$", ticker)
+    if m:
+        t = int(m.group(1))
+        # Direction of the tail: the other leg's title disambiguates, but the
+        # series convention is fixed: -T{lo} = "< lo", -T{hi} = "> hi".
+        # We resolve lo vs hi by comparing against the bucket centers seen
+        # in this event's leg list (passed via closure below).
+        return t, True
+    return None, None
+
+
+def read_city(name, cfg, date_tag):
+    event = f"{cfg['series']}-{date_tag}"
+    row = {"ts": datetime.now(timezone.utc).isoformat(), "city": name,
+           "event": event}
+    try:
+        mk = get_json(f"{KALSHI}/markets?event_ticker={event}&limit=200&status=open",
+                      timeout=30).get("markets", [])
+    except Exception as e:
+        row.update({"error": f"market list fetch: {type(e).__name__}"})
+        return row
+    legs = [m["ticker"] for m in mk if m.get("event_ticker") == event]
+    if not legs:
+        row.update({"error": "event not listed"})
+        return row
+    centers = []
+    for t in legs:
+        c, is_tail = bucket_center(t)
+        if c is not None and not is_tail:
+            centers.append(c)
+    lo, hi = (min(centers) - 1, max(centers) + 1) if centers else (None, None)
+    probs, total = [], 0.0
+    n_two = 0
+    for t in legs:
+        mid, note = leg_mid(t)
+        c, is_tail = bucket_center(t)
+        if mid is None or c is None:
+            continue
+        n_two += 1
+        if is_tail:
+            # tail direction: below the lowest bucket center -> lo-1, else hi+1
+            c = (lo if centers and c <= min(centers) else hi)
+        p = mid / 100.0
+        probs.append((p, c))
+        total += p
+    if not probs:
+        row.update({"error": "no two-sided legs", "n_legs": len(legs)})
+        return row
+    mean = sum(p * c for p, c in probs) / total
+    row.update({
+        "nws_high_f": None,  # filled below
+        "kalshi_mean_f": round(mean, 2),
+        "bias_f": None,
+        "n_two_sided": n_two,
+        "n_legs": len(legs),
+        "overround": round(total - 1, 4),
+    })
+    try:
+        h = nws_high(cfg["lat"], cfg["lon"])
+    except Exception as e:
+        row.update({"error": f"nws fetch: {type(e).__name__}"})
+        return row
+    row["nws_high_f"] = h
+    row["bias_f"] = round(mean - h, 2)
+    return row
+
+
+def main():
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    # Event date tag: KXHIGHNY-26OCT20 for Oct 20 (UTC date at run time).
+    now = datetime.now(timezone.utc)
+    date_tag = f"26{now.strftime('%b').upper()}{now.day:02d}"
+    for name, cfg in CITIES.items():
+        row = read_city(name, cfg, date_tag)
+        with open(OUT, "a") as f:
+            f.write(json.dumps(row) + "\n")
+        print(name, row.get("bias_f"), row.get("error", "ok"))
+
+
+if __name__ == "__main__":
+    main()
diff --git a/scanner/s17_control_compare.py b/scanner/s17_control_compare.py
new file mode 100644
index 0000000..bfd37e3
--- /dev/null
+++ b/scanner/s17_control_compare.py
@@ -0,0 +1,151 @@
+#!/usr/bin/env python3
+"""S-017: Kalshi vs PMUS midterm control markets, daily comparison.
+
+Reads Kalshi CONTROLH-2026-D/R (House) and CONTROLS-2026-R/D (Senate)
+YES mids from the order books, plus PMUS public-gateway BBOs for the
+four control slugs resolved 2026-10-20:
+  paccc-usho-midterms-2026-11-03-dem / -rep   (House)
+  paccc-usse-midterms-2026-11-03-rep / -dem   (Senate)
+Appends one row per run to results/s17_control_compare.jsonl.
+Feeds H-028 (Kalshi-vs-PMUS House-control lag) and T-001 (Senate
+cross-venue check with executable quotes).
+
+Free: Kalshi public API + PMUS keyless gateway (tiny /bbo responses,
+robust to the gateway's Cloudflare flakiness that breaks big searches).
+Fail-loud: any leg that cannot produce a mid is recorded as None with a
+note; the comparison row is still written so gaps are visible.
+
+Caveats (review 2026-10-20): legs are sampled SEQUENTIALLY, so the
+per-leg `ts_leg` timestamps matter for any intraday-lag analysis
+(H-028's design is daily-cadence, where ~1 min of skew is immaterial).
+Kalshi vs PMUS settlement rules are NOT verified equivalent here —
+see pair_review for resolution-equivalence notes before trading any
+cross-venue gap.
+"""
+import json, sys, time
+from datetime import datetime, timezone
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT / "results" / "s17_control_compare.jsonl"
+sys.path.insert(0, str(ROOT))
+
+from h27_control_read import yes_mid  # Kalshi orderbook YES mid (fail-loud)
+from pmus_pairs import pmus_bbo       # PMUS /bbo (bid/ask in CENTS), with retry+throttle
+
+KALSHI_LEGS = {
+    "house_d": "CONTROLH-2026-D",
+    "house_r": "CONTROLH-2026-R",
+    "senate_r": "CONTROLS-2026-R",
+    "senate_d": "CONTROLS-2026-D",
+}
+PMUS_SLUGS = {
+    "house_d": "paccc-usho-midterms-2026-11-03-dem",
+    "house_r": "paccc-usho-midterms-2026-11-03-rep",
+    "senate_r": "paccc-usse-midterms-2026-11-03-rep",
+    "senate_d": "paccc-usse-midterms-2026-11-03-dem",
+}
+
+
+def utcnow():
+    return datetime.now(timezone.utc).isoformat()
+
+
+def pmus_mid(slug, attempts=4):
+    """Return (mid_cents|None, bid, ask, note). Rejects stub/wide books."""
+    note = "no attempts made"
+    bid = ask = None
+    for i in range(attempts):
+        try:
+            bid, ask = pmus_bbo(slug)
+        except Exception as e:
+            note = f"fetch error attempt {i+1}: {type(e).__name__}"
+            time.sleep(3 * (i + 1))
+            continue
+        if bid is None or ask is None:
+            return None, None, None, "one side of book empty (illiquid or halted)"
+        if bid > ask:
+            return None, None, None, f"crossed book: bid {bid} > ask {ask}"
+        if bid <= 0 or ask >= 100:
+            # Stub walls (0/1, 0/100, 99/100) are not executable quotes.
+            return None, None, None, f"stub book: bid {bid} / ask {ask}"
+        if round(ask - bid, 2) > 10:
+            return None, None, None, f"wide spread {round(ask-bid,2)}c: bid {bid} / ask {ask}"
+        return round((bid + ask) / 2, 2), bid, ask, f"bid {bid} / ask {ask}"
+    return None, None, None, note
+
+
+def kalshi_mid(ticker):
+    """Wrap yes_mid so one bad leg can never abort the row.
+
+    Returns (mid|None, bid_c|None, ask_c|None, note). bid/ask are parsed
+    out of yes_mid's structured note format ("bid 0.90 / no-bid 0.10"
+    or the zero-YES-bid path); the zero-YES-bid path yields bid_c=0.0.
+    """
+    import re
+    try:
+        mid, note, zero_bid = yes_mid(ticker)
+    except Exception as e:  # noqa: BLE001 - fail-loud by design
+        return None, None, None, f"unexpected error: {type(e).__name__}: {e}"
+    note = note or ""
+    if zero_bid:
+        note += " [zero-YES-bid path]"
+    if mid is None:
+        # yes_mid rejected this book: no executable quotes, no mid.
+        return None, None, None, note
+    bid_c = ask_c = None
+    # The zero-YES-bid path is only reachable when yes_mid verified a TIGHT
+    # no-bid (>= 0.90): the YES side is a priced zero with a real NO quote,
+    # not a stub book — bid_c=0.0 is the executable state, mid <= ~5c.
+    if zero_bid:
+        m2 = re.search(r"no-bid ([\d.]+)", note)
+        bid_c = 0.0
+        if m2:
+            ask_c = round((1 - float(m2.group(1))) * 100, 2)
+    else:
+        m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
+        if m:
+            bid_c = round(float(m.group(1)) * 100, 2)
+            ask_c = round((1 - float(m.group(2))) * 100, 2)
+    # Self-consistency: a valid mid must come with parseable, matching
+    # bid/ask (guards against note-format drift silently breaking the parse).
+    if bid_c is None or ask_c is None:
+        return None, None, None, f"bid/ask parse failed on note: {note!r}"
+    if abs(round((bid_c + ask_c) / 2, 2) - mid) > 0.51:
+        return None, None, None, f"parse/mid mismatch (mid {mid} vs bid {bid_c}/ask {ask_c})"
+    return mid, bid_c, ask_c, note
+
+
+def main():
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    row = {"ts": utcnow(), "kalshi": {}, "pmus": {}}
+    # Interleave per key so each cross-venue pair is sampled back-to-back
+    # (minimizes cross-venue timestamp skew on PMUS retries).
+    for key in KALSHI_LEGS:
+        km, kb, ka, knote = kalshi_mid(KALSHI_LEGS[key])
+        row["kalshi"][key] = {
+            "ticker": KALSHI_LEGS[key], "mid_c": km, "bid_c": kb, "ask_c": ka,
+            "note": knote, "ts_leg": utcnow(),
+        }
+        time.sleep(0.4)
+        pm, pb, pa, pnote = pmus_mid(PMUS_SLUGS[key])
+        row["pmus"][key] = {
+            "slug": PMUS_SLUGS[key], "mid_c": pm, "bid_c": pb, "ask_c": pa,
+            "note": pnote, "ts_leg": utcnow(),
+        }
+        time.sleep(0.4)
+    # cross-venue devs (Kalshi mid - PMUS mid), both D and R legs
+    for key in KALSHI_LEGS:
+        km = row["kalshi"][key]["mid_c"]
+        pm = row["pmus"][key]["mid_c"]
+        row.setdefault("dev_kalshi_minus_pmus_c", {})[key] = (
+            round(km - pm, 2) if (km is not None and pm is not None) else None
+        )
+    with open(OUT, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    print(json.dumps(row["dev_kalshi_minus_pmus_c"], indent=1))
+    print("appended", OUT)
+
+
+if __name__ == "__main__":
+    main()

```


## Review

### 1. BLOCKERs

* **Partial-book normalization silently fabricates `kalshi_mean_f` and `bias_f` (`scanner/h4_weather_read.py:112-127`)**:
  ```python
      for t in legs:
          mid, note = leg_mid(t)
          c, is_tail = bucket_center(t)
          if mid is None or c is None:
              continue
          ...
          probs.append((p, c))
          total += p
      if not probs:
          row.update({"error": "no two-sided legs", "n_legs": len(legs)})
          return row
      mean = sum(p * c for p, c in probs) / total
  ```
  Any leg with a one-sided book or spread > 50c is silently skipped, and the remaining legs are renormalized by `total`. On a thin morning book where only 1–2 legs (e.g., a tail leg at `p = 0.04`) are two-sided and the modal buckets are one-sided/wide, `mean` puts 100% weight on those 1–2 legs and writes a bogus `bias_f` with no error flag. (Also, if all included mids round to `0.0`, `total == 0.0` raises `ZeroDivisionError`.) Require `n_two == len(legs)` or a tight completeness bound on `total` (e.g., `0.85 <= total <= 1.35`) before computing `mean` and `bias_f`.

* **Tail bucket centers are off by 0.5°F and crash with `TypeError` if `centers` is empty (`scanner/h4_weather_read.py:104-127`)**:
  ```python
      centers = []
      for t in legs:
          c, is_tail = bucket_center(t)
          if c is not None and not is_tail:
              centers.append(c)
      lo, hi = (min(centers) - 1, max(centers) + 1) if centers else (None, None)
      ...
          if is_tail:
              # tail direction: below the lowest bucket center -> lo-1, else hi+1
              c = (lo if centers and c <= min(centers) else hi)
  ```
  1. `centers` contains the 2°F bucket midpoints (e.g., `72.5, 74.5, 76.5, 78.5`), so `min(centers) - 1` is `71.5` (the boundary between `B72.5` and `T72`, only 1°F below `72.5`) and `max(centers) + 1` is `79.5`, contradicting the docstring (`T72 -> (71, tail); T79 -> (80, tail)`, i.e., `c - 1` and `c + 1`).
  2. If `centers` is empty (only tail legs open/matched), `lo, hi` are `(None, None)`, so `c` is overwritten with `None` on line 120 and `sum(p * c for p, c in probs)` on line 127 raises `TypeError: unsupported operand type(s) for *: 'float' and 'NoneType'`.

* **NWS coordinates do not match Kalshi settlement stations for NYC and CHI (`scanner/h4_weather_read.py:29-33`)**:
  ```python
  CITIES = {
      "NYC": {"series": "KXHIGHNY", "lat": 40.7128, "lon": -74.0060},
      "CHI": {"series": "KXHIGHCHI", "lat": 41.8781, "lon": -87.6298},
      "LAX": {"series": "KXHIGHLAX", "lat": 33.9416, "lon": -118.4085},
  }
  ```
  `KXHIGHCHI` settles on the NWS Daily Climate Report for **Chicago Midway Airport** (`KMDW`: `41.7841, -87.7551`), whereas `41.8781, -87.6298` is downtown Chicago on the lakefront (a different NWS grid box that is routinely 3–8°F cooler on lake-breeze days, which will manufacture a fake warm bias). `KXHIGHNY` settles on **Central Park** (`KNYC`: `40.7829, -73.9654`), not Lower Manhattan (`40.7128, -74.0060`).

* **Three different timezones used to define "today" (`scanner/h4_weather_read.py:67-69, 149-150`)**:
  ```python
      today = datetime.now(timezone.utc).astimezone().date().isoformat()
      for p in fc["properties"]["periods"]:
          if p.get("startTime", "")[:10] == today and p.get("isDaytime"):
  ```
  ```python
      now = datetime.now(timezone.utc)
      date_tag = f"26{now.strftime('%b').upper()}{now.day:02d}"
  ```
  `date_tag` uses the **UTC** date, `today` in `nws_high()` uses the **host machine's local** timezone, and NWS `startTime[:10]` is in the **city's local** timezone (`America/New_York`, `America/Chicago`, `America/Los_Angeles`). If run after 00:00 UTC (8pm ET / 5pm PT) on a non-UTC host, `date_tag` queries tomorrow's Kalshi ladder while `nws_high` queries today's NWS forecast. Compute the target date once per city in that city's `ZoneInfo` and pass it into both `read_city` and `nws_high` (and if run after NWS drops today's daytime period in the afternoon/evening, handle that gracefully).

---

### 2. MINORs

* **Hardcoded year `"26"` in `date_tag` (`scanner/h4_weather_read.py:150`)**:
  `f"26{now.strftime('%b').upper()}{now.day:02d}"` will break on 2027-01-01; use `now.strftime('%y%b%d').upper()`.
* **Tail ticker regex only matches integers (`scanner/h4_weather_read.py:76`)**:
  `re.search(r"-T(\d+)$", ticker)` will silently return `(None, None)` if Kalshi ever uses a decimal threshold on a tail ticker; `r"-T([\d.]+)$"` with `float` is safer.

---

### 3. Cannot judge from diff alone

* **`h27_control_read.yes_mid` and `pmus_pairs.pmus_bbo` (`scanner/s17_control_compare.py:30-31, 84-116`)**:
  * `kalshi_mid` reconstructs `bid_c` and `ask_c` by regex-parsing `yes_mid`'s `note` string (`r"bid ([\d.]+) / no-bid ([\d.]+)"`). If `yes_mid` formats prices with `:.2f` on sub-cent `orderbook_fp` ticks, `bid_c` and `ask_c` will lose sub-cent precision (masked by the wide `0.51`c check on line 114).
  * `pmus_mid` assumes `pmus_bbo` returns prices in cents (`0..100`) rather than dollars (`0..1`).

VERDICT: BLOCKER
