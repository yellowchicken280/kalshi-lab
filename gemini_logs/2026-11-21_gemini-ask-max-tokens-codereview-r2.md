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
@@ -11,6 +11,8 @@
 import argparse
 import json
 import sys
+import time
+import urllib.error
 import urllib.request
 
 sys.path.insert(0, "/opt/hatch/skills/skill-creator/bin")
@@ -23,25 +25,36 @@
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
+    response — seen Nov 19/21; truncated mid-sentence Nov 20).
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
+    if max_output_tokens is not None:
+        gen_config["maxOutputTokens"] = max_output_tokens
+    if gen_config:
+        body["generationConfig"] = gen_config
     body = json.dumps(body).encode()
     req = urllib.request.Request(
         url, data=body,
@@ -80,6 +93,29 @@
     return "".join(texts), raw_chunks
 
 
+def _diagnostic(raw_chunks):
+    """One-line summary of what the API reported: finish reasons, usage,
+    and any block/error payloads. Printed to stderr when a response is
+    empty or truncated, so a silent failure stays diagnosable."""
+    reasons = [cand.get("finishReason")
+               for c in raw_chunks
+               for cand in (c.get("candidates") or [])
+               if cand.get("finishReason")]
+    usage = next((c["usageMetadata"] for c in reversed(raw_chunks)
+                  if c.get("usageMetadata")), None)
+    extras = {k: v for c in raw_chunks for k, v in c.items()
+              if k in ("promptFeedback", "error")}
+    return f"finishReasons={reasons} usage={usage} extras={extras}"
+
+
+def _transient(exc):
+    """Retry only transient failures. Deterministic 4xx (bad model name,
+    invalid maxOutputTokens, auth) fails immediately — no 60s stall."""
+    if isinstance(exc, urllib.error.HTTPError):
+        return exc.code in (408, 429) or exc.code >= 500
+    return isinstance(exc, (urllib.error.URLError, TimeoutError))
+
+
 def main():
     ap = argparse.ArgumentParser()
     ap.add_argument("prompt", nargs="?", help="prompt text (or stdin)")
@@ -90,7 +126,17 @@
     ap.add_argument("--raw", action="store_true", help="print full JSON response")
     ap.add_argument("--timeout", type=int, default=600,
                     help="request timeout in seconds (default 600)")
+    ap.add_argument("--max-output-tokens", type=int, default=None,
+                    help="explicit generationConfig output-token cap; "
+                    "thinking tokens share this budget with the answer, "
+                    "so high-thinking calls on long prompts need it raised "
+                    "(32768 for the role-swap proposer)")
+    ap.add_argument("--retry", action="store_true",
+                    help="retry ONCE on empty response or transient "
+                    "request failure, 60s backoff")
     a = ap.parse_args()
+    if a.max_output_tokens is not None and a.max_output_tokens <= 0:
+        ap.error("--max-output-tokens must be > 0")
 
     prompt = a.prompt
     if prompt is None:
@@ -99,16 +145,41 @@
     if not prompt:
         raise SystemExit("no prompt given")
 
-    try:
-        text, raw_chunks = ask_stream(prompt, a.model, a.thinking_level,
-                                      a.timeout)
-    except Exception as e:
-        print(f"request failed: {e}", file=sys.stderr)
-        raise SystemExit(1)
+    # --raw inspects the first response; retrying would discard its chunks.
+    retries = 1 if (a.retry and not a.raw) else 0
+    for attempt in range(1 + retries):
+        if attempt:
+            print("retrying after 60s backoff", file=sys.stderr)
+            time.sleep(60)
+        try:
+            text, raw_chunks = ask_stream(
+                prompt, a.model, a.thinking_level, a.timeout,
+                a.max_output_tokens)
+        except Exception as e:
+            print(f"request failed: {e}", file=sys.stderr)
+            if attempt < retries and _transient(e):
+                continue
+            raise SystemExit(1)
+        if text.strip():
+            break
 
     if a.raw:
         print(json.dumps(raw_chunks, indent=2))
         return
+    if not text.strip():
+        # Empty is a failure, not a result: exit 1 so no caller can
+        # silently ingest a blank response as success.
+        print(f"empty response: {_diagnostic(raw_chunks)}", file=sys.stderr)
+        raise SystemExit(1)
+    reasons = [cand.get("finishReason")
+               for c in raw_chunks
+               for cand in (c.get("candidates") or [])
+               if cand.get("finishReason")]
+    if reasons and reasons[-1] != "STOP":
+        # Partial answer (e.g. MAX_TOKENS mid-sentence, Nov 20): the text
+        # is usable, but the truncation must not be silent.
+        print(f"truncated response: {_diagnostic(raw_chunks)}",
+              file=sys.stderr)
     print(text.strip())
 
 

```


## Review

### 1. BLOCKERs

1. **Mid-stream SSE error or premature stream EOF after partial text silently exits `0` (no retry, no warning).**
   Offending lines:
   ```python
           if text.strip():
               break
   ```
   and:
   ```python
       reasons = [cand.get("finishReason")
                  for c in raw_chunks
                  for cand in (c.get("candidates") or [])
                  if cand.get("finishReason")]
       if reasons and reasons[-1] != "STOP":
           # Partial answer (e.g. MAX_TOKENS mid-sentence, Nov 20): the text
           # is usable, but the truncation must not be silent.
           print(f"truncated response: {_diagnostic(raw_chunks)}",
                 file=sys.stderr)
       print(text.strip())
   ```
   In Gemini `streamGenerateContent?alt=sse`, `finishReason` only appears on the final candidate chunk; intermediate text chunks omit it. Once HTTP 200 headers are flushed at stream start, backend failures (500/503/504/429) arrive as in-band SSE `{"error": ...}` chunks (which `_diagnostic` explicitly anticipates) or premature stream end with `reasons == []`. If *any* non-whitespace answer token streamed before the error/EOF:
   - `if text.strip(): break` treats attempt 0 as a success and skips `--retry`.
   - `reasons` is `[]`, so `if reasons and reasons[-1] != "STOP":` evaluates to `False`.
   - `_diagnostic` is never called, `stderr` is silent, and truncated text is printed to `stdout` with exit code `0`.

   Check `has_error = any("error" in c for c in raw_chunks)` and require `reasons and reasons[-1] == "STOP" and not has_error` for a clean completion; retry transient mid-stream errors instead of breaking on `text.strip()`, and treat `not reasons` / `has_error` as failure (`SystemExit(1)`), not silent usable output.

2. **`_transient(exc)` misses mid-stream disconnect exceptions raised after `urlopen()` returns.**
   Offending lines:
   ```python
   def _transient(exc):
       """Retry only transient failures. Deterministic 4xx (bad model name,
       invalid maxOutputTokens, auth) fails immediately — no 60s stall."""
       if isinstance(exc, urllib.error.HTTPError):
           return exc.code in (408, 429) or exc.code >= 500
       return isinstance(exc, (urllib.error.URLError, TimeoutError))
   ```
   `urllib.request.urlopen` only wraps `OSError` in `URLError` during `h.request()` (connect/send). During `h.getresponse()` and throughout SSE body reads (`http.client.HTTPResponse` over multi-minute high-thinking streams — the ~4.5 min connection-cut mode cited in `ask_stream`), dropped streams raise `ConnectionError` (`ConnectionResetError`, `http.client.RemoteDisconnected`), `ssl.SSLError` (`SSLEOFError`), or `http.client.HTTPException` (`IncompleteRead`, `BadStatusLine`). None of these inherit from `URLError` or `TimeoutError`, so `_transient(exc)` returns `False` and `--retry` fails immediately on mid-stream drops. Add `(ConnectionError, ssl.SSLError, http.client.HTTPException)`.

---

### 2. MINORs

- **Attempt 0 empty-response diagnostics are lost on `--retry`, and deterministic blocks stall 60s.** When attempt 0 returns `text == ""`, `raw_chunks` is silently overwritten after the 60s sleep without printing `_diagnostic(raw_chunks)` to `stderr` (unlike `except Exception`, which logs `request failed: {e}` before retrying). Also, if `raw_chunks` shows a deterministic block (`promptFeedback.blockReason` or `finishReason` in `{"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "RECITATION"}`), `--retry` still sleeps 60s and resends the same prompt.
- **Validation is only on CLI `argparse`, not `ask_stream`.** Direct Python callers passing `max_output_tokens=0` (or negative) bypass `a.max_output_tokens <= 0` and waste an API call.

---

### 2b. PONYTAIL pass

- **PONYTAIL (MINOR): Duplicated `reasons` comprehension, single-use `_diagnostic()`, and manual `print(..., stderr)` + `SystemExit(1)`.**
  - `_diagnostic` (lines 96–108) and `main()` (lines 174–177) duplicate the exact same 4-line `reasons` list comprehension, and `_diagnostic` has no callers outside `main()`.
  - Stdlib `SystemExit("msg")` already writes `"msg"` to `stderr` and exits `1` (already used on line 146: `raise SystemExit("no prompt given")`), making `print(..., file=sys.stderr); raise SystemExit(1)` redundant.
  - **Simpler alternative:** Delete `_diagnostic` (lines 96–108) and collapse lines 169–182 into ~12 lines in `main()` by computing `reasons`, `usage`, `extras`, and `diag` once after `if a.raw:` (which also puts `reasons` and `extras` directly in scope to fix BLOCKER 1):
    ```python
    reasons = [cand.get("finishReason") for c in raw_chunks
               for cand in (c.get("candidates") or []) if cand.get("finishReason")]
    usage = next((c["usageMetadata"] for c in reversed(raw_chunks)
                  if c.get("usageMetadata")), None)
    extras = {k: v for c in raw_chunks for k, v in c.items()
              if k in ("promptFeedback", "error")}
    diag = f"finishReasons={reasons} usage={usage} extras={extras}"
    if not text.strip():
        raise SystemExit(f"empty response: {diag}")
    if "error" in extras or not reasons:
        raise SystemExit(f"incomplete stream: {diag}")
    if reasons[-1] != "STOP":
        print(f"truncated response: {diag}", file=sys.stderr)
    ```
- **PONYTAIL (MINOR): Single-use `_transient()` function (lines 111–117).**
  - Only called at line 160. Unless unit tests import `_transient` directly, replace with a module-level `_TRANSIENT = (urllib.error.URLError, TimeoutError, ConnectionError, ssl.SSLError, http.client.HTTPException)` tuple and inline `(e.code in (408, 429) or e.code >= 500) if isinstance(e, urllib.error.HTTPError) else isinstance(e, _TRANSIENT)` at line 160.

---

### 3. Cannot judge from the diff alone

- **Lines 55–93 of `ask_stream` (SSE parsing and auth):**
  - Whether SSE chunk parsing can raise `json.JSONDecodeError` on a mid-line TCP cut, whether every item appended to `raw_chunks` is guaranteed to be a `dict` (assumed by `c.get(...)` / `c.items()`), and whether thought parts (`includeThoughts: True`) are strictly excluded from `texts`.
  - What exceptions credential resolution (`CREDENTIAL = "custom.gemini"`, `/opt/hatch/skills/skill-creator/bin`) raises on auth/config errors.
- **Downstream callers of `gemini_ask.py`:**
  - Whether any automated caller (e.g., `role-swap proposer` or anything feeding order sizing/execution) treats exit code `0` as a complete response without inspecting `stderr`. If any non-human caller parses `stdout` on exit `0`, printing `MAX_TOKENS`-truncated output and exiting `0` (lines 177–183) risks feeding half-written numbers or proposals downstream.

VERDICT: BLOCKER
