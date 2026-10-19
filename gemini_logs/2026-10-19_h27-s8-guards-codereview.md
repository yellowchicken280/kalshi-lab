# Code review — h27-s8-guards (2026-10-19)

- model: gemini-4-argon
- thinking: low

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
diff --git a/scanner/h27_control_read.py b/scanner/h27_control_read.py
new file mode 100644
index 0000000..5cc1805
--- /dev/null
+++ b/scanner/h27_control_read.py
@@ -0,0 +1,119 @@
+#!/usr/bin/env python3
+"""H-027: Kalshi Senate-control market vs the RSENATESEATS-27 ladder.
+
+Mechanical parity with the VP-tiebreak handled as an interval:
+  P(R control) = P(R seats >= 51) + P(R seats = 50) * P(R VP | 50-50)
+so the ladder implies an interval, not a point:
+  ladder_lo = sum YES mids(E51..E57) + mid(A57)          [= P(R>=51)]
+  ladder_hi = ladder_lo + mid(E50)                        [= P(R>=50)]
+The CONTROLS-2026-R mid should sit inside [ladder_lo, ladder_hi].
+Metric: signed interval violation (positive = control above the band,
+negative = control below the band).
+
+Fail-loud rules (Argon BLOCKER fix 2026-10-19): every leg must resolve
+to a mid or an explicit zero-bid; any fetch error or doubly-empty book
+voids the day's ladder read (ladder values None) instead of silently
+dropping the leg. Deep-OTM legs with an empty YES side but a quoted NO
+side are treated as YES bid 0.00 (explicit, flagged in zero_bid_legs).
+
+Appends one row per run to results/h27_control_reads.jsonl.
+Free (Kalshi API only).
+"""
+import json, urllib.request
+from datetime import datetime, timezone
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT / "results" / "h27_control_reads.jsonl"
+
+LO_LEGS = [f"RSENATESEATS-27-E{k}" for k in range(51, 58)] + ["RSENATESEATS-27-A57"]
+E50 = "RSENATESEATS-27-E50"
+CONTROL = "CONTROLS-2026-R"
+
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+
+def yes_mid(ticker):
+    """Return (mid_cents|None, note, zero_bid_flag)."""
+    try:
+        ob = get_json(
+            f"https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}/orderbook?depth=10",
+            timeout=30,
+        )
+    except Exception as e:
+        return None, f"fetch error: {e}", False
+    # Kalshi v2 orderbook arrays are sorted ASCENDING by price; dollar strings
+    fp = ob.get("orderbook_fp") or {}
+    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or []) if float(c) > 0]
+    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or []) if float(c) > 0]
+    if not yes and not no:
+        return None, "empty book both sides", False
+    if not yes:
+        # Deep OTM: nobody bids YES, but the NO side is quoted -> YES ~ 0.
+        # Require a TIGHT no-bid (>= 0.90): a stub no-bid like 0.01 would
+        # otherwise fake a 49.5c mid. Anything looser is an illiquid
+        # book, not a priced zero.
+        best_no_bid = max(p for p, _ in no)
+        if best_no_bid < 0.90:
+            return None, f"no YES levels and stub no-bid {best_no_bid:.2f}", False
+        mid = (0.0 + (1 - best_no_bid)) / 2
+        return round(mid * 100, 2), f"zero YES bid / no-bid {best_no_bid:.2f}", True
+    best_bid = max(p for p, _ in yes)
+    if not no:
+        return None, "no NO levels (one-sided book)", False
+    best_no_bid = max(p for p, _ in no)
+    # Spread guard: a stub book (e.g. bid 0.01 / no-bid 0.01 -> mid 50c)
+    # is not a quote. 50c here is pathological-only; real legs run ~1-2c.
+    if (1 - best_no_bid) - best_bid > 0.50:
+        return None, f"spread too wide (bid {best_bid:.2f} / no-bid {best_no_bid:.2f})", False
+    # YES ask ~= 1 - NO bid  =>  mid = (YES bid + (1 - NO bid)) / 2
+    mid = (best_bid + (1 - best_no_bid)) / 2
+    return round(mid * 100, 2), f"bid {best_bid:.2f} / no-bid {best_no_bid:.2f}", False
+
+
+def main():
+    ts = datetime.now(timezone.utc).isoformat()
+    leg_mids, notes, zero_bid = {}, {}, []
+    missing = []
+    for t in LO_LEGS + [E50]:
+        m, note, zb = yes_mid(t)
+        leg_mids[t] = m
+        notes[t] = note
+        if zb:
+            zero_bid.append(t)
+        if m is None:
+            missing.append(t)
+        print(f"{t}: mid={m} ({note})")
+    cm, cnote, czb = yes_mid(CONTROL)
+    print(f"{CONTROL}: mid={cm} ({cnote})")
+
+    row = {"ts": ts, "leg_mids": leg_mids, "leg_notes": notes,
+           "zero_bid_legs": zero_bid, "control_R_mid": cm,
+           "control_note": cnote, "control_zero_bid": czb,
+           "ladder_lo": None, "ladder_hi": None,
+           "violation_c": None}
+    if not missing and cm is not None:
+        lo = round(sum(leg_mids[t] for t in LO_LEGS), 2)
+        hi = round(lo + leg_mids[E50], 2)
+        if cm > hi:
+            viol = round(cm - hi, 2)
+        elif cm < lo:
+            viol = round(cm - lo, 2)  # negative: control below the band
+        else:
+            viol = 0.0
+        row.update(ladder_lo=lo, ladder_hi=hi, violation_c=viol)
+        print(f"ladder interval [{lo}, {hi}]  control {cm}  violation {viol}")
+    else:
+        print(f"VOID day: missing legs {missing}; control quotable: {cm is not None}")
+
+    OUT.parent.mkdir(exist_ok=True)
+    with open(OUT, "a") as f:
+        f.write(json.dumps(row) + "\n")
+    print(f"appended {OUT}")
+
+
+if __name__ == "__main__":
+    main()
diff --git a/scanner/s8_espn_attribution.py b/scanner/s8_espn_attribution.py
new file mode 100644
index 0000000..ebc1399
--- /dev/null
+++ b/scanner/s8_espn_attribution.py
@@ -0,0 +1,110 @@
+#!/usr/bin/env python3
+"""S-008: match ESPN team-news timestamps to the largest |dev| prints in
+clv_snapshots.jsonl (Week 6-7 NFL), checking whether news explains outliers.
+
+ESPN injuries endpoint (site.api.espn.com .../teams/{id}/injuries) returns {}
+as of 2026-10-19 -- the team-filtered NEWS feed is the working leg.
+Keyless, ~1 request per team.
+"""
+import json, sys, urllib.request
+from datetime import datetime, timezone, timedelta
+from pathlib import Path
+
+TEAM_ID = {  # ESPN team ids
+ 'ARI':22,'ATL':1,'BAL':33,'BUF':2,'CAR':29,'CHI':3,'CIN':4,'CLE':5,'DAL':6,
+ 'DEN':7,'DET':8,'GB':9,'HOU':34,'IND':11,'JAX':30,'KC':12,'LV':13,'LAC':24,
+ 'LAR':14,'MIA':15,'MIN':16,'NE':17,'NO':18,'NYG':19,'NYJ':20,'PHI':21,
+ 'PIT':23,'SF':25,'SEA':26,'TB':27,'TEN':10,'WAS':28}
+TEAM3 = {'Arizona Cardinals':'ARI','Atlanta Falcons':'ATL','Baltimore Ravens':'BAL',
+ 'Buffalo Bills':'BUF','Carolina Panthers':'CAR','Chicago Bears':'CHI',
+ 'Cincinnati Bengals':'CIN','Cleveland Browns':'CLE','Dallas Cowboys':'DAL',
+ 'Denver Broncos':'DEN','Detroit Lions':'DET','Green Bay Packers':'GB',
+ 'Houston Texans':'HOU','Indianapolis Colts':'IND','Jacksonville Jaguars':'JAX',
+ 'Kansas City Chiefs':'KC','Las Vegas Raiders':'LV','Los Angeles Chargers':'LAC',
+ 'Los Angeles Rams':'LAR','Miami Dolphins':'MIA','Minnesota Vikings':'MIN',
+ 'New England Patriots':'NE','New Orleans Saints':'NO','New York Giants':'NYG',
+ 'New York Jets':'NYJ','Philadelphia Eagles':'PHI','Pittsburgh Steelers':'PIT',
+ 'San Francisco 49ers':'SF','Seattle Seahawks':'SEA','Tampa Bay Buccaneers':'TB',
+ 'Tennessee Titans':'TEN','Washington Commanders':'WAS'}
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT/'results'/'s8_espn_attribution.jsonl'
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={'User-Agent':'kalshi-lab/1.0'})
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+def team_news(abbr, limit=50):
+    tid = TEAM_ID[abbr]
+    d = get_json(f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/news?limit={limit}&team={tid}")
+    return d.get('articles', [])
+
+def norm(ts):
+    return (ts or '').replace('Z', '+00:00')
+
+
+def main(threshold=1.2):
+    with open(ROOT/'results'/'clv_snapshots.jsonl') as fh:
+        rows=[json.loads(l) for l in fh]
+    latest={}
+    for r in rows:
+        kick=norm(r.get('commence')); ts=norm(r.get('ts'))
+        if not kick or not ts or ts>=kick: continue
+        key=(r.get('game'), r.get('team'))
+        if latest.get(key,{}).get('ts','') < r.get('ts',''): latest[key]=r
+    legs=[r for r in latest.values()
+          if r.get('dev_c') is not None and abs(r['dev_c']) >= threshold]
+    legs.sort(key=lambda r: -abs(r['dev_c']))
+    OUT.parent.mkdir(exist_ok=True)
+    # dedup: never re-append the same (game, abbr, news_ts) twice
+    seen=set()
+    if OUT.exists():
+        for l in open(OUT):
+            try:
+                d=json.loads(l); seen.add((d['game'],d['abbr'],d['news_ts']))
+            except Exception:
+                pass
+    n_out=0; n_skip=0
+    with open(OUT,'a') as f:
+        for r in legs[:10]:
+            snap = datetime.fromisoformat(norm(r['ts']))
+            kick = datetime.fromisoformat(norm(r.get('commence')))
+            abbr = TEAM3.get(r['team'])
+            if not abbr: continue
+            try:
+                arts = team_news(abbr)
+            except Exception as e:
+                print(f"news fetch failed for {abbr}: {e}", file=sys.stderr)
+                continue
+            for a in arts:
+                pub = a.get('published')
+                try:
+                    pdt = datetime.fromisoformat(norm(pub))
+                except Exception:
+                    continue
+                # LOOKAHEAD GUARD (Argon BLOCKER fix 2026-10-19): the article
+                # must predate BOTH the snapshot and the kickoff -- in-game
+                # and post-game news cannot explain a pre-kickoff print.
+                if pdt >= snap or pdt >= kick:
+                    continue
+                dt_hours = (snap - pdt).total_seconds()/3600
+                if dt_hours > 72:
+                    continue
+                key3=(r['game'],abbr,pub)
+                if key3 in seen:
+                    n_skip+=1; continue
+                seen.add(key3)
+                f.write(json.dumps({
+                    'game': r['game'], 'team': r['team'], 'abbr': abbr,
+                    'dev_c': round(r['dev_c'],2),
+                    'consensus_p': r.get('consensus_p'),
+                    'snapshot_ts': r['ts'][:16],
+                    'news_ts': pub, 'hours_before_snap': round(dt_hours,1),
+                    'headline': a.get('headline',''),
+                    'type': a.get('type',''),
+                })+'\n')
+                n_out+=1
+    print(f"wrote {n_out} new attribution rows to {OUT} ({n_skip} dupes skipped)")
+
+if __name__ == '__main__':
+    main()

```


## Review

### 1. BLOCKERs

**Lexicographical string comparison on timestamps breaks when mixing `'Z'` and `'+00:00'` (`scanner/s8_espn_attribution.py`)**
```python
        kick=norm(r.get('commence')); ts=norm(r.get('ts'))
        if not kick or not ts or ts>=kick: continue
        key=(r.get('game'), r.get('team'))
        if latest.get(key,{}).get('ts','') < r.get('ts',''): latest[key]=r
```
Two bugs here:
1. `norm()` only replaces `'Z'` with `'+00:00'`, it does not parse or normalize fractional seconds or non-UTC offsets. If `commence` is `"2026-10-19T17:00:00+00:00"` (from an API using `Z`) and `ts` is `"2026-10-19T16:59:59.123456+00:00"`, string comparison works, *unless* one timestamp has fractional seconds and the other does not at the exact same second (e.g., `"2026-10-19T17:00:00.000000+00:00" > "2026-10-19T17:00:00+00:00"` because `'.' > '+'` in ASCII). More importantly, `latest` compares raw `r.get('ts', '')` without `norm()`, so if `clv_snapshots.jsonl` mixes `'Z'` and `'+00:00'` across runs, `'Z' > '+'` in ASCII causes any `'Z'` timestamp to beat any `'+00:00'` timestamp regardless of actual time.
2. Parse both `commence` and `ts` with `datetime.fromisoformat(norm(...))` up front and compare `datetime` objects, not strings.

**Crossed / stale orderbook not guarded (`scanner/h27_control_read.py`)**
```python
    if (1 - best_no_bid) - best_bid > 0.50:
        return None, f"spread too wide (bid {best_bid:.2f} / no-bid {best_no_bid:.2f})", False
```
If the API returns a crossed or locked book (or negative spread due to stale snapshot / self-trade prevention quirks where `best_bid > 1 - best_no_bid`), `(1 - best_no_bid) - best_bid` is negative, which passes `< 0.50`. Check `not (0 <= (1 - best_no_bid) - best_bid <= 0.50)`.

---

### 2. MINORs

**Rounding each leg mid before summing accumulates up to `8 * 0.005 = 0.04c` rounding drift (`scanner/h27_control_read.py`)**
```python
        return round(mid * 100, 2), ...
...
        lo = round(sum(leg_mids[t] for t in LO_LEGS), 2)
```
In binary Kalshi markets where prices are in integer cents (or sub-pennies), `mid * 100` is exact to `0.5c` (or `0.05c`), so `round(..., 2)` happens to be lossless on standard tick sizes. However, if Kalshi sub-penny pricing produces more decimals, rounding before summing introduces drift across the 8 `LO_LEGS`.

**Pre-snap latest filter vs. max-|dev_c| mismatch (`scanner/s8_espn_attribution.py`)**
```python
"""S-008: match ESPN team-news timestamps to the largest |dev| prints in
clv_snapshots.jsonl (Week 6-7 NFL), checking whether news explains outliers.
```
```python
        if latest.get(key,{}).get('ts','') < r.get('ts',''): latest[key]=r
    legs=[r for r in latest.values()
          if r.get('dev_c') is not None and abs(r['dev_c']) >= threshold]
```
The docstring says "largest `|dev|` prints in `clv_snapshots.jsonl`", but the code only inspects the *final* pre-kickoff snapshot per `(game, team)` (`latest`), ignoring earlier snapshots for the same game that may have had a much larger `|dev_c|` outlier at the time news broke.

**Unclosed file handle (`scanner/s8_espn_attribution.py`)**
```python
    if OUT.exists():
        for l in open(OUT):
```
Use `with open(OUT) as ...:` so the file descriptor is deterministically closed before opening `OUT` for append on line 68.

---

### 3. Cannot Judge from Diff Alone

- **Exhaustiveness of `RSENATESEATS-27` strike ladder (`scanner/h27_control_read.py`):** Whether `E50..E57` + `A57` are the complete, exact tickers and mutually exclusive / collectively exhaustive partitions of `>= 50` Republican seats on Kalshi for the 2026 cycle.
- **Schema of `clv_snapshots.jsonl` (`scanner/s8_espn_attribution.py`):** Whether `ts` and `commence` are guaranteed to be UTC ISO-8601 strings and whether `team` always matches the full names in `TEAM3`.

VERDICT: BLOCKER
