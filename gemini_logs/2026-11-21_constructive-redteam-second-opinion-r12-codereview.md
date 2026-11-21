# Code review — constructive-redteam-second-opinion-r12 (2026-11-21)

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
index 49f42b6..c7a354b 100644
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
@@ -270,12 +274,100 @@ invalidation rule doesn't paper trade. (This is already our practice.)
    both legs wherever the strategy crosses the spread).
 3. Concentration: no single trade >40% of total paper P&L.
 4. Mechanism intact: the "why" hasn't been explained away.
-5. Gemini red-team finds no fatal flaw (independent validator; verify
-   its claims against code/data before acting).
+5. Gemini red-team returns PASS (independent validator; constructive
+   red-team, §2 — a REVISE is a hold, not a clean pass; verify its
+   claims against code/data before acting).
 6. Average edge positive after round-trip fees — the +EV bar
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
+  repairs is NO VERDICT, not a verdict — it cannot unlock round 2.
+  A failed run (NO VERDICT) never blocks a retry *by itself*: the gate
+  reads the latest *decisive* record — so after a failed --allow-fresh
+  re-run, the prior REVISE still governs; retry round 1 with
+  --allow-fresh again, and do not run round 2 against the pre-rewrite
+  repair list (the round-2 gate refuses it). (PASS is the only verdict
+  that clears the bar; see (i) and §2b.)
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
+  verdicts gate arming. The weekly check refreshes each ledger
+  ticker's YES mid live before judging edge; theses with no ledger
+  rows (e.g. pair theses) get no live-price context and the check
+  leans on the run notes in the full thesis text instead. A weekly run
+  with any failed or NO VERDICT red-team check exits non-zero.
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
@@ -365,7 +457,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
index f0286eb..d47e161 100644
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
@@ -59,12 +68,128 @@ def thesis_text(thesis_id):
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
+# Greedy tempered token, no inner \s*: the earlier lazy group flanked
+# by two \s* quantifiers backtracked cubically on an unclosed fence
+# followed by a long whitespace tail. json.loads strips the surrounding
+# whitespace the group now captures, so the match is equivalent.
+JSON_BLOCK_RE = re.compile(
+    r"```(?:json)?((?:(?!```).)*)```\s*\Z", re.S | re.I)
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
+    m = JSON_BLOCK_RE.search(response)
+    if not m:
+        return {"verdict": None, "repairs": []}
+    try:
+        data = json.loads(m.group(1))
+    except json.JSONDecodeError:
+        return {"verdict": None, "repairs": []}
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
+def _redteam_rows(thesis):
+    """All arming-scope red-team journal rows for a thesis, in order.
+
+    Position-scope rows (weekly/live-position checks) are excluded:
+    a position KILL must never gate the arming path or close the
+    thesis.
+    """
+    if not LOG.exists():
+        return
+    for line in LOG.read_text().splitlines():
+        try:
+            row = json.loads(line)
+        except json.JSONDecodeError:
+            continue
+        if not isinstance(row, dict):
+            continue
+        if (row.get("mode") == "redteam" and row.get("thesis") == thesis
+                and row.get("scope", "arming") == "arming"):
+            yield row
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -134,7 +259,10 @@ def cmd_fair(a):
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
@@ -178,33 +306,232 @@ def cmd_fair(a):
 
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
+        # One journal read: the latest row and the latest DECISIVE row
+        # (skipping verdict-None rows, which record a failed run, not a
+        # decision — without that, a failed round-2 run would log
+        # (2, None) and permanently lock round 2 out, stranding the
+        # round-1 repairs).
+        rows = list(_redteam_rows(a.thesis))
+        prev = next((r for r in reversed(rows)
+                     if r.get("verdict") is not None), None)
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
+            # A later round-1 attempt supersedes the logged REVISE: a
+            # failed --allow-fresh re-run logs (1, None) after it, and
+            # round 2 must not re-score the rewritten thesis against
+            # pre-rewrite repairs. Refuse until a fresh round 1 decides.
+            latest_raw = rows[-1] if rows else None
+            if (latest_raw is not None and latest_raw.get("round") == 1
+                    and latest_raw.get("verdict") is None):
+                raise SystemExit(
+                    f"--redteam-round 2 for {a.thesis} refused: a round-1 "
+                    "attempt after the logged REVISE produced no verdict "
+                    "— complete a fresh round 1 first (use --allow-fresh "
+                    "to retry it).")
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
+    # Prompt pieces: the mechanical ones derive from (scope, rnd) so
+    # the branches cannot drift apart (a drift here is how the position
+    # check once advertised a re-score it could not run). The position
+    # check is a single-round KILL|PASS edge check (no REVISE, no
+    # re-score); the arming check is the two-round KILL|REVISE|PASS
+    # loop. The repairs live ONLY in the JSON block (no separate prose
+    # step 4): writing them twice wasted output budget and risked
+    # mid-JSON truncation. The live-position KILL rule belongs ONLY to
+    # position scope: putting it in an arming prompt would let a
+    # position-convergence KILL lock the thesis out as "closed as not
+    # armed".
+    is_pos = scope == "position"
+    can_revise = not is_pos and rnd == 1
+    allowed = "KILL | REVISE | PASS" if can_revise else "KILL | PASS"
+    repairs_schema = ('"repairs": [{"problem": "...", "fix": "...", '
+                      '"verify": "..."}]' if can_revise else '"repairs": []')
+    fatal_step = (
+        "2. FATAL FLAW: if the idea is dead, name the single flaw "
+        "that kills it, in one line starting 'FATAL FLAW:'. If no "
+        "flaw is fatal, write 'FATAL FLAW: none'.\n")
+    position_note = ""
+    if is_pos:
+        fatal_step = (
+            "2. FATAL FLAW: if the position has lost its edge, name the "
+            "single flaw that kills it, in one line starting "
+            "'FATAL FLAW:'. If the edge is intact, write "
+            "'FATAL FLAW: none'.\n")
+        position_note = (
+            "NOTE: this is a check on the LIVE POSITION, not the thesis "
+            "idea — a sound thesis whose position has lost its edge is "
+            "KILL; name the position, not the idea, as the fatal flaw "
+            "(e.g. 'FATAL FLAW: pair gap closed to 2c; no live edge "
+            "remains').\n\n")
+        verdict_notes = (
+            "This is a single-round live-position check: there is no "
+            "revision and no re-score. "
+            "KILL = the open live position has lost its edge. "
+            "PASS = clean: the position still has edge. ")
+        intro = ("You are a constructive red-team reviewer (adversarial "
+                 "collaboration, not just a gate). Check whether this LIVE "
+                 "POSITION still has edge. Steelman the case against "
+                 "holding it.\n")
+    elif rnd == 2:
+        verdict_notes = (
+            "This is the SECOND and FINAL round: the proposer has "
+            "already used its one revision, so REVISE is not "
+            "available — if a flaw survives, it is KILL. "
+            "KILL = a fatal flaw survives — including any round-1 "
+            "repair whose VERIFY check fails. "
+            "PASS = clean: no fatal flaw, no repair needed. ")
+        intro = ("You are a constructive red-team reviewer (adversarial "
+                 "collaboration, not just a gate). Re-check this revised "
+                 "trading thesis against the round-1 repairs below. "
+                 "Steelman the case AGAINST it.\n")
+    else:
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
+              "allow_fresh": allow_fresh and scope == "arming" and rnd == 1,
               "prompt_ctx": a.context, "response": out})
-    print(f"--- red team: {a.thesis} ---\n{out}\n")
+    tag = f"round {rnd}/2" if scope == "arming" else "position check"
+    print(f"--- red team: {a.thesis} ({tag}) ---\n{out}\n")
+    if parsed["verdict"] is None:
+        # "No usable verdict", not "no parseable block": parse also
+        # returns None on VALID JSON — a REVISE under --scope position,
+        # or a REVISE with an empty/incomplete repair.
+        print("WARNING: no usable verdict — treat as NO "
+              "VERDICT, not a clean pass. "
+              + ("Do not act on this position check."
+                 if scope == "position" else "Do not arm on this run."))
+    else:
+        print(f"parsed verdict: {parsed['verdict']}"
+              + (f" ({len(parsed['repairs'])} repair(s))"
+                 if parsed["verdict"] == "REVISE" else ""))
+        if parsed["verdict"] == "REVISE":
+            print("next step: proposer revises ONCE per the repair list, "
+                  "then re-run with --redteam-round 2.")
+    return parsed
 
 
 def live_yes_mid(ticker):
@@ -229,12 +556,41 @@ def live_yes_mid(ticker):
 def cmd_weekly(_a):
     print("weekly second-opinion pass: redteam on LIVE-ARMED theses, "
           "fair on unsettled absolute-probability rows")
+    failures = []
     for th in armed_theses():
         try:
-            a = argparse.Namespace(thesis=th, context="weekly pass", fair=None,
-                                   thinking_level="high")
-            cmd_redteam(a)
+            # Weekly checks are fresh single-round evaluations of live
+            # positions, not arming attempts: scope "position" is never
+            # journal-gated, so no --allow-fresh bypass is needed, and a
+            # position KILL never closes the thesis or blocks arming.
+            # A position verdict is only as good as the prices behind
+            # it: refresh each ledger ticker's YES mid live (same
+            # STALE-fallback pattern as the fair loop below), so Gemini
+            # judges current edge, not entry-time prices. Tickers are
+            # deduplicated: a ticker logged on multiple dates is
+            # fetched once.
+            mids = []
+            seen_tickers = set()
+            for r in ledger_rows(th):
+                if r["ticker"] in seen_tickers:
+                    continue
+                seen_tickers.add(r["ticker"])
+                live = live_yes_mid(r["ticker"])
+                if live is not None:
+                    mids.append(f"{r['ticker']} live YES mid {live:.4f}")
+                else:
+                    mids.append(f"{r['ticker']} live mid UNAVAILABLE "
+                                f"(ledger market {r['market_prob']:.3f})")
+            ctx = ("weekly pass; " + ("; ".join(mids) if mids else
+                                       "no ledger tickers"))
+            a = argparse.Namespace(thesis=th, context=ctx,
+                                   thinking_level="high",
+                                   scope="position")
+            parsed = cmd_redteam(a)
+            if parsed["verdict"] is None:
+                failures.append(f"{th} redteam NO VERDICT")
         except Exception as e:
+            failures.append(f"{th} redteam failed: {e}")
             print(f"{th} redteam failed: {e}")
     for th in sorted(ABSOLUTE):
         for r in ledger_rows(th):
@@ -259,6 +615,11 @@ def cmd_weekly(_a):
             except Exception as e:
                 print(f"{th} {r['ticker']} fair failed: {e}")
     print("weekly pass done; see results/second_opinion.jsonl")
+    if failures:
+        # A weekly run whose red-team checks failed (or returned NO
+        # VERDICT) must not exit 0 looking completed.
+        raise SystemExit("weekly second-opinion pass had failures:\n"
+                         + "\n".join(failures))
 
 
 def main():
@@ -273,6 +634,22 @@ def main():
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
@@ -288,7 +665,15 @@ def main():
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
+            act = ("do not act on this position check."
+                   if a.scope == "position" else "do not arm on this run.")
+            raise SystemExit(f"redteam: NO VERDICT — no usable verdict; {act}")
 
 
 if __name__ == "__main__":

```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

1. **`cmd_weekly` stale fallback uses the oldest ledger `market_prob`, not the latest (`scanner/second_opinion.py:572-584`):**
   ```python
   seen_tickers = set()
   for r in ledger_rows(th):
       if r["ticker"] in seen_tickers:
           continue
       seen_tickers.add(r["ticker"])
       live = live_yes_mid(r["ticker"])
       ...
       else:
           mids.append(f"{r['ticker']} live mid UNAVAILABLE "
                       f"(ledger market {r['market_prob']:.3f})")
   ```
   When a ticker is logged on multiple dates in chronological order and `live_yes_mid` returns `None`, `seen_tickers` keeps the **first (oldest)** row and skips all newer rows, reporting a stale entry-era `market_prob` in `Extra context` during a live-armed position check.

2. **`cmd_fair` prompt says `"The thesis text below"` when the thesis text is above, and feeds prior estimates into an "independent" calibration row (`scanner/second_opinion.py:262-266`):**
   ```python
   "say so and why. The thesis text below includes run notes that may "
   "quote the team's past fairs or prior Gemini estimates — ignore "
   "all of them; reason from the thesis mechanism and public "
   "information only.\n"
   'Reply ONLY with JSON: {"fair_prob": 0.xx, "reasoning": "one or two sentences"}'
   ```
   `th` is interpolated earlier in `prompt` (above line 259), not below line 265. Also, passing full run notes containing team `fair_prob`s and prior Gemini fairs into `cmd_fair` anchors `T-NNN-gemini` calibration estimates despite the instruction to ignore them.

3. **`thesis_text()` can still silently truncate on markdown subheadings (`scanner/second_opinion.py:66-78`):**
   `re.search(rf"^##+ .*\b{re.escape(thesis_id)}\b.*?(?=^##+ |\Z)", text, re.M | re.S)` stops at *any* `##+ ` heading (`###`, `####`, etc.). Now that `thesis_text` is relied on to return the full untruncated section, adding any `###` subheading inside a `## T-NNN` thesis (e.g. `### Round-1 Revision`) will silently truncate everything from that subheading onward. Match closing headings of at most the opening heading's `#` depth.

4. **`SystemExit` bypasses `cmd_weekly`'s failure accumulator (`scanner/second_opinion.py:560, 592`):**
   `cmd_weekly` catches `except Exception as e:` so all `armed_theses()` and `ABSOLUTE` calibration rows run before exiting non-zero on `failures`. `thesis_text()` raises `SystemExit` (`BaseException`, not `Exception`), which aborts `cmd_weekly` mid-loop on the first missing thesis (and on any `gemini()` error if `gemini()` also raises `SystemExit`).

5. **`parse_redteam_verdict` violates `allow_revise=False` when `rnd=2` (`scanner/second_opinion.py:141-144`):**
   ```python
   if verdict == "REVISE" and rnd == 2:
       return {"verdict": "KILL", "repairs": []}
   if verdict == "REVISE" and not allow_revise:
       return {"verdict": None, "repairs": []}
   ```
   Docstring states that when `allow_revise` is `False`, `REVISE` returns `None` (`NO VERDICT`), but `rnd == 2` runs first and returns `"KILL"`. Swap the two `if`s.

6. **TOCTOU window on `results/second_opinion.jsonl` (`scanner/second_opinion.py:346, 513`):**
   `_redteam_rows(a.thesis)` is read before the `gemini()` network call and `log_call` appends after it with no file lock. Two concurrent `cmd_redteam` calls on the same thesis (e.g. parallel agent tool calls) will both pass the round-1 or round-2 shopping guard.

7. **Position-check metadata tagged as round 1 (`scanner/second_opinion.py:507, 512`):**
   `scope="position"` is single-round (`round` is N/A), yet logs `"round": 1` to `second_opinion.jsonl` and writes transcript label `redteam-{thesis}-r1`.

### 2b. PONYTAIL pass

1. **Replace `JSON_BLOCK_RE` + ReDoS postmortem comment with 5 lines of `str` methods (`scanner/second_opinion.py:94-105, 128-132`):**
   `methodology.md` notes the parser is stdlib `json.loads` plus validation, yet `second_opinion.py` uses a tempered-greedy-token regex `r"```(?:json)?((?:(?!```).)*)```\s*\Z"` and a 9-line comment explaining cubic backtracking in an earlier draft (and rejects valid ```` ``` json ```` with a space). Delete `JSON_BLOCK_RE` and replace `m = JSON_BLOCK_RE.search(response)` with:
   ```python
   s = response.rstrip()
   if not s.endswith("```") or (i := s.rfind("```", 0, len(s) - 3)) < 0:
       return {"verdict": None, "repairs": []}
   inner = s[i + 3:-3]
   if inner[:4].lower() == "json":
       inner = inner[4:]
   ```
   Zero regex, linear time, ~12 fewer lines.

2. **Collapse `seen_tickers` deduplication in `cmd_weekly` (`scanner/second_opinion.py:572-584`):**
   Replace the 13-line `seen_tickers` loop with a last-wins dict comprehension, which drops 5 lines and fixes MINOR #1:
   ```python
   for ticker, r in {r["ticker"]: r for r in ledger_rows(th)}.items():
       live = live_yes_mid(ticker)
       mids.append(f"{ticker} live YES mid {live:.4f}" if live is not None
                   else f"{ticker} live mid UNAVAILABLE (ledger market {r['market_prob']:.3f})")
   ```

3. **Drop redundant branch assignments and non-guard comment in `cmd_redteam` (`scanner/second_opinion.py:339, 351-354, 402-403, 420-430`):**
   - Initialize `round1_checks = ""` once before `if scope == "position":` and delete lines 339 and 402–403.
   - `fatal_step` is assigned at lines 420–423 and immediately overwritten inside `if is_pos:` (lines 426–430); move the default into `else:`.
   - Lines 351–354 use 4 comment lines to justify omitting an empty-`reps` check; a 1-line `if not reps:` guard is shorter and safer against corrupted journal rows.

4. **Trim duplicate spec and review-churn comments (`scanner/second_opinion.py:71-91, 159-167, 316-334, 404-414, 507-510, 520-522, 562-571`):**
   ~90 lines of inline comments duplicate `methodology.md` + the docstrings or narrate bugs from prior review iterations (*"how the position check once advertised a re-score it could not run"*, *"without that, a failed round-2 run would log (2, None)..."*). Keep invariants once in the docstrings.

### 3. Cannot judge from the diff alone

1. **Downstream readers of `results/second_opinion.jsonl` and `calibration.jsonl` (`scanner/bayes_arm.py`, daily/arming scripts, tests):**
   - Any automated arming gate reading `second_opinion.jsonl` must filter `scope == "arming"` and require the **last raw** arming row (not the last non-`None` row) to have `verdict == "PASS"`; skipping `verdict: None` rows on the arming check would let a failed (`NO VERDICT`) re-check on a rewritten thesis fall back to an earlier pre-rewrite `PASS`.
   - Cannot verify that `T-NNN-gemini` rows in `calibration.jsonl` are excluded from `ledger_rows()` and `bayes_arm.py` sizing/posterior calculations.
2. **`gemini()` implementation in `scanner/second_opinion.py`:**
   - Cannot verify whether `max_output_tokens` accommodates a 400-word critique + trailing JSON repair list under `thinking_level="high"` without truncating mid-JSON (`NO VERDICT`), or whether `gemini()` raises `SystemExit` on API failure (affecting `cmd_weekly`'s `except Exception`).
3. **`scanner/theses.md` structure and pair-position monitoring:**
   - Cannot see whether `theses.md` uses subheadings inside thesis blocks (MINOR #3).
   - In `cmd_weekly`, LIVE-ARMED theses without `calibration.jsonl` rows (e.g. pair theses) receive `"no ledger tickers"` and zero live market prices, relying entirely on manually updated run notes in `theses.md` to detect lost live edge; cannot verify from this diff what automated live check monitors pair convergence.

VERDICT: MINOR
