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
@@ -23,25 +27,36 @@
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
@@ -70,16 +85,29 @@
                     d = json.loads(payload)
                 except Exception:
                     continue
+                if not isinstance(d, dict):
+                    continue
                 raw_chunks.append(d)
-                for cand in d.get("candidates", []):
-                    for part in cand.get("content", {}).get("parts", []):
+                for cand in (d.get("candidates") or []):
+                    for part in ((cand.get("content") or {}).get("parts")
+                                 or []):
                         # Thought parts keep the stream alive during thinking;
                         # only real answer text goes to the output.
-                        if "text" in part and not part.get("thought"):
+                        if part.get("text") and not part.get("thought"):
                             texts.append(part["text"])
     return "".join(texts), raw_chunks
 
 
+# Retryable exception types for mid-stream drops (urlopen only wraps
+# connect/send errors in URLError; body reads raise these directly).
+_TRANSIENT_EXC = (urllib.error.URLError, TimeoutError, ConnectionError,
+                  ssl.SSLError, http.client.HTTPException)
+# Deterministic blocks: resending the same prompt cannot help.
+_BLOCKED_REASONS = {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "RECITATION",
+                    "SPII", "IMAGE_SAFETY", "IMAGE_PROHIBITED_CONTENT",
+                    "IMAGE_RECITATION"}
+
+
 def main():
     ap = argparse.ArgumentParser()
     ap.add_argument("prompt", nargs="?", help="prompt text (or stdin)")
@@ -90,7 +118,17 @@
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
@@ -99,17 +137,71 @@
     if not prompt:
         raise SystemExit("no prompt given")
 
-    try:
-        text, raw_chunks = ask_stream(prompt, a.model, a.thinking_level,
-                                      a.timeout)
-    except Exception as e:
-        print(f"request failed: {e}", file=sys.stderr)
-        raise SystemExit(1)
-
-    if a.raw:
-        print(json.dumps(raw_chunks, indent=2))
-        return
-    print(text.strip())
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
+        if a.raw:
+            print(json.dumps(raw_chunks, indent=2))
+            return
+        reasons = [cand.get("finishReason")
+                   for c in raw_chunks
+                   for cand in (c.get("candidates") or [])
+                   if cand.get("finishReason")]
+        usage = next((c["usageMetadata"] for c in reversed(raw_chunks)
+                      if c.get("usageMetadata")), None)
+        extras = {k: v for c in raw_chunks for k, v in c.items()
+                  if k in ("promptFeedback", "error")}
+        diag = f"finishReasons={reasons} usage={usage} extras={extras}"
+        # Incomplete = in-band stream error, or no finishReason at all
+        # (premature EOF). A MAX_TOKENS finish is a usable partial answer,
+        # not an incomplete stream.
+        incomplete = "error" in extras or not reasons
+        if text.strip() and not incomplete:
+            break
+        err = extras.get("error")
+        err_code = err.get("code") if isinstance(err, dict) else None
+        blocked = (bool(set(reasons) & _BLOCKED_REASONS)
+                   or (isinstance(extras.get("promptFeedback"), dict)
+                       and extras["promptFeedback"].get("blockReason"))
+                   or (isinstance(err_code, int)
+                       and 400 <= err_code < 500))
+        # Retry an empty or incomplete response once (a truncated one is
+        # partial data: red-team what arrived, never re-run it as if it
+        # were empty), and never retry a deterministic block.
+        if attempt < retries and not blocked:
+            kind = "incomplete stream" if incomplete else "empty response"
+            print(f"{kind}, retrying: {diag}", file=sys.stderr)
+            continue
+        raise SystemExit(
+            f"{'incomplete stream' if incomplete else 'empty response'}: "
+            f"{diag}")
+
+    # Reaching here means text is non-empty with a finishReason.
+    if reasons[-1] == "STOP":
+        print(text.strip())
+    elif reasons[-1] == "MAX_TOKENS":
+        # Partial answer (e.g. MAX_TOKENS mid-sentence, Nov 20): the text
+        # is usable, but the truncation must not be silent.
+        print(f"truncated response: {diag}", file=sys.stderr)
+        print(text.strip())
+    else:
+        # Safety/other abort after partial text: not usable output.
+        raise SystemExit(f"aborted response: {diag}")
 
 
 if __name__ == "__main__":

```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

- **`--retry` is bypassed when a stream aborts after partial text with a non-blocked `finishReason` (e.g., `"OTHER"`, `"FINISH_REASON_UNSPECIFIED"`):**
  ```python
          incomplete = "error" in extras or not reasons
          if text.strip() and not incomplete:
              break
  ...
      else:
          # Safety/other abort after partial text: not usable output.
          raise SystemExit(f"aborted response: {diag}")
  ```
  `_BLOCKED_REASONS` excludes transient server-side aborts like `"OTHER"` so they can be retried, and line 204 rejects any finish reason other than `"STOP"` / `"MAX_TOKENS"` as unusable. However, if any answer token arrived before `"OTHER"`, line 174 `break`s out of the retry loop on attempt 0 and immediately dies at line 204 without retrying.

- **In-band `408` / `429` stream errors are marked `blocked = True`, contradicting HTTP error retry logic:**
  ```python
              transient = ((e.code in (408, 429) or e.code >= 500)
                           if isinstance(e, urllib.error.HTTPError)
                           else isinstance(e, _TRANSIENT_EXC))
  ...
                     or (isinstance(err_code, int)
                         and 400 <= err_code < 500))
  ```
  Line 152 treats HTTP `408` (timeout) and `429` (rate limit / quota) as retryable, while line 182 treats all `400 <= err_code < 500` in-band SSE error payloads (`extras["error"]["code"]`) as deterministic blocks (`and err_code not in (408, 429)` is missing).

- **Prompt-level blocks (`promptFeedback.blockReason`) are misreported as `"incomplete stream"`:**
  ```python
          incomplete = "error" in extras or not reasons
  ...
          raise SystemExit(
              f"{'incomplete stream' if incomplete else 'empty response'}: "
              f"{diag}")
  ```
  When Gemini blocks a prompt via `promptFeedback.blockReason`, it returns no `candidates`, so `reasons` is `[]` and `incomplete` is `True`. Retry is skipped, but stderr reports `"incomplete stream: ..."` rather than a block.

- **`--raw --retry` disables retry even on pre-stream transient exceptions:**
  ```python
      # --raw inspects the first response; retrying would discard its chunks.
      retries = 1 if (a.retry and not a.raw) else 0
  ```
  Line 158 (`if a.raw: ... return`) already exits before chunk-level retries can discard anything. Gating `retries` on `not a.raw` only prevents retrying when `ask_stream` raises a transient `HTTPError` / `URLError` (where no chunks exist yet).

### 2b. PONYTAIL pass

- **Delete `and not a.raw` (and comment) on lines 140–141:** `retries = 1 if a.retry else 0` is shorter and lets `--raw --retry` retry connection/5xx failures while line 158 still returns the first received stream untouched.
- **Collapse split finish-reason validation, duplicate `kind` ternary, and post-loop `if/elif/else` (lines 173–205):** Checking `reasons[-1] in ("STOP", "MAX_TOKENS")` in the `break` condition fixes the `"OTHER"` retry bug and the `"incomplete stream"` block label while cutting ~10 lines and removing the post-loop `else` branch:
  ```python
          if (text.strip() and not incomplete
                  and reasons[-1] in ("STOP", "MAX_TOKENS")):
              break
          err = extras.get("error")
          err_code = err.get("code") if isinstance(err, dict) else None
          blocked = (bool(set(reasons) & _BLOCKED_REASONS)
                     or (isinstance(extras.get("promptFeedback"), dict)
                         and extras["promptFeedback"].get("blockReason"))
                     or (isinstance(err_code, int)
                         and 400 <= err_code < 500
                         and err_code not in (408, 429)))
          kind = ("blocked response" if (blocked and "error" not in extras)
                  else "incomplete stream" if incomplete
                  else "empty response" if not text.strip()
                  else "aborted response")
          if attempt < retries and not blocked:
              print(f"{kind}, retrying: {diag}", file=sys.stderr)
              continue
          raise SystemExit(f"{kind}: {diag}")

      if reasons[-1] == "MAX_TOKENS":
          print(f"truncated response: {diag}", file=sys.stderr)
      print(text.strip())
  ```

### 3. Context missing from the diff alone

- **Downstream callers of `gemini_ask.py`:** `MAX_TOKENS` warns on `stderr`, prints partial text on `stdout`, and exits `0`. Cannot verify whether any automated caller ignores `stderr` and treats exit `0` as untruncated structured output, or wraps `gemini_ask.py --retry` in a subprocess timeout shorter than `2 * timeout + 60` (`1260s` at default `--timeout 600`).
- **Hidden lines 60–84 in `ask_stream` (credential lookup and request headers):** Cannot verify how `CREDENTIAL` is loaded or attached, though `url` contains no `?key=` query parameter so `print(f"request failed: {e}")` on `HTTPError` will not leak an API key via `e.url`.

VERDICT: MINOR
