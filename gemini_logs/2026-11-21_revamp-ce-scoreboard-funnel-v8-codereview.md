# Code review — revamp-ce-scoreboard-funnel-v8 (2026-11-21)

- model: gemini-4-carbon
- thinking: high
- scope: git diff HEAD -- scanner/family_scoreboard.py only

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
diff --git a/scanner/family_scoreboard.py b/scanner/family_scoreboard.py
index 4a939ce..03f1561 100644
--- a/scanner/family_scoreboard.py
+++ b/scanner/family_scoreboard.py
@@ -27,6 +27,7 @@ from pathlib import Path
 BASE = Path(__file__).resolve().parent
 HYPOTHESES = BASE / "hypotheses.md"
 THESES = BASE / "theses.md"
+LIVE_TRADES = BASE / "results" / "live_trades.jsonl"
 MD_OUT = BASE / "family_scoreboard.md"
 JSON_OUT = BASE / "results" / "family_scoreboard.json"
 
@@ -203,7 +204,7 @@ NOTES = {
 
 def parse_hypotheses(path):
     """Return {hid: {title, status, verdict, outcome, text}} from the ledger."""
-    text = path.read_text()
+    text = path.read_text(encoding="utf-8")
     parts = re.split(r"(?:^|\n)#{2,3} (H-\d{3,}) — ", text)
     entries = {}
     for i in range(1, len(parts), 2):
@@ -238,22 +239,61 @@ def parse_hypotheses(path):
     return entries
 
 
-def parse_graduations(path):
-    """Return {hid: [thesis_id, ...]} from explicit origin lines.
+def _ever_armed(status):
+    """True if a theses.md Status line shows the thesis reached LIVE-ARMED.
 
-    A thesis counts as graduated only on an explicit "Tracking
-    hypothesis" line (or the "Graduation package" fallback). A list per
-    hid because one hypothesis can graduate more than one thesis.
+    Positive matching only, on the canonical phrasings: Status starts
+    with "armed" / "LIVE-ARMED" (unless immediately followed by
+    "gate"), or "was [briefly|once] LIVE-ARMED" / "previously" /
+    "formerly" (bare "ARMED" too). Negated and bare mentions do not
+    count. Markdown markers are stripped first; whitespace is
+    collapsed, so hard-wrapped negations cannot bypass the guards.
+    (A canonical "- **Ever armed:** yes" field in theses.md,
+    including T-012, would delete this function — a theses.md edit
+    for the coordinator, not this script.)
     """
-    text = path.read_text()
+    s = re.sub(r"[*`]", "", status)
+    s = re.sub(r"\s+", " ", s).strip().lower()
+    return bool(re.search(
+        r"(?:^|(?<!\bnot )(?<!\bnever )\b(?:was(?:\s+(?:briefly|once))?|previously|formerly)\s+)"
+        r"(?:live-)?armed\b(?!\s+gate\b)", s))
+
+
+def parse_theses(path):
+    """Return (grads, armed, all_ids).
+
+    grads is {hid: [thesis_id, ...]}: a thesis counts as graduated
+    only on an explicit "Tracking hypothesis" line (or the
+    "Graduation package" fallback). A list per hid because one
+    hypothesis can graduate more than one thesis. armed is
+    {thesis_id ever LIVE-ARMED}, read in the same pass over
+    theses.md, so the two parses can never drift apart. all_ids is
+    every T-NNN section header, for validating thesis ids found
+    elsewhere (trade rows).
+    """
+    text = path.read_text(encoding="utf-8")
     sections = re.split(r"(?:^|\n)## (T-\d{3,}) — ", text)
-    grads = {}
+    grads, armed, all_ids = {}, set(), set()
     for i in range(1, len(sections), 2):
         tid, body = sections[i], sections[i + 1]
+        all_ids.add(tid)
         # Cut at the next section header: theses.md has trailing
         # non-thesis sections ("## SPR-001", "## Closed / dead") after
         # the last T-NNN, which must not be attributed to it.
         body = re.split(r"\n## ", body, maxsplit=1)[0]
+        # Status bullet, including hard-wrapped continuation lines:
+        # theses.md wraps bullets, so "was LIVE-ARMED" may sit on a
+        # later indented line. A continuation line is indented and
+        # starts with a non-space char that is not a list marker
+        # ("- "/"* ") or a header ("#") — so a wrapped "**LIVE-ARMED**"
+        # or "-$12.50" line is kept, while a tab-indented sub-bullet
+        # is not absorbed. Tolerate "- **Status**: ..." (colon
+        # outside the bold) as well as "- **Status:** ...".
+        sm = re.search(
+            r"(?m)^[ \t]*-\s+\*\*Status:?\*\*:?[ \t]*([^\n]*(?:\n[ \t]+(?![-*][ \t]|#)\S[^\n]*)*)",
+            body)
+        if sm and _ever_armed(sm.group(1)):
+            armed.add(tid)
         # Tolerate bold formatting: "Tracking hypothesis:** H-NNN" as
         # well as "Tracking hypothesis: H-NNN". The words must be
         # separated by spaces on one line — except that a line break may
@@ -278,7 +318,65 @@ def parse_graduations(path):
             # double-count the thesis.
             for hid in dict.fromkeys(re.findall(r"H-\d{3,}", m.group(1))):
                 grads.setdefault(hid, []).append(tid)
-    return grads
+    return grads, armed, all_ids
+
+
+def _fmt_ids(ids):
+    """Sorted, comma-joined thesis ids, or "none" for an empty set."""
+    return ", ".join(sorted(ids)) or "none"
+
+
+def count_traded_theses(path):
+    """Return (thesis ids with live trades or None, skipped-or-reason).
+
+    Only kind == "order" rows with env == "prod" count:
+    live_trades.jsonl also logs "note" rows (watch summaries) and
+    "close_pnl" rows, which mention theses without being trades, and a
+    demo/paper order row must never count as a live trade. Splits
+    combined labels ("T-009/T-007", "T-009; T-007") into their
+    component theses; ids are uppercased, so lowercase "t-012" in a
+    trade row still counts. None means the traded count is unknown
+    (missing / unreadable / no valid rows), with the reason string as
+    the second value; otherwise the second value is the malformed-line
+    count. Never an invented number, and never a 0 that looks measured.
+    """
+    try:
+        lines = path.read_text(encoding="utf-8").splitlines()
+    except FileNotFoundError:
+        return None, f"{path.name} not found — traded unknown"
+    except (OSError, UnicodeDecodeError):
+        # No raw exception text in the note: it lands in committed
+        # markdown, and an OS error string carries a filesystem path.
+        return None, f"{path.name} unreadable — traded unknown"
+    traded, skipped, valid_dicts = set(), 0, 0
+    for line in lines:
+        line = line.strip()
+        if not line:
+            continue
+        try:
+            row = json.loads(line)
+        except json.JSONDecodeError:
+            skipped += 1
+            continue
+        # A parsed non-dict row (e.g. `123`, `null`) is malformed,
+        # not a trade.
+        if not isinstance(row, dict):
+            skipped += 1
+            continue
+        valid_dicts += 1
+        if row.get("kind") == "order" and row.get("env") == "prod":
+            # \b blocks "TEST-001" / "MKT-001" (S/K are word chars)
+            # and "FOO_T-001" (_ is a word char), while still
+            # splitting "T-009/T-007", "T-009; T-007", "T-009-T-007".
+            traded.update(re.findall(
+                r"\bT-\d{3,}\b",
+                str(row.get("thesis") or "").upper()))
+    if valid_dicts == 0:
+        # All-corrupt (or empty): a 0 here would look measured.
+        # Empty (readable, nothing to parse) is not "corrupt".
+        reason = "empty" if skipped == 0 else "no valid rows"
+        return None, f"{path.name} {reason} — traded unknown"
+    return traded, skipped
 
 
 def _kw_hit(text, kw):
@@ -307,7 +405,7 @@ def classify(hid, entry):
 
 def main():
     entries = parse_hypotheses(HYPOTHESES)
-    grads = parse_graduations(THESES)
+    grads, armed_theses, all_thesis_ids = parse_theses(THESES)
     if not entries:
         sys.exit("no hypothesis entries parsed from hypotheses.md")
     # Fail loudly on bad OVERRIDES: a mistyped or retired H-id, or a
@@ -402,6 +500,94 @@ def main():
         f["family"],
     ))
 
+    # --- Funnel (revamp §F): entries -> TESTING -> closed -> CONFIRMED
+    # -> theses -> armed -> traded, from this same parse. Two
+    # non-obvious exceptions: T-013 graduated from INCONCLUSIVE H-033,
+    # so no CONFIRMED filter; and T-012's armed status comes only from
+    # the trade log (its Status line never says armed), so a thesis
+    # with a live order row counts as ever-armed. If live_trades.jsonl
+    # is missing/unreadable, traded is unknown ("? traded", JSON null)
+    # and the armed -> traded conversion is skipped, so a missing file
+    # cannot fabricate a bottleneck. entries is non-empty (main exits
+    # above otherwise), so the entries -> TESTING transition always
+    # exists.
+    # entry["outcome"] is UPPERCASE ("CONFIRMED", "QUEUED", ...); the
+    # per-family loop lowercases it, so normalize here.
+    outcomes = Counter(e["outcome"].upper() for e in entries.values())
+    closed = sum(outcomes[k] for k in ("CONFIRMED", "REJECTED",
+                                       "INCONCLUSIVE", "STALE"))
+    testing = closed + outcomes["TESTING"] + outcomes["BLOCKED"]
+    grad_theses = {tid for tids in grads.values() for tid in tids}
+    traded_result, traded_info = count_traded_theses(LIVE_TRADES)
+    traded_ok = traded_result is not None
+    traded_theses = traded_result if traded_ok else set()
+    if traded_ok:
+        unknown_traded = traded_theses - all_thesis_ids
+        if unknown_traded:
+            # A typo'd thesis id in a trade row must not inflate traded
+            # or armed: warn and drop it, like the Status/Verdict
+            # mismatch warning above.
+            print(f"WARNING: live_trades.jsonl names unknown theses "
+                  f"{sorted(unknown_traded)} — not counted as traded")
+            traded_theses -= unknown_traded
+        # The note is built AFTER the filter, so its count always
+        # matches the id list printed alongside it.
+        traded_note = (f"{len(traded_theses)} distinct theses in "
+                       f"{LIVE_TRADES.name}"
+                       + (f" ({traded_info} malformed "
+                          f"{'line' if traded_info == 1 else 'lines'} skipped)"
+                          if traded_info else ""))
+        if traded_info:
+            # A malformed line may hide a thesis whose only prod order
+            # was on it: say so on stdout, like the unknown-thesis
+            # warning above, instead of silently reporting a smaller
+            # measured count.
+            print(f"WARNING: live_trades.jsonl has {traded_info} malformed "
+                  f"{'line' if traded_info == 1 else 'lines'} — any thesis "
+                  f"whose only prod order was on one is missing from traded")
+    else:
+        traded_note = traded_info
+    armed_theses |= traded_theses
+    traded_pipeline = traded_theses & grad_theses
+    traded_pipeline_str = _fmt_ids(traded_pipeline) if traded_ok else "unknown"
+    armed_note = ("" if traded_ok else " (trade-log backfill unavailable — "
+                  "theses armed only via the trade log, e.g. T-012, "
+                  "are not counted)")
+    funnel_stages = [
+        ("entries", len(entries)),
+        ("TESTING", testing),
+        ("closed", closed),
+        ("CONFIRMED", outcomes["CONFIRMED"]),
+        ("theses", len(grad_theses)),
+        ("armed", len(grad_theses & armed_theses)),
+        # Unknown, not zero, when the trade log is unreadable.
+        ("traded", len(traded_pipeline) if traded_ok else None),
+    ]
+    transitions = [(r / l, f"{ln} → {rn}")
+                   for (ln, l), (rn, r) in zip(funnel_stages, funnel_stages[1:])
+                   if l > 0 and r is not None]
+    bottleneck = min(transitions, key=lambda x: x[0])[1]
+    funnel_line = ("Funnel: " + " → ".join(
+        f"{v if v is not None else '?'} {n}" for n, v in funnel_stages)
+        + f". Bottleneck: {bottleneck}.")
+    funnel = {
+        **{n.lower(): v for n, v in funnel_stages},
+        "armed_overall": len(armed_theses),
+        "traded_overall": len(traded_theses) if traded_ok else None,
+        "traded_note": traded_note,
+        "bottleneck": bottleneck,
+        "line": funnel_line,
+    }
+    if traded_ok:
+        traded_tail = (f"{traded_note} overall ({_fmt_ids(traded_theses)}), "
+                       "of which the non-pipeline ones are "
+                       f"{_fmt_ids(traded_theses - grad_theses)} — so "
+                       f"the pipeline's own traded count is {len(traded_pipeline)}.")
+    else:
+        traded_tail = (f"{traded_note}, so the traded count is unknown "
+                       "(not a measurement) and the armed → "
+                       "traded conversion is skipped.")
+
     # --- JSON (gitignored, for the daily job) ---
     # No wall-clock timestamp: outputs are deterministic, so re-running
     # with unchanged inputs leaves the working tree clean.
@@ -410,6 +596,7 @@ def main():
         "families": families,
         "unclassified": unclassified,
         "graduations": grads,
+        "funnel": funnel,
     }, indent=1) + "\n")
 
     # --- Markdown (committed) ---
@@ -436,6 +623,22 @@ def main():
         "always current; if a note contradicts the table, the table wins "
         "and the note needs an update.",
         "",
+        "## Funnel",
+        "",
+        funnel_line,
+        "",
+        "Definitions, all from this same parse: TESTING = entries that "
+        "entered TESTING (closed + TESTING + BLOCKED); closed "
+        "= CONFIRMED + REJECTED + INCONCLUSIVE + STALE; theses = "
+        "distinct theses graduated on an explicit 'Tracking hypothesis' "
+        "/ 'Graduation package' line; armed = graduated theses that "
+        "reached LIVE-ARMED (a thesis with a live order row counts as "
+        "ever-armed even if its Status line no longer says so); traded "
+        "= graduated theses with live order rows in live_trades.jsonl "
+        f"({traded_pipeline_str}). {len(armed_theses)} "
+        "theses overall ever reached LIVE-ARMED (including pre-pipeline "
+        f"theses){armed_note}; {traded_tail}",
+        "",
         "| Rank | Family | n | Conf | Rej | Inc | Stale | Testing | Queued | Blocked | Theses | Confirm rate | Status |",
         "|-----:|--------|---:|-----:|----:|----:|------:|--------:|-------:|--------:|-------:|-------------:|--------|",
     ]
@@ -494,6 +697,7 @@ def main():
     total_grads = sum(len(v) for hid, v in grads.items()
                       if hid in classified_hids)
     print(f"parsed {len(entries)} hypotheses, {total_grads} graduations")
+    print(funnel_line)
     print(f"unclassified: {unclassified if unclassified else 'none'}")
     print("ranked families:")
     for rank, f in enumerate(families, 1):

```


## Review

### 1. BLOCKERs
None.

### 2. MINORs
- **`_ever_armed` false positives on paper/shadow `"ARMED"` and contractions, plus silent false negatives on formatting/phrasing** (`lines 255-259`, `292-295`):
  ```python
  return bool(re.search(
      r"(?:^|(?<!\bnot )(?<!\bnever )\b(?:was(?:\s+(?:briefly|once))?|previously|formerly)\s+)"
      r"(?:live-)?armed\b(?!\s+gate\b)", s))
  ```
  - Bare `"armed"` matches non-live statuses such as `"ARMED (paper)"`, `"ARMED-SHADOW"`, or `"was armed in demo"`, counting them as `LIVE-ARMED`.
  - Contractions like `"wasn't previously LIVE-ARMED"` bypass `(?<!\bnot )(?<!\bnever )`.
  - `_` and `~` markdown markers are not stripped (unlike `*` and `` ` ``); because `_` is a `\w` char, `_LIVE-ARMED_` fails both `^` and `\b`.
  - Plausible past-tense phrasings without `was`/`previously`/`formerly` (e.g. `"DISARMED (briefly LIVE-ARMED ...)"`, `"DISARMED (LIVE-ARMED 2026-03-10..12)"`, `"had been LIVE-ARMED"`) return `False`.
  - `sm = re.search(r"(?m)^[ \t]*-\s+\*\*Status:?\*\*:?...", body)` requires both a `-` bullet and `**` bold; `**Status:** LIVE-ARMED` or `- Status: LIVE-ARMED` (unlike `Tracking hypothesis` right below, which tolerates unbolded text) silently drops `armed` status without warning.
- **`CONFIRMED → theses` transition ratio mixes units and non-subset counts in `bottleneck`** (`lines 559-560`, `566-569`):
  `outcomes["CONFIRMED"]` counts hypotheses while `len(grad_theses)` counts distinct theses from *any* hypothesis (including `T-013` from `INCONCLUSIVE H-033`, plus possible 1-to-many / many-to-1 graduations). `r / l` is therefore not a subset conversion rate—it can exceed `1.0` and inflates the apparent `CONFIRMED → theses` conversion, potentially masking it as `bottleneck`.
- **`funnel["testing"]` collides semantically with per-family `"testing"` in JSON** (`lines 558`, `572`):
  `funnel["testing"]` is cumulative `closed + TESTING + BLOCKED` ("entered testing"), whereas per-family records lowercase `entry["outcome"]` so `"testing"` means *currently* `TESTING`. Rename to `"entered_testing"` unless locked by downstream consumers.
- **Silent tie-breaking in `bottleneck` and stdout encoding** (`lines 569`, `700`):
  `min(transitions, key=lambda x: x[0])[1]` silently reports only the earliest transition on ties (e.g. multiple `0.0` drops). Also `print(funnel_line)` writes `→` (`U+2192`), which raises `UnicodeEncodeError` if stdout is non-UTF-8 (cp1252/ASCII).

### 2b. PONYTAIL pass
- **~40 lines of prose-status NLP + trade-log backfill exist solely to avoid a 1-line metadata field** (`lines 242-259`, `284-295`, `550`, `553-555`):
  As `_ever_armed`'s own docstring notes, adding canonical `- **Ever armed:** yes` to the armed theses in `theses.md` (including `T-012`) deletes `_ever_armed`, the multi-line hard-wrapped bullet continuation regex, `armed_theses |= traded_theses`, and `armed_note`—collapsing ~40 lines into `re.search(r"(?mi)^[ \t]*-\s+\*\*Ever armed:?\*\*:?\s*yes\b", body)` and making `armed` independent of whether `live_trades.jsonl` is present. (If `theses.md` cannot be edited in this PR, a temporary `EVER_ARMED_OVERRIDES = {"T-012"}` alongside the existing `OVERRIDES` dict still deletes the trade-log backfill coupling.)
- **Overloaded `(set | None, int | str)` return and malformed-line taxonomy in `count_traded_theses` + `main()`** (`lines 329-379`, `521-549`):
  `count_traded_theses` returns `(None, reason_str)` on failure and `(set, skipped_int)` on success, forcing `main()` to reinterpret `traded_info` across branches and build two pluralized `"malformed line/lines"` messages (~50 lines total). `family_scoreboard.py` already fails loudly (`sys.exit`) on corrupt `hypotheses.md` / `OVERRIDES`; failing loudly on corrupt JSON rows in the live trade ledger (`live_trades.jsonl`) while returning `None` only when missing/empty collapses `skipped`, `valid_dicts`, `"no valid rows"`, and both pluralization blocks (~25 lines removed). If corrupt lines must be tolerated, pass `all_thesis_ids` into `count_traded_theses` so it always returns `(set | None, note_str)`.
- **Review-scar comment bloat** (`lines 284-291`, `361-362`, `368-370`, `533-534`, `541-544`):
  ~55 of the ~197 added lines are comments restating Python/regex mechanics (e.g. why `_`, `S`, `K` are `\w` chars for `\b`, or why `isinstance(row, dict)` rejects `123`). Delete comments that restate the code.

### 3. Cannot judge from the diff alone
- **`live_trades.jsonl` schema (`line 367`):** `row.get("kind") == "order" and row.get("env") == "prod"` counts every prod order row without checking status or dry-run flags. Need the order-logger code to verify that rejected/errored orders, canceled-unfilled orders, or `dry_run: true` rows are not logged with `kind="order", env="prod"` (which would inflate both `traded` and `armed`).
- **`grads` validation (`lines 408-500`, `520`):** `grad_theses` includes theses from all `grads.values()`, whereas `line 696` filters `if hid in classified_hids`. Need `lines 408-500` to verify whether unknown/retired `H-NNN` IDs in `grads.keys() - entries.keys()` are already rejected/warned on like `unknown_traded`.
- **Unseen lines (`lines 1-26`, `205-238`, `~593`, `~690`) and `theses.md` / `revamp §F`:**
  - Whether `from collections import Counter` is already imported in `lines 1-26`.
  - Whether `JSON_OUT.write_text(...)` and `MD_OUT.write_text(...)` pass `encoding="utf-8"` (this diff fixes `read_text(encoding="utf-8")` and adds `→` `U+2192` to `MD_OUT`, which will crash `write_text()` without `encoding="utf-8"` on cp1252/ASCII locales).
  - Whether `parse_hypotheses` can emit outcomes outside `{CONFIRMED, REJECTED, INCONCLUSIVE, STALE, TESTING, QUEUED, BLOCKED}`.
  - Whether `theses.md` puts any closed theses under `## Closed / dead` as `### T-NNN — ` (`parse_theses` only matches `## (T-\d{3,}) — ` and truncates at `\n## `, unlike `parse_hypotheses`'s `#{2,3}`).
  - Whether `revamp §F` locks the `funnel["testing"]` key name and raw stage-count `r / l` ratio across `CONFIRMED → theses`.

VERDICT: MINOR
