# Code review — constructive-redteam-second-opinion-r4 (2026-11-21)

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
index 49f42b6..ad3c405 100644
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
 
@@ -276,6 +280,58 @@ invalidation rule doesn't paper trade. (This is already our practice.)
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
+  or ledger row). `parse_redteam_verdict()` parses the verdict and the
+  repairs from the reply and logs them to
+  `results/second_opinion.jsonl`; a reply with no parseable VERDICT
+  line is NO VERDICT, never a pass — do not arm on it.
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
@@ -365,7 +421,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
index f0286eb..469981a 100644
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
@@ -59,12 +66,139 @@ def thesis_text(thesis_id):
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
+# Legacy mapping for old transcripts: KEEP -> PASS, EXIT -> KILL,
+# REDUCE -> REVISE (a size/position repair, not a kill).
+REDTEAM_VERDICTS = ("KILL", "REVISE", "PASS")
+LEGACY_VERDICTS = {"KEEP": "PASS", "EXIT": "KILL", "REDUCE": "REVISE"}
+MAX_REDTEAM_ROUNDS = 2  # round 1 red-team -> one revision -> round 2 re-score
+
+
+# Line-anchored, bold-tolerant verdict match (reviews 2026-11-21):
+# Gemini bolds numbered headers ("**5. VERDICT:** KILL"), uses Markdown
+# headings ("### VERDICT: KILL") or bullets ("- **VERDICT:** KILL"), and
+# the prompt asks it to quote thesis/context text — a quoted
+# "VERDICT: PASS" mid-reply must never outrank the real verdict line.
+# _PREFIX covers an optional heading/bullet/number prefix, bold-tolerant,
+# so the real final verdict line matches in all those shapes. The
+# alternation is built from REDTEAM_VERDICTS plus the legacy names so
+# the constant stays the single source of truth.
+_VERDICT_WORDS = "|".join(REDTEAM_VERDICTS + tuple(LEGACY_VERDICTS))
+_PREFIX = r"^\s*(?:#{1,6}\s+)?(?:\*{0,2}\s*(?:[-*]|\d+[.)])\s*\*{0,2}\s*)?\*{0,2}"
+VERDICT_RE = re.compile(
+    # Separator after VERDICT is ":" normally, but Gemini sometimes
+    # writes "Verdict — KILL" or "Verdict is KILL"; all three count.
+    rf"(?im){_PREFIX}VERDICT\*{{0,2}}\s*(?::|[-—–]|\s+is\s+)\s*\*{{0,2}}\s*({_VERDICT_WORDS})\b"
+)
+# Section headers, same prefix tolerance. The trailing colon is required:
+# a justification sentence starting "Fatal flaw in [cites: ...]" must
+# NOT match (r2 review: it used to discard valid verdicts as None).
+_SECTION_RE = re.compile(
+    rf"(?im){_PREFIX}(?:FATAL FLAW|LIVE CORE|REPAIRS?)\*{{0,2}}\s*:"
+)
+# REPAIRS section header, line-anchored, plural only: a prose line
+# starting "Repair: ..." inside an earlier section must not anchor it.
+REPAIRS_RE = re.compile(rf"(?im){_PREFIX}REPAIRS\*{{0,2}}\s*:")
+# Singular fallback, numbered only ("4. REPAIR:"): plain r-string so
+# the {1,6} quantifier needs no f-string brace doubling.
+REPAIR_SINGULAR_RE = re.compile(
+    r"(?im)^\s*(?:#{1,6}\s+)?\*{0,2}\d+[.)]\s*\*{0,2}REPAIR\*{0,2}\s*:"
+)
+
+
+def parse_redteam_verdict(response):
+    """Parse a constructive red-team reply into verdict + repair list.
+
+    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
+    Each repair is {"problem": str, "fix": str, "verify": str}; fields
+    default to "" when the model omits them. A reply with no parseable
+    VERDICT line returns verdict None — callers must treat that as
+    "no verdict, do not arm" (never as a clean pass).
+    """
+    # Last line-anchored VERDICT match wins; fail closed on anything
+    # that looks like a mid-body quote. A real verdict line ends the
+    # reply (plus one short justification sentence). The guards below
+    # run ONLY on the text after the newline ending the verdict line:
+    # checking them on a mid-line slice misfired on the standard
+    # one-line form "5. VERDICT: KILL - Fatal flaw: [cites: ...]"
+    # (r3 review — the "-" separator plus "Fatal flaw:" matched the
+    # section regex and voided valid verdicts as None).
+    matches = list(VERDICT_RE.finditer(response))
+    verdict = None
+    m = None
+    if matches:
+        m = matches[-1]
+        nl = response.find("\n", m.end())
+        after = response[nl + 1:] if nl != -1 else ""
+        tail = response[m.end():]
+        if (not _SECTION_RE.search(after)
+                and not re.search(r"(?i)\b(?:PROBLEM|FIX|VERIFY)\s*:", after)
+                and not re.search(r"(?m)^\s*(?:#{1,6}\s+|\*{0,2}\d+[.)])", after)
+                and len(tail.strip()) <= 300):
+            verdict = LEGACY_VERDICTS.get(m.group(1).upper(),
+                                          m.group(1).upper())
+    repairs = []
+    # Repairs are parsed only on REVISE: on KILL/PASS (and round 2,
+    # where there is no REPAIRS section) any "repair:" prose is not a
+    # repair list, and parsing it would log bogus repairs. The repairs
+    # block is bounded by the verdict line itself (m.start()): take the
+    # LAST repairs header before it, so a quoted "REPAIRS:" in section 1
+    # or a repair quoting "VERDICT:" cannot mis-anchor the block.
+    if verdict == "REVISE" and m is not None:
+        hms = list(REPAIRS_RE.finditer(response, 0, m.start()))
+        if not hms:
+            hms = list(REPAIR_SINGULAR_RE.finditer(response, 0, m.start()))
+        if hms:
+            block = response[hms[-1].end():m.start()].replace("**", "")
+            # Top-level numbered items; fall back to bullets that start
+            # a PROBLEM field. Nested "- FIX:" / "- VERIFY:" sub-bullets
+            # must NOT split a repair apart.
+            items = re.split(r"(?m)^\s*\d+[.)]\s+", block)
+            if len(items) <= 1:
+                items = re.split(r"(?m)^\s*[-*]\s+(?=PROBLEM\s*:)", block)
+            # items[0] is preamble before the first marker ("Fix these
+            # two gaps:") — drop it unless it carries a labeled field.
+            if len(items) > 1 and not re.search(
+                    r"(?i)(?:PROBLEM|FIX|VERIFY)\s*:", items[0]):
+                items = items[1:]
+            for item in items:
+                item = item.strip()
+                # De-bullet continuation lines ("- FIX:" under "1.")
+                # so sub-bullet markers don't leak into field values.
+                item = re.sub(r"(?m)^\s*[-*]\s+", "", item)
+                if (not item.strip(" .*-")
+                        or re.match(r"(?i)^(none|no repairs|n/a)\b", item)):
+                    continue
+                def _field(name, text):
+                    fm = re.search(
+                        rf"\*{{0,2}}{name}\*{{0,2}}\s*:\s*(.*?)(?="
+                        rf"(?:\*{{0,2}}(?:PROBLEM|FIX|VERIFY)\*{{0,2}}\s*:)|\Z)",
+                        text, re.S | re.I)
+                    return fm.group(1).strip().strip("*").strip() if fm else ""
+                # Colon required: unlabeled prose merely containing the
+                # word "fix"/"problem" is preserved whole, not shredded
+                # into empty fields.
+                if re.search(r"(?i)(?:PROBLEM|FIX|VERIFY)\s*:", item):
+                    repairs.append({"problem": _field("PROBLEM", item),
+                                    "fix": _field("FIX", item),
+                                    "verify": _field("VERIFY", item)})
+                else:
+                    repairs.append({"problem": item, "fix": "", "verify": ""})
+    return {"verdict": verdict, "repairs": repairs}
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -134,7 +268,10 @@ def cmd_fair(a):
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
@@ -178,33 +315,106 @@ def cmd_fair(a):
 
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
+    # The round-2 finality is parameterized into steps 4-5 below, not
+    # bolted on as a contradicting preamble (review 2026-11-21).
+    if rnd >= MAX_REDTEAM_ROUNDS:
+        repairs_step = ""
+        verdict_step = (
+            "4. End with one line: VERDICT: KILL | PASS, plus one "
+            "sentence naming which cited rows drive the verdict. "
+            "This is the SECOND and FINAL round: the proposer has "
+            "already used its one revision, so REVISE is not available "
+            "— if a flaw survives, it is KILL. "
+            "KILL = dead idea (fatal flaw, nothing salvageable). "
+            "PASS = clean: no fatal flaw, no repair needed.\n"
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
+            "5. End with one line: VERDICT: KILL | REVISE | PASS, plus one "
+            "sentence naming which cited rows drive the verdict. "
+            "KILL = dead idea (fatal flaw, nothing salvageable). "
+            "REVISE = salvageable core with a repair list; the proposer gets "
+            "exactly one revision, then a re-score. "
+            "PASS = clean: no fatal flaw, no repair needed.\n"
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
+        "2. FATAL FLAW: if the idea is dead, name the single flaw that "
+        "kills it, in one line starting 'FATAL FLAW:'. If no flaw is "
+        "fatal, write 'FATAL FLAW: none'.\n"
+        "3. LIVE CORE: steelman the salvageable core in 1-2 sentences, "
+        "starting 'LIVE CORE:'. If there is nothing salvageable, write "
+        "'LIVE CORE: none'.\n"
+        f"{repairs_step}"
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
+    if rnd >= MAX_REDTEAM_ROUNDS and parsed["verdict"] == "REVISE":
+        parsed["verdict"] = "KILL"
+        parsed["repairs"] = []
+    log_call({"mode": "redteam", "thesis": a.thesis, "round": rnd,
+              "verdict": parsed["verdict"], "repairs": parsed["repairs"],
               "prompt_ctx": a.context, "response": out})
-    print(f"--- red team: {a.thesis} ---\n{out}\n")
+    print(f"--- red team: {a.thesis} (round {rnd}/{MAX_REDTEAM_ROUNDS}) ---\n{out}\n")
+    if parsed["verdict"] is None:
+        print("WARNING: no parseable VERDICT line — treat as NO VERDICT, "
+              "not a clean pass. Do not arm on this run.")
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
@@ -273,6 +483,11 @@ def main():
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
\n
## Review

### 1. BLOCKERs

**B1. `parse_redteam_verdict` can fail open (`"PASS"`) on `KILL`/`REVISE` replies, and silently drop valid `KILL` verdicts on live positions (`scanner/second_opinion.py:87-105, 140-154`)**
```python
LEGACY_VERDICTS = {"KEEP": "PASS", "EXIT": "KILL", "REDUCE": "REVISE"}
...
_VERDICT_WORDS = "|".join(REDTEAM_VERDICTS + tuple(LEGACY_VERDICTS))
_PREFIX = r"^\s*(?:#{1,6}\s+)?(?:\*{0,2}\s*(?:[-*]|\d+[.)])\s*\*{0,2}\s*)?\*{0,2}"
VERDICT_RE = re.compile(
    rf"(?im){_PREFIX}VERDICT\*{{0,2}}\s*(?::|[-—–]|\s+is\s+)\s*\*{{0,2}}\s*({_VERDICT_WORDS})\b"
)
...
    matches = list(VERDICT_RE.finditer(response))
    verdict = None
    m = None
    if matches:
        m = matches[-1]
        nl = response.find("\n", m.end())
        after = response[nl + 1:] if nl != -1 else ""
        tail = response[m.end():]
        if (not _SECTION_RE.search(after)
                and not re.search(r"(?i)\b(?:PROBLEM|FIX|VERIFY)\s*:", after)
                and not re.search(r"(?m)^\s*(?:#{1,6}\s+|\*{0,2}\d+[.)])", after)
                and len(tail.strip()) <= 300):
            verdict = LEGACY_VERDICTS.get(m.group(1).upper(),
                                          m.group(1).upper())
```
- **Fail-open via `"KEEP"` in live `VERDICT_RE`:** `theses.md` (now passed untruncated) and `methodology.md` repeatedly use the phrase `"keep in PAPER"`. If Gemini writes `5. VERDICT: KEEP in PAPER until fee math is fixed`, `VERDICT_RE` matches `KEEP\b` and `LEGACY_VERDICTS` maps it to `"PASS"` — clearing the arming gate (including in `--redteam-round 2`, which only coerces `"REVISE"`).
- **Fail-open via quoted prior `VERDICT:` + unparsed closing verdict:** Untruncated `thesis_text()` feeds historical run notes (which contain prior `VERDICT: PASS` / `VERDICT: KEEP` lines) into the prompt, and the prompt requires quoting thesis text. If Gemini quotes a `VERDICT: PASS` line within 300 chars of EOF and writes its real closing verdict in a natural form `VERDICT_RE` misses that does not start with `#` or `\*{0,2}\d+[.)]` — e.g. `**Final Verdict:** KILL — flaw survives.` (the round-2 prompt says `"This is the SECOND and FINAL round"`), ``- **VERDICT:** `KILL` ``, or `***5. VERDICT: KILL***` — `matches[-1]` latches onto the quoted `PASS`, all four `after`/`tail` guards pass, and `parse_redteam_verdict()` logs `"verdict": "PASS"` on a `KILL`.
- **False `None` suppressing `KILL` in `weekly`:** Numbered variants like `4. Final Verdict: KILL`, backticked ``5. VERDICT: `KILL` ``, or a valid `5. VERDICT: KILL — ...` whose required cited-row sentence exceeds 300 chars (each prompt-format `[cites: ...]` tag is ~75 chars) void a valid `KILL` to `None`, dropping live-position edge-loss signals in `results/second_opinion.jsonl`.

---

### 2. MINORs

**M1. Repair parser corrupts fields on substring matches (`prefix:`) and silently drops repairs (`scanner/second_opinion.py:116, 172, 186-191`)**
- Lines 186–191: `_field` lacks `\b` before `{name}` and before `(?:PROBLEM|FIX|VERIFY)` (unlike line 149). Any word ending in `problem`, `fix`, or `verify` followed by `:` — notably `"PROBLEM: Ticker prefix: KXCPI mismatch. FIX: Pin regex. VERIFY: ..."` — truncates `problem` at `prefix:` (`"Ticker pre"`) and overwrites `fix` with `"KXCPI mismatch."`, losing the real `FIX`.
- Line 172: `re.split(r"(?m)^\s*[-*]\s+(?=PROBLEM\s*:)", block)` is missing `(?i)` (and single-`*` italic tolerance after `.replace("**", "")`). Bulleted `- **Problem:** ...` items do not split; `_field` extracts only the first repair and silently drops repairs 2..N without triggering the empty-repairs warning.
- Line 116: `REPAIRS_RE` requires a trailing `:`, so Markdown headings without colons (`### 4. REPAIRS\n1. PROBLEM: ...`) fail to match and return `repairs: []`.

**M2. Prompt contradicts itself on `KILL` for open LIVE-ARMED positions (`scanner/second_opinion.py:341, 356, 361-376`)**
Line 361 says `KILL also covers a sound thesis whose position has lost its edge`, but step 2 (`if the idea is dead...`) and `verdict_step` (`KILL = dead idea (fatal flaw, nothing salvageable)`) define `KILL` exclusively as an unsalvageable idea, pushing the model away from `KILL` during `weekly` checks when the thesis mechanism is sound but the live position's edge has closed.

---

### 2b. PONYTAIL pass

**P1 [BLOCKER — hides B1's arming-gate correctness risk]. Replace 115 lines of Markdown regex scraping with stdlib `json.loads` (`scanner/second_opinion.py:88-202`)**
- `_PREFIX`, `VERDICT_RE`, `_SECTION_RE`, `REPAIRS_RE`, `REPAIR_SINGULAR_RE`, `parse_redteam_verdict`, and `_field` implement a custom 115-line prose/Markdown parser that has already required three rounds of regex patches (`r1`–`r3` in comments) and still fails open (B1) and corrupts fields (M1).
- `cmd_fair` in this same file (line 275) already uses `json` by instructing Gemini to return JSON.
- **Simpler alternative:** Ask Gemini in `cmd_redteam` to reply with JSON (or end with a fenced ```` ```json ```` block if free-form prose above it is wanted for human logs): `{"fatal_flaw": "...", "live_core": "...", "repairs": [{"problem": "...", "fix": "...", "verify": "..."}], "verdict": "KILL|REVISE|PASS", "driver": "..."}` (or pass `response_mime_type="application/json"` in `gemini()`). Collapse lines 88–202 into ~15 lines using `json.loads`, validating `verdict in REDTEAM_VERDICTS` and normalizing `repairs` dicts.

**P2. `LEGACY_VERDICTS` in live parsing (`scanner/second_opinion.py:87, 100, 152-153`)**
- Inside `second_opinion.py`, `parse_redteam_verdict` has one call site (`cmd_redteam`, line 392) on fresh replies whose prompt never requests `KEEP | REDUCE | EXIT`. Unless external code imports `parse_redteam_verdict` for historical transcripts, `LEGACY_VERDICTS` is unused generality that causes the `"VERDICT: KEEP in PAPER" -> "PASS"` hazard in B1. Delete it from live parsing (or gate behind an explicit `allow_legacy=False` flag if a backfill caller exists).

**P3. Duplicate `REPAIRS` header regexes (`scanner/second_opinion.py:116-120, 162-164`)**
- If regex parsing is retained instead of P1, `REPAIRS_RE` and `REPAIR_SINGULAR_RE` (plus two `finditer` passes) collapse into one regex (`REPAIR_SINGULAR_RE` also diverges from `_PREFIX`, missing `**4.** REPAIR:`). Subsumed if P1 is adopted.

---

### 3. Cannot judge from the diff alone

- **`gemini()` token limits & timeouts (`scanner/second_opinion.py:25-58`, not in diff):** Prompt input is now untruncated `theses.md` sections and output limit grew from 250 to 400 words across 5 sections. If `gemini()` sets a tight `max_output_tokens` (especially shared with thinking tokens under `--thinking-level`), replies will truncate before the final `VERDICT:` line and return `verdict: None`.
- **`thesis_text()` section regex (`scanner/second_opinion.py:55-65`, not in diff):** With `[:14]` and `[:3000]` removed, if the section regex in `thesis_text()` is greedy or misses a subheading/EOF boundary, it will now dump the rest of `theses.md` into the prompt.
- **Downstream consumers (`bayes_arm.py`, `cmd_weekly` at `scanner/second_opinion.py:421-482`, daily runner):** Cannot verify whether `cmd_weekly`, `bayes_arm.py`, or role-swap scripts parse `results/second_opinion.jsonl` / `gemini_logs/` for legacy `KEEP`/`REDUCE`/`EXIT` strings, check `verdict == "PASS"`, or expect a non-zero exit code on `None`/`KILL`/`REVISE`.
- **External callers of `parse_redteam_verdict`:** Cannot see if tests or scripts import `parse_redteam_verdict` expecting Markdown inputs or `LEGACY_VERDICTS`.

VERDICT: BLOCKER
