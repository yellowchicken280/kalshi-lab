# Code review — constructive-redteam-second-opinion-r10 (2026-11-21)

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
index 49f42b6..4399704 100644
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
@@ -276,6 +280,86 @@ invalidation rule doesn't paper trade. (This is already our practice.)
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
+  validation and nothing else. That three-way verdict is the ARMING
+  verdict. A live-position check (scope "position", e.g. the weekly
+  check) is binary — KILL | PASS only, single-round, no repair list
+  and no re-score: a position either still has edge or it doesn't,
+  and a REVISE reply to a position check is NO VERDICT.
+  `parse_redteam_verdict()` parses that block and logs verdict + repairs
+  to `results/second_opinion.jsonl`; a reply with no valid JSON block,
+  or a verdict outside KILL/REVISE/PASS, is NO VERDICT, never a pass
+  — do not arm on it.
+- *One-revision rule.* Round 1 REVISE → the proposer revises ONCE per
+  the repair list → round 2 re-scores (`--redteam-round 2`, where
+  REVISE is not available). Round 2 (arming scope) is gated on the
+  journal: it only runs after a logged round-1 REVISE for that thesis, and Gemini
+  re-checks each round-1 repair's VERIFY item against the revised
+  thesis — a blind re-check, or re-running round 2 after a KILL until
+  a stochastic PASS lands, is not a re-score. A second failure is
+  KILL. No third round. The arming journal gates both directions: round 1
+  refuses to re-run after a REVISE (revise, then run round 2) or after
+  a KILL (the thesis is closed), so no verdict can be shopped for.
+  `--allow-fresh` bypasses either round-1 guard (after a REVISE or
+  after a KILL) for a genuinely revised thesis or a fresh check, and
+  the bypass is recorded in the journal. A REVISE with no complete
+  repairs is NO VERDICT, not a verdict — it cannot unlock round 2 —
+  and a failed run (NO VERDICT) never blocks a retry: the gate reads
+  the latest *decisive* record. (PASS is the only verdict that clears
+  the bar; see (i) and §2b.)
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
+- *Weekly check.* The weekly red-team on LIVE-ARMED theses is a
+  position check: KILL | PASS only, single-round (no REVISE, no round
+  2, never journal-gated). KILL on an open position means the position
+  has lost its edge and the thesis's own invalidation/exit rules govern
+  (per §6 T2) — it does not require the idea itself to be wrong.
+  Weekly and other live-position checks are logged with scope
+  "position" (`--scope position`): a position KILL never closes the
+  thesis and never blocks a later arming round — only "arming"-scope
+  verdicts gate arming.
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
@@ -365,7 +449,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
index f0286eb..ec461dd 100644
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
@@ -15,8 +22,10 @@ Logs every call to results/second_opinion.jsonl (gitignored).
 Usage:
   second_opinion.py --thesis T-009 --ticker KXCPI-26OCT-T0.3 --mode fair \\
       --market 0.42 --context "nowcast 0.22 (2026-10-02)"
-  second_opinion.py --thesis T-007 --mode redteam \\
+  second_opinion.py --thesis T-007 --mode redteam --scope position \\
       --context "live +5 YES @ 68.6 on 29FEB01-T1.5; pair gap 23.5c"
+  second_opinion.py --thesis T-007 --mode redteam --redteam-round 2 \\
+      --context "revised per round-1 repair list"
   second_opinion.py weekly
 """
 import argparse
@@ -59,12 +68,135 @@ def thesis_text(thesis_id):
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
+def parse_redteam_verdict(response, rnd=1, allow_revise=True):
+    """Parse a constructive red-team reply into verdict + repair list.
+
+    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
+    The verdict and repairs are read ONLY from the trailing fenced
+    ```json block: {"verdict": ..., "repairs": [...]}. Prose verdicts
+    are never parsed, and a bare-JSON reply with no fences is not
+    accepted either (it means the model skipped the cited critique).
+    A reply with no valid trailing JSON block, a verdict outside
+    KILL/REVISE/PASS, or a REVISE with no complete repairs returns
+    verdict None — callers must treat that as "no verdict, do not arm"
+    (never as a clean pass). Repairs are kept only on REVISE; KILL/PASS
+    log repairs: []. In round 2, REVISE is coerced to KILL HERE, before
+    the repairs check: the round-2 prompt asks for "repairs": [], so a
+    round-2 REVISE would otherwise parse as NO VERDICT and leave round
+    2 unlocked for unlimited retries. When allow_revise is False
+    (position checks: single-round KILL|PASS, no revision loop), a
+    REVISE is NO VERDICT — there is nothing to revise it through.
+    """
+    if not isinstance(response, str):
+        return {"verdict": None, "repairs": []}
+    data = None
+    m = JSON_BLOCK_RE.search(response)
+    if m:
+        try:
+            data = json.loads(m.group(1))
+        except (json.JSONDecodeError, ValueError):
+            data = None
+    if not isinstance(data, dict):
+        return {"verdict": None, "repairs": []}
+    verdict = data.get("verdict")
+    verdict = verdict.strip().upper() if isinstance(verdict, str) else None
+    if verdict not in REDTEAM_VERDICTS:
+        return {"verdict": None, "repairs": []}
+    if verdict == "REVISE" and rnd == 2:
+        return {"verdict": "KILL", "repairs": []}
+    if verdict == "REVISE" and not allow_revise:
+        return {"verdict": None, "repairs": []}
+    repairs = []
+    if verdict == "REVISE":
+        raw = data.get("repairs")
+        if not isinstance(raw, list) or not raw:
+            # A REVISE with nothing to revise is not a verdict: it
+            # would otherwise unlock a blind round-2 re-score.
+            return {"verdict": None, "repairs": []}
+        for r in raw:
+            if not isinstance(r, dict):
+                return {"verdict": None, "repairs": []}
+            # Keys are case-insensitive ("PROBLEM" from prose habits).
+            low = {str(k).lower(): v for k, v in r.items()}
+            rep = {}
+            for k in ("problem", "fix", "verify"):
+                v = low.get(k)
+                # All three fields are required on EVERY repair, as
+                # non-empty STRINGS: a non-string ("verify": true,
+                # "fix": 1) must not be coerced to "True"/"1" and pass.
+                # A dropped or unverifiable repair would never be
+                # checked in round 2 (the re-score only verifies logged
+                # repairs), so a malformed item voids the whole REVISE
+                # — retry round 1 cleanly.
+                if not isinstance(v, str) or not v.strip():
+                    return {"verdict": None, "repairs": []}
+                rep[k] = v
+            repairs.append(rep)
+    return {"verdict": verdict, "repairs": repairs}
+
+
+def _latest_decisive_redteam(thesis):
+    """Latest DECISIVE ARMING-scope red-team journal row, or None.
+
+    Internal-only (hence the underscore): it answers "what is the
+    latest arming decision for this thesis", not "what is the latest
+    red-team row". Rows with verdict None (unparseable reply) are
+    skipped: they record a failed run, not a decision. Without this,
+    a failed round-2 run would log (2, None) and permanently lock
+    round 2 out, stranding the round-1 repairs. Position-scope rows
+    (weekly/live-position checks) are excluded entirely: a position
+    KILL must never gate the arming path or close the thesis. Callers
+    needing the latest raw row (e.g. an arming check after a failed
+    fresh run) must read the journal directly — this helper's None-
+    skipping would return a STALE PASS in that case.
+    """
+    if not LOG.exists():
+        return None
+    rec = None
+    for line in LOG.read_text().splitlines():
+        try:
+            row = json.loads(line)
+        except (json.JSONDecodeError, ValueError):
+            continue
+        if not isinstance(row, dict):
+            continue
+        if (row.get("mode") == "redteam" and row.get("thesis") == thesis
+                and row.get("scope", "arming") == "arming"
+                and row.get("verdict") is not None):
+            rec = row
+    return rec
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -134,7 +266,10 @@ def cmd_fair(a):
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
@@ -178,33 +313,213 @@ def cmd_fair(a):
 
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
+    # KILL (no third round). ARMING rounds are gated on the journal
+    # (results/second_opinion.jsonl) so a verdict can neither be shopped
+    # for nor re-run blind: round 1 refuses to re-run after a REVISE or
+    # a KILL, round 2 runs only after a logged round-1 REVISE. The gates
+    # read only "arming"-scope rows: a weekly/position KILL (scope
+    # "position") never closes the thesis or blocks its arming.
+    scope = getattr(a, "scope", "arming")
+    allow_fresh = bool(getattr(a, "allow_fresh", False))
+    if scope == "position":
+        # A position check is a fresh single-round evaluation of a live
+        # position, not an arming attempt: it is never journal-gated.
+        # Gating it would abort the documented --scope position run
+        # after any earlier weekly KILL and falsely report the thesis
+        # "closed as not armed". Round 2 is an arming re-score only.
+        if rnd == 2:
+            raise SystemExit(
+                f"--redteam-round 2 for {a.thesis} refused: position "
+                "checks are single-round; round 2 is an arming re-score only.")
+        round1_checks = ""
+    else:
+        prev = _latest_decisive_redteam(a.thesis)
+        prev_state = None if prev is None else (prev.get("round"), prev.get("verdict"))
+        if rnd == 2:
+            # Round 2 re-checks round 1's repairs (each VERIFY item)
+            # against the revised thesis. A logged (1, REVISE) always
+            # carries complete repairs (parse voids a REVISE with any
+            # incomplete repair), so no empty-repairs guard is needed.
+            if prev_state != (1, "REVISE"):
+                if prev is None:
+                    why = "no decisive round-1 record exists yet — run round 1 first."
+                elif prev_state == (1, "KILL"):
+                    why = ("round 1 already returned KILL; the thesis is closed "
+                           "as not armed.")
+                elif prev_state[0] == 2:
+                    why = (f"round 2 already decided ({prev_state[1]}); "
+                           "there is no third round.")
+                else:
+                    why = f"round 1 already returned {prev_state[1]}."
+                raise SystemExit(f"--redteam-round 2 for {a.thesis} refused: {why}")
+            reps = [r for r in (prev.get("repairs") or []) if isinstance(r, dict)]
+            lines = "\n".join(
+                f"- PROBLEM: {r.get('problem', '')} | FIX: {r.get('fix', '')} "
+                f"| VERIFY: {r.get('verify', '')}" for r in reps)
+            round1_checks = (
+                "ROUND-1 REPAIRS TO VERIFY (from the logged round-1 REVISE "
+                "verdict — check EACH one against the revised thesis "
+                "above):\n" + lines + "\nFor each repair, apply its VERIFY "
+                "check. If any repair is not fixed, that flaw survives "
+                "and the verdict is KILL.\n\n")
+        elif not allow_fresh and prev_state in ((1, "REVISE"), (1, "KILL"), (2, "KILL")):
+            # Blind round 1 after a decision is verdict shopping: after a
+            # REVISE it would skip repair verification and re-enable REVISE;
+            # after a KILL it would let a dead thesis shop for a PASS.
+            # Exempted only by --allow-fresh (a genuinely revised thesis).
+            if prev_state == (1, "REVISE"):
+                why = ("round 1 already returned REVISE — revise once per the "
+                       "logged repair list, then run --redteam-round 2 "
+                       "(or --allow-fresh for a genuinely revised thesis).")
+            else:
+                why = ("the thesis was already KILLed and is closed as not "
+                       "armed — a fresh evaluation needs --allow-fresh.")
+            raise SystemExit(f"redteam round 1 for {a.thesis} refused: {why}")
+        else:
+            round1_checks = ""
+    # One (scope, rnd) branch sets every prompt piece that differs.
+    # The position check is a single-round KILL|PASS edge check (no
+    # REVISE, no re-score); the arming check is the two-round
+    # KILL|REVISE|PASS loop. The repairs live ONLY in the JSON block
+    # (no separate prose step 4): writing them twice wasted output
+    # budget and risked mid-JSON truncation. The live-position KILL
+    # rule belongs ONLY to position scope: putting it in an arming
+    # prompt would let a position-convergence KILL lock the thesis out
+    # as "closed as not armed".
+    if scope == "position":
+        allowed = "KILL | PASS"
+        repairs_schema = '"repairs": []'
+        verdict_notes = (
+            "This is a single-round live-position check: there is no "
+            "revision and no re-score. "
+            "KILL = the open live position has lost its edge. "
+            "PASS = clean: the position still has edge. ")
+        position_note = (
+            "NOTE: this is a check on the LIVE POSITION, not the thesis "
+            "idea — a sound thesis whose position has lost its edge is "
+            "KILL; name the position, not the idea, as the fatal flaw "
+            "(e.g. 'FATAL FLAW: pair gap closed to 2c; no live edge "
+            "remains').\n\n")
+        fatal_step = (
+            "2. FATAL FLAW: if the position has lost its edge, name the "
+            "single flaw that kills it, in one line starting "
+            "'FATAL FLAW:'. If the edge is intact, write "
+            "'FATAL FLAW: none'.\n")
+        intro = ("You are a constructive red-team reviewer (adversarial "
+                 "collaboration, not just a gate). Check whether this LIVE "
+                 "POSITION still has edge. Steelman the case against "
+                 "holding it.\n")
+    elif rnd == 2:
+        allowed = "KILL | PASS"
+        repairs_schema = '"repairs": []'
+        verdict_notes = (
+            "This is the SECOND and FINAL round: the proposer has "
+            "already used its one revision, so REVISE is not "
+            "available — if a flaw survives, it is KILL. "
+            "KILL = a fatal flaw survives — including any round-1 "
+            "repair whose VERIFY check fails. "
+            "PASS = clean: no fatal flaw, no repair needed. ")
+        position_note = ""
+        fatal_step = (
+            "2. FATAL FLAW: if the idea is dead, name the single flaw "
+            "that kills it, in one line starting 'FATAL FLAW:'. If no "
+            "flaw is fatal, write 'FATAL FLAW: none'.\n")
+        intro = ("You are a constructive red-team reviewer (adversarial "
+                 "collaboration, not just a gate). Re-check this revised "
+                 "trading thesis against the round-1 repairs above. "
+                 "Steelman the case AGAINST it.\n")
+    else:
+        allowed = "KILL | REVISE | PASS"
+        repairs_schema = ('"repairs": [{"problem": "...", "fix": "...", '
+                          '"verify": "..."}]')
+        verdict_notes = (
+            "REVISE = salvageable core with a repair list; the "
+            "proposer gets exactly one revision, then a re-score. "
+            "Each repair has three fields — problem: what is "
+            "wrong; fix: the exact change to the thesis, numbers, "
+            "or evidence that fixes it; verify: how the re-check "
+            "will confirm the fix (which number, read, or ledger "
+            "row). Empty repairs list unless the verdict is "
+            "REVISE. "
+            "KILL = a fatal flaw survives. "
+            "PASS = clean: no fatal flaw, no repair needed. ")
+        position_note = ""
+        fatal_step = (
+            "2. FATAL FLAW: if the idea is dead, name the single flaw "
+            "that kills it, in one line starting 'FATAL FLAW:'. If no "
+            "flaw is fatal, write 'FATAL FLAW: none'.\n")
+        intro = ("You are a constructive red-team reviewer (adversarial "
+                 "collaboration, not just a gate). Steelman the case "
+                 "AGAINST this trading thesis, then say what would save "
+                 "it.\n")
+    verdict_step = (
+        "4. End your reply with a fenced ```json block, exactly:\n"
+        f'```json\n{{"verdict": "{allowed}", {repairs_schema}}}\n'
+        "```\n"
+        f"{verdict_notes}"
+        "The verdict value must be exactly one of the listed words — no "
+        "other words. The JSON block is the machine-readable verdict; "
+        "write the verdict ONLY there, not as a prose VERDICT line.\n"
+    )
     prompt = (
-        "You are a red-team reviewer. Steelman the case AGAINST this trading thesis.\n"
-        f"THESIS:\n{th}\n\n"
+        f"{intro}"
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
+        f"{position_note}"
+        "Keep the whole reply under 400 words.\n\n"
+        "1. List the 2-4 strongest concrete reasons this thesis could be "
+        "wrong or the position could lose money. Be specific, not generic. "
+        "Each reason MUST cite the exact evidence it disputes: quote the "
+        "ledger row (ticker, team fair, market, recorded date), the thesis "
+        "text, or the extra context above that you are challenging, e.g. "
+        "'[cites: T-009 KXCPI-26OCT-T0.3, team fair 0.247, market 0.245, "
+        "recorded 2026-10-07]'. A reason that does not point at a specific "
+        "row, line, or quote above is not a reason; drop it.\n"
+        f"{fatal_step}"
+        "3. LIVE CORE: steelman the salvageable core in 1-2 sentences, "
+        "starting 'LIVE CORE:'. If there is nothing salvageable, write "
+        "'LIVE CORE: none'.\n"
+        f"{verdict_step}"
     )
     out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
-                 label=f"redteam-{a.thesis}")
-    log_call({"mode": "redteam", "thesis": a.thesis,
+                 label=f"redteam-{a.thesis}-r{rnd}")
+    # Round-2 REVISE -> KILL coercion lives inside parse_redteam_verdict
+    # (it must run before the repairs check, or a round-2 REVISE would
+    # parse as NO VERDICT and leave round 2 unlocked for retries).
+    # Position checks allow no REVISE: a REVISE there is NO VERDICT.
+    parsed = parse_redteam_verdict(out, rnd, allow_revise=(scope == "arming"))
+    log_call({"mode": "redteam", "thesis": a.thesis, "round": rnd,
+              "scope": scope,
+              "verdict": parsed["verdict"], "repairs": parsed["repairs"],
+              "allow_fresh": allow_fresh and rnd == 1,
               "prompt_ctx": a.context, "response": out})
-    print(f"--- red team: {a.thesis} ---\n{out}\n")
+    tag = f"round {rnd}/2" if scope == "arming" else "position check"
+    print(f"--- red team: {a.thesis} ({tag}) ---\n{out}\n")
+    if parsed["verdict"] is None:
+        print("WARNING: no parseable JSON verdict block — treat as NO "
+              "VERDICT, not a clean pass. Do not arm on this run.")
+    else:
+        print(f"parsed verdict: {parsed['verdict']}"
+              + (f" ({len(parsed['repairs'])} repair(s))"
+                 if parsed["verdict"] == "REVISE" else ""))
+        if parsed["verdict"] == "REVISE":
+            print("next step: proposer revises ONCE per the repair list, "
+                  "then re-run with --redteam-round 2.")
+    return parsed
 
 
 def live_yes_mid(ticker):
@@ -231,8 +546,13 @@ def cmd_weekly(_a):
           "fair on unsettled absolute-probability rows")
     for th in armed_theses():
         try:
+            # Weekly checks are fresh single-round evaluations of live
+            # positions, not arming attempts: scope "position" is never
+            # journal-gated, so no --allow-fresh bypass is needed, and a
+            # position KILL never closes the thesis or blocks arming.
             a = argparse.Namespace(thesis=th, context="weekly pass", fair=None,
-                                   thinking_level="high")
+                                   thinking_level="high",
+                                   scope="position")
             cmd_redteam(a)
         except Exception as e:
             print(f"{th} redteam failed: {e}")
@@ -273,6 +593,22 @@ def main():
     ap.add_argument("--thinking-level", default=None,
                     choices=["minimal", "low", "medium", "high"],
                     help="gemini reasoning effort; omit for the model default")
+    ap.add_argument("--redteam-round", type=int, default=1,
+                    choices=[1, 2],
+                    help="constructive red-team round: 1 (default) or 2 "
+                    "(final re-score after the proposer's one revision; "
+                    "REVISE is not available in round 2)")
+    ap.add_argument("--allow-fresh", action="store_true",
+                    help="bypass the round-1 shopping guard (refuses to "
+                    "re-run round 1 after a REVISE or KILL). Use only for "
+                    "a genuinely revised thesis or a fresh check; the "
+                    "bypass is recorded in results/second_opinion.jsonl")
+    ap.add_argument("--scope", choices=["arming", "position"], default="arming",
+                    help="redteam scope: 'arming' (default; the verdict "
+                    "gates arming and is journal-gated) or 'position' (a "
+                    "single-round KILL|PASS live-position check on an "
+                    "already-armed thesis; the verdict never closes the "
+                    "thesis or blocks arming)")
     ap.add_argument("--record-calibration", action="store_true",
                     help="with --mode fair: upsert T-NNN-gemini row in calibration ledger")
     ap.add_argument("command", nargs="?", choices=["weekly"])
@@ -288,7 +624,15 @@ def main():
             raise SystemExit("--mode fair needs --market")
         cmd_fair(a)
     else:
-        cmd_redteam(a)
+        parsed = cmd_redteam(a)
+        if parsed["verdict"] is None:
+            # NO VERDICT must not look like a completed run to a shell
+            # wrapper or agent checking $?: exit non-zero. Raised here
+            # in main(), not inside cmd_redteam, so cmd_weekly's loop
+            # over LIVE-ARMED theses is unaffected.
+            raise SystemExit(
+                "redteam: NO VERDICT — no parseable JSON verdict block; "
+                "do not arm on this run.")
 
 
 if __name__ == "__main__":

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **`cmd_weekly` runs `scope="position"` without live market prices or position state (`scanner/second_opinion.py:318-322`, `553-556`):**
  `cmd_weekly` invokes `cmd_redteam` with `scope="position"` and `context="weekly pass"`. The `position` prompt tells Gemini to judge *only* whether the open position still has live edge (e.g., `'FATAL FLAW: pair gap closed to 2c; no live edge remains'`) and to drop any claim not citing the prompt. However, `cmd_redteam` only injects entry-time `ledger_rows` (`market {r['market_prob']:.3f} (recorded {r['recorded_at'][:10]})`, or `- no ledger rows` for non-calibration theses) without calling `live_yes_mid(r['ticker'])` or passing live position state. Unless `theses.md` was manually updated with live mids right before `weekly`, Gemini evaluates current edge against stale `recorded_at` prices—risking a false `PASS` on a converged position or a spurious `KILL` for missing live data.
- **Failed `--allow-fresh` run after `(1, "REVISE")` leaves stale round-1 state active (`scanner/second_opinion.py:348-390`, `506`):**
  If a thesis has `(1, "REVISE")` logged, is rewritten, and runs `--allow-fresh` round 1, an unparseable Gemini response logs `(1, None, allow_fresh=True)`. Because `_latest_decisive_redteam` skips `None` verdicts, a plain retry is still blocked by the pre-rewrite `(1, "REVISE")` (contrary to `methodology.md:327` "a failed run (NO VERDICT) never blocks a retry"), and `--redteam-round 2` stays unlocked against the pre-rewrite repair list. Also, line 506 logs `"allow_fresh": allow_fresh and rnd == 1`, which records `True` on `--scope position --allow-fresh` where no guard exists (`allow_fresh and scope == "arming" and rnd == 1`).
- **Misleading warning on `scope="position"` parse failure & prompt reference order (`scanner/second_opinion.py:440`, `511-512`):**
  - Line 511-512 prints `"Do not arm on this run."` when `verdict is None` even for `scope == "position"` checks on already-armed theses.
  - Line 440 (`rnd == 2` `intro`) says `"against the round-1 repairs above"`, but `round1_checks` is placed *below* `THESIS` and `CURRENT STATE` in `prompt`.

### 2b. PONYTAIL pass
- **Duplicated 3-way prompt builder in `cmd_redteam` (`scanner/second_opinion.py:399-464`):**
  65 lines across `if scope == "position": / elif rnd == 2: / else:` build 6 prompt fragments with verbatim duplication (`fatal_step` in lines 435-438 and 458-461 is identical; `allowed = "KILL | PASS"`, `repairs_schema = '"repairs": []'`, `position_note = ""`, and the `"You are a constructive red-team reviewer..."` preamble are repeated across branches).
  *Simpler alternative:* Set `is_pos = (scope == "position")` and `can_revise = (not is_pos and rnd == 1)`; compute `allowed`, `repairs_schema`, `fatal_step`, and `position_note` as direct expressions on `can_revise` / `is_pos`, keeping only `intro` and `verdict_notes` per branch (~25 lines instead of 65).
- **Redundant defensive checks and exception tuples (`scanner/second_opinion.py:124-133`, `191`, `351-353`, `367-369`):**
  - Lines 351-353 state that a logged `(1, "REVISE")` always carries complete validated repairs ("no empty-repairs guard is needed"), yet lines 367-369 re-filter `[r for r in (prev.get("repairs") or []) if isinstance(r, dict)]` and `.get(..., '')` every key. Collapse to `"\n".join(f"- PROBLEM: {r['problem']} | FIX: {r['fix']} | VERIFY: {r['verify']}" for r in prev["repairs"])`.
  - `json.JSONDecodeError` is a subclass of `ValueError` in stdlib `json`; `except (json.JSONDecodeError, ValueError):` on lines 129 and 191 collapses to `except json.JSONDecodeError:`. Lines 124-133 also collapse by returning `{"verdict": None, "repairs": []}` directly on `!m` or `JSONDecodeError` instead of threading `data = None`.
- **Excessive history/draft commentary (`scanner/second_opinion.py:6-13`, `71-77`, `81-99`, `109-123`, `173-184`, `323-341`, `391-398`, `498-501`):**
  ~115 of the ~360 added lines in `second_opinion.py` repeat `methodology.md`, cite old thesis IDs, narrate why prose step 4 from an earlier draft was dropped, explain round-2 `REVISE -> KILL` coercion three times, and attach a 14-line docstring to single-call-site `_latest_decisive_redteam` warning external callers not to call an `_`-private helper. Keep the policy prose in `methodology.md` and trim inline comments to non-obvious invariants.

### 3. Cannot judge from the diff alone
- **`bayes_arm.py` and automated callers (daily job step 3c):** Neither `bayes_arm.py` nor the daily job script is in the diff. Cannot verify that downstream arming gates inspect the *latest raw* `"arming"` row in `results/second_opinion.jsonl` for `verdict == "PASS"` (rather than skipping `verdict: null` rows onto a stale `PASS`, or grepping transcripts/stdout for legacy `VERDICT: KEEP`).
- **`gemini()` output token cap (`maxOutputTokens`):** `gemini()` (lines 30-65) is outside the diff. Passing untruncated `theses.md` sections plus raising the reply budget from 250 to 400 words (with `thinking_level="high"` in `cmd_weekly`) puts the mandatory trailing ```json fence at truncation risk if `maxOutputTokens` is tight.
- **`scanner/methodology.md` §2 bar 5 (lines 76-275):** Line 334 states `§2 bar 5 and §2b(b) now read "PASS", not just "no fatal flaw"`, while this diff only edits §2b(b) (line 452) and leaves lines 76-275 untouched; cannot verify whether §2 bar 5 was actually updated.
- **Pre-`weekly` state of `theses.md` and `armed_theses()`:** Cannot see `armed_theses()` or whether the weekly workflow refreshes live prices/positions inside `theses.md` before calling `second_opinion.py weekly` (relates to MINOR 1).

VERDICT: MINOR
