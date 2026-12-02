# SPR-004 — Lab alignment sprint: verifiably profitable strategies

- **Date:** Nov 21, 2026
- **Owner:** this lab (kalshi-lab)
- **Directed by:** Vinny, Nov 21, 2026 — align the entire project with the single goal of creating and executing verifiably profitable trading strategies; set hard deadlines we can be ~95% sure of hitting.
- **Verdict date (95% deadline):** Saturday, Feb 27, 2027
- **Status:** §6 alignment changes IMPLEMENTED Nov 21, 2026 (commit aba1fe6); §6.6 workstream wiring DONE Nov 22, 2026 (print_time_read switch commit 0256c82; cron bodies verified via cron.view). Workstreams fanned out; analysis + plan written.

## 1. Goal and verification standard

A strategy is VERIFIABLY profitable only if all five hold:

(a) the thesis was pre-registered with a bar before the trade;
(b) the trade executed at a recorded price/size with fees;
(c) realized P&L is journaled in `live_trades.jsonl`;
(d) the outcome is scored against the pre-registered fair (calibration);
(e) the edge is reproducible — the same mechanism produces repeated trades, not a one-off.

A 95% deadline is a date by which P(at least one live trade executes under the gates) >= 0.95, built from actual pipeline state, the dated catalyst calendar, and base rates — not optimism.

## 2. The structural finding (why 95% is not reachable soon)

The funnel is 102 entries → 9 CONFIRMED → 5 theses → **0 armed → 0 live trades via the pipeline**. All 4 live-traded theses ever (T-007, T-009, T-012, T-016) bypassed the pipeline. Two independent blockers, not one:

1. **The arming gate is the narrowest point (0/5).** Four of five graduated theses died on red-team EXIT; three of those were the `second_opinion.py` truncation artifact (fixed Nov 21). The one substantive re-check (T-018, second full-text Carbon EXIT) killed the trade on the merits. The constructive red-team + truncation fix (revamp, Nov 21) addresses the instrument, but the gate has not yet passed a thesis — P(arm | CONFIRM) is unproven, estimated 0.45–0.5.
2. **Every trade-track hypothesis's trade window precedes its verdict.** H-094's weekend, H-095's crash days, H-096's prints, H-090/H-098's payrolls print: the trade fires AT the catalyst, but the thesis can only graduate AFTER the evidence lands. By the time a thesis arms, the catalyst has passed. The pipeline tests at catalysts and verdicts after them; it does not pre-arm for them. T-009 is the counterexample that worked: the thesis armed BEFORE the Oct CPI print on the nowcast-vs-ladder gap, and the trade fired at the print.

Consequence: no single existing path has P(trade) above ~0.16, and the joint probability of ANY trade by Dec 31 is only ~0.40. A 95% deadline in December is not honest. The sprint fixes the structure (pre-arm bars + contingent theses, §6) and stacks enough independent paths that the joint probability crosses 0.95 by Feb 27, 2027 (§4).

## 3. Path audit — every live path to a trade, with dated probabilities

p = P(a live trade executes under the gates via this path, by the stated date). Estimates are judgment calls from the stated base rates; the joint math in §4 uses them as given.

| Path | Trigger / window | Trade date | p | Blocker |
|---|---|---|---|---|
| P1 H-088 Dec CPI ladder | CLOSED Dec 2 — the gap printed (Dec 1 −0.3745pp, Dec 2 −0.3282pp, pre-arm bar MET) and T-019 was drafted Dec 2, then KILLED by Neon red-team round 2 (EIA gasoline contradicts the nowcast's +17bp wedge; honest-sigma Bayes P=0.564 fails the confidence gate). The arming gate, not the gap, killed it. | — | 0.00 | Arming gate (demonstrated, not hypothetical): the wedge verification failed on the Dec vintage |
| P2 H-105 weather whiplash | Panel Nov 21–Dec 17; verdict Dec 18; thesis arms Dec 19–20; trade on the next qualifying day (fronts every 3–5 days across 4 stations) | Dec 19–24 | 0.16 | Needs 20 qualifying days (P=0.85), CONFIRM (P=0.4; H-079 counter-evidence), arm (P=0.5), plus the early-read owner — the 08:30–09:30 ET entry window is before the daily job's ~11:00 ET read (workstream d) |
| P3 T-003 pair FLAG | Daily discovery from Nov 22 (S-067); FLAG ≥5c net on a live, settlement-equivalent pair; PMUS rebate window Nov 21–Dec 31 (net taker coeff 0.02085) | by Dec 31: 0.15; by Jan 30: 0.22 | 0.15 / 0.22 | Registry is 13/13 CLOSED (empty); settlement equivalence was 0/5 as a class (S-039); paired harness unbuilt (workstream b). FLAG base rate is 0 ever — the rebate (~1.2c/contract saving) does not create FLAGs on its own |
| P4 H-095 crash-day fade | Crash day (BTC ≤−3% overnight) + tail leg ≥5c rich; window to Nov 30, verdict Dec 1 | by Dec 15 | 0.03 | Needs 2 of 3 crash days to CONFIRM; Nov 20 crash day was NULL (max tail +4.6c, 0.4c short). Then a post-arming crash day with a rich leg |
| P5 H-096 print-response | Forward prints Nov 25 (Core PCE) and Dec 4 (payrolls) scorable; Dec 10/11 UNSCORABLE on the current ZQ strip (Dec 9 sunset) | by Dec 11 | 0.01 | The Nov 21 build reframed the lag: same-window pass-through ~1.13 (archive 0.27 overstated lag). Needs 2 lagged prints + arming + the post-Dec-9 strip (workstream c) for a Dec 10/11 trade |
| P6 Standing armed theses T-005 / T-008 | T-005: DHENRY YES bid ≥30c vs 8c trigger. T-008: odds-compare flag ≥6c | by Dec 31: 0.15; by Jan 30: 0.30 | 0.15 / 0.30 | Base rate ~0 in 6+ weeks of watching (T-005: 0 fires in ~500 watch cycles; T-008: 0 flags). T-005's market resolves at NFL season end (Jan 3) |
| P7 H-088 Jan CPI ladder (repeat) | Jan ladder opens ~Dec 10–15; Jan nowcast live ~Jan 1; same opening-gap mechanism as P1 | Jan 3–11 | 0.07 | Same arming-gate blocker as P1, now DEMONSTRATED on the Dec vintage (T-019 killed on wedge verification + Bayes) — downgraded 0.14 → 0.07; the Jan repeat arms only if the wedge verifies (fresh Truflation + energy-services checks) |
| P8 Daily maker-quote path (NEW) | Thesis quoting the daily BTC ladder tails every trading day; fires on any day a tail leg is ≥5c rich vs Deribit-implied (per-day ~0.25 from the H-087/H-094 panels) | by Jan 30, if armed by Dec 10 | 0.30 | Thesis does not exist yet and the evidence is thin (H-085 daily fade REJECTED; H-094 unproven). P(arm by Dec 10)=0.3 is the whole probability — if armed, P(≥1 trade in ~35 days)≈1 |
| P9 New trade-track entries | 2/day pipeline; recurring-trigger entries only. ~3 genuine paths by Jan 30 at ~0.15 each | by Jan 30 | 0.40 | Speculative: depends on the pitch-slot redirection (§6.3) actually producing recurring-trigger entries rather than validation/single-event ones |

**Highest-probability single path: P2 H-105 (p=0.16, trade Dec 19–24).** P1 (Dec CPI ladder, p=0.14) CLOSED Dec 2 at the arming gate (T-019 killed) — the earliest path is gone; the next earliest is the Dec 4 payrolls print-response (H-141/H-139, via P9's new entries). No single path is above 0.16. The deadline is built on the stack, not on any one path.

**Not a pipeline path (separate): the B45 exit.** The +7 B45 position (avg 79c; 96/97 on Nov 20) is Vinny's hold-vs-exit call. If he says exit, a live trade executes with P≈1 within a day. It is a position exit, not a new verifiably-profitable strategy, and it depends on his decision — it is NOT counted in the pipeline 95% (§4).

**Dead / gated-out (do not count):** T-001/T-002 (post-election, 0/35 coverage, CONTROLS settled; model stale until rebuilt for 2028), T-007/T-009 (hold-only / settled; NO ADD), T-012 (EXITED), T-018 (KILLED twice by Carbon — do not re-propose the same trade without new evidence answering the two substantive points: nowcasts are cumulative state, and makers leading a lagging nowcast is adverse selection), T-019 (KILLED Dec 2 by Neon — do not re-propose the Dec CPI center-leg fade without post-Dec-10 data + a fresh Truflation pull + seasonal/energy-services checks confirming headline ≥ 0.30% while T0.2 stays mispriced).

## 4. Deadlines

### 95% deadline: Saturday, Feb 27, 2027

P(at least one live trade executes under the gates) ≥ 0.95 by this date.

**Reasoning (joint probability, paths assumed independent — generous, since several share the Fed/CPI factor; the independence assumption is a stated caveat, not a hidden one):**

- By Dec 31: P1 CLOSED (0.00), P3 (0.15), P4 (0.03), P5 (0.01), P6 (0.15). P(none) = 0.85×0.97×0.99×0.85 ≈ 0.69. **P(≥1 by Dec 31) ≈ 0.31** (was 0.40 — the P1 closure cost 9 points).
- By Jan 30: add P2 (0.16), P3 grows to 0.22, P6 grows to 0.30, P7 (0.07, downgraded), P8 (0.30), P9 (0.40). P(none) ≈ 1.00×0.84×0.78×0.97×0.99×0.70×0.93×0.70×0.60 ≈ 0.17. **P(≥1 by Jan 30) ≈ 0.83** (was 0.86).
- By Feb 27: add the Feb CPI-ladder repeat (0.14 — held, but flagged: same arming-gate blocker as P1, now demonstrated; it arms only if the wedge verifies), T-003 grows to 0.30, P9 grows to ~0.56 (5 genuine recurring-trigger paths at 0.15), Feb FOMC (0.10). P(none) ≈ 0.17 × 0.86 × (0.70/0.78) × (0.44/0.60) × 0.90 ≈ 0.09. **P(≥1 by Feb 27) ≈ 0.91** (was 0.93) on the stated estimates — the 0.95 claim requires the pitch-slot redirection (§6.3) to actually deliver ~8 genuine recurring-trigger paths by then (P9 = 1−0.85^8 = 0.73), which brings P(none) to ≈0.05. **The 95% is therefore conditional on the sprint's structural changes landing, and the Jan 30 milestone is the checkpoint that tests that condition.**

**What would move it earlier:**
1. Vinny deciding the B45 exit (immediate trade, P=1 conditional on his yes) — not counted in the pipeline number, but it is the fastest certain trade available.
2. ~~The Dec 1 H-088 gap printing ≥0.05pp (raises P1 to ~0.20, pulls the first trade into Dec 3–9)~~ — MOOT Dec 2: the gap DID print (−0.3745pp Dec 1, −0.3282pp Dec 2) and T-019 was drafted, then KILLED at the arming gate (Neon red-team + honest-sigma Bayes). The gap printing was never the binding constraint; the wedge verification was.
3. A T-003 FLAG in the first week of daily discovery (rebate-friendly fee math + the Dec 5 harness = a trade in December).
4. H-105 CONFIRMing on a strong panel (Dec 18 verdict → trade by Dec 24).

**What would move it later:** the arming gate staying closed (red-team EXITs on the new theses — the gate is 0/5 and unproven post-fix); the Dec 1 gap not printing; the T-003 registry staying empty of settlement-equivalent pairs; the maker thesis failing to arm; the pitch-slot redirection not producing recurring-trigger paths (tested at the Jan 30 milestone — if P9 is tracking below plan, the deadline slips and the slip is disclosed then, not silently).

**Hard constraints (never violated to hit a date):** do not lower the evidence bar, weaken a red-team gate, or widen any hard risk limit (methodology §6, T3). The Nov 18 precedent stands: the Friday Nov 20 deadline was missed on the evidence, and the bar was not lowered. Do not propose manual in-app trade placement (Vinny, 2026-10-21, permanent). Do not touch live trading directly.

## 5. Milestones (dated, with verdicts)

| Date | Milestone | Owner | Verdict |
|---|---|---|---|
| Wed Nov 25, 2026 | Core PCE print — H-096 first forward print; print-time protocol executes cleanly on a real print | lab | Protocol read recorded same day |
| Tue Dec 1, 2026 | Dec nowcast live; H-088 opening-gap read; H-090/H-098 confirmation deadline; Dec ladder window opens | lab | Gap ≥0.03pp → contingent thesis drafted same day; else H-088 path closed — OUTCOME Dec 2: gap printed (−0.3745pp), T-019 drafted Dec 2, KILLED same day at the arming gate (Neon red-team round 2 + honest-sigma Bayes fail). P1 CLOSED. |
| Fri Dec 4, 2026 | Payrolls — H-090/H-098/H-096 second print scored same day | lab | Print-response panel scored; H-096 2nd observation recorded |
| Sat Dec 5, 2026 | T-003 paired harness built + Gemini-reviewed + DEMO/paper smoke-tested; mechanical gate check built + reviewed; H-105 early-read owner drafted | workstreams b/a/d | Harness ready (or BLOCKED with reason); first FLAG check on the refreshed registry |
| Wed Dec 9, 2026 | Post-Dec-9 ZQ strip live; Dec FOMC decision | workstream c | Dec 10/11 prints scorable (or BLOCKED with reason) |
| Thu Dec 10, 2026 | Nov CPI print — H-092 verdict; H-088 trade window closes (hold-to-print) | lab | H-092 verdict; H-088/H-135 gap-pattern verdicts Dec 11 (the Dec ladder settles Jan 13, 2027, not Dec 10 — the 'hold to Dec 10' framing is corrected in theses.md/H-135) |
| Fri Dec 11, 2026 | Nov PPI; H-097 verdict | lab | Print-response family verdict |
| Fri Dec 18, 2026 | H-105 verdict | lab | CONFIRM → thesis drafted same day + early-read owner live; else path closed |
| Thu Dec 31, 2026 | **Interim check: P(≥1 trade) ≈ 0.31 (re-estimated Dec 2 after P1 closed).** If no trade yet, the sprint reviews which paths failed and re-plans; the 95% deadline is NOT moved silently | lab | Written review in this file |
| Sat Jan 30, 2027 | **Milestone: P(≥1 trade) ≈ 0.83 (re-estimated Dec 2).** Tests whether the structural changes (pitch redirection, pre-arm bars, harness, early read) are producing paths. If tracking below plan, the Feb 27 deadline is re-estimated in writing here | lab | Written re-estimate in this file |
| Sat Feb 27, 2027 | **95% DEADLINE: P(≥1 live trade) ≥ 0.95** | lab | Trade executed (with verification status per §1) or a written miss with the cause |

## 6. Alignment changes

To implement in methodology.md and the daily job bodies (kalshi-hypothesis-daily, kalshi-daily-scan) once the sibling pair-discovery agent finishes and the 08:46 hypothesis run ends. Do NOT edit a cron body while its job is running.

**Implemented Nov 21, 2026 (commit aba1fe6):** §6.1–§6.5 in methodology.md + kalshi-hypothesis-daily body (verified via cron.view; next run Sun Nov 22 08:46 PT) and pre-arm bars in hypotheses.md (H-088/H-090/H-096/H-098). **§6.6 wiring DONE Nov 22, 2026 (commit 0256c82):** workstreams a/b/c wired into the daily jobs (see §6.6); workstream d (H-105 05:45 PT read) already live as kalshi-h105-morning-read + Dec 18 disable job.

### 6.1 Verification standard (methodology.md)
Add the §1 five-part definition verbatim as the lab's verification standard. Every trade's verification status (which of (a)–(e) is satisfied) is recorded in the daily report's sprint scoreboard.

### 6.2 Sprint scoreboard (daily report)
Add to the daily report: trades executed (count + list with price/size/fees), realized P&L (from `live_trades.jsonl`), verification status per trade, the funnel line (already present), and the sprint deadline status (days to Jan 30 / Feb 27, current P(≥1) estimate, which paths are live).

### 6.3 Pitch slots serve the catalyst calendar first
- At least 1 of the 2 daily entries must be trade-track with a recurring trigger or a dated catalyst within 14 days.
- The other slot may be validation-track, but only if it names the trade-track entry it adjudicates (H-089/H-101/H-102 style).
- Validation-track work that cannot produce a trade within 28 days is time-boxed to 1 entry/day and never displaces a trade-track slot.

### 6.4 Pause new entries in dead families
No new entries in sums, sports level gaps, or cpi-ladder as currently framed — unless new evidence revives them (the daily job's triage already enforces the dead list from learnings.md; add the explicit methodology line + a triage check that names the reviving evidence).

### 6.5 Pre-arm bars and contingent theses (the structural fix for §2.2)
- Every trade-track entry must name a **pre-arm bar**: the evidence threshold that, if met before the catalyst, triggers a same-day thesis draft + bayes_arm + red-team (the graduation check, extended from "2+ observations above its bar" to "the entry's stated pre-arm bar").
- **Contingent theses** (pre-registered trigger + design red-team, reviewed before the catalyst) are the mechanism for single-event catalysts (prints, FOMC) where the trade window IS the event. The bayes gates and the red-team PASS still apply at arming; the change is WHEN the thesis can be drafted, not the bar it must clear.
- H-088 (Dec 1), H-090/H-098 (Dec 4), H-096 (Nov 25 / Dec 4) get pre-arm bars written before their catalysts.

### 6.6 Wire the workstreams in when they land
**WIRED Nov 22, 2026 (commit 0256c82; cron bodies verified via cron.view; next runs scan + hypothesis-daily Sun Nov 22 08:00 / 08:46 PT).**
- Mechanical gate check (workstream a) → hypothesis-daily step 2 (graduation check), NOT step 5 as drafted here: step 5 in the live job body is the report step, so the gate went to the actual draft/arm points — `gate_check.py --thesis T-NNN --pre-redteam` after the draft + bayes_arm plan and BEFORE the red-team (FAIL: revise once, second FAIL = no graduation this run, do not spend the red-team call), and the full `gate_check.py --thesis T-NNN` before arming.
- T-003 harness (workstream b) → scan step 0a and hypothesis-daily step 2d: after `pair_discover.py --refresh` (scan 0a) or after promoting a pair (hypothesis 2d), run the `pmus_pairs.py` screen and route any FLAG to `pair_trade.py verify` + `pair_trade.py pair --dry-run --flag-file /tmp/<pair>-flag.json` (flag JSON: pair, count 1, flagged direction A/B, min_edge 5.0; outcome reported in the hypothesis job's step 5). A verified FLAG quoting ≥5c net edge is a scan report trigger; a refusal is a one-line note. T-003 still NOT LIVE-ARMED; `pair --dry-run` never places orders.
- Post-Dec-9 ZQ strip (workstream c) → print-time protocol + hypothesis-daily step 0c: `print_time_read.py` benchmark switches to `zq_strip_post_dec9.intraday_probs` for windows whose read instant is at/after Dec 10 00:00 ET (commit 0256c82, selftest ALL OK, 6 scoped Carbon-LOW review rounds: r1–r4 BLOCKER, r5–r6 MINOR); the daily job runs `zq_strip_post_dec9.py` from Dec 10 (idempotent; `--date` backfills one missed session inside Dec 10 2026–Jan 26 2027). Dec 10/11 prints are scorable on the new strip; Dec 9 post-decision windows stay pending by design.
- H-105 early-read owner (workstream d) → live since Nov 21 as kalshi-h105-morning-read (05:45 PT) + Dec 18 disable job.

## 7. Workstreams (fanned out Nov 21, 2026)

| # | Work | File | Deadline | Status |
|---|---|---|---|---|
| a | Mechanical gate check (revamp item 12a) | scanner/gate_check.py | Sat Dec 5, 2026 | FINISHED Nov 22 — wired commit 0256c82 (gate_check.py itself landed 5440acf) |
| b | T-003 paired harness, fail-closed, DEMO/paper smoke test | scanner/pair_trade.py | Sat Dec 5, 2026 | FINISHED Nov 22 — wired commit 0256c82 (pair_trade.py itself landed 7d6fdbd) |
| c | Post-Dec-9 ZQ strip re-derivation | scanner/zq_strip_post_dec9.py + results | Wed Dec 9, 2026 | FINISHED Nov 22 — switch commit 0256c82 (zq_strip_post_dec9.py itself landed 47578e6) |
| d | H-105 early-morning read + drafted 05:45 PT cron (draft only) | scanner/h105_morning_read.py | Sat Dec 5, 2026 | FINISHED Nov 21 — commit 03ce150, Carbon MINOR (transcript-verified), dry-run verified firsthand; cron creation pending (sibling + hypothesis run still in flight) |

Each workstream gets a Gemini review (Carbon through Nov 30) BEFORE commit, commits only its own files, and reports STARTED/BLOCKED/FINISHED with commit hashes. The coordinator owns sequencing and final verification.

**Workstream d verified Nov 21 by the coordinator:** commit 03ce150 (2 files only, pushed); dry-run re-run firsthand — DRY-RUN OK, day-0 replay matches (NYC +9, CHI +5, MIA +3 qualifying; LAX −1 not); v3 transcript line 900 VERDICT: MINOR (the MINOR suggesting `--dry-run` be deleted was correctly rejected — the task requires it). MIA grid resolved: Kalshi settles KXHIGHMIA on The Weather Company's CLIMIA reading (rules read Nov 21 from KXHIGHMIA-26NOV21-B84.5); the NWS cell (MFL/106,51) is a forecast proxy only — the 1°F cell difference is a known caveat, and the settlement rows will let the panel check the proxy. First scored read Nov 22; live 05:45 PT book depth untested.

## 8. What does NOT change

- The evidence bar (§2 six bars + bayes gates + fresh Gemini red-team PASS) is unchanged. The constructive red-team (KILL/REVISE/PASS, one revision round) is unchanged.
- Hard risk limits (methodology §6, T3): per-position max loss max(5% of venue portfolio, $5); probationary cap max(2.5%, $2.50); daily realized-loss kill max($10, 10% of venue portfolio). Unchanged.
- Marketable-only default; resting orders only under a written quoting plan. T-003 never legged alone. Trade +EV at execution, not screen prints.
- No manual in-app placement. No live-touching by agents. Every new code addition gets a Gemini review before commit; verdicts read from the transcript, never stdout.
- The 2/day floor stays (Vinny, Nov 20) — catalyst coverage is added alongside it, not instead of it.

## 9. Fix-first rule (Vinny, Nov 21, 2026) — APPLIED

Vinny directed Nov 21: make FIX-FIRST a standing lab rule. When something fails, the first instinct is to fix it (diagnose + bounded repair attempt), not just record the miss. Record only after a fix attempt fails, with the diagnosis and what was tried. (Already recorded in MEMORY.md as a standing preference; this section makes it real in methodology.md and the job bodies.)

**Application status (Nov 21, ~10:45 PT): APPLIED.** methodology.md §0 principle 8 committed as `d6d5be4` (pushed). All three cron bodies updated via `cron.update` with the complete revised body and re-verified with `cron.view`: kalshi-hypothesis-daily (steps 0c, 2c, 3a, 3c + second_opinion handling), kalshi-thesis-watch (steps 0, 0c, 4), kalshi-daily-scan (steps 0, 0a, 0b). Next runs: watch Sat Nov 21 11:12 PT; scan + hypothesis-daily Sun Nov 22 08:00 / 08:46 PT. Note: the step 3c rewrite as applied preserved the proposer-fix agent's Neon call (Neon/high/32768/retry) and truncation language, which differ slightly from the draft in §9.2 below — the applied bodies are the source of truth; the draft text below is the record of intent.

### 9.1 Methodology.md — new §0 principle 8 (insert after principle 7)

> 8. **Fix first (2026-11-21, Vinny).** When something fails, the first instinct is to fix it — diagnose + one bounded repair attempt — not just record the miss. Record only after a fix attempt fails, with the diagnosis and what was tried.
>    - *Scope: infrastructure failures only* — call failures, script crashes, stale feeds, broken scrapes, missing data, timeouts. A `second_opinion.py` run that returns NO VERDICT because the call itself failed (crash, timeout, unparseable reply) is an infrastructure failure; a returned verdict is not.
>    - *Bounds, per failure, in-run:* one bounded repair attempt — diagnose the cause, apply the smallest fix addressing that cause, verify the fix worked. Transient failures (rate limit, timeout, empty response) get one retry with backoff before the repair attempt counts as spent. Do not loop retries; do not escalate a repair into a redesign mid-run.
>    - *If the fix needs Vinny:* ask him that same run with the exact action and time estimate (same rule as §1 fix-or-kill).
>    - *If unfixable in the run:* record the diagnosis + the attempted fix + a fix-or-kill deadline (≤3 days; benchmark fallbacks 48h) — the §1 "No limbo" rule. The entry goes BLOCKED, never silently TESTING.
>    - *Never retried until green:* red-team verdicts (KILL / REVISE / PASS) and harness gate refusals are RESULTS, not failures. A verdict is never re-run to shop for a better one (the §2 one-revision rule and the arming journal enforce this; `--allow-fresh` is only for a genuinely revised thesis or a fresh check, recorded in the journal). The T-018 full-text re-runs were Vinny-approved exceptions, not the norm. A gate refusal is reported with its reason, never worked around.

Consistency check: this does not contradict §2 — "A failed run (NO VERDICT) never blocks a retry *by itself*" (a NO VERDICT is the call failing, i.e. infrastructure, so a bounded retry is allowed); KILL/REVISE/PASS are verdicts and the round-1/round-2 journal gates already forbid shopping for them.

### 9.2 kalshi-hypothesis-daily body — replacements (apply to the fresh body, then verify with cron.view)

- **Step 0c (FedWatch cached failure).** Old: "if the status shows a cached failure (3+ consecutive failures, last failure under 24h old), skip the pull and use the last_good_* fields labeled stale — do not retry a known-broken scrape." New: "if the status shows a cached failure (3+ consecutive failures, last failure under 24h old), skip the pull and use the last_good_* fields labeled stale — do not retry a known-broken scrape. But a cached failure is not a standing excuse: if this run is the first time the failure hits 3+, attempt the bounded repair in-run (fix-first, methodology §0.8 — diagnose the failure mode from the last error, smallest fix, verify); if it is already classified BROKEN with a live fix-or-kill deadline, skip and note the deadline status, and escalate in the report if the deadline has passed with no fix."
- **Step 2c (scoreboard/screen failure).** Old: "If either script fails, report the failure in the chat report and draft from the ledger (steps 1–2) as before — do not block the run on a broken screen." New: "If either script fails, attempt the bounded fix first (fix-first, methodology §0.8): diagnose the error, apply the smallest fix, verify with a rerun. If the fix works, proceed with the scoreboard/screen. If it fails, draft from the ledger (steps 1–2) as before — do not block the run on a broken screen — and report the failure with the diagnosis and what was tried, plus a fix-or-kill deadline if the failure is new."
- **Step 3a (Flash call failure).** Old: "If the Flash call fails, propose your own top two and note the miss in the report." New: "If the Flash call fails, attempt the bounded fix first (fix-first, methodology §0.8): one retry with backoff for a transient failure (timeout, rate limit, empty response); diagnose the error if it persists. If it still fails, propose your own top two and record the diagnosis and what was tried in the report, with a fix-or-kill deadline if the failure is new."
- **Step 3c (Gemini role-swap call failure).** Old: "If the Gemini call fails, note the miss and move on — the step-3a winners still stand." New: "If the Gemini call fails, attempt the bounded fix first (fix-first, methodology §0.8): one retry with backoff for a transient failure; diagnose the error if it persists (empty vs truncated vs error — a truncated response is a different failure from an empty one, and the fix differs). If it still fails, record the diagnosis and what was tried, with a fix-or-kill deadline if the failure is new — and move on; the step-3a winners still stand." (Motivating instance: the Nov 21 run's Carbon role-swap call FAILED with an empty response and was recorded as a miss; the proposer-fix agent is now fixing it by switching to Neon.)
- **Step 3c second_opinion.py exit handling.** Old: "any call this run makes to scanner/second_opinion.py must handle its non-zero exit — NO VERDICT and gate refusals exit non-zero, and that is a result, not a retry trigger. Record the failure, do not retry it in a loop, and never treat a NO VERDICT as a pass." New: "any call this run makes to scanner/second_opinion.py must handle its non-zero exit — NO VERDICT and gate refusals exit non-zero. A returned verdict (KILL / REVISE / PASS) and a gate refusal are RESULTS, not failures: never retried until green, never worked around (fix-first does not apply — methodology §0.8). A NO VERDICT caused by the call itself failing (crash, timeout, unparseable reply) IS an infrastructure failure: attempt one bounded repair (diagnose, smallest fix, verify) and record the diagnosis and what was tried if it still fails. Never treat a NO VERDICT as a pass."

### 9.3 kalshi-thesis-watch body — replacements (explicit follow-up; apply when the coast is clear)

- **Step 0 (nowcast fetch failure).** Old: "If the fetch fails, fall back to the last-seen value in nowcast_state.json and note it." New: "If the fetch fails, attempt the bounded fix first (fix-first, methodology §0.8): one retry with backoff for a transient failure; diagnose if it persists. If it still fails, fall back to the last-seen value in nowcast_state.json and record the diagnosis and what was tried. Never invent a nowcast number."
- **Step 0c (egress_ensure failure).** Old: "If it exits non-zero, prod Kalshi reads will fail loud by design — note the exact error in the run log and report it as a script error, then continue with the non-prod steps (nowcast, PMUS reads, demo book, calibration rows that don't need prod)." New: "If it exits non-zero, attempt the bounded fix first (fix-first, methodology §0.8): diagnose the exact error and apply the smallest fix (the script itself reinstalls the unit + proxy env + pinned host key; a failure past that is a real diagnosis, not a retry loop). If it still fails, prod Kalshi reads will fail loud by design — note the exact error and what was tried in the run log and report it as a script error, then continue with the non-prod steps." (Precedent: the Nov 21 hypothesis run's egress tunnel was DOWN at start and self-healed via egress_ensure.sh — the fix-first pattern already working.)
- **Step 4 (Gemini fair-call failure).** Old: "If the Gemini call fails or times out, proceed per existing rules and note the miss in the run log; a failed second opinion never blocks trading." New: "If the Gemini call fails or times out, attempt the bounded fix first (fix-first, methodology §0.8): one retry with backoff; diagnose if it persists. If it still fails, proceed per existing rules and record the diagnosis and what was tried in the run log; a failed second opinion never blocks trading. (A returned fair-value verdict that disagrees is a result, not a failure — disagreements are tracked, never blocking.)"

### 9.4 kalshi-daily-scan body — replacements (explicit follow-up; apply when the coast is clear)

- **Step 0 (index refresh failure).** Old: "If it fails or writes an incomplete index, note it as a script error for the report and continue with the steps below." New: "If it fails or writes an incomplete index, attempt the bounded fix first (fix-first, methodology §0.8): diagnose the error; the script is checkpointed, so retry once from the checkpoint rather than restarting. If it still fails or the index is still incomplete, note it as a script error (with diagnosis and what was tried) for the report and continue with the steps below."
- **Step 0a (pair discovery failure).** Old: "If the script fails, note it as a script error for the report and continue with the steps below." New: "If the script fails, attempt the bounded fix first (fix-first, methodology §0.8): diagnose, smallest fix, verify with a rerun. If it still fails, note it as a script error (with diagnosis and what was tried) for the report and continue with the steps below."
- **Step 0b (snapshot ticker error).** Old: "If the snapshot records an error for a ticker, note it; panels fall back to a direct read for that ticker only." New: "If the snapshot records an error for a ticker, fall back to a direct read for that ticker only (the bounded repair) and note the error and the fallback; if the direct read also fails, record the diagnosis." (This step already was the fix-first pattern; the change is only the record-keeping.)
