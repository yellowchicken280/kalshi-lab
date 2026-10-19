# Code review — h27-s8-round3 (2026-10-19)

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
index 0000000..9474d1d
--- /dev/null
+++ b/scanner/h27_control_read.py
@@ -0,0 +1,123 @@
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
+        # No depth param: full book (<=99 levels/side). A depth-truncated
+        # read risks slicing off the best bids if the API truncates from
+        # the wrong end of the ascending-sorted arrays.
+        ob = get_json(
+            f"https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}/orderbook",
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
+    # Spread guard: a stub or crossed/locked book is not a quote.
+    # 50c here is pathological-only; real legs run ~1-2c.
+    spread = (1 - best_no_bid) - best_bid
+    if not (0 <= spread <= 0.50):
+        return None, f"bad spread (bid {best_bid:.2f} / no-bid {best_no_bid:.2f})", False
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
index 0000000..9b79ffa
--- /dev/null
+++ b/scanner/s8_espn_attribution.py
@@ -0,0 +1,122 @@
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
+    def pdt(ts):
+        try:
+            d = datetime.fromisoformat(norm(ts))
+        except Exception:
+            return None
+        return d if d.tzinfo is not None else d.replace(tzinfo=timezone.utc)
+    # Select, per (game, team), the pre-kickoff snapshot with the LARGEST
+    # |dev_c| (not the latest): the script's job is to explain outlier
+    # prints, and a spike that later converged would otherwise be hidden.
+    peak={}
+    for r in rows:
+        kick=pdt(r.get('commence')); ts=pdt(r.get('ts'))
+        if kick is None or ts is None or ts>=kick: continue
+        if r.get('dev_c') is None: continue
+        key=(r.get('game'), r.get('team'))
+        prev=peak.get(key)
+        if prev is None or abs(r['dev_c']) > abs(prev['dev_c']):
+            peak[key]=r
+    legs=[r for r in peak.values() if abs(r['dev_c']) >= threshold]
+    legs.sort(key=lambda r: -abs(r['dev_c']))
+    OUT.parent.mkdir(exist_ok=True)
+    # dedup: never re-append the same (game, abbr, news_ts) twice
+    seen=set()
+    if OUT.exists():
+        with open(OUT) as fh:
+            for l in fh:
+                try:
+                    d=json.loads(l); seen.add((d['game'],d['abbr'],d['news_ts']))
+                except Exception:
+                    pass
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

**1. BLOCKERs**
None.

**2. MINORs**
* **`scanner/s8_espn_attribution.py` — Unhandled `TypeError` on timezone-naive strings & shadowing `pdt`:**
  ```python
            snap = datetime.fromisoformat(norm(r['ts']))
            kick = datetime.fromisoformat(norm(r.get('commence')))
  ...
                try:
                    pdt = datetime.fromisoformat(norm(pub))
                except Exception:
                    continue
  ...
                if pdt >= snap or pdt >= kick:
  ```
  Earlier in `main()`, you carefully define helper `pdt(ts)` to coerce naive timestamps to UTC (`d if d.tzinfo is not None else d.replace(tzinfo=timezone.utc)`). In the output loop, you bypass `pdt(ts)`, call `datetime.fromisoformat` directly, and shadow the function `pdt` with a local variable. If `clv_snapshots.jsonl` has a naive timestamp (which your earlier helper explicitly guards against) while ESPN returns an aware timestamp (`Z` -> `+00:00`), `pdt >= snap` will raise `TypeError: can't compare offset-naive and offset-aware datetimes` and crash the script. Use your helper function instead of calling `fromisoformat` raw, and rename the loop variable.

* **`scanner/h27_control_read.py` — Floating-point precision on `spread` check:**
  ```python
    spread = (1 - best_no_bid) - best_bid
    if not (0 <= spread <= 0.50):
  ```
  Because `best_no_bid` and `best_bid` are binary floats parsed from decimal strings (e.g. `0.90`, `0.10`), a locked market (`spread == 0` in decimal) or a `0.50` spread can evaluate to `-1e-17` or `0.5000000000000001` in IEEE-754 float arithmetic, falsely triggering the bad-spread rejection. Round `spread` to 4 decimal places before the boundary check (or use `round(1 - best_no_bid - best_bid, 4)`).

* **`scanner/s8_espn_attribution.py` — Missing opponent news attribution:**
  ```python
        for r in legs[:10]:
            ...
            abbr = TEAM3.get(r['team'])
  ```
  In a two-outcome NFL game market, a major injury/news event on Team A directly moves Team B's implied probability. If `r['team']` is Team B, querying ESPN news only for `r['team']` will miss the root-cause article tagged only under the opponent.

**3. Context Missing / Cannot Judge**
* **Kalshi ticker structure (`scanner/h27_control_read.py`):** Cannot verify without live market rules that `RSENATESEATS-27` has exact-seat brackets only for `E50..E57` and that the upper tail is named `A57` (Above 57) with no `E58`+ contracts. If `E58` exists alongside `A58`, `LO_LEGS` would undercount `ladder_lo`.
* **`clv_snapshots.jsonl` schema (`scanner/s8_espn_attribution.py`):** Assuming `dev_c`, `commence`, `ts`, `game`, and `team` match the exact schema and units (cents vs probability points) of the upstream generator.

VERDICT: MINOR
