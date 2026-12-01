# kalshi-lab — project history

Chronological trial-and-error log: what was tried, what happened, what
changed because of it. Newest first, one or two lines per event.
Maintained by hand when something notable happens (a verdict, an arming
decision, a rule change, an infra failure and its fix, a killed idea).
Routine daily runs are NOT listed here — they live in the git log
(commit messages summarize each run) and in `scanner/results/`.
Distilled lessons live in `scanner/learnings.md`; full Gemini
transcripts live in `gemini_logs/`.

## December 2026

- **Dec 1** — Red-team default switched Carbon → Neon (commit
  `1f89452`, Hydrogen review CLEAN). Neon $3/$15 from Dec 1, ~25%
  cheaper per token than Argon's $4/$20. Hydrogen stays code reviewer
  and fair-value model.

## November 2026

- **Nov 30** — Hybrid CLI decision (Vinny): coding CLI works on a
  branch, Muse keeps running the jobs. All five crons flipped to read
  their procedure from `scanner/jobs/*.md` fresh every run — the repo
  is now the single source of truth for job instructions.
  `CLI_HANDOFF.md` + `scanner/jobs/` + repo-root `CLAUDE.md` shipped
  (commit `768122c`); `scanner/run_job.sh` written, uncommitted pending
  a Gemini review (Nov budget gate tripped until Dec 1).
- **Nov 30** — Hypothesis-daily: H-102, H-103, H-120 INCONCLUSIVE;
  H-133 (FOMC Mar-leg lag, QUEUED) and H-134 (fixed-expiry IV
  response) entered; S-066 deprecated, S-082 TRIAL. Gemini triage +
  proposals skipped a third straight day on the Nov budget gate.
- **Nov 29** — H-089 INCONCLUSIVE, H-127 REJECTED (Dec 10 live trade
  cancelled, $0 risked); H-131 (warm-trigger modal YES) and H-132
  (clean-IV-rise wing) entered. H-105 morning read: 0 qualifying,
  29/80 city-days.
- **Nov 28** — H-129 (warm-trigger above-bracket YES, mirror of H-125)
  and H-130 (Friday noon-close BTC vol, QUEUED to Dec 4) entered.
  Neon proposals blocked: Nov Gemini budget gate tripped (~$9.20) and
  the Muse fallback failed on the egress 403. Proposer retries Dec 1.
- **Nov 27** — H-108 INCONCLUSIVE: the 5-day basis-risk control failed
  as a control (gap tracked the drifting horizon ratio), not as a
  measurement. T-017 stays DRAFT. H-125–H-128 entered; H-103/H-115
  BLOCKED (no ladders listed); H-119 build completed → TESTING (its
  code review caught a BLOCKER, fixed same run, re-reviewed CLEAN).
- **Nov 26** — H-122–H-124 entered (first run on Hydrogen triage).
  H-108 day-4 gap −43pp; S-076 intraday ZQ retrospective landed (the
  structural fix for the Nov 25 print-time miss). Neon proposer call
  truncated (MAX_TOKENS).
- **Nov 25** — Model routing (Vinny): Neon proposes + red-teams,
  Hydrogen does code review, fair-value checks, and triage; Flash
  repriced correctly in the ledger (commit `346a0c1`, Hydrogen CLEAN).
  H-106 CONFIRMED: Deribit 08:00 UTC vs Kalshi 17:00 ET expiry is a
  real basis risk (mean gap 42.5pp). H-068 REJECTED. Nov 25 Core PCE
  print-time protocol never ran — process defect, fix due for the Dec 4
  payrolls print.
- **Nov 24** — S-003 CME FedWatch deprecated (Vinny: "if u cant fix it
  fade it", after 8 straight failures); Yahoo ZQ fallback (S-047) is
  now the benchmark. H-093/H-099/H-094 REJECTED, H-107 INCONCLUSIVE
  (0.2pp inside the bar). Pair [14] (FOMC Dec no-change) promoted.
  H-095's first crash-day fade leg fired at +11.91c, paper only.
- **Nov 23** — Triage floor dropped 5c → +EV after fees (Vinny; the 5c
  floor had killed a +4.7c candidate Nov 22). H-111–H-114 entered.
- **Nov 22** — SPR-004 §6.6 wiring done: mechanical gate check,
  T-003 pair harness (verify + dry-run quote), post-Dec-9 ZQ strip.
  PMUS fetch truncation fixed with a curl fallback (commit `0d893e7`).
- **Nov 21** — SPR-004 alignment sprint: 95% deadline Sat Feb 27,
  2027 for ≥1 live trade. Process revamp implemented (constructive
  red-team, executability-first triage, full-text prompts). Fix-first
  rule (Vinny). Proposer switched Carbon → Neon after three straight
  Carbon failures (call-path fault: thinking exhausted the output
  budget). B45 HOLD decided by Vinny (evening). H-105 early-morning
  read built; daily pair discovery wired (S-067).
- **Nov 20** — Six verdicts: H-070/H-071/H-082/H-084/H-087
  INCONCLUSIVE, H-083 REJECTED (tests unpowered, not disproved).
  H-103/H-104/H-105 entered. PMUS 70% API taker rebate announced
  (email; net taker coeff 0.02085, Nov 21–Dec 31).
- **Nov 19** — T-018 KILLED: second full-text Carbon EXIT on substance
  (nowcast is cumulative state; posterior +0.54c fails the confidence
  gate). H-101/H-102 entered.
- **Nov 18** — H-092 fair correction: strict-greater settlement rule
  (T0.1 pays iff unrounded print ≥0.15%; Oct T0.4 settled 0c on a 0.4%
  print). PMUS trade-harness audit completed.
- **Nov 17** — Role-swap experiment starts: Gemini proposes, Muse
  red-teams (constructive KILL/REVISE/PASS). H-094–H-097 entered.
- **Nov 16** — Carbon is the reviewer through Nov 30 (price-matched to
  Argon). Weekly red-team rescoped to changed theses/rows only.
- **Nov 14** — H-072 CONFIRMED (sign-split) → T-017 DRAFT (bayes PASS,
  red-team EXIT on the truncation artifact — not armed). H-088/H-089
  entered. Six verdicts in one run.
- **Nov 11** — Anomaly screen, mechanism library, and family
  scoreboard built. S-039 REJECTED: 0 of 5 pairs settlement-equivalent.
- **Nov 10** — Oct CPI printed hot (0.4% headline / 0.3% core). T-009
  settled live +$4.63 that day (live all-time +$4.40). Verdicts:
  H-045/H-052 INCONCLUSIVE, H-056/H-058/H-073 REJECTED.
- **Nov 9** — Weekly red-team EXITs on T-007/T-009/T-016 corrected
  after premise verification failed. No position changes.
- **Nov 8** — H-068 TESTING; H-072 graduates to T-017 DRAFT.
- **Nov 7** — H-060 CONFIRMED (first confirm in a while); H-074/H-075
  entered.
- **Nov 6** — Price watcher deployed live on the GCP egress VM.
- **Nov 5** — Vinny's direction: close identity hypotheses H-064–H-066
  (wrong T-016 generalization); hibernation-mode price watcher built;
  race calls LAG Kalshi (vol window is the race-leg price move, not
  the call). Big vision recorded: the propose → test → execute →
  learn loop becomes an external agent graph.
- **Nov 4** — SPR-003 NO-GO memo: no lab-originated live trade by the
  deadline; T-016 ruled not to count (Vinny's idea). T-016 closed /
  disarmed (MS + B45 pair; B45 +7 stands alone). Flexible re-attempt
  rule on refused legs (Vinny).
- **Nov 3** — Election-night watches. H-004 CONFIRMED, H-044/H-055
  REJECTED, H-057 INCONCLUSIVE.
- **Nov 2** — Two new exploration directions/day is the FLOOR, not a
  cap (Vinny). Cluster verdicts: H-026/H-027 REJECT, H-036/H-039/H-040/
  H-042 CONFIRM. T-009 nowcast pinned to the frozen October value.
- **Nov 1** — H-053 REJECTED on the fresh FedWatch fallback.

## October 2026

- **Oct 31** — H-054 correction per Vinny: Feb 1 is the latest /
  fallback settlement date. H-049 CONFIRMED as a uniform-split
  artifact and closed.
- **Oct 30** — WIP cap lifted (Vinny); H-003 REJECTED per Vinny;
  H-039 graduates to T-015 (gates fail, red-team EXIT — not armed).
- **Oct 29** — Bias for action (Vinny): clean red-team + passing gates
  → arm probationary, even borderline. No-limbo fix-or-kill rule;
  hard windows on all tests; T-013 EXPIRED; T-003 judged not armed
  (edges −7c to −2c, no FLAG) with autonomous arming on a future FLAG.
- **Oct 28** — Deferred items addressed: measurement cadence limits,
  source cap, weekly red-team scope.
- **Oct 22** — T-012 exited (−27c): Kalshi vs Polymarket settlement
  rules diverged (Senate seats as-held vs as-elected). Rule going
  forward: settlement-equivalence check BEFORE entry. PMUS found to
  list the full Senate seats ladder (event 59842) that the hand-built
  registry never saw — never claim a market doesn't exist from a
  registry.
- **Oct 21** — Kalshi API geolocation root-caused: the VM egresses via
  a rotating proxy pool; restricted categories 403 when the exit is
  "in Washington" (DC). CA egress built (GCP VM kalshi-egress-1 +
  SSH/SOCKS tunnel). Sizing + required-return reset: +EV after fees is
  the bar; per-position max loss ≤ max(5% of venue portfolio, $5).
  Vinny declined manual in-app trade placement — permanently off the
  table.
- **Oct 18** — Systematic audit merge (trading, CLV, sizing, book
  readers). `learnings.md` created; 6-source TRIAL cap removed
  (Vinny). T-007 exit-economics analysis (Antigravity).
- **Oct 17** — Context vault moved into the repo. Risk-based $5/order
  notional; position-based realized P&L (lot tracking) for the
  $10/day kill. Quoting plan template added.
- **Oct 16** — Autonomy expansion (Vinny): quoting approved live; no
  queue-on-ambiguity; T3 shrunk to name/filings + widening limits +
  kill switch; new venues autonomous once harness+journal+keys exist.
- **Oct 14** — Argon becomes the default reviewer; CPI verdict day.
- **Oct 13** — Absence-of-evidence discipline: the "missing" CLE leg
  was below a top-2000 cutoff, not missing — exhaust mundane
  explanations before concluding absence.
- **Oct 12** — `methodology.md` written; decision authority T0–T3;
  probationary arming activated (Vinny); venue-neutral policy and
  PMUS live trade harness; T-007/T-009 hold decisions over a Gemini
  EXIT (recorded, positions kept).
- **Oct 11** — H-013/H-014 entered; WS dead-legs work begins.
- **Oct 8** — Gemini transcripts now recorded in full
  (`gemini_logs/`); EIA key received (S-004 TRIAL); nowcast change
  detector built.
- **Oct 7** — Paper-Kelly sizing tracker (measurement only — Kelly
  stays paper-only until calibration lands).
- **Oct 6** — T-009 nowcast sigma 0.13 → 0.19 (FRED calibration).
- **Oct 5** — `calibration.py` (Brier / log-loss / ECE) and
  `second_opinion.py` (Gemini red-team + fair values) built.
- **Oct 4** — Full-universe discovery sweep capped (5M+ open markets
  cannot be swept in a run window); discovery is on-demand only.
- **Oct 3** — First live adds under the armed watch: T-007 +1 @ 67c,
  T-009 T0.3 +1 @ 49c, T0.4 +1 @ 20c.
- **Oct 2** — LIVE AUTO-TRADING ARMED (Vinny approved). Live harness +
  LIVE-ARMED thesis gate built. Theses T-008–T-011 added.

## September 2026

- **Oct 1 / Sep 30** — Catalyst feed, hypothesis ledger, tennis CLV,
  `clv_tracker.py` (Kalshi NFL moneylines vs devigged books),
  `senate_model.py` (Gaussian-copula Senate model), paper-trading
  harness (demo-only), theses T-005–T-011. Orderbook-is-truth fix:
  YES/NO lists are bids, best bid is the last element.
- **Sep 29** — Initial commit: signed Kalshi client + scaffolding;
  market scanner + odds cross-venue comparison; Polymarket politics
  screen.
