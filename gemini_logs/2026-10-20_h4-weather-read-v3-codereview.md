# Code review — h4-weather-read-v3 (2026-10-20)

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
index 0000000..4c15d2c
--- /dev/null
+++ b/scanner/h4_weather_read.py
@@ -0,0 +1,192 @@
+#!/usr/bin/env python3
+"""H-004: daily weather-ladder warm-bias read.
+
+Each morning: NWS forecast high (api.weather.gov, keyless) vs the
+probability-weighted mean of Kalshi's KXHIGH* daily high-temp ladder,
+for NYC / CHI / LAX. Tracks the ladder's warm bias across ~14 days.
+
+Method (same as S-002's 2026-10-07/08 validation): bucket legs
+KXHIGH{XX}-{date}-B{c} cover 2-degree ranges centered at c
+(e.g. B74.5 = 74-75F); tail legs -T{lo} / -T{hi} with the direction
+parsed from the leg TITLE ("< 72" / "> 79") and centers lo-1 / hi+1.
+Leg mid = (YES bid + (1 - NO bid)) / 2 from the order book (per the
+2026-10-19 orderbook_fp parse lesson: yes/no arrays are BIDS ascending,
+best bid = LAST element; YES ask = 1 - best NO bid).
+
+COMPLETENESS GATE (Argon BLOCKER 2026-10-20): the mean is only computed
+when >= 4 legs are two-sided AND 0.85 <= total_prob <= 1.35. On a thin
+morning book the row is written with an error flag and null bias —
+renormalizing a 1-2 leg partial book would fabricate the mean.
+
+NWS coordinates are the Kalshi SETTLEMENT stations (NWS Daily Climate
+Report sites), not city centers: NYC = Central Park (KNYC
+40.7829,-73.9654), CHI = Midway (KMDW 41.7841,-87.7551), LAX = LAX
+airport (KLAX 33.9416,-118.4085). The downtown-Chicago grid box runs
+3-8F cooler on lake-breeze days and would manufacture a fake warm bias.
+(Station mapping assumed from market-rules convention 2026-10-20;
+re-verify against rules_primary when not rate-limited.)
+
+"Today" is defined per city in its own timezone (ET/CT/PT), matching
+both the Kalshi event date and the NWS forecast period.
+
+Appends one row per city per run to results/h4_weather_bias.jsonl.
+Free (Kalshi + NWS). Fail-loud: unlisted event, NWS failure, or a
+failed completeness gate writes an error row with null fields, never a
+fabricated bias.
+"""
+import json, re, urllib.request
+from datetime import datetime, timezone
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT / "results" / "h4_weather_bias.jsonl"
+
+KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
+NWS = "https://api.weather.gov"
+
+CITIES = {
+    # lat/lon = NWS Daily Climate Report settlement station per market rules
+    "NYC": {"series": "KXHIGHNY", "lat": 40.7829, "lon": -73.9654,
+            "tz": "America/New_York"},
+    "CHI": {"series": "KXHIGHCHI", "lat": 41.7841, "lon": -87.7551,
+            "tz": "America/Chicago"},
+    "LAX": {"series": "KXHIGHLAX", "lat": 33.9416, "lon": -118.4085,
+            "tz": "America/Los_Angeles"},
+}
+
+MIN_TWO_SIDED = 4
+TOTAL_LO, TOTAL_HI = 0.85, 1.35
+
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+
+def leg_mid(ticker):
+    """Return (mid_cents|None, status, note).
+
+    status: "ok" | "zero-bid" (no YES bid, tight NO bid >= 0.90 -> priced
+    zero, mid = (0 + (1 - no_bid))/2) | "one-sided" (legitimately
+    unquotable) | "fetch-error" | "bad-spread". Mirrors
+    h27_control_read.yes_mid including its zero-bid path.
+    """
+    try:
+        ob = get_json(f"{KALSHI}/markets/{ticker}/orderbook", timeout=30)
+    except Exception as e:
+        return None, "fetch-error", f"fetch error: {type(e).__name__}"
+    fp = ob.get("orderbook_fp") or {}
+    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or []) if float(c) > 0]
+    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or []) if float(c) > 0]
+    if not yes and not no:
+        return None, "one-sided", "empty book both sides"
+    if not yes:
+        best_no_bid = max(p for p, _ in no)
+        if best_no_bid < 0.90:
+            return None, "one-sided", f"no YES levels, stub no-bid {best_no_bid:.2f}"
+        mid = round(((0.0 + (1 - best_no_bid)) / 2) * 100, 2)
+        return mid, "zero-bid", f"zero YES bid / no-bid {best_no_bid:.2f}"
+    if not no:
+        return None, "one-sided", "no NO levels"
+    best_bid = max(p for p, _ in yes)
+    best_no_bid = max(p for p, _ in no)
+    spread = (1 - best_no_bid) - best_bid
+    if not (0 <= spread <= 0.50):
+        return None, "bad-spread", f"bid {best_bid:.2f} / no-bid {best_no_bid:.2f}"
+    return round(((best_bid + (1 - best_no_bid)) / 2) * 100, 2), "ok", "ok"
+
+
+def parse_leg(ticker, title):
+    """Return (center_f|None, is_tail). Tail direction from the title."""
+    m = re.search(r"-B([\d.]+)$", ticker)
+    if m:
+        return float(m.group(1)), False
+    m = re.search(r"-T(\d+)$", ticker)
+    if m:
+        t = int(m.group(1))
+        if title and "<" in title:
+            return float(t - 1), True
+        if title and ">" in title:
+            return float(t + 1), True
+        return None, True  # unresolvable tail: excluded
+    return None, False
+
+
+def nws_high(lat, lon, date_iso):
+    """Daytime forecast high (F) for date_iso from api.weather.gov."""
+    pt = get_json(f"{NWS}/points/{lat},{lon}", timeout=30)
+    fc = get_json(pt["properties"]["forecast"], timeout=30)
+    for p in fc["properties"]["periods"]:
+        if p.get("startTime", "")[:10] == date_iso and p.get("isDaytime"):
+            return int(p["temperature"])
+    raise RuntimeError(f"no daytime period for {date_iso} in NWS forecast")
+
+
+def read_city(name, cfg):
+    local = datetime.now(timezone.utc).astimezone(ZoneInfo(cfg["tz"]))
+    date_iso = local.date().isoformat()
+    date_tag = f"26{local.strftime('%b').upper()}{local.day:02d}"
+    event = f"{cfg['series']}-{date_tag}"
+    row = {"ts": datetime.now(timezone.utc).isoformat(), "city": name,
+           "event": event}
+    try:
+        mk = get_json(f"{KALSHI}/markets?event_ticker={event}&limit=200&status=open",
+                      timeout=30).get("markets", [])
+    except Exception as e:
+        row.update({"error": f"market list fetch: {type(e).__name__}"})
+        return row
+    legs = [(m["ticker"], m.get("title", ""))
+            for m in mk if m.get("event_ticker") == event]
+    if not legs:
+        row.update({"error": "event not listed"})
+        return row
+    probs, n_two, n_unquotable = [], 0, 0
+    for ticker, title in legs:
+        mid, status, note = leg_mid(ticker)
+        center, is_tail = parse_leg(ticker, title)
+        if status in ("fetch-error", "bad-spread") or center is None:
+            # Data problem (not a thin book): abort the city read rather
+            # than silently dropping the leg and renormalizing.
+            row.update({"error": (
+                f"aborted: leg {ticker} status={status} "
+                f"center={center} note={note}")})
+            return row
+        if status in ("one-sided",):
+            n_unquotable += 1
+            continue
+        n_two += 1
+        probs.append((mid / 100.0, center))
+    total = sum(p for p, _ in probs)
+    row.update({"n_two_sided": n_two, "n_legs": len(legs),
+                "n_unquotable": n_unquotable,
+                "overround": round(total - 1, 4)})
+    if n_two < MIN_TWO_SIDED or not (TOTAL_LO <= total <= TOTAL_HI):
+        row.update({"error": (
+            f"completeness gate failed: {n_two} quotable legs "
+            f"(need >={MIN_TWO_SIDED}), {n_unquotable} unquotable, "
+            f"total_prob {total:.3f} (need {TOTAL_LO}-{TOTAL_HI}) — "
+            "bias not computed")})
+        return row
+    mean = sum(p * c for p, c in probs) / total
+    try:
+        h = nws_high(cfg["lat"], cfg["lon"], date_iso)
+    except Exception as e:
+        row.update({"error": f"nws fetch: {type(e).__name__}"})
+        return row
+    row.update({"nws_high_f": h, "kalshi_mean_f": round(mean, 2),
+                "bias_f": round(mean - h, 2)})
+    return row
+
+
+def main():
+    OUT.parent.mkdir(parents=True, exist_ok=True)
+    for name, cfg in CITIES.items():
+        row = read_city(name, cfg)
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

* **`scanner/h4_weather_read.py`: `"zero-bid"` legs count as `"two-sided"`, and dropping `"one-sided"` legs silently renormalizes a partial book into a fabricated mean.**
  ```python
    if not yes:
        best_no_bid = max(p for p, _ in no)
        if best_no_bid < 0.90:
            return None, "one-sided", f"no YES levels, stub no-bid {best_no_bid:.2f}"
        mid = round(((0.0 + (1 - best_no_bid)) / 2) * 100, 2)
        return mid, "zero-bid", f"zero YES bid / no-bid {best_no_bid:.2f}"
    if not no:
        return None, "one-sided", "no NO levels"
  ...
        if status in ("one-sided",):
            n_unquotable += 1
            continue
        n_two += 1
        probs.append((mid / 100.0, center))
  ...
    if n_two < MIN_TWO_SIDED or not (TOTAL_LO <= total <= TOTAL_HI):
        ...
    mean = sum(p * c for p, c in probs) / total
  ```
  Two bugs interact here to bypass the completeness gate:
  1. `status == "zero-bid"` (where `yes` is completely empty and only a resting NO bid $\ge 0.90$ exists) increments `n_two` (`n_two_sided`). In a 6-leg temperature ladder, 3–4 dead tail buckets routinely have no YES bid and a resting NO bid $\ge 0.90$. Thus `n_two >= 4` can pass when **only 0 or 1 active bucket** actually has a two-sided book.
  2. When an interior/active bucket is `"one-sided"` — either because `no` is empty despite a live YES bid (e.g., 20c YES bid, no NO bid -> `"no NO levels"`) or because `yes` is empty with `best_no_bid < 0.90` (YES ask > 10c) — `read_city` silently skips it (`continue`) and renormalizes `mean` over the remaining legs. Because ladder overround plus 3–4 `"zero-bid"` mids (up to 5c each) adds ~15–25% to `total`, dropping a bucket with 15–30% true probability can still leave `0.85 <= total <= 1.35`, assigning 0% weight to a live interior bucket and shifting `kalshi_mean_f` / `bias_f` by ~0.3–1.0°F.
  *Fix:* Count `"zero-bid"` separately from truly two-sided (`status == "ok"`) legs, and do not drop-and-renormalize over missing interior legs (or any leg that has a positive YES bid or `best_no_bid < 0.90`).

---

### 2. MINORs

* **`scanner/h4_weather_read.py` (lines 94–96, 148–154): Wide spread (`spread > 0.50`) treated as a fatal data error instead of an unquotable/thin leg.**
  ```python
    if not (0 <= spread <= 0.50):
        return None, "bad-spread", f"bid {best_bid:.2f} / no-bid {best_no_bid:.2f}"
  ```
  If a dead tail leg has no YES bid and a 1c stub NO bid, `leg_mid` returns `"one-sided"`. If that same dead tail leg has a 1c stub YES bid and a 1c stub NO bid (1c/99c market), `leg_mid` returns `"bad-spread"` and aborts the entire city read even if all active buckets are tightly quoted. Only `spread < 0` (crossed book) is a data error; `spread > 0.50` is a thin/stub book.
* **`scanner/h4_weather_read.py` (lines 116–123): `nws_high` fails if run after ~18:00 local time.**
  ```python
    for p in fc["properties"]["periods"]:
        if p.get("startTime", "")[:10] == date_iso and p.get("isDaytime"):
            return int(p["temperature"])
  ```
  NWS `/forecast` drops today's daytime period once the daytime window ends (18:00 local), leaving only `"Tonight"` (`isDaytime: false`) for `date_iso`. Fine for morning runs, but manual/late runs will always hit `RuntimeError`.
* **`scanner/h4_weather_read.py` (line 129): Hardcoded year `"26"` and locale-dependent month abbreviation.**
  ```python
    date_tag = f"26{local.strftime('%b').upper()}{local.day:02d}"
  ```
  Use `local.strftime('%y')` instead of `"26"`.
* **`scanner/h4_weather_read.py` (lines 34–35, 137–176): Docstring says error rows have "null fields" / "null bias", but error return paths omit `"bias_f"`, `"kalshi_mean_f"`, and `"nws_high_f"` keys rather than setting them to `None`.**
* **`scanner/s17_control_compare.py` (lines 54–75 vs 78–116): Asymmetric quote-quality filters between venues.**
  `pmus_mid` rejects spreads $> 10\text{c}$ and stub books (`bid <= 0 or ask >= 100`), whereas `kalshi_mid` accepts `zero_bid` (`bid_c = 0.0`) and delegates spread filtering to `yes_mid` (which, if it matches `h4_weather_read.leg_mid`, allows spreads up to 50c).
* **`scanner/s17_control_compare.py` (lines 100–109): Scraping `bid_c`/`ask_c` out of `yes_mid`'s formatted `note` string via regex.**
  If `yes_mid` formats dollar prices with `:.2f` in `note`, any sub-cent orderbook prices are silently rounded to integer cents in `bid_c`/`ask_c`.

---

### 3. Cannot Judge from Diff Alone

* **`scanner/h4_weather_read.py` (`CITIES` station coordinates):** As noted in the docstring, `KXHIGHCHI` is mapped to Midway (`KMDW`, `41.7841,-87.7551`) rather than O'Hare (`KORD`) without verifying Kalshi's `rules_primary`. If `KXHIGHCHI` settles on `KORD` (or vice versa), the NWS forecast will be pulled for the wrong station.
* **`h27_control_read.yes_mid` and `pmus_pairs.pmus_bbo` (imported in `s17_control_compare.py`, not in diff):** Cannot verify `yes_mid`'s spread cap, orderbook parsing, or `pmus_bbo`'s price scaling (that returned `bid`/`ask` are already in cents `[0, 100]` rather than dollars `[0, 1]`).
* **Kalshi `CONTROL*` vs PMUS `paccc-*` contract rules:** Cannot verify whether both venues settle on identical definitions of House/Senate control (e.g., 50-50 Senate tiebreaker via VP vs swearing-in date vs election-night projection).

VERDICT: BLOCKER
