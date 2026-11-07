# Code review — clv-jac-was-alias (2026-11-07)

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
diff --git a/scanner/clv_tracker.py b/scanner/clv_tracker.py
index 5a2847b..1aab5bf 100644
--- a/scanner/clv_tracker.py
+++ b/scanner/clv_tracker.py
@@ -78,6 +78,9 @@ TEAMS = {
     "TEN": "Tennessee Titans", "WSH": "Washington Commanders",
 }
 
+# Kalshi leg-code variants that differ from the Odds API / TEAMS keys.
+KALSHI_CODE_ALIASES = {"JAC": "JAX", "WAS": "WSH"}
+
 # College codes (subset, extended as needed)
 CFB_TEAMS = {
     "MIA": "Miami Hurricanes", "CLEM": "Clemson Tigers",
@@ -150,6 +153,12 @@ def kalshi_legs(series="KXNFLGAME", teams=TEAMS):
     """All legs of a game series -> {game_key: {team_code: ticker}}.
 
     game_key = '26OCT01PITCLE' (date+away+home as Kalshi codes it).
+    Kalshi codes Jacksonville JAC / Washington WAS; the Odds API (and
+    TEAMS) use JAX / WSH, so leg codes are normalized to the TEAMS keys
+    on intake (2026-11-05 lesson: JAX@BAL and LAR@WSH were silently
+    dropped from snapshots because JAC/WAS missed the TEAMS lookup).
+    The ticker value stays the real Kalshi ticker; only the dict key
+    is normalized.
     """
     out = {}
     cursor = None
@@ -163,6 +172,7 @@ def kalshi_legs(series="KXNFLGAME", teams=TEAMS):
             if len(parts) != 3 or m.get("status") not in ("active", "open"):
                 continue
             game_key, leg = parts[1], parts[2]
+            leg = KALSHI_CODE_ALIASES.get(leg, leg)
             if leg not in teams:
                 continue
             out.setdefault(game_key, {})[leg] = m["ticker"]

```


## Review

### 1. BLOCKERs

None confirmed from the diff alone, though see the `CFB_TEAMS` and `game_key` risks under section 3.

### 2. MINORs

- **Unconditional NFL aliasing in a function parameterized by `teams` (`scanner/clv_tracker.py:153, 175`):**
  ```python
  def kalshi_legs(series="KXNFLGAME", teams=TEAMS):
      ...
              leg = KALSHI_CODE_ALIASES.get(leg, leg)
  ```
  `kalshi_legs` accepts `teams` (presumably `CFB_TEAMS` for college series). Applying `KALSHI_CODE_ALIASES` (`"WAS" -> "WSH"`, `"JAC" -> "JAX"`) unconditionally will also rewrite college leg codes—where `WAS` (Washington Huskies) and `WSH` (Washington State Cougars) are distinct programs. Gate the alias on `teams is TEAMS` (or pass aliases per league) if `kalshi_legs` is called for CFB.

### 2b. PONYTAIL pass

- **`KALSHI_CODE_ALIASES` indirection (`scanner/clv_tracker.py:82, 175`):**
  If `TEAMS` in this module is only mapping 3-letter codes to full Odds API names (`"Jacksonville Jaguars"`, `"Washington Commanders"`), `KALSHI_CODE_ALIASES` and the extra lookup in `kalshi_legs` shouldn't exist—either key `TEAMS` by Kalshi's actual codes (`"JAC"`, `"WAS"`) or include both keys in `TEAMS` if downstream only resolves `TEAMS[leg]` to a full name. (If downstream keys records by the 3-letter code itself and requires canonical `"JAX"`/`"WSH"`, keep the normalization.)

### 3. Cannot judge from the diff alone

- **Downstream use of `game_key`:** `game_key` (`parts[1]`, e.g. `26NOV05JACBAL`) still contains the raw Kalshi code `JAC`/`WAS`, while the inner dict keys are normalized to `JAX`/`WSH`. If any caller parses `game_key` to identify away/home codes and indexes into `out[game_key]` or `TEAMS`, it will fail on `JAC`/`WAS`.
- **Contents of `CFB_TEAMS` and callers of `kalshi_legs`:** Whether `kalshi_legs` is called with `teams=CFB_TEAMS` and whether `CFB_TEAMS` contains `WAS`, `WSH`, `JAC`, or `JAX` (which would turn the unconditional alias into a BLOCKER).
- **Other readers of `TEAMS`:** Whether external callers or persisted snapshot schemas depend on the 3-letter keys `JAX`/`WSH` rather than the full team name values.

VERDICT: MINOR
