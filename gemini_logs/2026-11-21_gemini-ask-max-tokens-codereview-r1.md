# Code review — gemini-ask-max-tokens (2026-11-21)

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
--- a/gemini_ask.py
+++ b/gemini_ask.py
@@ -11,6 +11,7 @@
 import argparse
 import json
 import sys
+import time
 import urllib.request
 
 sys.path.insert(0, "/opt/hatch/skills/skill-creator/bin")
@@ -23,25 +24,36 @@
 CREDENTIAL = "custom.gemini"
 
 
-def ask_stream(prompt, model, thinking_level=None, timeout=600):
+def ask_stream(prompt, model, thinking_level=None, timeout=600,
+               max_output_tokens=None):
     """Streaming generateContent (SSE). Returns (text, raw_chunks).
 
     Uses streamGenerateContent so long generations keep the connection
     alive — the non-streaming endpoint gets its connection cut around
     ~4.5 min on high-thinking requests.
+
+    max_output_tokens: explicit generationConfig cap. Needed because
+    thinking tokens share the output budget with the answer: at high
+    thinking, Carbon burns ~10k thinking tokens even on a trivial
+    prompt, and on long prompts the thinking phase can exhaust the
+    model's default cap before any answer text is emitted (empty
+    response, exit 0 — seen Nov 19/21; truncated mid-sentence Nov 20).
     """
     url = f"https://{HOST}/v1beta/models/{model}:streamGenerateContent?alt=sse"
     body = {"contents": [{"parts": [{"text": prompt}]}]}
+    gen_config = {}
     if thinking_level:
-        body["generationConfig"] = {
-            "thinkingConfig": {
-                "thinkingLevel": thinking_level.upper(),
-                # Stream thinking tokens too: keeps data flowing during long
-                # thinking phases so idle-connection killers (~4.5 min) don't
-                # drop the request.
-                "includeThoughts": True,
-            }
+        gen_config["thinkingConfig"] = {
+            "thinkingLevel": thinking_level.upper(),
+            # Stream thinking tokens too: keeps data flowing during long
+            # thinking phases so idle-connection killers (~4.5 min) don't
+            # drop the request.
+            "includeThoughts": True,
         }
+    if max_output_tokens:
+        gen_config["maxOutputTokens"] = max_output_tokens
+    if gen_config:
+        body["generationConfig"] = gen_config
     body = json.dumps(body).encode()
     req = urllib.request.Request(
         url, data=body,
@@ -90,6 +102,14 @@
     ap.add_argument("--raw", action="store_true", help="print full JSON response")
     ap.add_argument("--timeout", type=int, default=600,
                     help="request timeout in seconds (default 600)")
+    ap.add_argument("--max-output-tokens", type=int, default=None,
+                    help="explicit generationConfig output-token cap; "
+                    "thinking tokens share this budget with the answer, "
+                    "so high-thinking calls on long prompts need it raised "
+                    "(32768 for the role-swap proposer)")
+    ap.add_argument("--retries", type=int, default=0,
+                    help="retries on empty response or request failure "
+                    "(max 1 in lab use), 60s backoff between attempts")
     a = ap.parse_args()
 
     prompt = a.prompt
@@ -99,16 +119,40 @@
     if not prompt:
         raise SystemExit("no prompt given")
 
-    try:
-        text, raw_chunks = ask_stream(prompt, a.model, a.thinking_level,
-                                      a.timeout)
-    except Exception as e:
-        print(f"request failed: {e}", file=sys.stderr)
-        raise SystemExit(1)
+    text, raw_chunks = "", []
+    for attempt in range(1 + max(0, a.retries)):
+        try:
+            text, raw_chunks = ask_stream(
+                prompt, a.model, a.thinking_level, a.timeout,
+                a.max_output_tokens)
+        except Exception as e:
+            print(f"request failed: {e}", file=sys.stderr)
+            if attempt < a.retries:
+                time.sleep(60)
+                continue
+            raise SystemExit(1)
+        if text.strip():
+            break
+        if attempt < a.retries:
+            print("empty response; retrying once after 60s backoff",
+                  file=sys.stderr)
+            time.sleep(60)
 
     if a.raw:
         print(json.dumps(raw_chunks, indent=2))
         return
+    if not text.strip():
+        # Silent empty output used to exit 0 with no clue; print what the
+        # API actually reported so the failure is diagnosable.
+        reasons, usage = [], None
+        for c in raw_chunks:
+            for cand in c.get("candidates", []):
+                if cand.get("finishReason"):
+                    reasons.append(cand["finishReason"])
+            if c.get("usageMetadata"):
+                usage = c["usageMetadata"]
+        print(f"empty response: finishReasons={reasons} usage={usage}",
+              file=sys.stderr)
     print(text.strip())
 
 

```


## Review

### 1. BLOCKERs

* **Empty response after retries still exits `0` and prints a blank line to stdout.**
  ```python
      if not text.strip():
          # Silent empty output used to exit 0 with no clue; print what the
          # API actually reported so the failure is diagnosable.
          ...
          print(f"empty response: finishReasons={reasons} usage={usage}",
                file=sys.stderr)
      print(text.strip())
  ```
  `--retries` treats an empty response as a failure alongside `except Exception:`, and both the docstring (`empty response, exit 0 — seen Nov 19/21`) and comment call out `exit 0` as the failure mode, yet when all attempts return empty text the script still prints `""` to stdout and exits `0` instead of `raise SystemExit(1)`. Any caller checking exit status (`subprocess.run(..., check=True)`, `set -e`, `$?`) will silently ingest empty output as a successful response. Add `raise SystemExit(1)` at the end of the `if not text.strip():` block.

---

### 2. MINORs

* **Mid-response truncation (`finishReason == "MAX_TOKENS"` with non-empty text) is still completely silent.**
  The docstring cites `truncated mid-sentence Nov 20`. If `max_output_tokens` is exhausted *after* partial answer text has been emitted, `text.strip()` is non-empty, so `if text.strip(): break` exits immediately, skips the `finishReason` check, prints half a sentence to stdout, emits nothing on stderr, and exits `0`. Check whether the final `finishReason` is `"STOP"` even when `text.strip()` is non-empty (at minimum log non-`"STOP"` finish reasons to `sys.stderr`).
* **Empty-response diagnostic drops `promptFeedback` and mid-stream SSE errors.**
  If Gemini blocks the prompt (`{"promptFeedback": {"blockReason": ...}}`, no `candidates` key) or emits a mid-SSE error chunk after HTTP 200 headers were sent (`{"error": {"code": ..., "message": ...}}`), `reasons` is `[]` and `usage` is often `None`, printing `empty response: finishReasons=[] usage=None` while discarding the actual failure reason in `raw_chunks`. Also use `c.get("candidates") or []` in case `"candidates": null` appears.
* **60s retry sleep runs on deterministic HTTP 4xx errors.**
  `except Exception as e:` catches `urllib.error.HTTPError` for `400`/`401`/`403`/`404` (bad model name, invalid `maxOutputTokens`, auth failure) and sleeps 60s before failing again. Only retry transient errors (`408`/`429`/`5xx`, `URLError`, `TimeoutError`).
* **Hardcoded log text mismatches `--retries`.**
  `print("empty response; retrying once after 60s backoff", ...)` prints `"retrying once"` on every attempt when `--retries > 1`.
* **Falsy check on `max_output_tokens`.**
  `if max_output_tokens:` silently ignores `0` while sending negative integers to the API. Use `if max_output_tokens is not None:` (or validate `> 0`).
* **`--raw` with `--retries > 0` overwrites thought-only / blocked responses.**
  Inspecting a blocked or thought-only response with `--raw --retries 1` sleeps 60s and discards the first attempt's `raw_chunks`.

---

### 2b. PONYTAIL pass

* **Duplicate backoff paths and dummy initialization (`lines 122–140`).**
  `text, raw_chunks = "", []` and the two separate `if attempt < a.retries: time.sleep(60)` branches collapse into one top-of-retry backoff (`text, raw_chunks` is guaranteed bound on normal loop exit):
  ```python
  for attempt in range(1 + max(0, a.retries)):
      if attempt:
          print(f"retrying ({attempt}/{a.retries}) after 60s backoff",
                file=sys.stderr)
          time.sleep(60)
      try:
          text, raw_chunks = ask_stream(
              prompt, a.model, a.thinking_level, a.timeout,
              a.max_output_tokens)
          if text.strip():
              break
      except Exception as e:
          print(f"request failed: {e}", file=sys.stderr)
          if attempt >= a.retries:
              raise SystemExit(1)
  ```
* **Speculative `--retries N` int flag (`lines 110–112`).**
  The help string says `(max 1 in lab use)` and the log hardcoded `"retrying once"`. Unless multiple retries are actually needed today, a boolean `--retry` (`action="store_true"`) removes `max(0, a.retries)` and the count mismatch.
* **Nested loop for diagnostic extraction (`lines 147–155`).**
  9 lines of manual nested loops extract only `finishReason` and `usageMetadata` (dropping `promptFeedback`/`error`). Printing `{k: v for k, v in raw_chunks[-1].items() if k != "candidates"}` alongside `[cand.get("finishReason") for c in raw_chunks for cand in (c.get("candidates") or []) if cand.get("finishReason")]` is 3 lines and preserves top-level error/block fields.

---

### 3. Cannot judge from the diff alone

* **SSE parsing in `ask_stream` (lines 55–95 omitted):** Cannot verify whether `ask_stream` filters `"thought": True` parts out of `text`, checks mid-stream SSE chunks for `"error"` payloads, or detects truncated TCP streams that close without a `finishReason` chunk (HTTP 200 is already committed before SSE streaming finishes).
* **Timeout semantics & caller timeouts:** If `timeout=600` is passed to `urlopen(..., timeout=timeout)`, it is a per-socket-read timeout (reset by every streamed thought token), not a wall-clock cap. With `--retries 1` + 60s sleep, wall time can exceed 20+ minutes — cannot see whether callers (e.g., the role-swap proposer) impose a shorter outer `subprocess` timeout that would kill the retry mid-flight.

VERDICT: BLOCKER
