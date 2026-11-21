# Code review — constructive-redteam-second-opinion-r7 (2026-11-21)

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
index 49f42b6..155bcac 100644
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
@@ -276,6 +280,77 @@ invalidation rule doesn't paper trade. (This is already our practice.)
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
+  KILL. No third round. The journal gates both directions: round 1
+  refuses to re-run after a REVISE (revise, then run round 2) or after
+  a KILL (the thesis is closed; a fresh evaluation needs the explicit
+  `--allow-fresh` bypass, recorded in the journal), so no verdict can
+  be shopped for. A REVISE with no repairs is NO VERDICT, not a
+  verdict — it cannot unlock round 2 — and a failed run (NO VERDICT)
+  never blocks a retry: the gate reads the latest *decisive* record.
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
@@ -365,7 +440,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
index f0286eb..18e27f1 100644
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
@@ -59,12 +68,108 @@ def thesis_text(thesis_id):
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
+def parse_redteam_verdict(response):
+    """Parse a constructive red-team reply into verdict + repair list.
+
+    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
+    The verdict and repairs are read ONLY from the trailing fenced
+    ```json block: {"verdict": ..., "repairs": [...]}. Prose verdicts
+    are never parsed, and a bare-JSON reply with no fences is not
+    accepted either (it means the model skipped the cited critique).
+    A reply with no valid trailing JSON block, a verdict outside
+    KILL/REVISE/PASS, or a REVISE with no repairs returns verdict
+    None — callers must treat that as "no verdict, do not arm" (never
+    as a clean pass). Repairs are kept only on REVISE; KILL/PASS log
+    repairs: [].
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
+    verdict = verdict.upper() if isinstance(verdict, str) else None
+    if verdict not in REDTEAM_VERDICTS:
+        return {"verdict": None, "repairs": []}
+    repairs = []
+    if verdict == "REVISE":
+        raw = data.get("repairs")
+        if isinstance(raw, list):
+            for r in raw:
+                if not isinstance(r, dict):
+                    continue
+                # Keys are case-insensitive ("PROBLEM" from prose habits).
+                low = {str(k).lower(): v for k, v in r.items()}
+                rep = {"problem": str(low.get("problem") or ""),
+                       "fix": str(low.get("fix") or ""),
+                       "verify": str(low.get("verify") or "")}
+                if any(v.strip() for v in rep.values()):
+                    repairs.append(rep)
+        if not repairs:
+            # A REVISE with nothing to revise is not a verdict: it
+            # would otherwise unlock a blind round-2 re-score.
+            return {"verdict": None, "repairs": []}
+    return {"verdict": verdict, "repairs": repairs}
+
+
+def latest_redteam_record(thesis):
+    """Latest DECISIVE red-team journal row for a thesis, or None.
+
+    Rows with verdict None (unparseable reply) are skipped: they record
+    a failed run, not a decision. Without this, a failed round-2 run
+    would log (2, None) and permanently lock round 2 out, stranding
+    the round-1 repairs.
+    """
+    if not LOG.exists():
+        return None
+    rec = None
+    for line in LOG.read_text().splitlines():
+        try:
+            row = json.loads(line)
+        except (json.JSONDecodeError, ValueError):
+            continue
+        if (row.get("mode") == "redteam" and row.get("thesis") == thesis
+                and row.get("verdict") is not None):
+            rec = row
+    return rec
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -134,7 +239,10 @@ def cmd_fair(a):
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
@@ -178,33 +286,165 @@ def cmd_fair(a):
 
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
+    # KILL (no third round). Both rounds are gated on the journal
+    # (results/second_opinion.jsonl) so a verdict can neither be shopped
+    # for nor re-run blind: round 1 refuses to re-run after a REVISE or
+    # a KILL, round 2 runs only after a logged round-1 REVISE.
+    prev = latest_redteam_record(a.thesis)
+    prev_state = None if prev is None else (prev.get("round"), prev.get("verdict"))
+    allow_fresh = bool(getattr(a, "allow_fresh", False))
+    if rnd == 2:
+        # Round 2 re-checks round 1's repairs (each VERIFY item)
+        # against the revised thesis. A logged round-1 REVISE with no
+        # repairs cannot gate a re-score (REVISE without repairs parses
+        # as NO VERDICT), so it exits here too.
+        if prev_state != (1, "REVISE"):
+            if prev is None:
+                why = "no decisive round-1 record exists yet — run round 1 first."
+            elif prev_state == (1, "KILL"):
+                why = ("round 1 already returned KILL; the thesis is closed "
+                       "as not armed.")
+            elif prev_state[0] == 2:
+                why = (f"round 2 already decided ({prev_state[1]}); "
+                       "there is no third round.")
+            else:
+                why = f"round 1 already returned {prev_state[1]}."
+            raise SystemExit(f"--redteam-round 2 for {a.thesis} refused: {why}")
+        reps = [r for r in (prev.get("repairs") or []) if isinstance(r, dict)
+                and any(str(r.get(k) or "").strip() for k in ("problem", "fix", "verify"))]
+        if not reps:
+            raise SystemExit(
+                f"--redteam-round 2 for {a.thesis} refused: the logged "
+                "round-1 REVISE has no repairs to verify — re-run round 1.")
+        lines = "\n".join(
+            f"- PROBLEM: {r.get('problem', '')} | FIX: {r.get('fix', '')} "
+            f"| VERIFY: {r.get('verify', '')}" for r in reps)
+        round1_checks = (
+            "ROUND-1 REPAIRS TO VERIFY (from the logged round-1 REVISE "
+            "verdict — check EACH one against the revised thesis "
+            "above):\n" + lines + "\nFor each repair, apply its VERIFY "
+            "check. If any repair is not fixed, that flaw survives "
+            "and the verdict is KILL.\n\n")
+    elif not allow_fresh and prev_state in ((1, "REVISE"), (1, "KILL"), (2, "KILL")):
+        # Blind round 1 after a decision is verdict shopping: after a
+        # REVISE it would skip repair verification and re-enable REVISE;
+        # after a KILL it would let a dead thesis shop for a PASS.
+        # Exempted only by --allow-fresh (a genuinely revised thesis,
+        # or the weekly fresh check on a live position, which sets it).
+        if prev_state == (1, "REVISE"):
+            why = ("round 1 already returned REVISE — revise once per the "
+                   "logged repair list, then run --redteam-round 2.")
+        else:
+            why = ("the thesis was already KILLed and is closed as not "
+                   "armed — a fresh evaluation needs --allow-fresh.")
+        raise SystemExit(f"redteam round 1 for {a.thesis} refused: {why}")
+    else:
+        round1_checks = ""
+    # One verdict step, parameterized by round. The repairs live ONLY in
+    # the JSON block (no separate prose step 4): writing them twice
+    # wasted output budget and risked mid-JSON truncation.
+    allowed = "KILL | PASS" if rnd == 2 else "KILL | REVISE | PASS"
+    repairs_schema = ('"repairs": []' if rnd == 2 else
+                      '"repairs": [{"problem": "...", "fix": "...", "verify": "..."}]')
+    if rnd == 2:
+        final_note = ("This is the SECOND and FINAL round: the proposer has "
+                      "already used its one revision, so REVISE is not "
+                      "available — if a flaw survives, it is KILL. ")
+        repairs_help = ""
+    else:
+        final_note = ("REVISE = salvageable core with a repair list; the "
+                      "proposer gets exactly one revision, then a re-score. ")
+        repairs_help = ("Each repair has three fields — problem: what is "
+                        "wrong; fix: the exact change to the thesis, numbers, "
+                        "or evidence that fixes it; verify: how the re-check "
+                        "will confirm the fix (which number, read, or ledger "
+                        "row). Empty repairs list unless the verdict is "
+                        "REVISE. ")
+    verdict_step = (
+        "4. End your reply with a fenced ```json block, exactly:\n"
+        f'```json\n{{"verdict": "{allowed}", {repairs_schema}}}\n'
+        "```\n"
+        f"{repairs_help}"
+        f"{final_note}"
+        "KILL = a fatal flaw survives — including any round-1 repair "
+        "whose VERIFY check fails, or an open live position whose edge "
+        "is gone. PASS = clean: no fatal flaw, no repair needed. "
+        "The verdict value must be exactly one of the listed words — no "
+        "other words. The JSON block is the machine-readable verdict; "
+        "write the verdict ONLY there, not as a prose VERDICT line.\n"
+    )
+    intro = ("You are a constructive red-team reviewer (adversarial "
+             "collaboration, not just a gate). "
+             + ("Re-check this revised trading thesis against the "
+                "round-1 repairs above. Steelman the case AGAINST it.\n"
+                if rnd == 2 else
+                "Steelman the case AGAINST this trading thesis, then say "
+                "what would save it.\n"))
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
+        "NOTE: if this thesis has an open live position, KILL also covers "
+        "a sound thesis whose position has lost its edge — name the "
+        "position, not the idea, as the fatal flaw (e.g. 'FATAL FLAW: "
+        "pair gap closed to 2c; no live edge remains').\n\n"
+        "Keep the whole reply under 400 words.\n\n"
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
+              "allow_fresh": allow_fresh,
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
+        if parsed["verdict"] == "REVISE":
+            print("next step: proposer revises ONCE per the repair list, "
+                  f"then re-run with --redteam-round {rnd + 1}.")
 
 
 def live_yes_mid(ticker):
@@ -231,8 +471,10 @@ def cmd_weekly(_a):
           "fair on unsettled absolute-probability rows")
     for th in armed_theses():
         try:
+            # Weekly checks are fresh evaluations of live positions, not
+            # arming attempts: exempt from the round-1 shopping guard.
             a = argparse.Namespace(thesis=th, context="weekly pass", fair=None,
-                                   thinking_level="high")
+                                   thinking_level="high", allow_fresh=True)
             cmd_redteam(a)
         except Exception as e:
             print(f"{th} redteam failed: {e}")
@@ -273,6 +515,16 @@ def main():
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
     ap.add_argument("--record-calibration", action="store_true",
                     help="with --mode fair: upsert T-NNN-gemini row in calibration ledger")
     ap.add_argument("command", nargs="?", choices=["weekly"])

```


## Review

### 1. BLOCKERs

- **Round-2 `REVISE` parses as `None` (`NO VERDICT`) instead of coercing to `KILL`, leaving Round 2 unlocked for unlimited retries (verdict shopping on the live-arming gate).**
  Offending lines in `scanner/second_opinion.py`:
  ```python
      if verdict == "REVISE":
          ...
          if not repairs:
              # A REVISE with nothing to revise is not a verdict: it
              # would otherwise unlock a blind round-2 re-score.
              return {"verdict": None, "repairs": []}
  ```
  ```python
      repairs_schema = ('"repairs": []' if rnd == 2 else
                        '"repairs": [{"problem": "...", "fix": "...", "verify": "..."}]')
      if rnd == 2:
          ...
          repairs_help = ""
  ```
  ```python
      parsed = parse_redteam_verdict(out)
      ...
      if rnd == 2 and parsed["verdict"] == "REVISE":
          parsed["verdict"] = "KILL"
          parsed["repairs"] = []
  ```
  In Round 2, the prompt explicitly instructs Gemini to emit `"repairs": []` and omits the `{problem, fix, verify}` repair schema. If Gemini still emits `"verdict": "REVISE"` with `"repairs": []` (or string list items), `parse_redteam_verdict()` converts `"verdict"` to `None` *before* line 430 runs. Line 430 never triggers, `log_call` records `(round=2, verdict=None)` instead of `(round=2, verdict="KILL")`, and `latest_redteam_record()` skips `verdict: None` rows — leaving `prev_state == (1, "REVISE")` active so `--redteam-round 2` can be re-run repeatedly until a stochastic `PASS` lands.
  **Fix:** Pass `rnd` into `parse_redteam_verdict(response, rnd=1)` and return `{"verdict": "KILL", "repairs": []}` immediately when `rnd == 2 and verdict == "REVISE"`, before checking `repairs`.

---

### 2. MINORs

- **Incomplete repair dicts accepted via `any()` instead of `all()` (`scanner/second_opinion.py:141-145`):**
  ```python
  rep = {"problem": str(low.get("problem") or ""),
         "fix": str(low.get("fix") or ""),
         "verify": str(low.get("verify") or "")}
  if any(v.strip() for v in rep.values()):
      repairs.append(rep)
  ```
  If Gemini omits `"verify"` or names the key `"verification"` / `"check"`, `any(...)` keeps the repair with `"verify": ""`, silently dropping the verification criterion that Round 2 relies on (`"For each repair, apply its VERIFY check"`). Require `all(v.strip() for v in rep.values())`.
- **`--allow-fresh` recorded as `True` on Round-2 runs (`scanner/second_opinion.py:307, 435`):**
  When `--redteam-round 2 --allow-fresh` is passed, `rnd == 2` ignores `allow_fresh`, but `log_call` still writes `"allow_fresh": True` to `results/second_opinion.jsonl`, polluting the bypass audit trail. Reject `--allow-fresh` when `rnd == 2` (or log `allow_fresh and rnd == 1`).
- **Position-level `KILL` conflated with thesis-level `KILL` in journal and refusal error (`scanner/second_opinion.py:340-352, 400-404`):**
  Prompt lines 400-404 use `KILL` on open live positions for *"a sound thesis whose position has lost its edge"*, and `cmd_weekly` logs these to the same `mode: "redteam"` stream. A subsequent manual live-position check using the docstring command (`second_opinion.py --thesis T-007 --mode redteam --context "live +5 YES..."`) will fail with `"the thesis was already KILLed and is closed as not armed"`, even though the thesis remains `LIVE-ARMED` and only a prior position lost edge.
- **Round-1 prompt references nonexistent round-1 repairs (`scanner/second_opinion.py:381-382`):**
  `verdict_step` tells Round 1 `"KILL = a fatal flaw survives — including any round-1 repair whose VERIFY check fails"`, when Round 1 has no prior repairs.
- **Doc/error mismatch on `--allow-fresh` after `REVISE` (`scanner/methodology.md:318-321`, `scanner/second_opinion.py:340, 346-351, 524`):**
  `methodology.md` and the `(1, "REVISE")` error message imply `--allow-fresh` only applies after `KILL`, whereas line 340 and `--help` also allow `--allow-fresh` to bypass `(1, "REVISE")` (which `cmd_weekly` relies on if a prior weekly pass returned `REVISE`).
- **Minor parser/reader hardening (`scanner/second_opinion.py:130, 169`):**
  Use `verdict.strip().upper()` in `parse_redteam_verdict` so `" PASS "` doesn't become `NO VERDICT`; check `isinstance(row, dict)` before `row.get(...)` in `latest_redteam_record`.

---

### 2b. PONYTAIL pass

- **Duplicate repair validation in `cmd_redteam` (`scanner/second_opinion.py:325-330`):**
  `parse_redteam_verdict()` already normalizes and validates `repairs` before any `"REVISE"` row is logged, and line 330's `"re-run round 1"` hint is blocked without `--allow-fresh` anyway. Collapse lines 325-330 into `reps = prev.get("repairs") or []` + `if not reps: raise SystemExit(...)`.
- **Single-use string-builder locals & verbose gate-error branching (`scanner/second_opinion.py:313-324, 358-396`):**
  - Lines 314-323 (10 lines of `if/elif/elif/else` formatting `why`) collapse to 2 lines:
    `why = "no decisive round-1 record — run round 1 first." if not prev else f"latest record is round {prev_state[0]} {prev_state[1]} (need round 1 REVISE)."`
  - Lines 358-396 create 6 single-use locals (`allowed`, `repairs_schema`, `final_note`, `repairs_help`, `verdict_step`, `intro`) to parameterize Round 1 vs Round 2. A direct `if rnd == 2: ... else: ...` setting `(intro, verdict_step)` cuts ~15 lines and stops Round-2 text from leaking into Round 1.
- **Post-hoc Round-2 coercion block (`scanner/second_opinion.py:428-432`):**
  Delete lines 428-432 and fold the 2-line coercion into `parse_redteam_verdict(response, rnd=1)` (fixes the BLOCKER above with net fewer lines).
- **Speculative round math (`scanner/second_opinion.py:448`):**
  `f"--redteam-round {rnd + 1}"` only ever executes when `rnd == 1` (`choices=[1, 2]`, no third round). Replace with `"--redteam-round 2"`.

---

### 3. Cannot judge from the diff alone

- **`bayes_arm.py` and downstream consumers of `results/second_opinion.jsonl`:**
  `methodology.md` (§2b, line 440) pairs `second_opinion.py` with `bayes_arm.py` on the live-arming gate, and §2(ii) references daily job step 3c. Without `bayes_arm.py` and runner scripts, cannot verify:
  1. Whether `bayes_arm.py` reads `second_opinion.jsonl` and was updated to check `verdict == "PASS"` (and ignore pre-revamp rows lacking `"verdict"` or containing prose `KEEP`/`REDUCE`/`EXIT`).
  2. Whether `bayes_arm.py` or any live-trading check conflates a weekly/position-level `KILL` or `REVISE` on an already `LIVE-ARMED` thesis with a thesis-disarming verdict.
- **`gemini()` implementation (`max_output_tokens` / timeout) and `thesis_text()` regex (`scanner/second_opinion.py:1-66`):**
  Passing full untruncated sections from `scanner/theses.md` and expanding replies to ~400 words + trailing JSON will truncate the closing ```` ``` ```` fence (producing `NO VERDICT`) if `gemini()` enforces a tight `max_output_tokens` sized for the old 250-word prompt. Also cannot see line 65's section-matching regex to confirm run notes in `theses.md` never contain `^## ` lines that prematurely terminate `m.group(0)`.

VERDICT: BLOCKER
