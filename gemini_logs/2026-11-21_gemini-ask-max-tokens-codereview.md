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
@@ -99,16 +137,69 @@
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
+    # --raw inspects the first response; retrying would discard its chunks,
+    # but a pre-stream transient failure has no chunks yet, so --raw still
+    # allows the retry and the first received stream is returned untouched.
+    retries = 1 if a.retry else 0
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
+        if (text.strip() and not incomplete
+                and reasons[-1] in ("STOP", "MAX_TOKENS")):
+            break
+        err = extras.get("error")
+        err_code = err.get("code") if isinstance(err, dict) else None
+        blocked = (bool(set(reasons) & _BLOCKED_REASONS)
+                   or (isinstance(extras.get("promptFeedback"), dict)
+                       and extras["promptFeedback"].get("blockReason"))
+                   or (isinstance(err_code, int)
+                       and 400 <= err_code < 500
+                       and err_code not in (408, 429)))
+        kind = ("blocked response" if (blocked and "error" not in extras)
+                else "incomplete stream" if incomplete
+                else "empty response" if not text.strip()
+                else "aborted response")
+        # Retry an empty, incomplete, or aborted response once (a truncated
+        # one is partial data: red-team what arrived, never re-run it as
+        # if it were empty), and never retry a deterministic block.
+        if attempt < retries and not blocked:
+            print(f"{kind}, retrying: {diag}", file=sys.stderr)
+            continue
+        raise SystemExit(f"{kind}: {diag}")
+
+    if reasons[-1] == "MAX_TOKENS":
+        # Partial answer (e.g. MAX_TOKENS mid-sentence, Nov 20): the text
+        # is usable, but the truncation must not be silent.
+        print(f"truncated response: {diag}", file=sys.stderr)
     print(text.strip())
 
 

```


## Review

### 1. BLOCKERs

None.

### 2. MINORs

- **In-band 4xx API errors are reported as `"incomplete stream"`**:
  ```python
        incomplete = "error" in extras or not reasons
        ...
        blocked = (...
                   or (isinstance(err_code, int)
                       and 400 <= err_code < 500
                       and err_code not in (408, 429)))
        kind = ("blocked response" if (blocked and "error" not in extras)
                else "incomplete stream" if incomplete
                else "empty response" if not text.strip()
                else "aborted response")
  ```
  When `extras["error"]` carries a deterministic 4xx (e.g., `400` or `403`), `blocked` suppresses retry as intended, `"error" in extras` skips `"blocked response"`, and `incomplete` is `True`, so stderr labels a 4xx request error `"incomplete stream"`.

- **`--raw` + `--retry` comment does not match mid-stream or empty-EOF behavior**:
  ```python
    # --raw inspects the first response; retrying would discard its chunks,
    # but a pre-stream transient failure has no chunks yet, so --raw still
    # allows the retry and the first received stream is returned untouched.
  ```
  Mid-stream drops that raise `_TRANSIENT_EXC` inside `ask_stream` (e.g., `IncompleteRead`, `ConnectionResetError`) discard any chunks already read and still retry under `--raw`. Conversely, a premature EOF returning `raw_chunks = []` or an in-band `429`/`503` chunk hits `if a.raw: ... return` and exits `0` without retrying even when `--retry` is passed.

- **`extras` comprehension can overwrite an earlier `promptFeedback.blockReason`**:
  ```python
        extras = {k: v for c in raw_chunks for k, v in c.items()
                  if k in ("promptFeedback", "error")}
  ```
  If chunk 0 sets `promptFeedback.blockReason` and a trailing metadata chunk emits `"promptFeedback": {}` or `None`, the later chunk overwrites the earlier one and `blocked` evaluates falsy, allowing a doomed retry.

### 2b. PONYTAIL pass

- **`_BLOCKED_REASONS` blocklist + 4-way `kind` taxonomy (`_BLOCKED_REASONS` and lines classifying `incomplete`/`blocked`/`kind`)** — MINOR-class (research/proposer CLI, not on the order/sizing/P&L/kill-switch path):
  - `_BLOCKED_REASONS` hardcodes 8 Gemini block enums solely to gate `--retry`. Any unlisted deterministic `FinishReason` (`"LANGUAGE"` today, or new `v1beta` safety enums like `CIVIC_INTEGRITY`) falls through to `"aborted response"`, sleeps 60s, and wastes a high-thinking call.
  - `diag` already prints `finishReasons={reasons} usage={usage} extras={extras}` immediately after `{kind}: `, so the 4-branch `kind` ternary duplicates `diag` while causing the 4xx `"incomplete stream"` mislabel above.
  - **Simpler alternative**: delete `_BLOCKED_REASONS` and collapse the 27-line block into an allowlist of the 3 retryable `FinishReason`s (`STOP`/`MAX_TOKENS` when empty, plus `OTHER`), which fails closed on new policy enums and also fixes the `promptFeedback` overwrite:
    ```python
    has_err = "error" in extras
    if (text.strip() and not has_err and reasons
            and reasons[-1] in ("STOP", "MAX_TOKENS")):
        break
    err = extras.get("error")
    code = err.get("code") if isinstance(err, dict) else None
    pfb_block = any(isinstance(c.get("promptFeedback"), dict)
                    and c["promptFeedback"].get("blockReason")
                    for c in raw_chunks)
    err_ok = not has_err or code is None or code in (408, 429) or (
        isinstance(code, int) and code >= 500)
    reason_ok = not reasons or reasons[-1] in ("STOP", "MAX_TOKENS", "OTHER")
    if attempt < retries and not pfb_block and err_ok and reason_ok:
        print(f"bad response, retrying: {diag}", file=sys.stderr)
        continue
    raise SystemExit(f"bad response: {diag}")
    ```

### 3. Cannot judge from the diff alone

- **Callers of `gemini_ask.py` and `ask_stream()`** (call sites not in diff):
  - `MAX_TOKENS` with non-empty text prints a warning to `stderr` and exits `0`. That matches the stated human/agent red-team workflow, but if any automated trading or valuation script runs `gemini_ask.py` checking only `returncode == 0` and parsing `stdout` (e.g., JSON or trailing probability decimals cut mid-number), truncation will pass silently as valid output.
  - All incomplete-stream, empty-response, and in-band error checks live in `main()`; any Python caller importing `ask_stream()` directly still receives partial or error-terminated streams without an exception.
  - With `--retry` and default `--timeout 600` (per-socket-read timeout), a retried call can run `>1260s`; cannot verify whether parent subprocess callers impose tighter wall-clock timeouts.
- **Unseen lines of `ask_stream` (lines 19–26, 63–84)**: cannot verify how SSE line decoding handles a mid-multibyte UTF-8 cut (`UnicodeDecodeError` is not in `_TRANSIENT_EXC`) or whether credential loading inside `ask_stream` can raise transient errors.

VERDICT: MINOR
