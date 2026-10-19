# Code review — h27-s8-new-scripts (2026-10-19)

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
diff --git a/scanner/h27_control_read.py b/scanner/h27_control_read.py
new file mode 100644
index 0000000..d99ac90
--- /dev/null
+++ b/scanner/h27_control_read.py
@@ -0,0 +1,78 @@
+#!/usr/bin/env python3
+"""H-027: Kalshi Senate-control market vs the RSENATESEATS-27 ladder's
+implied P(R>=50).
+
+Ladder-implied P(R control) = sum of YES mids of legs E50..E57 + A57
+(the legs are mutually exclusive seat buckets: B45=R<=44, E{k}=exactly k,
+A57=R>=58). Control leg: CONTROLS-2026-R (YES mid when two-sided).
+
+Appends one row per run to results/h27_control_reads.jsonl.
+Free (Kalshi API only).
+"""
+import json, sys, urllib.request
+from datetime import datetime, timezone
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parent
+OUT = ROOT / "results" / "h27_control_reads.jsonl"
+
+R_LEGS = [f"RSENATESEATS-27-E{k}" for k in range(50, 58)] + ["RSENATESEATS-27-A57"]
+CONTROL = "CONTROLS-2026-R"
+
+
+def get_json(url, timeout=30):
+    req = urllib.request.Request(url, headers={"User-Agent": "kalshi-lab/1.0"})
+    return json.load(urllib.request.urlopen(req, timeout=timeout))
+
+
+def yes_mid(ticker):
+    try:
+        ob = get_json(
+            f"https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}/orderbook?depth=10",
+            timeout=30,
+        )
+    except Exception as e:
+        return None, f"fetch error: {e}"
+    # Kalshi v2 orderbook arrays are sorted ASCENDING by price; dollar strings
+    fp = ob.get("orderbook_fp") or {}
+    yes = [(float(p), float(c)) for p, c in (fp.get("yes_dollars") or [])]
+    no = [(float(p), float(c)) for p, c in (fp.get("no_dollars") or [])]
+    yes = [(p, c) for p, c in yes if c > 0]
+    no = [(p, c) for p, c in no if c > 0]
+    if not yes:
+        return None, "no YES levels"
+    best_bid = max(p for p, _ in yes)
+    if not no:
+        return None, "no NO levels (one-sided book)"
+    best_no_bid = max(p for p, _ in no)
+    # YES ask ~= 1 - NO bid  =>  mid = (YES bid + (1 - NO bid)) / 2
+    mid = (best_bid + (1 - best_no_bid)) / 2
+    return round(mid * 100, 2), f"bid {best_bid:.2f} / no-bid {best_no_bid:.2f}"
+
+
+def main():
+    ts = datetime.now(timezone.utc).isoformat()
+    leg_mids = {}
+    for t in R_LEGS:
+        m, note = yes_mid(t)
+        leg_mids[t] = m
+        print(f"{t}: mid={m} ({note})")
+    quoted = {t: m for t, m in leg_mids.items() if m is not None}
+    ladder_p = round(sum(quoted.values()), 2) if quoted else None
+    cm, cnote = yes_mid(CONTROL)
+    print(f"{CONTROL}: mid={cm} ({cnote})")
+    dev = round(cm - ladder_p, 2) if (cm is not None and ladder_p is not None) else None
+    print(f"ladder-implied P(R>=50)={ladder_p}  control mid={cm}  dev={dev}")
+    OUT.parent.mkdir(exist_ok=True)
+    with open(OUT, "a") as f:
+        f.write(json.dumps({
+            "ts": ts, "leg_mids": leg_mids,
+            "ladder_implied_R50": ladder_p,
+            "control_R_mid": cm, "control_note": cnote,
+            "dev_c": dev,
+        }) + "\n")
+    print(f"appended {OUT}")
+
+
+if __name__ == "__main__":
+    main()
diff --git a/scanner/s8_espn_attribution.py b/scanner/s8_espn_attribution.py
new file mode 100644
index 0000000..cf2992f
--- /dev/null
+++ b/scanner/s8_espn_attribution.py
@@ -0,0 +1,91 @@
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
+def main(threshold=1.2):
+    rows=[json.loads(l) for l in open(ROOT/'results'/'clv_snapshots.jsonl')]
+    latest={}
+    for r in rows:
+        kick=r.get('commence'); ts=r.get('ts')
+        if not kick or not ts or ts>=kick: continue
+        key=(r.get('game'), r.get('team'))
+        if latest.get(key,{}).get('ts','') < ts: latest[key]=r
+    legs=[r for r in latest.values()
+          if r.get('dev_c') is not None and abs(r['dev_c']) >= threshold]
+    legs.sort(key=lambda r: -abs(r['dev_c']))
+    OUT.parent.mkdir(exist_ok=True)
+    n_out=0
+    seen=set()
+    with open(OUT,'a') as f:
+        for r in legs[:10]:
+            snap = datetime.fromisoformat(r['ts'].replace('Z','+00:00'))
+            for team_name in (r['team'],):
+                abbr = TEAM3.get(team_name)
+                if not abbr: continue
+                pair=(r['game'],abbr)
+                if pair in seen: continue
+                seen.add(pair)
+                try:
+                    arts = team_news(abbr)
+                except Exception as e:
+                    print(f"news fetch failed for {abbr}: {e}", file=sys.stderr)
+                    continue
+                for a in arts:
+                    pub = a.get('published')
+                    try:
+                        pdt = datetime.fromisoformat((pub or '').replace('Z','+00:00'))
+                    except Exception:
+                        continue
+                    dt_hours = (snap - pdt).total_seconds()/3600
+                    if -6 <= dt_hours <= 72:  # news up to 72h before the snapshot
+                        f.write(json.dumps({
+                            'game': r['game'], 'team': team_name, 'abbr': abbr,
+                            'dev_c': round(r['dev_c'],2),
+                            'consensus_p': r.get('consensus_p'),
+                            'snapshot_ts': r['ts'][:16],
+                            'news_ts': pub, 'hours_before_snap': round(dt_hours,1),
+                            'headline': a.get('headline',''),
+                            'type': a.get('type',''),
+                        })+'\n')
+                        n_out+=1
+    print(f"wrote {n_out} attribution rows to {OUT}")
+
+if __name__ == '__main__':
+    main()

```


## Review

### 1. BLOCKERs

* **`scanner/h27_control_read.py` — Silent partial sum when any ladder leg is one-sided or fails to fetch:**
  ```python
  quoted = {t: m for t, m in leg_mids.items() if m is not None}
  ladder_p = round(sum(quoted.values()), 2) if quoted else None
  cm, cnote = yes_mid(CONTROL)
  print(f"{CONTROL}: mid={cm} ({cnote})")
  dev = round(cm - ladder_p, 2) if (cm is not None and ladder_p is not None) else None
  ```
  If any of the 9 legs in `R_LEGS` fails to fetch or has a one-sided book (`yes_mid` returns `None`), `quoted` silently drops that leg (treating its probability as 0) and still computes `ladder_p` and `dev_c`. If an active leg like `E51` or `E52` has a transient API failure or one-sided book, `ladder_implied_R50` and `dev_c` will be silently corrupted by tens of cents. Require `len(quoted) == len(R_LEGS)` before computing `ladder_p` / `dev` (and for deep tail buckets like `E57`/`A57` where `yes` may legitimately have no bids while `no` is bid at $0.99, decide explicitly whether empty `yes` should be treated as a $0.00 bid rather than `None`).

* **`scanner/s8_espn_attribution.py` — Lookahead bias / in-game and post-game news matched to pre-kickoff snapshots:**
  ```python
  dt_hours = (snap - pdt).total_seconds()/3600
  if -6 <= dt_hours <= 72:  # news up to 72h before the snapshot
  ```
  `latest` selects the final pre-kickoff snapshot (`ts < kick`), which is typically shortly before kickoff. Allowing `dt_hours` down to `-6` matches articles published up to 6 hours *after* `snap`—which spans the entire ~3.5-hour NFL game and post-game recaps (`pdt >= kick`). In-game injuries, scores, and game recaps will be falsely attributed as explaining pre-kickoff CLV outliers. At minimum, filter out articles with `pdt >= kick` (and if testing whether news caused `snap`, require `dt_hours >= 0`).

### 2. MINORs

* **`scanner/s8_espn_attribution.py` (line 56) — Append mode duplicates rows on re-run:**
  `with open(OUT,'a') as f:` in a batch script reading all of `clv_snapshots.jsonl` will append duplicate attribution rows every time the script is executed.
* **`scanner/s8_espn_attribution.py` (line 59) — Opponent news ignored:**
  `for team_name in (r['team'],):` only fetches news for `r['team']`. In a two-team market, news on the opponent (e.g., opposing QB ruled out) directly causes the deviation on `r['team']`.
* **`scanner/s8_espn_attribution.py` (lines 46–48) — Raw string comparison on ISO timestamps:**
  `ts >= kick` and `latest.get(key,{}).get('ts','') < ts` compare timestamps lexicographically as strings, whereas line 58 normalizes `.replace('Z','+00:00')`. Mixing `'Z'` and `'+00:00'` or differing fractional-second precision can misorder timestamps.
* **`scanner/s8_espn_attribution.py` (line 39) — Unbounded lookback vs. 50-article cap:**
  `.../nfl/news?limit=50&team={tid}` returns only the 50 most recent articles at execution time. If `clv_snapshots.jsonl` contains older snapshots, the 50-article feed will not reach back to `[snap - 72h, snap]`, silently producing zero attributions.
* **`scanner/s8_espn_attribution.py` (lines 45–50) — Earlier intra-week outlier prints overwritten:**
  Taking only the latest pre-kickoff snapshot per `(game, team)` before filtering by `abs(r['dev_c']) >= threshold` ignores earlier snapshots that had large `|dev_c|` which subsequently reverted before kickoff.

### 3. Missing Context

* **Kalshi contract rules for `RSENATESEATS-27-*` vs `CONTROLS-2026-R`:** Cannot verify from the diff whether independent senators (e.g., Sanders, King) are defined identically in the seat-count ladder vs. the Senate control contract.
* **`results/clv_snapshots.jsonl` schema:** Cannot verify whether `ts` and `commence` are guaranteed to share identical ISO-8601 formatting/timezones.

VERDICT: BLOCKER
