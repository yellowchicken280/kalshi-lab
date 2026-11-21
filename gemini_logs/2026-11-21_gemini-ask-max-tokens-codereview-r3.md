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
@@ -9,8 +9,12 @@
   echo "prompt" | gemini_ask.py [--model ...]
 """
 import argparse
+import http.client
 import json
+import ssl
 import sys
+import time
+import urllib.error
 import urllib.request
 
 sys.path.insert(0, "/opt/hatch/skills/skill-creator/bin")
@@ -23,25 +27,38 @@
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
+    if max_output_tokens is not None and max_output_tokens <= 0:
+        raise ValueError("max_output_tokens must be > 0")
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
@@ -70,9 +87,11 @@
                     d = json.loads(payload)
                 except Exception:
                     continue
+                if not isinstance(d, dict):
+                    continue
                 raw_chunks.append(d)
-                for cand in d.get("candidates", []):
-                    for part in cand.get("content", {}).get("parts", []):
+                for cand in (d.get("candidates") or []):
+                    for part in (cand.get("content") or {}).get("parts", []):
                         # Thought parts keep the stream alive during thinking;
                         # only real answer text goes to the output.
                         if "text" in part and not part.get("thought"):
@@ -80,6 +99,14 @@
     return "".join(texts), raw_chunks
 
 
+# Retryable exception types for mid-stream drops (urlopen only wraps
+# connect/send errors in URLError; body reads raise these directly).
+_TRANSIENT_EXC = (urllib.error.URLError, TimeoutError, ConnectionError,
+                  ssl.SSLError, http.client.HTTPException)
+# Deterministic blocks: resending the same prompt cannot help.
+_BLOCKED_REASONS = {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "RECITATION"}
+
+
 def main():
     ap = argparse.ArgumentParser()
     ap.add_argument("prompt", nargs="?", help="prompt text (or stdin)")
@@ -90,7 +117,17 @@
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
@@ -99,16 +136,61 @@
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
+            transient = ((e.code in (408, 429) or e.code >= 500)
+                         if isinstance(e, urllib.error.HTTPError)
+                         else isinstance(e, _TRANSIENT_EXC))
+            if attempt < retries and transient:
+                continue
+            raise SystemExit(1)
+        reasons = [cand.get("finishReason")
+                   for c in raw_chunks
+                   for cand in (c.get("candidates") or [])
+                   if cand.get("finishReason")]
+        usage = next((c["usageMetadata"] for c in reversed(raw_chunks)
+                      if c.get("usageMetadata")), None)
+        extras = {k: v for c in raw_chunks for k, v in c.items()
+                  if k in ("promptFeedback", "error")}
+        diag = f"finishReasons={reasons} usage={usage} extras={extras}"
+        clean = (bool(text.strip()) and bool(reasons)
+                 and reasons[-1] == "STOP" and "error" not in extras)
+        if clean:
+            break
+        blocked = (bool(set(reasons) & _BLOCKED_REASONS)
+                   or (isinstance(extras.get("promptFeedback"), dict)
+                       and extras["promptFeedback"].get("blockReason")))
+        # Retry only an EMPTY response (a truncated one is partial data:
+        # red-team what arrived, never re-run it as if it were empty),
+        # and never retry a deterministic block.
+        if not text.strip() and not blocked and attempt < retries:
+            print(f"empty response, retrying: {diag}", file=sys.stderr)
+            continue
+        break
 
     if a.raw:
         print(json.dumps(raw_chunks, indent=2))
         return
+    if not text.strip():
+        raise SystemExit(f"empty response: {diag}")
+    if "error" in extras or not reasons:
+        # Partial text with no finishReason (premature EOF) or an in-band
+        # stream error is a failed call, not usable output.
+        raise SystemExit(f"incomplete stream: {diag}")
+    if reasons[-1] != "STOP":
+        # Partial answer (e.g. MAX_TOKENS mid-sentence, Nov 20): the text
+        # is usable, but the truncation must not be silent.
+        print(f"truncated response: {diag}", file=sys.stderr)
     print(text.strip())
 
 

```


## Review

### 1. BLOCKERs

1. **Mid-stream premature EOF or in-band SSE error after partial text skips `--retry` and immediately fails (`main`, lines 173–189)**:
   ```python
        # Retry only an EMPTY response (a truncated one is partial data:
        # red-team what arrived, never re-run it as if it were empty),
        # and never retry a deterministic block.
        if not text.strip() and not blocked and attempt < retries:
            print(f"empty response, retrying: {diag}", file=sys.stderr)
            continue
        break
   ...
    if "error" in extras or not reasons:
        # Partial text with no finishReason (premature EOF) or an in-band
        # stream error is a failed call, not usable output.
        raise SystemExit(f"incomplete stream: {diag}")
   ```
   If an HTTP-200 SSE stream emits any answer text and then drops cleanly without a `finishReason` (`not reasons`, e.g., proxy/idle-killer cutoff) or emits an in-band SSE error event (`"error" in extras`, e.g., mid-stream 503 `UNAVAILABLE`), `not text.strip()` is `False`. The retry loop breaks on the assumption that non-empty output will be kept as partial data, and line 186 then contradicts that assumption by discarding `text` and exiting `1` without retrying—even when `--retry` was passed (whereas an equivalent mid-stream `IncompleteRead`/`ConnectionError` at lines 149–155 *does* retry).

---

### 2. MINORs

1. **Incomplete `null`-field guards in SSE chunk parsing (`ask_stream`, lines 93–99)**:
   `d.get("candidates")` and `cand.get("content")` were hardened with `or []` / `or {}` for explicit JSON `null`s, but `.get("parts", [])` on the same line still returns `None` if `"parts": null` (raising `TypeError: 'NoneType' object is not iterable`), and `"text": null` passes `"text" in part` and crashes `"".join(texts)` with `TypeError` (bypassing both `--retry` and `--raw`). Use `for part in ((cand.get("content") or {}).get("parts") or []):` and `if part.get("text") and not part.get("thought"):` (skipping `""` is a no-op in `"".join`).
2. **Non-`STOP` finish reasons other than `MAX_TOKENS` exit `0` on partial text (`main`, lines 190–194)**:
   If Gemini aborts mid-stream with `finishReason` in `{"SAFETY", "PROHIBITED_CONTENT", "RECITATION", "SPII", "OTHER", "MALFORMED_FUNCTION_CALL"}` after emitting some text, `reasons[-1] != "STOP"` logs `"truncated response"` to stderr, prints the aborted fragment to stdout, and exits `0`. Only `MAX_TOKENS` matches the comment's "truncated usable answer" case; backend/safety aborts (`OTHER`, `_BLOCKED_REASONS`) should exit non-zero.
3. **In-band error / premature EOF with empty text is mislabeled and retries deterministic 4xx errors (`main`, lines 176–189)**:
   - When `"error" in extras` or `not reasons` occurs before any answer text arrives (`text == ""`), `if not text.strip():` (line 184) fires before `if "error" in extras or not reasons:` (line 186), reporting `empty response` instead of `incomplete stream`.
   - If `extras.get("error")` carries a deterministic 4xx code (e.g., `400`/`403`), line 176 still sleeps 60s and retries because `blocked` only checks `_BLOCKED_REASONS` and `promptFeedback.blockReason`.
4. **Incomplete `_BLOCKED_REASONS` (`line 107`)**:
   Gemini `v1beta` also uses `SPII` (and `IMAGE_SAFETY` / `IMAGE_PROHIBITED_CONTENT` / `IMAGE_RECITATION`) for deterministic blocks.

---

### 2b. PONYTAIL pass

1. **Duplicated outcome classification inside vs. after the retry loop (`main`, lines 139–194) — BLOCKER-class (hides BLOCKER #1)**:
   `main()` classifies the response twice: inside the loop (`clean`, `blocked`, `if not text.strip() ...`) and again post-loop (`if not text.strip():`, `if "error" in extras or not reasons:`, `if reasons[-1] != "STOP":`), and computes `reasons`/`usage`/`extras`/`clean`/`blocked` even on `--raw` calls before returning at line 181.
   *Simpler alternative (~12 fewer lines, fixes BLOCKER #1 and MINOR #3):* handle `if a.raw:` immediately after `ask_stream(...)`; compute `incomplete = "error" in extras or not reasons` once inside the loop; `break` when `text.strip() and not incomplete`; otherwise retry if `attempt < retries` and retryable, else `raise SystemExit(f"{'incomplete stream' if incomplete else 'empty response'}: {diag}")` inside the loop—deleting `clean` and lines 184–189 altogether.
2. **Duplicate `max_output_tokens <= 0` check (`ask_stream` lines 45–46 and `main` lines 129–130)**:
   Checked twice for a single flag (while `--timeout` has neither). If `gemini_ask.py` is CLI-only, delete lines 45–46; if `ask_stream` is imported elsewhere, keep only `ask_stream`'s `ValueError` (or validate once via an `argparse` `type=` helper).

---

### 3. Cannot judge from the diff alone

1. **Call sites of `gemini_ask.py` across the repo**:
   Exiting `0` with partial stdout on `MAX_TOKENS` (lines 190–194) is acceptable for interactive/red-team prose workflows (`role-swap proposer`), **but would be a BLOCKER** if any automated trading, market-resolution, or probability-parsing script runs `gemini_ask.py` checking only exit code `0` (e.g., parsing truncated JSON or a probability cut off mid-number like `"0.7"` from `"0.75"`).
2. **Omitted lines 18–26 and 63–86 (`HOST`/`CREDENTIAL` plumbing and SSE read loop)**:
   - Cannot verify whether exceptions raised during auth/request setup could leak secret material via `print(f"request failed: {e}", file=sys.stderr)` (line 150).
   - Cannot see how SSE lines are decoded in `ask_stream` (e.g., whether a mid-stream cut inside a multi-byte UTF-8 sequence can raise `UnicodeDecodeError`, which is absent from `_TRANSIENT_EXC`).
3. **Whether Python callers import `ask_stream` directly**:
   All `finishReason` / in-band `error` / empty-response checks were added in `main()`, so any Python caller importing `ask_stream()` directly still silently receives partial/empty text on incomplete streams.

VERDICT: BLOCKER
