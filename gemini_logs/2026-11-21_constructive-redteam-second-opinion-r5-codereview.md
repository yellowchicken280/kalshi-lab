# Code review — constructive-redteam-second-opinion-r5 (2026-11-21)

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
index 49f42b6..cf90570 100644
--- a/scanner/methodology.md
+++ b/scanner/methodology.md
@@ -66,7 +66,11 @@ lines before it may enter triage:
   the rough capacity. If the honest expected edge is inside the fee
   floor, the candidate dies at drafting.
 A candidate that cannot fill in all three dies at drafting and is noted
-in one line in the daily report (dead, not recycled). The same bar
+in one line in the daily report (dead, not recycled). A pitch that fails
+the screen gets a one-line "what's missing" note with it, so the drafter
+gets exactly one same-run revision to fill the gap (constructive
+red-team, §2); if it still cannot fill all three after that revision,
+it dies at drafting. The same bar
 applies to source proposals: a source must name the profitable edge it
 feeds, not just data we lack.
 
@@ -276,6 +280,64 @@ invalidation rule doesn't paper trade. (This is already our practice.)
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
+  (`{"verdict": ..., "repairs": [...], "driver": ...}`), never from
+  prose: quoted verdicts in the critique ("VERDICT: PASS" in a quote,
+  "KEEP in PAPER") cannot be mistaken for the verdict, which is why
+  the parser is stdlib `json.loads` plus validation and nothing else.
+  `parse_redteam_verdict()` parses that block and logs verdict + repairs
+  to `results/second_opinion.jsonl`; a reply with no valid JSON block,
+  or a verdict outside KILL/REVISE/PASS, is NO VERDICT, never a pass
+  — do not arm on it.
+- *One-revision rule.* Round 1 REVISE → the proposer revises ONCE per
+  the repair list → round 2 re-scores (`--redteam-round 2`, where
+  REVISE is not available). A second failure is KILL. No third round.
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
@@ -365,7 +427,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
index f0286eb..fe3b17b 100644
--- a/scanner/second_opinion.py
+++ b/scanner/second_opinion.py
@@ -3,7 +3,12 @@
 
 Two modes, both reading the thesis text from scanner/theses.md:
   fair     independent fair-value probability per (thesis, ticker)
-  redteam  steelman the case AGAINST the thesis / open position
+  redteam  constructive red-team on the thesis (full text): verdict
+           KILL | REVISE | PASS, with a structured repair list on
+           REVISE. Round 1 -> proposer revises once -> round 2
+           re-scores (--redteam-round 2); a second failure is KILL,
+           no third round. Legacy transcripts read KEEP->PASS,
+           EXIT->KILL, REDUCE->REVISE.
   weekly   redteam on all LIVE-ARMED theses + fair on every unsettled
            absolute-probability ledger row (T-001/T-002/T-005/T-009),
            recording Gemini's fairs as T-NNN-gemini rows in calibration.jsonl
@@ -17,6 +22,8 @@ Usage:
       --market 0.42 --context "nowcast 0.22 (2026-10-02)"
   second_opinion.py --thesis T-007 --mode redteam \\
       --context "live +5 YES @ 68.6 on 29FEB01-T1.5; pair gap 23.5c"
+  second_opinion.py --thesis T-007 --mode redteam --redteam-round 2 \\
+      --context "revised per round-1 repair list"
   second_opinion.py weekly
 """
 import argparse
@@ -59,12 +66,83 @@ def thesis_text(thesis_id):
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
+# KILL  = dead idea: name the fatal flaw, no revision round. (Old EXIT.)
+# REVISE = salvageable: steelman the live core, give a structured repair
+#         list; the proposer revises once and the critic re-scores.
+# PASS  = clean: no fatal flaw, no repair needed. (Old KEEP / clean.)
+# The machine-readable verdict comes from a fenced ```json block at the
+# end of the reply (see parse_redteam_verdict). The old KEEP/REDUCE/EXIT
+# words are NOT accepted: the prompt never requests them, and matching
+# them live turned "VERDICT: KEEP in PAPER" into a PASS (r4 review).
+# Old transcripts are human-read; no code path parses them.
+REDTEAM_VERDICTS = ("KILL", "REVISE", "PASS")
+MAX_REDTEAM_ROUNDS = 2  # round 1 red-team -> one revision -> round 2 re-score
+
+# Last fenced ```json (or bare ```) block in a reply. Deliberately the
+# LAST one: the prompt puts the verdict block at the end, so a quoted
+# block earlier in the prose can never outrank it.
+JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.S | re.I)
+
+
+def parse_redteam_verdict(response):
+    """Parse a constructive red-team reply into verdict + repair list.
+
+    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
+    Each repair is {"problem": str, "fix": str, "verify": str}; fields
+    default to "" when the model omits them. The verdict and repairs
+    are read ONLY from the trailing fenced ```json block:
+    {"verdict": ..., "repairs": [...], "driver": ...}. Prose verdicts
+    ("VERDICT: PASS" quoted in the critique, "KEEP in PAPER", bold or
+    numbered variants) are never parsed — four rounds of Markdown-regex
+    patches kept failing open on them (r1–r4 reviews), so the parser
+    is stdlib json.loads plus validation, nothing else. A reply with
+    no valid JSON block, or a verdict outside KILL/REVISE/PASS, returns
+    verdict None — callers must treat that as "no verdict, do not arm"
+    (never as a clean pass).
+    """
+    blocks = JSON_BLOCK_RE.findall(response)
+    data = None
+    for block in reversed(blocks):
+        try:
+            data = json.loads(block)
+            break
+        except (json.JSONDecodeError, ValueError):
+            continue
+    if data is None:
+        # The model may reply with bare JSON and no fences at all.
+        try:
+            data = json.loads(response.strip())
+        except (json.JSONDecodeError, ValueError):
+            return {"verdict": None, "repairs": []}
+    if not isinstance(data, dict):
+        return {"verdict": None, "repairs": []}
+    verdict = data.get("verdict")
+    verdict = verdict.upper() if isinstance(verdict, str) else None
+    if verdict not in REDTEAM_VERDICTS:
+        return {"verdict": None, "repairs": []}
+    repairs = []
+    raw = data.get("repairs") or []
+    if isinstance(raw, list):
+        for r in raw:
+            if not isinstance(r, dict):
+                continue
+            repairs.append({
+                "problem": str(r.get("problem") or ""),
+                "fix": str(r.get("fix") or ""),
+                "verify": str(r.get("verify") or ""),
+            })
+    return {"verdict": verdict, "repairs": repairs}
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -134,7 +212,10 @@ def cmd_fair(a):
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
@@ -178,33 +259,129 @@ def cmd_fair(a):
 
 def cmd_redteam(a):
     th = thesis_text(a.thesis)
+    rnd = getattr(a, "redteam_round", 1) or 1
     ctx_lines = []
     for r in ledger_rows(a.thesis):
         ctx_lines.append(
             f"- {r['ticker']}: team fair {r['fair_prob']:.3f}, "
             f"market {r['market_prob']:.3f} (recorded {r['recorded_at'][:10]})"
         )
+    # Constructive red-team (revamp 2026-11-20): the critic's job is not
+    # just to kill. On a dead idea it names the fatal flaw; on a
+    # salvageable idea it steelmans the live core and gives the exact
+    # repair that would make it testable. Workflow: round 1 -> if REVISE,
+    # the proposer revises ONCE -> round 2 re-scores; a second failure
+    # is KILL (no third round), so round 2 has no REVISE available.
+    # The round-2 finality is parameterized into the steps below, not
+    # bolted on as a contradicting preamble (review 2026-11-21).
+    # Verdict definitions (shared by both rounds): KILL covers a dead
+    # idea AND, for an open live position, a sound thesis whose position
+    # has lost its edge (r4 review M2 — the old "KILL = dead idea only"
+    # wording pushed the model away from KILL on weekly checks).
+    kill_def = ("KILL = dead idea (fatal flaw, nothing salvageable) or, "
+                "for an open live position, a sound thesis whose position "
+                "has lost its edge. ")
+    if rnd >= MAX_REDTEAM_ROUNDS:
+        repairs_step = ""
+        verdict_step = (
+            "4. End your reply with a fenced ```json block, exactly:\n"
+            '```json\n{"verdict": "KILL | PASS", '
+            '"repairs": [], '
+            '"driver": "one sentence naming which cited rows drive the verdict"}\n'
+            "```\n"
+            "This is the SECOND and FINAL round: the proposer has "
+            "already used its one revision, so REVISE is not available "
+            "— if a flaw survives, it is KILL. "
+            f"{kill_def}"
+            "PASS = clean: no fatal flaw, no repair needed. "
+            "The verdict value must be exactly KILL or PASS — no other "
+            "words. The JSON block is the machine-readable verdict; "
+            "write the verdict ONLY there, not as a prose VERDICT line.\n"
+        )
+    else:
+        repairs_step = (
+            "4. REPAIRS: if the idea is salvageable but not yet testable, "
+            "list each repair as a numbered item with three fields — "
+            "PROBLEM: what is wrong; FIX: the exact change to the thesis, "
+            "numbers, or evidence that fixes it; VERIFY: how the re-check "
+            "will confirm the fix (which number, read, or ledger row). "
+            "If no repair is needed, write 'REPAIRS: none'.\n"
+        )
+        verdict_step = (
+            "5. End your reply with a fenced ```json block, exactly:\n"
+            '```json\n{"verdict": "KILL | REVISE | PASS", '
+            '"repairs": [{"problem": "...", "fix": "...", "verify": "..."}], '
+            '"driver": "one sentence naming which cited rows drive the verdict"}\n'
+            "```\n"
+            "Repeat the step-4 repairs in the JSON repairs list (empty "
+            "list unless the verdict is REVISE). "
+            f"{kill_def}"
+            "REVISE = salvageable core with a repair list; the proposer gets "
+            "exactly one revision, then a re-score. "
+            "PASS = clean: no fatal flaw, no repair needed. "
+            "The verdict value must be exactly KILL, REVISE, or PASS — "
+            "no other words. The JSON block is the machine-readable "
+            "verdict; write the verdict ONLY there, not as a prose "
+            "VERDICT line.\n"
+        )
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
+        f"{repairs_step}"
+        f"{verdict_step}"
+        "Keep the whole reply under 500 words."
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
+    if rnd >= MAX_REDTEAM_ROUNDS and parsed["verdict"] == "REVISE":
+        parsed["verdict"] = "KILL"
+        parsed["repairs"] = []
+    log_call({"mode": "redteam", "thesis": a.thesis, "round": rnd,
+              "verdict": parsed["verdict"], "repairs": parsed["repairs"],
               "prompt_ctx": a.context, "response": out})
-    print(f"--- red team: {a.thesis} ---\n{out}\n")
+    print(f"--- red team: {a.thesis} (round {rnd}/{MAX_REDTEAM_ROUNDS}) ---\n{out}\n")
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
+        if parsed["verdict"] == "REVISE":
+            print("next step: proposer revises ONCE per the repair list, "
+                  f"then re-run with --redteam-round {rnd + 1}.")
 
 
 def live_yes_mid(ticker):
@@ -273,6 +450,11 @@ def main():
     ap.add_argument("--thinking-level", default=None,
                     choices=["minimal", "low", "medium", "high"],
                     help="gemini reasoning effort; omit for the model default")
+    ap.add_argument("--redteam-round", type=int, default=1,
+                    choices=range(1, MAX_REDTEAM_ROUNDS + 1),
+                    help="constructive red-team round: 1 (default) or 2 "
+                    "(final re-score after the proposer's one revision; "
+                    "REVISE is not available in round 2)")
     ap.add_argument("--record-calibration", action="store_true",
                     help="with --mode fair: upsert T-NNN-gemini row in calibration ledger")
     ap.add_argument("command", nargs="?", choices=["weekly"])

```


## Review

### 1. BLOCKERs

1. **`parse_redteam_verdict()` can still fail open on an earlier quoted JSON block.**
   `scanner/second_opinion.py`:
   ```python
   JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.S | re.I)
   ...
       blocks = JSON_BLOCK_RE.findall(response)
       data = None
       for block in reversed(blocks):
           try:
               data = json.loads(block)
               break
           except (json.JSONDecodeError, ValueError):
               continue
   ```
   `second_opinion.py` gates live arming (`PASS` clears §2b(b)) and weekly live-position kills, and `thesis_text()` now feeds the **entire untruncated thesis** (including run notes with historical verdicts/JSON) into a prompt whose step 1 requires quoting thesis text. Despite the docstring/comment stating that *only* the trailing fenced block is read so quoted blocks can never outrank it:
   - **Fallback to quoted prose block on syntax error:** If Gemini's final JSON block has invalid JSON (e.g. unescaped `"` inside `"driver"` or `"fix"` when quoting a citation), `except JSONDecodeError: continue` walks backward and parses an earlier fenced block quoted in the critique (e.g. a quoted prior `"PASS"`).
   - **Unanchored match on truncation / missing fences:** Because `JSON_BLOCK_RE` is not anchored to `\Z`, if Gemini quotes a fenced JSON block in step 1 and then hits output truncation mid-JSON at the end (no closing ```` ``` ````) or omits fences on its final verdict, `blocks[-1]` *is* the earlier quoted block.
   - **Unpaired fence corruption:** Any single unpaired ```` ``` ```` in quoted prose shifts every subsequent fence pair in `findall`, breaking valid trailing JSON blocks.
   - **Fix:** Match only one fence-free block anchored to end-of-reply — `re.search(r"```(?:json)?\s*((?:(?!```).)*?)\s*```\s*\Z", response, re.S | re.I)` — and `json.loads` only that match (or `response.strip()` when there are no fences), never falling back to earlier blocks.

2. **Round 2 (`--redteam-round 2`) neither checks Round-1 state nor feeds Round-1 `repairs`/`verify` into the prompt.**
   `scanner/second_opinion.py`:
   ```python
   def cmd_redteam(a):
       th = thesis_text(a.thesis)
       rnd = getattr(a, "redteam_round", 1) or 1
   ...
       if rnd >= MAX_REDTEAM_ROUNDS:
           repairs_step = ""
           verdict_step = (
   ...
               "This is the SECOND and FINAL round: the proposer has "
               "already used its one revision, so REVISE is not available "
               "— if a flaw survives, it is KILL. "
   ```
   and usage docstring:
   ```python
     second_opinion.py --thesis T-007 --mode redteam --redteam-round 2 \
         --context "revised per round-1 repair list"
   ```
   - **Blind re-check:** `gemini()` is stateless, and `cmd_redteam()` never reads `results/second_opinion.jsonl`. Round 1 parses and logs structured `repairs` (`problem`, `fix`, `verify`), where `verify` is explicitly *"how the re-check will confirm the fix."* Yet running the docstring's exact Round-2 command passes none of Round 1's flaws or `verify` checks into `prompt` — Gemini is told *"if a flaw survives, it is KILL"* without knowing what Round 1 flagged, allowing an unfixed thesis to score `PASS` and arm.
   - **Unenforced state transitions / verdict shopping:** Nothing prevents a caller or proposer agent from running `--redteam-round 2` after a Round-1 `KILL` (or `None`), or re-running `--redteam-round 2` repeatedly after a Round-2 `KILL` ("No third round") until a stochastic `PASS` is logged.
   - **Fix:** When `rnd == 2`, load the latest `"mode": "redteam"` record for `a.thesis` from `results/second_opinion.jsonl`; `SystemExit` unless `(rec.get("round"), rec.get("verdict")) == (1, "REVISE")`, and inject `rec["repairs"]` into the Round-2 prompt so Gemini checks each `verify` item explicitly.

---

### 2. MINORs

1. **Case-sensitive repair keys and blank repair dicts bypass the empty-repairs warning** (`scanner/second_opinion.py`, lines 128–145, 378):
   - Step 4 names the fields `PROBLEM` / `FIX` / `VERIFY` (uppercase) while Step 5's JSON template uses lowercase. Unlike `verdict.upper()`, dict keys in `data` and `r` are not lowercased. If Gemini emits `"PROBLEM"`/`"FIX"`/`"VERIFY"` (or `[{}]`), `parse_redteam_verdict()` appends `{"problem": "", "fix": "", "verify": ""}`, making `parsed["repairs"]` truthy and suppressing the `not parsed["repairs"]` warning at line 378 while logging blank repairs.
   - Direct `KILL`/`PASS` responses also retain any stray `repairs` entries (unlike line 365, which clears `repairs = []` on coerced `KILL`).
   - Normalize keys to lowercase, drop repair dicts where all three fields are empty, and force `repairs = []` when `verdict != "REVISE"`.

2. **Contradictory stdout when `REVISE` has no parseable repairs** (`scanner/second_opinion.py`, lines 378–384):
   - When `parsed["verdict"] == "REVISE"` and `not parsed["repairs"]`, both `if` blocks execute: it warns that *"the proposer has nothing concrete to revise"* and immediately prints *"next step: proposer revises ONCE per the repair list, then re-run with --redteam-round 2."* Change the second `if` to `elif parsed["verdict"] == "REVISE":`.

3. **Untruncated `thesis_text()` leaks prior team and Gemini fairs into `cmd_fair` / `weekly` calibration** (`scanner/second_opinion.py`, lines 76, 215–218):
   - Passing run notes containing team fairs and prior `T-NNN-gemini` numbers into `cmd_fair` relies solely on *"ignore all of them"* to avoid anchoring, degrading the independence of `T-NNN-gemini` rows recorded in `calibration.jsonl`. Consider keeping `fair` on the header-only text while giving `redteam` full text.

4. **Contradictory adjacent sentences in `scanner/methodology.md`** (lines 68–73):
   - Line 68 still states *"A candidate that cannot fill in all three dies at drafting and is noted in one line in the daily report (dead, not recycled)"*, immediately followed by the new sentence granting *"one same-run revision to fill the gap"* before dying at drafting. Reconcile the first sentence so agents reading `methodology.md` do not see conflicting rules.

5. **Ambiguous docstring note on legacy verdicts** (`scanner/second_opinion.py`, lines 10–11 vs. 85–88):
   - `"Legacy transcripts read KEEP->PASS, EXIT->KILL, REDUCE->REVISE"` implies code parses legacy tokens, whereas line 86 explicitly rejects them. Clarify that this mapping is for human readers of old transcripts only.

---

### 2b. PONYTAIL pass

1. **Collapse `findall` + `reversed` fallback loop in `parse_redteam_verdict`** (`scanner/second_opinion.py`, lines 95, 114–127) — **escalated to BLOCKER 1 above** because the fallback loop introduces a fail-open risk:
   - Replace `JSON_BLOCK_RE.findall` + `for block in reversed(blocks):` (15 lines) with a single anchored `re.search(r"```(?:json)?\s*((?:(?!```).)*?)\s*```\s*\Z", response, re.S | re.I)` (~6 lines) and one `json.loads` attempt.

2. **Delete unused `"driver"` key from the JSON schema** (`scanner/second_opinion.py`, lines 290, 314; `scanner/methodology.md`, line 302):
   - `cmd_redteam` demands `"driver"` in the JSON block and `parse_redteam_verdict()` discards it (steps 1–3 already cite rows in prose). Its only runtime effect is adding a free-text JSON string where unescaped quotes around citations can break `json.loads`.

3. **De-duplicate `cmd_redteam` prompt templates and double-written repairs** (`scanner/second_opinion.py`, lines 281–355):
   - `kill_def` is stated three times in the same prompt (`NOTE` at line 334, `2. FATAL FLAW` at line 346, and `{kill_def}` at lines 295/318).
   - Round 1 asks Gemini to write every `PROBLEM`/`FIX`/`VERIFY` repair twice (prose Step 4 + JSON Step 5) under a 500-word cap, wasting output budget and risking mid-JSON truncation when the trailing JSON block is already human-readable.
   - The `if/else` `verdict_step` blocks (lines 284–326) are ~80% identical; parameterizing just the allowed-verdict string, repairs example, and one round-specific sentence (plus dropping prose Step 4 and duplicate `kill_def` text) cuts ~30 lines.

4. **Drop pseudo-configurable `MAX_REDTEAM_ROUNDS`** (`scanner/second_opinion.py`, lines 90, 284, 363, 454):
   - `MAX_REDTEAM_ROUNDS = 2` + `range(1, MAX_REDTEAM_ROUNDS + 1)` + `rnd >= MAX_REDTEAM_ROUNDS` suggest N-round generality while the prompt and CLI help hardcode `"1 (default) or 2"` and `"SECOND and FINAL round"`. Use `choices=[1, 2]` and `rnd == 2`.

5. **Trim PR-review changelog comments** (`scanner/second_opinion.py`, lines 69–75, 85–88, 106–110, 275–280):
   - ~25 lines narrate prior review rounds (`r1–r4 reviews`, `r4 review M2`, `review 2026-11-21`) and historical thesis IDs already documented in `methodology.md`. Collapse to 1–2 line invariant comments.

---

### 3. Cannot judge from the diff alone

1. **Callers and journal consumers (`cmd_weekly` in `second_opinion.py` lines 211–272, `bayes_arm.py`, and the daily role-swap / arming scripts):** Cannot verify whether any caller still greps `VERDICT: KEEP | REDUCE | EXIT` from `response`/stdout, globs exact transcript labels (`redteam-{thesis}` vs. new `redteam-{thesis}-r{rnd}`), or correctly treats `"verdict": null` and `"REVISE"` in `results/second_opinion.jsonl` as non-arming.
2. **`gemini()` wrapper (`second_opinion.py` lines 27–58):** Cannot see `max_output_tokens`, request timeout, or whether `gemini()` can return `None` on failure (`JSON_BLOCK_RE.findall(None)` would raise `TypeError`), now that prompts carry full untruncated theses and ask for up to 500 words + JSON.
3. **`thesis_text()` section regex (`second_opinion.py` lines 59–66):** Cannot see the regex start/stop boundary to confirm that removing the 14-line / 3000-char cap cannot bleed across section headers in `scanner/theses.md`.

VERDICT: BLOCKER
