# Code review — s17-control-compare-v3 (2026-10-20)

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
diff --git a/scanner/s17_control_compare.py b/scanner/s17_control_compare.py
new file mode 100644
index 0000000..b3d9b86
--- /dev/null
+++ b/scanner/s17_control_compare.py
@@ -0,0 +1,138 @@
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
+    bid_c = ask_c = None
+    m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
+    if m:
+        bid_c = round(float(m.group(1)) * 100, 2)
+        ask_c = round((1 - float(m.group(2))) * 100, 2)
+    elif "zero YES bid" in note:
+        m2 = re.search(r"no-bid ([\d.]+)", note)
+        bid_c = 0.0
+        if m2:
+            ask_c = round((1 - float(m2.group(1))) * 100, 2)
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

1. **Asymmetric stub/wide-book filtering on the `zero_bid` path (`s17_control_compare.py:87-103`)**
   ```python
       mid, note, zero_bid = yes_mid(ticker)
   ...
       elif "zero YES bid" in note:
           m2 = re.search(r"no-bid ([\d.]+)", note)
           bid_c = 0.0
   ```
   - `pmus_mid` strictly rejects one-sided/stub books (`if bid <= 0 or ask >= 100: return None, ...`) and wide spreads (`> 10c`).
   - `kalshi_mid` explicitly has a `zero_bid` (`bid_c = 0.0`) path and passes `mid` straight through. For midterm control markets (trading ~15c–85c), a `0c` YES bid means there is no bid side (and spread is >10c). If `yes_mid` returns a non-`None` `mid` on the `zero_bid` path, `dev_kalshi_minus_pmus_c` will silently compute a bogus cross-venue deviation against a stub Kalshi book.
   - Additionally, line 92 appends `" [zero-YES-bid path]"` (hyphenated) when `zero_bid` is truthy, but line 98 branches on `elif "zero YES bid" in note:` (space-separated) instead of `elif zero_bid:`. If `yes_mid`'s raw note does not contain the exact substring `"zero YES bid"`, `bid_c` and `ask_c` will silently stay `None`.

2. **Regex-parsing prices out of a human-readable `note` string (`s17_control_compare.py:94-102`)**
   ```python
       m = re.search(r"bid ([\d.]+) / no-bid ([\d.]+)", note)
       if m:
           bid_c = round(float(m.group(1)) * 100, 2)
           ask_c = round((1 - float(m.group(2))) * 100, 2)
   ```
   - `bid` and `no-bid` in `note` are in dollars (`0.00–1.00`, hence `* 100`), whereas `mid` from `yes_mid` is assumed to already be in cents (`0–100`). If `yes_mid` returns `mid` in dollars (matching its `note`), `km - pm` on line 129 subtracts cents from dollars.
   - Because `r"bid ([\d.]+)"` is not anchored or word-bounded, it will also match `"no-bid 0.10"` if the note format ever omits the YES bid first.

---

### 2. MINORs

1. **Executable quotes (`bid_c`, `ask_c`) discarded on wide spreads (`s17_control_compare.py:72-73`)**
   ```python
           if round(ask - bid, 2) > 10:
               return None, None, None, f"wide spread {round(ask-bid,2)}c: bid {bid} / ask {ask}"
   ```
   The docstring states this script feeds T-001 ("Senate cross-venue check with executable quotes"), yet `pmus_mid` wipes out `bid` and `ask` (returning `None, None`) whenever the spread exceeds 10c instead of returning `(None, bid, ask, note)`. (Meanwhile, `kalshi_mid` populates `bid_c`/`ask_c` whenever the regex matches `note`, even if `mid` is `None`.)

2. **Unnecessary sleep after final failed attempt in `pmus_mid` (`s17_control_compare.py:61-64`)**
   ```python
           except Exception as e:
               note = f"fetch error attempt {i+1}: {type(e).__name__}"
               time.sleep(3 * (i + 1))
               continue
   ```
   Sleeps 12s on the final iteration (`i == attempts - 1`) before returning, skewing both the next leg's sampling time and `ts_leg` (which is recorded after `pmus_mid` returns).

---

### 3. Missing Context (Cannot Judge from Diff Alone)

1. **`h27_control_read.yes_mid(ticker)` implementation**:
   - Whether `mid` is returned in cents (`0–100`) or dollars (`0–1`).
   - What `mid` value is returned when `zero_bid=True` or when the Kalshi spread is wide (>10c) / crossed / stubbed.
   - Exact format of `note` across all return paths of `yes_mid`.
2. **`pmus_pairs.pmus_bbo(slug)` implementation**:
   - Whether it actually returns cents (`0–100`) vs probabilities (`0–1`), and whether transient gateway failures raise an exception (triggering the retry loop in `pmus_mid`) or return `(None, None)` (which `pmus_mid` treats as an empty book on attempt 1 without retrying).

VERDICT: BLOCKER
