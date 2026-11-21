# Code review — constructive-redteam-second-opinion-r2 (2026-11-21)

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
index 49f42b6..3b10a13 100644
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
 
@@ -276,6 +280,54 @@ invalidation rule doesn't paper trade. (This is already our practice.)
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
@@ -365,7 +417,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
index f0286eb..ebc0662 100644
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
@@ -59,12 +66,85 @@ def thesis_text(thesis_id):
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
+# Line-anchored, bold-tolerant verdict match (review BLOCKER 2026-11-21):
+# Gemini routinely writes **VERDICT:** KILL, and the prompt asks it to
+# quote thesis/context text — a quoted "VERDICT: PASS" mid-reply must
+# never outrank the real verdict line at the end. Take the LAST
+# line-anchored match; the alternation is built from REDTEAM_VERDICTS
+# plus the legacy names so the constant stays the single source of truth.
+_VERDICT_WORDS = "|".join(REDTEAM_VERDICTS + tuple(LEGACY_VERDICTS))
+VERDICT_RE = re.compile(
+    rf"(?im)^\s*(?:[-*]|\d+[.)])?\s*\*{{0,2}}VERDICT\*{{0,2}}\s*:\s*\*{{0,2}}\s*"
+    rf"({_VERDICT_WORDS})\b"
+)
+_SECTION_RE = re.compile(
+    r"(?im)^\s*(?:\d+[.)]\s*)?\*{0,2}(?:FATAL FLAW|LIVE CORE|REPAIRS?)\b"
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
+    matches = list(VERDICT_RE.finditer(response))
+    verdict = None
+    if matches:
+        m = matches[-1]
+        # Guard: if a section header (FATAL FLAW / LIVE CORE / REPAIRS)
+        # follows the last VERDICT match, the match was a mid-body quote
+        # in a truncated reply, not the verdict line — no verdict.
+        if not _SECTION_RE.search(response[m.end():]):
+            verdict = LEGACY_VERDICTS.get(m.group(1).upper(),
+                                          m.group(1).upper())
+    repairs = []
+    rm = re.search(r"\*{0,2}REPAIRS?\*{0,2}\s*:\s*(.*?)(?=\*{0,2}VERDICT\*{0,2}\s*:|\Z)",
+                   response, re.S | re.I)
+    if rm:
+        # Strip bold markers first so "**PROBLEM**:" parses as "PROBLEM:".
+        block = rm.group(1).replace("**", "")
+        # Numbered or bulleted repairs: "1. PROBLEM: ... FIX: ... VERIFY: ..."
+        for item in re.split(r"(?m)^\s*(?:\d+[.)]|[-*])\s+", block):
+            item = item.strip()
+            if not item.strip(" .*-") or re.match(r"(?i)^none\b", item):
+                continue
+            def _field(name, text):
+                fm = re.search(rf"{name}:\s*(.*?)(?=(?:PROBLEM|FIX|VERIFY):|\Z)",
+                               text, re.S | re.I)
+                return fm.group(1).strip() if fm else ""
+            if any(k in item.upper() for k in ("PROBLEM", "FIX", "VERIFY")):
+                repairs.append({"problem": _field("PROBLEM", item),
+                                "fix": _field("FIX", item),
+                                "verify": _field("VERIFY", item)})
+            else:
+                repairs.append({"problem": item, "fix": "", "verify": ""})
+    return {"verdict": verdict, "repairs": repairs}
 
 
 def save_transcript(label, model, thinking_level, prompt, response):
@@ -178,33 +258,96 @@ def cmd_fair(a):
 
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
+    # never records a "REVISE" that invites another revision.
+    if rnd >= MAX_REDTEAM_ROUNDS and parsed["verdict"] == "REVISE":
+        parsed["verdict"] = "KILL"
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
+        if parsed["verdict"] == "REVISE" and rnd < MAX_REDTEAM_ROUNDS:
+            print("next step: proposer revises ONCE per the repair list, "
+                  f"then re-run with --redteam-round {rnd + 1}.")
 
 
 def live_yes_mid(ticker):
@@ -273,6 +416,10 @@ def main():
     ap.add_argument("--thinking-level", default=None,
                     choices=["minimal", "low", "medium", "high"],
                     help="gemini reasoning effort; omit for the model default")
+    ap.add_argument("--redteam-round", type=int, default=1, choices=[1, 2],
+                    help="constructive red-team round: 1 (default) or 2 "
+                    "(final re-score after the proposer's one revision; "
+                    "REVISE is not available in round 2)")
     ap.add_argument("--record-calibration", action="store_true",
                     help="with --mode fair: upsert T-NNN-gemini row in calibration ledger")
     ap.add_argument("command", nargs="?", choices=["weekly"])

```


## Review

### 1. BLOCKERs

**B1. `parse_redteam_verdict` misparses standard Markdown numbered headers (`**5. VERDICT:** KILL`), allowing a mid-body quoted `PASS`/`KEEP` to log as `"PASS"` on a `KILL` reply, and `_SECTION_RE` wipes out valid verdicts when the trailing sentence starts with `"Fatal flaw..."` / `"Live core..."` / `"Repairs..."`.**

Offending lines (`scanner/second_opinion.py`):
```python
VERDICT_RE = re.compile(
    rf"(?im)^\s*(?:[-*]|\d+[.)])?\s*\*{{0,2}}VERDICT\*{{0,2}}\s*:\s*\*{{0,2}}\s*"
    rf"({_VERDICT_WORDS})\b"
)
_SECTION_RE = re.compile(
    r"(?im)^\s*(?:\d+[.)]\s*)?\*{0,2}(?:FATAL FLAW|LIVE CORE|REPAIRS?)\b"
)
```
and
```python
    if matches:
        m = matches[-1]
        if not _SECTION_RE.search(response[m.end():]):
            verdict = LEGACY_VERDICTS.get(m.group(1).upper(),
                                          m.group(1).upper())
```
Two concrete failure modes on the `PAPER -> LIVE-ARMED` gate (`methodology.md` §2b):
1. **False `"PASS"` on a `KILL` reply:** `thesis_text()` now feeds the full untruncated `theses.md` section (including historical run notes with prior `VERDICT: PASS` / `VERDICT: KEEP` lines), and the prompt numbers sections `1.`–`5.` while requiring thesis/context quotes. When Gemini bolds numbered headers (`**2. FATAL FLAW:** ...`, `**5. VERDICT:** KILL`) or uses Markdown headings (`### VERDICT: KILL`) or bulleted headers (`- **FATAL FLAW:**`):
   - `VERDICT_RE` does **not** match `**5. VERDICT:** KILL` or `### VERDICT: KILL` (`\*{0,2}` is only *after* `(?:[-*]|\d+[.)])?`, and `#+` is absent).
   - `_SECTION_RE` does **not** match `**2. FATAL FLAW:**`, `- **FATAL FLAW:**`, or `### FATAL FLAW:` (`\*{0,2}` is only after `\d+[.)]`, with no `[-*]` or `#+`).
   If Gemini quoted an unprefixed `VERDICT: PASS` or `VERDICT: KEEP` earlier in the reply, `matches[-1]` is that quote, `_SECTION_RE.search(response[m.end():])` returns `None`, and `parse_redteam_verdict` logs `"verdict": "PASS"` for a `KILL` reply (also bypassing the round-2 `REVISE -> KILL` coercion). Likewise, a quote inside the last pre-verdict section (`4. REPAIRS` in round 1, `3. LIVE CORE` in round 2) has *no* subsequent section header for `_SECTION_RE` to catch if the reply truncates before the final line.
2. **False `None` discarding a valid `KILL` / `REVISE` / `PASS`:** Step 4/5 asks for `VERDICT: ... plus one sentence naming which cited rows drive the verdict`. Because `_SECTION_RE` is `(?i)` and ends at `\b` without requiring `:`, if Gemini puts that justification sentence on the next line starting with `"Fatal flaw in [cites: ...]"` / `"Live core ..."` / `"Repairs 1-2 ..."`, `_SECTION_RE.search(response[m.end():])` matches the prose sentence and discards the verdict as `None` (suppressing `"KILL"` in `second_opinion.jsonl`, including on `weekly` checks of `LIVE-ARMED` theses).

Fix: allow optional `#{1,6}`, `\*{0,2}`, and `(?:[-*]|\d+[.)])` before `VERDICT` and section names in both regexes, and require `\*{0,2}\s*:` at the end of `_SECTION_RE`.

---

### 2. MINORs

- **Silent repair erasure and bogus repair extraction in `parse_redteam_verdict` (`scanner/second_opinion.py`):**
  ```python
  rm = re.search(r"\*{0,2}REPAIRS?\*{0,2}\s*:\s*(.*?)(?=\*{0,2}VERDICT\*{0,2}\s*:|\Z)",
                 response, re.S | re.I)
  if rm:
      block = rm.group(1).replace("**", "")
      for item in re.split(r"(?m)^\s*(?:\d+[.)]|[-*])\s+", block):
          ...
          if any(k in item.upper() for k in ("PROBLEM", "FIX", "VERIFY")):
              repairs.append({"problem": _field("PROBLEM", item),
                              "fix": _field("FIX", item),
                              "verify": _field("VERIFY", item)})
  ```
  1. `any(k in item.upper() ...)` checks substrings without `:`, whereas `_field()` requires `{name}:`. Any unlabeled prose repair containing `"fix"`, `"problem"`, or `"verify"` (including `"prefix"` / `"unverified"`) enters the `if` branch and appends `{"problem": "", "fix": "", "verify": ""}`, dropping the text.
  2. `rm` is unanchored, matches singular `REPAIR:`, and runs even in round 2 (where there is no `REPAIRS` section) and on `PASS`/`KILL`. If sections 1–3 contain `"repair:"` (e.g., `"Round-1 repair: ..."`), `re.search` captures `2. FATAL FLAW` and `3. LIVE CORE` as repairs.
  3. `re.split(r"(?m)^\s*(?:\d+[.)]|[-*])\s+", block)` splits on nested sub-bullets (`- FIX:` / `- VERIFY:` under `1.`), shredding one repair into three incomplete dicts.
  4. `re.match(r"(?i)^none\b", item)` only skips literal `none`; `PASS`/`KILL` outputs like `REPAIRS: No repairs needed.` or `REPAIRS: N/A — fatal flaw.` log bogus repair items. Also `.replace("**", "")` misses single-asterisk `*PROBLEM:*`, and `rm`'s lookahead leaves trailing `###` headings attached to the last field.

- **`cmd_redteam` prompt misfits `weekly` / live-position checks (`scanner/second_opinion.py`):** `weekly` runs `redteam` on all `LIVE-ARMED` theses (and CLI docs show `--context "live +5 YES @ 68.6 ..."`). Defining `KILL = dead idea (fatal flaw, nothing salvageable)` and `REVISE = if the idea is salvageable but not yet testable` removes `EXIT`/`REDUCE` semantics for a sound, already-testable thesis whose *open live position* has lost its edge after market repricing, pushing Gemini toward `PASS` or awkward thesis-text edits.

- **Untruncated `thesis_text()` affects `fair` mode (`scanner/second_opinion.py`):** `fair` mode is documented as an *independent* fair-value estimate recorded as `T-NNN-gemini` in `calibration.jsonl`. Passing the full run-note history from `theses.md` into `cmd_fair` risks anchoring Gemini on team fair probabilities or prior Gemini fairs logged in those run notes.

- **Hardcoded `choices=[1, 2]` (`scanner/second_opinion.py`):** `--redteam-round` hardcodes `choices=[1, 2]` instead of `range(1, MAX_REDTEAM_ROUNDS + 1)`.

---

### 2b. PONYTAIL pass

- **P1 (MINOR-class): 21-line `REPAIRS` sub-field regex parser (`scanner/second_opinion.py`, lines 126–146) does not earn its complexity.**
  Nothing in this diff reads `repair["problem"]` / `["fix"]` / `["verify"]`: `cmd_redteam` only prints `len(parsed["repairs"])` and logs `parsed["repairs"]` right next to `"response": out` (which already contains the full human/LLM-readable repair block). Simpler alternative: either drop `repairs` sub-field parsing and parse only `verdict` (collapsing lines 126–146 to 0 lines), or if `second_opinion.jsonl` wants a `repairs` list on `REVISE`, extract only when `verdict == "REVISE"` by splitting an anchored `REPAIRS:` section on top-level `(?m)^\s*\d+[.)]\s+` into `list[str]` (~5 lines, eliminating `_field` and all four bugs above).

- **P2 (MINOR-class): Redundant `rnd < MAX_REDTEAM_ROUNDS` check and split `REVISE` branch (`scanner/second_opinion.py`, lines 335–350).**
  Line 335 already coerces `parsed["verdict"] = "KILL"` whenever `rnd >= MAX_REDTEAM_ROUNDS and parsed["verdict"] == "REVISE"`, so `and rnd < MAX_REDTEAM_ROUNDS` on line 348 is always `True` when `parsed["verdict"] == "REVISE"`. Collapse lines 345–350 into one `if parsed["verdict"] == "REVISE":` block without the dead condition.

---

### 3. Cannot judge from the diff alone

- **`cmd_weekly` (lines ~356–415 of `scanner/second_opinion.py`) and downstream consumers of `results/second_opinion.jsonl` / `gemini_logs/` (e.g., `bayes_arm.py`, daily runner):**
  - Whether any consumer still checks `KEEP | REDUCE | EXIT` strings, fails open on `"verdict": null`, or breaks on transcript labels changing from `redteam-{thesis}` to `redteam-{thesis}-r{rnd}`.
- **`gemini()` implementation in `scanner/second_opinion.py`:**
  - Whether `maxOutputTokens` is capped (especially when shared with thinking tokens under `--thinking-level`), since untruncated `thesis_text()` + raising the reply target from 250 to 400 words increases truncation risk.
  - Whether `prompt` is passed via CLI `argv` (`ARG_MAX` risk on large untruncated `theses.md` sections) vs stdin/HTTP body.
- **`cmd_fair` and `scanner/theses.md`:**
  - Whether `theses.md` run notes contain team fair probabilities or prior Gemini fairs that now leak into `cmd_fair` via untruncated `thesis_text()`.

VERDICT: BLOCKER
