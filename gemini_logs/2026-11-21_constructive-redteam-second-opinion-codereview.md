# Code review — constructive-redteam-second-opinion (2026-11-21)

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
index 49f42b6..2cee9d1 100644
--- a/scanner/methodology.md
+++ b/scanner/methodology.md
@@ -66,7 +66,10 @@ lines before it may enter triage:
   the rough capacity. If the honest expected edge is inside the fee
   floor, the candidate dies at drafting.
 A candidate that cannot fill in all three dies at drafting and is noted
-in one line in the daily report (dead, not recycled). The same bar
+in one line in the daily report (dead, not recycled). A pitch that fails
+the screen gets a one-line "what's missing" note with it, so the drafter
+can revise it once in the same run (constructive red-team, §2) instead of
+losing the idea to a bare rejection. The same bar
 applies to source proposals: a source must name the profitable edge it
 feeds, not just data we lack.
 
@@ -276,6 +279,54 @@ invalidation rule doesn't paper trade. (This is already our practice.)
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
@@ -365,7 +416,9 @@ gate in `bayes_arm.py` passes mechanically (posterior mean >0c net of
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
diff --git a/scanner/pmus_pairs.py b/scanner/pmus_pairs.py
index b6c398f..f45558c 100644
--- a/scanner/pmus_pairs.py
+++ b/scanner/pmus_pairs.py
@@ -13,8 +13,30 @@ edge_cents = 100 - (leg1 + leg2 + fee_K + fee_P).
 
 Fees (taker, per 1 contract/share):
   Kalshi: ceil(0.07 * p * (1-p) * 100)          [live_trade.taker_fee_cents]
-  PMUS:   ceil(0.0695 * p * (1-p) * 100)        [docs.polymarket.us/fees;
-           empirically confirmed 2026-10-08: 1c on 90c buy and 89.9c sell]
+  PMUS:   ceil(coef * p * (1-p) * 100), coef date-dependent (see below):
+          gross 0.0695 outside the rebate window; net 0.02085
+          (= 0.0695 * 0.30) while Polymarket US rebates 70% of the
+          taker fee on API trades on straights, 2026-11-21 00:01 ET
+          through 2026-12-31 (email 2026-11-20, "API Trades Now Earn
+          70% Taker Fee Rebates on Polymarket US"; Polymarket intends
+          to extend). Rebates are paid weekly on Thursdays, moving to
+          daily — so the net fee is realized with a lag, and the 1c
+          floor in pmus_fee_cents makes the screen's net fee
+          conservative vs the 0.30x gross actually paid. The code picks
+          net vs gross from the calendar date (ET), never a manual flag.
+          [docs.polymarket.us/fees; gross empirically confirmed
+          2026-10-08: 1c on 90c buy and 89.9c sell]
+
+Settled legs: every registry pair's Kalshi leg settled in Nov 2026
+(the Nov 3 midterm election settled 11 politics legs Nov 4, AK last
+on Nov 18; the Oct FOMC legs settled Oct 28). A settled leg has an
+empty book, which used to print as the misleading error "kalshi book
+one-sided" and looked like a broken writer. check_pair now reads the
+market status first and reports a settled leg as a distinct CLOSED
+row (no error) — the 24h freshness guard in anomaly_screen.py only
+counts rows carrying edges, so a CLOSED row neither overwrites the
+pair's last good row nor counts as a failed run. The screen can only
+FLAG again once the registry holds live pairs (S-067 refresh).
 
 No mids anywhere in the trigger math — you cross the spread or you have
 nothing (Gemini Pro review 2026-10-08).
diff --git a/scanner/second_opinion.py b/scanner/second_opinion.py
index f0286eb..349ed88 100644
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
@@ -59,12 +66,63 @@ def thesis_text(thesis_id):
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
+def parse_redteam_verdict(response):
+    """Parse a constructive red-team reply into verdict + repair list.
+
+    Returns {"verdict": "KILL"|"REVISE"|"PASS"|None, "repairs": [...]}.
+    Each repair is {"problem": str, "fix": str, "verify": str}; fields
+    default to "" when the model omits them. A reply with no parseable
+    VERDICT line returns verdict None — callers must treat that as
+    "no verdict, do not arm" (never as a clean pass).
+    """
+    m = re.search(r"VERDICT:\s*(KILL|REVISE|PASS|KEEP|REDUCE|EXIT)\b",
+                  response, re.I)
+    verdict = None
+    if m:
+        v = m.group(1).upper()
+        verdict = LEGACY_VERDICTS.get(v, v)
+    repairs = []
+    rm = re.search(r"REPAIRS?:\s*(.*?)(?=VERDICT:|\Z)", response, re.S | re.I)
+    if rm:
+        block = rm.group(1)
+        # Numbered repairs: "1. PROBLEM: ... FIX: ... VERIFY: ..."
+        for item in re.split(r"(?m)^\s*\d+[.)]\s*", block):
+            item = item.strip()
+            if not item or item.lower() in ("none", "none."):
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
@@ -178,33 +236,80 @@ def cmd_fair(a):
 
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
+    final_round = ("This is the SECOND and FINAL red-team round on this "
+                   "thesis: the proposer has already used its one revision. "
+                   "Your verdict must be KILL or PASS — REVISE is not "
+                   "available this round; if a flaw survives, it is KILL.\n"
+                   if rnd >= MAX_REDTEAM_ROUNDS else "")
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
+        f"{final_round}"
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
+        "4. REPAIRS: if the idea is salvageable but not yet testable, "
+        "list each repair as a numbered item with three fields — "
+        "PROBLEM: what is wrong; FIX: the exact change to the thesis, "
+        "numbers, or evidence that fixes it; VERIFY: how the re-check "
+        "will confirm the fix (which number, read, or ledger row). "
+        "If no repair is needed, write 'REPAIRS: none'.\n"
+        "5. End with one line: VERDICT: KILL | REVISE | PASS, plus one "
+        "sentence naming which cited rows drive the verdict. "
+        "KILL = dead idea (fatal flaw, nothing salvageable). "
+        "REVISE = salvageable core with a repair list; the proposer gets "
+        "exactly one revision, then a re-score. "
+        "PASS = clean: no fatal flaw, no repair needed.\n"
+        "Keep the whole reply under 400 words."
     )
     out = gemini(prompt, thinking_level=getattr(a, "thinking_level", None),
-                 label=f"redteam-{a.thesis}")
-    log_call({"mode": "redteam", "thesis": a.thesis,
+                 label=f"redteam-{a.thesis}-r{rnd}")
+    parsed = parse_redteam_verdict(out)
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
+        elif parsed["verdict"] == "REVISE":
+            print("WARNING: REVISE on the final round is not available — "
+                  "treat as KILL (no third round).")
 
 
 def live_yes_mid(ticker):
@@ -273,6 +378,10 @@ def main():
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

1. **`parse_redteam_verdict()` can silently return `"PASS"` on a `KILL` or `REVISE` reply (live-arming gate bypass)** — `scanner/second_opinion.py`:
   ```python
   m = re.search(r"VERDICT:\s*(KILL|REVISE|PASS|KEEP|REDUCE|EXIT)\b",
                 response, re.I)
   ```
   Two compounding bugs on the gate that clears theses from `PAPER` to `LIVE-ARMED`:
   - **First-match & unanchored regex:** `re.search` matches the *first* `VERDICT: ...` anywhere in `response`, not the final verdict line. `thesis_text()` now passes the entire untruncated `theses.md` section (including historical run/red-team notes), prompt item 1 requires Gemini to quote disputed thesis/context text, and item 4 asks for `VERIFY:` steps (e.g., `VERIFY: re-run red-team for VERDICT: PASS`). Any quoted `VERDICT: PASS` / `VERDICT: KEEP` or `VERIFY: ... VERDICT: PASS` earlier in the reply matches first, returning `"PASS"` even when line 5 is `VERDICT: KILL` or `VERDICT: REVISE`.
   - **No Markdown bold handling:** Gemini routinely outputs `**VERDICT:** KILL`, `**VERDICT**: KILL`, or `VERDICT: **KILL**`. None of those match `r"VERDICT:\s*(KILL|...)"` (returning `None`, or worse: matching an unbolded quoted `VERDICT: PASS` above while missing the bolded `**VERDICT:** KILL` at the bottom).
   - **Fix:** Match line-anchored `VERDICT` lines allowing optional list markers and `**` wrappers, take the *last* match, and ensure no section header (`FATAL FLAW` / `LIVE CORE` / `REPAIRS`) follows it so a truncated reply cannot fall back to an earlier quote:
     ```python
      VERDICT_RE = re.compile(
         r"(?im)^\s*(?:[-*]|\d+[.)])?\s*\*{0,2}VERDICT\*{0,2}\s*:\s*\*{0,2}"
         r"(KILL|REVISE|PASS|KEEP|REDUCE|EXIT)\b"
     )
     matches = list(VERDICT_RE.finditer(response))
     m = matches[-1] if matches else None
     if m and re.search(r"(?im)^\s*(?:\d+[.)]\s*)?\*{0,2}(?:FATAL FLAW|LIVE CORE|REPAIRS?)\b",
                        response[m.end():]):
         m = None
     ```

---

### 2. MINORs

1. **Round 2 prompt contradicts itself and logs `"REVISE"` instead of `"KILL"` to `results/second_opinion.jsonl`** — `scanner/second_opinion.py`:
   - `final_round` (lines 252–256) says `REVISE is not available this round; if a flaw survives, it is KILL`, but item 4 still asks for `REPAIRS` and item 5 at the bottom of the prompt (lines 285–290) still instructs `End with one line: VERDICT: KILL | REVISE | PASS` and defines `REVISE`.
   - `log_call(...)` (lines 296–298) runs *before* the round check on lines 310–312, so a round-2 `REVISE` is journaled to `second_opinion.jsonl` as `"verdict": "REVISE"` while only stdout prints `"treat as KILL"`. Any downstream reader of `second_opinion.jsonl` sees `"REVISE"` (hold in `PAPER` / invite another revision) instead of `"KILL"`. Coerce `verdict = "KILL"` when `rnd >= MAX_REDTEAM_ROUNDS and verdict == "REVISE"` before `log_call`.

2. **`parse_redteam_verdict()` repair parser silently drops or mangles common Markdown formatting** — `scanner/second_opinion.py` (lines 106–124):
   - `**REPAIRS**:` misses `r"REPAIRS?:"`, returning `repairs = []`.
   - `1. **PROBLEM**: ... **FIX**: ... **VERIFY**: ...` triggers `any(k in item.upper() ...)` = `True`, then `_field` misses `rf"{name}:"` on all three fields and logs `{"problem": "", "fix": "", "verify": ""}`. `**PROBLEM:** ...` leaves `**` inside captured values.
   - Bulleted repairs (`- PROBLEM: ...`) are not split by `r"(?m)^\s*\d+[.)]\s*"`, silently dropping all repairs after the first.
   - `5. **VERDICT:** ...` leaves `"**"` in `block` before `(?=VERDICT:)`, appending a bogus `{"problem": "**", ...}` repair; `"REPAIRS: None needed."` misses `in ("none", "none.")` and logs a bogus repair on a clean `PASS`.

3. **Contradictory drafting rule in docs** — `scanner/methodology.md` (lines 68–72):
   - Retains `"dies at drafting and is noted in one line in the daily report (dead, not recycled)"` immediately before `"gets a one-line 'what's missing' note with it, so the drafter can revise it once in the same run ... instead of losing the idea to a bare rejection"`. Clarify that it dies at drafting *after* failing the single same-run revision.

---

### 2b. PONYTAIL pass

1. **Over-engineered 3-field prose scraper in `parse_redteam_verdict()`** (`scanner/second_opinion.py`, lines 105–124):
   - `cmd_redteam` only uses `len(parsed["repairs"])` for a stdout count right after printing the full `out`, and `log_call` writes `repairs` next to `"response": out` in the same JSONL entry. No mechanical gate executes English prose in `problem`/`fix`/`verify`, while the 20-line regex/nested-`_field` splitter breaks on standard Markdown.
   - **Simpler alternative:** Unless an external caller indexes `repairs[i]["problem"|"fix"|"verify"]`, collapse `parse_redteam_verdict(response)` to ~8 lines returning just the verdict (`"KILL" | "REVISE" | "PASS" | None`). If `repairs` must stay in the JSONL schema, store stripped bullet/numbered lines as `list[str]` instead of sub-field dicts.

2. **Unused constant `REDTEAM_VERDICTS`** (`scanner/second_opinion.py`, line 86):
   - Defined once, never referenced in `second_opinion.py` (while `"KILL | REVISE | PASS"` is hardcoded in both the regex and prompt). Delete unless imported externally.

3. **Redundant round-2 prompt bolt-on** (`scanner/second_opinion.py`, lines 88, 252–256, 285–290, 307–312):
   - `--redteam-round` has `choices=[1, 2]`. Instead of prepending `final_round` *and* keeping contradicting `REVISE` instructions in item 5 + a post-hoc warning branch, parameterize item 5 directly (`"VERDICT: KILL | PASS (round 2 final: any surviving flaw is KILL)"` when `rnd == 2`) and coerce round-2 `REVISE` -> `KILL` in one line before `log_call`.

---

### 3. Cannot judge from the diff alone

1. **`scanner/pmus_pairs.py` implementation is absent from the diff:** Only the module docstring changed. Cannot verify whether `pmus_fee_cents` and `check_pair` actually implement:
   - the ET window (`2026-11-21 00:01 ET` through `2026-12-31` end-of-day — note the docstring says both `"2026-11-21 00:01 ET"` and `"from the calendar date (ET)"`),
   - multi-contract fee math (the `1c` net floor is only guaranteed >= `0.30 * gross_ceiled` per single contract; for `N > 1` contracts inside a single `ceil`, e.g. 5 shares @ 90c, `ceil(5 * 0.18765) = 1c < 0.30 * ceil(5 * 0.6255) = 1.2c`),
   - whether live cash/daily-loss/kill-switch accounting uses gross fees paid at fill time vs lagged Thursday rebates,
   - `CLOSED` market-status rows and compatibility with `anomaly_screen.py`,
   or whether code changes in `pmus_pairs.py` were accidentally omitted from this commit.
2. **Downstream callers of `second_opinion.py` (`bayes_arm.py`, `cmd_weekly` in lines 316–377, daily runner):** Cannot verify whether any caller reads `results/second_opinion.jsonl` or `gemini_logs/` expecting legacy verdict names (`KEEP`/`REDUCE`/`EXIT`), the old transcript label `redteam-{thesis}` (changed on line 294 to `redteam-{thesis}-r{rnd}`), `REDTEAM_VERDICTS`, or `repairs[i]` sub-keys.

VERDICT: BLOCKER
