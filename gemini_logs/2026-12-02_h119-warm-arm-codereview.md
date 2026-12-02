# Code review — h119-warm-arm (2026-12-02)

- model: gemini-4-hydrogen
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
diff --git a/gemini_logs/gemini_spend.json b/gemini_logs/gemini_spend.json
index 71934d0..c53c626 100644
--- a/gemini_logs/gemini_spend.json
+++ b/gemini_logs/gemini_spend.json
@@ -1,10 +1,10 @@
 {
   "month": "2026-12",
-  "estimated_spend_usd": 0.748544,
-  "gemini_calls": 6,
+  "estimated_spend_usd": 0.988341,
+  "gemini_calls": 9,
   "fallback_calls": 0,
   "fallback_calls_402": 0,
   "fallback_calls_budget": 0,
   "note": "Estimated from token counts x model rates; not a billing read.",
-  "updated_at": "2026-12-01T17:21:29+00:00"
+  "updated_at": "2026-12-02T17:54:35+00:00"
 }
\ No newline at end of file
diff --git a/scanner/catalysts.md b/scanner/catalysts.md
index 32de4ad..c5bb16e 100644
--- a/scanner/catalysts.md
+++ b/scanner/catalysts.md
@@ -7,7 +7,8 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 
 ## Sports (auto)
 
-`catalysts.py` ran Dec 1 (curl pull — the script still fails on urllib IncompleteRead, no curl fallback): 14 upcoming NFL events — KC@LAR Fri Dec 4 01:15Z; Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, MIA@DEN, GB@NO, LAC@TB, SF@NYG, WAS@TEN 18:00Z; PHI@ARI 21:05Z; BUF@NE, CAR@MIN 21:25Z); HOU@PIT Mon Dec 7 01:20Z; DAL@SEA Tue Dec 8 01:15Z. CAR@TB (Dec 1 01:15Z) kicked off and dropped as past. All three Nov 27 FLAG games (MIA@DEN, SF@NYG, HOU@PIT) confirmed present.
+`catalysts.py` ran Dec 2 (curl pull — the script still fails on urllib IncompleteRead, no curl fallback): 29 upcoming NFL events — KC@LAR Fri Dec 4 01:15Z; Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, GB@NO, LAC@TB, SF@NYG, WAS@TEN 18:00Z; PHI@ARI 21:05Z; BUF@NE, CAR@MIN 21:25Z); HOU@PIT Mon Dec 7 01:20Z; DAL@SEA Tue Dec 8 01:15Z.
+  UPDATE 2026-12-02: ZQ benchmark FRESH Dec 1 close (fedwatch_fallback.py 16:47Z): Dec hike 88.6% (was 94.3%), hold 0.0%, >25bp 11.4%; Jan buckets 29.6/62.8/7.6, Mar 8.4/39.0/47.2/5.4; E-based Jan fair 66.6%, Mar fair 71.6%, implied Jan-Mar spread −5.0c. Kalshi legs repriced on it: Dec H25 93.5c (−1.0c), Jan H25 63.5c (+9.0c), Mar H25 61.5c (+10.0c) — H-096 gap narrowed to −3.1pp, H-112 spread 2.0c vs implied −5.0c (gap +7.0c — the ZQ did the moving, H-096's pattern). H-088 PRE-ARM BAR MET: Dec 2 read mu 0.08%, sigma 0.16, dev −0.3282pp vs Dec nowcast 0.4082% (stable, −0.6bp) — same direction as Dec 1, ≥0.03pp; T0.2 26/27 (was 13/14 — the ladder moved toward the nowcast). T-019 DRAFTED (Dec CPI center-leg fade, buy T0.2 YES at 27c, corrected fair 83.9c strict-greater threshold, net edge +54.9c; bayes_arm PROBATIONARY_ARM=true, posterior mean +1.86c, P=0.736 — narrowly; sigma-32c sensitivity FAILS at P=0.564); gate_check pre-redteam 4/6 (bayes + catalyst fixed, red-team N/A); Neon red-team pending. CORRECTION (T-019 draft): the Dec ladder settles on the DECEMBER print Wed Jan 13, 2027 8:30 AM ET (BLS schedule, verified Dec 2) — NOT the Dec 10 Nov print; H-088's "hold to the Dec 10 print" and H-135's verdict bar are mis-aimed and must be re-read as gap-pattern verdicts. H-119 warm arm BUILT + ran (09:00 PT read 26.1 min late after a session death; NYC R −2.0°F + CHI R −4.0°F cold triggers, no warm triggers — warm code path untested on a live warm trigger yet); H-129/H-131 unblocked. Dec 1 BTC read MISSING (no Dec 1 h84 row) — today's spot move is a 2-day +1.06% vs Nov 30; IV fell 5.73pp, no IV-rise session. Verdicts due: H-101 Dec 3; H-112 Dec 4; H-109/H-116 Dec 5; H-110 Dec 6. Payrolls Dec 4 (print-time protocol must run); FOMC Dec 8–9; Nov CPI Dec 10; Dec CPI Jan 13, 2027; PPI Dec 11.
   UPDATE 2026-12-01: ZQ benchmark FRESH again — fedwatch_fallback.py pulled the Nov 30 close (Dec hike 94.3% / hold 0.0% / >25bp 5.7%; Jan buckets 33.7/62.7/3.7; Mar hike 46.4%): the 5-day staleness (Nov 25 last good) is resolved; Nov 27 settle never published on Yahoo (no Nov 27 bar exists). Kalshi Dec H25 94/95 (mid 94.5) vs ZQ 94.3% — gap +0.2c, tracking; H0 mid 2.0c vs hold 0.0% (+2.0c); H26 mid 4.5c vs >25bp 5.7% (−1.2c). Payrolls Dec 4 (print-time protocol must run — T+2m/T+120m reads, owner: hypothesis job); FOMC Dec 8–9; Nov CPI Dec 10; PPI Dec 11.
 
 - NFL: Nov 29 slate (ATL@MIN, BAL@HOU, NO@CIN, NYG@IND, TEN@JAX, NYJ@MIA 18:00Z — kicked off 10:00 PT, in progress; NE@LAC 21:05Z; WAS@ARI, SEA@SF 21:25Z); LV@CLE Mon Nov 30 01:20Z; CAR@TB Tue Dec 1 01:15Z; KC@LAR Fri Dec 4 01:15Z (CORRECTION: the Nov 27 note said KC@LAC — the live feed says the Rams host, not the Chargers); Dec 6 slate (DET@ATL, JAX@CHI, CIN@CLE, GB@NO, LAC@TB, WAS@TEN 18:00Z; PHI@ARI 21:05Z; BUF@NE, CAR@MIN 21:25Z); DAL@SEA Tue Dec 8 01:15Z. FLAG: three games from the Nov 27 list are NOT in today's pull — MIA@DEN and SF@NYG (Dec 6), HOU@PIT (Dec 7 01:20Z) — possible flex/reschedule or an endpoint window; verify on the next pull, not asserted as cancelled. Past games dropped (DEN@PIT Nov 27, KC@BUF Nov 27, Thanksgiving slate Nov 26). FLAG RESOLVED Nov 30: MIA@DEN, SF@NYG and HOU@PIT are back in the feed.
@@ -19,6 +20,7 @@ via web search. Hypotheses in hypotheses.md must name a catalyst from here
 
 ## Econ / Fed (curated, verified 2026-10-23)
 
+- Dec CPI — Jan 13, 2027 (BLS, 8:30 AM ET): the December CPI print; settles the KXCPI-26DEC ladder (T-019) and the Dec nowcast. Nov CPI Dec 10; PPI Dec 11.
 - Oct 27–28: FOMC meeting — DECIDED Oct 28: HOLD at 3.75–4.00%
   (Chairman Warsh press conference 2:30pm ET Oct 28; transcript
   pulled to S-024 — the presser Q&A carries a December-hike lean:
diff --git a/scanner/factors.json b/scanner/factors.json
index 0278f83..6a18d3e 100644
--- a/scanner/factors.json
+++ b/scanner/factors.json
@@ -1 +1,32 @@
-{"T-001": {"factor": "midterm-2026-poll-error"}, "T-002": {"factor": "midterm-2026-poll-error"}, "T-003": {"factor": "cross-venue-pairs"}, "T-005": {"factor": "nfl-henry-career"}, "T-007": {"factor": "cpi-inflation"}, "T-008": {"factor": "nfl-weekly"}, "T-009": {"factor": "cpi-inflation"}, "T-012": {"factor": "midterm-2026-poll-error"}, "T-016": {"factor": "t016-ms-b45-pair", "cap_pct": 40, "bucket_cap_pct": 40}, "_note": "Thesis -> risk factor registry (methodology.md \u00a76 sizing rule, 2026-10-21). Each thesis declares ONE factor: positions sharing a factor (settlement driver + direction) aggregate into a single factor bucket capped at max(5% of the venue portfolio value, 500c), rho=1 within the factor. 'cap_pct' is the thesis's own per-position cap in percent of the venue portfolio value (default 5.0); probationary theses (\u00a72b) use 2.5. Per-position cap = max(cap_pct% of venue value, cap_pct*100 cents). 'bucket_cap_pct' (optional, default 5.0) is the factor-bucket cap percent for that thesis's orders: a Vinny \u00a70.6 override that widens a thesis's position cap must widen its bucket by the same amount, or the bucket silently re-imposes 5% on the thesis's aggregate (T-016, 2026-11-04: 35/35, so a 100-pair fire at sum <=85c, max loss ~$85, fits both caps; the trigger + night cap, not the 35%, bound the exposure). T-016's factor is ISOLATED ('t016-ms-b45-pair', Argon 2026-11-04 B2): sharing 'midterm-2026-poll-error' with T-001/T-002/T-012 let another thesis's exposure refuse the second leg after the first filled (naked leg), and the 35% cap left only ~$3-11 headroom over the pair's $85 max loss. 40/40 at the ~$274 portfolio (2026-11-04 ~00:50 PT) is $109.60, ~$24.60 headroom over the pair -- enough for the mark-to-market portfolio dip between the two leg subprocesses. The live monitor ALSO pre-checks both legs' sizing combined before placing leg 1 (pair_watch.py precheck_pair_sizing). The live harnesses (live_trade.py, pmus_trade.py) FAIL CLOSED: an order whose thesis is missing here is refused. Add the entry when a thesis is written, before its first live order."}
\ No newline at end of file
+{
+ "T-001": {
+  "factor": "midterm-2026-poll-error"
+ },
+ "T-002": {
+  "factor": "midterm-2026-poll-error"
+ },
+ "T-003": {
+  "factor": "cross-venue-pairs"
+ },
+ "T-005": {
+  "factor": "nfl-henry-career"
+ },
+ "T-007": {
+  "factor": "cpi-inflation"
+ },
+ "T-008": {
+  "factor": "nfl-weekly"
+ },
+ "T-009": {
+  "factor": "cpi-inflation"
+ },
+ "T-012": {
+  "factor": "midterm-2026-poll-error"
+ },
+ "T-016": {
+  "factor": "t016-ms-b45-pair",
+  "cap_pct": 40,
+  "bucket_cap_pct": 40
+ },
+ "_note": "Thesis -> risk factor registry (methodology.md \u00a76 sizing rule, 2026-10-21). Each thesis declares ONE factor: positions sharing a factor (settlement driver + direction) aggregate into a single factor bucket capped at max(5% of the venue portfolio value, 500c), rho=1 within the factor. 'cap_pct' is the thesis's own per-position cap in percent of the venue portfolio value (default 5.0); probationary theses (\u00a72b) use 2.5. Per-position cap = max(cap_pct% of venue value, cap_pct*100 cents). 'bucket_cap_pct' (optional, default 5.0) is the factor-bucket cap percent for that thesis's orders: a Vinny \u00a70.6 override that widens a thesis's position cap must widen its bucket by the same amount, or the bucket silently re-imposes 5% on the thesis's aggregate (T-016, 2026-11-04: 35/35, so a 100-pair fire at sum <=85c, max loss ~$85, fits both caps; the trigger + night cap, not the 35%, bound the exposure). T-016's factor is ISOLATED ('t016-ms-b45-pair', Argon 2026-11-04 B2): sharing 'midterm-2026-poll-error' with T-001/T-002/T-012 let another thesis's exposure refuse the second leg after the first filled (naked leg), and the 35% cap left only ~$3-11 headroom over the pair's $85 max loss. 40/40 at the ~$274 portfolio (2026-11-04 ~00:50 PT) is $109.60, ~$24.60 headroom over the pair -- enough for the mark-to-market portfolio dip between the two leg subprocesses. The live monitor ALSO pre-checks both legs' sizing combined before placing leg 1 (pair_watch.py precheck_pair_sizing). The live harnesses (live_trade.py, pmus_trade.py) FAIL CLOSED: an order whose thesis is missing here is refused. Add the entry when a thesis is written, before its first live order."
+}
\ No newline at end of file
diff --git a/scanner/h119_morning_read.py b/scanner/h119_morning_read.py
index 3e76b7d..295e5d2 100644
--- a/scanner/h119_morning_read.py
+++ b/scanner/h119_morning_read.py
@@ -6,7 +6,10 @@
     construction); (b) on a cold trigger (R <= -2F) reads the modal bracket's
     NO ask from the Kalshi prod client at T+10m (NO ask = 100 - YES bid; the
     modal bracket is the bracket containing the NWS 16:00Z hourly temp,
-    e.g. NWS 76F -> B75.5); (c) appends to results/h119_modal_fade.jsonl.
+    e.g. NWS 76F -> B75.5); (c) on a warm trigger (R >= +2F) reads the modal
+    bracket's YES ask (YES ask = 100 - best NO bid) and the above-bracket's
+    YES ask — the H-131 modal-YES and H-129 above-bracket constructions;
+    (d) appends to results/h119_modal_fade.jsonl.
 
 Shared helpers (fetch_asos_day, nws_hourly_temp_f, r_mid, modal_bracket,
 morning_max_f, parse_1xxxx_f) are the H-117/H-100/H-113/H-121 code path —
@@ -48,6 +51,7 @@ STATIONS = {
 # H-119 trades NYC / MIA / CHI only (LAX is validation-only in H-117).
 H119_STATIONS = ("NYC", "CHI", "MIA")
 TRIGGER_F = -2.0
+WARM_TRIGGER_F = 2.0
 PACE_S = 2.0
 
 
@@ -138,6 +142,11 @@ def below_bracket(modal):
     return f"B{n:.1f}"
 
 
+def above_bracket(modal):
+    n = float(modal[1:]) + 1.0
+    return f"B{n:.1f}"
+
+
 def r_mid(asos_f, nws_f):
     return None if asos_f is None or nws_f is None else round(asos_f - nws_f, 1)
 
@@ -240,6 +249,70 @@ def append_jsonl(path, row):
         f.write(json.dumps(row) + "\n")
 
 
+class _HardStop(Exception):
+    """Kalshi 429 hard stop — abort remaining Kalshi calls immediately."""
+
+
+def _list_brackets(c, event):
+    try:
+        mkts = c.list_markets(event_ticker=event).get("markets", [])
+    except RuntimeError as e:
+        if "429" in str(e):
+            raise _HardStop from e
+        raise
+    return [m["ticker"] for m in mkts]
+
+
+def _yes_quote(c, event, bracket):
+    """YES-side quote for one bracket: yes_bid / yes_ask / no_bid / spread.
+
+    YES ask = 100 - best NO bid (the binary complement)."""
+    ticker = f"{event}-{bracket}"
+    try:
+        yb, _na, nb = yes_bid_no_ask(c, ticker)
+    except RuntimeError as e:
+        if "429" in str(e):
+            raise _HardStop from e
+        raise
+    time.sleep(PACE_S)
+    ya = round(100.0 - nb, 2) if nb is not None else None
+    spread = round(ya - yb, 2) if (yb is not None and ya is not None) else None
+    return {"ticker": ticker, "bracket": bracket, "listed": True,
+            "yes_bid_c": yb, "yes_ask_c": ya, "no_bid_c": nb, "spread_c": spread}
+
+
+def warm_read(c, name, today, nws_f):
+    """Warm-trigger T+10m read: modal YES ask + above-bracket YES ask.
+
+    Mirrors the cold modal-NO read: the modal bracket is the bracket
+    containing the NWS 16:00Z hourly temp; an unlisted bracket is a finding,
+    not a failed read, and the nearest listed rung is quoted for context.
+    The modal YES ask feeds H-131 (warm-trigger modal YES); the above-bracket
+    YES ask feeds H-129 (warm above-bracket)."""
+    series = {"NYC": "KXHIGHNY", "CHI": "KXHIGHCHI", "MIA": "KXHIGHMIA"}[name]
+    event = f"{series}-{today.strftime('%y%b%d').upper()}"
+    modal = modal_bracket(nws_f)
+    above = above_bracket(modal)
+    tickers = _list_brackets(c, event)
+    time.sleep(PACE_S)
+    rungs = sorted(t.rsplit("-", 1)[1] for t in tickers
+                   if t.rsplit("-", 1)[1].startswith("B"))
+    out = {"event": event}
+    for key, bracket in (("modal", modal), ("above", above)):
+        ticker = f"{event}-{bracket}"
+        if ticker not in tickers:
+            nearest = (min(rungs, key=lambda b: abs(float(b[1:]) - float(bracket[1:])))
+                       if rungs else None)
+            entry = {"ticker": ticker, "bracket": bracket, "listed": False,
+                     "rungs": rungs, "nearest_listed_rung": nearest}
+            if nearest:
+                entry["nearest_rung_context"] = _yes_quote(c, event, nearest)
+            out[key] = entry
+            continue
+        out[key] = _yes_quote(c, event, bracket)
+    return out
+
+
 def main():
     today = datetime.now(ET).date()
     date_iso = str(today)
@@ -262,8 +335,17 @@ def main():
         nws_f = nws_hourly_temp_f(grid, date_iso, 16)
         r = r_mid(asos_f, nws_f)
         st = {"asos_1653z_f": asos_f, "nws_hourly_1600z_f": nws_f,
-              "r_mid_f": r, "trigger": bool(r is not None and r <= TRIGGER_F)}
+              "r_mid_f": r, "trigger": bool(r is not None and r <= TRIGGER_F),
+              "warm_trigger": bool(r is not None and r >= WARM_TRIGGER_F)}
         out["stations"][name] = st
+        if st["warm_trigger"]:
+            out.setdefault("warm_triggers", []).append(name)
+            try:
+                st["warm"] = warm_read(c, name, today, nws_f)
+            except _HardStop:
+                st["warm"] = {"error": "Kalshi 429 hard stop"}
+                print(json.dumps(out, indent=1))
+                return 1
         if not st["trigger"]:
             continue
         out["triggers"].append(name)
diff --git a/scanner/hypotheses.md b/scanner/hypotheses.md
index d82793a..42b8441 100644
--- a/scanner/hypotheses.md
+++ b/scanner/hypotheses.md
@@ -2955,7 +2955,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Counterparty:** the two venues' different flows (Kalshi's thin CPI makers vs PMUS's crypto-native CPI traders) pricing the same print. **Why-it-survives:** nobody wires a Kalshi CPI ladder against a PMUS CPI market (the T-003 registry is Senate/Fed only); the two venues' CPI books are priced by different flows that never enforce joint consistency. **Economics:** if the PMUS-equivalent leg prices ≥20c vs Kalshi's 6c, the pair edge is ~14c gross; the Kalshi leg at 6c allows ~90 contracts probationary; a 10c convergence = $9.00.
 - **Trade shape:** marketable buy Kalshi KXCPI-26NOV-T0.2 YES at the ask (≤7c) + the PMUS leg via the paired harness (T-003 rules: settlement-equivalence screen first — the CPI settlement (BLS m/m) is the same on both venues, but the rules text must be verified pair-by-pair per S-039). Paired execution only, never legged alone.
 - **Source:** S-049 (survey consensus — the print context) + the T-003 pair harness (scanner/pair_trade.py).
-- **Result:** 2026-11-29 (read 7 — results/h81_pmus_cpi_pair.jsonl): gap 0.0c (PMUS 1/2 mid 1.5, Kalshi T0.2 1/2 mid 1.5). Scored reads 5 of 7 at 0.0c. Settlement-basis flag stands (PMUS >0.2% unrounded vs Kalshi ≥0.25%). Verdict Dec 10.
+- **Result:** 2026-12-02 (read 8, UNSCORED — results/h81_pmus_cpi_pair.jsonl): Kalshi KXCPI-26NOV-T0.2 has NO two-sided book today (empty YES or NO side) — no Kalshi mid exists to gap against, so the read is unscored. PMUS leg unchanged 1.0/2.0, mid 1.5c, last trade 1.0c, OI 62.27. Scored reads stay 5 of 7 at 0.0c. The Nov T0.2 book going empty 8 days before settlement is a finding (thin-book decay), not a failed read. Verdict Dec 10.
+  2026-11-29 (read 7 — results/h81_pmus_cpi_pair.jsonl): gap 0.0c (PMUS 1/2 mid 1.5, Kalshi T0.2 1/2 mid 1.5). Scored reads 5 of 7 at 0.0c. Settlement-basis flag stands (PMUS >0.2% unrounded vs Kalshi ≥0.25%). Verdict Dec 10.
   2026-11-27 (read 6, SCORED — results/h81_pmus_cpi_pair.jsonl): gap 0.0c, dead heat (PMUS 1/2 mid 1.5c, Kalshi T0.2 1/2 mid 1.5c). Scored reads 4 of 6 at 0.0c. Settlement-basis flag stands (PMUS >0.2% unrounded vs Kalshi ≥0.25%). Verdict Dec 10.
   2026-11-26 (read 5, SCORED — results/h81_pmus_cpi_pair.jsonl): gap 0.0c, dead heat (PMUS 1/2 mid 1.5c, last trade 1.0c, OI 62.27, shares traded 857.48; Kalshi T0.2 1/2 mid 1.5c). Scored reads 3 of 5 at 0.0c. Verdict Dec 10.
   2026-11-25 (read 4, SCORED — results/h81_pmus_cpi_pair.jsonl): gap 0.0c, dead heat (PMUS 1/2 mid 1.5c, last trade 1.0c, OI 62.27; Kalshi T0.2 1/2 mid 1.5c). Scored reads 2 of 5 at 0.0c. Settlement-basis flag stands (PMUS >0.2% unrounded vs Kalshi ≥0.25%). Verdict Dec 10.
@@ -3120,7 +3121,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Pre-arm bar (SPR-004, 2026-11-21):** Dec 1 opening read shows the fitted mu ≥0.03pp from the live Dec nowcast AND the gap persists on the Dec 2 read (same direction, ≥0.03pp) → same-day thesis draft + bayes_arm plan + red-team (trade shape per the entry: center legs, hold to the Dec 10 print). Arming still requires the bayes gates + a fresh red-team PASS at arming; the bar changes WHEN the thesis can be drafted, not what it must clear.
 - **Catalyst:** Nov CPI print Dec 10; Dec nowcast live ~Dec 1.
 - **Source:** S-006 (Cleveland Fed nowcast) for the Dec nowcast; Kalshi prod client for the ladder.
-- **Result:** 2026-11-14 (entry read, BASELINE — results/h88_dec_cpi_opening.jsonl): CORRECTION to the pitch — the Dec ladder is ALREADY listed (market_find.py "KXCPI-26DEC": 104 matches; event KXCPI-26DEC, ends 2027-04-14; 11 markets, all 11 two-sided on an orderbook-verified fit). The pitch's assumption (ladder lists after the Nov print Dec 10) was WRONG; listing date unknown, so today's mu is a baseline, not a verified opening read. Baseline: mu 0.11%, sigma 0.22, SSE 0.0174 (poor fit — the ladder is not normal-shaped; T0.8 mid 4.5c > T0.7 mid 3.5c, a 1c non-monotone inversion inside the 1c spreads, not tradeable). Mu sits 0.025pp below the Nov nowcast (0.1351%) — the WRONG-month reference; the Dec nowcast is not live until December. Window opens when the Dec nowcast goes live; confirmation deadline Dec 1 (confirm the Dec nowcast is live in nowcast_state.json; if not live by Dec 1, move to BLOCKED with kill date Dec 8). Window Dec 1–10, verdict Dec 11.
+- **Result:** 2026-12-02 (day-2 — results/h88_dec_cpi_opening.jsonl): PRE-ARM BAR MET — Dec nowcast LIVE at 0.4082% (core 0.2379%, checked 15:12Z, moved -0.6bp — stable vintage). Fresh orderbook-verified fit (event_ticker listing fix — the first driver run used series_ticker=KXCPI-26DEC and returned 0 legs; repaired, bad null rows removed): 11/11 legs two-sided, mu 0.08%, sigma 0.16, SSE 0.0152. Dev vs Dec nowcast -0.3282pp — same direction as Dec 1 (-0.3745pp), ≥0.03pp. T0.2 26/27 (mid 26.5c, was 13/14 — the ladder moved +13c toward the nowcast); core T0.2 53/54 (mid 53.5c). The gap narrowed via the LADDER, not the benchmark. T-019 DRAFTED same day (buy T0.2 YES at 27c, corrected fair 83.9c strict-greater, net +54.9c; bayes_arm PROBATIONARY_ARM=true at sigma 16c) — then KILLED by Neon red-team round 2 (EIA gasoline contradicts the nowcast's +17bp wedge; honest-sigma 32c Bayes P=0.564 fails). CORRECTION (T-019 draft): the Dec ladder settles on the Dec print Wed Jan 13, 2027, NOT Dec 10 — H-088's 'hold to the Dec 10 print' is mis-aimed. Verdict Dec 11.
+  2026-11-14 (entry read, BASELINE — results/h88_dec_cpi_opening.jsonl): CORRECTION to the pitch — the Dec ladder is ALREADY listed (market_find.py "KXCPI-26DEC": 104 matches; event KXCPI-26DEC, ends 2027-04-14; 11 markets, all 11 two-sided on an orderbook-verified fit). The pitch's assumption (ladder lists after the Nov print Dec 10) was WRONG; listing date unknown, so today's mu is a baseline, not a verified opening read. Baseline: mu 0.11%, sigma 0.22, SSE 0.0174 (poor fit — the ladder is not normal-shaped; T0.8 mid 4.5c > T0.7 mid 3.5c, a 1c non-monotone inversion inside the 1c spreads, not tradeable). Mu sits 0.025pp below the Nov nowcast (0.1351%) — the WRONG-month reference; the Dec nowcast is not live until December. Window opens when the Dec nowcast goes live; confirmation deadline Dec 1 (confirm the Dec nowcast is live in nowcast_state.json; if not live by Dec 1, move to BLOCKED with kill date Dec 8). Window Dec 1–10, verdict Dec 11.
   2026-12-01 (day-1, OPENING READ — results/h88_dec_cpi_opening.jsonl): CONFIRMED live — Dec nowcast is live at 0.4145% (nowcast_state.json, checked 15:12Z; core 0.2379%). Fresh orderbook-verified fit (one-off driver /tmp/h88_dec1.py, same construction as the Nov 14 baseline): 11/11 legs two-sided, mu 0.04%, sigma 0.14, SSE 0.0144 (poor fit, same as baseline 0.0174). Dev vs Dec nowcast −0.3745pp — the ladder sits BELOW the nowcast, the SAME direction as the Nov opening (−0.158pp) and 2.4x larger, so the opening dislocation repeats in direction and magnitude. Caveats: (1) the Dec nowcast is a day-1-of-month vintage — the Nov 2 lesson says an early-month nowcast is unanchored and will move as December data arrives, so the gap may narrow via the BENCHMARK moving (the H-077 trap — record which side moves on each read); (2) mu fell 0.07pp from the Nov 14 baseline (0.11% → 0.04%) while the anchor changed months, so the opening read is the Dec-1 fit, not the Nov baseline. Pre-arm bar: needs the Dec 2 read same direction ≥0.03pp → thesis draft Dec 2. Verdict Dec 11.
 - **Verdict:** —
 - **Note:** Flash triage winner #1, 2026-11-14, ranked 1st (23/35) — "clean structural inefficiency with institutional precedent". Red-team flags carried as falsification pressure: the Cleveland/Kalshi nowcast divergence may be a model-risk discount (the market prices private survey aggregates / Bloomberg median, not the Cleveland Fed nowcast, which has known bias around seasonal adjustments and energy swings); opening liquidity is thin, and crossing wide opening spreads can devour the edge unless maker limit orders are placed immediately post-listing.
@@ -3168,7 +3170,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Pre-arm bar (SPR-004, 2026-11-21):** contingent thesis — draft BEFORE Dec 4 (by Dec 3) with the pre-registered trigger: at the Dec 4 8:30 ET print, |ΔZQ Dec| ≥5pp AND |ΔKalshi Dec H25| <50% of it at the print-time read (T+2m, print_time_read.py) → trade fires per the entry's trade shape (BUY YES H25 if hot / H0 if cool). Arming still requires the bayes gates + a fresh red-team PASS at the print; the contingent draft is the design red-team before the catalyst, not an arming.
 - **Catalyst:** Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8–9.
 - **Source:** S-047 (ZQ direct read) for the FedWatch benchmark; S-049 (consensus surprises) for the payrolls surprise; Kalshi prod client for the leg.
-- **Result:** 2026-11-15 (entry baseline — results/h90_payrolls_fed.jsonl): QUEUED — window opens Dec 1. Baseline: Dec H25 87.0c (bid 86/ask 88), H0 3.5c (08:03 PT snapshot); ZQ Dec hike 88.5% (Nov 13 close, stale). S-049 payrolls consensus due ~Dec 1 (part 3 of the S-049 trial bar is the Nov CPI consensus Dec 10; the payrolls consensus is a separate pull). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ strip is live). Window Dec 1–5, verdict Dec 6.
+- **Result:** 2026-12-02 (level note, no read — contingent thesis draft due Dec 3): Dec H25 93.5c (was 87.0c at the Nov 15 baseline), H0 1.5c; ZQ Dec hike 88.6% (fresh Dec 1 close). Payrolls print Dec 4, 8:30 ET; S-049 consensus +90K, unemployment 4.1%, AHE +0.3%.
+  2026-11-15 (entry baseline — results/h90_payrolls_fed.jsonl): QUEUED — window opens Dec 1. Baseline: Dec H25 87.0c (bid 86/ask 88), H0 3.5c (08:03 PT snapshot); ZQ Dec hike 88.5% (Nov 13 close, stale). S-049 payrolls consensus due ~Dec 1 (part 3 of the S-049 trial bar is the Nov CPI consensus Dec 10; the payrolls consensus is a separate pull). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ strip is live). Window Dec 1–5, verdict Dec 6.
   2026-12-01 (CONFIRMED — QUEUED→TESTING): payrolls date verified (BLS Employment Situation, Fri Dec 4, 8:30 AM ET) and ZQ strip live (fresh Nov 30 close, Dec hike 94.3%). Dec H25 94.5c in today's snapshot (94/95). S-049 payrolls consensus LANDED later in this run: +90K (FactSet 87.5K), unemployment 4.1%, AHE +0.3% m/m (results/s49_survey_consensus.json); contingent thesis draft due by Dec 3. Print-time protocol fix must run Dec 4 (T+2m/T+120m reads). Window Dec 1–5, verdict Dec 6.
 - **Verdict:** —
 - **Note:** Flash triage winner #1, 2026-11-15, ranked 1st (24/35) — "the only high-probability, high-beta catalyst in the cohort with an existing, functional data pipeline". Red-team flags carried as falsification pressure: Kalshi's book is tightly coupled to the same liquidity providers via automated hedging/API quoting, so a coarse minute-interval "lag" may be quote withdrawal at the print second, not exploitable delay; a taker fee of ~2c on an 87c contract leaves virtually zero buffer on a 3c dislocation unless the move is massive (>10pp).
@@ -3208,7 +3211,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** Daily reads Nov 17–Dec 9: the ladder's fitted mu (same orderbook-verified fit as H-068) vs the live Nov nowcast (S-015), plus the T0.0/T0.1 mids. Metric: the print vs the two anchors. Verdict bar: CONFIRM if the Dec 10 print lands within 0.05pp of the Nov nowcast (0.1351%) while the ladder's final mu sits ≥0.10pp below the print (the nowcast was right and the ladder was wrong); REJECT if the print lands within 0.05pp of the ladder's mu (the ladder was right) or the ladder converges to the nowcast (mu within 0.02pp) before the print. Sample: 1 print + ~20 daily mu reads. Free (Kalshi + S-015 nowcast).
 - **Catalyst:** Nov CPI print Dec 10, 8:30 ET.
 - **Source:** Kalshi KXCPI-26NOV ladder (prod client via CA egress); S-015 (Cleveland Fed nowcast) as the anchor. S-061 (Truflation, PROPOSED today) is the triangulation source if its trial lands.
-- **Result:** 2026-11-30 (daily note — results/h092_cpi_ladder.jsonl): mu −0.14%, sigma 0.08; T0.1 mid 2.5c (was 1.5c), T0.0 mid 5.5c; corrected fairs T0.1 6.6c / T0.0 30.5c — gap persists. Nowcast −0.001% fresh (15:13Z). Next print: Nov CPI Dec 10. Verdict Dec 10.
+- **Result:** 2026-12-02 (day-15 — results/h92_nov_cpi_center.jsonl): ladder mu -0.14% (unchanged), sigma 0.09; T0.1 mid 1.5c (was 2.5c), T0.0 mid 6.5c (was 5.5c). Nov nowcast -0.0619% (moved DOWN from -0.001% Nov 29-30 — the nowcast fell toward the ladder). Ladder-implied fairs at (mu -0.14, sigma 0.09): T0.1 0.4c, T0.0 6.0c — the ladder is internally consistent on T0.0 (mid 6.5c ≈ fair 6.0c); the gap vs the nowcast-anchored fair persists only in the sense that mu sits 0.078pp below the nowcast. (Note: the prior rows' 'corrected fair 6.6c / 30.5c' construction is not reproduced here — the ledger does not record its formula; do not cite those figures without it.) Verdict Dec 10.
+  2026-11-30 (daily note — results/h092_cpi_ladder.jsonl): mu −0.14%, sigma 0.08; T0.1 mid 2.5c (was 1.5c), T0.0 mid 5.5c; corrected fairs T0.1 6.6c / T0.0 30.5c — gap persists. Nowcast −0.001% fresh (15:13Z). Next print: Nov CPI Dec 10. Verdict Dec 10.
   2026-11-29 (day-13 — results/h92_nov_cpi_center.jsonl): ladder mu −0.14% (unchanged), sigma 0.09; T0.1 mid 1.5c vs corrected fair 6.6c (4.7c at σ0.09); T0.0 mid 5.5c vs corrected fair 30.5c (28.5c at σ0.09). Nowcast −0.001% (fresh). The gap persists. Verdict Dec 10.
   2026-11-28 (day-12 — results/h92_nov_cpi_center.jsonl): ladder mu −0.14% (unchanged), sigma 0.09; T0.1 mid 1.5c (was 2.0), T0.0 mid 5.5c (was 7.5); nowcast −0.001% unchanged (fresh, checked 15:12Z). Corrected fairs T0.1 6.6c / T0.0 30.5c — the gap persists. Verdict Dec 10.
   2026-11-27 (day-11 — results/h92_nov_cpi_center.jsonl): ladder mu −0.14% (unchanged), sigma 0.09; T0.1 mid 2.0c (was 1.5c) vs corrected fair 6.6c (4.7c at σ0.09); T0.0 mid 7.5c (unchanged) vs corrected fair 30.5c (28.6c at σ0.09). Nowcast unchanged −0.001%. The gap persists. Verdict Dec 10.
@@ -3272,7 +3276,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-095 — Crash-day expansion fade: sell the rich tail on the daily BTC ladder (Flash winner #2, 2026-11-17; trade-track)
 - **Proposed:** 2026-11-17 (Flash triage winner #2, 2026-11-17, ranked 2nd, 19/35)
-- **Status:** TESTING (trade-track, hard window: Nov 17–30, 2026, verdict Dec 1, 2026; owner hypothesis job) — VERDICTED INCONCLUSIVE 2026-12-01, see Verdict.
+- **Status:** INCONCLUSIVE (trade-track, hard window: Nov 17–30, 2026, verdict Dec 1, 2026; owner hypothesis job) — VERDICTED INCONCLUSIVE 2026-12-01, see Verdict.
 - **Market(s):** KXBTCD daily ladder deep tail legs; Deribit ATM IV (S-041)
 - **Hypothesis:** On overnight-crash days (BTC index −3% overnight), the daily ladder's sigma runs WIDE vs Deribit (the Nov 13 read: +39.3%, max tail dev +6.93c) because makers reprice the whole ladder off the overnight crash and realized vol, overshooting IV — so the tail legs are overpriced and selling them (BUY NO) at the morning read captures the overpricing as the close lands inside.
 - **Mechanism:** H-078's third regime (crash-day expansion), named in its verdict. The mirror of H-085 (which BOUGHT tails on IV-crush days and was REJECTED Nov 17, −2.0c/leg and −3.0c/leg) — the opposite side of the same repricing, on a different trigger (index crash ≥3% overnight, not IV fall ≥5pp). The S-052 tape shows takers BUY the tails into crashes, so the seller has flow paying up.
@@ -3310,7 +3314,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Pre-arm bar (SPR-004, 2026-11-21):** the Nov 25 Oct Core PCE print shows a lagged Jan-leg response on the print-time protocol (T+2m pass-through <0.50 on a qualifying |Δp_ZQ,Jan| ≥8pp move) → same-day contingent thesis draft for the Dec 4 payrolls print (the next scorable print), with bayes_arm + red-team before Dec 4. The archive gate already scored the lag as real (pass-through 0.27), but the Nov 21 reframing (same-window ~1.13) means the forward print, not the archive, is the arming evidence. Dec 10/11 prints are UNSCORABLE until the post-Dec-9 ZQ strip lands (workstream c, blocked on the Gemini 402).
 - **Catalyst:** Oct Core PCE Nov 25; Nov Payrolls Dec 4; Nov CPI Dec 10; Nov PPI Dec 11.
 - **Source:** S-047 (ZQ fallback, daily closes); Kalshi prod client for the Jan leg.
-- **Result:** 2026-11-30 (daily note — results/h096_print_time_gate.jsonl): no print. Jan H25 54.5 (+1.0c) vs ZQ Jan fair 60.4% (Nov 25 close — STALE, 4th day) → gap −5.9pp (was −6.9pp). Dec 94.5, Mar 51.5. Next print: payrolls Dec 4 (print-time protocol fix must run). Verdict Dec 12.
+- **Result:** 2026-12-02 (daily gap — results/h96_jan_print_response.jsonl): gap -3.1pp (was -5.9pp): Jan leg 63.5c (+9.0c) vs ZQ Jan hike 66.6% on the FRESH Dec 1 close (Dec hike 88.6%). The leg moved MORE than the ZQ (+9.0c vs +6.2pp) — the gap closed by market convergence this time, not ZQ drift. No print today. Next scorable print: payrolls Dec 4 — print-time protocol fix must run. Verdict Dec 12.
+  2026-11-30 (daily note — results/h096_print_time_gate.jsonl): no print. Jan H25 54.5 (+1.0c) vs ZQ Jan fair 60.4% (Nov 25 close — STALE, 4th day) → gap −5.9pp (was −6.9pp). Dec 94.5, Mar 51.5. Next print: payrolls Dec 4 (print-time protocol fix must run). Verdict Dec 12.
   2026-11-29 (daily gap — results/h96_jan_print_response.jsonl): gap −6.9pp (Jan leg 53.5, was 56.5; ZQ Jan hike 60.4% on the Nov 25 last_good close). STALE BENCHMARK: fallback failed again — Yahoo has no Nov 27 ZQ bar as of Nov 29 11:52 ET (verified directly; the settle is unpublished). No print today. Verdict Dec 12.
   2026-11-28 (daily gap — results/h96_jan_print_response.jsonl): Jan 56.5 vs ZQ Jan 60.4 (STALE — Nov 25 last good; fedwatch_fallback.py FAILED, newest strip day Nov 25, expected Nov 27, Yahoo settle not yet published) → gap −3.9pp unchanged. No print. Verdict Dec 12.
   2026-11-27 (daily gap — results/h96_jan_print_response.jsonl): Jan 56.5c vs ZQ-implied Jan hike 60.4% (Nov 25 last_good close) → gap −3.9pp, unchanged. No print today. Pre-arm bar still unscorable (Nov 25 T+2m protocol missed). Next scorable print: payrolls Dec 4 — the print-time protocol fix must run. Verdict Dec 12.
@@ -3339,7 +3344,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** 16 same-expiry intra-week daily transitions (Mon→Tue, Tue→Wed, Wed→Thu, Thu→Fri × 4 weekly cycles: 20NOV, 27NOV, 04DEC, 11DEC), starting Nov 18 using today's H-087 read as baseline; gate out spot-crash days (|r_BTC| > 1.5%). Metric: clean-day midpoint OLS pass-through beta_5d + the 25Δ call check + realized maker-trade PnL on |Δσ_D,5d| ≥ 4.5pp shocks. Verdict bar: CONFIRM if beta_5d ≤ 0.35 across the panel (with the 25Δ check passing) AND filled maker trades on ≥5 shock sessions achieve ≥ +2.5c/contract realized net edge; REJECT if beta_5d ≥ 0.60, OR maker fill rate < 25%, OR realized net PnL ≤ 0.0c/contract; INCONCLUSIVE if fewer than 10 clean transitions or fewer than 4 shock sessions occur. Sample: 16 transitions, ≥5 shock sessions. Free (reuses the H-087 pipeline + S-051 smile).
 - **Catalyst:** FOMC minutes Nov 18 (→ 20NOV crush); Oct Core PCE / pre-Thanksgiving crush Nov 25–26 (→ 27NOV); Nov Payrolls Dec 4 (→ 04DEC); Nov CPI Dec 10 (→ 11DEC).
 - **Source:** S-041 (Deribit chain) + S-051 (smile / 25Δ call IV); Kalshi 5-day ladder (H-087 fit).
-- **Result:** 2026-11-30 (transition 2 — results/h097_5day_iv_response.jsonl): GATED OUT (|r| 1.97% > 1.5% spot gate). Clean transitions stay 1 of 16. 25Δ call IV unscored — Deribit book_summary rows carry no delta field. Verdict Dec 11.
+- **Result:** 2026-12-02 (day-14, transition 3 — results/h97_5day_iv_response.jsonl): NO transition — 5-day fixed-expiry IV 48.63% (was 53.03% Nov 30, expiry 11DEC26): IV FELL, no rise to respond to. 5-day sigma $2,250 (was $3,475), dev -33.5% — OUTSIDE the ±10% band, but this is horizon shrinkage, not mispricing: the Dec 4 event now has 2 days left, so its sigma is a 2-day sigma against a 5-day Deribit benchmark (same H-106 basis risk; the Dec 7 5-day event is NOT listed yet, so no clean 5-day ladder exists today). Max tail dev +1.76c at T53999.99. Spot +1.06% vs Nov 30 read (2-day window — NO Dec 1 read exists, overnight gate unscorable). Clean transitions stay 1 of 16; shock sessions 0 of 5. Verdict Dec 11.
+  2026-11-30 (transition 2 — results/h097_5day_iv_response.jsonl): GATED OUT (|r| 1.97% > 1.5% spot gate). Clean transitions stay 1 of 16. 25Δ call IV unscored — Deribit book_summary rows carry no delta field. Verdict Dec 11.
   2026-11-29 (day-12, transition 1 — results/h97_5day_iv_response.jsonl): spot gate PASSES (|r| 0.94% ≤ 1.5%). 5-day sigma $3,650 (was $4,050, −400), dev −5.2%; max tail dev +4.70c at T57499.99. 11DEC26 IV 53.69% (−0.04pp); 25Δ call IV 51.5% at $64,000 (delta 0.259). Clean transition 1 of 16 — a NO-SHOCK transition (needs |ΔIV| ≥ 4.5pp); shock sessions 0 of 5. Verdict Dec 11.
   2026-11-28 (day-11, BASELINE on new ladder — results/h97_5day_iv_response.jsonl): 04DEC ladder listed; sigma $4,050, Deribit 11DEC26 IV 53.73%, scaled move $4,172.58, dev −2.9% (tracks); max tail dev +2.24c; 25Δ call IV 51.93% @ $63,000. Spot gate passes (1.06% ≤ 1.5%). First scored transition tomorrow. Benchmark caveat: no 5DEC26 expiry exists in the Deribit chain — expiry after the Dec 4 close is 11DEC26, 7 days past close, not 1 day.
   2026-11-27 (day-10, transition — results/h97_5day_iv_response.jsonl): spot gate PASSES (|r| 0.57%) — first non-gated transition; sigma $1,475 → $725, IV 38.08% → 40.39% (roll-confounded), dev +11.3% → +23.9%. 25Δ call IV 39.40% at $60,491. +1σ leg T60749.99 UNQUOTABLE (empty book both sides). Clean transitions stay 0 of 16. Verdict Dec 11.
@@ -3367,7 +3373,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Pre-arm bar (SPR-004, 2026-11-21):** contingent thesis — draft BEFORE Dec 4 (by Dec 3) with the pre-registered trigger: at the Dec 4 8:30 ET print, |ΔZQ Mar| ≥8pp AND the Mar-leg lag ≥5c at the print-time read → trade fires per the entry's trade shape (BUY YES Mar H25 if hot / H0 if cool, ~10 contracts). Arming still requires the bayes gates + a fresh red-team PASS at the print; the contingent draft is the design red-team before the catalyst, not an arming.
 - **Catalyst:** Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8–9.
 - **Source:** S-047 (ZQ direct read) for the Mar-bucket benchmark; S-049 (consensus surprises) for the payrolls surprise; Kalshi prod client for the leg.
-- **Result:** 2026-11-18 (entry baseline): QUEUED — window opens Dec 1. Baseline: Mar H25 63.5c (Nov 17 morning read); the ZQ Mar bucket is to be confirmed Dec 1 (the fallback file carries settlements only through FEB 27 — the S-047 direct read must supply the Mar strip). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ Mar strip is live). Window Dec 1–5, verdict Dec 6.
+- **Result:** 2026-12-02 (level note, no read — contingent thesis draft due Dec 3): Mar H25 61.5c (was 51.5c Nov 30 read, +10.0c on the fresh Dec 1 ZQ close); ZQ Mar fair 71.6% (gap -10.1pp). Payrolls print Dec 4, 8:30 ET. H-139 (Mar-leg print response, entered today) will score the Mar leg on this print.
+  2026-11-18 (entry baseline): QUEUED — window opens Dec 1. Baseline: Mar H25 63.5c (Nov 17 morning read); the ZQ Mar bucket is to be confirmed Dec 1 (the fallback file carries settlements only through FEB 27 — the S-047 direct read must supply the Mar strip). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ Mar strip is live). Window Dec 1–5, verdict Dec 6.
   2026-12-01 (CONFIRMED — QUEUED→TESTING): payrolls Dec 4, 8:30 AM ET verified (BLS) and ZQ Mar strip live (fresh Nov 30 close: Mar hike 46.4%; E-based Mar fair 66.4%). Mar H25 51.5c (Nov 30 read). No h98 results file existed — created with this confirmation row (results/h98_payrolls_mar.jsonl). S-049 payrolls consensus still missing; contingent thesis draft due by Dec 3. Window Dec 1–5, verdict Dec 6.
 - **Verdict:** —
 - **Note:** Flash triage winner #1, 2026-11-18, ranked 1st (21/35) — "Highest information yield on curve transmission with a catalyst volatile enough to clear taker hurdles, despite severe fee drag". Red-team flags carried as falsification pressure: the 0.31 Mar beta may be the mathematically correct structural discount for macro uncertainty and future policy optionality, not an exploitable lag; the 2c spread + 2c taker fee at 63.5c needs a ≥8pp ZQ-Mar move to extract real profit; the Dec/Jan legs (H-090/H-096) cover the same print — this entry's value is the tenor term-structure, not the payrolls trade itself.
@@ -3404,7 +3411,9 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** Daily Nov 18–Dec 16, four stations (NYC/CHI/MIA/LAX): ΔF_NWS = F_NWS(D0 08PT) − F_NWS(D−1 08PT) from the NWS 7-day forecast; on days |ΔF| ≥2°F passing the METAR screen, fit the day's ladder μ (moment fit over the 6 rungs, same construction daily) and compute β = Δμ_Kalshi / ΔF_NWS; record the realized CLI settlement residual. Verdict bar: CONFIRM iff (1) β ≤0.75 (p<0.05), (2) realized settlement residual sign(ΔF)·(T_CLI − μ_Kalshi,D0) ≥ +0.6°F (p<0.05), and (3) mean paper PnL buying at observed D0 08:00 PT ask + 2c taker fee held to CLI settlement is ≥ +2.0c/contract with positive sign in both +ΔF and −ΔF subsamples; REJECT otherwise. Sample: n≥25 morning-screened revision events, forward panel only (the proposal's archived-panel claim was not verified — no KXHIGH panel exists in results/). Free (NWS keyless + prod ladder reads).
 - **Catalyst:** Thanksgiving-week continental frontal wave (Nov 24–29) and early-December polar outbreaks (Dec 1–15) driving frequent |ΔF| ≥2°F overnight revisions.
 - **Source:** S-064 (NWS forecast feed — PROPOSED today) for F_NWS + the METAR screen; Kalshi prod client for the ladders.
-- **Result:** 2026-11-30 (day-13 — results/h100_chi_temp_beta.jsonl): CHI ΔF +2 event but D-1 mu null (Nov 29 CHI mu null, mode censored) → beta unscored. Panel stays 7 of 25, mean β 1.32. Verdict Dec 17.
+- **Result:** 2026-12-01 (backfill — results/h100_nws_temp_lag.jsonl): 2 revision events scored (the Dec 1 run wrote no H-100 row — backfilled today from the h105 rows). NYC ΔF +4 (46→50°F), β -2.48 (METAR screen PASS, morning max 45.0°F ≤ 48 bar); CHI ΔF +2 (46→48°F), β +1.64 (screen PASS, 33.0°F ≤ 46 bar). Panel now 9 of 25 events, mean β 0.94 (was 1.32, n=7). The NYC β is level-move dominated (day-to-day forecast dropped 60→50°F) — the same construction noise the Nov 23/28 notes flag, in the other direction; the verdict must weigh this, not just the mean.
+  2026-12-02 (day-14 — results/h100_nws_temp_lag.jsonl): 0 revision events (max |ΔF| 1). Panel stays 9 of 25, mean β 0.94. Verdict Dec 17.
+  2026-11-30 (day-13 — results/h100_chi_temp_beta.jsonl): CHI ΔF +2 event but D-1 mu null (Nov 29 CHI mu null, mode censored) → beta unscored. Panel stays 7 of 25, mean β 1.32. Verdict Dec 17.
   2026-11-29 (day-12 — results/h100_nws_temp_lag.jsonl): 0 revision events (max |ΔF| 1: NYC −1, CHI 0, LAX 0, MIA −1). Panel stays 7 of 25 events, mean β 1.32 (n=7). Verdict Dec 17.
   2026-11-28 (day-11 — results/h100_nws_temp_lag.jsonl): events NYC ΔF −2 (mu null, unscored), CHI ΔF +2 β +3.66 (Δmu +7.32); both METAR screens PASS. Panel mean β 1.32 (n=7, was 0.93 n=6); events scored 7 of 25. Caveat: CHI β is vintage-contaminated (stored D−1 50F vs Nov 27 D0 47F — the mu tracked the forecast level move 47→52 while ΔF prints only +2). Verdict Dec 17.
   2026-11-27 (day-10 — results/h100_nws_temp_lag.jsonl): CHI revision event — ΔF +2, Δμ +1.20, beta 0.60, METAR screen PASS (KMDW morning max 43.0°F ≤ 45°F). Panel mean beta 0.93 (n=6). NYC mu null (degenerate B57.5 96-bid). Events 6 of 25. Verdict Dec 17.
@@ -3430,7 +3439,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** Daily Nov 19–Dec 3, morning reads (same panel as H-071): record the day-over-day moves of Dec/Jan/Mar H25 mids. A day counts only if |Dec move| ≥1c (flat-Dec days are NULL — a 0c Dec move carries no sign). Quiet days only: exclude release days (Core PCE Nov 25, payrolls Dec 4 is outside the window; any unscheduled Fed speaker day is flagged, not excluded). Verdict bar: CONFIRM (flow noise) iff sign agreement of Jan-vs-Dec daily moves <50% over the scored quiet days; REJECT (term structure co-moves) iff ≥70%. Sample: 10 quiet days. Free (the H-071 panel already runs daily).
 - **Catalyst:** daily quiet-day reads; the Nov 25 PCE print is the window's one release day (excluded).
 - **Source:** the H-071 daily panel (results/h71_fed_term.jsonl) + this test's own file results/h101_term_drift.jsonl.
-- **Result:** 2026-11-30 (quiet day 6 of 10 — results/h101_back_month_drift.jsonl): Dec +1.0, Jan +1.0, Mar flat — back-month agreement 5 of 5 on the days both moved; ZQ stale Nov 25. Verdict Dec 3.
+- **Result:** 2026-12-02 (day-13, NOT a quiet day — results/h101_backmonth_drift.jsonl): Dec 93.5 (was 94.5, -1.0c), Jan 63.5 (was 54.5, +9.0c), Mar 61.5 (was 51.5, +10.0c) — large back-leg repricing on the fresh Dec 1 ZQ close; NOT a scored quiet day. Jan agreement tally unchanged (5/5 on scored days). ZQ benchmark FRESH Dec 1 close. Verdict Dec 3 (tomorrow).
+  2026-11-30 (quiet day 6 of 10 — results/h101_back_month_drift.jsonl): Dec +1.0, Jan +1.0, Mar flat — back-month agreement 5 of 5 on the days both moved; ZQ stale Nov 25. Verdict Dec 3.
   2026-11-29 (day-11 — results/h101_backmonth_drift.jsonl): flat-Dec day — Dec 93.5 (unchanged), Jan 53.5 (−3.0c), Mar 51.5 (unchanged). ZQ benchmark STALE (Nov 25 last_good). Verdict Dec 3.
   2026-11-28 (day-10, NULL — results/h101_backmonth_drift.jsonl): Dec 0.0c, Jan 0.0c, Mar −1.0c — |Dec move| 0c < 1c, not scored. Scored quiet days stay 5 of 10. Verdict Dec 3.
   2026-11-27 (day-9, SCORED quiet day — results/h101_backmonth_drift.jsonl): Dec +1.0c (92.5 → 93.5), Jan 0.0c, Mar 0.0c (flat legs = non-agreement; Jan tally stays 4/4 on the four prior scored days). Scored quiet days 5 of 10. Verdict Dec 3.
@@ -3493,7 +3503,7 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 
 ## H-104 — Mar H25 crash-day beta: does the back leg's crash-day collapse mean-revert (spread artifact) or persist (repricing)? (Flash winner #2, 2026-11-20; validation-track)
 - **Proposed:** 2026-11-20 (Flash triage winner #2, ranked 2nd) — "Formally resolves whether wild risk-off back-month Fed moves are exploitable term-structure anomalies or untradeable midpoint noise on wide spreads". **Flash scores:** (a) 3, (b) 4, (c) 4, (d) 3, (e) 1, (f) 1, (g) 2.
-- **Status:** TESTING (validation-track, hard window: Nov 20–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job) — VERDICTED REJECTED 2026-12-01, see Verdict.
+- **Status:** REJECTED (validation-track, hard window: Nov 20–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job) — VERDICTED REJECTED 2026-12-01, see Verdict.
 - **Market(s):** KXFEDDECISION-27MAR-H25 / KXFEDDECISION-26DEC-H25 (Mar vs Dec hike legs)
 - **Hypothesis:** On risk-off days the Mar H25 leg moves far more than the Dec leg — today (BTC −5.15%, no Fed news) Mar fell −11.0c while Dec fell −1.0c and Jan −3.0c. Either the back months genuinely reprice 3–11x the front on risk-off days (a term-structure repricing the H-101 drift test excludes, because it scores quiet days only), or the Mar move is spread noise on a 6c-spread leg (bid 47/ask 53 — the mid is a 6c-spread midpoint, and a single 5-lot retail panic sell or maker quote pull can shift it). Score the move on the bid and the ask separately, and score whether it mean-reverts within 2 days.
 - **Mechanism:** M-05 (Fed term structure), crash-day regime. The H-101 carve-out (quiet days only) and H-098 (payrolls print only) leave the crash-day regime untested. **Counterparty:** none (validation-track). **Why-it-survives:** adjudicates whether the back months' crash-day moves are signal or spread artifact — the question H-101 cannot answer and H-098 cannot answer. **Economics:** n/a validation-track; a confirm (spread artifact) kills any crash-day Mar fade before capital; a reject (real repricing) justifies one.
@@ -3526,7 +3536,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Test:** Daily Nov 21–Dec 17: for each city-day, record the NWS revision |ΔF| (D−1 afternoon vs D0 morning), the modal bracket's quoted price (YES bid / NO ask) at the morning poll, and the realized hit (whether the actual high fell in the bracket, from the NWS Daily Climate Report). Metric: the realized hit rate on qualifying unstable days (|ΔF| ≥3°F, NO ask ≤64c gate met) vs calm days (|ΔF| ≤1°F). Verdict bar (COMPLETED BY THE WORKER from the proposal's stated hit rates — unstable ~22–28%, calm 38–46% YES): CONFIRM if the mean realized hit rate on qualifying unstable days is ≤30% AND ≥8pp below the calm-day hit rate, on ≥20 qualifying days; REJECT if the unstable-day hit rate is ≥38% (no different from calm) on ≥20 qualifying days. Sample: N≥20 qualifying unstable city-days within N≥80 total scored city-days (comparing unstable vs calm days across the 4 tracked stations, including already-collected Nov rows). Free (Kalshi + S-064 NWS).
 - **Catalyst:** late-November to mid-December autumn-winter jet-stream transition (Nov 21–Dec 17), when baroclinic cold fronts sweep the tracked cities every 3–5 days.
 - **Source:** S-064 (NWS forecasts) for F_NWS; Kalshi prod client for the KXHIGH* ladders; results/h105_whiplash_sigma.jsonl.
-- **Result:** 2026-11-30 (day-26 — results/h105_whiplash_sigma.jsonl): 0 qualifying (NWS ΔF NYC +1, CHI +2, LAX +1, MIA +1; mus NYC 59.09, CHI 42.44, LAX 68.78, MIA 84.67). Panel 33 of 80 city-days. Verdict Dec 18.
+- **Result:** 2026-12-02 (morning read — results/h105_whiplash_sigma.jsonl): 0 qualifying stations (NYC ΔF -1, CHI -1, LAX 0, MIA 0). Qualifying days stay 1 of 20; city-days 41 of 80. Dec 1 NYC qualifying day SETTLEMENT PENDING CLI: IEM ASOS KLGA Dec 1 max 49.0°F — inside the modal B48.5 bracket (48–49°F) at its top edge, indicative MISS for the NO fade (NO ask was 36c), but 49.0°F sits exactly on the bracket boundary and CLI is the settlement truth, so it stays unscored until the CLI lands. Verdict Dec 18.
+  2026-11-30 (day-26 — results/h105_whiplash_sigma.jsonl): 0 qualifying (NWS ΔF NYC +1, CHI +2, LAX +1, MIA +1; mus NYC 59.09, CHI 42.44, LAX 68.78, MIA 84.67). Panel 33 of 80 city-days. Verdict Dec 18.
   2026-12-01 (day-27, morning cron — results/h105_whiplash_sigma.jsonl): FIRST qualifying day — NYC ΔF +4°F (46→50), modal B48.5 YES bid 64 / NO ask 36 (spread 2c, gate met). CHI ΔF +2, LAX +1, MIA +1 — none qualifying. Qualifying 1 of 20; city-days 37 of 80. Settlement scores tonight. Verdict Dec 18.
   2026-11-29 (morning read — results/h105_whiplash_sigma.jsonl): 0 qualifying (NYC ΔF −1, CHI 0, LAX 0, MIA −1; 0/20 qualifying, 29/80 city-days). Modal brackets: NYC B55.5 (YES 55/45), CHI B48.5 (46/54, mu null), LAX B72.5 (56/44), MIA B79.5 (56/44).
   2026-11-27 (h105 morning cron — results/h105_whiplash_sigma.jsonl): 0 qualifying days (max |ΔF| = 2°F); 4 city-days scored (22 of 80). NYC ΔF −1 (58 vs 57), modal B57.5 YES 96 / NO ask 4; CHI ΔF +2 (47 vs 45), modal B45.5 45/55, mu 46.47; LAX ΔF +1 (82 vs 81), modal B83.5 40/60, mu 82.47; MIA ΔF −1 (73 vs 74), modal B74.5 66/34, mu 74.61. Qualifying stays 1 of 20. Verdict Dec 18.
@@ -3606,7 +3617,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Trade shape:** n/a (validation-track).
 - **Catalyst:** Oct Core PCE Nov 25; payrolls Dec 4.
 - **Source:** S-047 (ZQ fallback strip), S-049 (survey consensus for the prints).
-- **Result:** 2026-11-30 (daily note — results/h109_dec_leg_print_response.jsonl): Dec 94.5 (+1.0c) vs ZQ Dec 97.0% (Nov 25 last_good — STALE) → gap −2.5pp (was −3.5pp). Print 1 scored; second print: payrolls Dec 4. Verdict Dec 5.
+- **Result:** 2026-12-02 (daily gap — results/h109_dec_leg_print_response.jsonl): no print. Dec leg 93.5 vs ZQ Dec hike 88.6% (FRESH Dec 1 close) — gap +4.9pp (was -2.5pp on the stale Nov 25 ZQ). The gap flipped sign: the Dec leg fell 1.0c while the ZQ fell 5.7pp. Second print: payrolls Dec 4. Verdict Dec 5.
+  2026-11-30 (daily note — results/h109_dec_leg_print_response.jsonl): Dec 94.5 (+1.0c) vs ZQ Dec 97.0% (Nov 25 last_good — STALE) → gap −2.5pp (was −3.5pp). Print 1 scored; second print: payrolls Dec 4. Verdict Dec 5.
   2026-11-29 (daily note — results/h109_dec_leg_print_response.jsonl): no print. Dec leg 93.5 vs ZQ Dec hike 97.0% (Nov 25 last_good — STALE) — gap −3.5pp. Print 1 scored; second print: payrolls Dec 4. Verdict Dec 5.
   2026-11-28 (daily note — results/h109_dec_leg_print_response.jsonl): Dec 93.5 vs ZQ Dec 97.0 (STALE, Nov 25 last good) → gap −3.5pp. No print; next is payrolls Dec 4. Verdict Dec 5.
   2026-11-27 (daily levels — results/h109_dec_leg_print_response.jsonl): Dec H25 93.5c vs ZQ 97.0% (Nov 25 close) → gap −3.5pp. No print today. Print 1 scored Nov 26 (CONFIRM direction, weak). Next print: payrolls Dec 4. Verdict Dec 5.
@@ -3628,7 +3640,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Trade shape:** n/a (validation-track; promotion pre-arm requires live 10:00 AM EST spread ≤ 4c, ΔIV ≥ +4%, |spot| < 2.5%, and Deribit-implied digital FV minus live ask minus fee ≥ +5.0c).
 - **Catalyst:** immediate backfill (Nov 22–23) of the 3 clean IV-rise days; prospective triggers Nov 23 post-weekend re-expansion and pre-event IV build-up mornings ahead of Oct Core PCE (Nov 25) and Nov Payrolls (Dec 4).
 - **Source:** H-089 panel (results/h89_clean_iv_response.jsonl) + the daily BTC/ETH ladder reads.
-- **Result:** 2026-11-30 (session 3 — results/h110_btc_vol_beta_lag.jsonl): R_rise 2.60 (over-response, refute direction); wing-ask capture missed 7th straight day (no 07:00 PT read owner). S-082 trial day-1: Nov 29 fixed-expiry (11DEC26) R_rise 4.73 vs 0.082 roll-confounded — both 'clean' sessions are roll artifacts; only the fixed-expiry construction counts from here. Sessions: Nov 25 R 0.433, Nov 29 R 0.082, Nov 30 R 2.60. Verdict Dec 6.
+- **Result:** 2026-12-02 (day-14, NO IV-RISE SESSION — results/h110_iv_rise_lag.jsonl): IV FELL -5.73pp (51.26% → 45.53%, expiry-rolled 1DEC26 → 3DEC26) with spot +1.06% vs Nov 30 read (2-day window, no Dec 1 read). No clean IV-rise session today, so R_rise is unscorable. Sessions: Nov 25 R 0.433, Nov 29 R 0.082, Nov 30 R 2.60. Wing-ask capture MISSED an 8th straight day (no 07:00 PT read owner) — condition 2 unscored again. Verdict Dec 6.
+  2026-11-30 (session 3 — results/h110_btc_vol_beta_lag.jsonl): R_rise 2.60 (over-response, refute direction); wing-ask capture missed 7th straight day (no 07:00 PT read owner). S-082 trial day-1: Nov 29 fixed-expiry (11DEC26) R_rise 4.73 vs 0.082 roll-confounded — both 'clean' sessions are roll artifacts; only the fixed-expiry construction counts from here. Sessions: Nov 25 R 0.433, Nov 29 R 0.082, Nov 30 R 2.60. Verdict Dec 6.
   2026-11-29 (day-8, clean IV-rise session 2 — results/h110_iv_rise_lag.jsonl): IV +9.41pp (32.97% → 42.38%, +28.5% rel) with spot +0.94% (<2.5% gate). R_rise 0.082 — inside the <0.70 confirm band. CAVEAT: expiry rolled 29NOV26 → 30NOV26, so part of the IV move is a tenor roll. Wing-ask capture MISSED a 6th straight day (no 07:00 PT owner) — condition 2 unscored again. Verdict Dec 6.
   2026-11-28 (day-7, NULL — results/h110_iv_rise_lag.jsonl): IV FELL 7.42pp (no rise); index −1.06% passes the |r| gate but nothing to respond to. Wing-ask capture missed a 5th straight day (no 07:00 PT owner). Scored sessions stay 1 of 5 (Nov 25, R 0.433). GAP FLAG: no Nov 27 day-6 row exists in the file — the Nov 27 read never landed; treat as NULL (no clean IV-rise day) but the panel has a missing row. Verdict Dec 6.
   2026-11-27 (day-6, NULL — no read): no 10:00 AM ET wing-ask capture — 5th straight miss, no 07:00 PT read owner. The day's numbers would have passed the clean-rise gate arithmetically (IV +2.31pp ≥ +2.0, spot −0.57%), but the move spans an expiry roll (27NOV26 → 28NOV26) and the wing capture is missing, so the session is unscored; R_rise not computed. Scored sessions stay 1 of 5. Verdict Dec 6. PROCESS DEFECT: with 1 of 5 scored and 9 days left, the entry is heading for an underpowered verdict unless a 07:00 PT read owner is named (the 2h watch's 07:12 PT run is the natural owner, 12 min late).
@@ -3651,7 +3664,9 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Trade shape:** n/a (validation-track; a confirmed β < 0.75 with n ≥ 3 strengthens H-105's pre-arm bar; it does not itself open a trade).
 - **Catalyst:** daily NWS revisions through Dec 17.
 - **Source:** H-100 panel (results/h100_nws_temp_lag.jsonl) + the daily NWS forecast feed (S-064).
-- **Result:** 2026-11-30 (daily note — results/h111_large_revision_beta.jsonl): no large revision; NWS ΔF NYC +1, CHI +2, LAX +1, MIA +1 — all below the large-revision bar. Panel unchanged. Verdict Dec 17.
+- **Result:** 2026-12-01 (backfill — results/h111_large_revision_beta.jsonl): NYC is a large-revision event (|ΔF| +4 ≥ 3), β -2.48, screen PASS. Mean β now -0.32 (n=4: 0.50/0.56/0.15/-2.48) — still below the 0.75 under-response bar, but the swing is entirely the level-move confound (see H-100).
+  2026-12-02 (day-14 — results/h111_large_revision_beta.jsonl): no |ΔF| ≥ 3F events (max |ΔF| 1). Backfill+prospective mean β -0.32 (n=4) stands. Verdict Dec 17.
+  2026-11-30 (daily note — results/h111_large_revision_beta.jsonl): no large revision; NWS ΔF NYC +1, CHI +2, LAX +1, MIA +1 — all below the large-revision bar. Panel unchanged. Verdict Dec 17.
   2026-11-29 (day-7 — results/h111_large_revision_beta.jsonl): no |ΔF| ≥ 3°F events (max |ΔF| 1). Backfill mean β 0.40 (n=3) stands. Verdict Dec 17.
   2026-11-28 (day-6 — results/h111_large_revision_beta.jsonl): no large-revision events (max |ΔF| = 2 < 3). Backfill mean β 0.40 (n=3) stands. Verdict Dec 17.
   2026-11-27 (day-5 — results/h111_large_revision_beta.jsonl): no |ΔF| ≥ 3°F events (max CHI +2). Backfill mean beta 0.40 (n=3) stands. Verdict Dec 17.
@@ -3674,7 +3689,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Trade shape:** n/a (validation-track; pre-arm bar: a ≥8c pair edge on fresh-ZQ fairs triggers a trade-track follow-up — long Jan H25 YES at the ask, short Mar H25 YES at the bid).
 - **Catalyst:** fresh ZQ closes Nov 23–25 + Core PCE Nov 25 + payrolls Dec 4.
 - **Source:** the daily Fed-leg reads (snapshot_latest.json + the morning driver) + fedwatch_fallback.py ZQ strip (S-047).
-- **Result:** 2026-11-30 (daily note — results/h112_jan_mar_relative_value.jsonl): Jan 54.5, Mar 51.5 → spread 3.0c vs ZQ-implied 0.2c → gap +2.8c (was +1.8c). ZQ stale Nov 25. Verdict Dec 4.
+- **Result:** 2026-12-02 (day-9 — results/h112_jan_mar_rv.jsonl): spread 2.0c (Jan 63.5, Mar 61.5) vs ZQ-implied -5.0c → gap +7.0c (was +2.8c). The ZQ-implied spread moved 5.2c (0.2 → -5.0) while the observed spread moved only 1.0c (3.0 → 2.0) — the ZQ did the moving (H-096's pattern). Verdict Dec 4. H-138 entered today as the trade-track follow-up (trigger: gap ≥8c by Dec 4; gap is 1c short).
+  2026-11-30 (daily note — results/h112_jan_mar_relative_value.jsonl): Jan 54.5, Mar 51.5 → spread 3.0c vs ZQ-implied 0.2c → gap +2.8c (was +1.8c). ZQ stale Nov 25. Verdict Dec 4.
   2026-11-29 (day-7 — results/h112_jan_mar_rv.jsonl): spread 2.0c (Jan 53.5, Mar 51.5) vs ZQ-implied 0.2c → gap +1.8c (was +4.8c). ZQ benchmark is the Nov 25 last_good close (STALE). Verdict Dec 4.
   2026-11-28 (day-6 — results/h112_jan_mar_rv.jsonl): spread Jan−Mar 5.0c (was 4.0) vs ZQ-implied 0.2c → gap +4.8c (was +3.8). ZQ stale (Nov 25 last good). Verdict Dec 4.
   2026-11-27 (day-5 — results/h112_jan_mar_rv.jsonl): spread 4.0c (Jan 56.5, Mar 52.5) vs ZQ-implied 0.2c → gap +3.8c (unchanged). ZQ is the Nov 25 last_good close (Thanksgiving, no Nov 26 session). Verdict Dec 4.
@@ -3697,7 +3713,8 @@ Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi list
 - **Trade shape:** leg KXHIGH<CITY>-<YYMMMDD>-B<mid> (the invalidated lower 2°F bracket, e.g. B66.5 for 66–67°F), side buy NO, NO ask ≤ 75c (spread 3–5c typical), fee 2c at 70c (ceil), size 7 contracts (probationary cap $5), net edge +8c to +13c at execution, route IOC taker limit at the displayed NO ask within 60s of 12Z/18Z 1xxxx ingestion; if swept above 75c before fill, skip (no chasing). LIVE EXECUTION QUEUED behind a 10:00 PT (13:00 ET) KXHIGH read owne
```


## Review

### 1. BLOCKERs
* **`scanner/h119_morning_read.py` — `above_bracket` likely off by 1°F (steps by +1.0 instead of +2.0):**
  ```python
  def above_bracket(modal):
      n = float(modal[1:]) + 1.0
      return f"B{n:.1f}"
  ```
  Kalshi `KXHIGH*` brackets are 2°F wide (e.g. `hypotheses.md` H-105: `B48.5` is `48–49°F`). Adding `1.0` to `B75.5` produces `B76.5`, which is not a listed rung. In `warm_read`, `ticker not in tickers` will then trigger on every warm read, and `min(rungs, key=lambda b: abs(float(b[1:]) - float(bracket[1:])))` will tie-break `B76.5` back to `B75.5` (the `modal` bracket itself) as `nearest_listed_rung`, silently logging the wrong context quote.

### 2. MINORs & PONYTAIL
* **PONYTAIL (`scanner/h119_morning_read.py`):** `_list_brackets` and `_yes_quote` duplicate the exact same `except RuntimeError as e: if "429" in str(e): raise _HardStop from e; raise` block. Fine as-is, or collapse into a small helper if more Kalshi calls are added.

### 3. Missing Context
* `below_bracket` and `modal_bracket` in `scanner/h119_morning_read.py` are not in the diff, so we cannot verify whether `below_bracket` has the same `1.0` vs `2.0` step issue.
* `scanner/hypotheses.md` diff is truncated at the end.

VERDICT: BLOCKER
