# Code review — constructive-redteam-second-opinion-r6 (2026-11-21)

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
diff --git a/scanner/methodology.md b/scanner/methodology.md
index 49f42b6..7d6b919 100644
--- a/scanner/methodology.md
+++ b/scanner/methodology.md
@@ -65,7 +65,11 @@ lines before it may enter triage:
 - *Economics:* expected edge vs round-trip fees + spread, in cents, and
   the rough capacity. If the honest expected edge is inside the fee
   floor, the candidate dies at drafting.
-A candidate that cannot fill in all three dies at drafting and is noted
+A candidate that cannot fill in all three gets exactly one same-run
+revision to fill the gap (constructive red-team, §2): a pitch that
+fails the screen gets a one-line "what's missing" note with it, so the
+drafter can make that one revision in the same run. If it still cannot
+fill all three after that revision, it dies at drafting and is noted
 in one line in the daily report (dead, not recycled). The same bar
 applies to source proposals: a source must name the profitable edge it
 feeds, not just data we lack.
@@ -276,6 +280,71 @@ invalidation rule doesn't paper trade. (This is already our practice.)
    (2026-10-21, see §2c: required return is plus-EV after fees, not a
    multiple of fee drag).
 
+**Constructive red-team (2026-11-20, Vinny-approved revamp).** The
+red-team is a substantive gate, but its old job was only to kill — and
+its instrument was broken: `second_opinion.py` fed Gemini a truncated
+caricature of the thesis (header + ~14 lines), and three of the four
+red-team EXITs (T-014, T-015, T-017) were artifacts of that truncation.
+Two fixes, both live in `scanner/second_opinion.py`:
+- *Full text.* The red-team (and fair) prompt now carries the entire
+  thesis section, untruncated. The truncation question is retired
+  permanently — no more full-text re-runs to second-guess a verdict.
+- *Three-way verdict.* KILL | REVISE | PASS (old EXIT = KILL, old clean
+  KEEP = PASS). The critic must (a) name the fatal flaw that kills a
+  dead idea, (b) steelman the live core of a salvageable idea, and (c)
+  name the exact repair that would make it testable. On REVISE it gives
+  a structured repair list — each repair with PROBLEM (what is wrong),
+  FIX (the exact change to the thesis, numbers, or evidence), and
+  VERIFY (how the re-check will confirm the fix: which number, read,
+  or ledger row). The verdict and the repair list are read from a
+  fenced ```json block at the end of the reply
+  (`{"verdict": ..., "repairs": [...]}`), never from
+  prose: quoted verdicts in the critique ("VERDICT: PASS" in a quote,
+  "KEEP in PAPER") cannot be mistaken for the verdict. Only the block
+  whose closing fence ends the reply is parsed — never an earlier
+  quoted block — which is why the parser is stdlib `json.loads` plus
+  validation and nothing else.
+  `parse_redteam_verdict()` parses that block and logs verdict + repairs
+  to `results/second_opinion.jsonl`; a reply with no valid JSON block,
+  or a verdict outside KILL/REVISE/PASS, is NO VERDICT, never a pass
+  — do not arm on it.
+- *One-revision rule.* Round 1 REVISE → the proposer revises ONCE per
+  the repair list → round 2 re-scores (`--redteam-round 2`, where
+  REVISE is not available). Round 2 is gated on the journal: it only
+  runs after a logged round-1 REVISE for that thesis, and Gemini
+  re-checks each round-1 repair's VERIFY item against the revised
+  thesis — a blind re-check, or re-running round 2 after a KILL until
+  a stochastic PASS lands, is not a re-score. A second failure is
+  KILL. No third round.
+  PASS is the only verdict that clears the red-team bar; REVISE holds
+  the thesis in PAPER until the revision is re-scored PASS, KILL closes
+  it as not armed.
+
+Where it applies:
+- (i) *Thesis red-team before arming.* §2 bar 5 and §2b(b) now read
+  "PASS", not just "no fatal flaw": a REVISE is a hold, not a clean
+  pass, until the one revision clears round 2.
+- (ii) *Role-swap loop.* Muse red-teams Carbon's proposals with
+  repairs on the (a)–(g) rubric; Carbon revises once; Muse re-scores.
+  The daily job's role-swap step (step 3c) is updated to this
+  one-revision loop — a Carbon proposal that fails its re-score is
+  dead for the run, not re-proposed with a friendlier framing.
+- (iii) *Flash triage.* Flash keeps ranking pitches; it does not run
+  the repair loop. A pitch failing the viability screen gets the
+  one-line "what's missing" note (§1) so the drafter can revise it
+  once in the same run.
+- *Weekly check.* The same verdicts apply to the weekly red-team on
+  LIVE-ARMED theses; KILL on an open position means the position has
+  lost its edge and the thesis's own invalidation/exit rules govern
+  (per §6 T2) — it does not require the idea itself to be wrong.
+- *Planned companion (revamp item 12a, not yet built):* a mechanical
+  gate check by script — bayes math, cap math, guard consistency —
+  that runs BEFORE Gemini sees the thesis. A thesis failing the
+  mechanical gate goes back for revision without spending a red-team
+  run. Until it exists, the red-team prompt's citation requirement
+  (every reason must cite a ledger row, thesis line, or context quote)
+  is the backstop against unverified numbers.
+
 **ARMED:** live trading inside the hard guardrails (§6: 5%-of-portfolio
 position cap with factor buckets, daily loss kill (max($10, 10% of portfolio)), kill switch).
 Every order needs the thesis id; the thesis must be listed LIVE-ARMED.
@@ -365,7 +434,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
 fees, P(theta>0) >=70%, Monte Carlo P(loss>5% of portfolio) <=5%,
 factor-bucket/half-size gates), AND (b) a fresh Gemini red-team pass on the thesis finds no
 fatal flaw (via `second_opinion.py`, full transcript in `gemini_logs/`,
-verdict journaled). Borderline gates don't block and don't queue —
+verdict journaled) — under the constructive red-team (§2), PASS is the
+only clearing verdict; a REVISE holds the thesis in PAPER until the one
+revision is re-scored PASS, and a KILL closes it as not armed. Borderline gates don't block and don't queue —
 they downshift: a narrowly-missed numeric gate keeps the thesis in
 PAPER while more observations accrue and re-evaluates each run; a
 red-team flag short of clean keeps it in PAPER until the flag is
diff --git a/scanner/second_opinion.py b/scanner/second_opinion.py
index f0286eb..4ebe920 100644
--- a/scanner/second_opinion.py
+++ b/scanner/second_opinion.py
@@ -3,7 +3,14 @@
 
 Two modes, both reading the thesis text from scanner/theses.md:
   fair     independent fair-value probability per (thesis, ticker)
-  redteam  steelman the case AGAINST the thesis / open position
+  redteam  constructive red-team on the thesis (full text): verdict
+           KILL | REVISE | PASS, with a structured repair list on
+           REVISE. Round 1 -> proposer revises once -> round 2
+           re-scores (--redteam-round 2); a second failure is KILL,
+           no third round. Round 2 is gated on a logged round-1 REVISE
+           and re-checks that round's repairs. Old (pre-2026-11-20)
+           transcripts used KEEP/EXIT/REDUCE; that mapping is for human
+           readers only — the parser accepts only KILL/REVISE/PASS.
   weekly   redteam on all LIVE-ARMED theses + fair on every unsettled
            absolute-probability ledger row (T-001/T-002/T-005/T-009),
            recording Gemini's fairs as T-NNN-gemini rows in calibration.jsonl
@@ -17,6 +24,8 @@ Usage:
       --market 0.42 --context "nowcast 0.22 (2026-10-02)"
   second_opinion.py --thesis T-007 --mode redteam \\
       --context "live +5 YES @ 68.6 on 29FEB01-T1.5; pair gap 23.5c"
+  second_opinion.py --thesis T-007 --mode redteam --redteam-round 2 \\
+      --context "revised per round-1 repair list"
   second_opinion.py weekly
 """
 import argparse
@@ -59,12 +68,107 @@ def thesis_text(thesis_id):
                   text, re.M | re.S)
     if not m:
         raise SystemExit(f"thesis {thesis_id} not found in theses.md")
-    # trim the run-note avalanche: keep the header block (hypothesis, edge,
-    # trigger, size, invalidation) plus the first ~40 lines
-    section = m.group(0).strip()
-    lines = section.splitlines()
-    head = [l for l in lines if l.startswith(("-", "**", "##"))][:14]
-    return "\n".join(head)[:3000]
+    # Full section, untruncated (revamp 2026-11-20, item 1). The old version
+    # kept only the header block + first ~14 lines (~3000 chars); Gemini then
+    # judged a truncated caricature, and three of four red-team EXITs
+    # (T-014/T-015/T-017) were artifacts of that truncation. The run-note
+    # avalanche inside a section is noise, but silently dropping it cost
+    # more than the tokens it saved — pass everything and let the model
+    # weigh it.
+    return m.group(0).strip()
+
+
+# Constructive red-team verdicts (revamp 2026-11-20, Vinny-approved).
+# KILL  = dead idea, or (open live position) a sound thesis whose
+#         position has lost its edge. No revision round. (Old EXIT.)
+# REVISE = salvageable: steelman the live core, give a structured repair
+#         list; the proposer revises once and the critic re-scores.
+# PASS  = clean: no fatal flaw, no repair needed. (Old KEEP / clean.)
+# The machine-readable verdict comes from a fenced ```json block at the
+# end of the reply (see parse_redteam_verdict). The old KEEP/REDUCE/EXIT
+# words are NOT accepted: the prompt never requests them, and matching
+# them live turned "VERDICT: KEEP in PAPER" into a PASS. Old transcripts
+# are human-read only; no code path parses them.
+REDTEAM_VERDICTS = ("KILL", "REVISE", "PASS")
+
+# The verdict block, anchored to end-of-reply: the fenced ```json block
+# whose closing fence is the last thing in the reply (modulo trailing
+# whitespace). Only that block is ever parsed — never an earlier quoted
+# block, and never a bare fallback after a syntax error — so a malformed
+# or truncated final block yields NO VERDICT instead of a quoted PASS.
+JSON_BLOCK_RE = re.compile(
+    r"```(?:json)?\s*((?:(?!```).)*?)\s*```\s*\Z", re.S | re.I)
+
+
+def _normalize_repairs(raw):
+    """Normalize a JSON repairs value to [{problem, fix, verify}]."""
+    repairs = []
+    if not isinstance(raw, list):
+        return repairs
+    for r in raw:
+        if not isinstance(r, dict):
+            continue
+        # Keys are case-insensitive ("PROBLEM" from step-4 prose habits).
+        low = {str(k).lower(): v for k, v in r.items()}
+        rep = {"problem": str(low.get("problem") or ""),
+               "fix": str(low.get("fix") or ""),
+               "verify": str(low.get("verify") or "")}
+        if any(v.strip() for v in rep.values()):
+            repairs.append(rep)
+    return repairs
+
+
+def parse_redteam_verdict(response):
+    """Parse a constructive red-team reply into verdict + repair list.
+
+    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
+    The verdict and repairs are read ONLY from the trailing fenced
+    ```json block: {"verdict": ..., "repairs": [...]}. Prose verdicts
+    are never parsed. A reply with no valid trailing JSON block, or a
+    verdict outside KILL/REVISE/PASS, returns verdict None — callers
+    must treat that as "no verdict, do not arm" (never as a clean pass).
+    Repairs are kept only on REVISE; KILL/PASS log repairs: [].
+    """
+    data = None
+    m = JSON_BLOCK_RE.search(response)
+    if m:
+        try:
+            data = json.loads(m.group(1))
+        except (json.JSONDecodeError, ValueError):
+            data = None
+    if data is None and "```" not in response:
+        # The model may reply with bare JSON and no fences at all.
+        try:
+            data = json.loads(response.strip())
+        except (json.JSONDecodeError, ValueError):
+            data = None
+    if not isinstance(data, dict):
+        return {"verdict": None, "repairs": []}
+    verdict = data.get("verdict")
+    verdict = verdict.upper() if isinstance(verdict, str) else None
+    if verdict not in REDTEAM_VERDICTS:
+        return {"verdict": None, "repairs": []}
+    repairs = _normalize_repairs(data.get("repairs")) if verdict == "REVISE" else []
+    return {"verdict": verdict, "repairs": repairs}
+
+
+def latest_redteam_record(thesis):
+    """Latest red-team journal row for a thesis, or None.
+
+    Used to gate round 2: a re-score is only meaningful after a logged
+    round-1 REVISE, and the re-check needs that round's repairs.
+    """
+    if not LOG.exists():
+        return None
+    rec = None
+    for line in LOG.read_text().splitlines():
+        try:
+            row = json.loads(line)
+        except (json.JSONDecodeError, ValueError):
+            continue
+        if row.get("mode") == "redteam" and row.get("thesis") == thesis:
+            rec = row
+    return rec
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -134,7 +238,10 @@ def cmd_fair(a):
         "Give YOUR independent fair probability (0 to 1) that the YES outcome "
         "happens, using your own reasoning from the thesis and public "
         "information. Do not anchor on the team's number; if you disagree, "
-        "say so and why.\n"
+        "say so and why. The thesis text below includes run notes that may "
+        "quote the team's past fairs or prior Gemini estimates — ignore "
+        "all of them; reason from the thesis mechanism and public "
+        "information only.\n"
         'Reply ONLY with JSON: {"fair_prob": 0.xx, "reasoning": "one or two sentences"}'
     )
     out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
@@ -178,33 +285,135 @@ def cmd_fair(a):
 
 def cmd_redteam(a):
     th = thesis_text(a.thesis)
+    rnd = getattr(a, "redteam_round", 1) or 1
     ctx_lines = []
     for r in ledger_rows(a.thesis):
         ctx_lines.append(
             f"- {r['ticker']}: team fair {r['fair_prob']:.3f}, "
             f"market {r['market_prob']:.3f} (recorded {r['recorded_at'][:10]})"
         )
+    # Constructive red-team: the critic's job is not just to kill. On a
+    # dead idea it names the fatal flaw; on a salvageable idea it
+    # steelmans the live core and gives the exact repair that would make
+    # it testable. Two rounds by design: round 1 -> if REVISE, the
+    # proposer revises ONCE -> round 2 re-scores; a second failure is
+    # KILL (no third round).
+    round1_checks = ""
+    if rnd == 2:
+        # Round 2 is gated on the journal: it only runs after a logged
+        # round-1 REVISE for this thesis, and Gemini re-checks that
+        # round's repairs (each VERIFY item) against the revised thesis.
+        # This stops blind re-checks and verdict shopping (re-running
+        # round 2 after a KILL until a stochastic PASS lands).
+        prev = latest_redteam_record(a.thesis)
+        if prev is None or (prev.get("round"), prev.get("verdict")) != (1, "REVISE"):
+            raise SystemExit(
+                f"--redteam-round 2 for {a.thesis} needs a logged round-1 "
+                "REVISE in results/second_opinion.jsonl; got "
+                f"{None if prev is None else (prev.get('round'), prev.get('verdict'))}. "
+                "Run round 1 first (or re-run it after revising).")
+        reps = [r for r in (prev.get("repairs") or []) if isinstance(r, dict)]
+        if reps:
+            lines = "\n".join(
+                f"- PROBLEM: {r.get('problem', '')} | FIX: {r.get('fix', '')} "
+                f"| VERIFY: {r.get('verify', '')}" for r in reps)
+            round1_checks = (
+                "ROUND-1 REPAIRS TO VERIFY (from the logged round-1 REVISE "
+                "verdict — check EACH one against the revised thesis "
+                "above):\n" + lines + "\nFor each repair, apply its VERIFY "
+                "check. If any repair is not fixed, that flaw survives "
+                "and the verdict is KILL.\n\n")
+        else:
+            round1_checks = (
+                "ROUND-1 REPAIRS TO VERIFY: none were recorded in round 1 "
+                "— re-score the revised thesis as a whole.\n\n")
+    # One verdict step, parameterized by round. The repairs live ONLY in
+    # the JSON block (no separate prose step 4): writing them twice
+    # wasted output budget and risked mid-JSON truncation.
+    allowed = "KILL | PASS" if rnd == 2 else "KILL | REVISE | PASS"
+    repairs_schema = ('"repairs": []' if rnd == 2 else
+                      '"repairs": [{"problem": "...", "fix": "...", "verify": "..."}]')
+    final_note = ("This is the SECOND and FINAL round: the proposer has "
+                  "already used its one revision, so REVISE is not "
+                  "available — if a flaw survives, it is KILL. "
+                  if rnd == 2 else
+                  "REVISE = salvageable core with a repair list; the "
+                  "proposer gets exactly one revision, then a re-score. ")
+    verdict_step = (
+        "4. End your reply with a fenced ```json block, exactly:\n"
+        f'```json\n{{"verdict": "{allowed}", {repairs_schema}}}\n'
+        "```\n"
+        "Each repair has three fields — problem: what is wrong; fix: the "
+        "exact change to the thesis, numbers, or evidence that fixes it; "
+        "verify: how the re-check will confirm the fix (which number, "
+        "read, or ledger row). Empty repairs list unless the verdict is "
+        "REVISE. "
+        f"{final_note}"
+        "KILL = dead idea (fatal flaw, nothing salvageable) or, for an "
+        "open live position, a sound thesis whose position has lost its "
+        "edge. PASS = clean: no fatal flaw, no repair needed. "
+        "The verdict value must be exactly one of the listed words — no "
+        "other words. The JSON block is the machine-readable verdict; "
+        "write the verdict ONLY there, not as a prose VERDICT line.\n"
+    )
     prompt = (
-        "You are a red-team reviewer. Steelman the case AGAINST this trading thesis.\n"
-        f"THESIS:\n{th}\n\n"
+        "You are a constructive red-team reviewer (adversarial "
+        "collaboration, not just a gate). Steelman the case AGAINST this "
+        "trading thesis, then say what would save it.\n"
+        f"THESIS (full text):\n{th}\n\n"
         f"CURRENT STATE:\n{chr(10).join(ctx_lines) or '- no ledger rows'}\n"
         f"- Extra context: {a.context or 'none'}\n\n"
-        "List the 2-4 strongest concrete reasons this thesis could be wrong "
-        "or the position could lose money. Be specific, not generic. Each reason "
-        "MUST cite the exact evidence it disputes: quote the ledger row (ticker, "
-        "team fair, market, recorded date), the thesis text, or the extra context "
-        "above that you are challenging, e.g. '[cites: T-009 KXCPI-26OCT-T0.3, "
-        "team fair 0.247, market 0.245, recorded 2026-10-07]'. A reason that does "
-        "not point at a specific row, line, or quote above is not a reason; drop "
-        "it. End with one line: VERDICT: KEEP | REDUCE | EXIT, plus one sentence "
-        "naming which cited rows drive the verdict.\n"
-        "Keep the whole reply under 250 words."
+        f"{round1_checks}"
+        "NOTE: if this thesis has an open live position, KILL also covers "
+        "a sound thesis whose position has lost its edge — name the "
+        "position, not the idea, as the fatal flaw (e.g. 'FATAL FLAW: "
+        "pair gap closed to 2c; no live edge remains').\n\n"
+        "1. List the 2-4 strongest concrete reasons this thesis could be "
+        "wrong or the position could lose money. Be specific, not generic. "
+        "Each reason MUST cite the exact evidence it disputes: quote the "
+        "ledger row (ticker, team fair, market, recorded date), the thesis "
+        "text, or the extra context above that you are challenging, e.g. "
+        "'[cites: T-009 KXCPI-26OCT-T0.3, team fair 0.247, market 0.245, "
+        "recorded 2026-10-07]'. A reason that does not point at a specific "
+        "row, line, or quote above is not a reason; drop it.\n"
+        "2. FATAL FLAW: if the idea is dead — or, for an open live "
+        "position, if the position has lost its edge — name the single "
+        "flaw that kills it, in one line starting 'FATAL FLAW:'. If no "
+        "flaw is fatal, write 'FATAL FLAW: none'.\n"
+        "3. LIVE CORE: steelman the salvageable core in 1-2 sentences, "
+        "starting 'LIVE CORE:'. If there is nothing salvageable, write "
+        "'LIVE CORE: none'.\n"
+        f"{verdict_step}"
+        "Keep the whole reply under 400 words."
     )
     out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
-                 label=f"redteam-{a.thesis}")
-    log_call({"mode": "redteam", "thesis": a.thesis,
+                 label=f"redteam-{a.thesis}-r{rnd}")
+    parsed = parse_redteam_verdict(out)
+    # Belt-and-braces: REVISE is unavailable in the final round, so a
+    # round-2 REVISE is KILL — coerced BEFORE logging, so the journal
+    # never records a "REVISE" that invites another revision. Clear the
+    # repairs too: a KILL logs repairs: [].
+    if rnd == 2 and parsed["verdict"] == "REVISE":
+        parsed["verdict"] = "KILL"
+        parsed["repairs"] = []
+    log_call({"mode": "redteam", "thesis": a.thesis, "round": rnd,
+              "verdict": parsed["verdict"], "repairs": parsed["repairs"],
               "prompt_ctx": a.context, "response": out})
-    print(f"--- red team: {a.thesis} ---\n{out}\n")
+    print(f"--- red team: {a.thesis} (round {rnd}/2) ---\n{out}\n")
+    if parsed["verdict"] is None:
+        print("WARNING: no parseable JSON verdict block — treat as NO "
+              "VERDICT, not a clean pass. Do not arm on this run.")
+    else:
+        print(f"parsed verdict: {parsed['verdict']}"
+              + (f" ({len(parsed['repairs'])} repair(s))"
+                 if parsed["verdict"] == "REVISE" else ""))
+        if parsed["verdict"] == "REVISE" and not parsed["repairs"]:
+            print("WARNING: REVISE verdict with no parseable repairs — "
+                  "the proposer has nothing concrete to revise; treat the "
+                  "repair list as missing, not as a clean pass.")
+        elif parsed["verdict"] == "REVISE":
+            print("next step: proposer revises ONCE per the repair list, "
+                  f"then re-run with --redteam-round {rnd + 1}.")
 
 
 def live_yes_mid(ticker):
@@ -273,6 +482,11 @@ def main():
     ap.add_argument("--thinking-level", default=None,
                     choices=["minimal", "low", "medium", "high"],
                     help="gemini reasoning effort; omit for the model default")
+    ap.add_argument("--redteam-round", type=int, default=1,
+                    choices=[1, 2],
+                    help="constructive red-team round: 1 (default) or 2 "
+                    "(final re-score after the proposer's one revision; "
+                    "REVISE is not available in round 2)")
     ap.add_argument("--record-calibration", action="store_true",
                     help="with --mode fair: upsert T-NNN-gemini row in calibration ledger")
     ap.add_argument("command", nargs="?", choices=["weekly"])

```


## Review

### 1. BLOCKERs

1. **Round-2 `NO VERDICT` permanently locks out `--redteam-round 2` and strands Round-1 repairs** (`scanner/second_opinion.py`):
   ```python
        if row.get("mode") == "redteam" and row.get("thesis") == thesis:
            rec = row
   ```
   ```python
        prev = latest_redteam_record(a.thesis)
        if prev is None or (prev.get("round"), prev.get("verdict")) != (1, "REVISE"):
            raise SystemExit(
                f"--redteam-round 2 for {a.thesis} needs a logged round-1 "
                "REVISE in results/second_opinion.jsonl; got "
                f"{None if prev is None else (prev.get('round'), prev.get('verdict'))}. "
                "Run round 1 first (or re-run it after revising).")
   ```
   ```python
    log_call({"mode": "redteam", "thesis": a.thesis, "round": rnd,
              "verdict": parsed["verdict"], "repairs": parsed["repairs"],
              "prompt_ctx": a.context, "response": out})
   ```
   `log_call` records `{"round": 2, "verdict": None, "repairs": []}` unconditionally when Gemini's Round-2 output fails JSON parsing (e.g., output truncation or trailing word-count text after ```` ``` ````). `latest_redteam_record()` then returns `(2, None)`, so retrying `--redteam-round 2` raises `SystemExit` and buries the Round-1 `repairs` list. Skip `round == 2 and verdict is None` rows (or all `verdict is None` rows) when resolving the gating verdict in `latest_redteam_record()`.

2. **Unchecked Round-1 default + misleading error message bypass the journal gate on the live-arming path** (`scanner/second_opinion.py`):
   ```python
    rnd = getattr(a, "redteam_round", 1) or 1
   ```
   ```python
                "Run round 1 first (or re-run it after revising).")
   ```
   `rnd == 1` never inspects `latest_redteam_record(a.thesis)`, and Round 2's error message explicitly tells callers (including automated Muse/Carbon agents) to `"re-run it [round 1] after revising"`. Calling `--mode redteam` without `--redteam-round 2` after a logged `(1, "REVISE")` silently runs a blind Round 1 (omitting `round1_checks` repair verification and re-enabling `REVISE`), and calling it after `(1, "KILL")` or `(2, "KILL")` permits post-KILL verdict shopping while still writing `"verdict": "PASS"` to `results/second_opinion.jsonl` (arming gate §2b). Fix the message (never advise re-running Round 1 after revising/KILL) and guard `rnd == 1` when `prev` is `(1, "REVISE")` (and after `KILL` unless explicitly reset/weekly).

3. **Repair-less `REVISE` logs a valid Round-1 `REVISE` and unlocks a blind Round-2 re-score** (`scanner/second_opinion.py`):
   ```python
    repairs = _normalize_repairs(data.get("repairs")) if verdict == "REVISE" else []
    return {"verdict": verdict, "repairs": repairs}
   ```
   ```python
        else:
            round1_checks = (
                "ROUND-1 REPAIRS TO VERIFY: none were recorded in round 1 "
                "— re-score the revised thesis as a whole.\n\n")
   ```
   When Round 1 parses `"verdict": "REVISE"` with empty/unparseable `repairs`, lines 410–413 warn `"treat the repair list as missing"`, yet `log_call` still writes `(round=1, verdict="REVISE", repairs=[])`, enabling `--redteam-round 2` to run the `else` branch above — a blind re-check that `methodology.md` explicitly forbids (*"a blind re-check ... is not a re-score"*) and that can log a clearing `"PASS"`. Treat `verdict == "REVISE"` with empty `repairs` as `verdict: None`.

---

### 2. MINORs

1. **Unhandled `TypeError` in `parse_redteam_verdict` if `gemini()` returns `None`** (`scanner/second_opinion.py`):
   ```python
    m = JSON_BLOCK_RE.search(response)
   ```
   With `google-genai` (`--thinking-level`) and untruncated `thesis_text()`, `response.text` can be `None` when thinking tokens exhaust output budget or safety filters trigger. Old `cmd_redteam` only passed `out` to `log_call` and `print`; `JSON_BLOCK_RE.search(None)` raises `TypeError` and will abort `weekly` mid-batch before `calibration.jsonl` fairs are recorded. Guard with `if not isinstance(response, str): return {"verdict": None, "repairs": []}`.

2. **Prompt places word-count instruction after `"End your reply with a fenced ```json block"`** (`scanner/second_opinion.py`, lines 343–344, 386–387):
   Putting `"Keep the whole reply under 400 words."` after `verdict_step` encourages models to append `(312 words)` after the closing fence, failing `JSON_BLOCK_RE`'s `\s*\Z` anchor and producing `NO VERDICT`. Move the word-limit line above Step 4.

3. **Internal prompt contradictions in Round 2** (`scanner/second_opinion.py`, lines 346–354, 359):
   When `rnd == 2`, the prompt still asks the model to `"say what would save it"` (line 359), explains the three `repairs` fields and `"Empty repairs list unless the verdict is REVISE"` right before saying `REVISE` is unavailable, and defines `KILL = dead idea (fatal flaw, nothing salvageable)` even though Round 2 requires `KILL` when any Round-1 repair's `VERIFY` check fails on an otherwise salvageable thesis.

---

### 2b. PONYTAIL pass

1. **Delete bare-JSON fallback (`scanner/second_opinion.py`, lines 137–142):**
   `if data is None and "```" not in response: json.loads(response.strip())` contradicts both `methodology.md` (*"Only the block whose closing fence ends the reply is parsed"*) and `parse_redteam_verdict`'s docstring (*"read ONLY from the trailing fenced ```json block"*). A bare-JSON reply means the model skipped Steps 1–3 (`FATAL FLAW`, `LIVE CORE`, cited critique). Delete lines 137–142.

2. **Collapse `_normalize_repairs` and delete both empty-repair `REVISE` branches (`scanner/second_opinion.py`, lines 103–118, 325–329, 410–413):**
   *(Also hides correctness risk — see BLOCKER #3.)* `_normalize_repairs` is a 16-line single-use helper doing speculative case-folding (`"from step-4 prose habits"`, when prose step 4 does not exist). Inline a 4-line dict comprehension in `parse_redteam_verdict`, return `{"verdict": None, "repairs": []}` if `verdict == "REVISE" and not repairs`, and delete `_normalize_repairs`, lines 325–329 (`else: round1_checks = ...`), and lines 410–413 (`WARNING: REVISE verdict with no parseable repairs...`) (~28 lines saved).

3. **Deduplicate revamp narrative in comments (`scanner/second_opinion.py`, lines 6–13, 71–77, 81–98, 295–307):**
   The T-014/T-015/T-017 truncation history and protocol rationale in `methodology.md` are repeated four times in `second_opinion.py`. Collapse to a one-line pointer to `scanner/methodology.md §2` (~35 lines saved).

---

### 3. Cannot judge from the diff alone

1. **Downstream consumers of `results/second_opinion.jsonl`, `gemini_logs/`, and stdout** (`bayes_arm.py`, daily role-swap runner step 3c): Cannot verify whether any script still greps `VERDICT: KEEP | REDUCE | EXIT` from `response` or reads the new `"verdict"` field without checking `verdict == "PASS"` + freshness + thesis revision state.
2. **`cmd_weekly` (`scanner/second_opinion.py`, outside diff hunks):** Cannot see how `cmd_weekly` invokes `cmd_redteam`, whether it parses verdicts/stdout, or how a weekly Round-1 run on a `LIVE-ARMED` thesis interacts with an existing `(1, "REVISE")` row in `second_opinion.jsonl`.
3. **`gemini()` implementation and `max_output_tokens` (`scanner/second_opinion.py`, outside diff hunks):** With untruncated `thesis_text()` and a larger (~400-word) reply whose JSON block sits at the very end, a tight `max_output_tokens` (especially shared with thinking tokens) will truncate mid-JSON and return `NO VERDICT`.
4. **`thesis_text()` section-boundary regex (`scanner/second_opinion.py`, lines ~60–67):** Removing `[:14]` / `[:3000]` means if the regex relies on a lookahead for the next `^## T-` header, the last thesis in `theses.md` (or one preceding a non-`T-NNN` appendix section) will capture through EOF.

VERDICT: BLOCKER
