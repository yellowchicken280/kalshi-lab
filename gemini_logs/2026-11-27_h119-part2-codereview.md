# Code review — h119_morning_read.py part 2 (lines 165–314)
Date: 2026-11-27 (hypothesis-daily run). Reviewer: gemini-4-hydrogen, thinking low.
Context: the staged review (2026-11-27_hypothesis-daily-20261127-codereview.md) truncated the diff at 60,000 chars, so h119_morning_read.py lines 151–296 were unreviewed — including the Kalshi prod client calls, 429 abort handling, NO-ask calculation, and JSONL output. This is the targeted review of that half. A first attempt at this call failed to include the code in the prompt (Hydrogen replied asking for the code); the review below is the retry with the code inline.

## Review 1 — part 2 (BLOCKER)

### Findings

1. **BLOCKER — Wrong `no_ask` formula in `yes_bid_no_ask` (lines 212–223):**
   - `na = round((1.0 - float(no[-1][0])) * 100.0, 2)` computes `1 - best_no_bid`, which is the **YES ask**, not the **NO ask** (`NO ask = 100 - yes_bid_c`).
   - Every recorded `no_ask_c` (and `spread_c = round(na - yb, 2)`) is therefore wrong.
   - Additionally, requiring `if not yes or not no: return None, None` unnecessarily drops valid NO-ask reads when `no_dollars` is empty, and `if na <= yb: return None, None` is a YES-side crossed-book check (`yes_ask <= yes_bid`) applied to a variable labeled `no_ask`.

2. **BLOCKER — Missing Kalshi pacing between `list_markets` and `get_orderbook` (lines 274–307):**
   - `c.list_markets(event_ticker=event)` is followed immediately by `yes_bid_no_ask(c, ...)` (which calls `c.get_orderbook(...)`) with no `time.sleep(PACE_S)` in between, violating the `>= 2s` Kalshi pacing requirement.

3. **MINOR — Inconsistent 429 error recording (lines 291–295):**
   - Unlike the other two `429` handlers (lines 277 and 302), the `429` handler in the `not listed` branch does not set `st["modal"]["error"] = "Kalshi 429 hard stop"` before printing `out` and returning `1`.

VERDICT: BLOCKER — `yes_bid_no_ask` records `YES ask` (`1 - best NO bid`) as `no_ask_c` instead of `100 - yes_bid_c`, and `main()` lacks `time.sleep(PACE_S)` between `list_markets` and `get_orderbook`.

## Fix applied same run (worker)

- `yes_bid_no_ask` now returns `(yes_bid_c, no_ask_c, no_bid_c)`: `no_ask_c = 100 - yes_bid_c`; empty YES side → `(None, None, None)`; empty NO side → `(yb, na, None)`; crossed-book check `yb + nb > 100` → `(None, None, None)`.
- Both call sites unpack the 3-tuple; listed-modal `spread_c` is now the NO spread (`na - nb`); nearest-rung context records `no_bid_c` too.
- `time.sleep(PACE_S)` added after `list_markets` (before the branch), so `list_markets` → `get_orderbook` is paced ≥2s.
- Not-listed branch 429 handler now sets `st["modal"]["error"] = "Kalshi 429 hard stop"` before printing/returning.
- Same-run retry/backoff fix from the staged review (MINOR) also applied to `fetch_asos_day` and `fetch_hfmetar_5min`.
- Unit test (synthetic orderbooks, no live calls): 5/5 PASS — normal CHI 7/8 → (7.0, 93.0, 92.0); empty NO side → (45.0, 55.0, None); empty YES side → (None, None, None); crossed book → (None, None, None); tight 45/55 → (47.0, 53.0, 53.0).
- Correction row appended to `results/h119_modal_fade.jsonl`: the Nov 27 CHI `no_ask_c` 8.0 was the YES ask; true NO ask 93.0c, NO bid 92.0c. Ledger citations (CHI B43.5 YES 7/8, mid 7.5c) were already correct as YES bid/ask and needed no change.

## Review 2 — re-review of the fixed function + call sites (CLEAN)

**Verification of Fixes:**
1. **`yes_bid_no_ask` formula & crossed-book check:** `no_ask_c` (`na`) is now correctly computed as `round(100.0 - yb, 2)` from the best YES bid (`yes[-1][0]`). Empty YES side returns `(None, None, None)`; empty NO side returns `(yb, na, None)`. Crossed-book check (`yb + nb > 100.0`) is accurate.
2. **Call-site unpacking & spread:** Both call sites unpack `(yb, na, nb)` matching the 3-tuple return. `spread_c` is correctly computed as `round(na - nb, 2)` when both `yb` (hence `na`) and `nb` are non-`None`.
3. **Pacing:** `time.sleep(PACE_S)` is present between `list_markets` and `get_orderbook`, as well as after both `yes_bid_no_ask` calls.
4. **429 handling:** Both `yes_bid_no_ask` call sites consistently catch `RuntimeError`, check `"429" in str(e)`, record `"Kalshi 429 hard stop"`, print `out`, and `return 1` immediately.

No new bugs introduced.

VERDICT: CLEAN
