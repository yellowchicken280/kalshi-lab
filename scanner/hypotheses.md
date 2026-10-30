# Hypotheses ledger

Up to two new hypotheses every day (Flash-triage winners), tested on a
rolling window, scored honestly. Breadth is deliberate, but every
candidate clears the viability screen (methodology §1) before triage:
range widely among ideas that could plausibly be profitable, and let
the screen plus the verdict bar do the killing.
Any market counts — sports, awards, weather, Fed, crypto, anything Kalshi lists.

## Rules

1. **Mechanism first.** Every hypothesis states *why* the pattern would exist
   (who is mispricing, what friction causes it). No vibes-only hypotheses.
2. **Falsifiable.** Each has a metric, a window, and a sample size that would
   change our minds. "Tennis feels off" is not a hypothesis.
3. **Forward by default.** Kalshi serves no historical intraday prices, so
   movement hypotheses test forward (days/weeks each). Cross-sectional
   hypotheses (mispricing across markets *right now*) can test immediately.
4. **One verdict each.** CONFIRMED / REJECTED / INCONCLUSIVE — with the numbers.
   A rejected hypothesis is a win; it cost us measurement, not money.
5. **No hypothesis trades real money.** Paper only until the ledger earns it.
6. **Upcoming-anchored.** Every hypothesis names its next scheduled catalyst
   within roughly 1–4 weeks (a match, a meeting, a release, a data print, a
   festival). The test window starts at a date on the calendar, not "sometime."
   If there is no upcoming event to test against, it is not today's hypothesis.
7. **Stale is administrative — superseded 2026-10-29 by rule 11.**
   The old 10-day STALLED / 21-day STALE passive path is retired: a test
   never sits in limbo waiting on a calendar. A collecting test stays
   TESTING to its hard window; a broken test goes BLOCKED with a
   fix-or-kill deadline under rule 11.
8. **No waiting room (2026-10-28, Vinny).** There is no "graduate into
   TESTING" step. A Flash-triage winner enters TESTING in the same run
   that triages it, and the first read is attempted in that same run.
   If the first read cannot be collected, the entry records the failure
   and the reason and stays TESTING with a blocker flag — it does not
   sit in a staging status. The only honest non-TESTING states before
   a verdict are QUEUED (test window opens on a named future date,
   with a named read owner and a confirmation deadline — H-041, Nov 18
   minutes, owner 2h watch, confirm by Nov 17) and BLOCKED (a data
   source the test needs is unavailable, with a kill date after which
   it goes STALE). PROPOSED hid both cases plus a third: zombies whose
   window had already blown (H-025, window Oct 20-22, still PROPOSED
   on Oct 28 "pending redesign" — moved to STALE in this edit).
   A one-day promotion lag on a 1-7 day test window is not
   bookkeeping, it is a lost observation, and on decision-day or
   game-day windows it can be the whole test.
9. **Viable or dead at drafting (2026-10-21).** Every candidate carries
   Counterparty (who pays us and why they persist), Why-it-survives (our
   structural angle vs an efficient market), and Economics (expected edge
   vs fees + spread, capacity). The market is efficient until proven
   otherwise: an apparent dislocation is presumed to be our model error
   until the design can separate the two. Candidates that can't fill in
   all three lines die at drafting — noted in the daily report, never
   triaged, never recycled. See methodology §1.


10. **Hard windows (2026-10-29, Vinny).** Every TESTING entry carries a
    hard window end date in its Status line, plus a verdict bar and a
    sample size in its Test. At window close, the next run MUST give a
    verdict (CONFIRMED / REJECTED / INCONCLUSIVE) or move the entry to
    STALE, with a learnings.md entry — no exceptions, no silent
    extensions. A new window needs a named new end date, not a
    continuation. A future proposal without a hard window end date,
    a verdict bar, and a sample size does not enter TESTING; it stays
    a pitch, not a test. QUEUED and BLOCKED entries already carry
    confirmation and kill dates under rule 8, enforced the same way:
    past the date, they move to STALE or get a verdict, they do not
    linger.


11. **No limbo: fix-or-kill (2026-10-29, Vinny).** STALLED as a passive
    flag is retired. Every missed read is classified the same run:
    NULL (expected — no tournament that day, completeness gate failed,
    book thin that day) stays TESTING with a one-line note and its
    hard window unchanged; BROKEN (source down, quota at zero, script
    crash, market not found, benchmark dead) goes BLOCKED the same
    run, with a diagnosis, a proposed solution, a named owner, and a
    fix-or-kill deadline of at most 3 days (benchmark fallbacks stay
    stricter at 48 hours). If the fix needs Vinny — an API key, a
    signup, an account action — the job asks him that same run with
    the exact action and time estimate, and the test stays BLOCKED
    only as "waiting on Vinny: <action>" with a kill date: its hard
    window, or 7 days after the ask, whichever is earlier. At the
    deadline there are only two outcomes: FIXED (back to TESTING,
    clock resets) or UNFIXABLE (thrown away as INCONCLUSIVE if it
    ran but cannot be scored, or STALE if its window is gone), with
    a writeoff memo logging the exhaustion check: market_find.py on
    a fresh index plus naming variants plus sibling venue, primary
    source plus named fallback both tried, alternative read time
    and leg definition tried, script error fixed and rerun (a crash
    is a bug, not data absence), catalyst date verified. A test
    is never "in limbo": it is collecting, it is being fixed with
    a deadline, or it is thrown away.


12. **Bias for action, autonomous inputs, supporting sources (2026-10-29, Vinny).** If the red-team is clean and the numeric gates pass, even if borderline (small n, one gate marginal), ARM probationary — do not hold for more evidence. Hold only if the red-team is EXIT or flags are unresolved, or a gate fails mechanically. This replaces the old "ambiguous calls stay PAPER" default for clean-red-team cases; T-014 is still blocked because its red-team was EXIT, not clean. Senate model inputs are autonomous: expand senate_model.py to consume polling, ratings, fundraising, or spending sources without Vinny's permission, and tell him only if an external API, key, or account action is needed. Supporting sources that feed a current TESTING hypothesis or LIVE-ARMED thesis are always eligible, bypass the 2/day proposal limit and the PROPOSED cap of 5, and are added immediately; the 2/day limit applies only to unique new exploration directions, which should be the basis for new hypotheses after. If a supporting source needs Vinny, name the exact action and time estimate that same run. Nov 4 deadline stands, no extension assumed.

## Format

### H-NNN — title
- **Proposed:** YYYY-MM-DD
- **Status:** TESTING / QUEUED / BLOCKED / CONFIRMED / REJECTED / INCONCLUSIVE / STALE
  (PROPOSED retired 2026-10-28: see rule 8 — a triage winner enters
  TESTING the same run, it does not wait a day to graduate into it.)
- **Market(s):** series tickers
- **Hypothesis:** one sharp sentence.
- **Mechanism:** why this pattern would exist.
- **Test:** metric, window, sample size, data source, credit cost if any.
- **Result:** numbers when available.
- **Verdict:** ...

---

### H-001 — Tennis underdogs shorten into match time
- **Proposed:** 2026-10-01
- **Status:** BLOCKED (2026-10-29 — fix-or-kill, no limbo: fix tennis_clv.py quota-error crash by Oct 30, quota resets Nov 1, kill Nov 4 if no new snapshot or <2h bucket still empty; owner hypothesis job)
- **Market(s):** KXATPMATCH, KXWTAMATCH
- **Hypothesis:** Kalshi tour-level underdogs systematically shorten (their YES
  price rises) in the final 2 hours before a match relative to book consensus.
- **Mechanism:** recreational money chases longshots late; Kalshi's retail-heavy
  book absorbs it while sharper books hold the line.
- **Test:** tennis_clv.py snapshots every 2h; compare dev_c (consensus minus
  Kalshi mid) at >4h vs <2h before commence, per underdog leg. Need ~30
  underdog-leg snapshots. ~3 Odds API credits/snapshot while tournaments active.
- **Result:** 2026-10-02: 16 legs total in tennis_snapshots.jsonl (one snapshot,
  2026-10-01), of which 4 underdog legs (consensus < 0.40); mean |dev| 1.22c,
  max 2.5c. Need ~30 underdog-leg snapshots for a verdict — still thin.
  Snapshots continue every 2h via thesis-watch cron; China Open finals
  ~Oct 4-5 should add match volume.
  2026-10-03: still 16 legs from that single 2026-10-01 snapshot — no new
  snapshots since, so the 2h collection looks stalled. Still far below the
  ~30 underdog-leg bar. Flagged for the cron owner.
  2026-10-04: still exactly 16 rows, file untouched since 2026-10-01 23:04
  (3 days). tennis_clv.py collection is stalled; clv_snapshots.jsonl for NFL
  is still being written every 2h by the same cron, so the tennis leg of the
  collection is specifically broken. Escalated to cron owner — the China
  Open semis/finals (Oct 5–6) would otherwise feed this test.
  2026-10-05: collection recovered — 33 rows across 2 snapshots (16 on
  10-01, 17 on 10-04; the 10-04 run came from another owner, not this cron).
  11 underdog legs (consensus < 0.40); 10 of 11 have positive dev_c, mean
  +1.42c — Kalshi underdog mids sit ~1.4c BELOW book consensus, the opposite
  direction of the hypothesis (predicted underdogs shorten). All snapshots
  are >2.9h pre-match except one post-commence row; no <2h pre-match data
  yet, still far below the ~30-leg bar. Today's tennis_clv.py failed 6/6
  attempts (Odds API RemoteDisconnected/IncompleteRead flakiness), so no new
  rows today. Shanghai Masters R1 (17 matches Oct 7) should add volume.
  2026-10-06: 47 rows across 3 snapshots (10-01: 16, 10-04: 17, 10-06: 14 —
  today's tennis_clv.py run worked, 1 credit, by this cron). 16 underdog
  legs (consensus < 0.40); mean dev_c +1.17c, 88% positive — Kalshi
  underdog mids still sit BELOW book consensus, opposite of the
  hypothesis direction (predicted underdogs shorten). Only 1 underdog
  leg <2h pre-match (11 are >4h); still far below the ~30-leg bar and
  essentially no <2h data. Shanghai main draw starts Oct 7 — volume
  should build through the week.
  2026-10-07: 63 rows across 4 snapshots (10-01: 16, 10-04: 17, 10-06: 14,
  10-07: 16 — today's tennis_clv.py run worked, 1 credit). 22 underdog
  legs (consensus < 0.40); mean dev_c +1.05c, 91% positive — Kalshi
  underdog mids still sit BELOW book consensus, opposite of the
  hypothesis direction. Only 1 underdog leg <2h pre-match (17 are >4h);
  still below the ~30-leg bar. Shanghai R1 Oct 8–9 (30 matches per
  Odds API) should add volume.
  2026-10-08: 79 rows across 5 snapshots (+16 today; tennis_clv.py run
  worked, 1 credit). 27 underdog legs (consensus < 0.40); mean dev_c
  +1.06c, 93% positive — Kalshi underdog mids still sit BELOW book
  consensus, opposite of the hypothesis direction. Only 1 underdog leg
  <2h pre-match (22 are >4h); 27/30 legs — near the bar but still
  essentially no <2h data. Shanghai R2 Oct 9–10 should add volume.
  2026-10-09: 95 rows across 6 snapshots (+16 today, 1 credit). 33
  underdog legs — the ~30-leg count bar is now met — mean dev_c +1.13c,
  31/33 positive, still opposite of the hypothesis direction. But 0
  underdog legs are <2h pre-match (28 >4h, 1 post-commence), and the test
  is specifically a >4h-vs-<2h comparison, so no verdict is reachable yet.
  Shanghai R2 Oct 10–11 should add volume; the once-daily snapshot needs
  to catch some <2h windows.
  2026-10-10: 111 rows across 7 snapshots (+16 today, 1 credit). 38
  underdog legs (consensus < 0.40); mean dev_c +1.15c, 36/38 positive —
  Kalshi underdog mids still sit BELOW book consensus, opposite of the
  hypothesis direction. The count bar is met but the timing bar is empty:
  0 underdog legs <2h pre-match (4 in 2–4h, 33 >4h, 1 post-commence), so
  no verdict is reachable. Structural note: the once-daily ~8:48am PT
  snapshot runs at ~11:48pm Shanghai time and almost never catches the
  <2h window (Shanghai matches run ~9pm–4am PT); <2h data needs an
  evening-PT snapshot (1 extra Odds API credit/day). Shanghai R3 Oct 11
  should add volume. Stays TESTING.
  2026-10-11: 127 rows across 8 snapshots (+16 today, 1 credit). 43
  underdog legs (consensus_p < 0.40); mean dev_c +1.15c, 41/43 positive —
  still the opposite direction. Timing buckets still empty where it
  matters: 0 <2h, 4 in 2–4h, 38 >4h, 1 post-commence. Shanghai R4
  Oct 12 + Wuhan Open R1 Oct 12–13 add volume, but the <2h window
  still needs an evening-PT read (flagged again for the watch owner).
  Stays TESTING.
  2026-10-12: 141 rows across 9 snapshots (+14 today, 1 credit; this
  cron's run). 47 underdog legs (consensus_p < 0.40); mean dev_c
  +1.20c, 45/47 positive — still the opposite direction of the
  hypothesis. Timing buckets: 0 <2h, 4 in 2–4h, 42 >4h, 1 post-commence
  — the once-daily ~8:48am PT snapshot still can't catch the <2h window
  (flagged a third time for the watch owner; needs an evening-PT read,
  1 extra credit/day). Shanghai R4 today + Wuhan R1 Oct 12–13 keep
  volume up; Shanghai final Oct 18. Stays TESTING.
  2026-10-13: 155 rows across 10 snapshots (+14 today, 1 credit; this
  cron's run). 54 underdog legs (consensus_p < 0.40); mean dev_c
  +1.17c, 51/54 positive — still the opposite direction of the
  hypothesis. Timing buckets: 0 <2h, 4 in 2–4h, 49 >4h, 1 post-commence
  — the once-daily ~8:46am PT snapshot still can't catch the <2h window
  (flagged a fourth time for the watch owner; needs an evening-PT read,
  1 extra credit/day). Shanghai QFs Oct 14–15 + Wuhan R1/R2 Oct 14 keep
  volume up; Shanghai final Oct 18. Stays TESTING.
  2026-10-14: 167 rows across 11 snapshots (+12 today, 1 credit; this
  cron's run). 57 underdog legs (consensus_p < 0.40); mean dev_c
  +1.16c, 54/57 positive — still the opposite direction of the
  hypothesis. Timing buckets: 0 <2h, 4 in 2–4h, 52 >4h, 1 post-commence
  — the once-daily ~8:46am PT snapshot still can't catch the <2h window
  (flagged a fifth time for the watch owner; needs an evening-PT read,
  1 extra credit/day). Shanghai QFs Oct 14–15 + Wuhan R1/R2 Oct 15 keep
  volume up; Shanghai final Oct 18. Stays TESTING.
  2026-10-15: 177 rows across 12 snapshots (+10 today, 1 credit; this
  cron's run). 60 underdog legs (consensus_p < 0.40); mean dev_c
  +1.13c, 95% positive — still the opposite direction of the
  hypothesis. Timing buckets: 0 <2h, 4 in 2–4h, 55 >4h, 1 post-commence
  — the once-daily ~8:46am PT snapshot still can't catch the <2h window
  (flagged a sixth time for the watch owner; needs an evening-PT read,
  1 extra credit/day). Shanghai QFs Oct 15–16 (Zverev beat de Minaur
  6-4 6-4 today; SFs Zverev vs Davidovich Fokina; Jódar vs Ruud,
  Medvedev vs Paul tomorrow) + Wuhan R2 Oct 15–16 keep volume up;
  Shanghai final Oct 18. Stays TESTING.
  2026-10-16: 185 rows across 13 snapshots (+8 today, 1 credit; this
  cron's run). 63 underdog legs (consensus_p < 0.40); mean dev_c
  +1.13c, 60/63 positive — still the opposite direction of the
  hypothesis. Timing buckets (per-snapshot): 0 <2h, 4 in 2–4h, 58 >4h,
  1 post-commence — the once-daily ~8:46am PT snapshot still can't
  catch the <2h window (flagged a seventh time for the watch owner;
  needs an evening-PT read, 1 extra credit/day). Shanghai SFs Oct 17
  (Zverev vs Davidovich Fokina 08:30Z, Medvedev vs Jodar 11:00Z) +
  Wuhan SFs Oct 17 (Ostapenko vs Kartal, Chwalinska vs Swiatek);
  Shanghai final Oct 18, Wuhan final ~Oct 19. Stays TESTING.
  2026-10-18: 205 rows across 15 snapshots (+16 today, 1 credit; this
  cron's run). 67 underdog legs (consensus_p < 0.40); mean dev_c
  +1.12c, 63/67 positive — still the opposite direction of the
  hypothesis. Timing buckets: 0 <2h, 4 in 2–4h, 62 >4h, 1 post-commence
  — the once-daily ~8:46am PT snapshot still can't catch the <2h window
  (flagged a ninth time; needs an evening-PT read). Today's 16 rows are
  the Shanghai final (16.7–18.7h out) + Wuhan SFs (12–14h out). Volume
  continues: WTA Ningbo Open R1 starts Oct 19 (12 matches in today's
  Odds API /events pull) + ATP Almaty. Stays TESTING.
  2026-10-19: NO NEW SNAPSHOT — today's tennis_clv.py run crashed:
  the Odds API free-tier quota is EXHAUSTED (500/500 used,
  x-requests-remaining: 0 as of this morning; the /odds call returned
  a quota-error string and the script died with TypeError on
  string-indices instead of failing loud). Tennis collection (and all
  paid pulls) pauses until the monthly quota resets. Standing data:
  205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c,
  63/67 positive — still opposite of the hypothesis direction; the
  <2h bucket remains empty (needs the evening-PT read the watch
  owner was flagged about 9 times). Shanghai final played Oct 18
  (Davidovich Fokina d. Jodar 1-6 7-6(5) 6-4); Wuhan final played
  Oct 18 (Chwalinska d. Kartal 2-6 6-4 6-2) — both tournaments done.
  Volume continues via WTA Ningbo R1 (starts Oct 20, 10 matches in
  today's /events pull) + ATP Almaty once quota returns. Last new
  data Oct 18 (day 1) — not STALLED. Stays TESTING.
  2026-10-20: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked
  (the /odds call returns a quota-error string; the script dies with
  TypeError on string-indices, same as Oct 19 — it does not fail
  loud). Standing data: 205 rows / 15 snapshots, 67 underdog legs,
  mean dev_c +1.12c, 63/67 positive — still opposite of the
  hypothesis direction; the <2h bucket remains empty (needs the
  evening-PT read the watch owner was flagged about 9 times).
  Last new data Oct 18 (day 2) — not STALLED. Stays TESTING.
  2026-10-21: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked
  (Odds API 0 remaining, 500/500 used; the /odds call returns a
  quota-error string and the script dies with TypeError on
  string-indices, same as Oct 19–20 — it does not fail loud).
  Standing data: 205 rows / 15 snapshots, 67 underdog legs,
  mean dev_c +1.12c, 63/67 positive — still opposite of the
  hypothesis direction; the <2h bucket remains empty (needs the
  evening-PT read the watch owner was flagged about 9 times).
  Last new data Oct 18 (day 3) — not STALLED. Stays TESTING.
  2026-10-22: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked (Odds API 0 remaining; the /odds call returns a quota-error string and the script dies with TypeError on string-indices, same as Oct 19–21 — it does not fail loud). Standing data: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c, 63/67 positive — still opposite of the hypothesis direction; the <2h bucket remains empty. Last new data Oct 18 (day 4) — not STALLED. Stays TESTING.
  2026-10-23: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked (Odds API 0 remaining; the /odds call returns a quota-error string and the script dies with TypeError on string-indices, same as Oct 19–22 — it does not fail loud). Standing data: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c, 63/67 positive — still opposite of the hypothesis direction; the <2h bucket remains empty (needs the evening-PT read the watch owner was flagged about 9 times). Ningbo QFs today (Bouzkova vs Fernandez, Shnaider vs Rybakina per today's /events pull) + ATP Almaty once quota returns. Last new data Oct 18 (day 5) — not STALLED. Stays TESTING.
  2026-10-24: NO NEW SNAPSHOT — tennis_clv.py still quota-blocked (same TypeError on the quota-error string, 6th blocked day). Standing data unchanged: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c — still opposite of the hypothesis direction; the <2h bucket remains empty. Ningbo final tomorrow (Fernandez vs Rybakina, Oct 25 09:00Z per today's /events pull) is the last tournament volume before the event ends; the test still needs quota + an evening-PT read. Last new data Oct 18 (day 6) — not STALLED. Stays TESTING.
  2026-10-25: NO NEW SNAPSHOT — tennis_clv.py ran (0 credits spent) but found no Odds API events matching Kalshi players: the Ningbo final (Fernandez vs Rybakina, 09:00Z today) is played, so no upcoming tournament volume remains in the pull. Standing data unchanged: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c — still opposite of the hypothesis direction; the <2h bucket remains empty. Last new data Oct 18 (day 7) — not STALLED. Stays TESTING.
  2026-10-26: NO NEW SNAPSHOT — tennis_clv.py crashed again on the Odds API quota-error string (TypeError on string-indices, same as Oct 19–24); the quota is still 0 remaining / 500 used (verified via the API usage headers today). Vienna (ATP) R1 + Basel R1 start today and Tokyo (WTA) R1 starts Oct 27, so fresh tournament volume exists but cannot be captured until the monthly quota resets. Standing data unchanged: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c — still opposite of the hypothesis direction; the <2h bucket remains empty. Last new data Oct 18 (day 8) — not STALLED (10-day rule; flags Oct 28). Stays TESTING.
  2026-10-27: NO NEW SNAPSHOT — tennis_clv.py crashed again on the Odds API quota-error string (TypeError on string-indices, same as Oct 19–26); quota still 0 remaining / 500 used (verified via usage headers today). Fresh tournament volume exists but is uncapturable: Vienna R1 (Alcaraz vs Khachanov, Zverev, Medvedev) + Basel R1 played Oct 27, Tokyo WTA R1 starts Oct 28 (Paolini vs Osaka, Fernandez, Rybakina per today's /events pull). Standing data unchanged: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c — still opposite of the hypothesis direction; the <2h bucket remains empty. Last new data Oct 18 (day 9) — not STALLED (10-day rule; flags Oct 28). Stays TESTING.
  2026-10-28: NO NEW SNAPSHOT — tennis_clv.py crashed again on the Odds API quota-error string (TypeError on string-indices); quota still 0 remaining / 500 used (verified via usage headers today). Fresh tournament volume exists but is uncapturable: Vienna R2 today (Tiafoe vs Musetti, de Minaur vs Tien), Basel R2 (Djokovic vs Humbert, Fritz vs Hijikata), Tokyo R1 Oct 29 (Mertens vs Fernandez, Pohankova vs Osaka) per today's /events pull. Standing data unchanged: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c — still opposite of the hypothesis direction; the <2h bucket remains empty. Last new data Oct 18 (day 10) — FLAGGED STALLED per the 10-day rule. Stays TESTING.
  2026-10-29: NO NEW SNAPSHOT — tennis_clv.py crashed again on the Odds API quota-error string (TypeError); quota still 0 remaining / 500 used. Last new data Oct 18; day 11 with no new data; remains STALLED (flagged Oct 28). Standing data: 205 rows / 15 snapshots, 67 underdog legs, mean dev_c +1.12c, <2h bucket still empty.
2026-10-29 (fix-or-kill, rule 11): STALLED flag retired. This is BROKEN, not slow: tennis_clv.py crashes on the Odds API quota-error string (TypeError, same since Oct 19) AND quota is 0. Fix tasks: (1) fix the crash to fail loud on a quota-error string, by Oct 30, owner hypothesis job; (2) verify quota reset live Nov 1; (3) capture a snapshot Nov 1-4 including an evening-PT read for the <2h bucket. Kill Nov 4: if no new snapshot or <2h bucket still empty, throw away as INCONCLUSIVE with a writeoff memo. No Vinny action needed for this fix.
- **Verdict:** pending.

### H-002 — Books and Kalshi diverge more in-play than pre-game
- **Proposed:** 2026-10-01
- **Status:** INCONCLUSIVE
- **Market(s):** KXNFLGAME
- **Hypothesis:** |Kalshi mid minus book consensus| is larger during NFL games
  than in the hours before kickoff.
- **Mechanism:** different update latencies; books suspend around big plays;
  Kalshi market makers go stale mid-game.
- **Test:** clv_tracker.py live mode on PIT@CLE 2026-10-01 (5-min snapshots
  17:10–20:30 PT, ~40 credits); live_report compares pre-kickoff vs in-play
  divergence distributions.
- **Result:** no clv_live.jsonl exists — the Oct 1 live capture (PIT@CLE,
  17:10–20:30 PT) produced no in-play data, so the intended game window is
  missed. Retargeting the same design to a Week 5 live window (Sun Oct 4 /
  Mon Oct 5 game); needs a live-run owner.
  2026-10-03: still no clv_live.jsonl. The Week 5 window is tomorrow (Oct 4);
  without a live-run owner it will miss again.
  2026-10-03 (game 1 — Miami@Clemson CFB, KXNCAAFGAME-26OCT03MIACLEM):
  31 leg-snapshots (18 pre-kickoff, 13 in-play; loop survived a mid-run VM
  restart, 12 pregame rows saved + loop relaunched). Pre: mean|dev| 1.59c,
  max 1.6c, 0% >=3c. In-play: mean|dev| 1.64c, max 4.1c, 15% >=3c — the
  >=3c share is ONE late-game timestamp (01:55Z, MIA 93/94 vs 3-book
  consensus 89.4%, 1c spread, executable on both sides but only 3 books
  quoting). Excl. that ts: in-play n=11, mean 1.19c, max 2.6c, 0% >=3c.
  Nothing >=6c all game. In-play capture is lossy: suspensions + odds-API
  IncompleteReads left only ~11 clean in-play rows from ~4h of trying.
  2026-10-04: no new live data — clv_live.jsonl still 31 rows, last row
  2026-10-04T02:15Z (game 1 only). Next window: Week 5 Sunday games
  (kickoffs 10am PT today); still needs a live-run owner.
  2026-10-05: still 31 rows — no live capture ran for the Week 5 Sunday
  slate; the window passed without a live-run owner. Next window: MNF
  ATL@NO tonight 5:15pm PT (kickoff 2026-10-06 00:15Z). Still needs 3+
  games; stays TESTING.
  2026-10-06: still 31 rows — no live capture ran for MNF ATL@NO either;
  second missed window in a row, still no live-run owner. Next windows:
  TNF TB@DAL Oct 8 5:15pm PT, SNF BAL@ATL Oct 11 5:20pm PT. Still needs
  3+ games; stays TESTING.
  2026-10-07: still 31 rows — no live capture owner. Next window: TNF
  TB@DAL tomorrow Oct 8 5:15pm PT, then SNF BAL@ATL Oct 11. Last new
  data Oct 3–4 (day 4) — not STALLED yet, but three straight windows
  will have passed without a live-run owner if TNF is missed too.
  2026-10-08: Vinny approved the TNF capture (~2:40pm PT). Launching clv_tracker.py live --league nfl --game TBDAL (26OCT08TBDAL, both legs validated on Kalshi; Odds API has TB@DAL commence 00:15Z with 9 books quoting). --start-at 2026-10-09T00:10:00Z --until 2026-10-09T04:00:00Z, --interval 300 (~46 snapshots, ~46 Odds credits). Background session proc_13b29fb14855; results -> results/clv_live.jsonl. Game 2 for H-002.
  2026-10-08: still 31 rows — TNF TB@DAL kicks 5:15pm PT tonight, still
  no live-run owner lined up. Last new data Oct 3–4 (day 5) — not
  STALLED yet (10-day rule). Next windows: TNF tonight, SNF BAL@ATL
  Oct 11. Stays TESTING.
  2026-10-08 (game 2 — TB@DAL TNF, PARTIAL): the planned 5:10pm full-game
  capture never started, so this run covered only 7:53–8:14pm PT (late Q4)
  plus 6 no-op cycles after the game went final ~8:34pm PT. Live loop:
  clv_tracker.py live --game TBDAL --interval 300 --until
  2026-10-09T04:00:00Z -> 14 odds calls (~14 credits), 10 leg-rows /
  5 timestamps into results/clv_live.jsonl (02:53:43–03:13:57Z). In-play
  (loop): n=10 legs, mean|dev| 1.32c, max 3.4c, 10% >=3c (one DAL print,
  -3.35c at 02:53:43Z), 0% >=4c/>=6c; 1c spreads, 5–6 books quoting with
  current updates until ~8:14pm, then books froze (last update 03:16:59Z)
  and Kalshi legs lost bids — no rows after 03:13:57Z, game dropped from
  the odds feed ~8:34pm PT. Clean pregame baseline for TBDAL (162 rows
  from clv_snapshots.jsonl, ts < kickoff): mean|dev| 0.90c, max 2.6c,
  0% >=3c. (live_report raw output n=166 / max 24.7c / 2% >=3c includes 4
  in-play watch rows; cleaned here.) The 2h watch caught two more in-play
  prints outside the loop window: 01:14:49Z (6:14pm PT, Q1): dev 6.47c
  both legs (Kalshi DAL 73.5 vs book-implied 67.0, 6 books, no freshness
  stamp); 03:14:27Z (8:14pm PT, late Q4): dev 24.7c (Kalshi TB 97.5/98
  vs book consensus stuck at 72.8 — Kalshi repriced to near-decided within
  ~30s of the loop's 74.0 read while books lagged/suspended; not a
  tradable quote — stale side, no hedge, demo world). TB won (final
  Kalshi 97.5/2.5). Game 2 read: in-play mean slightly above the tight
  pregame baseline (1.32c vs 0.90c on the loop sample) but n=10 legs over
  5 late-Q4 timestamps is thin; the two big prints are single timestamps
  with unverified book freshness. Nothing >=6c on live quotes.
- **Verdict:** INCONCLUSIVE on games 1–2 (game 2 in-play sample is Q4-only,
  n=10 legs). 2026-10-08: Vinny faded the capture effort — his read is
  that live sports arb is saturated and effort belongs elsewhere (also
  notes the 3-second delay). No SNF capture; measurement stopped per
  his call. The 2h watch keeps its passive CLV snapshots; no more
  dedicated in-play runs.

### H-003 — Festival-to-release drift in awards markets
- **Proposed:** 2026-10-01 (Vinny's example)
- **Status:** BLOCKED (2026-10-29 — fix-or-kill, no limbo: schedule (c)/(d) wide-release reads by Nov 4, or STALE Nov 4; owner hypothesis job)
- **Market(s):** Kalshi Best Picture winner, series **KXOSCARPIC**
  (event KXOSCARPIC-27 = 99th Oscars; 41 open legs as of 2026-10-01.
  Pattern: KXOSCAR+PIC/ACTO/ANIMATED/... found via kalshi.com market page.)
- **Hypothesis:** Best Picture favorites that premiere well at festivals
  systematically shorten between festival debut and wide release, then give
  some back after public release.
- **Mechanism:** critics/industry voters move first on festival buzz; the
  public-release wave brings contrarian/recreational money the other way.
  Two-phase drift, not one.
- **Test:** anchor on the 70th BFI London Film Festival, Oct 7–18 2026.
  Identify awards-contender films premiering there; record their Kalshi
  Best Picture (or relevant category) YES prices at (a) Oct 7 festival open,
  (b) Oct 18 festival close, (c) wide release date, (d) +14d. Two-phase read:
  does buzz shorten them (a)->(b), and does the public-release wave give some
  back (c)->(d)? Need ~8-10 films for a read. Free (Kalshi only).
- **Result:** Baseline captured 2026-10-06 (day before LFF open). Mapping: 14 LFF 2026
  gala films matched to KXOSCARPIC-27 legs (Elsinore-ELS, The Debut-DEB, Ink-INK,
  Behemoth-BEH, Being Heumann-BEI, Club Kid-CLU, Fatherland-FAT, Fjord-FJO,
  I Love Boosters-ILO, Minotaur-MIN, Paper Tiger-PAP, Tender Loving Care-TEN,
  Wild Horse Nine-WIL, Artificial-ART). Pre-festival book: 12/14 legs have no
  YES bid with a 1c ask wall (Debut 1x2, Wild Horse Nine 2x3). Snapshot saved to
  results/h3_lff_mapping.json. 10 LFF galas (The Beloved, La Bola Negra, Bunker,
  Klara and the Sun, A Long Winter, Possible Love, Prima Facie, Ray Gunn,
  Wildwood, Your Mother...) have no Best Picture leg and are out of sample.
  2026-10-22: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 4); not STALLED. Stays TESTING.
  2026-10-29: no change — last data Oct 18; day 11; remains STALLED (administrative; (c)/(d) wide-release reads unscheduled). Tokyo festival runs through Nov 4 (Behemoth/Fjord/Wild Horse Nine in gala — phase-1b note only, phase 1 printed flat).
2026-10-29 (fix-or-kill, rule 11): STALLED flag retired. This is unscheduled work, not a dead source: (c) wide-release and (d) +14d reads have no dates. Fix task: name a wide-release date per mapped film and schedule the (c)/(d) reads by Nov 4, owner hypothesis job. Kill Nov 4: if no dates are scheduled, throw away as STALE with a writeoff memo. No Vinny action needed.
- **Verdict:** 2026-10-06: LFF lineup mapping DONE — the (a)->(b) festival-buzz
  read is live. Next reads: (b) Oct 18 festival close, (c) wide release, (d) +14d.
  2026-10-07: LFF opens today (70th BFI London Film Festival, Oct 7–18).
  The Oct 6 baseline stands as the (a) festival-open read; next read (b)
  Oct 18 festival close.
  2026-10-08: LFF day 2 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 2);
  stays TESTING.
  2026-10-09: LFF day 3 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 3);
  stays TESTING.
  2026-10-10: LFF day 4 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 4);
  stays TESTING.
  2026-10-11: LFF day 5. No new read today — next read (b) Oct 18
  festival close. Last data Oct 6 (day 5); not STALLED (10-day rule).
  Stays TESTING.
  2026-10-12: LFF day 6 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 6);
  not STALLED. Stays TESTING.
  2026-10-13: LFF day 7 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 7);
  not STALLED. Stays TESTING.
  2026-10-14: LFF day 8 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 8);
  not STALLED (10-day rule). Stays TESTING.
  2026-10-15: LFF day 9 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close. Last data Oct 6 (day 9);
  not STALLED (10-day rule; one more day of silence and it flags).
  Stays TESTING.
  2026-10-16: LFF day 10 (festival runs Oct 7–18). No new read today —
  next read (b) Oct 18 festival close, 2 days out. Last data Oct 6
  (day 10) — FLAGGED STALLED per the 10-day rule (no new data in 10
  days). This is administrative, not a data problem: the (b) close
  read is already scheduled Oct 18. Stays TESTING.
  2026-10-17: LFF day 11 of 12 (festival runs Oct 7–18). No new read
  today — the (b) festival-close read fires TOMORROW Oct 18 (this
  cron). Last data Oct 6 (day 11) — remains STALLED (administrative;
  the scheduled read resolves it). Stays TESTING.
  2026-10-18: (b) FESTIVAL-CLOSE READ FIRED — STALLED flag cleared.
  New scanner/h3_close_read.py read all 14 mapped legs
  (results/h3_lff_close.json). CORRECTED READ: the first version of
  this script had an orderbook-indexing bug (read lvls[0], the WORST
  bid, instead of the best — caught by the Argon code review, BLOCKER
  fixed before commit). The true (b) read: 12/14 legs UNCHANGED —
  still no YES bid with the 1c ask wall intact (164k–204k NO-bid size
  at 0.99, e.g. Elsinore). The Debut faded (baseline bid 1/ask 2 →
  now no bid/ask 1); Wild Horse Nine unchanged (bid 2/ask 3). The ONE
  mover: Artificial gained a 1c YES bid (37,780 size; ask 1→2c) —
  the only leg with any festival-window buying interest. Net: the
  (a)→(b) buzz read is essentially FLAT — festival buzz did not
  shorten the gala films' Best Picture legs (13/14 no repricing).
  Direction is against phase 1 of the hypothesis on this sample.
  Next reads: (c) wide release dates, (d) +14d — the give-back phase
  is now moot for 13/14 legs (nothing to give back), but the design
  holds: any post-release drift gets recorded. Stays TESTING.
  2026-10-20: no change — next reads (c) wide release, (d) +14d. Last
  data Oct 18 (day 2); not STALLED. NOTE: three of the 14 mapped films
  (Behemoth, Fjord, Wild Horse Nine) are ALSO in the 39th Tokyo
  festival's gala (Oct 26–Nov 4, verified today) — a natural phase-1b
  follow-up, but phase 1 printed flat at LFF so it stays a note, not a
  new hypothesis (learnings constraint). Stays TESTING.
  2026-10-21: no change — next reads (c) wide release, (d) +14d. Last
  substantive data Oct 18 (day 3); not STALLED. Stays TESTING.
  2026-10-23: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 5); not STALLED. Stays TESTING.
  2026-10-24: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 6); not STALLED. Stays TESTING.
  2026-10-25: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 7); not STALLED. Tokyo festival starts tomorrow Oct 26 (Behemoth/Fjord/Wild Horse Nine in the gala — phase-1b note only). Stays TESTING.
  2026-10-26: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 8); not STALLED. Tokyo festival starts TODAY Oct 26 (Behemoth/Fjord/Wild Horse Nine in the gala — phase-1b note only, phase 1 printed flat). Stays TESTING.
  2026-10-27: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 9); not STALLED. Tokyo festival runs through Nov 4 (Behemoth/Fjord/Wild Horse Nine in the gala — phase-1b note only, phase 1 printed flat). Stays TESTING.
  2026-10-28: no change — next reads (c) wide release, (d) +14d. Last substantive data Oct 18 (day 10) — FLAGGED STALLED per the 10-day rule (administrative: the (c)/(d) reads have no scheduled dates yet, so the flag stands until a wide-release date lands). Tokyo festival runs through Nov 4 (Behemoth/Fjord/Wild Horse Nine in the gala — phase-1b note only, phase 1 printed flat). Stays TESTING.
### H-006 — Divisional underdog premium on Kalshi NFL moneylines
- **Proposed:** 2026-10-03
- **Status:** REJECTED (2026-10-27 — see Verdict)
- **Market(s):** KXNFLGAME
- **Hypothesis:** In NFL divisional games, underdog YES prices on Kalshi sit
  systematically above devigged book consensus; non-divisional games show no
  such premium.
- **Mechanism:** rivalry narratives ("anything can happen in a rivalry") draw
  recreational underdog money into Kalshi's retail-heavy book, while books
  price divisional games off deeper matchup models and hold the line. If the
  bias is rivalry-specific, non-divisional underdogs should not show it —
  that split falsifies it.
- **Test:** anchor NFL Weeks 5–8 (Oct 4–26). Divisional matchups on the
  calendar: Week 5 (Oct 4–5) NE@BUF, KC@LV, ATL@NO; Week 6 (Oct 9–12) CHI@GB,
  HOU@TEN, NYG@WAS. Metric: dev = Kalshi mid − devigged multi-book consensus
  on underdog legs (consensus < 0.5), one reading per leg ~24h before kickoff,
  taken from the running clv_tracker 2h snapshots. Need ≥15 divisional +
  ≥30 non-divisional underdog-leg readings. Predicts mean divisional
  underdog dev exceeds non-divisional by ≥2¢. Free — piggybacks the
  already-running snapshots (zero marginal Odds API credits).
- **Result:** 2026-10-08: promoted to TESTING — collection is passive via
  the running 2h clv_tracker snapshots (zero marginal credits); Week 6
  divisional legs (TB@DAL tonight, CHI@GB / HOU@TEN / NYG@WAS Sunday)
  fall inside the Oct 4–26 window.
  2026-10-09 (interim, latest pre-kickoff reading per leg from
  clv_snapshots.jsonl): 5 divisional underdog legs — mean dev −0.03c,
  median −0.04c; 23 non-divisional underdog legs — mean +0.46c, median
  +0.48c. Gap (div − nondiv) = −0.48c vs the predicted ≥+2c — direction
  is opposite so far, but still far below the ≥15 div / ≥30 nondiv bar
  (Week 6 Sunday divisionals + Weeks 7–8 to come). Note: interim used
  latest pre-kickoff reads; the final verdict should use ~24h-out reads
  per the Test. Stays TESTING.
  2026-10-10: TB@DAL (non-divisional, played Oct 8) now has final
  pre-kickoff reads in the snapshot file. Week 6 divisionals (CHI@GB,
  HOU@TEN, NYG@WAS) kick tomorrow Oct 11; Week 7 divisionals (HOU@JAX,
  NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE) Oct 16–18. Still far below
  the ≥15 div / ≥30 nondiv bar (Oct 9 interim: 5/23); recompute after
  the Week 6 slate. Stays TESTING.
  2026-10-11 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl, Week 6 divisionals kicking today): 9 divisional
  underdog legs — mean dev +0.39c, median +0.70c; 19 non-divisional
  underdog legs — mean +0.33c, median +0.46c. Gap (div − nondiv) =
  +0.06c mean / +0.24c median — direction finally matches the predicted
  divisional premium but is far below the predicted ≥+2c, and still
  below the ≥15 div / ≥30 nondiv bar. Note: interim uses latest
  pre-kickoff reads; the final verdict uses ~24h-out reads per the Test.
  Stays TESTING.
  2026-10-12 (post-Week-6 recompute, latest pre-kickoff read per leg
  from clv_snapshots.jsonl, games kicked off): 5 divisional underdog
  legs — mean dev +0.52c, median +0.74c; 21 non-divisional underdog
  legs — mean +0.30c, median +0.46c. Gap (div − nondiv) = +0.22c mean /
  +0.28c median — direction matches the predicted divisional premium
  but is still far below the predicted ≥+2c, and still below the ≥15
  div / ≥30 nondiv bar. Correction: earlier notes said Week 5 games
  coded 26OCT05*; the file's actual codes are 26OCT04NEBUF/26OCT04KCLV
  (used here). Divisional legs present: LV +0.77c, NE +0.87c, ATL
  +0.70c, GB −0.49c, TEN +0.74c. NYG@WAS (Oct 11 divisional) has no rows
  in the tracker — the CLV snapshot file doesn't cover every Kalshi
  game, so the final verdict leans on the Oct 18 divisionals being
  covered (HOU@JAX, NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE per the
  live Odds API /events feed). Note: interim uses latest pre-kickoff
  reads; the final verdict uses ~24h-out reads per the Test. Stays
  TESTING.
  2026-10-13 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl): 10 divisional underdog legs — mean dev +0.69c,
  median +0.76c; 29 non-divisional underdog legs — mean +0.31c, median
  +0.43c. Gap (div − nondiv) = +0.38c mean — direction matches the
  predicted divisional premium but is still far below the predicted ≥+2c,
  and still below the ≥15 div / ≥30 nondiv bar. Divisional legs: LV
  +0.77c, NE +0.87c, ATL +0.70c, GB −0.49c, TEN +0.74c (Oct 4–11 games),
  ARI +0.83c, CLE +0.38c, LAC +0.55c, NYJ +1.17c, TEN +1.37c (Oct 18
  games, reads already live). NYG@WAS (Oct 11) and HOU@JAX (Oct 18)
  have no rows in the tracker. Note: interim uses latest pre-kickoff
  reads; the final verdict uses ~24h-out reads per the Test. Stays
  TESTING.
  2026-10-14 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl; full game-code split this time — all games
  matched): 10 divisional underdog legs — mean dev +0.64c, median
  +0.77c; 29 non-divisional underdog legs — mean +0.20c, median
  +0.31c. Gap (div − nondiv) = +0.44c mean / +0.46c median — direction
  still matches the predicted divisional premium but remains far below
  the predicted ≥+2c, and still below the ≥15 div / ≥30 nondiv bar.
  Big reads: ARI +2.06c, NYJ +1.43c (Oct 18 divisionals), CLE −1.20c
  (Oct 18 divisional, against). TNF Oct 15 SEA@DEN + MNF Oct 19 WAS@SF
  still to come in the window (through Oct 26). Note: interim uses
  latest pre-kickoff reads; the final verdict uses ~24h-out reads per
  the Test. Stays TESTING.
  2026-10-15 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl; leg-level dedup verified this run — the Oct 14
  numbers stand): 10 divisional underdog legs — mean dev +0.78c, median
  +0.76c; 29 non-divisional underdog legs — mean +0.23c, median
  +0.32c. Gap (div − nondiv) = +0.55c mean / +0.43c median — direction
  still matches the predicted divisional premium but remains far below
  the predicted ≥+2c, and still below the ≥15 div / ≥30 nondiv bar.
  Big reads: ARI +2.14c, NYJ +1.36c (Oct 18 divisionals). TNF tonight
  SEA@DEN (non-divisional, 26OCT15SEADEN in the tracker) + the Oct 18–19
  slate (NYJ@NE, TEN@IND, LAC@KC, ARI@LAR, BAL@CLE covered; HOU@JAX
  London has no tracker rows) + MNF Oct 19 WAS@SF in the window
  (through Oct 26). Note: interim uses latest pre-kickoff reads; the
  final verdict uses ~24h-out reads per the Test. Stays TESTING.
  2026-10-16 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl): 9 divisional underdog legs — mean dev +0.81c,
  median +0.77c; 31 non-divisional underdog legs — mean +0.24c, median
  +0.41c. Gap (div − nondiv) = +0.57c mean / +0.36c median — direction
  still matches the predicted divisional premium but remains far below
  the predicted ≥+2c, and still below the ≥15 div / ≥30 nondiv bar.
  Note: the Oct 18 BAL@CLE underdog (CLE) leg flipped to consensus
  ≥0.5 in the latest read and dropped out of the underdog set; Oct 18
  divisional reads are live and moving 2 days out (ARI +2.07c,
  NYJ +1.23c). TNF Oct 15 SEA@DEN (non-divisional) now final. Oct 18–19
  slate + MNF Oct 19 WAS@SF + TNF Oct 22 NE@CHI in the window
  (through Oct 26). Note: interim uses latest pre-kickoff reads; the
  final verdict uses ~24h-out reads per the Test. Stays TESTING.
  2026-10-18 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl; Oct 18 10am-PT games' final pre-kickoff reads):
  10 divisional underdog legs — mean dev +0.69c, median +0.77c; 31
  non-divisional underdog legs — mean +0.28c, median +0.41c. Gap
  (div − nondiv) = +0.41c mean / +0.36c median — direction still
  matches the predicted divisional premium but remains far below the
  predicted ≥+2c, and still below the ≥15 div / ≥30 nondiv bar.
  CORRECTION: the Oct 17 note coded TNF Oct 22 NE@CHI as divisional —
  it is not (NE = AFC East, CHI = NFC North); removed from the
  divisional set (its −0.35c read moves to non-div). Today's
  divisional set: NE +0.87c, LV +0.77c, ATL +0.70c, TEN +0.74c
  (Oct 4–11 games), ARI +1.54c, TEN +0.98c, LAC +0.81c, NYJ +0.49c,
  CLE +0.45c (Oct 18 games). NYG@WAS (Oct 11) and HOU@JAX (Oct 18
  London) have no tracker rows. Oct 18 slate kicks 10am PT today
  (HOU@JAX kicked 6:30am PT — post-kickoff, excluded from pre-kickoff
  reads); MNF Oct 19 WAS@SF + TNF Oct 22 NE@CHI still in the window
  (through Oct 26). Note: interim uses latest pre-kickoff reads; the
  final verdict uses ~24h-out reads per the Test. Stays TESTING.
  2026-10-19 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl; full game-code split re-derived today with
  mixed 2/3-letter team codes): 14 divisional underdog legs — mean
  dev +0.17c, median +0.59c; 37 non-divisional underdog legs — mean
  +0.14c, median +0.31c. Gap (div − nondiv) = +0.03c mean — the
  divisional premium has essentially VANISHED (was +0.41c yesterday),
  far below the predicted ≥+2c. CORRECTION: the Oct 25 slate coding
  counted CLE@TEN and NYG@HOU as divisional — both are cross-division
  (AFC North vs AFC South; NFC East vs AFC South); removed (their
  −1.82c/−1.41c reads move to non-div). Oct 25 divisionals now:
  CIN@BAL, TB@CAR, GB@DET, MIA@NYJ (reads live, 6 days out).
  Divisional sample bar: 14/15 (one short; no more divisional games
  list in the window after Oct 25). S-008 consumed here: the largest
  |dev| print in the file (MIN −3.52c, 26OCT11MINNO peak pre-kickoff
  print, snapshot Oct 6 05:15Z) now has a news driver — "Vikings LG
  Jackson likely out for season, LT Darrisaw has concussion"
  (ESPN, 8.6h before the snapshot): Kalshi's MIN leg had priced the
  gutted Vikings O-line 3.52c more severely than the multi-book
  consensus at that timestamp (62-row attribution dataset in
  results/s8_espn_attribution.jsonl via the new
  scanner/s8_espn_attribution.py, peak-print selection per the Argon
  review; S-008 promoted ACTIVE on this).
  Note: interim uses latest pre-kickoff reads; the final verdict
  uses ~24h-out reads per the Test after the window closes Oct 26.
  Stays TESTING.
  2026-10-19: no interim recompute (quota-blocked day for paid pulls,
  but H-006 is free — oversight, recompute resumes Oct 20).
  2026-10-20 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl): 11 divisional underdog legs — mean dev
  +0.45c, median +0.70c; 40 non-divisional underdog legs — mean
  +0.07c, median +0.23c. Gap (div − nondiv) = +0.38c mean /
  +0.47c median — direction matches the predicted divisional
  premium but remains far below the predicted ≥+2c, and still
  below the ≥15 div / ≥30 nondiv bar (div sample slipped 14→11 as
  Oct 25 legs repriced out of the underdog set). Divisional legs:
  TEN +0.98c, MIA +0.91c, LV +0.77c, ARI +0.77c, TEN +0.74c,
  ATL +0.70c, NYJ +0.49c, LAC +0.46c, CLE +0.45c, GB −0.49c,
  CIN −0.81c. Oct 25 divisionals (CIN@BAL, TB@CAR, GB@DET,
  MIA@NYJ) + MNF Oct 26 KC@SEA close the window Oct 26; verdict
  after. Note: interim uses latest pre-kickoff reads; the final
  verdict uses ~24h-out reads per the Test. Stays TESTING.
  2026-10-21 (interim, latest pre-kickoff read per leg from
  clv_snapshots.jsonl; game-code split re-derived with the 7-char
  date prefix — the 6-char parse silently put every game in
  non-div): 14 divisional underdog legs — mean dev +0.17c, median
  +0.59c; 41 non-divisional underdog legs — mean +0.07c, median
  +0.14c. Gap (div − nondiv) = +0.11c mean — direction matches
  the predicted divisional premium but remains far below the
  predicted ≥+2c; div sample 14/15 (one short of the bar).
  Divisional legs range −2.91c (CIN) to +0.98c (TEN). DATA FREEZE
  WARNING: clv_snapshots.jsonl's last row is 2026-10-18T23:18Z —
  the 2h watch's NFL snapshots are quota-blocked too (Odds API 0
  remaining), so the Oct 25 slate and MNF Oct 26 reads only land
  if the quota resets before Oct 24–25; otherwise the verdict uses
  the frozen Oct 18 panel. Note: interim uses latest pre-kickoff
  reads; the final verdict uses ~24h-out reads per the Test after
  the window closes Oct 26. Stays TESTING.
  2026-10-22: DATA FREEZE continues — clv_snapshots.jsonl's last row is still 2026-10-18T23:18Z (Odds API 0 remaining, quota-blocked). The Oct 25 slate and MNF Oct 26 reads only land if quota resets before Oct 24–25; otherwise the verdict uses the frozen Oct 18 panel (Oct 21 interim: 14 divisional legs, gap +0.11c mean, far below the ≥+2c bar). Window closes Oct 26; verdict after. Last new data Oct 18 (day 4) — not STALLED. Stays TESTING.
  2026-10-23: DATA FREEZE continues — clv_snapshots.jsonl's last row is still 2026-10-18T23:18Z (Odds API 0 remaining, quota-blocked). The Oct 25 slate (13 games per today's /events pull, incl. 4 divisionals CIN@BAL, TB@CAR, GB@DET, MIA@NYJ) and MNF Oct 26 KC@SEA reads only land if quota resets before Oct 24–25; otherwise the verdict uses the frozen Oct 18 panel (Oct 21 interim: 14 divisional legs, gap +0.11c mean, far below the ≥+2c bar). Window closes Oct 26; verdict after. Last new data Oct 18 (day 5) — not STALLED. Stays TESTING.
  2026-10-24: DATA FREEZE continues — clv_snapshots.jsonl's last row is still 2026-10-18T23:18Z (Odds API 0 remaining, quota-blocked). The Oct 25 slate (13 games per today's /events pull, incl. the same 4 divisionals) kicks TOMORROW and MNF Oct 26 KC@SEA closes the window; with no quota reset in sight the verdict will use the frozen Oct 18 panel (Oct 21 interim: 14 divisional legs, gap +0.11c mean, far below the ≥+2c bar). Window closes Oct 26; verdict after. Last new data Oct 18 (day 6) — not STALLED. Stays TESTING.
  2026-10-25: DATA FREEZE continues — clv_snapshots.jsonl's last row is still 2026-10-18T23:18Z (Odds API 0 remaining, quota-blocked). The Oct 25 slate kicks TODAY (13 games, incl. the 4 divisionals CIN@BAL, TB@CAR, GB@DET, MIA@NYJ) and MNF Oct 26 KC@SEA closes the window tomorrow; with no quota reset the verdict uses the frozen Oct 18 panel (Oct 21 interim: 14 divisional legs, gap +0.11c mean, far below the ≥+2c bar). Verdict in tomorrow's run. Last new data Oct 18 (day 7) — not STALLED. Stays TESTING.
  2026-10-26: DATA FREEZE continues — clv_snapshots.jsonl's last row is still 2026-10-18T23:18Z (Odds API 0 remaining, verified via usage headers today). CORRECTION: tonight's MNF is DAL@PHI (divisional, NFC East), NOT KC@SEA — KC@SEA was the Sunday-night game Oct 25 (SEA won 20-3); the prior notes' MNF anchor was wrong. The window closes tonight; with no quota reset the verdict uses the frozen Oct 18 panel (Oct 21 interim: 14 divisional legs, gap +0.11c mean, far below the ≥+2c bar). Verdict in tomorrow's run. Last new data Oct 18 (day 8) — not STALLED. Stays TESTING.
  2026-10-27 (VERDICT — window closed Oct 26; frozen Oct 18 panel, recomputed from clv_snapshots.jsonl this run): SIGN-CONVENTION CORRECTION — the file's dev_c column is consensus-minus-Kalshi, the opposite of this hypothesis's dev (Kalshi-minus-consensus); all prior interim notes quoted file dev_c, so their signs flip under the Test definition, but the gap is sign-robust. Recompute (dev = kalshi_mid − consensus_p×100, underdog legs only): latest pre-kickoff reads — 17 divisional legs mean −0.13c, 34 non-divisional mean −0.16c, gap +0.03c; ~24h-out reads — gap −0.15c; games-kicked-by-Oct-18 subset only (13 div / 25 nondiv) — gap −0.06c. All three cuts sit an order of magnitude below the predicted ≥+2c divisional premium, and the divisional mean itself is NEGATIVE (Kalshi divisional underdogs sit BELOW consensus, the opposite of the predicted premium). Sample bars met (≥15 div / ≥30 nondiv on the full panel). The MNF DAL@PHI result (DAL 38-21, Oct 26) closes the window; no new reads can land (quota 0).
- **Verdict:** REJECTED 2026-10-27 — no divisional underdog premium on Kalshi NFL moneylines: the divisional-vs-non-divisional gap is +0.03c (latest reads) / −0.15c (~24h-out) / −0.06c (kicked-by-Oct-18 subset) vs the predicted ≥+2c, and divisional underdogs sit below consensus, not above it. The rivalry-narrative story is dead on this sample; the file dev_c sign convention (consensus-minus-Kalshi) is corrected in the verdict note for future reads.

### H-004 — Daily weather ladders overprice warmth
- **Proposed:** 2026-10-01
- **Status:** TESTING (hard window: collection to Nov 3, 2026, verdict by Nov 4, 2026)
- **Market(s):** KXHIGHNY (and other KXHIGH* city dailies)
- **Hypothesis:** the full ladder of 1-day high-temp buckets prices ~2°F warmer
  than the NWS forecast implies.
- **Mechanism:** observed 2026-10-01: whole KXHIGHNY ladder sat ~2°F warmer
  than NWS; retail anchors on "feels like" / yesterday's temp, not the forecast
  distribution.
- **Test:** each morning, record NWS forecast high vs the probability-weighted
  mean of the Kalshi ladder; track the bias across ~14 days x several cities.
  Free (Kalshi + NWS).
- **Result:** 2026-10-20 (day-1, via the new h4_weather_read.py, this cron;
  argon-reviewed over 5 rounds — fixed worst-bid-style indexing traps:
  NWS coords now the SETTLEMENT stations (Central Park/Midway/LAX, not
  city centers), tail centers from leg titles, a completeness gate (>= 4
  truly-two-sided legs, <= 1 empty leg, 0.85 <= total_prob <= 1.35), wing
  zero-bid tails priced at 0 mass, interior holes abort the city):
  CHI bias +2.18°F (NWS Midway 67°F vs Kalshi mean 69.18°F; 4 two-sided,
  2 wing zero-bids, total 0.98) — in the predicted warm direction.
  NYC and LAX failed the completeness gate (3 and 2 truly-two-sided
  legs — thin morning books; honest error rows, no fabricated means).
  REVIEW LESSON: the first run used downtown-Chicago coords and printed
  +3.68°F — the Midway correction cut it nearly in half (lake-breeze
  artifact); the NWS grid box must match the settlement station.
  S-002 now consumed by this hypothesis (21-day clock reset ~Nov 10).
  Stays TESTING.
  2026-10-21 (day-2, via h4_weather_read.py, this cron): NYC bias
  −0.75°F (AGAINST the predicted warm direction), CHI +0.97°F (in
  the predicted direction, below the ~2°F bar); LAX failed the
  completeness gate (3 two-sided, 3 zero-bid — honest error row, no
  fabricated mean). Panel (n=3 city-days): mixed signs, too thin for
  a verdict. Stays TESTING.
  2026-10-22 (day-3, via h4_weather_read.py, this cron): CHI bias +1.26°F (in the predicted warm direction, below the ~2°F bar), LAX +4.10°F (in the predicted direction, well above the bar); NYC failed the completeness gate (3 two-sided — honest error row, no fabricated mean). Panel (n=5 city-days): day-1 CHI +2.18; day-2 NYC −0.75, CHI +0.97; day-3 CHI +1.26, LAX +4.10 — mixed signs, mostly warm, too thin for a verdict. Stays TESTING.
  2026-10-23 (day-4, via h4_weather_read.py, this cron): NYC bias +0.61°F (in the predicted warm direction, below the ~2°F bar), CHI −1.41°F (AGAINST the predicted direction); LAX failed the completeness gate (honest error row, no fabricated mean). Panel (n=7 city-days): +2.18, −0.75, +0.97, +1.26, +4.10, +0.61, −1.41 — mixed signs, mostly warm, too thin for a verdict. Stays TESTING.
  2026-10-24 (day-5, via h4_weather_read.py, this cron): NYC bias +0.67°F (in the predicted warm direction, below the ~2°F bar), LAX +2.81°F (in the predicted direction, above the bar); CHI failed the completeness gate (3 two-sided — honest error row, no fabricated mean). Panel (n=9 city-days): +2.18, −0.75, +0.97, +1.26, +4.10, +0.61, −1.41, +0.67, +2.81 — mean +1.16°F, mixed signs, mostly warm, too thin for a verdict. Stays TESTING.
  2026-10-25 (day-6, via h4_weather_read.py, this cron): NYC bias −0.75°F (AGAINST the predicted warm direction), CHI +1.02°F (in the predicted direction, below the ~2°F bar), LAX +4.20°F (in the predicted direction, well above the bar) — all three cities passed the completeness gate today. Panel (n=12 city-days): mean +1.24°F, mixed signs, mostly warm, too thin for a verdict. Stays TESTING.
  2026-10-26 (day-7, via h4_weather_read.py, this cron): NYC bias −0.12°F (AGAINST the predicted warm direction), LAX +4.67°F (in the predicted direction, well above the bar); CHI failed the completeness gate (3 two-sided — honest error row, no fabricated mean). Panel (n=14 city-days): mean +1.39°F, mixed signs, mostly warm, too thin for a verdict. Stays TESTING.
  2026-10-27 (day-8, via h4_weather_read.py, this cron): CHI bias +1.84°F (in the predicted warm direction, below the ~2°F bar), LAX +2.41°F (in the predicted direction, above the bar); NYC failed the completeness gate (2 two-sided — honest error row, no fabricated mean). Panel (n=16 city-days): mean +1.48°F, mixed signs, mostly warm, too thin for a verdict. Stays TESTING.
  2026-10-28 (day-9, via h4_weather_read.py, this cron): CHI bias +1.93°F (in the predicted warm direction, below the ~2°F bar), LAX +2.27°F (in the predicted direction, above the bar); NYC failed the completeness gate (3 two-sided — honest error row, no fabricated mean). Panel (n=18 city-days): mean +1.55°F, mixed signs, mostly warm, too thin for a verdict. NOTE (S-030 backfill, today): on completed panel days Oct 20–27 the ladder's mean BEAT the NWS forecast against ASOS actuals (MAE 0.78F vs 1.94F, n=16) — see H-046, which tests this forward; if it confirms, the warmth bias is forecast error, not market error. Stays TESTING.
  2026-10-29 (day-10, via h4_weather_read.py, this cron): LAX bias +2.37°F only (NWS 70, Kalshi mean 72.37, 5 two-sided legs). NYC completeness gate failed (3 two-sided). CHI aborted (leg KXHIGHCHI-26OCT29-B68.5 fetch-error HTTPError). Panel now n=19 city-days, mean +1.59°F, mixed signs, too thin for a verdict. Stays TESTING.
- **Verdict:** —

### H-005 — September CPI ladder overprices the high tail
- **Proposed:** 2026-10-02
- **Status:** REJECTED (2026-10-14)
- **Market(s):** KXCPI (event KXCPI-26SEP; 14 active threshold legs T-0.4…T0.9,
  verified 2026-10-02; Kalshi summary bid/ask fields are blank — read the
  order-book endpoint, not the summary)
- **Hypothesis:** high-tail threshold legs (monthly CPI well above consensus)
  trade at a systematic premium to the distribution implied by the ladder's
  interior legs.
- **Mechanism:** retail buyers overpay small-probability lottery tickets on
  inflation scares; market makers shade tail asks up and harvest the premium.
  If the bias is pure lottery preference, low tails overprice too; if it's
  inflation-fear, only the high tail does — that split falsifies.
- **Test:** anchor Sept CPI print, Oct 14 8:30am ET (BLS confirmed). Daily
  ~9am PT Oct 2–13: read the order book for all 14 legs, fit a normal CDF to
  interior legs (25th–75th percentile of the fitted distribution), compute
  residual = observed mid − fitted value on tail legs outside the IQR.
  Metric: mean residual on high-tail vs low-tail legs, ~12 days × ~3-4 tail
  legs each. Predicts positive high-tail residual. Free (Kalshi only).
- **Result:** —
  2026-10-14 (VERDICT DAY — Sept CPI printed 0.59% m/m, 3.7% y/y
  via BLS API CUUR0000SA0): 7 pre-print reads (Oct 7–13): high-tail
  mean residual −0.40c (n=11 leg-days, 3+/8−), low-tail mean −1.21c
  (n=20, 4+/16−) — BOTH tails trade BELOW the interior-implied normal
  CDF, the opposite of the predicted high-tail lottery premium. The
  print itself landed ABOVE the Oct 13 fit-implied mu (0.59 vs 0.52):
  the book underpriced the outcome, so no tail-overpricing story could
  hold. Caveat stands: thin book all week (4–6/14 two-sided), fits noisy.
- **Verdict:** REJECTED 2026-10-14 — no high-tail premium found across
  7 days of pre-print reads; residuals lean negative on both tails.
  2026-10-07: decision point reached — collection started via
  hypothesis_reads.py --h5 (raw book in results/h5_cpi_book.jsonl, fits in
  results/h5_cpi_residuals.jsonl). Day 1: only 6/14 legs two-sided;
  normal-CDF fit mu=0.50 sigma=0.10 (thin book, unstable fit). High-tail
  residuals +1.63c/+0.22c; low-tail −2.37c/−1.22c/+0.37c — no read yet.
  Window narrowed to Oct 7–13 per the 10-05 note.
  2026-10-08 (day 2, via hypothesis_reads.py --h5): 6/14 legs two-sided;
  normal-CDF fit mu=0.510 sigma=0.100 (thin book, unstable fit). High-tail
  residuals +2.09c/−1.37c; low-tail −2.40c/−1.71c/+0.07c — mixed signs,
  no premium read yet. Window Oct 7–13; stays TESTING.
  2026-10-09 (day 3, via hypothesis_reads.py --h5): 6/14 legs two-sided;
  normal-CDF fit mu=0.490 sigma=0.100 (thin book, unstable fit). High-tail
  residuals −0.07c/−0.29c; low-tail −2.31c/−1.63c/+2.91c — still mixed
  signs, no high-tail premium read. Window Oct 7–13; stays TESTING.
  2026-10-10 (day 4, via hypothesis_reads.py --h5): 5/14 legs two-sided;
  normal-CDF fit mu=0.520 sigma=0.090 (thin book, unstable fit). High-tail
  residuals −0.20c; low-tail −1.98c/−1.77c/+0.62c — mixed signs, no
  high-tail premium read. Window Oct 7–13; print Oct 14 8:30am ET. Note:
  the book is consistently 5–6/14 two-sided, so fits stay noisy — the
  verdict will lean on the residual direction across days, not any single
  fit. Stays TESTING.
  2026-10-11 (day 5, via hypothesis_reads.py --h5): 6/14 legs two-sided;
  normal-CDF fit mu=0.520 sigma=0.090 (thin book, unstable fit).
  High-tail residuals −2.70c/−0.78c; low-tail −1.48c/−1.77c/−0.88c —
  mixed signs across all 5 days, no high-tail premium read. Window
  Oct 7–13; print Oct 14 8:30am ET. Stays TESTING.
  2026-10-12 (day 6, via hypothesis_reads.py --h5): 5/14 legs two-sided;
  normal-CDF fit mu=0.510 sigma=0.080 (thin book, unstable fit).
  High-tail residuals −0.53c; low-tail −1.49c/−2.07c/−1.04c — mixed
  signs across all 6 days, no high-tail premium read. Print Oct 14
  8:30am ET (BLS confirmed again today); final pre-print reads Oct 13.
  Verdict after the print. Stays TESTING.
  2026-10-13 (day 7, final pre-print read via hypothesis_reads.py
  --h5): 4/14 legs two-sided; normal-CDF fit mu=0.520 sigma=0.080
  (thin book, unstable fit). High-tail residual −2.37c; low-tail
  −2.20c/−1.82c — mixed signs across all 7 days, no high-tail premium
  read. Print Oct 14 8:30am ET (BLS confirmed). Verdict in the Oct 14
  run. Stays TESTING.

### H-007 — Primetime attention: standalone-window NFL games track book consensus tighter than Sunday-slate games
- **Proposed:** 2026-10-04
- **Status:** REJECTED
- **Market(s):** KXNFLGAME
- **Hypothesis:** Kalshi NFL moneyline mids sit closer to devigged book
  consensus in standalone/primetime windows (SNF, MNF) than in the crowded
  Sunday 10am-PT slate.
- **Mechanism:** market-maker attention and volume concentrate in standalone
  windows; in the 10am slate quoting effort is split across 9 simultaneous
  games, leaving Kalshi mids staler relative to consensus. Falsification: if
  books are equally sharper in primetime on both venues, the Kalshi-vs-book
  gap should not move — a flat result kills the Kalshi-side attention story.
- **Test:** anchor NFL Week 5: 10am-PT slate (9 games, Oct 4 17:00Z) vs
  primetime standalones SNF DET@CAR (Oct 4 5:20pm PT) and MNF ATL@NO
  (Oct 5 5:15pm PT). Metric: median |dev| = |Kalshi mid − devigged
  multi-book consensus| per leg, using the latest pre-kickoff reading per
  leg from the running clv_tracker 2h snapshots. Predicts primetime legs
  track consensus tighter by ≥1¢. Sample: 18 slate legs vs 4 primetime legs.
  Free — piggybacks the already-running 2h snapshots (zero marginal
  Odds API credits). Completes after MNF kickoff Oct 5.
- **Result:** 2026-10-05 (pre-MNF partial, latest pre-kickoff reading per leg
  from clv_snapshots.jsonl): 10am slate, 14 legs over 7 games (TENBAL, GBTB,
  LARPHI, DALHOU, NYJCHI, NEBUF, ARINYG) — median |dev| 0.43c. SNF DET@CAR
  (2 legs) — median |dev| 0.06c. Gap 0.37c, well under the predicted >=1c,
  and the primetime sample is tiny so far. JAX@CIN had no Kalshi market in
  the tracker, so the slate read is 7 games, not 8. Full verdict after MNF.
  2026-10-06 (FINAL — Week 5 window closed after MNF ATL@NO; latest
  pre-kickoff reading per leg from clv_snapshots.jsonl): 10am-PT slate,
  14 legs over 7 games — median |dev| 0.435c. Primetime, 4 legs
  (SNF DET@CAR: |dev| 0.06c both legs; MNF ATL@NO: |dev| 0.70c both
  legs) — median |dev| 0.38c. Gap = 0.05c, far below the predicted >=1c.
  Kalshi tracks book consensus essentially identically in standalone
  and slate windows (both sub-half-cent medians); the attention story
  is dead on this sample.
- **Verdict:** REJECTED — primetime legs track consensus no tighter than
  Sunday-slate legs (0.05c gap vs >=1c predicted). A rejected hypothesis
  is a win; it cost measurement, not money.

---

### H-008 — CPI-week attention tightens the October CPI ladder
- **Proposed:** 2026-10-05
- **Status:** REJECTED (2026-10-14)
- **Market(s):** KXCPI (event KXCPI-26OCT; 12 open threshold legs T1.0…T0.0,
  verified 2026-10-05 via the Kalshi API)
- **Hypothesis:** the October CPI ladder's order-book spreads run
  systematically tighter in the three days around the September CPI print
  than in a normal week.
- **Mechanism:** attention concentrates market-maker quoting around known
  data prints; in CPI week traders reprice October on September's print, so
  more eyeballs and fresher quotes on the 26OCT ladder. If spreads don't
  move, the attention story is wrong and quoting is purely structural —
  that flat result falsifies it.
- **Test:** anchor September CPI print, Wed Oct 14 8:30am ET (BLS confirmed).
  Baseline window Oct 6–8 (Tue–Thu, ordinary days) vs CPI window Oct 12–14
  (Mon–Wed incl. print day). Each morning ~9am PT, read the order book for
  all 12 KXCPI-26OCT legs, record spread = ask − bid per leg. Metric:
  median spread per window, 12 legs × 3 days = 36 leg-days each. Predicts
  CPI-week median spread ≥1c tighter than baseline. Free (Kalshi only);
  baseline collection starts 2026-10-06.
- **Result:** 2026-10-05 (day-0 pre-baseline, morning ~8:50am PT):
  KXCPI-26OCT 12/12 legs two-sided, median spread 3.0c; KXCPI-26SEP
  6/14 legs two-sided, median spread 1.5c. Raw leg rows in
  results/cpi_ladder_spreads.jsonl.
  2026-10-06 (baseline day 1, ~9am PT read by this cron): KXCPI-26OCT
  12/12 legs two-sided, median spread 2.0c (vs 3.0c day-0 Oct 5).
  Baseline continues Oct 7–8; CPI window Oct 12–14.
  2026-10-07 (baseline day 2, ~9am PT read by this cron via
  hypothesis_reads.py --h8): KXCPI-26OCT 12/12 legs two-sided, median
  spread 2.0c (day-0 Oct 5: 3.0c; day-1 Oct 6: 2.0c). Baseline continues
  Oct 8; CPI window Oct 12–14.
  2026-10-08 (baseline day 3, final baseline day, via
  hypothesis_reads.py --h8): KXCPI-26OCT 12/12 legs two-sided, median
  spread 1.0c. Baseline window Oct 6–8 complete: 2.0c / 2.0c / 1.0c
  (day-0 Oct 5: 3.0c). Spreads are tightening DURING the baseline — a
  headwind for the hypothesis (it predicts CPI-week tighter than
  baseline; baseline median is 2.0c). CPI window Oct 12–14 next;
  stays TESTING.
  2026-10-09: no read today per the design (baseline Oct 6–8 vs CPI
  window Oct 12–14; Oct 9–11 are the gap). CPI-window reads resume
  Oct 12. Stays TESTING.
  2026-10-10: no read (gap Oct 9–11 per design). Baseline medians from
  the file: Oct 6 2.0c / Oct 7 1.5c / Oct 8 1.0c — correction: the Oct 7
  ledger note said 2.0c, the file says 1.5c; using file values going
  forward. CPI-window reads resume Oct 12; print Oct 14 8:30am ET.
  Stays TESTING.
  2026-10-11: no read (gap Oct 9–11 per design). CPI-window reads resume
  Oct 12–14; print Oct 14 8:30am ET. Stays TESTING.
  2026-10-12 (CPI-window day 1, ~9am PT via hypothesis_reads.py --h8):
  KXCPI-26OCT 12/12 legs two-sided, median spread 1.0c. Baseline
  (file values): Oct 6 2.0c / Oct 7 1.5c / Oct 8 1.0c — the day-1
  CPI-window read equals the final baseline day; the tightening trend
  started inside the baseline, so this is weak evidence for the
  attention story so far. Window continues Oct 13–14; verdict after
  the print. Stays TESTING.
  2026-10-13 (CPI-window day 2, ~9am PT via hypothesis_reads.py --h8):
  KXCPI-26OCT 12/12 legs two-sided, median spread 1.0c — identical to
  the CPI-window day-1 read and the final baseline day (Oct 8). The
  tightening trend started inside the baseline, so the attention story
  is still unsupported. Final CPI-window read tomorrow (print day);
  verdict after the print. Stays TESTING.
  2026-10-14 (VERDICT DAY — CPI-window day 3, print day, ~9am PT via
  hypothesis_reads.py --h8): KXCPI-26OCT 12/12 legs two-sided, median
  spread 1.0c. Full series — baseline (file values): Oct 6 2.0c /
  Oct 7 1.5c / Oct 8 1.0c; CPI window: Oct 12 1.0c / Oct 13 1.0c /
  Oct 14 1.0c. Baseline median 1.5c, CPI-window median 1.0c: a 0.5c
  tightening vs the predicted ≥1c — and the tightening STARTED inside
  the baseline (2.0c → 1.0c before the CPI window opened), so the
  print-driven attention story can't claim it. The October ladder's
  spreads were already at 1.0c four days before the print.
- **Verdict:** REJECTED 2026-10-14 — the predicted ≥1c CPI-week
  tightening did not materialize; spreads were flat at 1.0c from the
  final baseline day through print day.

---

### H-009 — FOMC minutes repricing lag on Kalshi's October decision market
- **Proposed:** 2026-10-06
- **Status:** STALE (2026-10-08 — test window passed with no verdict; see Verdict)
- **Market(s):** KXFEDDECISION (event KXFEDDECISION-26OCT; 5 open legs:
  Hike >25bps / Hike 25bps / Hold / Cut 25bps / Cut >25bps, verified
  2026-10-06 via the Kalshi API)
- **Hypothesis:** Kalshi's October FOMC decision legs take hours to fully
  reprice the September FOMC minutes, while CME FedWatch moves within
  minutes — leaving a measurable Kalshi-vs-FedWatch gap in the first
  hour after release.
- **Mechanism:** Kalshi's retail-heavy book digests minutes text slowly and
  overweights hawkish/dovish soundbites; market makers shade quotes to
  harvest the flow rather than aligning to the professional rates market.
  If Kalshi tracks FedWatch within ~1c by +30min, the lag story dies —
  that flat result falsifies it.
- **Test:** anchor FOMC minutes, Wed Oct 7 2:00pm ET (11:00am PT; Fed
  confirmed). Snapshot KXFEDDECISION-26OCT H25-leg YES mid and CME
  FedWatch October-meeting 25bp-hike probability at +15min, +1h, +4h
  after release, plus next morning 9am PT. Metric: dev = Kalshi-implied
  P(hike 25bp) − FedWatch P(hike 25bp). Predicts |dev| >= 3c at +15min
  with sign matching the minutes tone (hawkish → Kalshi above FedWatch),
  converging to |dev| < 1.5c by next morning. ~25 readings (5 legs x
  5 timestamps; H25 is the primary leg, the others give the tone read).
  Free (Kalshi API + public FedWatch page); needs an intraday read owner
  for Oct 7 11am–3pm PT — the Oct 8 daily run takes the next-morning read.
  If |dev| < 1.5c at every timestamp, REJECT (no lag).
- **Result:** 2026-10-07 t0 baseline (~9:05am PT, pre-release; minutes drop
  11am PT): H25 (hike 25bp) mid 16.5c, H0 (hold) mid 82.5c; tails H26/C25/C26
  ask-only 1c walls, no bid. Leg tickers discovered: KXFEDDECISION-26OCT-H26
  (hike >25bp) / -H25 / -H0 (hold) / -C25 / -C26 (cut >25bp). Rows in
  results/h9_fed_reads.jsonl via hypothesis_reads.py --h9. Intraday
  +15m/+1h/+4h reads still need an owner — flagged in the daily report;
  Oct 8 run takes the next-morning read.
  2026-10-08 (nextday read, ~9am PT via hypothesis_reads.py --h9 nextday):
  H25 mid 16.5c (unchanged from t0), H0 81.5c (t0: 82.5c); tails still
  ask-only 1c walls. FedWatch Oct-28 hike probability 17.7% (Oct 7 settle)
  → 19% (Oct 8, Reuters): dev = Kalshi − FedWatch = −1.2c → −2.5c — no
  lag evidence at the two timestamps we have. The +15m/+1h/+4h intraday
  reads never got an owner, so the core metric is unfillable.
- **Verdict:** STALE 2026-10-08 — the Oct 7 minutes window closed with no
  verdict reachable (intraday read owner never materialized). Revivable
  for the next minutes release (~Nov 18, after the Oct 27–28 meeting);
  the cme-fedwatch package (S-003) now gives us the FedWatch side for free.

### H-010 — Round-thousand kink in daily BTC ladders
- **Proposed:** 2026-10-07
- **Status:** INCONCLUSIVE (2026-10-29 — window closed, thin sample)
- **Market(s):** KXBTCD (daily; e.g. KXBTCD-26OCT0712 "Bitcoin price on Oct 7,
  2026?", 50 threshold legs $100 apart, closes 12pm ET; verified 2026-10-07
  via the Kalshi API)
- **Hypothesis:** the "BTC at or above $X,000" threshold leg trades rich
  versus the smooth distribution implied by its $100-apart neighbors — an
  upward kink in the CDF at round thousands.
- **Mechanism:** retail anchors on round numbers as support ("BTC holds $95k")
  and overpays round-thousand threshold legs; market makers shade those asks
  up and harvest the premium. If the kink is zero or negative, the
  salience story dies — that flat result falsifies it. (Different cut from
  H-005's far-tail lottery test: this is a local CDF kink, not a tail.)
- **Test:** anchor the daily 12pm ET BTC closes; reads start Oct 8 (today's
  event closes 12pm ET = 9am PT, 14 min after this run — too tight). Each
  morning ~8:50am PT, read that day's KXBTCD ladder via
  hypothesis_reads.py --h10 (appends to results/h10_btc_kink.jsonl):
  kink = mid(T_round) − (mid(T_round−100) + mid(T_round+100))/2 on the round
  thousand nearest spot, two-sided legs required. Metric: mean kink over
  ~12 daily reads Oct 8–23. Predicts mean kink ≥ +0.75c. Free (Kalshi only).
  If mean kink ≤ 0 → REJECT.
- **Result:** 2026-10-08 (day 1, via hypothesis_reads.py --h10): round $81k
  leg, kink +8.00c (lo 0.975 / round 0.895 / hi 0.655) — direction matches
  the hypothesis on n=1. Caveats: read ran 13 min before the 12pm ET close;
  legs are struck at X99.99 (script fixed to match thresholds within 50c).
  Row in results/h10_btc_kink.jsonl. Stays TESTING.
  2026-10-09 (day 2): round $83k leg, raw neighbor-kink −14.25c (lo 0.600
  / round 0.175 / hi 0.035). METRIC AMENDMENT: the raw neighbor-kink is
  mechanically negative on a normal CDF above spot (convexity), so it
  biases against the hypothesis by construction. The verdict metric is
  now the residual of the round leg vs a normal-CDF fit to ALL two-sided
  legs (kink_fit_c, added to h10_btc_kink.jsonl going forward; raw kink_c
  kept for reference). Day-2's −14.25c is curvature, not evidence. Also
  fixed fit_normal's mu grid, which capped at 1.2 and would have pegged
  on BTC/YoY scales. Stays TESTING.
  2026-10-10 (day 3, via hypothesis_reads.py --h10): round $83k leg
  (event KXBTCD-26OCT1012); book razor-thin ~12 min before the 12pm ET
  close — only 3 two-sided legs, so kink_fit_c not computable (needs ≥4).
  Raw kink −14.25c is curvature above spot, not evidence. Still awaiting
  the first fit-residual read (day-1/day-2 rows predate the amendment).
  Operational note: the ~8:50am PT read lands ~12 min before close, when
  the book is thinnest; if fits keep failing, move the read earlier or
  run it twice daily. Stays TESTING.
  2026-10-11 (day 4, via hypothesis_reads.py --h10): KXBTCD-26OCT1112
  thin again near $83k — kink_fit_c not computable (needs ≥4 two-sided).
  Same operational note: the ~8:50am PT read lands ~12 min before close
  at the thinnest book; consider moving earlier. Stays TESTING.
  2026-10-12 (day 5, via hypothesis_reads.py --h10): KXBTCD-26OCT1212
  thin again near $83k — kink_fit_c not computable (needs ≥4
  two-sided), fourth thin day in a row. Same operational note: the
  ~8:50am PT read lands ~12 min before the 12pm ET close at the
  thinnest book; move the read earlier or run it twice daily or this
  test starves. Stays TESTING.
  2026-10-13 (day 6, via hypothesis_reads.py --h10): KXBTCD-26OCT1312
  round $83k leg — fit-residual kink −5.22c (raw neighbor-kink +5.50c
  is curvature above spot, not evidence per the 10-09 amendment). First
  computable fit-residual read (days 3–5 too thin); its sign is against
  the hypothesis (predicts ≥ +0.75c), but n=1 fit read forces no
  verdict. Operational note stands: the ~8:50am PT read lands ~12 min
  before the close at the thinnest book; move the read earlier or run
  it twice daily. Stays TESTING.
  2026-10-14 (day 7, via hypothesis_reads.py --h10): KXBTCD-26OCT1412
  thin again near $82k — kink_fit_c not computable (needs ≥4
  two-sided), fifth thin day out of seven. Spot drifted toward $82k;
  still only one computable fit-residual read (−5.22c, day 6, against
  the hypothesis). Operational note stands (now flagged daily since
  10-10): the ~8:50am PT read lands ~12 min before the 12pm ET close
  at the thinnest book; move the read earlier or run it twice daily,
  or the ~12-read sample never materializes. Stays TESTING.
  2026-10-15 (day 8, via hypothesis_reads.py --h10): KXBTCD-26OCT1512
  round $82k leg — fit-residual kink +2.18c (raw neighbor-kink +3.00c,
  curvature above spot). First POSITIVE fit-residual read, in the
  predicted direction (≥+0.75c); fit reads now 2 (−5.22c Oct 13,
  +2.18c today), mean −1.52c — still against the hypothesis and far
  too thin for a verdict. Operational note stands. Stays TESTING.
  2026-10-16 (day 9, via hypothesis_reads.py --h10): KXBTCD-26OCT1612
  thin again near $81k — kink_fit_c not computable (needs ≥4
  two-sided), sixth thin day out of nine. Still only two computable
  fit-residual reads (−5.22c Oct 13, +2.18c Oct 15), mean −1.52c —
  against the hypothesis and far too thin for a verdict. Operational
  note stands. Stays TESTING.
  2026-10-18 (day 11, via hypothesis_reads.py --h10): KXBTCD-26OCT1812
  round $81k leg — fit-residual kink −8.50c (raw neighbor-kink −4.50c,
  curvature above spot). Fit reads now 3 (−5.22c Oct 13, +2.18c Oct 15,
  −8.50c today), mean −3.85c — against the predicted ≥+0.75c and far
  too thin for a verdict. The ~12-read sample will not materialize at
  this thin-book rate without the earlier/twice-daily read fix
  (flagged since 10-10). Stays TESTING.
  2026-10-19 (day 12, via hypothesis_reads.py --h10): KXBTCD-26OCT1912
  round $82k leg — fit-residual kink +10.64c (raw neighbor-kink
  −7.75c, curvature above spot, not evidence per the 10-09
  amendment). Fit reads now 4 (−5.22c Oct 13, +2.18c Oct 15, −8.50c
  Oct 18, +10.64c today), mean −0.23c — still against the predicted
  ≥+0.75c and far too thin for a verdict; the two positive reads
  (+2.18c, +10.64c) are the first in the predicted direction but the
  panel mean stays negative. Operational note stands (flagged since
  10-10). Stays TESTING.
  2026-10-20 (day 13, via hypothesis_reads.py --h10): KXBTCD-26OCT2012
  thin again near $82k — kink_fit_c not computable (needs ≥4
  two-sided), seventh thin day out of thirteen. Still 4 fit reads,
  mean −0.23c — against the predicted ≥+0.75c and far too thin for a
  verdict. Operational note stands. Stays TESTING.
  2026-10-21 (day 14, via hypothesis_reads.py --h10): KXBTCD-26OCT2112
  thin again near $84k — kink_fit_c not computable (needs ≥4
  two-sided), eighth thin day out of fourteen. Still 4 fit reads,
  mean −0.23c — against the predicted ≥+0.75c and far too thin for a
  verdict. Operational note stands (flagged since 10-10). Stays
  TESTING.
  2026-10-22 (day 15, via hypothesis_reads.py --h10): KXBTCD-26OCT2212 thin again near $81k — kink_fit_c not computable (needs ≥4 two-sided), ninth thin day out of fifteen. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-23 (day 16, via hypothesis_reads.py --h10): KXBTCD-26OCT2312 thin again near $81k — kink_fit_c not computable (needs ≥4 two-sided), tenth thin day out of sixteen. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-24 (day 17, via hypothesis_reads.py --h10): KXBTCD-26OCT2412 — no two-sided legs at all, kink_fit_c not computable, eleventh thin day out of seventeen. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-25 (day 18, via hypothesis_reads.py --h10): KXBTCD-26OCT2512 thin again near $80k — kink_fit_c not computable, twelfth thin day out of eighteen. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-26 (day 19, via hypothesis_reads.py --h10): KXBTCD-26OCT2612 thin again near $81k — kink_fit_c not computable, thirteenth thin day out of nineteen. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-27 (day 20, via hypothesis_reads.py --h10): KXBTCD-26OCT2712 thin again near $80k — kink_fit_c not computable, fourteenth thin day out of twenty. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-28 (day 21, via hypothesis_reads.py --h10): KXBTCD-26OCT2812 thin again near $80k — kink_fit_c not computable, fifteenth thin day out of twenty-one. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c and far too thin for a verdict. Operational note stands (flagged since 10-10). Stays TESTING.
  2026-10-29 (day-22, via hypothesis_reads.py --h10): KXBTCD-26OCT2912 thin again near $82,000 — kink_fit_c not computable, sixteenth thin day out of twenty-two. Still 4 fit reads, mean −0.23c — against the predicted ≥+0.75c. Stays TESTING.
2026-10-29 (cleanup, hard-window enforcement): window Oct 8-23 closed, extended to Oct 29, still only 4 fit reads (mean kink -0.23c) against a ~12-read bar, with kink not computable on 16 of 22 days (ladder too thin near spot). The test as operationalized is unworkable on this book; this is not a clean REJECT, because the sample bar was never met and the measurement itself failed on most days.
- **Verdict:** INCONCLUSIVE 2026-10-29 — thin-book kink test unworkable: 4 fit reads, mean -0.23c, 16/22 thin days, window closed. Do not recycle as a kink test without a two-sided-depth gate. Lesson in learnings.md.

### H-011 — Daily BTC ladder overprices at-the-money volatility
- **Proposed:** 2026-10-08
- **Status:** REJECTED (2026-10-29 — window closed, bar met: mean <= 0)
- **Market(s):** KXBTCD (daily; closes 1pm/5pm ET — corrected 2026-10-12, was listed as 12pm)
- **Hypothesis:** the implied daily volatility extracted from the
  at-the-money region of Kalshi's daily BTC ladder systematically exceeds
  trailing realized volatility.
- **Mechanism:** retail overpays near-the-money uncertainty (lottery on the
  size of the daily move); market makers shade ATM legs wide and harvest
  the vol premium. If implied ≤ realized, the shading story dies — that
  flat result falsifies it. (Different cut from H-010's round-number level
  kink: this is about the width of the priced distribution, not a local
  CDF kink.)
- **Test:** anchor the daily 12pm ET BTC closes, Oct 9–23 (~15 closes).
  COLLECTION AMENDMENT 2026-10-09: the ~24h-out ladder (tomorrow's 12pm
  ET event) is not listed yet at the morning cron's 8:46am PT run — it
  appears around/after 12pm ET. So the read cannot piggyback the H-010
  morning read. Revised: one AFTERNOON read per day of tomorrow's 12pm
  ET ladder (~20–24h to close), owned by the 2h thesis watch's afternoon
  cycle via `hypothesis_reads.py --h11` (self-skips if tomorrow's event
  is not listed yet); HANDOFF FLAGGED for the watch owner. Each read:
  fit a normal CDF to two-sided legs within ±$1,500 of the spot proxy →
  implied daily sigma (vol points); trailing 7-day std of daily log
  returns from the Coinbase public spot API (keyless, validated
  2026-10-09: 350 daily candles, trailing 7d vol 1.69 vol pts) → realized
  sigma. Rows in results/h11_btc_vol.jsonl. Metric: mean(implied −
  realized) over ~15 days. Predicts ≥ +0.3 vol points. If ≤ 0 → REJECT.
  Free (Kalshi + Coinbase public API).
  COLLECTION FIX 2026-10-12: the series has NO noon close — KXBTCD events
  close 1pm/5pm ET (tickers KXBTCD-26{MonDD}{HH}), and the old script
  hardcoded a nonexistent "12" close, so every read failed event lookup.
  h11_vol now picks the open event closing 16–30h out (nearest to 24h)
  from the /events endpoint and self-skips when tomorrow's ladder isn't
  listed yet. Implied sigma is scaled to a 24h daily vol via
  sqrt(24/hours_to_close); hours_to_close is recorded per row. The read
  is wired into the 2h thesis watch's 14:12 PT run (afternoon cycle).
- **Result:** 2026-10-14 (first data, via the 2h watch's 14:12 PT
  --h11 runs — this cron does not own collection): 2 rows in
  results/h11_btc_vol.jsonl (Oct 12, Oct 13). Latest: implied_vol_pts
  1.69 vs realized_vol_pts 1.883 → diff −0.194 pts, against the
  predicted ≥+0.3 premium (n=1, no read yet). Collection daily.
  2026-10-15 (promoted to TESTING): 3 rows (Oct 12–14 watch runs):
  implied−realized diffs −0.103 / −0.194 / +0.306 vol pts, mean
  ≈ +0.00 pts — no vol premium read yet (predicts ≥+0.3, n=3).
  Needs ~15 days by Oct 23; the watch's 14:12 PT run owns collection.
  Stays TESTING.
  2026-10-16: still 3 rows (Oct 12–14) — yesterday's 14:12 PT watch
  run self-skipped (tomorrow's KXBTCD ladder not listed yet at
  21:12Z; normal per design, not an error). This cron does not own
  collection. Needs ~15 days by Oct 23. Stays TESTING.
  2026-10-18: 5 rows now (Oct 12, 13, 14, 16, 17 — yesterday's 14:12 PT
  watch run wrote a row: implied 0.986 vs realized 1.483, diff −0.497).
  Diffs −0.103 / −0.193 / +0.306 / −0.634 / −0.497, mean ≈ −0.22
  vol pts — against the predicted ≥+0.3 premium (n=5). Pace is ~5
  rows in 6 days with self-skips; ~15 by Oct 23 is unlikely at this
  cadence. This cron does not own collection. Stays TESTING.
  2026-10-20: still 5 rows (Oct 12, 13, 14, 16, 17) — the watch's
  14:12 PT runs Oct 18–19 wrote nothing new (self-skips on unlisted
  ladders, normal per design). Diffs −0.103 / −0.193 / +0.306 /
  −0.634 / −0.497, mean ≈ −0.22 vol pts — against the predicted
  ≥+0.3 premium (n=5). This cron does not own collection. Stays
  TESTING.
  2026-10-21: still 5 rows (Oct 12, 13, 14, 16, 17) — the watch's
  14:12 PT runs Oct 18–20 wrote nothing new (self-skips on unlisted
  ladders, normal per design). Diffs mean ≈ −0.22 vol pts — against
  the predicted ≥+0.3 premium (n=5). This cron does not own
  collection. Stays TESTING.
  2026-10-22: still 5 rows (Oct 12, 13, 14, 16, 17) — the watch's 14:12 PT runs Oct 18–21 wrote nothing new (self-skips on unlisted ladders, normal per design). Diffs mean ≈ −0.22 vol pts — against the predicted ≥+0.3 premium (n=5). This cron does not own collection. Stays TESTING.
  2026-10-24 (correction + update, from results/h11_btc_vol.jsonl): the Oct 20–22 "still 5 rows" notes were WRONG — the watch DID write rows Oct 18 (diff +0.727), Oct 19 (+0.327), Oct 20 (+0.412), Oct 21 (+0.462), and Oct 23 (−0.835); this cron was reading a stale row count. Panel is now 10 rows (Oct 12, 13, 14, 16, 17, 18, 19, 20, 21, 23): diffs −0.102 / −0.194 / +0.306 / −0.634 / −0.496 / +0.727 / +0.327 / +0.412 / +0.462 / −0.835, mean ≈ −0.00 vol pts — against the predicted ≥+0.3 premium (n=10). The ~15-row target by Oct 23 is missed; collection continues via the watch. This cron does not own collection. Stays TESTING.
  2026-10-25 (from results/h11_btc_vol.jsonl): the watch's Oct 24 14:12 PT run wrote a row (KXBTCD-26OCT2517, implied 1.378 vs realized 1.626, diff −0.248). Panel now 11 rows, mean ≈ −0.03 vol pts — against the predicted ≥+0.3 premium (n=11). The ~15-row target by Oct 23 is missed; collection continues via the watch. This cron does not own collection. Stays TESTING.
  2026-10-26 (from results/h11_btc_vol.jsonl): the watch's Oct 25 14:12 PT run wrote a row (KXBTCD-26OCT2617, implied 1.748 vs realized 1.539, diff +0.209). Panel now 12 rows, mean ≈ −0.01 vol pts — against the predicted ≥+0.3 premium (n=12). The ~15-row target by Oct 23 is missed; collection continues via the watch. This cron does not own collection. Stays TESTING.
  2026-10-27 (from results/h11_btc_vol.jsonl): the watch's Oct 26 14:12 PT run wrote a row (KXBTCD-26OCT2717, implied 1.512 vs realized 1.554, diff −0.042). Panel now 13 rows, mean ≈ −0.01 vol pts — against the predicted ≥+0.3 premium (n=13). The ~15-row target by Oct 23 is missed; collection continues via the watch. This cron does not own collection. Stays TESTING.
  2026-10-28 (from results/h11_btc_vol.jsonl): no new row yet — today's 14:12 PT watch run hasn't happened; the file's last row is still the Oct 26 run (KXBTCD-26OCT2717, diff −0.042). Panel still 13 rows, mean ≈ −0.01 vol pts — against the predicted ≥+0.3 premium (n=13). The ~15-row target by Oct 23 is missed; collection continues via the watch. This cron does not own collection. Stays TESTING.
  2026-10-29 (from results/h11_btc_vol.jsonl): the watch's Oct 28 21:15Z run wrote a row (KXBTCD-26OCT2917, implied 1.485 vs realized 1.395, diff +0.09). Panel now 14 rows, mean ≈ −0.003 vol pts — against the predicted ≥+0.3. Stays TESTING (watch owns collection).
2026-10-29 (cleanup, hard-window enforcement): window Oct 9-23 closed, panel 14 rows (target ~15, missed by 1), mean implied-realized -0.003 vol pts against predicted >= +0.3. By the entry's own bar (mean <= 0 -> REJECT), the vol premium is absent; closing as REJECTED, not extended for one more row, because the mean is essentially zero and the premium gap is 0.3 pts, not a near miss.
- **Verdict:** REJECTED 2026-10-29 — no BTC vol premium: 14 rows, mean -0.003 vol pts vs predicted >= +0.3, window closed Oct 23. Lesson in learnings.md.

---

### H-012 — YoY CPI ladder goes into the print stale
- **Proposed:** 2026-10-09
- **Status:** REJECTED (2026-10-14)
- **Market(s):** KXCPIYOY-26SEP (21 threshold legs T3.0–T5.0, "greater"
  strike; event closes Oct 14 12:29:00Z = 5:29am PT, 1 minute BEFORE the
  8:30am ET print; verified 2026-10-09 via the Kalshi API)
- **Hypothesis:** the YoY ladder's implied September y/y sits ≥0.75c away
  from the printed y/y when it closes, because the YoY book doesn't track
  the monthly ladder / nowcast into the print.
- **Mechanism:** the 21 YoY legs are a separate, thinner book than the 14
  monthly legs (fewer market makers quoting; today's read: 8/21
  two-sided, the rest bid- or ask-only walls); retail flow doesn't
  arbitrage the mechanical m/m↔y/y link, so the YoY book goes into the
  print stale. If it tracks the nowcast-implied y/y within ~0.3c, the lag
  story dies — that tight read falsifies it. (Different cut from H-005's
  pre-print monthly high-tail premium and H-008's spread-attention: this
  is the YoY book's LEVEL into the print, not the monthly ladder.)
- **Test:** anchor the September CPI print, Wed Oct 14 8:30am ET (BLS
  confirmed). This cron owns 4 morning reads Oct 10–13 (~9am PT) via
  hypothesis_reads.py --h12 (results/h12_yoy_reads.jsonl): all 21 YoY
  legs, normal-CDF fit to two-sided mids → implied_yoy_mu, plus the
  Cleveland Fed nowcast m/m for context. Metric: |implied_yoy_mu (Oct 13
  final pre-close read) − printed Sep y/y (looked up in the Oct 14 run)|.
  Predicts ≥ 0.75c (stale). REJECT if ≤ 0.3c; else INCONCLUSIVE.
  Free (Kalshi + nowcast). Baseline read 2026-10-09: 8/21 two-sided,
  implied y/y 3.58, sigma 0.08, nowcast m/m 0.2693 — in line with the
  nowcast-implied ~3.6% so far, no staleness yet.
- **Result:** 2026-10-10 (read 1 of 4, via hypothesis_reads.py --h12):
  6/21 legs two-sided; implied y/y 3.60, sigma 0.08; Cleveland Fed nowcast
  m/m 0.2693 (unchanged). Vs the Oct 9 baseline (8/21, 3.58): still in
  line with the nowcast, no staleness yet. Reads continue Oct 11–13;
  event closes Oct 14 5:29am PT, one minute before the 8:30am ET print.
  Stays TESTING.
  2026-10-11 (read 2 of 4, via hypothesis_reads.py --h12): 6/21 legs
  two-sided; implied y/y 3.59, sigma 0.08; Cleveland Fed nowcast m/m
  0.2693 (unchanged, checked 8:12am PT). Still in line with the nowcast,
  no staleness yet. Reads continue Oct 12–13; closes Oct 14 5:29am PT.
  Stays TESTING.
  2026-10-12 (read 3 of 4, via hypothesis_reads.py --h12): 6/21 legs
  two-sided; implied y/y 3.60, sigma 0.08; Cleveland Fed nowcast m/m
  0.2693 (unchanged, checked ~8:50am PT). Three of four reads land
  3.58–3.60 — in line with the nowcast, no staleness yet. Final read
  Oct 13; event closes Oct 14 5:29am PT, one minute before the 8:30am
  ET print. Stays TESTING.
  2026-10-13 (read 4 of 4, FINAL pre-close read via
  hypothesis_reads.py --h12): 5/21 legs two-sided; implied y/y 3.60,
  sigma 0.08; Cleveland Fed nowcast m/m 0.2693 (unchanged — the nowcast
  has not moved once across the whole Oct 9–13 window). Four reads:
  3.58 / 3.60 / 3.59 / 3.60 — all in line with the nowcast, no staleness
  into the print. Event closes Oct 14 5:29am PT, one minute before the
  8:30am ET print. Verdict in the Oct 14 run: metric = |3.60 − printed
  Sep y/y|; REJECT if ≤0.3c, CONFIRM if ≥0.75c. Stays TESTING.
  2026-10-14 (VERDICT DAY — Sept y/y printed 3.74% via BLS API
  CUUR0000SA0; consensus-tracked news values 3.7%): metric =
  |3.60 − 3.74| = 0.14c, well under the 0.3c REJECT bar. Four of four
  pre-close reads landed 3.58–3.60 against an unmoving nowcast — the
  YoY book priced the nowcast faithfully all week, and the nowcast
  itself was 0.1–0.15c off the print. There was no staleness to find:
  the separate-thinner-book mechanism failed on contact with data.
- **Verdict:** REJECTED 2026-10-14 — the YoY ladder tracked into the
  print within 0.14c of the printed y/y (≤0.3c reject bar).

---

### H-013 — September CPI ladder spreads widen into the print
- **Proposed:** 2026-10-10
- **Status:** REJECTED (2026-10-14)
- **Market(s):** KXCPI (event KXCPI-26SEP; 14 threshold legs T-0.4…T0.9,
  verified 2026-10-02)
- **Hypothesis:** two-sided spreads on the expiring September CPI ladder
  widen in the final 48h before the print versus the Oct 7–11 baseline.
- **Mechanism:** into resolution, market makers face one-sided
  informed-flow risk on an expiring ladder and widen quotes to protect
  themselves; retail attention doesn't tighten this thin book. This is
  the opposite of H-008's October-ladder attention story (makers tighten
  there because that ladder still has four weeks of life) — the split
  between the expiring and live ladders is the falsifiable contrast. If
  September spreads stay flat or tighten into the print, the
  adverse-selection story dies. (Different cut from H-005's September
  tail LEVELS and H-008's October SPREADS: this is the expiring ladder's
  spreads.)
- **Test:** anchor the September CPI print, Wed Oct 14 8:30am ET (BLS
  confirmed). Baseline window Oct 7–11 vs pre-print window Oct 12–13.
  The daily --h5 read (results/h5_cpi_book.jsonl) already captures
  bid/ask on all 14 legs each morning ~9am PT; metric = median spread
  (ask−bid) on two-sided legs per day. Baseline seeded retroactively
  from the file: 1.0c median every day Oct 7–10 (5–6/14 legs two-sided).
  Predicts pre-print median ≥1c wider than baseline (≥2.0c). Sample:
  ~6 legs × 5 baseline days ≈ 30 leg-days vs ~6 × 2 ≈ 12 pre-print
  leg-days; thin-book caveat stands. Free — piggybacks the --h5 reads
  (zero marginal credits). Collection already live; verdict after the
  Oct 14 print.
- **Result:** 2026-10-11 — promoted to TESTING. Baseline complete
  Oct 7–11 (median spread from results/h5_cpi_book.jsonl): 1.0c / 1.0c /
  1.0c / 1.0c / 1.0c (5–6/14 legs two-sided each day) — a flat baseline,
  no pre-print widening yet. Pre-print window Oct 12–13; predicts
  median ≥2.0c there. Stays TESTING.
  2026-10-12 (pre-print day 1, via the --h5 read): median spread 1.0c
  on 5 two-sided legs — identical to the 5-day baseline, no widening
  yet. Pre-print day 2 tomorrow; verdict after the Oct 14 print.
  Stays TESTING.
  2026-10-13 (pre-print day 2, via the --h5 read): median spread 1.0c
  on 4 two-sided legs — identical to the 5-day baseline AND pre-print
  day 1 (1.0c every single day Oct 7–13). Zero widening into the print
  so far, against the hypothesis (predicts ≥2.0c). Verdict after the
  Oct 14 print. Stays TESTING.
  2026-10-14 (VERDICT DAY — Sept CPI printed 0.59% m/m): the expiring
  September ladder never widened. Baseline Oct 7–11: 1.0c median every
  day (5–6/14 two-sided); pre-print Oct 12–13: 1.0c both days (5 and 4
  two-sided legs). Predicted ≥2.0c; observed 1.0c flat across all 7
  days. Market makers kept quotes glued at 1c spreads through an
  expiring ladder into a hot print — the adverse-selection story is
  wrong on this book, or the thin two-sided set (self-selected tight
  quoters) biases the read.
- **Verdict:** REJECTED 2026-10-14 — zero pre-print spread widening on
  the expiring September CPI ladder (1.0c median all 7 days vs ≥2.0c
  predicted).

---

### H-014 — Dead-team legs linger after elimination
- **Proposed:** 2026-10-11
- **Status:** REJECTED (2026-10-29) (collection active since 2026-10-12)
- **Market(s):** KXMLB-26 (World Series winner; 8 legs, Oct 7 baseline in
  results/h10_ws_baseline.jsonl: TB, SD, NYY, MIL, LAD, CWS + 2 others)
- **Hypothesis:** once a team is eliminated from the postseason, its
  KXMLB-26 YES leg keeps a stale bid (≥2c) for 48h+ instead of dropping
  to a no-bid 1c wall.
- **Mechanism:** winner-take-all futures have no repricer after
  elimination — the few market makers pull quotes from dead legs (no
  edge, no flow to harvest) and the thin retail book never marks the
  contract to zero. If makers actually cleaned up, dead legs would sit
  1c/1c with no bid — that flat result falsifies the story.
- **Test:** anchor the LCS — NLCS Oct 11–19 (Dodgers vs Brewers), ALCS
  Oct 12–20 (Guardians vs Rays); World Series starts Oct 23. Daily
  ~9am PT reads Oct 12–24 via hypothesis_reads.py --h14 (results/
  h14_ws_dead.jsonl): YES bid on every KXMLB-26 leg whose team is
  eliminated, elimination date tracked from series results. Metric:
  fraction of eliminated-leg-days with bid ≥2c; ~4-6 eliminated legs ×
  ~10 days. Predicts ≥50% stale; REJECT if ≤20%. Cross-sectional day-1
  read available immediately. Free (Kalshi only).
- **Result:** 2026-10-12 (day 1, via the new --h14, this cron): all 4
  eliminated legs (SD/NYY eliminated Oct 7, ATL Oct 7, CWS Oct 10 —
  elimination dates verified via ESPN/NBC bracket today) have EMPTY
  order books — no bid AND no ask at any price, not even a 1c wall.
  0/4 eliminated-leg-days with bid ≥2c. Direction is against the
  hypothesis (REJECT bar is ≤20%; predicts ≥50% stale): the dead legs
  didn't linger — they were delisted/cleared outright. Watch whether
  any future LCS elimination leaves a stale bid; if LCS losers also
  clear cleanly, this REJECTs hard.
  2026-10-13 (day 2, via hypothesis_reads.py --h14, this cron): no new
  eliminations (NLCS LAD vs MIL and ALCS CLE vs TB ongoing). Live legs:
  MIL 44/45, LAD 20/21, CLE 17/17, TB 16/16. Eliminated legs SD/NYY/ATL
  (Oct 7) + CWS (Oct 10) still have EMPTY order books — no bid AND no
  ask, not even a 1c wall. 0/8 eliminated-leg-days with bid ≥2c —
  still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale).
  Stays TESTING.
  2026-10-14 (day 3, via hypothesis_reads.py --h14, this cron): no new
  eliminations (LCS both series ongoing). Live legs: MIL 43/45,
  LAD 22/22, CLE 14/14, TB 21/21. Eliminated legs SD/NYY/ATL (Oct 7)
  + CWS (Oct 10) still EMPTY order books. 0/12 eliminated-leg-days
  with bid ≥2c — still against the hypothesis (REJECT bar ≤20%;
  predicts ≥50% stale). Stays TESTING.
  2026-10-15 (day 4, via hypothesis_reads.py --h14, this cron): no new
  eliminations — NLCS Game 4 tonight (Brewers lead 3-0 after the 6-2
  Game 3 win; Dodgers on the brink), ALCS 1-1 (Game 3 today 1pm ET,
  moved up for weather). Live legs: MIL 57/58, LAD 7/7, CLE 14/14,
  TB 22/22. Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) still
  EMPTY order books. 0/16 eliminated-leg-days with bid ≥2c — still
  against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale).
  A Brewers win tonight clinches the pennant and eliminates LAD —
  watch for the first real post-clinch dead-leg read tomorrow.
  Stays TESTING.
  2026-10-16 (day 5, via hypothesis_reads.py --h14, this cron):
  Brewers SWEPT the Dodgers 6-4 in NLCS Game 4 last night (Oct 15,
  verified via press) — LAD eliminated, the first REAL post-clinch
  dead-leg read. LAD's leg shows an EMPTY order book this morning (no
  bid, no ask — not even a 1c wall), matching the delisting pattern.
  Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) still EMPTY.
  0/21 eliminated-leg-days with bid ≥2c — still against the
  hypothesis (REJECT bar ≤20%; predicts ≥50% stale). ALCS: CLE leads
  TB 2-1 (Game 3: CLE 3-2 Oct 15); Game 4 tonight 6pm ET, Game 5 Sat
  Oct 17 — the next elimination (TB or CLE) gives the second
  post-clinch read. WS26_ELIM map updated (+LAD 2026-10-15;
  argon-reviewed, no BLOCKERs). Stays TESTING.
  2026-10-18 (day 7, via hypothesis_reads.py --h14, this cron): no new
  eliminations — ALCS Game 4 went to TB 7-3 last night (series tied
  2-2; verified via press). Live legs repriced on the result: TB
  15/15 → 22/22, CLE 20/20 → 13/13, MIL 65/66 → 64/65. Eliminated
  legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) still EMPTY
  order books. 0/31 eliminated-leg-days with bid ≥2c — still against
  the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). ALCS Game 5
  today 5pm ET (Rasmussen vs Messick), G6 Mon Oct 19 / G7* Tue Oct 20
  at TB — the next elimination gives the second post-clinch read,
  earliest tonight. Stays TESTING.
  2026-10-19 (day 8, via hypothesis_reads.py --h14, this cron): no new
  eliminations — ALCS Game 5 went to TB 3-1 last night (Rasmussen 7 IP
  1 ER, Messick chased after 2 IP; verified via press), series TB
  leads 3-2. Live legs repriced on the result: TB 22/22 → 31/32, CLE
  13/13 → 6/7, MIL 65/66 → 63/63. Eliminated legs SD/NYY/ATL
  (Oct 7) + CWS (Oct 10) + LAD (Oct 15) still EMPTY order books.
  0/36 eliminated-leg-days with bid ≥2c — still against the
  hypothesis (REJECT bar ≤20%; predicts ≥50% stale). ALCS Game 6
  TONIGHT 8pm ET at TB — a Rays win clinches the pennant and
  eliminates CLE, giving the second post-clinch dead-leg read
  tomorrow. Stays TESTING.
  2026-10-20 (day 9, via hypothesis_reads.py --h14, this cron):
  RAYS CLINCHED THE AL PENNANT LAST NIGHT — TB d. CLE 7-3 in ALCS
  Game 6 Oct 19 (series 4-2; Freddy Peralta ALCS MVP; verified via
  press). CLE eliminated 2026-10-19 (WS26_ELIM map updated). The
  second post-clinch dead-leg read CONFIRMS the delisting pattern:
  CLE's leg shows an EMPTY order book this morning (no bid, no ask),
  same as LAD after the NLCS sweep. Live legs repriced on the
  clinch: TB 31/32 → 36/37, MIL 63/63 → 62/63. Eliminated legs
  SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19)
  all EMPTY. 0/42 eliminated-leg-days with bid ≥2c — still against
  the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). World
  Series: MIL vs TB, Game 1 Fri Oct 23 at MIL. Stays TESTING.
  2026-10-21 (day 10, via hypothesis_reads.py --h14, this cron):
  no new eliminations (WS starts Friday). Live legs: TB 36/37 (mid
  36.5), MIL 63/64 (mid 63.5). Eliminated legs SD/NYY/ATL (Oct 7) +
  CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books.
  0/49 eliminated-leg-days with bid ≥2c — still against the
  hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 1 Fri
  Oct 23 at MIL. Stays TESTING.
  2026-10-22 (day 11, via hypothesis_reads.py --h14, this cron): no new eliminations (WS starts tomorrow). Live legs: TB 36/36 (mid 36.0), MIL 64/65 (mid 64.5). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/54 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 1 tomorrow Fri Oct 23 at MIL. Stays TESTING.
  2026-10-23 (day 12, via hypothesis_reads.py --h14, this cron): no new eliminations (WS Game 1 TONIGHT 8pm ET at MIL). Live legs: TB 36/36 (mid 36.0), MIL 64/65 (mid 64.5). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/60 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). Stays TESTING.
  2026-10-24 (day 13, via hypothesis_reads.py --h14, this cron): WS Game 1 played last night — MIL beat TB 3-2 (verified via press; MIL leads series 1-0). No elimination (best-of-7). Live legs repriced on the result: MIL 64/65 → 72/73 (mid 72.5), TB 36/36 → 27/28 (mid 27.5). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/66 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 2 TONIGHT 8pm ET at MIL. Stays TESTING.
  2026-10-25 (day 14, via hypothesis_reads.py --h14, this cron): WS Game 2 played last night — MIL beat TB 5-4 (verified via press; MIL leads series 2-0). No elimination (best-of-7). Live legs repriced on the result: MIL 72/73 → 84/84 (mid 84.0), TB 27/28 → 16/16 (mid 16.0). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/72 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 3 tomorrow Mon Oct 26 at TB. Stays TESTING.
  2026-10-26 (day 15, via hypothesis_reads.py --h14, this cron): no game last night; WS Game 3 TONIGHT at TB. Live legs unchanged: MIL 83/84 (mid 83.5), TB 16/17 (mid 16.5). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/78 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). Stays TESTING.
  2026-10-27 (day 16, via hypothesis_reads.py --h14, this cron): WS Game 3 played last night — MIL routed TB 10-1 (verified via press; MIL leads series 3-0). No elimination (best-of-7). Live legs repriced on the result: MIL 83/84 → 96/96 (mid 96.0), TB 16/17 → 4/5 (mid 4.5). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/84 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 4 TONIGHT at TB — a MIL win clinches the title and eliminates TB, giving the third post-clinch dead-leg read tomorrow. Stays TESTING.
  2026-10-28 (day 17, via hypothesis_reads.py --h14, this cron): WS Game 4 played last night — TB beat MIL 4-3 in 12 innings (verified via ESPN scoreboard; MIL leads series 3-1, NOT clinched). No elimination. Live legs repriced on the result: MIL 96/96 → 91/91 (mid 91.0), TB 4/5 → 8/9 (mid 8.5). Eliminated legs SD/NYY/ATL (Oct 7) + CWS (Oct 10) + LAD (Oct 15) + CLE (Oct 19) all EMPTY order books. 0/90 eliminated-leg-days with bid ≥2c — still against the hypothesis (REJECT bar ≤20%; predicts ≥50% stale). WS Game 5 TONIGHT at TB — a MIL win clinches the title and eliminates TB, giving the third post-clinch dead-leg read tomorrow. Stays TESTING.
  2026-10-29 (day-18, via hypothesis_reads.py --h14, this cron): all legs empty, including TB (eliminated Oct 28, WS Game 5) and MIL (settled as champion). Third post-clinch read confirms the delisting pattern. Count 0/97 eliminated-leg-days with bid ≥2c — the ≤20% reject bar is met on 97 leg-days including 3 post-clinch eliminations (LAD/CLE/TB). VERDICT below.
- **Verdict:** REJECTED — 0/97 eliminated-leg-days with bid ≥2c (≤20% reject bar met); dead legs are delisted/cleared outright (empty books, not even a 1c wall), including all three post-clinch eliminations (LAD, CLE, TB). Kalshi cleans up dead futures legs; there is no stale-bid premium to harvest.

### H-015 — Pennant-winner momentum: Kalshi WS legs trade rich vs book outrights after the LCS clinch
- **Proposed:** 2026-10-12
- **Status:** INCONCLUSIVE (2026-10-29 — window closed, n=1) (collection active since 2026-10-16 — NLCS clinch fired the day-after-clinch read)
- **Market(s):** KXMLB-26 (World Series winner)
- **Hypothesis:** the just-crowned pennant winner's KXMLB-26 YES leg
  trades ≥2c rich vs devigged book World Series outrights the morning
  after the LCS clinch, decaying to |dev| < 1c by day 3.
- **Mechanism:** retail recency/momentum money piles into the pennant
  winner on Kalshi's retail-heavy futures book while books price the
  matchup off pitching matchups and rest days; the momentum premium
  fades as Kalshi market makers realign. If Kalshi ≤ books the morning
  after the clinch, the momentum story dies — that flat/negative read
  falsifies it. (Different cut from H-014's dead-leg staleness: this is
  the LIVE legs' level vs books, not eliminated legs' bids.)
- **Test:** anchor the NLCS (Oct 11–19, Dodgers vs Brewers) and ALCS
  (Oct 12–20, Guardians vs Rays) clinches; World Series starts Oct 23
  (dates verified 2026-10-12). The morning after each clinch and 3 days
  later (~9am PT), read the pennant winner's KXMLB-26 YES mid and pull
  devigged book WS outrights via the S-007 path. Metric: dev = Kalshi
  mid − devigged book outrights on the pennant winner's leg; sample 2
  pennant winners × 2 reads = 4 leg-days. Predicts dev ≥ +2c
  day-after-clinch, decaying to |dev| < 1c by day 3. REJECT if
  day-after-clinch dev ≤ 0. ~1 Odds API credit per pull (4 pulls;
  noted in S-007). Consumes S-007 — helps its trial bar.
- **Result:** —
  2026-10-22: STILL QUOTA-BLOCKED (Odds API 0 remaining) — the TB AL day-1 momentum read and the MIL day-3 decay read both wait on the monthly reset. Kalshi side: TB 36/36 (mid 36.0), MIL 64/65 (mid 64.5). The day-1/day-3 timings are blown; the level reads still inform the momentum-decay question when quota returns. Stays TESTING.
  2026-10-23: STILL QUOTA-BLOCKED (Odds API 0 remaining) — the TB AL day-1 momentum read and the MIL day-3 decay read both wait on the monthly reset. Kalshi side: TB 36/36 (mid 36.0), MIL 64/65 (mid 64.5). WS Game 1 TONIGHT 8pm ET at MIL. The day-1/day-3 timings are blown; the level reads still inform the momentum-decay question when quota returns. Last new data Oct 16 (day 7) — not STALLED. Stays TESTING.
  2026-10-24: STILL QUOTA-BLOCKED (Odds API 0 remaining) — the TB AL day-1 momentum read and the MIL day-3 decay read both wait on the monthly reset. Kalshi side after WS Game 1 (MIL 3-2): TB 27/28 (mid 27.5), MIL 72/73 (mid 72.5). WS Game 2 TONIGHT 8pm ET at MIL. The day-1/day-3 timings are blown; the level reads still inform the momentum-decay question when quota returns. Last new data Oct 16 (day 8) — not STALLED. Stays TESTING.
  2026-10-25: STILL QUOTA-BLOCKED (Odds API 0 remaining as of Oct 24; no new pull attempted today) — the TB AL day-1 momentum read and the MIL day-3 decay read both wait on the monthly reset. Kalshi side after WS Game 2 (MIL 5-4, series 2-0): TB 16/16 (mid 16.0), MIL 84/84 (mid 84.0). WS Game 3 tomorrow Mon Oct 26 at TB. The day-1/day-3 timings are blown; the level reads still inform the momentum-decay question when quota returns. Last new data Oct 16 (day 9) — not STALLED. Stays TESTING.
  2026-10-29: series concluded Oct 28 (MIL 4-1) with only the MIL day-1 read collected (+3.65c, Oct 16, in the predicted direction); the TB day-1 and MIL day-3 reads never fired (quota-blocked, timings blown); no further clinches possible. VERDICT below.
- **Verdict:** INCONCLUSIVE — series concluded Oct 28 with only one panel point (MIL day-1, +3.65c, in the predicted direction); the TB day-1 and MIL day-3 reads never fired (quota-blocked). One read cannot confirm or reject a momentum premium; the test is unrepeatable until the next postseason.
  2026-10-15 (clinch watch): NLCS Game 4 tonight — Brewers lead 3-0
  (6-2 Game 3 win Oct 14); a Milwaukee win clinches the pennant and
  fires the day-after-clinch read tomorrow morning (~9am PT) via the
  S-007 path. ALCS 1-1 (Game 3 today 1pm ET). No data yet; stays
  PROPOSED.
  2026-10-16 (day-1 read, promoted to TESTING): Brewers swept the
  Dodgers 6-4 in NLCS Game 4 Oct 15 (verified via press) — clinch
  fired. Kalshi MIL YES mid 65.5c (65/66, this morning's --h14 read)
  vs devigged book WS outrights 61.85c (5 books quoting, decimal devig;
  row in results/s7_ws_clinch_reads.jsonl) → dev +3.65c — in the
  predicted direction (≥+2c day-after-clinch). Cross-venue check via
  the new S-009 dataset (results/s9_pmus_ws_compare.json): PMUS MIL
  mid 65.0c (65/65) vs Kalshi 65.5c (+0.5c) — the two exchanges agree;
  the premium is vs books, not vs PMUS. LESSON: the first pull script
  used American-odds devig on the /odds endpoint's DECIMAL prices and
  printed a nonsense MIL 34.11c — corrected; always check oddsFormat.
  Day-3 decay read (|dev| < 1c?) due Oct 19. ALCS still open (CLE
  leads TB 2-1); an AL clinch fires the second day-1 read.
  2026-10-18 (clinch watch): no AL clinch — ALCS Game 4 went to TB 7-3
  last night (series tied 2-2). Game 5 today 5pm ET, G6 Mon Oct 19,
  G7* Tue Oct 20 (both at TB) — an AL clinch fires the second day-1
  read, earliest tonight. MIL day-1 read stands (dev +3.65c Oct 16, in
  the predicted ≥+2c direction); MIL day-3 decay read (|dev| < 1c?) due
  Oct 19. Stays TESTING.
  2026-10-19: MIL DAY-3 DECAY READ MISSED — the read needs the S-007
  paid WS-outrights pull (~1 Odds API credit) and the free-tier quota
  is EXHAUSTED (500/500 used, 0 remaining as of this morning). The
  decay read will fire on the first day quota returns (or post-reset);
  the test's day-3 timing is blown but the level read still informs
  the momentum-decay question. MIL day-1 read stands (dev +3.65c
  Oct 16, in the predicted ≥+2c direction). ALCS: TB leads CLE 3-2
  after the 3-1 Game 5 win (Rasmussen 7 IP 1 ER); Game 6 TONIGHT 8pm
  ET at TB — a Rays clinch fires the second day-1 read tomorrow
  morning (also quota-blocked until the reset). Stays TESTING.
  2026-10-20: RAYS CLINCHED LAST NIGHT (TB 7-3 in ALCS Game 6 Oct 19,
  verified via press) — the AL day-1 momentum read FIRES TODAY but is
  QUOTA-BLOCKED (Odds API 0 remaining; the S-007 paid WS-outrights
  pull can't run). Kalshi side this morning: TB YES 36/37 (mid
  36.5c). The day-1 dev read fires on the first day quota returns —
  the day-1 timing is blown (clinch was last night) but the level
  still informs the momentum-decay question. MIL day-3 decay read
  still pending quota as well. World Series: MIL vs TB, Game 1 Fri
  Oct 23 at MIL. Stays TESTING.
  2026-10-21: STILL QUOTA-BLOCKED (Odds API 0 remaining, 500/500
  used) — the TB AL day-1 momentum read and the MIL day-3 decay
  read both wait on the monthly reset. Kalshi side: TB 36/37 (mid
  36.5), MIL 63/64 (mid 63.5). The day-1/day-3 timings are blown;
  the level reads still inform the momentum-decay question when
  quota returns. Stays TESTING.
  2026-10-26: STILL QUOTA-BLOCKED (Odds API 0 remaining, verified via usage headers today) — the TB day-1 and MIL day-3 momentum reads still wait on the monthly reset; both timings are blown, and the series is now 2-0 MIL, so the momentum-decay question has moved on to the TB day-1/MIL day-3 levels only as history. Kalshi side today: MIL 83/84 (mid 83.5), TB 16/17 (mid 16.5). WS Game 3 tonight at TB. Stays TESTING.
  2026-10-27: STILL QUOTA-BLOCKED (Odds API 0 remaining, verified via usage headers today) — the TB day-1 and MIL day-3 momentum reads still wait on the monthly reset; both timings are blown, and the series is now 3-0 MIL after last night's 10-1 G3 rout, so the momentum-decay question is history. Kalshi side today: MIL 96/96 (mid 96.0), TB 4/5 (mid 4.5). WS Game 4 tonight at TB (potential clincher). Last new data Oct 16 (day 11) — FLAGGED STALLED per the 10-day rule (no new data in 10 days). Stays TESTING.
  2026-10-28: STILL QUOTA-BLOCKED (Odds API 0 remaining) — the TB AL day-1 momentum read and the MIL day-3 decay read both wait on the monthly reset. Kalshi side after WS Game 4 (TB 4-3/12, series 3-1): TB 8/9 (mid 8.5), MIL 91/91 (mid 91.0). WS Game 5 TONIGHT at TB. The day-1/day-3 timings are blown; the level reads still inform the momentum-decay question when quota returns. Last new data Oct 16 (day 12) — remains STALLED (flagged Oct 27). Stays TESTING.
- **Verdict:** —

---

### H-016 — World Series futures don't add up
- **Proposed:** 2026-10-13
- **Status:** REJECTED (2026-10-28 — see Verdict)
- **Market(s):** KXMLB-26 (World Series winner; mutually-exclusive futures
  legs)
- **Hypothesis:** the sum of the live legs' YES mids on Kalshi's World
  Series winner market deviates persistently from 100c — the futures book
  leaves adding-up violations unarbitraged.
- **Mechanism:** each leg's YES trades in its own order book and market
  makers quote leg-by-leg to harvest retail flow (momentum bids on the
  favorite after a clinch, dumped dead legs — H-014's day-1 finding is
  that dead legs get delisted outright rather than repriced to zero).
  Nobody enforces the Σ=100 cross-leg constraint, and the arb requires
  executing 4+ legs against taker fees (~1.75c/contract max), so small
  violations persist unclaimed in the thin book.
- **Test:** anchor the LCS clinches (by ~Oct 19–20) and World Series start
  Oct 23. Daily ~9am PT Oct 13–24 reads of every KXMLB-26 leg's YES mid —
  piggybacking the --h14 reads into results/h14_ws_dead.jsonl (bid_c/ask_c
  already recorded daily; zero marginal credits, Kalshi only). Metric:
  |Σ(live-leg YES mids) − 100c| per day; sample ~10 daily reads. Predicts
  persistent deviation ≥3c. REJECT if the daily sum stays within 98–102c
  through the window. Cross-sectional first read available today: MIL
  44.5 + LAD 20.5 + CLE 17 + TB 16 = 98.0c (neutral — inside the reject
  band).
- **Result:** day-0 (2026-10-13): Σ = 98.0c on the 4 live legs.
  day-1 (2026-10-14): Σ = 101.0c (MIL 44.0 + LAD 22.0 + CLE 14.0 +
  TB 21.0) — still inside the 98–102c reject band. Cross-venue check
  via the new S-007 read today: Kalshi mids vs devigged book outrights
  (results/s7_ws_first_compare.json) — MIL −0.29c, TB −0.09c, LAD
  +1.48c, CLE −0.10c: the futures book tracks books within ~1.5c on a
  quiet morning, no adding-up violation yet.
  day-2 (2026-10-15): Σ = 100.5c (MIL 57.5 + LAD 7.0 + CLE 14.0 +
  TB 22.0; eliminated legs delisted, contributing 0) — still inside
  the 98–102c reject band. NLCS Game 4 tonight could move MIL/LAD
  hard tomorrow.
  day-3 (2026-10-16): Σ = 100.0c on the 3 live legs (MIL 65.5 +
  CLE 19.0 + TB 15.5; LAD eliminated Oct 15, delisted → 0) — still
  inside the 98–102c reject band. Cross-venue read via the new S-009
  dataset (results/s9_pmus_ws_compare.json, consumed here): PMUS mids
  MIL 65.0 / TB 15.0 / CLE 20.5 (Σ = 100.5c) vs Kalshi 65.5 / 15.5 /
  19.0 (Σ = 100.0c) — leg devs ≤1.5c, both books add up, no
  cross-venue mispricing. WS Game 1 Oct 23.
  day-9 (2026-10-22, via the --h14 reads, this cron): Σ = 100.5c on the 2 live legs (MIL 64/65 → 64.5, TB 36/36 → 36.0); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 1 tomorrow Fri Oct 23 at MIL. Stays TESTING.
  day-10 (2026-10-23, via the --h14 reads, this cron): Σ = 100.5c on the 2 live legs (MIL 64/65 → 64.5, TB 36/36 → 36.0); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 1 TONIGHT 8pm ET at MIL. Stays TESTING.
  day-11 (2026-10-24, via the --h14 reads, this cron): Σ = 100.0c on the 2 live legs (MIL 72/73 → 72.5, TB 27/28 → 27.5 — repriced on last night's MIL 3-2 Game 1 win); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 2 TONIGHT 8pm ET at MIL. Stays TESTING.
  day-12 (2026-10-25, via the --h14 reads, this cron): Σ = 100.0c on the 2 live legs (MIL 84/84 → 84.0, TB 16/16 → 16.0 — repriced on last night's MIL 5-4 Game 2 win); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 3 tomorrow Mon Oct 26 at TB. Stays TESTING.
  2026-10-26 (day 13, via the --h14 reads, this cron): Σ = 100.0c on the 2 live legs (MIL 83/84 → 83.5, TB 16/17 → 16.5 — no game last night); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 3 tonight at TB. Stays TESTING.
  2026-10-27 (day 14, via the --h14 reads, this cron): Σ = 100.5c on the 2 live legs (MIL 96/96 → 96.0, TB 4/5 → 4.5 — repriced on last night's MIL 10-1 Game 3 win); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 4 tonight at TB (potential clincher). Stays TESTING.
- **Verdict:** —2026-10-27 (day 14, via the --h14 reads, this cron): Σ = 100.5c on the 2 live legs (MIL 96/96 → 96.0, TB 4/5 → 4.5 — repriced on last night's MIL 10-1 Game 3 win); CLE's leg still cleared to EMPTY. Σ still inside the 98–102c reject band. World Series Game 4 tonight at TB (potential clincher). Stays TESTING.
  2026-10-28 (day 15, VERDICT — via the --h14 reads, this cron): Σ = 99.5c on the 2 live legs (MIL 91/91 → 91.0, TB 8/9 → 8.5 — repriced on last night's TB 4-3/12 Game 4 win); CLE's leg still cleared to EMPTY. Full panel (15 daily reads, Oct 13–28): 98.0 / 101.0 / 100.5 / 100.0 / 100.5 / 99.5 / 101.5 / 99.0 / 100.0 / 100.5 / 100.5 / 100.0 / 100.0 / 100.5 / 99.5 — EVERY read inside the 98–102c reject band, max deviation 2.0c, vs the predicted persistent deviation ≥3c. The WS futures book adds up; the H-017 NBA opening-week Σ deviation does not generalize to this book.
- **Verdict:** REJECTED 2026-10-28 — the KXMLB-26 live-leg Σ stayed within 98–102c on all 15 daily reads (Oct 13–28), never reaching the predicted persistent ≥3c deviation. The futures book enforces its own adding-up; the sums direction is closed on this book (see H-017's verdict for the contrasting NBA case, where the deviation was a shared book-structure artifact).
  day-4 (2026-10-17): Σ = 100.5c on the 3 live legs (MIL 65.5 + CLE
  20.0 + TB 15.5; LAD eliminated Oct 15, delisted → 0) — still inside
  the 98–102c reject band. ALCS Game 4 rained out (tonight 8pm ET);
  WS Game 1 Fri Oct 23.
  day-5 (2026-10-18, via the --h14 reads, this cron): Σ = 99.5c on the
  3 live legs (MIL 64.5 + TB 22.0 + CLE 13.0 — repriced on last night's
  TB 7-3 Game 4 win) — still inside the 98–102c reject band. ALCS
  Game 5 today 5pm ET; WS Game 1 Fri Oct 23.
  day-6 (2026-10-19, via the --h14 reads, this cron): Σ = 101.5c on
  the 3 live legs (MIL 63.5 + TB 31.5 + CLE 6.5 — repriced on last
  night's TB 3-1 Game 5 win) — still inside the 98–102c reject band,
  near the top edge. ALCS Game 6 tonight 8pm ET at TB; WS Game 1 Fri
  Oct 23.
  day-7 (2026-10-20, via the --h14 reads, this cron): Σ = 99.0c on
  the 2 quotable live legs (MIL 62/63 → 62.5, TB 36/37 → 36.5 —
  repriced on last night's TB 7-3 ALCS Game 6 clinch); CLE's leg
  (eliminated last night) already cleared to an EMPTY book, so it
  contributes 0 — the delisting pattern holds for the second
  post-clinch elimination. Σ still inside the 98–102c reject band.
  World Series: MIL vs TB, Game 1 Fri Oct 23 at MIL (best record
  103-59 hosts). Stays TESTING.
  day-8 (2026-10-21, via the --h14 reads, this cron): Σ = 100.0c
  on the 2 live legs (MIL 63/64 → 63.5, TB 36/37 → 36.5); CLE's leg
  still cleared to EMPTY. Σ still inside the 98–102c reject band.
  World Series Game 1 Fri Oct 23 at MIL. Stays TESTING.
- **Verdict:** —

---

### H-017 — NBA champion futures don't add up at opening night
- **Proposed:** 2026-10-14
- **Status:** CONFIRMED (2026-10-27 — see Verdict; structural observation, not a tradeable edge)
- **Market(s):** KXNBA-27 (NBA champion futures; 30 legs, verified
  2026-10-14 via the Kalshi API)
- **Hypothesis:** the sum of the KXNBA-27 legs' YES mids deviates
  persistently from 100c in the days around opening night, and the
  featured teams' legs drift with opening-night narratives without
  cross-leg arbitrage.
- **Mechanism:** opening night (Oct 20 tripleheader) concentrates retail
  attention and narrative money on the featured teams; market makers
  quote the 30 legs leg-by-leg to harvest that flow and nobody enforces
  the Σ=100 cross-leg constraint — the arb needs 4+ legs against taker
  fees (~1.75c/contract max), so small violations persist unclaimed.
  (Different cut from H-016's MLB window: new sport, new event, and the
  attention mechanism is opening-night-specific, not clinch-specific.)
- **Test:** anchor NBA opening night, Tue Oct 20 (tripleheader; carried
  from catalysts.md). Daily ~9am PT Oct 20–26 reads of every KXNBA-27
  leg's YES mid via hypothesis_reads.py --h17 (results/h17_nba_sum.jsonl;
  enumerates legs via event_ticker=KXNBA-27 so pagination can't
  truncate the set; zero marginal credits, Kalshi only). Metric:
  |Σ(two-sided-leg YES mids) − 100c| per day; sample 7 daily reads.
  Predicts persistent deviation ≥3c. REJECT if the daily sum stays
  within 98–102c through the window. Also record the featured teams'
  legs for a narrative-drift note vs opening-night results. The new
  S-010 (PMUS NBA futures) gives the cross-venue read once it lands.
  Cross-sectional day-0 read available today: 15/30 legs two-sided,
  Σ = 97.5c (neutral — inside the reject band).
- **Result:** day-0 (2026-10-14): 15/30 legs two-sided, Σ = 97.5c on
  two-sided-leg mids (15 legs not two-sided, excluded and counted).
  day-1 (2026-10-15): 15/30 legs two-sided, Σ = 98.5c on two-sided-leg
  mids — still inside the 98–102c reject band. Opening night is
  Tuesday Oct 20 (tripleheader verified today: Celtics@Pistons 3pm ET,
  76ers@Knicks 7pm ET ring night, Thunder@Spurs 9:30pm ET).
  day-2 (2026-10-16): 15/30 legs two-sided, Σ = 97.5c on two-sided-leg
  mids — still inside the 98–102c reject band. Opening night Tue
  Oct 20 (4 days out).
  day-8 (2026-10-22, via hypothesis_reads.py --h17, this cron): 17/30 legs two-sided (13 not two-sided, excluded), Σ = 103.5c on two-sided-leg mids — the FIRST day outside the 98–102c reject band (deviation 3.5c ≥ the predicted ≥3c). One day does not make 'persistent'; the window runs through Oct 26. Opening-week games continue. Stays TESTING.
  day-9 (2026-10-23, via hypothesis_reads.py --h17, this cron): 17/30 legs two-sided (13 not two-sided, excluded), Σ = 103.5c on two-sided-leg mids — the SECOND day outside the 98–102c reject band (deviation 3.5c ≥ the predicted ≥3c). Two days toward 'persistent'; the window runs through Oct 26. Stays TESTING.
  day-10 (2026-10-24, via hypothesis_reads.py --h17, this cron): 17/30 legs two-sided (13 not two-sided, excluded), Σ = 105.5c on two-sided-leg mids — the THIRD day outside the 98–102c reject band (deviation 5.5c ≥ the predicted ≥3c). Three days toward 'persistent'; the window runs through Oct 26. Stays TESTING.
  day-11 (2026-10-25, via hypothesis_reads.py --h17, this cron): 17/30 legs two-sided (13 not two-sided, excluded), Σ = 105.5c on two-sided-leg mids — the FOURTH day outside the 98–102c reject band (deviation 5.5c ≥ the predicted ≥3c). Four days toward 'persistent'; the window runs through Oct 26, verdict after. Cross-venue context (S-010 resolved today, results/s10_nba_compare.jsonl): PMUS legs agree with Kalshi legs leg-by-leg (featured mean dev +0.17c, non-featured +0.10c, mean |dev| 0.38c over 16 paired legs) — both venues share the quotable-subset over-round, so the Σ>100 read is a shared book-structure artifact, not a Kalshi-specific violation; the verdict must weigh executability (13 legs unquotable) alongside persistence. Stays TESTING.
  2026-10-26 (day 12, via hypothesis_reads.py --h17, this cron): 17/30 legs two-sided (13 not two-sided, excluded), Σ = 102.5c on two-sided-leg mids — outside the 98–102c band but BELOW the predicted ≥3c deviation (2.5c). The window runs through Oct 26 — verdict tomorrow. The S-010 cross-venue context stands (PMUS legs agree with Kalshi legs leg-by-leg, so the Σ>100 read is a shared book-structure artifact, not a Kalshi-specific violation; 13 legs unquotable). Stays TESTING.
  2026-10-27 (VERDICT — window Oct 20–26 closed; panel from the --h17 reads): opening-week daily Σ (two-sided-leg mids): Oct 20: 101.0, Oct 21: 102.0, Oct 22: 103.5, Oct 23: 103.5, Oct 24: 105.5, Oct 25: 105.5, Oct 26: 102.5 — deviations 1.0 / 2.0 / 3.5 / 3.5 / 5.5 / 5.5 / 2.5c, mean deviation 3.36c; 4 of 7 days at or above the predicted ≥3c deviation and 5 of 7 days outside the 98–102c band. The sum did NOT stay within the band through the window, so the REJECT condition fails and the persistent-deviation prediction holds on the metric. CAVEAT (carried from the Oct 25 note, and it bounds what this verdict means): S-010 shows PMUS legs agree with Kalshi legs leg-by-leg (mean |dev| 0.38c over 16 paired legs), so the over-round is a SHARED book-structure artifact, not a Kalshi-specific mispricing — and 13/30 legs are unquotable, so the violating basket cannot be executed. This verdict confirms the adding-up observation, not a tradeable edge.
- **Verdict:** CONFIRMED 2026-10-27 — the KXNBA-27 two-sided-leg Σ deviated persistently through opening week (mean deviation 3.36c; 4 of 7 days ≥3c; 5 of 7 days outside 98–102c). The REJECT condition (Σ stays within 98–102c) fails. Caveat: the deviation is shared with PMUS leg-by-leg and 13/30 legs are unquotable, so it is a book-structure observation, not an executable edge — future adding-up tests need an executability clause (all legs quotable + cross-venue disagreement) before a Σ deviation counts as an edge.
  day-3 (2026-10-17, via hypothesis_reads.py --h17, this cron): 15/30
  legs two-sided, Σ = 98.5c on two-sided-leg mids — still inside the
  98–102c reject band. Opening night Tue Oct 20 (3 days out:
  BOS@DET, PHI@NYK, OKC@SAS — all three games' KXNBAGAME legs verified
  listed today). Stays TESTING.
  day-4 (2026-10-18, via hypothesis_reads.py --h17, this cron): 15/30
  legs two-sided, Σ = 97.5c on two-sided-leg mids — still inside the
  98–102c reject band. Opening night Tue Oct 20 (2 days out). Stays
  TESTING.
  day-5 (2026-10-19, via hypothesis_reads.py --h17, this cron): 16/30
  legs two-sided (14 not two-sided, excluded), Σ = 100.0c on
  two-sided-leg mids — still inside the 98–102c reject band.
  Opening night TOMORROW Tue Oct 20 (tripleheader: BOS@DET 3pm ET,
  PHI@NYK 7pm ET, OKC@SAS 9:30pm ET). H-025's cross-venue read
  starts tomorrow too — S-010's PMUS NBA slug still needs resolving
  (gateway flakiness blocked it Oct 18; retry today). Stays TESTING.
  day-6 (2026-10-20, via hypothesis_reads.py --h17, this cron):
  17/30 legs two-sided (13 not two-sided, excluded), Σ = 101.0c on
  two-sided-leg mids — still inside the 98–102c reject band.
  OPENING NIGHT TONIGHT (tripleheader: BOS@DET 3pm ET, PHI@NYK 7pm
  ET ring night, OKC@SAS 9:30pm ET). H-025's cross-venue read still
  blocked — S-010's PMUS NBA-champion slug unresolvable today (the
  gateway's large-response endpoints flaked 100% across 20+
  attempts; only /bbo works and it needs the slug). Stays TESTING.
  day-7 (2026-10-21, via hypothesis_reads.py --h17, this cron):
  17/30 legs two-sided (13 not two-sided, excluded), Σ = 102.0c on
  two-sided-leg mids — still inside the 98–102c reject band.
  Opening night PLAYED last night (tripleheader done). Featured
  teams' legs recorded for the narrative-drift note. Stays TESTING.
- **Verdict:** —

---

### H-018 — Fed-blackout spreads widen on the October FOMC decision legs
- **Proposed:** 2026-10-15
- **Status:** REJECTED (2026-10-27 — see Verdict)
- **Market(s):** KXFEDDECISION-26OCT (legs H25/H0 — the only two-sided
  legs; H26/C25/C26 are ask-only 1c walls; verified 2026-10-15 via the
  Kalshi API)
- **Hypothesis:** two-sided spreads on the October FOMC decision legs
  widen ≥1c during the Fed blackout (Oct 17–27) versus the pre-blackout
  week.
- **Mechanism:** during the blackout no Fed official can speak, so
  news-driven order flow dries up while decision risk concentrates into
  Oct 28; market makers widen quotes to protect against a jump rather
  than harvest the thin flow. If spreads stay flat or tighten, the
  blackout-uncertainty story dies — that flat result falsifies it.
  (Different cut from H-008's CPI-print attention tightening and
  H-013's expiring-ladder adverse-selection: this is the
  information-drought mechanism on a binary decision market.)
- **Test:** anchor the Oct 27–28 FOMC meeting (decision Oct 28 2pm ET;
  blackout starts Oct 17 — verified 2026-10-15; H-009's Nov 18 minutes
  revival and T-010 share the calendar). Baseline window: Oct 7–8
  (seeded from results/h9_fed_reads.jsonl — H25 16/17, H0 82/83,
  both 1.0c spreads) + Oct 15–16; blackout window Oct 17–27. Daily
  ~9am PT reads via hypothesis_reads.py --h18
  (results/h18_fed_spreads.jsonl; this cron owns collection). Metric:
  median spread (ask−bid) on the two-sided H25/H0 legs per window;
  ~12 leg-days baseline vs ~22 blackout leg-days. Predicts blackout
  median ≥1c wider than baseline. REJECT if blackout median ≤ baseline.
  Free (Kalshi only).
- **Result:** day-0 (2026-10-15): H25 bid 27 ask 28 (1.0c), H0 bid 71
  ask 72 (1.0c) — baseline day 1 matches the tight Oct 7–8 seed.
  Baseline completes Oct 16; blackout window opens Oct 17.
  day-1 (2026-10-16): H25 bid 12 ask 13 (1.0c), H0 bid 87 ask 88
  (1.0c) — baseline complete (Oct 7–8 seeded 1.0c/1.0c; Oct 15–16
  both 1.0c/1.0c). Blackout window opens tomorrow Oct 17. NOTE: H25
  mid collapsed 27.5c → 12.5c overnight (H0 71.5 → 87.5) — a ~15c
  repricing of October hike odds; flagged for the thesis-watch owner
  (T-010 territory), not this hypothesis's spread metric. Row in
  results/h18_fed_spreads.jsonl.
  day-7 (2026-10-22, BLACKOUT DAY 6, via hypothesis_reads.py --h18, this cron): H25 bid 7 ask 8 (1.0c), H0 bid 92 ask 93 (1.0c) — spreads still 1.0c on both two-sided legs, matching the full baseline. No blackout widening on day 6. NOTE: H25 mid collapsed 12.5c → 7.5c overnight (H0 87.5 → 92.5) — a ~5c repricing of October hike odds; flagged for the thesis-watch owner (T-010 territory), not this hypothesis's spread metric. H-029 baseline day-3: H25 YES-bid size 31,624 contracts, H0 84,257 (day-1: 2,702 / 167,674; day-2: 42,000 / 134,542). Baseline window Oct 20–22; decision-week Oct 26–27. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-8 (2026-10-23, BLACKOUT DAY 7, via hypothesis_reads.py --h18, this cron): H25 bid 7 ask 8 (1.0c), H0 bid 91 ask 92 (1.0c) — spreads still 1.0c on both two-sided legs, matching the full baseline. No blackout widening on day 7. H-029 day-4: H25 YES-bid size 26 contracts (bid 7/ask 8) — collapsed from 31,624 yesterday (−99.9%); H0 22,288 (bid 91/ask 92) — down from 84,257 (−74%). Baseline window Oct 20–22 complete; the decision-week read (Oct 26–27) tests the ≥40% contraction. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-9 (2026-10-24, BLACKOUT DAY 8, via hypothesis_reads.py --h18, this cron): H25 bid 6 ask 7 (1.0c), H0 bid 92 ask 93 (1.0c) — spreads still 1.0c on both two-sided legs, matching the full baseline. No blackout widening on day 8. H-029 day-5: H25 YES-bid size 19,130 contracts (bid 6/ask 7) — rebounded from yesterday's 26; H0 67,500 (bid 92/ask 93) — up from 22,288. The size series is quote churn, not a uniform withdrawal (H25: 2,702 → 42,000 → 31,624 → 26 → 19,130); the decision-week read (Oct 26–27) is the real test. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-10 (2026-10-25, BLACKOUT DAY 9, via hypothesis_reads.py --h18, this cron): H25 bid 5 ask 6 (1.0c), H0 bid 93 ask 94 (1.0c) — spreads still 1.0c on both two-sided legs, matching the full baseline. No blackout widening on day 9. H-029 day-6: H25 YES-bid size 40,497 contracts (bid 5/ask 6) — up from 19,130; H0 144,539 (bid 93/ask 94) — up from 67,500. Sizes rebounded on both legs; the series remains quote churn, not a uniform withdrawal. Decision-week read (Oct 26–27) is the real test. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  2026-10-26 (day 11, BLACKOUT DAY 10, via hypothesis_reads.py --h18, this cron): H25 bid 6 ask 7 (1.0c), H0 bid 93 ask 94 (1.0c) — spreads still 1.0c on both two-sided legs, matching the full baseline. No blackout widening on day 10. H-029 day-7: H25 YES-bid size 18,715 contracts (bid 6/ask 7) — down from 40,497; H0 80,817 (bid 93/ask 94) — down from 144,539. Both legs down ~44–54% vs yesterday's rebound, but the series remains quote churn, not a uniform withdrawal (H25: 2,702 → 42,000 → 31,624 → 26 → 19,130 → 40,497 → 18,715). Decision-week read continues Oct 27 (last blackout day). Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  2026-10-27 (day 12, BLACKOUT DAY 11 — LAST BLACKOUT DAY, via hypothesis_reads.py --h18, this cron): H25 bid 6 ask 7 (1.0c), H0 bid 93 ask 94 (1.0c) — spreads still 1.0c on both two-sided legs, matching the full baseline. No blackout widening on any of the 11 blackout days. H-029 decision-week day-2: H25 YES-bid size 129,370 contracts (bid 6/ask 7) — up 7x from yesterday's 18,715; H0 254,618 (bid 93/ask 94) — up 3x from 80,817. Blackout window Oct 17–27 complete; decision Oct 28 2pm ET. Row in results/h18_fed_spreads.jsonl.
- **Verdict:** REJECTED 2026-10-27 — blackout spreads never widened: baseline (Oct 7–8 seeded + Oct 15–16) median 1.0c on both two-sided legs, blackout window (Oct 17–27, 11 days) median 1.0c on both legs — zero widening vs the predicted ≥1c. The information-drought story is dead on this book; spreads sat at the 1c minimum increment through the entire blackout, and the decision-week size explosion (H-029's verdict) shows makers manage the binary jump via depth churn, not spread.
  day-3 (2026-10-18, BLACKOUT DAY 2, via hypothesis_reads.py --h18,
  this cron): H25 bid 12 ask 13 (1.0c), H0 bid 86 ask 87 (1.0c) —
  spreads still 1.0c on both two-sided legs, matching the full
  baseline (Oct 7–8 seeded + Oct 15–16, all 1.0c). No blackout
  widening on day 2. Blackout window runs Oct 17–27; decision Oct 28
  2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-4 (2026-10-19, BLACKOUT DAY 3, via hypothesis_reads.py --h18,
  this cron): H25 bid 13 ask 14 (1.0c), H0 bid 85 ask 86 (1.0c) —
  spreads still 1.0c on both two-sided legs, matching the full
  baseline. No blackout widening on day 3. Blackout window runs
  Oct 17–27; decision Oct 28 2pm ET. Row in
  results/h18_fed_spreads.jsonl. Stays TESTING.
  day-5 (2026-10-20, BLACKOUT DAY 4, via hypothesis_reads.py --h18,
  this cron): H25 bid 12 ask 13 (1.0c), H0 bid 87 ask 88 (1.0c) —
  spreads still 1.0c on both two-sided legs, matching the full
  baseline. No blackout widening on day 4. NEW: the --h18 read now
  also records top-of-book YES-bid SIZE (book_depth, this cron;
  argon-reviewed): H25 2,702 contracts, H0 167,674 contracts —
  day-1 of the H-029 size-withdrawal baseline (Oct 20–22 vs
  Oct 26–27). Blackout window runs Oct 17–27; decision Oct 28
  2pm ET. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-6 (2026-10-21, BLACKOUT DAY 5, via hypothesis_reads.py --h18,
  this cron): H25 bid 12 ask 13 (1.0c), H0 bid 87 ask 88 (1.0c) —
  spreads still 1.0c on both two-sided legs, matching the full
  baseline (Oct 7–8 seeded + Oct 15–16, all 1.0c). No blackout
  widening on day 5. H-029 baseline day-2: H25 YES-bid size 42,000
  contracts, H0 134,542 (day-1: 2,702 / 167,674). Baseline window
  Oct 20–22; decision-week Oct 26–27. Blackout window runs
  Oct 17–27; decision Oct 28 2pm ET (confirmed today via web
  search). Row in results/h18_fed_spreads.jsonl. Stays TESTING.
- **Verdict:** —

---

### H-019 — World Series games: Kalshi championship-game moneylines trade rich vs books
- **Proposed:** 2026-10-16
- **Status:** INCONCLUSIVE (2026-10-29 — window closed, n=0 WS reads) (collection active since 2026-10-17 — this cron, via the new scanner/mlb_game_pull.py S-012 path)
- **Market(s):** KXMLBGAME (verified 2026-10-16 via the Kalshi API: 4
  open markets, e.g. KXMLBGAME-26OCT172000TBCLE-TB; WS games list as
  KXMLBGAME-26OCT23... at first pitch week)
- **Hypothesis:** in World Series games, the favorite leg's Kalshi YES
  mid sits systematically above devigged book consensus; the same
  premium does not appear in LCS games.
- **Mechanism:** championship attention concentrates recreational money
  on the favorite (the "story" team — here, the 103-win Brewers coming
  off a Dodgers sweep) in Kalshi's retail-heavy game book, while books
  price WS games off pitching matchups and rest days and hold the line.
  If the premium shows up equally in ALCS Games 5–7, it's a
  postseason-game effect, not a championship effect — that flat split
  falsifies the mechanism. (Different cut from H-015's pennant-winner
  FUTURES level vs books and H-006's NFL divisional underdogs: this is
  game-level moneylines, championship-specific.)
- **Test:** anchor World Series Game 1 Fri Oct 23 (Brewers host;
  Game 7 Sat Oct 31 if needed — verified 2026-10-16 via press).
  Control: ALCS Games 5–7 (Oct 17–20, if played). Each game morning
  ~9am PT, read the favorite leg's (consensus ≥ 0.5) Kalshi YES mid
  via the order book and pull devigged book moneylines via the S-012
  path. Metric: dev = Kalshi mid − devigged book consensus on the
  favorite leg, latest pre-first-pitch read per game. Sample: ~4–7 WS
  games + up to 3 ALCS games. Predicts WS mean dev ≥ +1.5c AND WS mean
  dev > ALCS mean dev. REJECT if WS mean dev ≤ 0. ~1 Odds API credit
  per game-day pull (~10 through Oct 31; noted in S-012). Free beyond
  the credits (Kalshi only).
- **Result:** 2026-10-17 (day-1 read, ALCS Game 4 TB@CLE, first pitch
  8pm ET tonight — this cron, via the new scanner/mlb_game_pull.py):
  favorite TB (book consensus 50.92c) — Kalshi TB YES mid 52.5c vs
  books 50.92c → dev +1.58c (9 books, 0 stale dropped; row in
  results/h19_mlb_games.jsonl). In the predicted ≥+1.5c direction on
  the very first read — but this is an ALCS CONTROL game, not a WS
  game, so it counts toward the ALCS baseline, not the WS mean.
  Schedule shift: ALCS Game 4 (Oct 16) rained out → tonight; Game 5
  Sun Oct 18 5pm ET; G6 Mon / G7 Tue if needed. WS Game 1 Fri Oct 23.
  S-012 entered TRIAL on this pull. Stays TESTING.
  2026-10-18 (ALCS Game 5 TB@CLE, first pitch 5:10pm ET): NO Kalshi
  game event listed at the 8:48am PT read — the only open KXMLBGAME
  event is yesterday's KXMLBGAME-26OCT172000TBCLE (expired
  2026-10-18T03:00Z; Kalshi relabeled its title "Game 5" but its legs
  are last night's). The morning pre-game read can't fire until Kalshi
  lists the Game 5 event — FLAGGED for the 2h thesis watch's later
  cycle to pick up the favorite-leg read (dev = Kalshi mid − devigged
  book consensus, ~1 Odds credit) when the event appears. Probable
  pitchers: Rasmussen (TB) vs Messick (CLE) per press. WS Game 1 Fri
  Oct 23. Stays TESTING.
  2026-10-19 (ALCS Game 5 result + Game 6 listing): Game 5 went to TB
  3-1 last night (Rasmussen 7 IP 1 ER; series TB leads 3-2) — the
  Game 5 pre-game read never fired (event unlisted yesterday morning;
  quota now 0 anyway). Game 6 event IS now listed
  (KXMLBGAME-26OCT192008CLETB, first pitch 8pm ET tonight at TB) —
  but the pre-game dev read needs the S-012 paid pull (~1 credit)
  and the Odds API quota is EXHAUSTED, so it can't fire today either.
  FLAGGED for the 2h thesis watch / tomorrow's run: fire the Game 6
  pre-game dev read (and any G7*) on the first day quota returns.
  ALCS control sample stands at 1 read (Game 4: dev +1.58c on TB).
  WS Game 1 Fri Oct 23. Stays TESTING.
  2026-10-20: ALCS IS OVER — TB clinched 4-2 last night (7-3 in Game
  6 Oct 19, verified via press). The ALCS control sample CLOSES at
  1 read (Game 4: TB dev +1.58c); the Game 5 pre-game read never
  fired (event unlisted that morning) and the Game 6 pre-game read
  never fired (quota-blocked). The WS-game sample — the actual
  hypothesis — starts with WS Game 1 Fri Oct 23 (MIL hosts TB);
  the S-012 paid pull rides the quota reset. H-024's Game 1
  rest-vs-rust read fires the same morning. Stays TESTING.
  2026-10-21: ALCS control sample stays CLOSED at 1 read (Game 4:
  TB dev +1.58c). WS-game sample starts with Game 1 Fri Oct 23
  (MIL hosts TB, 8pm ET); the S-012 paid pull rides the quota
  reset (still 0 remaining today). Stays TESTING.
  2026-10-22: ALCS control sample stays CLOSED at 1 read (Game 4: TB dev +1.58c). WS-game sample starts with Game 1 TOMORROW Fri Oct 23 (MIL hosts TB, 8pm ET); the S-012 paid pull rides the quota reset (still 0 remaining today). H-024's Game 1 rest-vs-rust read fires the same morning. Stays TESTING.
  2026-10-23: ALCS control sample stays CLOSED at 1 read (Game 4: TB dev +1.58c). WS-game sample starts with Game 1 TONIGHT (8pm ET, MIL hosts TB) — the S-012 paid pull rides the quota reset (still 0 remaining today), so the Game 1 pre-game dev read is quota-blocked. H-024's Game 1 rest-vs-rust read (same S-012 pull) is also quota-blocked — its single-shot window is blown. Last new data Oct 17 (day 6) — not STALLED. Stays TESTING.
  2026-10-24: ALCS control sample stays CLOSED at 1 read (Game 4: TB dev +1.58c). WS Game 1 played last night (MIL 3-2) — its pre-game dev read is MISSED (quota-blocked, same as forecast). WS Game 2 TONIGHT 8pm ET at MIL is the next sample game; its S-012 paid pull is likewise quota-blocked (0 remaining), so the WS-game sample risks ending at zero reads unless the quota resets before Oct 26–31. S-012's trial REJECTs today (window to Oct 24) — see sources.md. Last new data Oct 17 (day 7) — not STALLED. Stays TESTING.
  2026-10-25: ALCS control sample stays CLOSED at 1 read (Game 4: TB dev +1.58c). WS Game 2 played last night (MIL 5-4, series 2-0) — its pre-game dev read is MISSED (quota-blocked, same as forecast). WS Game 3 tomorrow Mon Oct 26 at TB is the next sample game; its S-012 paid pull is likewise quota-blocked (0 remaining as of Oct 24; no new pull attempted today), so the WS-game sample risks ending at zero reads unless the quota resets before Oct 26–31. Last new data Oct 17 (day 8) — not STALLED. Stays TESTING.
  2026-10-26: ALCS control sample stays CLOSED at 1 read (Game 4: TB dev +1.58c). WS Game 2 played Oct 24 (MIL 5-4, series 2-0) — its pre-game dev read MISSED (quota-blocked). WS Game 3 TONIGHT at TB is the next sample game; its S-012 paid pull is quota-blocked (0 remaining, verified via usage headers today), so the WS-game sample risks ending at zero reads unless the quota resets before Oct 26–31. Last new data Oct 17 (day 9) — not STALLED (10-day rule; flags Oct 27). Stays TESTING.
  2026-10-27: ALCS control sample stays CLOSED at 1 read (Game 4: TB dev +1.58c). WS Game 3 played last night (MIL 10-1, series 3-0) — its pre-game dev read MISSED (quota-blocked). WS Game 4 TONIGHT at TB is the next sample game; its S-012 paid pull is quota-blocked (0 remaining, verified via usage headers today), so the WS-game sample risks ending at zero reads unless the quota resets before Oct 27–31. NOTE: the Gamma-based WS-game cross-venue read (today's Candidate B) is the free fallback for this question if this hypothesis's paid design stays blocked. Last new data Oct 17 (day 10) — FLAGGED STALLED per the 10-day rule (no new data in 10 days). Stays TESTING.Last new data Oct 17 (day 11) — remains STALLED (flagged Oct 27). NOTE: WS Game 4 played last night (TB 4-3/12) — its pre-game dev read also MISSED (quota-blocked, same as G1–G3). WS Game 5 TONIGHT at TB is the next sample game; its S-012 paid pull is quota-blocked (0 remaining, verified via usage headers today), so the WS-game sample risks ending at zero reads unless the quota resets before Oct 28–31. The Gamma-based WS-game cross-venue read (Oct 27 Candidate B, triaged out on fees for favorites but free as a measurement) remains the fallback design if this hypothesis's paid design stays blocked. Stays TESTING.
  2026-10-29: zero WS-game reads across G1–G5 (all quota-blocked); series over Oct 28. The ALCS control read (Game 4, TB dev +1.58c) stands alone. VERDICT below.
- **Verdict:** INCONCLUSIVE — zero WS-game reads across G1–G5 (all quota-blocked; the Odds API quota never reset inside the window) and the series is over; the single ALCS control read (Game 4, TB dev +1.58c) cannot carry a verdict. The design needs a free book feed to be rerunnable (see S-012 REJECTED status and the Gamma fallback note).

---

### H-020 — Fed-blackout dovish drift on the hike leg's level
- **Proposed:** 2026-10-17
- **Status:** INCONCLUSIVE (2026-10-29 — benchmark dead, window closed) (collection active since 2026-10-18 — this cron, via the --h18 reads + S-003 fedwatch series)
- **Market(s):** KXFEDDECISION-26OCT (H25 leg)
- **Hypothesis:** during the Fed blackout (Oct 17–27), Kalshi's H25
  (hike 25bp) YES mid drifts DOWN relative to CME FedWatch, as retail
  reads official silence as dovish; FedWatch stays anchored to fed
  funds futures.
- **Mechanism:** retail traders overweight the absence of hawkish
  headlines ("no news = no hike coming") while the professional rates
  market prices the same information set; Kalshi's retail-heavy book
  drifts while FedWatch doesn't. If the dev doesn't move or moves
  positive, the silence-reads-dovish story dies — that flat result
  falsifies it. (Different cut from H-018's blackout SPREAD widening
  and H-009's minutes-repricing lag: this is the LEVEL drift.)
- **Test:** anchor the Oct 27–28 FOMC meeting (decision Oct 28 2pm ET;
  blackout Oct 17–27 per S-011 results/fomc_calendar.json). Daily ~9am
  PT Oct 17–27: Kalshi H25 YES mid (order book) and FedWatch Oct-28
  hike probability (S-003 fedwatch_pull.py daily series). Metric: dev =
  Kalshi H25 mid − FedWatch hike prob; baseline Oct 17 (blackout day
  1): FedWatch 15.5% (trade_date Oct 16 settle), Kalshi 13.5c → dev
  −2.0c. Predicts dev_Oct27 − dev_Oct17 ≤ −3c. REJECT if the dev is
  flat or rises into the decision. ~11 daily reads. Free (Kalshi +
  S-003). Collection starts tomorrow's run (this cron owns the daily
  H25 read; the FedWatch side rides the existing S-003 series).
- **Result:** day-1 (2026-10-18, blackout day 2, via the --h18 read +
  S-003 fedwatch_daily.jsonl, this cron): Kalshi H25 mid 12.5c
  (12/13); FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16 settle —
  no weekend settle) → dev = −3.0c vs the Oct 17 baseline dev of −2.0c.
  Day-1 move −1.0c, in the predicted direction (drifts down). Metric:
  dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises.
  Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Stays
  TESTING.
  day-2 (2026-10-19, blackout day 3, via the --h18 read +
  fedwatch_pull.py, this cron): Kalshi H25 mid 13.5c (13/14);
  FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16 settle — still
  no weekend settle) → dev = −2.0c, back at the Oct 17 baseline
  dev of −2.0c. Cumulative move 0.0c (day-1 −3.0c, day-2 −2.0c) —
  the drift is FLAT so far, against the predicted ≤−3c by Oct 27.
  Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or
  rises into the decision. Blackout window runs Oct 17–27; decision
  Oct 28 2pm ET. Stays TESTING.
  day-3 (2026-10-20, blackout day 4, via the --h18 read +
  fedwatch_pull.py, this cron): Kalshi H25 mid 12.5c (12/13);
  FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16 settle — still
  no weekend settle) → dev = −3.0c vs the Oct 17 baseline dev of
  −2.0c. Cumulative move −1.0c — in the predicted direction
  (drifts down) but far from the ≤−3c bar with 7 days left.
  Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or
  rises into the decision. Blackout window runs Oct 17–27; decision
  Oct 28 2pm ET. Stays TESTING.
  day-4 (2026-10-21, blackout day 5, via the --h18 read, this cron):
  Kalshi H25 mid 12.5c (12/13); FedWatch Oct-28 hike prob 15.5%
  (trade_date Oct 16 settle — NO NEW SETTLE: fedwatch_pull.py failed
  twice today, FRED's api.stlouisfed.org is down for scheduled
  maintenance, so the EFFR leg can't fetch; transient outage, not a
  code bug) → dev = −3.0c vs the Oct 17 baseline dev of −2.0c.
  Cumulative move −1.0c — in the predicted direction (drifts down)
  but far from the ≤−3c bar with 6 days left. Metric:
  dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises
  into the decision. Blackout window runs Oct 17–27; decision Oct 28
  2pm ET. Stays TESTING.
  day-5 (2026-10-22, blackout day 6, via the --h18 read, this cron): Kalshi H25 mid 7.5c (7/8) — collapsed from 12.5c overnight; FedWatch Oct-28 hike prob 15.5% (trade_date Oct 16 settle — STALE: fedwatch_pull.py hit CME HTTP/2 flakiness today and FRED was down for maintenance Oct 21, so no new settle) → dev = −8.0c vs the Oct 17 baseline dev of −2.0c. Cumulative move −6.0c — past the ≤−3c bar BUT provisional on the stale FedWatch side; if FedWatch also repriced down on the same news, the relative drift is smaller. The verdict needs a fresh FedWatch read. Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Stays TESTING.
  day-6 (2026-10-23, blackout day 7, via the --h18 read + fedwatch_pull.py, this cron): Kalshi H25 mid 7.5c (7/8); FedWatch Oct-28 hike prob FINALLY repriced — trade_date Oct 22: hold 94.5% / hike 5.5% (hike prob down from 15.5%) → dev = +2.0c vs the Oct 17 baseline dev of −2.0c. Cumulative move +4.0c — the OPPOSITE of the predicted ≤−3c: both venues repriced the hike down, FedWatch repriced MORE, and Kalshi now prices the hike ABOVE FedWatch. The silence-reads-dovish story is contradicted — the dovish repricing came through the professional market, not Kalshi's retail book. Not a verdict yet (window runs to Oct 27), but firmly against. Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Stays TESTING.
  day-7 (2026-10-24, blackout day 8, via the --h18 read, this cron): Kalshi H25 mid 6.5c (6/7); fedwatch_pull.py failed TWICE today (CME HTTP/2 stream resets, the known flakiness) — no new settle, so the dev below is PROVISIONAL on the stale trade_date Oct 22 settle (hike 5.5%): dev = +1.0c vs the Oct 17 baseline dev of −2.0c. Cumulative move +3.0c — still the OPPOSITE of the predicted ≤−3c, and still firmly against even on the stale read. The verdict needs a fresh FedWatch settle before Oct 27. Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Stays TESTING.
  day-8 (2026-10-25, blackout day 9, via the --h18 read + fedwatch_pull.py, this cron): Kalshi H25 mid 5.5c (5/6); FedWatch FINALLY repriced — trade_date Oct 23 settle: hold 90.0% / hike 10.0% (hike prob UP from 5.5%) → dev = −4.5c vs the Oct 17 baseline dev of −2.0c. Cumulative move −2.5c — now in the PREDICTED direction (drifts down), short of the ≤−3c bar with 2 days left. The Oct 24 +1.0c provisional read is superseded: the stale-settle artifact, not a real reversal, drove it. Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Stays TESTING.
  2026-10-26 (day 9, blackout day 10, via the --h18 read + fedwatch_pull.py, this cron): Kalshi H25 mid 6.5c (6/7); FedWatch NO new settle (still trade_date Oct 23: hold 90.0% / hike 10.0%) → dev = −3.5c PROVISIONAL on the stale settle vs the Oct 17 baseline dev of −2.0c. Cumulative move −1.5c — in the PREDICTED direction, short of the ≤−3c bar with 1 day left (Oct 27). The verdict needs a fresh FedWatch settle before Oct 27. Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Blackout window runs Oct 17–27; decision Oct 28 2pm ET. Stays TESTING.
  2026-10-27 (day 10, blackout day 11 — LAST BLACKOUT DAY, via the --h18 read, this cron): Kalshi H25 mid 6.5c (6/7); fedwatch_pull.py failed TWICE today (CME HTTP/2 stream resets, the known flakiness) — no new settle, so the dev below is PROVISIONAL on the stale trade_date Oct 23 settle (hike 10.0%): dev = −3.5c vs the Oct 17 baseline dev of −2.0c. Cumulative move −1.5c — in the PREDICTED direction, short of the ≤−3c bar. The window ends today but the metric is meaningless on a 4-day-stale settle, so the verdict fires on the first fresh settle (decision-day Oct 28 read) rather than on stale data — one-day extension, stated here, not a silent slip. Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Decision Oct 28 2pm ET. Stays TESTING.Metric: dev_Oct27 − dev_Oct17 ≤ −3c; REJECT if the dev is flat or rises into the decision. Decision Oct 28 2pm ET. Stays TESTING.
  2026-10-28 (day 11, DECISION DAY morning, via the --h18 read, this cron): Kalshi H25 mid 5.5c (5/6); fedwatch_pull.py failed again today (CME HTTP/2 stream resets) — no new settle, so the dev below is PROVISIONAL on the stale trade_date Oct 23 settle (hike 10.0%): dev = −4.5c vs the Oct 17 baseline dev of −2.0c. Cumulative move −2.5c — in the PREDICTED direction, short of the ≤−3c bar. The verdict fires on the first fresh settle (decision-day post-decision read via the watch's afternoon cycle, or tomorrow's run) — NOT on stale data. Decision TODAY 2pm ET + presser 2:30pm ET. Stays TESTING.
  2026-10-29: no fresh FedWatch settle ever arrived (last trade_date Oct 23); the Kalshi October book has now settled, so the dev metric is permanently uncomputable for this window. Last quotable Kalshi H25 mid was 5.5c on Oct 28 morning (dev −4.5c provisional on the stale settle). VERDICT below.
- **Verdict:** INCONCLUSIVE — no fresh FedWatch settle arrived in 10 days (last trade_date Oct 23) and the Kalshi October book has now settled, so the blackout-drift dev is permanently uncomputable for this window. The failure is the benchmark (CME HTTP/2 scrape breakage), not the market; the test needs a working FedWatch pull before it can be rerun.

---

### H-025 — NBA champion cross-venue opening-night premium
- **Proposed:** 2026-10-18
- **Status:** STALE (2026-10-28, per the no-waiting-room rule: test
  window Oct 20-22 blew while the slug was unresolvable, and the
  Oct 25 slug resolution does not retroactively create reads.
  A redesign must be drafted as a new candidate, not a revival.
  Was PROPOSED, Flash-triage winner #1, 2026-10-18.)
- **Collection blocker 2026-10-20:** S-010's PMUS NBA-champion slug is
  still unresolvable — the gateway's large-response endpoints (search,
  volume-sorted pages) flaked 100% across 20+ attempts today; only the
  tiny /bbo endpoint works and it needs the slug. Last season's
  tec-nba-champ-2026-07-01-* slugs are in the Oct 13 cached
  enumeration but the 2026-27 season slug is unknown. Trial window to
  Oct 25; retry daily.
- **2026-10-21 retry:** STILL BLOCKED. PMUS gateway
  (gateway.polymarket.us) volume pages flake deterministically
  (IncompleteRead ~260KB even at limit=100); /bbo probes on guessed
  slugs (tec-nba-champ-2026-10-20-{ny,okc},
  tec-nba-champ-2027-06-01-ny, last season's -2026-07-01-ny) all
  miss. NOTE: the INTERNATIONAL gamma-api.polymarket.com search
  WORKS today and resolves `nba-2027-champion` (36 open markets) —
  but that is the wrong venue for this PMUS-specific test; retargeting
  H-025 to Kalshi-vs-international would be a new design, not this
  one. The Oct 20–22 window is nearly blown; trial window to Oct 25.
- **Market(s):** KXNBA-27 (Kalshi) vs PMUS NBA champion futures
- **Hypothesis:** Kalshi KXNBA-27 featured-team legs trade ≥2c rich vs
  Polymarket US NBA champion mids on Oct 20–22, while non-featured
  legs stay ≤0.5c apart.
- **Mechanism:** opening-night narrative money (ring night, tripleheader)
  hits Kalshi's retail-heavy futures book; PMUS flagship books are
  deeper and hold the line. If featured legs don't diverge, the
  venue-segmentation story dies — that flat result falsifies it.
  (Different cut from H-017's Kalshi-internal adding-up read: this is
  cross-venue leg-level, not Σ=100.)
- **Test:** anchor NBA opening night Tue Oct 20 (tripleheader). Daily
  ~9am PT Oct 20–22: dev = Kalshi YES mid − PMUS mid per leg (Kalshi
  side from the --h17 reads, PMUS side via the new S-010 path).
  Featured teams: the 6 opening-night teams (BOS, DET, PHI, NYK, OKC,
  SAS). Metric: mean dev on featured-team legs vs non-featured legs,
  ~18 leg-days. Predicts featured mean dev ≥ +2c AND non-featured ≤
  +0.5c. REJECT if featured mean dev ≤ +0.5c. Free (keyless PMUS
  gateway + Kalshi). Collection starts Oct 20 (this cron); consumes
  S-010 — helps its trial bar.
- **Result:** —
  2026-10-22 retry: STILL BLOCKED. PMUS gateway (gateway.polymarket.us) volume pages flake deterministically; /bbo probes on guessed slugs all miss. The Oct 20–22 window is now blown; trial window to Oct 25.
  2026-10-23 retry: STILL BLOCKED. Six more /bbo slug variants probed (tec-nba-champ-2026-10-21-{ny,okc}, 2026-10-20-ny, 2027-06-01-ny, nba-champ-2026-27-ny, last season's 2026-07-01-ny) — all miss or error; the /v1/search endpoint flakes (IncompleteRead). The Oct 20–22 window is blown; trial window to Oct 25 (2 days left).
  2026-10-24 retry: STILL BLOCKED. The /v1/events enumeration path (the Oct 22 lesson's working enumeration) also flakes today — IncompleteRead at limit=5 across 4 retries. No new slug candidates with grounding were probed (repeating the same six variants adds nothing). The Oct 20–22 window is blown; trial window to Oct 25 (LAST DAY tomorrow) — if the slug doesn't resolve by Oct 25, S-010 REJECTs and this hypothesis needs a redesign (Gamma champion book, cf. today's triaged-out Candidate B, is the obvious retarget — but that candidate was killed on capital-lockup grounds, so the retarget needs its own viability case).
  2026-10-25 RESOLUTION: S-010 RESOLVED TODAY — the /v1/events enumeration works via curl (urllib truncates at ~9–12MB; curl fetches the full 14.7MB page): the 2026-27 NBA champion event is nba-champ-2027-06-18-w ("2027 NBA Champion", 30 markets, active; market slugs tec-nba-champ-2027-06-18-w-{team}). First comparison dataset in results/s10_nba_compare.jsonl (16 paired legs incl. all 6 featured teams): featured mean dev +0.17c, non-featured +0.10c, mean |dev| 0.38c — the venues agree on NBA champion legs. S-010 promoted ACTIVE (trial bar met on the last day). BUT the H-025 test window (Oct 20–22) is blown and stays blown: resolving the slug does not retroactively create Oct 20–22 reads. This hypothesis needs a redesign (a new post-opening-night cross-venue window, drafted as a new candidate), not a revival.
  2026-10-28: moved to STALE per the no-waiting-room rule — a blown-window hypothesis does not sit in a staging status "pending redesign."
- **Verdict:** STALE 2026-10-28 — test window passed with no reads; redesign must be a new candidate.

---

### H-026 — Senate tail-lottery premium vs the copula model
- **Proposed:** 2026-10-18
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** RSENATESEATS-27 (tail legs B45 = R≤44 seats,
  A57 = R≥58 seats)
- **Hypothesis:** Kalshi's extreme-tail legs trade ≥3c rich vs the
  Gaussian-copula model's true sim-tail probabilities, daily Oct
  19–Nov 2.
- **Mechanism:** retail overpays lottery tail legs (prospect-theory
  longshot bias); makers shade deep-OTM tails to harvest rather than
  tightening to the model. If Kalshi ≤ model on both tails, the
  lottery story dies — that flat result falsifies it. (Different cut
  from T-002's standing ladder trades: this is a tail-specific
  lottery measurement, paper only.)
- **Test:** anchor the Nov 3 midterms. Daily ~9am PT Oct 19–Nov 2
  (this cron): model-implied tail probs from senate_model.py TRUE sim
  tails (sum of raw simulate() totals for R≤44 / R≥58 — NOT the binned
  seat_distribution, per the 2026-10-14 T-002 lesson) vs Kalshi B45/A57
  YES mids (order book). Metric: mean(Kalshi mid − model prob) per
  tail, ~28 leg-days. Predicts ≥ +3c on both tails. REJECT if mean ≤
  0 on both. Free (Kalshi + existing model). Day-0 baseline read
  today; panel starts Oct 19.
- **Result:** day-0 baseline (2026-10-18, via new scanner/h26_tail_read.py,
  this cron; argon-reviewed over 4 rounds — fixed a worst-bid
  indexing bug, sub-cent truncation, and added a fail-loud guard for
  missing competitive states): model rho=0.65 seed=7 — B45 fair 12.50c
  vs Kalshi mid 10.0c (9/11) → premium −2.50c; A57 fair 2.38c vs
  Kalshi mid 2.5c (2/3) → premium +0.12c. B45 trades below the model,
  A57 dead on it — no lottery premium on day 0 (predicts ≥+3c on
  both). Caveat stands (Flash red-team): a negative "premium" could
  be model tail overfatness (Gaussian copula) as much as market
  cheapness — the panel tests the persistence of the gap, not just
  its sign. Row in results/h26_tail_reads.jsonl. Panel starts Oct 19.
  day-1 (2026-10-19, via scanner/h26_tail_read.py, this cron):
  B45 model 12.52c, Kalshi 7/8 mid 7.5c → premium −5.02c; A57 model
  2.42c, Kalshi 2/3 mid 2.5c → premium +0.08c. Panel means (n=2):
  B45 −3.76c, A57 +0.10c — B45 trades FURTHER below the model on
  day 1 (day-0 −2.50c), A57 dead on the model both days; still
  against the predicted ≥+3c premium on both tails. Caveat stands
  (Flash red-team): a negative "premium" could be model tail
  overfatness (Gaussian copula) as much as market cheapness — the
  panel tests the persistence of the gap, not just its sign. Row in
  results/h26_tail_reads.jsonl. Panel runs daily through Nov 2.
  day-2 (2026-10-20, via scanner/h26_tail_read.py, this cron):
  B45 model 12.23c, Kalshi 9/10 mid 9.5c → premium −2.73c; A57 model
  2.50c, Kalshi 2/3 mid 2.5c → premium +0.00c. Panel means (n=3):
  B45 −3.42c, A57 +0.07c — B45 trades FURTHER below the model while
  A57 sits dead on it; still against the predicted ≥+3c premium on
  both tails. Caveat stands (Flash red-team): a negative "premium"
  could be model tail overfatness (Gaussian copula) as much as market
  cheapness — the panel tests the persistence of the gap, not just
  its sign. Row in results/h26_tail_reads.jsonl. Panel runs daily
  through Nov 2. Stays TESTING.
  day-3 (2026-10-21, via scanner/h26_tail_read.py, this cron):
  B45 model 12.16c, Kalshi 9/10 mid 9.5c → premium −2.66c; A57 model
  2.46c, Kalshi 1/2 mid 1.5c → premium −0.96c. Panel means (n=4):
  B45 −3.23c, A57 −0.19c — B45 trades persistently below the model
  while A57 sits near it; still against the predicted ≥+3c premium
  on both tails. Caveat stands (Flash red-team): a negative
  "premium" could be model tail overfatness (Gaussian copula) as
  much as market cheapness — the panel tests the persistence of the
  gap, not just its sign. Row in results/h26_tail_reads.jsonl.
  Panel runs daily through Nov 2. Stays TESTING.
  day-4 (2026-10-22, via scanner/h26_tail_read.py, this cron): B45 model 12.08c, Kalshi 9/10 mid 9.5c → premium −2.58c; A57 model 2.43c, Kalshi 1/2 mid 1.5c → premium −0.93c. Panel means (n=5): B45 −3.10c, A57 −0.34c — B45 trades persistently below the model while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-5 (2026-10-23, via scanner/h26_tail_read.py, this cron): B45 model 11.74c, Kalshi 9/10 mid 9.5c → premium −2.24c; A57 model 2.38c, Kalshi 1/2 mid 1.5c → premium −0.88c. Panel means (n=6): B45 −2.96c, A57 −0.43c — B45 trades persistently below the model while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness — the panel tests the persistence of the gap, not just its sign. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-6 (2026-10-24, via scanner/h26_tail_read.py, this cron): B45 model 12.24c, Kalshi 7/8 mid 7.5c → premium −4.74c; A57 model 2.46c, Kalshi 1/2 mid 1.5c → premium −0.96c. Panel means (n=7): B45 −3.21c, A57 −0.51c — B45 trades FURTHER below the model (worst print yet) while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-7 (2026-10-25, via scanner/h26_tail_read.py, this cron): B45 model 12.26c, Kalshi 7/8 mid 7.5c → premium −4.76c; A57 model 2.56c, Kalshi 1/2 mid 1.5c → premium −1.06c. Panel means (n=8): B45 −3.40c, A57 −0.57c — B45 trades persistently below the model while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-8 (2026-10-26, via scanner/h26_tail_read.py, this cron): B45 model 13.40c, Kalshi 7/8 mid 7.5c → premium −5.90c; A57 model 2.56c, Kalshi 1/2 mid 1.5c → premium −1.06c. Panel means (n=9): B45 −3.68c, A57 −0.63c — B45 trades persistently below the model (worst print yet, −5.90c) while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-9 (2026-10-27, via scanner/h26_tail_read.py, this cron): B45 model 13.54c, Kalshi 7/8 mid 7.5c → premium −6.04c (worst print yet); A57 model 2.63c, Kalshi 1/2 mid 1.5c → premium −1.13c. Panel means (n=10): B45 −3.92c, A57 −0.68c — B45 trades persistently below the model while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.Panel means (n=10): B45 −3.92c, A57 −0.68c — B45 trades persistently below the model while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands (Flash red-team): a negative 'premium' could be model tail overfatness (Gaussian copula) as much as market cheapness. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-10 (2026-10-28, via scanner/h26_tail_read.py, this cron; egress tunnel restored first — the first attempt failed fail-loud on the down tunnel, self-healed via egress_ensure.sh): B45 model 13.60c, Kalshi 7/8 mid 7.5c → premium −6.10c (worst print yet); A57 model 2.30c, Kalshi 1/2 mid 1.5c → premium −0.80c. Panel means (n=11): B45 −4.12c, A57 −0.69c — B45 trades persistently below the model while A57 sits near/below it; still against the predicted ≥+3c premium on both tails. Caveat stands. Row in results/h26_tail_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-11 (2026-10-29, via scanner/h26_tail_read.py, this cron): B45 model 14.59c, Kalshi 10/11 mid 10.5c → premium −4.09c; A57 model 1.90c, Kalshi 1/2 mid 1.5c → premium −0.40c. Panel means (n=12): B45 −4.12c, A57 −0.67c — against the predicted ≥+3c on both. Window to Nov 2. Stays TESTING.
- **Verdict:** —

---

### H-024 — World Series Game 1 rest-vs-rust on the Brewers leg
- **Proposed:** 2026-10-17
- **Status:** STALE (2026-10-23 — the Game 1 pre-game dev read needs the S-012 paid pull (~1 Odds API credit, shared with H-019); the quota is exhausted (0 remaining) and Game 1 is tonight 8pm ET, so the single-shot test window closed with no data. Revivable for a later WS game only with a redesigned pre-game read.)
- **Market(s):** KXMLBGAME (WS Game 1, Oct 23, Brewers host)
- **Hypothesis:** Kalshi's Brewers Game 1 YES leg trades ≥2c rich vs
  devigged book consensus on the morning of Oct 23 — retail overweights
  "rested and ready" after the 8-day layoff (sweep clinched Oct 15,
  plus ALCS rain delays); books price the layoff as neutral-to-negative
  (pitching rhythm / rust).
- **Mechanism:** championship-layoff narrative draws recreational money
  to the rested favorite in Kalshi's retail-heavy game book, while books
  price off probable pitchers and rest days and hold the line. If
  Kalshi ≤ books on the MIL leg, the rest-narrative story dies — that
  flat/negative read falsifies it. (Different cut from H-019's
  across-games championship premium: Game-1-specific rest/rust
  narrative; pre-registered here as a nested sub-prediction inside
  H-019's sample.)
- **Test:** anchor WS Game 1 Fri Oct 23 (Brewers host; best record
  103-59). Morning ~9am PT Oct 23: Kalshi MIL Game 1 YES mid vs
  devigged book moneyline consensus via the S-012 path
  (scanner/mlb_game_pull.py; ~1 Odds API credit, shared with H-019's
  game-day pull — zero marginal infra). Metric: dev = Kalshi mid −
  devigged consensus on the MIL leg. Predicts ≥ +2c. REJECT if ≤ 0.
  Single-shot read; the verdict lands Oct 23.
- **Result:** —
- **Verdict:** —

---

### H-027 — Senate control market vs the seat ladder's implied P(R≥50)
- **Proposed:** 2026-10-19
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** CONTROLS-2026-R vs RSENATESEATS-27 (legs E50–E57 + A57)
- **Hypothesis:** Kalshi's Senate-control (R) price sits persistently
  ≥2c outside the control-probability interval implied by the
  RSENATESEATS-27 ladder's own YES mids.
- **Mechanism:** different market-maker sets quote the single
  headline control market vs the 15-leg ladder; retail flow
  concentrates in the control market while modelers trade the
  ladder; nobody enforces the mechanical link because the package
  trade ties up collateral sub-optimally. If the control mid stays
  inside the ladder-implied interval, the segmentation story dies —
  that contained read falsifies it. (Different cut from H-016/H-017's
  within-ladder Σ=100 reads and H-026's tails-vs-model: this is a
  derivative-vs-underlying structural parity test.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 19–Nov 2 via new
  scanner/h27_control_read.py (results/h27_control_reads.jsonl; this
  cron owns collection). Mechanical parity with the VP tiebreak as an
  interval: P(R control) = P(R≥51) + P(R=50)·P(R VP|50-50), so the
  ladder implies [ladder_lo, ladder_hi] where ladder_lo = Σ YES
  mids(E51..E57) + mid(A57) and ladder_hi = ladder_lo + mid(E50).
  Control mid = CONTROLS-2026-R YES mid ((YES bid + (1 − NO bid))/2).
  Metric: signed interval violation (positive = control above the
  band) over quotable days (~14). Predicts persistent |violation|
  ≥2c. REJECT if |mean| ≤1c. Fail-loud: any leg unfetchable or
  doubly-empty voids the day's read; deep-OTM legs with empty YES
  but quoted NO side count as YES bid 0.00 (flagged). Free (Kalshi
  only). Day-0 baseline today.
- **Result:** day-0 baseline (2026-10-19, via the new h27_control_read.py,
  this cron): ladder interval [29.0c, 40.5c] (E51 9.0 + E52 7.5 +
  E53 4.5 + E54 2.5 + E55 1.5 + E56 1.0 + E57 0.5 + A57 2.5 = 29.0;
  E50 11.5 → hi 40.5; E56/E57 via the explicit zero-YES-bid path);
  CONTROLS-2026-R mid 37.5c (bid 0.37 / no-bid 0.62 — quotable today,
  though the book was empty at an earlier check, so quotability
  varies) → violation 0.0c, inside the band, neutral on day 0. Row
  in results/h27_control_reads.jsonl. DESIGN CORRECTION (Argon review,
  pre-commit): the first draft tested point parity P(R≥50) vs the
  control mid, but the VP tiebreak makes the mechanical link an
  interval, not a point (E50's 11.5c would have swamped the 2c bar);
  the script now enforces the interval + fail-loud leg rules, and the
  superseded point-parity baseline row was removed from the file.
  day-1 (2026-10-20, via h27_control_read.py, this cron): ladder
  interval [28.0c, 40.5c] (E51 8.5 + E52 7.5 + E53 4.5 + E54 2.5 +
  E55 1.5 + E56 0.5 + E57 0.5 + A57 2.5 = 28.0; E50 12.5 → hi 40.5);
  CONTROLS-2026-R mid 36.5c (bid 0.36 / no-bid 0.63) → violation
  0.0c, inside the band, neutral on day 1 (day-0 was also 0.0c).
  Row in results/h27_control_reads.jsonl. Panel runs daily through
  Nov 2. Stays TESTING.
  day-2 (2026-10-21, via h27_control_read.py, this cron): ladder
  interval [22.0c, 32.5c] (E51 8.0 + E52 6.5 + E53 3.5 + E54 1.5 +
  E55 1.0 + E56 0.5 + E57 0.5 + A57 1.5 = 22.0; E50 10.5 → hi 32.5);
  CONTROLS-2026-R mid 34.5c (bid 0.34 / no-bid 0.65) → violation
  +2.0c — the FIRST violation (days 0–1 were 0.0c): the control leg
  now sits 2.0c ABOVE the ladder-implied interval. Mean |violation|
  (n=3) = 0.67c — far below the persistent ≥2c bar so far, but the
  first directional break. Row in results/h27_control_reads.jsonl.
  Panel runs daily through Nov 2. Stays TESTING.
  day-3 (2026-10-22, via h27_control_read.py, this cron): ladder interval [21.0c, 32.5c]; CONTROLS-2026-R mid 32.5c (bid 0.32 / no-bid 0.67) → violation 0.0c — yesterday's +2.0c first violation has REVERTED; the control leg sits exactly at the top of the interval. Mean |violation| (n=4) = 0.5c — far below the persistent ≥2c bar. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-4 (2026-10-23, via h27_control_read.py, this cron): ladder interval [21.0c, 32.5c]; CONTROLS-2026-R mid 32.5c (bid 0.32 / no-bid 0.67) → violation 0.0c — two flat days after the Oct 21 +2.0c print. Mean |violation| (n=5) = 0.4c — far below the persistent ≥2c bar. NOTE: two h27 rows landed today (the first attempt ran before the egress-tunnel restore, the re-run after); both read violation 0.0c — using the later row. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-5 (2026-10-24, via h27_control_read.py, this cron): ladder interval [22.5c, 34.0c] (E51 6.5 + E52 5.5 + E53 4.5 + E54 2.0 + E55 1.5 + E56 0.5 + E57 0.5 + A57 1.5 = 22.5; E50 11.5 → hi 34.0); CONTROLS-2026-R mid 34.5c (bid 0.34 / no-bid 0.65) → violation +0.5c — a half-cent touch above the band, not a break. Mean |violation| (n=6) = 0.42c — far below the persistent ≥2c bar. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-6 (2026-10-25, via h27_control_read.py, this cron): ladder interval [23.5c, 35.0c] (E51 7.5 + E52 5.5 + E53 4.5 + E54 1.5 + E55 1.5 + E56 1.0 + E57 0.5 + A57 1.5 = 23.5; E50 11.5 → hi 35.0); CONTROLS-2026-R mid 36.5c (bid 0.36 / no-bid 0.63) → violation +1.5c — a touch further above the band, still not a break. Mean |violation| (n=7) = 0.57c — far below the persistent ≥2c bar. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-7 (2026-10-26, via h27_control_read.py, this cron): ladder interval [24.0c, 35.5c] (E51 7.5 + E52 5.5 + E53 4.5 + E54 1.5 + E55 1.5 + E56 1.5 + E57 0.5 + A57 1.5 = 24.0; E50 11.5 → hi 35.5); CONTROLS-2026-R mid 36.5c (bid 0.36 / no-bid 0.63) → violation +1.0c — inside the band's edge, not a break. Mean |violation| (n=8, one read/day) = 0.63c — far below the persistent ≥2c bar. (File note: results/h27_control_reads.jsonl holds duplicate rows on Oct 19/23 — the panel counts one read per day.) Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-8 (2026-10-27, via h27_control_read.py, this cron): ladder interval [28.0c, 39.5c]; CONTROLS-2026-R mid 35.5c (bid 0.35 / no-bid 0.64) → violation 0.0c — back inside the band after yesterday's +1.0c edge touch. Mean |violation| (n=9, one read/day) = 0.56c — far below the persistent ≥2c bar. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.Mean |violation| (n=9, one read/day) = 0.56c — far below the persistent ≥2c bar. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-9 (2026-10-28, via h27_control_read.py, this cron): ladder interval [29.0c, 40.5c]; CONTROLS-2026-R mid 36.5c (bid 0.36 / no-bid 0.63) → violation 0.0c — inside the band. Mean |violation| (n=10, one read/day) = 0.50c — far below the persistent ≥2c bar. Row in results/h27_control_reads.jsonl. Panel runs daily through Nov 2. Stays TESTING.
  day-10 (2026-10-29, via h27_control_read.py, this cron): ladder interval [28.5c, 39.0c]; CONTROLS-2026-R mid 33.5c (bid 0.33 / no-bid 0.66) → violation 0.0c — inside the band. Mean |violation| (n=11, one/day) = 0.45c, far below the ≥2c bar. Window to Nov 2. Stays TESTING.
- **Verdict:** —

---

### H-028 — House control: Kalshi lags PMUS daily moves
- **Proposed:** 2026-10-19
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi House control vs PMUS House control
- **Hypothesis:** Kalshi's House-control mid lags PMUS's — on days
  PMUS moves ≥2c, Kalshi moves the same direction the next day
  (catch-up concordance ≥70%).
- **Mechanism:** PMUS's deeper flagship politics books discover price
  first on news; Kalshi's thinner control book follows with a lag;
  the contracts aren't fungible so the lag persists unarbitraged. If
  Kalshi moves independently (concordance ≤50%), the lag story dies —
  that flat result falsifies it. (Different cut from H-025's NBA
  cross-venue level read and T-001's Senate cross-check: this is
  House control, lead-lag timing, not level.)
- **Test:** anchor Nov 3 midterms. BLOCKER CLEARED 2026-10-19: Vinny
  pointed out the market exists under series CONTROLH (not the four
  probed variants) — CONTROLH-2026-D/R live and quotable. Daily ~9am
  PT both venues' House-control mids via scanner/s17_control_compare.py
  (Kalshi order book + PMUS gateway BBO; per-leg timestamps for the
  lag analysis); metric = sign concordance of Kalshi's day-t+1 change
  with PMUS's day-t change on ≥2c PMUS-move days; predicts ≥70%;
  REJECT if ≤50%. Free (Kalshi + PMUS gateway). Consumes S-017.
- **Result:** day-1 BASELINE (2026-10-20, via the new
  s17_control_compare.py, this cron; argon-reviewed over 5 rounds —
  per-leg timestamps, stub/wide-book rejection, structured bid/ask,
  interleaved sampling): Kalshi vs PMUS mids — House D 90.35 vs
  90.0 (dev +0.35c), House R 9.65 vs 10.5 (−0.85c); Senate R 36.5
  vs 37.5 (−1.0c), Senate D 63.5 vs 63.0 (+0.5c). Both venues agree
  within ~1c on day 1 — the lag test starts from a tight baseline,
  and the Senate side gives T-001 an executable cross-check
  (S-017's trial bar: slugs resolved + first dataset + consumed —
  S-017 → TRIAL, window to Oct 27). Row in
  results/s17_control_compare.jsonl. Daily reads through Nov 2.
  Stays TESTING.
  day-2 (2026-10-21, via s17_control_compare.py, this cron): Kalshi
  vs PMUS devs — House D +0.85c, House R −0.85c, Senate R −1.5c,
  Senate D −0.5c. Both venues still agree within ~1.5c; the lag
  test's trigger (a ≥2c PMUS-move day) has not fired yet, so no
  concordance observation. Daily reads through Nov 2. Stays TESTING.
  day-3 (2026-10-22, via s17_control_compare.py, this cron): Kalshi vs PMUS devs — House D −0.05c, House R −0.45c, Senate R −0.5c, Senate D 0.0c. Both venues agree within 0.5c; the lag test's trigger (a ≥2c PMUS-move day) has not fired yet, so no concordance observation. Daily reads through Nov 2. Stays TESTING.
  day-4 (2026-10-23, via s17_control_compare.py, this cron): Kalshi vs PMUS — House D 91.45 vs 91.0 (+0.45c), House R 8.95 vs 9.0 (−0.05c), Senate R 32.5 vs 34.0 (−1.5c), Senate D vs 66.0. Both venues agree within ~1.5c; the lag test's trigger (a ≥2c PMUS-move day) has not fired yet, so no concordance observation. Daily reads through Nov 2. Stays TESTING.
  day-5 (2026-10-24, via s17_control_compare.py, this cron): Kalshi vs PMUS — House D 90.85 vs 91.0 (−0.15c), House R 9.30 vs 9.0 (+0.30c), Senate R 34.5 vs 37.0 (−2.5c), Senate D 65.5 vs 64.0 (+1.5c). NOTE: PMUS Senate R moved +3.0c day-over-day (34.0 → 37.0) — a ≥2c PMUS-move day on the SENATE side, but the test's trigger is House control, and House PMUS was flat (91.0/9.0 both days), so still no House concordance observation. (Context only: Kalshi Senate R moved +2.0c the same day, 32.5 → 34.5 — same-day concordance, not a lag.) Daily reads through Nov 2. Stays TESTING.
  day-6 (2026-10-25, via s17_control_compare.py, this cron): Kalshi vs PMUS devs — House D +0.55c, House R −0.25c, Senate R −0.5c, Senate D −0.5c. Both venues agree within ~0.55c; the lag test's trigger (a ≥2c PMUS-move day on HOUSE control) has not fired yet, so still no concordance observation. Daily reads through Nov 2. Stays TESTING.
  day-7 (2026-10-26, via s17_control_compare.py, this cron): Kalshi vs PMUS devs — House D +0.35c, House R −0.45c, Senate R −0.5c, Senate D −0.5c. Both venues agree within ~0.5c; the lag test's trigger (a ≥2c PMUS-move day on HOUSE control) has not fired yet, so still no concordance observation. Daily reads through Nov 2. Stays TESTING.
  day-8 (2026-10-27, via s17_control_compare.py, this cron): Kalshi vs PMUS devs — House D +0.75c, House R −0.40c, Senate R −2.5c, Senate D +1.0c. NOTE: PMUS House D has now sat pinned at 90.0 (90/90 locked book) for three straight days (Oct 25–27) — the PMUS House book is a stub, not a discovery venue, so the ≥2c PMUS-move trigger on House control has not fired and may not fire before Nov 3; the lag test's trigger remains unfired, so still no concordance observation. Kalshi House D moved 90.35 → 90.75 (+0.4c) while PMUS sat. Daily reads through Nov 2. Stays TESTING.Kalshi House D moved 90.35 → 90.75 (+0.4c) while PMUS sat. Daily reads through Nov 2. Stays TESTING.
  day-9 (2026-10-28, via s17_control_compare.py, this cron): Kalshi vs PMUS devs — House D +0.05c, House R −0.15c, Senate R −1.5c, Senate D +0.5c. NOTE: PMUS House D moved 90.0 → 91.0 (91/91) — UNPINNED after three straight days at 90.0 — but the day-over-day move is only +1.0c, below the ≥2c trigger, so still no House concordance observation. Kalshi House D 91.05. (Context: PMUS Senate R moved 37.0 → 38.0, +1.0c, also below trigger.) Daily reads through Nov 2. Stays TESTING.
  day-10 (2026-10-29, via s17_control_compare.py, this cron): Kalshi vs PMUS devs — House D +0.25c (91.25 vs 91.0), House R +0.95c (8.95 vs 8.0), Senate R +0.5c (33.5 vs 33.0), Senate D +0.5c (66.5 vs 66.0). PMUS House D flat at 91.0, below the ≥2c trigger — still no House concordance observation. Window to Nov 2. Stays TESTING.
- **Verdict:** —

---

### H-029 — FOMC decision legs: market-maker size withdrawal into the decision
- **Proposed:** 2026-10-20
- **Status:** REJECTED (2026-10-27 — see Verdict)
- **Market(s):** KXFEDDECISION-26OCT (H25/H0 — the only two-sided legs)
- **Hypothesis:** top-of-book YES-bid SIZE on H0/H25 contracts ≥40% from the Oct 20–22 baseline by Oct 26–27, while spreads stay glued ≤1.5c — makers pull size ahead of the binary jump rather than widening.
- **Mechanism:** H-018's spreads have sat at 1.0c through 5 blackout days (Oct 17–20) — if makers managed jump risk via spreads, they'd have widened by now; with spreads pinned at the 1c minimum increment, the remaining margin is depth. Flash triage 20/20: "flawless microstructural grounding." If size is flat into the decision, the withdrawal story dies — that flat result falsifies it. (Different cut from H-018's SPREADS and H-020's LEVEL drift: this is DEPTH.)
- **Test:** anchor the Oct 27–28 FOMC meeting (decision Oct 28 2pm ET; blackout Oct 17–27 per S-011). Daily ~9am PT Oct 20–27 via the extended hypothesis_reads.py --h18 (book_depth records top-of-book YES-bid size; a complete YES-bid withdrawal records size 0, not missing — that IS the signal). Baseline window Oct 20–22 vs decision-week Oct 26–27. Metric: median top-of-book YES-bid size per window on H25/H0. Predicts ≥40% contraction. REJECT if contraction ≤10%. Free (Kalshi only).
- **Result:** day-1 baseline (2026-10-20, via the extended --h18, this cron): H25 YES-bid size 2,702 contracts (bid 12/ask 13), H0 167,674 contracts (bid 87/ask 88). Baseline window Oct 20–22; decision-week Oct 26–27. Row in results/h18_fed_spreads.jsonl (bid_size field). Stays TESTING.
  day-2 (2026-10-21, via the extended --h18, this cron): H25 YES-bid size 42,000 contracts (bid 12/ask 13), H0 134,542 (bid 87/ask 88) — H25 depth jumped 15x overnight (2,702 → 42,000) while H0 eased ~20% (167,674 → 134,542); no uniform withdrawal yet. Baseline window Oct 20–22; the decision-week read (Oct 26–27) tests the ≥40% contraction. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-3 (2026-10-22, via the extended --h18, this cron): H25 YES-bid size 31,624 contracts (bid 7/ask 8), H0 84,257 (bid 92/ask 93) — H25 depth eased from day-2's 42,000 while H0 eased from 134,542; no uniform withdrawal yet. Baseline window Oct 20–22 complete; the decision-week read (Oct 26–27) tests the ≥40% contraction. Row in results/h18_fed_spreads.jsonl. Stays TESTING.
  day-4 (2026-10-23, via the extended --h18, this cron): H25 YES-bid size 26 contracts (bid 7/ask 8) — COLLAPSED from 31,624 yesterday (−99.9%); H0 22,288 (bid 91/ask 92) — down from 84,257 (−74%). The ≥40% contraction bar is blown past on both legs — but the baseline was volatile (H25: 2,702 → 42,000 → 31,624 → 26), so this reads as much like quote churn on a 7.5c leg as like the predicted uniform pre-decision withdrawal. The decision-week read (Oct 26–27) is the real test. Row in results/h18_fed_spreads.jsonl (bid_size field). Stays TESTING.
  day-5 (2026-10-24, via the extended --h18, this cron): H25 YES-bid size 19,130 contracts (bid 6/ask 7) — rebounded from yesterday's 26; H0 67,500 (bid 92/ask 93) — up from 22,288. The size series is quote churn, not a uniform withdrawal. The decision-week read (Oct 26–27) is the real test. Row in results/h18_fed_spreads.jsonl (bid_size field). Stays TESTING.
  day-6 (2026-10-25, via the extended --h18, this cron): H25 YES-bid size 40,497 contracts (bid 5/ask 6) — up from 19,130; H0 144,539 (bid 93/ask 94) — up from 67,500. Sizes rebounded on BOTH legs; the series remains quote churn, not a uniform withdrawal. The decision-week read (Oct 26–27) is the real test. Row in results/h18_fed_spreads.jsonl (bid_size field). Stays TESTING.
  day-7 (2026-10-26, via the extended --h18 — see H-018's entry): H25 YES-bid size 18,715 contracts, H0 80,817 — both down ~44–54% vs the Oct 25 rebound, but the series remains quote churn, not a uniform withdrawal.
  day-8 / DECISION-WEEK CLOSE (2026-10-27, via the extended --h18, this cron): H25 YES-bid size 129,370 contracts (bid 6/ask 7) — up 7x from yesterday's 18,715; H0 254,618 (bid 93/ask 94) — up 3x from 80,817. VERDICT MATH: baseline window Oct 20–22 medians — H25 31,624, H0 134,542; decision-week Oct 26–27 medians — H25 74,042 (+134%), H0 167,717 (+25%). Both legs EXPANDED into the decision, the opposite of the predicted ≥40% contraction — the contraction is ≤10% on neither leg (it is negative).
- **Verdict:** REJECTED 2026-10-27 — top-of-book YES-bid size EXPANDED into the decision week (H25 median +134%, H0 median +25% vs the Oct 20–22 baseline), the opposite of the predicted ≥40% contraction. The depth series (H25: 2,702 → 42,000 → 31,624 → 26 → 19,130 → 40,497 → 18,715 → 129,370) is quote churn with a decision-week blowout, not a withdrawal: with spreads pinned at the 1c minimum, makers manage the binary jump by churning size, not by pulling it. The withdrawal story is dead.

---

### H-030 — Fed hold leg: Kalshi vs PMUS cross-venue gap into the decision
- **Proposed:** 2026-10-20
- **Status:** REJECTED (2026-10-29) (collection active since 2026-10-20 via new scanner/h30_fed_xvenue.py — this cron)
- **Market(s):** Kalshi KXFEDDECISION-26OCT-H0 vs PMUS rdc-usfed-fomc-2026-10-28-nochng
- **Hypothesis:** Kalshi's H0 (hold) YES mid sits persistently ≥1.5c away from PMUS's no-change mid (same direction) over Oct 20–28 — the two venues' Fed books are quoted by different maker sets and nobody enforces the parity.
- **Mechanism:** Kalshi's Fed book is retail-heavy (H-020's dovish-drift test); PMUS's rdc macro book draws a different crowd; the contracts aren't fungible so the gap persists unarbitraged. Flash triage 18/20: "completely unblocked, high-falsifiability cross-venue basis test." If |dev| ≤ 0.5c throughout, the segmentation story dies — that tight read falsifies it. (Different cut from H-018/H-020's Kalshi-INTERNAL reads and T-010's Kalshi-vs-professional-FedWatch: this is retail-venue parity.)
- **Test:** anchor the Oct 28 2pm ET decision. Daily ~9am PT Oct 20–28 via scanner/h30_fed_xvenue.py (Kalshi H0 mid via order book + PMUS no-change BBO mid; stub/wide books rejected, zero-bid legs voided). Metric: mean |dev| over ~9 days, dev = Kalshi H0 mid − PMUS no-change mid. Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS keyless gateway /bbo). Day-1 today.
- **Result:** day-1 (2026-10-20, via the new h30_fed_xvenue.py, this cron; argon-reviewed): Kalshi H0 mid 87.5c (87/88) vs PMUS no-change 86.5c → dev +1.0c — between the 0.5c reject bar and the 1.5c predict bar, neutral on day 1. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-2 (2026-10-21, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 87.5c (87/88) vs PMUS no-change 88.5c → dev −1.0c — flipped sign from day-1 (+1.0c); mean |dev| (n=2) = 1.0c, between the 0.5c reject bar and the 1.5c predict bar, neutral. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-3 (2026-10-22, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 92.5c (92/93) vs PMUS no-change 91.5c → dev +1.0c — both venues repriced the hold leg up on the overnight H25 collapse (Kalshi 87.5→92.5, PMUS 88.5→91.5), confirming the move is macro repricing, not a Kalshi book artifact. Mean |dev| (n=3) = 1.0c, between the 0.5c reject bar and the 1.5c predict bar, neutral. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-4 (2026-10-23, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 91.5c (91/92) vs PMUS no-change 92.5c (92/93) → dev −1.0c — flipped sign again (day-1 +1.0c, day-2 −1.0c, day-3 +1.0c, day-4 −1.0c); mean |dev| (n=4) = 1.0c, between the 0.5c reject bar and the 1.5c predict bar, neutral. The two venues track each other within a cent of wobble. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-5 (2026-10-24, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 92.5c (92/93) vs PMUS no-change 92.5c (92/93) → dev 0.0c — the first zero-dev day; mean |dev| (n=5) = 0.8c, between the 0.5c reject bar and the 1.5c predict bar, trending toward the reject band. The two venues track each other within a cent of wobble. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-6 (2026-10-25, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 93.5c (93/94) vs PMUS no-change 93.5c (93/94) → dev 0.0c — the second zero-dev day; mean |dev| (n=6) = 0.67c, between the 0.5c reject bar and the 1.5c predict bar, trending toward the reject band. The two venues track each other within a cent of wobble. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-7 (2026-10-26, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 93.5c (93/94) vs PMUS no-change 93.5c (93/94) → dev 0.0c — the third zero-dev day; mean |dev| (n=7) = 0.57c, between the 0.5c reject bar and the 1.5c predict bar, trending toward the reject band. The two venues track each other within a cent of wobble. Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-8 (2026-10-27, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 93.5c (93/94) vs PMUS no-change 93.5c (93/94) → dev 0.0c — the fourth zero-dev day; mean |dev| (n=8) = 0.50c — exactly AT the ≤0.5c reject bar. The window runs through the Oct 28 decision; the verdict lands on tomorrow's decision-day read (a 0.0c day confirms the REJECT at 0.44c; a 1.0c day leaves it between the bars). Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.The window runs through the Oct 28 decision; the verdict lands on tomorrow's decision-day read (a 0.0c day confirms the REJECT at 0.44c; a 1.0c day leaves it between the bars). Row in results/h30_fed_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-9 (2026-10-28, DECISION-DAY morning, via h30_fed_xvenue.py, this cron): Kalshi H0 mid 94.5c (94/95) vs PMUS no-change 94.5c (94/95) → dev 0.0c — the fifth zero-dev day; mean |dev| (n=9) = 0.44c — now BELOW the ≤0.5c reject bar on the panel mean. VERDICT HELD for the post-decision read: the decision (2pm ET today) could move the panel, so the verdict fires on the post-decision read (watch afternoon cycle / tomorrow's run), not on this pre-decision morning read. Row in results/h30_fed_xvenue.jsonl. Stays TESTING.
  2026-10-29 (void row, via h30_fed_xvenue.py, this cron): both October books settled/empty — Kalshi H0 None, PMUS no-change None. Last quotable read Oct 28 morning dev 0.0c. Panel n=9 quotable mornings, mean |dev| 0.44c. VERDICT below.
- **Verdict:** REJECTED — panel n=9 quotable mornings, mean |dev| 0.44c, below the ≤0.5c reject bar; five of the last six reads were exactly 0.0c, and both October books settled before any post-decision quote existed. Kalshi and PMUS hold legs tracked each other to the cent into the decision; there is no cross-venue hold-leg gap to trade.

---

### H-031 — Ningbo Open home-nation premium: Polymarket vs Kalshi (retargeted revival)
- **Proposed:** 2026-10-20 (revival of today's triaged-out Candidate C, retargeted on Vinny's objection)
- **Status:** INCONCLUSIVE (2026-10-25 — tournament over, treatment n=0; see Verdict)
- **Market(s):** Polymarket (international) Ningbo Open match markets vs Kalshi KXWTAMATCH, same matches
- **Correction record:** Candidate C was drafted venue-locked to Kalshi and Flash killed it 1/5 on demographics ("Kalshi US-only, no Chinese retail flow"). Vinny's objection 2026-10-20: the event is bettable on BOTH venues (verified live: 30 open Kalshi KXWTAMATCH Ningbo markets; Polymarket Gamma lists "Ningbo Open" match events incl. Guo Hanyu). The demographic point is valid for Kalshi's account base but argues for RETARGETING, not killing: Polymarket international's user base is global, so the home-nation mechanism is coherent there. The Odds-API-quota falsifiability objection also dissolves: the cross-venue read is free.
- **Hypothesis:** during the Ningbo Open (Oct 20–25), Polymarket prices on Chinese-player legs sit systematically rich vs Kalshi's prices on the same legs, while non-Chinese legs show no such premium.
- **Mechanism:** home-nation retail bias concentrated on the global venue; Kalshi's US account base doesn't share it, so the bias shows up as a nationality-split cross-venue gap rather than a level premium on either venue alone.
- **Test:** daily Oct 20–25. Per match: dev = PM price − Kalshi mid for the same player leg; split legs by player nationality (Chinese vs not). Classification is at MATCH level (Argon 2026-10-21: in a binary match dev_A + dev_B ≈ 0, so leg-level buckets contaminate each other — a CN leg's opponent mirrors it into the control, and CN-vs-CN matches cancel inside the treatment). Treatment: signed dev of the Chinese leg in exactly-one-Chinese matches. Control: one |dev| per zero-Chinese match. CN-vs-CN matches excluded. Predicts treatment mean dev ≥ +2c AND control mean |dev| ≤ 1c. REJECT if treatment mean dev ≤ +0.5c. INCONCLUSIVE if fewer than 4 Chinese-player matches are observable (sample risk is real: Guo Hanyu may be the only Chinese singles player, and early rounds are already played). Free (Kalshi + Polymarket Gamma public API).
- **Result:** day-1 (2026-10-21, via the new scanner/h31_ningbo_read.py,
  this cron; argon-reviewed over 4 rounds — all BLOCKERs fixed
  pre-commit): 4 paired matches, all zero-Chinese-player —
  Eala/Shnaider, Jovic/Paolini, Rybakina/Kudermetova, Kawa/Bencic;
  control mean |dev| 0.69c (max |dev| 1.0c), inside the ≤1c band.
  Chinese-player matches: n=0 (no Chinese singles players in the
  paired set; Guo Hanyu is doubles-only on Gamma and Kalshi lists
  no doubles legs) — the INCONCLUSIVE condition (<4 Chinese-player
  matches) holds on day 1. MEASUREMENT LESSONS: the first run
  paired RESOLVED/duplicate Gamma events (stale 0/100 prices, devs
  up to +89.5c); the script now filters to upcoming matches only
  (startTime > now) and the main match-winner market (question ==
  event title) — the contaminated 50 rows were wiped before the
  clean read. Argon v2/v3 (2026-10-21) caught deeper issues
  pre-commit: (1) signed leg-level means cancel by construction in
  binary matches — classification is now at match level (treatment
  = Chinese leg of exactly-one-Chinese matches; control = one
  |dev| per zero-Chinese match; CN-vs-CN excluded; ledger Test
  corrected the same turn); (2) no PM-side spread gate —
  outcomePrices falls back to last-trade on illiquid books, now
  gated at 0 < bid ≤ ask < 1 with spread ≤ 5c like the Kalshi side;
  (3) Kalshi occurrence_datetimes go stale on reschedules (three
  Ningbo events still carried Oct 21 08:00Z vs Gamma's Oct 22
  05:00–11:00Z) — pairing now checks event-date agreement within
  2 days. Row set in results/h31_ningbo.jsonl. Tournament runs
  through Oct 25; daily reads continue. Stays TESTING.
  day-2 (2026-10-22, via scanner/h31_ningbo_read.py, this cron): Chinese-player matches n=0 (still none — Guo Hanyu is doubles-only; the INCONCLUSIVE trajectory continues); control matches n=2 (Bejlek/Bouzkova, Fernandez/Alexandrova), mean |dev| 0.88c, inside the ≤1c band. Venues agree. Tournament runs through Oct 25; daily reads continue. Stays TESTING.
  day-3 (2026-10-23, via scanner/h31_ningbo_read.py, this cron): Chinese-player matches n=0 (still none — the INCONCLUSIVE trajectory continues); control matches n=1 (Fernandez vs Bouzkova, today's Ningbo QF — PM 50.5 vs Kalshi 48.5 → dev +2.00c; Bouzkova PM 49.5 vs Kalshi 50.0 → −0.50c), mean |dev| 1.25c — slightly above the ≤1c band on a single match. NOTE: the file also picked up 2 unpaired doubles rows (Krawczyk/Stollar vs Eikeri/Gleason — Kalshi lists no doubles legs, so they're unpaired noise, excluded from the paired set). Tournament runs through Oct 25 (final); daily reads continue. Stays TESTING.
  day-4 (2026-10-24, via scanner/h31_ningbo_read.py, this cron): Chinese-player matches n=0 (still none — the INCONCLUSIVE trajectory continues); fully-paired matches n=0 — Kalshi lists only 2 Ningbo markets today and neither paired with a Gamma event (vs 1–4 paired on prior days; pairing failure reason not yet diagnosed — possibly the QF/SF date encoding). Tournament final tomorrow (Fernandez vs Rybakina, Oct 25 09:00Z per /events) is the last chance for a paired read. Stays TESTING.
  day-5 / FINAL (2026-10-25, via scanner/h31_ningbo_read.py, this cron): tournament OVER — Kalshi lists 0 Ningbo markets today (final played 09:00Z), Gamma lists 2 Ningbo events but nothing pairs. Chinese-player matches n=0 for the fifth straight day; fully-paired matches n=0. Final tally: treatment n=0 across all 5 days (Guo Hanyu doubles-only; no Chinese singles player ever appeared in a paired match), control matches 4+2+1+0+0 = 7 with mean |dev| inside/near the ≤1c band (0.69c / 0.88c / 1.25c / — / —). The INCONCLUSIVE trigger (<4 Chinese-player matches) holds: the test never got a treatment observation, so neither the premium nor its absence was measured. The control read stands as a venue-agreement datum (Kalshi vs Gamma agree within ~1c on WTA matches), not as evidence about home-nation bias.
- **Verdict:** INCONCLUSIVE 2026-10-25 — zero treatment observations across the tournament; the home-nation mechanism was never testable on this draw (no Chinese singles player in a paired match). Revivable only on a draw that actually contains Chinese singles players, with the pairing lesson (upcoming-only + main-market filter) carried over.

---

### H-032 — WS series legs: Kalshi vs PMUS cross-venue gap on post-game mornings
- **Proposed:** 2026-10-21
- **Status:** REJECTED (2026-10-29) (promoted 2026-10-24 — collection active; Flash-triage winner #1, 2026-10-21: 16/20)
- **Market(s):** Kalshi KXMLB-26 vs PMUS WS winner
  (tec-mlb-champ-2026-09-27-{mil,tb}, resolved slugs from S-009)
- **Hypothesis:** on the mornings after each World Series game
  (Oct 24–Nov 1), |Kalshi series mid − PMUS series mid| ≥ 1.5c on
  the MIL/TB legs — the two venues' futures books reprice at
  different speeds overnight after games.
- **Mechanism:** venue segmentation + differential repricing speed:
  WS games end late (often post-11pm ET); Kalshi's overnight book
  suffers maker withdrawal and un-canceled passive retail quotes
  while PMUS flagship books (maker rebate, deeper) reprice; the
  contracts aren't fungible so the morning gap persists
  unarbitraged. If |dev| ≤ 0.5c on post-game mornings, the
  segmentation story dies — that tight read falsifies it.
  (Different cut from H-015's Kalshi-vs-books pennant momentum and
  H-016's Kalshi-internal adding-up: this is cross-venue series
  legs, overnight timing.)
- **Test:** anchor WS Games 1–7 (Oct 23–31; MIL hosts G1–2, TB
  hosts G3–5). Mornings Oct 24–Nov 1 after each played game (~9am
  PT): dev = Kalshi KXMLB-26 YES mid − PMUS WS-winner BBO mid per
  team (PMUS side via the S-009 /bbo path; Kalshi side via the
  --h14 reads). Metric: mean |dev| over ~4–7 post-game mornings.
  Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS keyless
  gateway). Collection starts Oct 24 (this cron).
- **Result:** day-1 (2026-10-24, post-Game-1 morning read, this cron): WS Game 1 went to MIL 3-2 last night (verified via press). Kalshi MIL 72.5 (72/73) vs PMUS MIL 72.5 (72/73) → dev 0.0c; Kalshi TB 27.5 (27/28) vs PMUS TB 27.5 (27/28) → dev 0.0c. Mean |dev| 0.0c — the two venues repriced IDENTICALLY overnight after Game 1, against the predicted ≥1.5c morning gap on day 1. One game does not kill the panel (G2–G7 to come), but the overnight-withdrawal story did not show up where it should have been cleanest (a home-team Game 1 win). Row in results/h32_ws_xvenue.jsonl. Daily reads Oct 24–Nov 1. Stays TESTING.
  day-2 (2026-10-25, post-Game-2 morning read, this cron): WS Game 2 went to MIL 5-4 last night (verified via press; MIL leads 2-0). Kalshi MIL 84.0 (84/84) vs PMUS MIL 84.0 (84/84) → dev 0.0c; Kalshi TB 16.0 (16/16) vs PMUS TB 16.0 (16/16) → dev 0.0c. Mean |dev| 0.0c for the second straight post-game morning — the two venues repriced identically overnight after BOTH games, against the predicted ≥1.5c morning gap. Panel mean (n=2) = 0.0c. Row in results/h32_ws_xvenue.jsonl. Daily reads Oct 24–Nov 1. Stays TESTING.
  2026-10-26: no read today — no World Series game last night (G3 tonight at TB). Next post-game morning read Oct 27 after G3. Panel mean (n=2) = 0.0c. Daily reads Oct 24–Nov 1. Stays TESTING.
  day-3 (2026-10-27, post-Game-3 morning read, this cron): WS Game 3 went to MIL 10-1 last night (verified via press; MIL leads 3-0). Kalshi MIL 96.0 (96/96) vs PMUS MIL 96.0 (96/96) → dev 0.0c; Kalshi TB 4.5 (4/5) vs PMUS TB 4.0 (4/4) → dev +0.5c. Mean |dev| 0.25c — the third straight post-game morning at or near zero. Panel mean (n=3) = 0.08c — far below the predicted ≥1.5c morning gap, trending toward the ≤0.5c reject band. Row in results/h32_ws_xvenue.jsonl. Daily reads Oct 24–Nov 1. Stays TESTING.Panel mean (n=3) = 0.08c — far below the predicted ≥1.5c morning gap, trending toward the ≤0.5c reject band. Row in results/h32_ws_xvenue.jsonl. Daily reads Oct 24–Nov 1. Stays TESTING.
  day-4 (2026-10-28, post-Game-4 morning read, this cron): WS Game 4 went to TB 4-3 in 12 innings last night (verified via ESPN scoreboard; MIL leads 3-1). Kalshi MIL 91.0 (91/91) vs PMUS MIL 91.0 (91/91) → dev 0.0c; Kalshi TB 8.5 (8/9) vs PMUS TB 10.0 (10/10) → dev −1.5c. Mean |dev| 0.75c — the first non-trivial morning gap, all on the TB leg. Panel mean (n=4) = 0.25c — still far below the predicted ≥1.5c morning gap. Row in results/h32_ws_xvenue.jsonl. Daily reads Oct 24–Nov 1. Stays TESTING.
  2026-10-29 (day-5, post-G5, this cron): VOID — both venues' WS-winner books settled/closed (series MIL 4-1, Oct 28), no quotable mids. Panel n=4 post-game mornings (G1–G4), mean |dev| 0.25c. Void row with nulls + note in results/h32_ws_xvenue.jsonl. VERDICT below.
- **Verdict:** REJECTED — panel n=4 post-game mornings (G1–G4), mean |dev| 0.25c, inside the ≤0.5c reject bar; the series ended before any gap appeared (the largest single morning gap was 0.75c on TB after G4). Kalshi and PMUS series legs agreed to the cent on three of four mornings; no cross-venue series-level gap exists on post-game mornings.

---

### H-033 — December FOMC legs: overreaction to the October decision
- **Proposed:** 2026-10-21
- **Status:** INCONCLUSIVE (2026-10-29 — window closed, benchmark dead)
  clean 3-read macro test of retail event extrapolation vs the
  professional rates market)
- **Market(s):** KXFEDDECISION-26DEC (December meeting) vs CME
  FedWatch December hike probability (S-003)
- **Hypothesis:** Kalshi's December FOMC decision legs overreact to
  the October 28 decision — |Δ(Kalshi Dec-hike mid − FedWatch Dec
  hike prob)| ≥ 3c between the Oct 27 baseline and Oct 29, as
  retail extrapolates the realized October outcome while FedWatch
  anchors to fed funds futures.
- **Mechanism:** recency/over-extrapolation in Kalshi's retail-heavy
  Fed book vs the professional rates market. If |Δdev| ≤ 1c, the
  overreaction story dies — that tight read falsifies it.
  (Different cut from H-018/H-020's October-meeting reads and
  H-030's October cross-venue parity: this is inter-meeting
  conditional-expectation elasticity.)
- **Test:** anchor the Oct 28 2pm ET decision (verified 2026-10-21
  via web search). Oct 27 9am PT baseline, Oct 28 3pm PT
  (post-decision/presser), Oct 29 9am PT: dev = Kalshi Dec-hike
  YES mid − CME FedWatch December hike probability (S-003
  fedwatch_pull.py; note: FRED was down for maintenance Oct 21 —
  retry if the package still fails). Metric: |dev_Oct29 −
  dev_Oct27|. Predicts ≥ 3c. REJECT if ≤ 1c. Free (Kalshi +
  S-003). Requires the December KXFEDDECISION event to be listed —
  verify day-1 (Oct 27 run), fail cleanly if not. Collection starts
  Oct 27 (this cron).
- **Result:** 2026-10-27 (day-0 baseline, this cron): December event verified listed (KXFEDDECISION-26DEC; legs H26/H25/H0/C25/C26). Kalshi Dec-H25 YES mid 73.5c (bid 73 / no-bid 26 → ask 74, 1c spread — tight quote). FedWatch December hike probability PENDING — fedwatch_pull.py pulls only the October meeting and today's CME fetch failed twice (HTTP/2 stream resets); the December leg of the baseline lands on the first successful CME pull (the cme-fedwatch package pulls all meetings, so the December prob comes from the same package with a different meeting date). Baseline is partial until the FedWatch side lands; the Oct 28 post-decision and Oct 29 reads complete the 3-read design. Stays TESTING.Baseline is partial until the FedWatch side lands; the Oct 28 post-decision and Oct 29 reads complete the 3-read design. Stays TESTING.
  2026-10-28 (decision-day morning note, this cron): the Oct 28 3pm PT post-decision read is owned by the 2h thesis-watch afternoon cycle (flagged handoff — this cron runs pre-decision at 8:46am PT and cannot take it); the Oct 29 9am PT read lands in tomorrow's run. FedWatch December leg still pending on the CME fetch (failed again today on HTTP/2 resets); the Oct 27 Kalshi Dec-H25 baseline (73.5c) stands. Decision TODAY 2pm ET + presser 2:30pm ET. Stays TESTING.
  2026-10-29 (partial, this cron): Kalshi Dec-H25 mid 76.5c (bid 76 / no-bid 23 → ask 77), up from the Oct 27 baseline 73.5c (+3c across the decision). FedWatch December leg STILL pending (fedwatch_pull.py failed again Oct 29 on CME HTTP/2 resets) — the baseline dev remains uncomputable. Attribution (S-024 consumption): the Warsh Oct 28 presser (hold + December-hike lean in Q&A) drove the Dec-hike leg's +3c move. Stays TESTING; the overreaction metric needs the FedWatch side.
2026-10-29 (cleanup, hard-window enforcement): window Oct 27-29 closed. Kalshi Dec-H25 moved 73.5c to 76.5c (+3c across the decision, Warsh presser attribution via S-024), but the FedWatch December leg never arrived (CME HTTP/2 failures through Oct 29), so the overreaction metric |dev_Oct29 - dev_Oct27| is uncomputable. Same pattern as H-018/H-030: benchmark dead -> INCONCLUSIVE, not extended.
- **Verdict:** INCONCLUSIVE 2026-10-29 — benchmark dead: FedWatch December leg never arrived, overreaction metric uncomputable, window closed. Kalshi leg moved +3c, attribution via S-024 stands, but the test cannot be scored. Lesson in learnings.md.


---

### H-034 — Kalshi vs Polymarket-international NFL game moneylines
- **Proposed:** 2026-10-22
- **Status:** REJECTED (2026-10-26 — panel mean |dev| 0.32c over 11 games, inside the ≤0.5c reject bar; see Verdict)
- **Market(s):** Kalshi KXNFLGAME vs Polymarket international NFL game moneylines (Gamma public API)
- **Market(s):** Kalshi KXNFLGAME vs Polymarket international NFL game moneylines (Gamma public API)
- **Hypothesis:** |Kalshi YES mid − Gamma moneyline mid| ≥1.5c (mean) on NFL game moneylines in pre-kickoff reads, TNF Oct 22 + Week 8 slate Oct 25–26.
- **Mechanism:** venue segmentation; Kalshi's US-persons-only retail book vs Polymarket international's global (crypto-native) book; different maker sets; contracts not fungible so the gap persists unarbitraged. If |dev| ≤0.5c, the segmentation story dies — that tight read falsifies it. (Different cut from H-025's PMUS-US NBA futures and H-031's Gamma tennis: this is Gamma on liquid US sports game moneylines, short-horizon.)
- **Test:** anchor TNF NE@CHI tonight Oct 22 5:15pm PT + Week 8 slate Oct 25–26 (from catalysts.md). Pre-kickoff reads (~3h out): dev = Kalshi YES mid − Gamma main-market mid per leg (Gamma per-game events, slug pattern nfl-{away}-{home}-{date}; NE-CHI verified today — event nfl-ne-chi-2026-10-23, main "Patriots vs. Bears" moneyline market with [Patriots, Bears] outcomes; probe Week 8 per-game slugs at collection, fail cleanly on miss). Metric: mean |dev| over ~10–15 games. Predicts ≥1.5c. REJECT if ≤0.5c. Free (Kalshi + Gamma keyless). Collection starts today (this cron).
- **Counterparty:** the other venue's book. **Why-it-survives:** not fungible, no cross-venue arb; Gamma's global user base vs Kalshi's US-only (different flow). **Economics:** NFL game legs are Kalshi's most liquid; 1.5c edge, 100+ contracts → $1.50+ EV at 5% sizing. Free collection.
- **Result:** 2026-10-23 (day-1 setup, promoted to TESTING): ANCHOR AMENDED — the TNF NE@CHI pre-game read never fired (the Oct 22 run did not run it; the game played last night), so TNF is dropped; the Week 8 slate Oct 25–26 is the sample (13 games). All 13 Gamma per-game slugs resolve with live moneyline markets (nfl-{away}-{home}-{date}; verified today: 12/13 on first probe, the 13th is nfl-la-lv-2026-10-25 — LA not LAR). Pre-kickoff reads (~3h out) fire on the Oct 25/26 runs (this cron). Sample: 13 games × 2 legs.
  2026-10-24: no read today (no Week 8 game kicks today — the slate is Oct 25–26). Pre-kickoff reads (~3h out) fire on the Oct 25/26 runs (this cron). Note: today's Gamma probes for the WS-game candidate (Candidate A) confirmed the Gamma per-game slug pattern works for MLB too (mlb-tb-mil-2026-10-24 resolves) — same pairing discipline applies. Stays TESTING.
  2026-10-25 (day-1 read, this cron): Week 8 Sunday slate, 10 games × 2 legs = 20 legs (PIT@NO excluded — kicked 6:30am PT, before the read). Mean |dev| 0.30c — inside the ≤0.5c reject band on day 1 (14/20 legs exactly 0.0c). TIMING DEVIATION: the 10am-PT games read at ~1h out, not the designed ~3h out (the 8:46am PT run lands ~1h before the 10am slate); the 1:25pm-PT games read at ~4h out. The near-zero devs also carry a Gamma caveat: Gamma outcomePrices are last-trade prices, not BBOs, and 14 exact-0.0c prints suggest Gamma's NFL moneyline prices track/mirror the same consensus rather than offering independent discovery — the day-2 read (MNF KC@SEA, Oct 26) plus the timing split (1h vs 4h) will show whether the tightness is timing or venue structure. Rows in results/h34_nfl_xvenue.jsonl (the first probe's 20 dev-None rows, from the short-name mapping miss, were wiped before the clean rerun). Stays TESTING.
  2026-10-26 (day-2 read, this cron): CORRECTION — the planned MNF read was NOT KC@SEA: KC@SEA was the Sunday-night game Oct 25 (SEA won 20-3), and its Gamma event (nfl-kc-sea-2026-10-26) is already resolved (prices 0/1) — the Gamma slug date is the UTC kickoff date, and the prior notes' MNF anchor was wrong. Tonight's actual MNF game is DAL@PHI (divisional, NFC East; Kalshi KXNFLGAME-26OCT26DALPHI; Gamma slug nfl-dal-phi-2026-10-27, main market Cowboys 0.665 / Eagles 0.335). Day-2 read (~8.5h out, same timing deviation as day 1): DAL Kalshi 67.5 vs Gamma 66.5 → dev +1.0c; PHI Kalshi 33.5 vs Gamma 33.5 → dev 0.0c. Mean |dev| day-2 = 0.5c. PANEL (11 games, 22 legs): mean |dev| 0.32c — INSIDE the ≤0.5c reject bar, far below the predicted ≥1.5c. The sample is complete (13-game slate minus PIT@NO, which kicked before the read, minus KC@SEA, which was already played). Rows in results/h34_nfl_xvenue.jsonl.
- **Verdict:** REJECTED 2026-10-26 — Kalshi vs Gamma NFL game moneylines agree within 0.32c mean |dev| over 11 games (22 legs), inside the ≤0.5c reject bar and far below the predicted ≥1.5c segmentation gap. The venue-segmentation story does not show on liquid NFL moneylines; the Gamma last-trade caveat (S-029) cuts against finding gaps, not for them — even stale-price mirroring would not manufacture this tightness across 22 legs. The KC@SEA anchor error (Sunday-night game mislabeled as MNF) is a standing lesson: verify kickoff dates against a schedule source, not the prior day's notes, and Gamma slug dates are UTC kickoff dates.

---

### H-035 — Senate seats ladder: Kalshi vs PMUS matched exact-seat legs
- **Proposed:** 2026-10-22
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi RSENATESEATS-27 (E46–E52) vs PMUS scc-senate-gop-2026-11-03-{46…52} (event 59842)
- **Hypothesis:** matched exact-seat legs show mean |Kalshi mid − PMUS mid| ≥2c, daily Oct 23–Nov 2.
- **Mechanism:** venue segmentation on thin ladders; different maker sets; the seats ladder is NOT in T-003's pair registry (verified today — grep for 59842/scc-senate-gop/RSENATESEATS in results/pmus_pairs.jsonl returns 0), so this cross-venue leg is unmeasured. If |dev| ≤1c, the segmentation story dies — that tight read falsifies it. (Different cut from H-026's Kalshi-vs-model tails and H-027's Kalshi-internal control-vs-ladder: this is cross-venue leg-level.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 23–Nov 2: dev = Kalshi E-leg YES mid − PMUS leg BBO mid on matched strikes 46–52 (both venues verified listed today via the market index: Kalshi RSENATESEATS-27 E-series, PMUS event 59842 legs 46/47/48/49/50/51/52). Metric: mean |dev|. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi + PMUS keyless gateway). Feeds T-003's pair backfill. Collection starts tomorrow (this cron).
- **Counterparty:** the other venue's maker set. **Why-it-survives:** not fungible; thin ladders get less maker attention; unmeasured. **Economics:** the 48 leg quoted 20/21 (1c spread); 2c devs → pair trades via T-003's paired harness; multi-leg capacity.
- **Result:** day-1 (2026-10-23, via the new scanner/h35_seats_xvenue.py, this cron; argon-reviewed — MINOR verdict, both MINORs fixed pre-commit: one-sided-PMUS guard, float-boundary spread rounding): all 7 strikes quotable both venues — E46 0.0c, E47 0.0c, E48 −1.0c (Kalshi 20.5 vs PMUS 21.5), E49 0.0c, E50 −3.0c (11.5 vs 14.5), E51 −3.0c (6.5 vs 9.5), E52 −2.0c (5.5 vs 7.5) → mean |dev| 1.29c — between the ≤1c reject bar and the ≥2c predict bar, neutral on day 1. All devs ≤0 (Kalshi ≤ PMUS on every leg). CAVEAT (Argon + standing T-012 rule): settlement-rules equivalence is UNVERIFIED — Kalshi RSENATESEATS-27 settles seats held 2027-02-01 while the PMUS leg resolves on election-night attribution; a persistent |dev| may be rules spread, not venue segmentation. Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.
  day-2 (2026-10-24, via scanner/h35_seats_xvenue.py, this cron): all 7 strikes quotable both venues — E46 +1.0c (Kalshi 9.5 vs PMUS 8.5), E47 0.0c, E48 0.0c (20.5 vs 20.5), E49 0.0c, E50 −2.0c (11.5 vs 13.5), E51 −3.0c (6.5 vs 9.5), E52 −2.0c (5.5 vs 7.5) → mean |dev| 1.14c — between the ≤1c reject bar and the ≥2c predict bar, neutral on day 2. Panel mean (n=2) = 1.21c. All devs ≤0 except E46. CAVEAT stands (settlement-rules equivalence UNVERIFIED). Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.
  day-3 (2026-10-25, via scanner/h35_seats_xvenue.py, this cron): all 7 strikes quotable both venues — E46 +1.0c (Kalshi 9.5 vs PMUS 8.5), E47 −0.5c (13.0 vs 13.5), E48 −1.0c (19.5 vs 20.5), E49 0.0c, E50 −2.0c (11.5 vs 13.5), E51 −2.0c (7.5 vs 9.5), E52 −2.0c (5.5 vs 7.5) → mean |dev| 1.21c — between the ≤1c reject bar and the ≥2c predict bar, neutral on day 3. Panel mean (n=3) = 1.21c. CAVEAT stands (settlement-rules equivalence UNVERIFIED). Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.
  day-4 (2026-10-26, via scanner/h35_seats_xvenue.py, this cron): all 7 strikes quotable both venues — E46 0.0c, E47 0.0c, E48 +1.0c (Kalshi 16.5 vs PMUS 15.5), E49 0.0c, E50 −2.0c (11.5 vs 13.5), E51 −2.0c (7.5 vs 9.5), E52 −2.0c (5.5 vs 7.5) → mean |dev| 1.0c — between the ≤1c reject bar and the ≥2c predict bar, neutral on day 4. Panel mean (n=4) = 1.16c. CAVEAT stands (settlement-rules equivalence UNVERIFIED). Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.
  day-5 (2026-10-27, via scanner/h35_seats_xvenue.py, this cron): all 7 strikes quotable both venues — E46 0.0c, E47 0.0c, E48 0.0c (16.5 vs 16.5), E49 0.0c, E50 −1.0c (11.5 vs 12.5), E51 −2.0c (7.5 vs 9.5), E52 +1.0c (8.5 vs 7.5) → mean |dev| 0.57c — BELOW the ≤1c reject bar on the day (the tightest day yet). Panel mean (n=5) = 1.04c — just above the ≤1c reject bar, neutral overall. CAVEAT stands (settlement-rules equivalence UNVERIFIED). Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.Panel mean (n=5) = 1.04c — just above the ≤1c reject bar, neutral overall. CAVEAT stands (settlement-rules equivalence UNVERIFIED). Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.
  day-6 (2026-10-28, via scanner/h35_seats_xvenue.py, this cron): all 7 strikes quotable both venues — E46 0.0c, E47 0.0c, E48 0.0c (15.5 vs 15.5), E49 −1.0c (10.5 vs 11.5), E50 −1.0c (11.5 vs 12.5), E51 −1.0c (7.5 vs 8.5), E52 −1.0c (6.5 vs 7.5) → mean |dev| 0.57c — BELOW the ≤1c reject bar on the day. Panel mean (n=6) = 0.96c — now BELOW the ≤1c reject bar on the panel mean for the first time. VERDICT HELD: the window runs to Nov 2 and a single 2c day could push the panel back above the bar, so the verdict fires at window close, not mid-panel. CAVEAT stands (settlement-rules equivalence UNVERIFIED). Rows in results/h35_seats_xvenue.jsonl. Daily reads Oct 23–Nov 2. Stays TESTING.
  day-7 (2026-10-29, via scanner/h35_seats_xvenue.py, this cron): all 7 strikes quotable both venues — E46 +1.0c (11.5 vs 10.5), E47 +1.0c (14.5 vs 13.5), E48 −1.0c (14.5 vs 15.5), E49 −1.0c (10.5 vs 11.5), E50 −3.0c (10.5 vs 13.5), E51 −1.0c (7.5 vs 8.5), E52 0.0c (6.5 vs 6.5) → mean |dev| 1.14c. Panel mean (n=7) = 0.99c, just below the ≤1c reject bar; verdict held to window close Nov 2 per prior note. Settlement-rules equivalence still UNVERIFIED. Stays TESTING.
- **Verdict:** —

---

### H-036 — Kalshi Senate seats ladder internal sum-to-100
- **Proposed:** 2026-10-23
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** RSENATESEATS-27 (B45 + E45–E57 + A57 — 15 legs partitioning the seat count, verified 2026-10-23 via the Kalshi API)
- **Hypothesis:** Σ(leg YES mids) deviates ≥3c from 100c persistently, daily Oct 23–Nov 2.
- **Mechanism:** 15 legs quoted leg-by-leg to harvest retail flow; nobody enforces the cross-leg Σ=100 constraint; the full package needs 15 taker fills. If Σ stays 98–102c, the adding-up holds — that contained read falsifies it. (Different cut from H-027's control-vs-ladder interval, H-026's tails-vs-model, and H-035's cross-venue leg-level: this is the ladder's INTERNAL sum.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 23–Nov 2: |Σ(15 leg YES mids) − 100c| via the order-book mid convention (h27 leg-read rules; deep-OTM zero-YES-bid legs via the explicit zero path). Sample ~11 daily reads. Predicts persistent deviation ≥3c. REJECT if Σ stays 98–102c. Free (Kalshi only). Collection starts tomorrow (this cron).
- **Counterparty:** the ladder's maker sets. **Why-it-survives:** the 15-leg package is awkward to execute; deep-OTM legs get thin quoting; H-016's MLB ladder stayed 98–102c but the Senate ladder is thinner and more retail-driven. **Economics:** E48 is 20/21 (1c spread); a 3c+ violation concentrated in 3–4 legs is executable; the full 15-leg basket is fee-negative (Flash). A confirmed persistent violation maps to a concentrated-subset overlay, not the full basket.
- **Result:** day-0 baseline (2026-10-23, assembled from today's h26/h27/h35 reads + a fresh E45 read): B45 9.5 + E45 8.5 + E46 10.5 + E47 13.5 + E48 20.5 + E49 10.5 + E50 11.5 + E51 6.5 + E52 5.5 + E53 3.5 + E54 1.5 + E55 1.5 + E56 0.5 + E57 0.5 + A57 1.5 = Σ 105.5c — 5.5c above 100, OUTSIDE the 98–102c reject band on day 0. Caveat (Flash): deep-OTM legs (E56/E57/A57 via the zero-bid path) contribute mechanically; the panel tests whether the violation persists and concentrates. Panel starts Oct 24.
  day-1 (2026-10-24, assembled from today's h26/h27/h35 rows + an inline E45 orderbook read — bid 8/ask 9, best-bid parse): B45 7.5 + E45 8.5 + E46 9.5 + E47 13.5 + E48 20.5 + E49 10.5 + E50 11.5 + E51 6.5 + E52 5.5 + E53 4.5 + E54 2.0 + E55 1.5 + E56 0.5 + E57 0.5 + A57 1.5 = Σ 104.0c — 4.0c above 100, OUTSIDE the 98–102c reject band for the SECOND day (deviation 4.0c ≥ the predicted ≥3c). Two days toward 'persistent'; panel runs through Nov 2. Row in results/h36_seats_sum.jsonl. Stays TESTING.
  day-2 (2026-10-25, assembled from today's h26/h27/h35 rows + an inline E45 orderbook read — bid 7/ask 8, best-bid parse): B45 7.5 + E45 7.5 + E46 9.5 + E47 13.0 + E48 19.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 5.5 + E53 4.5 + E54 1.5 + E55 1.5 + E56 1.0 + E57 0.5 + A57 1.5 = Σ 102.5c — INSIDE the 98–102c reject band (deviation 2.5c < the predicted ≥3c). Panel trajectory 105.5 / 104.0 / 102.5 — the violation is SHRINKING toward the band, not persisting at ≥3c. Row in results/h36_e45_reads.jsonl (E45 leg) + h26/h27/h35 rows. Panel runs through Nov 2. Stays TESTING.
  day-3 (2026-10-26, assembled from today's h26/h27/h35 rows + an inline E45 orderbook read — bid 7/ask 8, best-bid parse): B45 7.5 + E45 7.5 + E46 9.5 + E47 13.5 + E48 16.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 5.5 + E53 4.5 + E54 1.5 + E55 1.5 + E56 1.5 + E57 0.5 + A57 1.5 = Σ 100.5c — INSIDE the 98–102c reject band (deviation 0.5c < the predicted ≥3c). Panel trajectory 105.5 / 104.0 / 102.5 / 100.5 — the violation has DECAYED into the band, not persisted at ≥3c. Row in results/h36_seats_sum.jsonl. Panel runs through Nov 2. Stays TESTING.
  day-4 (2026-10-27, assembled from today's direct yes_mid reads of all 15 legs): B45 7.5 + E45 7.5 + E46 9.5 + E47 13.5 + E48 16.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 8.5 + E53 6.5 + E54 1.5 + E55 1.5 + E56 0.5 + E57 0.5 + A57 1.5 = Σ 104.5c — back OUTSIDE the 98–102c reject band (deviation 4.5c ≥ the predicted ≥3c). The decay narrative breaks: E53 moved 4.5 → 6.5 (+2.0c) and E52 5.5 → 8.5 (+3.0c) overnight. Panel trajectory 105.5 / 104.0 / 102.5 / 100.5 / 104.5 — the violation oscillates around the band rather than decaying through it. Row in results/h36_seats_sum.jsonl. Panel runs through Nov 2. Stays TESTING.Panel trajectory 105.5 / 104.0 / 102.5 / 100.5 / 104.5 — the violation oscillates around the band rather than decaying through it. Row in results/h36_seats_sum.jsonl. Panel runs through Nov 2. Stays TESTING.
  day-5 (2026-10-28, direct yes_mid reads of all 15 legs, this cron): B45 7.5 + E45 8.5 + E46 9.5 + E47 13.5 + E48 15.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 6.5 + E53 5.5 + E54 3.5 + E55 1.5 + E56 1.5 + E57 1.5 + A57 1.5 = Σ 105.5c — back to the day-0 level (deviation 5.5c ≥ the predicted ≥3c). E52/E53 fell back (8.5→6.5, 6.5→5.5) while E54 rose (1.5→3.5) and E45 rose (7.5→8.5). Panel trajectory 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 — the violation OSCILLATES, neither decaying nor persisting steadily. Row in results/h36_seats_sum.jsonl. Panel runs through Nov 2. Stays TESTING.
  day-6 (2026-10-29, direct yes_mid reads of all 15 legs, this cron): B45 10.5 + E45 8.5 + E46 11.5 + E47 14.5 + E48 14.5 + E49 10.5 + E50 10.5 + E51 7.5 + E52 6.5 + E53 5.5 + E54 2.5 + E55 2.0 + E56 1.5 + E57 1.5 + A57 1.5 → Σ = 109.0c (deviation 9.0c). Panel trajectory: 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 / 109.0. Row in results/h36_seats_sum.jsonl. Window to Nov 2. Stays TESTING.
- **Verdict:** —

---

### H-037 — December FOMC: Kalshi hold leg vs PMUS no-change cross-venue gap
- **Proposed:** 2026-10-23
- **Status:** INCONCLUSIVE (2026-10-29 — panel between bars at window close) (promoted 2026-10-24 — collection active; Flash-triage winner #2, 2026-10-23: ranked 2nd)
- **Market(s):** Kalshi KXFEDDECISION-26DEC-H0 ("Will the Fed hike by 0bps" = hold) vs PMUS rdc-usfed-fomc-2026-12-09-nochng
- **Hypothesis:** |Kalshi Dec-hold YES mid − PMUS Dec no-change mid| ≥ 1.5c (mean) over Oct 23–28.
- **Mechanism:** venue segmentation; the December legs get less maker attention than October's front-month book; the contracts aren't fungible so the gap persists unarbitraged. If |dev| ≤ 0.5c, the segmentation story dies — that tight read falsifies it. (Different cut from H-030's OCTOBER cross-venue parity and H-033's December-vs-FedWatch overreaction: this is December cross-venue, retail-vs-retail.)
- **Test:** anchor the Oct 28 2pm ET decision. Daily ~9am PT Oct 23–28: dev = Kalshi Dec-H0 mid (order book) − PMUS Dec no-change BBO mid (keyless gateway). Metric: mean |dev| over ~6 days. Predicts ≥ 1.5c. REJECT if ≤ 0.5c. Free (Kalshi + PMUS). Settlement-rules note: both legs resolve on the realized December decision (cleaner equivalence than the Senate seats pair). Collection starts tomorrow (this cron).
- **Counterparty:** the other venue's maker set. **Why-it-survives:** not fungible; December is the back month and gets less quoting attention; H-030's October read already shows the two venues wobbling ±1.0c on the front month. **Economics:** Fed legs are liquid (October H0 91/92, 1c spreads); 1.5c+ devs on the December book are executable at 5% sizing; the December book mirrors October's structure.
- **Result:** day-0 baseline (2026-10-23): Kalshi Dec-H0 mid 24.0c vs PMUS Dec no-change 25.5c (25/26) → dev −1.5c — right AT the ≥1.5c predict bar on day 0. Panel starts Oct 24.
  day-1 (2026-10-24, via inline reads — live_trade.client orderbook + pmus_pairs.pmus_bbo; no dedicated script yet, queued with Argon review required before it is committed as a file): Kalshi Dec-H0 mid 22.5c (bid 22/ask 23 — best-bid parse: YES bids to 0.22, NO bids to 0.77) vs PMUS Dec no-change 23.5c (23/24) → dev −1.0c. Mean |dev| (n=2) = 1.25c — between the ≤0.5c reject bar and the ≥1.5c predict bar, neutral. Settlement-rules note stands (both legs resolve on the realized December decision — cleaner equivalence than the Senate seats pair). Row in results/h37_dec_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-2 (2026-10-25, via inline reads — live_trade.client orderbook + pmus_pairs.pmus_bbo; dedicated script still queued with Argon review): Kalshi Dec-H0 mid 23.5c (best YES bid 0.23, best NO bid 0.76 → ask 0.24) vs PMUS Dec no-change 23.5c (23/24) → dev 0.0c. Mean |dev| (n=3) = 0.83c — between the ≤0.5c reject bar and the ≥1.5c predict bar, neutral, trending toward the reject band. Settlement-rules note stands. Row in results/h37_dec_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-3 (2026-10-26, via inline reads — live_trade.client orderbook + pmus_pairs.pmus_bbo; dedicated script still queued with Argon review): Kalshi Dec-H0 mid 23.5c (best YES bid 0.23, best NO bid 0.76 → ask 0.24) vs PMUS Dec no-change 23.5c (23/24) → dev 0.0c. Mean |dev| (n=4) = 0.63c — between the ≤0.5c reject bar and the ≥1.5c predict bar, neutral, trending toward the reject band. Settlement-rules note stands. Row in results/h37_dec_xvenue.jsonl. Daily reads through Oct 28. Stays TESTING.
  day-4 (2026-10-27, via inline reads — yes_mid + pmus_mid): Kalshi Dec-H0 mid 24.5c (bid 24 / no-bid 75 → ask 25) vs PMUS Dec no-change 23.5c (23/24) → dev +1.0c. Mean |dev| (n=5) = 0.70c — between the ≤0.5c reject bar and the ≥1.5c predict bar, neutral, trending toward the reject band. Settlement-rules note stands. Row in results/h37_dec_xvenue.jsonl. Daily reads through Oct 28 (decision day verdict tomorrow). Stays TESTING.Mean |dev| (n=5) = 0.70c — between the ≤0.5c reject bar and the ≥1.5c predict bar, neutral, trending toward the reject band. Settlement-rules note stands. Row in results/h37_dec_xvenue.jsonl. Daily reads through Oct 28 (decision day verdict tomorrow). Stays TESTING.
  day-5 (2026-10-28, DECISION-DAY morning, via inline reads — live orderbook + pmus_bbo): Kalshi Dec-H0 mid 20.5c (bid 20 / no-bid 79 → ask 21) vs PMUS Dec no-change 22.5c (22/23) → dev −2.0c. Mean |dev| (n=6) = 0.92c — between the ≤0.5c reject bar and the ≥1.5c predict bar, neutral. VERDICT HELD for the post-decision read (decision 2pm ET today moves the December book; watch afternoon cycle / tomorrow's run). Settlement-rules note stands. Row in results/h37_dec_xvenue.jsonl. Stays TESTING.
  2026-10-29 (day-6, post-decision morning read, this cron): Kalshi Dec-H0 20.5c (bid 0.20 / no-bid 0.79) vs PMUS Dec no-change 21.5c (21/22) → dev −1.0c. Full panel (n=7): Oct 23 −1.5, Oct 24 −1.0, Oct 25 0.0, Oct 26 0.0, Oct 27 +1.0, Oct 28 −2.0, Oct 29 −1.0 → mean |dev| 0.93c. Row in results/h37_dec_xvenue.jsonl (Oct 24–29 rows; the Oct 23 day-0 row lives only in the ledger note). VERDICT below.
- **Verdict:** INCONCLUSIVE — panel n=7, mean |dev| 0.93c, between the ≤0.5c reject bar and the ≥1.5c predict bar at window close (October books settled; December legs persist but the test window was the October decision). The hold-leg gap wobbles ±1–2c without settling on either side; neither a persistent segmentation gap nor tight agreement is established.

---

### H-038 — WS series legs: Kalshi overreacts to each game vs PMUS (move size, not morning level)
- **Proposed:** 2026-10-24
- **Status:** REJECTED (2026-10-29 — thin sample caveat) (promoted 2026-10-25 — first move observation landed: G2 excess move 0.0c)
- **Market(s):** Kalshi KXMLB-26 vs PMUS WS winner (tec-mlb-champ-2026-09-27-{mil,tb})
- **Hypothesis:** after each World Series game, Kalshi's series legs move MORE than PMUS's — mean(|ΔKalshi| − |ΔPMUS|) ≥ +1.5c per game.
- **Mechanism:** Kalshi's thinner futures book reprices on retail game-outcome flow; PMUS's flagship book (maker rebate, deeper) absorbs it. If Kalshi does not consistently over-move, the overreaction story dies — that flat read falsifies it. (Different cut from H-032's post-game-morning LEVEL gap: this is the SIZE of the move from pre-game to post-game-morning on each venue.)
- **Test:** anchor WS Games 2–7 (Oct 24–31; G1 MIL 3-2 played Oct 23). For each played game: Δ = post-game-morning mid − pre-game-morning mid per venue per team (pre-game = morning-of-game read, post = next morning ~9am PT). Today's reads (Kalshi MIL 72.5/TB 27.5, PMUS MIL 72.5/TB 27.5, after G1) are the clean pre-G2 baseline for both venues. Metric: mean(|ΔKalshi| − |ΔPMUS|) over games × teams. Predicts ≥ +1.5c. REJECT if ≤ 0. Free — piggybacks the H-032 post-game-morning reads and the --h14 daily futures reads, zero new collection. Sample ~4–6 games × 2 teams.
- **Counterparty:** Kalshi retail series-leg flow. **Why-it-survives:** series legs are quoted leg-by-leg for retail flow on Kalshi; PMUS's rebate-backed book is structurally deeper overnight; the two venues' books are not fungible. **Economics:** series legs liquid at 1c spreads; a 1.5c excess move faded on Kalshi → ~$0.35/trade at the $13.29 cap on a 70c leg; ~$2 panel across the series if it holds on most games. Confound control (Flash): PMUS maker books can lag news by ~30min — morning-to-morning mids (both books cleared) are the control; a same-day intraday read would NOT be.
- **Result:** day-1 (2026-10-25, G2 move, this cron): pre-G2 baseline (Oct 24 morning): Kalshi MIL 72.5 / TB 27.5, PMUS MIL 72.5 / TB 27.5. Post-G2 morning (Oct 25): Kalshi MIL 84.0 / TB 16.0, PMUS MIL 84.0 / TB 16.0. Moves: |ΔKalshi| = 11.5c both teams; |ΔPMUS| = 11.5c both teams → mean(|ΔKalshi| − |ΔPMUS|) = 0.0c — against the predicted ≥+1.5c excess move on game 1. The two venues moved in lockstep on the MIL 5-4 comeback win; no Kalshi overreaction on this game. Panel runs through G7 (Oct 31); row in results/h32_ws_xvenue.jsonl (G2 morning levels + move note). Stays TESTING.
  2026-10-26: no move observation today — no game last night (G3 tonight at TB). Kalshi pre-G3 baseline recorded from this morning's --h14 read (MIL 83.5 / TB 16.5); the PMUS pre-G3 baseline was NOT read this morning (H-032 has no read on no-game mornings), so the G3 move observation on the PMUS side is at risk unless the 2h watch captures this evening's PMUS levels before first pitch. Panel runs through G7 (Oct 31). Stays TESTING.
  2026-10-27 (G3 move, PARTIAL — this cron): pre-G3 baseline (Oct 26 morning --h14): Kalshi MIL 83.5 / TB 16.5. Post-G3 morning (today --h14): Kalshi MIL 96.0 / TB 4.5. Kalshi moves: MIL +12.5c, TB −12.0c. PMUS move NOT COMPUTABLE — no PMUS pre-G3 baseline exists (no Oct 26 read, and the 2h watch captured no evening PMUS levels before first pitch), so the excess-move metric (|ΔKalshi| − |ΔPMUS|) cannot be computed for G3; this game contributes a Kalshi-only move observation, not a panel point. Post-G3 PMUS levels (MIL 96.0 / TB 4.0, today's H-032 read) become the pre-G4 baseline for both venues. Panel runs through G7 (Oct 31). Stays TESTING.Post-G3 PMUS levels (MIL 96.0 / TB 4.0, today's H-032 read) become the pre-G4 baseline for both venues. Panel runs through G7 (Oct 31). Stays TESTING.
  2026-10-28 (G4 move, this cron): pre-G4 baseline (Oct 27 morning, both venues): Kalshi MIL 96.0 / TB 4.5, PMUS MIL 96.0 / TB 4.0. Post-G4 morning (today): Kalshi MIL 91.0 / TB 8.5, PMUS MIL 91.0 / TB 10.0. Moves: |ΔKalshi| = 5.0c (MIL) / 4.0c (TB), mean 4.5c; |ΔPMUS| = 5.0c (MIL) / 6.0c (TB), mean 5.5c → mean(|ΔKalshi| − |ΔPMUS|) = −1.0c — AGAINST the predicted ≥+1.5c excess move (PMUS moved MORE on the TB leg, the first morning gap in H-032). Panel (G2 0.0c, G4 −1.0c; G3 partial, no panel point): mean excess −0.5c — against. Pre-G5 baselines for both venues are today's post-G4 levels. Panel runs through G7 (Oct 31). Stays TESTING.
  2026-10-29 (G5 move, this cron): NOT COMPUTABLE — both books settled after the Oct 28 clincher, so no post-G5 mids exist. Panel n=2 computable games (G2 excess 0.0c, G4 excess −1.0c), mean excess −0.5c; G3 partial (Kalshi-only), G5 void; window closed. VERDICT below.
- **Verdict:** REJECTED per the pre-registered bar (≤0) — panel n=2 computable games, mean excess −0.5c (G2 0.0c, G4 −1.0c; G3 partial, G5 void). THIN-SAMPLE CAVEAT: with only two computable games the rejection is weak — G4 actually showed PMUS moving MORE than Kalshi on the TB leg, against the predicted direction. Do not cite this as strong evidence about move-size asymmetry; it is a bar-meeting rejection on a minimal sample.

---

### H-039 — House seats: Kalshi buckets vs PMUS thresholds
- **Proposed:** 2026-10-24
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi KXRHOUSESEATS-27 (R-seat buckets) vs PMUS scc-hrep-rep-2026-11-03-gte* (event 59841)
- **Hypothesis:** Kalshi bucket-implied P(R seats ≥ X) deviates ≥ 2c (mean) from PMUS gte-X mids daily Oct 25–Nov 2.
- **Mechanism:** venue segmentation on the House seats ladder, unmeasured (the T-003 pair registry has no House seats pair; H-035 covers Senate seats only). Kalshi lists R-seat buckets (Below 193, 193-197, 198-202, 203-207, 208-212, 213-217, 218-222, 223-227, ... — verified Oct 24 via market_find on the fresh index); PMUS lists thresholds (gte180/185/190/195/200/205/210/215/220, event 59841) — the bucket/threshold format mismatch deters anyone from wiring the comparison. If |dev| ≤ 1c, the segmentation story dies — that tight read falsifies it. (Different cut from H-035's Senate exact-seat legs and H-028's House CONTROL lag: this is House SEATS levels, bucket-vs-threshold.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 25–Nov 2: Kalshi-implied P(R≥X) = Σ buckets entirely ≥ X plus a uniform-within-bucket split for the straddling bucket (assumption stated upfront; if the assumption drives the result — i.e., the dev collapses under a non-uniform split sensitivity — the test is INCONCLUSIVE, not confirmed). Thresholds X in {195, 200, 205, 210, 215, 220} or at bucket boundaries as the mapping requires. Metric: mean |dev| over thresholds × days. Predicts ≥ 2c. REJECT if ≤ 1c. Free (Kalshi + PMUS keyless gateway). Settlement caveat (standing T-012 rule): Kalshi settles 2027-02-01, PMUS ends 2027-01-15 — a persistent dev may be rules spread, not segmentation; check equivalence before any paired execution. Collection starts Oct 25 (this cron).
- **Counterparty:** the other venue's maker set; paired execution via the existing paired harness IF equivalence clears, else a Kalshi-side fade. **Why-it-survives:** unmeasured pair + format mismatch; nobody's CDF-mapping code wires buckets to thresholds. **Economics:** PMUS threshold legs liquid (Senate 48 leg quoted 20/21); 2c dev → ~$0.50/trade at the $13.29 cap, daily panel through Nov 3 with rapid resolution (election Nov 3, not an 8-month lockup).
- **Result:** day-1 (2026-10-25, via a one-off inline read — no dedicated script yet, queued with Argon review before it is committed as a file; bucket mids from the order book, PMUS thresholds via pmus_bbo): Kalshi buckets — Below 193: 36.5, 193-197: 14.5, 198-202: 15.5, 203-207: 9.0, 208-212: 6.6, 213-217: 3.65, 218-222: 6.05, 223-227: 2.85, 228-232: 0.9, 233-237: 0.65, Above 237: 1.7 (Σ = 97.9c on bucket mids). Implied P(R≥X) vs PMUS gte-X: X=195: 55.6 vs 53.5 → +2.1c; X=200: 40.7 vs 42.5 → −1.8c; X=205: 27.8 vs 28.5 → −0.7c; X=210: 19.76 vs 24.5 → −4.74c; X=215: 14.34 vs 12.5 → +1.84c; X=220: 9.73 vs 7.5 → +2.23c. Mean |dev| 2.23c — ABOVE the ≥2c predict bar on day 1 (largest: X=210, −4.74c). Caveats stand (uniform-split assumption; settlement-rules equivalence UNVERIFIED). Rows in results/h39_house_xvenue.jsonl. Daily reads Oct 25–Nov 2. Stays TESTING.
  day-2 (2026-10-26, via a one-off inline read — no dedicated script yet, queued with Argon review before it is committed as a file; bucket mids from the order book, PMUS thresholds via pmus_bbo): Kalshi buckets — Below 193: 36.5, 193-197: 15.5, 198-202: 15.5, 203-207: 6.5, 208-212: 6.5, 213-217: 3.5, 218-222: 8.0, 223-227: 3.0, 228-232: 1.5, 233-237: 1.0, Above 237: 2.0 (Σ = 99.5c on bucket mids). Implied P(R≥X) vs PMUS gte-X: X=195: 56.8 vs 53.5 → +3.3c; X=200: 41.3 vs 42.5 → −1.2c; X=205: 29.4 vs 27.5 → +1.9c; X=210: 22.9 vs 20.5 → +2.4c; X=215: 17.6 vs 12.5 → +5.1c; X=220: 12.3 vs 10.5 → +1.8c. Mean |dev| 2.62c — ABOVE the ≥2c predict bar again on day 2 (panel mean (n=2) = 2.43c; largest: X=215, +5.1c). Caveats stand (uniform-split assumption; settlement-rules equivalence UNVERIFIED). Rows in results/h39_house_xvenue.jsonl. Daily reads Oct 25–Nov 2. Stays TESTING.
  day-3 (2026-10-27, via a one-off inline read — no dedicated script yet, queued with Argon review before it is committed as a file; bucket mids from the order book, PMUS thresholds via pmus_bbo): Kalshi buckets — Below 193: 36.5, 193-197: 15.5, 198-202: 15.5, 203-207: 8.55, 208-212: 6.7, 213-217: 3.85, 218-222: 6.4, 223-227: 2.9, 228-232: 1.4, 233-237: 0.7, Above 237: 1.45 (Σ = 99.45c on bucket mids). Implied P(R≥X) vs PMUS gte-X: X=195: 56.75 vs 56.5 → +0.25c; X=200: 41.25 vs 43.5 → −2.25c; X=205: 28.53 vs 28.5 → +0.03c; X=210: 20.72 vs 19.5 → +1.22c; X=215: 15.16 vs 12.5 → +2.66c; X=220: 10.29 vs 8.5 → +1.79c. Mean |dev| 1.37c — BELOW the ≥2c predict bar on day 3 (panel mean (n=3) = 2.07c, still just above the bar; largest: X=215, +2.66c). Caveats stand (uniform-split assumption; settlement-rules equivalence UNVERIFIED). Rows in results/h39_house_xvenue.jsonl. Daily reads Oct 25–Nov 2. Stays TESTING.Mean |dev| 1.37c — BELOW the ≥2c predict bar on day 3 (panel mean (n=3) = 2.07c, still just above the bar; largest: X=215, +2.66c). Caveats stand (uniform-split assumption; settlement-rules equivalence UNVERIFIED). Rows in results/h39_house_xvenue.jsonl. Daily reads Oct 25–Nov 2. Stays TESTING.
  day-4 (2026-10-28, via inline read — bucket mids from the order book, PMUS thresholds via pmus_bbo; bucket Σ = 100.4c): Kalshi buckets — Below 193: 36.5, 193-197: 15.5, 198-202: 15.5, 203-207: 9.55, 208-212: 6.85, 213-217: 3.45, 218-222: 6.8, 223-227: 2.95, 228-232: 1.15, 233-237: 0.85, Above 237: 1.3. Implied P(R≥X) vs PMUS gte-X: X=195: 57.7 vs 55.5 → +2.2c; X=200: 42.2 vs 44.5 → −2.3c; X=205: 29.08 vs 28.5 → +0.58c; X=210: 20.61 vs 17.5 → +3.11c; X=215: 15.12 vs 11.0 → +4.12c; X=220: 10.33 vs 8.5 → +1.83c. Mean |dev| 2.36c — ABOVE the ≥2c predict bar again (panel mean (n=4) = 2.15c, still above the bar; largest: X=215, +4.12c). Caveats stand (uniform-split assumption; settlement-rules equivalence UNVERIFIED). Rows in results/h39_house_xvenue.jsonl. Daily reads Oct 25–Nov 2. Stays TESTING.
  day-5 (2026-10-29, via inline read — live bucket mids, PMUS thresholds via pmus_bbo; bucket Σ = 102.1c): Kalshi buckets — Below 193: 39.5, 193-197: 15.5, 198-202: 15.5, 203-207: 8.85, 208-212: 6.4, 213-217: 3.35, 218-222: 6.25, 223-227: 3.1, 228-232: 1.25, 233-237: 0.95, Above 237: 1.45. Implied P(R≥X) vs PMUS gte-X: X=195: 56.4 vs 54.5 → +1.9c; X=200: 40.9 vs 46.5 → −5.6c (PMUS 44/49, 5c spread — flagged wide); X=205: VOID (PMUS stub book 27/95, 68c spread, not quotable; row voided, excluded from the mean); X=210: 20.19 vs 20.5 → −0.31c; X=215: 15.01 vs 13.5 → +1.51c; X=220: 10.5 vs 8.0 → +2.5c (PMUS 6/10, 4c spread — flagged wide). Day-5 mean |dev| excluding void = 2.36c; panel mean (n=5) = 2.19c, above the ≥2c bar. Uniform-split method confirmed (straddling bucket contributes 0.6 × mid for all six thresholds). Caveats stand (uniform-split assumption — see H-049's day-1 split sensitivity; settlement-rules equivalence UNVERIFIED). Rows in results/h39_house_xvenue.jsonl. Window to Nov 2. Stays TESTING.
- **Verdict:** —

---

### H-040 — Senate ladder sum-to-100, cross-venue: Kalshi Σ vs PMUS Σ
- **Proposed:** 2026-10-25
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi RSENATESEATS-27 (15 legs) vs PMUS senate-gop-2026-11-03 (13 legs: lte45, 46–56, gte57 — verified 2026-10-25 via the gateway slug endpoint)
- **Hypothesis:** |Σ(Kalshi 15 leg YES mids) − Σ(PMUS 13 leg BBO mids)| ≥ 2c persistently, daily Oct 26–Nov 2.
- **Mechanism:** the two venues' ladder books are quoted by different maker sets and nobody enforces cross-venue adding-up; the partitions are mappable (Kalshi B45→PMUS lte45, E46–E56→PMUS 46–56, E57+A57→PMUS gte57), so the Σ comparison is apples-to-apples despite different leg counts. If |Σ_K − Σ_P| ≤ 1c, the segmentation story dies — that tight read falsifies it. (Different cut from H-036's Kalshi-INTERNAL Σ, H-035's leg-level devs, and H-027's control-vs-ladder interval: this is Σ-vs-Σ, the venue-level adding-up gap.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 26–Nov 2: Σ(Kalshi 15 mids, h27 leg-read rules) vs Σ(PMUS 13 BBO mids). Metric: mean |Σ_K − Σ_P| over ~8 days. Predicts ≥ 2c. REJECT if ≤ 1c. Free (Kalshi + PMUS keyless gateway). Caveat (standing T-012 rule): settlement-rules equivalence is UNVERIFIED — Kalshi settles seats held 2027-02-01, PMUS resolves on election-night attribution; a persistent Σ gap may be rules spread, not segmentation, and must be checked before any paired execution. Collection starts Oct 26 (this cron).
- **Counterparty:** the other venue's ladder maker set. **Why-it-survives:** not fungible; ladder Σ is an unmeasured aggregate (everyone measures legs, nobody sums both venues); H-035 already shows leg-level devs averaging 1.21c with a consistent Kalshi-below-PMUS sign, which predicts a Σ gap in the same direction. **Economics:** E48 20/21 liquid; a 2c Σ gap concentrated in 3–4 legs → ~$0.50/trade at the $13.29 cap, daily panel through Nov 3 with rapid resolution (election Nov 3, not a lockup).
- **Result:** day-1 (2026-10-26, via inline reads — Kalshi legs from today's h26/h27/h35 rows + E45 orderbook read; PMUS legs via pmus_pairs.pmus_bbo): Kalshi Σ = 100.5c (B45 7.5 + E45 7.5 + E46 9.5 + E47 13.5 + E48 16.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 5.5 + E53 4.5 + E54 1.5 + E55 1.5 + E56 1.5 + E57 0.5 + A57 1.5); PMUS Σ = 109.5c (lte45 17.5 + 46: 9.5 + 47: 13.5 + 48: 15.5 + 49: 10.5 + 50: 13.5 + 51: 9.5 + 52: 7.5 + 53: 5.5 + 54: 2.5 + 55: 1.5 + 56: 1.5 + gte57: 1.5) → |Σ_K − Σ_P| = 9.0c — ABOVE the ≥2c predict bar on day 1. INTERPRETATION CAVEAT: the gap is PMUS-side over-round (PMUS legs sum 109.5c while Kalshi sums 100.5c), not a Kalshi violation — a long-PMUS-legs basket loses by construction, so the gap is not directly executable; the mapped-bucket check (Kalshi B45+E45 = 15.0 vs PMUS lte45 = 17.5; Kalshi E57+A57 = 2.0 vs PMUS gte57 = 1.5) shows the over-round concentrates in the lte45 leg. Settlement-rules equivalence UNVERIFIED (standing T-012 rule). Row in results/h40_senate_sum_xvenue.jsonl. Daily reads Oct 26–Nov 2. Stays TESTING.
  day-2 (2026-10-27, via inline reads — direct yes_mid reads of all 15 Kalshi legs + pmus_mid for all 13 PMUS legs): Kalshi Σ = 104.5c (B45 7.5 + E45 7.5 + E46 9.5 + E47 13.5 + E48 16.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 8.5 + E53 6.5 + E54 1.5 + E55 1.5 + E56 0.5 + E57 0.5 + A57 1.5); PMUS Σ = 110.5c (lte45 14.5 + 46: 9.5 + 47: 13.5 + 48: 16.5 + 49: 10.5 + 50: 12.5 + 51: 9.5 + 52: 7.5 + 53: 8.5 + 54: 3.5 + 55: 1.5 + 56: 1.5 + gte57: 1.5) → |Σ_K − Σ_P| = 6.0c — ABOVE the ≥2c predict bar again (panel mean gap (n=2) = 7.5c). INTERPRETATION CAVEAT stands: the gap is PMUS-side over-round (110.5c vs Kalshi 104.5c), not directly executable; note the Kalshi side itself jumped 100.5 → 104.5 (E52 +3.0c, E53 +2.0c), so the gap narrowed even as Kalshi's own Σ left the band. Settlement-rules equivalence UNVERIFIED (standing T-012 rule). Row in results/h40_senate_sum_xvenue.jsonl. Daily reads Oct 26–Nov 2. Stays TESTING.note the Kalshi side itself jumped 100.5 → 104.5 (E52 +3.0c, E53 +2.0c), so the gap narrowed even as Kalshi's own Σ left the band. Settlement-rules equivalence UNVERIFIED (standing T-012 rule). Row in results/h40_senate_sum_xvenue.jsonl. Daily reads Oct 26–Nov 2. Stays TESTING.
  day-3 (2026-10-28, via inline reads — direct yes_mid reads of all 15 Kalshi legs + pmus_mid for all 13 PMUS legs): Kalshi Σ = 105.5c (B45 7.5 + E45 8.5 + E46 9.5 + E47 13.5 + E48 15.5 + E49 10.5 + E50 11.5 + E51 7.5 + E52 6.5 + E53 5.5 + E54 3.5 + E55 1.5 + E56 1.5 + E57 1.5 + A57 1.5); PMUS Σ = 111.5c (lte45 17.5 + 46: 9.5 + 47: 13.5 + 48: 15.5 + 49: 11.5 + 50: 12.5 + 51: 8.5 + 52: 7.5 + 53: 6.5 + 54: 3.5 + 55: 2.5 + 56: 1.5 + gte57: 1.5) → |Σ_K − Σ_P| = 6.0c — ABOVE the ≥2c predict bar again (panel mean gap (n=3) = 7.0c). INTERPRETATION CAVEAT stands: the gap is PMUS-side over-round (111.5c vs Kalshi 105.5c), not directly executable. Settlement-rules equivalence UNVERIFIED (standing T-012 rule). Row in results/h40_senate_sum_xvenue.jsonl. Daily reads Oct 26–Nov 2. Stays TESTING.
  day-4 (2026-10-29, via inline reads — live Kalshi leg mids + pmus_mid for PMUS legs): Kalshi Σ = 109.0c (same 15 legs as H-036); PMUS Σ = 112.0c on 12 legs (lte45 20.5 + 46: 10.5 + 47: 13.5 + 48: 15.5 + 49: 11.5 + 50: 13.5 + 51: 8.5 + 52: 6.5 + 53: 5.5 + 54: 3.5 + 55: 1.5 + 56: 1.5; gte57 unquotable today — market not OPEN; gap 3.0c on that basis, 4.5c if gte57 at prior 1.5c) → gap ABOVE the ≥2c bar. INTERPRETATION CAVEAT stands: PMUS-side over-round, not directly executable; settlement-rules equivalence UNVERIFIED. Row in results/h40_senate_sum_xvenue.jsonl. Window to Nov 2. Stays TESTING.
- **Verdict:** —

---

### H-041 — FOMC minutes repricing lag, revival with a named read owner
- **Proposed:** 2026-10-25
- **Status:** QUEUED (window Nov 18, owner 2h watch, confirmation due
  Nov 17 — if the watch owner does not confirm the Nov 18 reads by
  Nov 17, this does not advance; Flash-triage winner #2, 2026-10-25:
  ranked 2nd — highly falsifiable, repeatable macro event, low
  collection cost; red-team flags the FedWatch-translation confound
  (futures-implied vs contract terms) and the implausibility of a
  +2h lag — carried as the falsification pressure, not a kill)
- **Market(s):** KXFEDDECISION-26DEC (December meeting legs) vs CME FedWatch December probabilities (S-003)
- **Hypothesis:** Kalshi's December decision legs take hours to fully reprice the Oct 27–28 meeting's minutes (released Nov 18 2pm ET), while CME FedWatch moves within the day — leaving a measurable Kalshi-vs-FedWatch gap in the first hours after release.
- **Mechanism:** Kalshi's retail-heavy book digests minutes text slowly and overweights hawkish/dovish soundbites; the professional rates market reprices on the full text immediately. (H-009 went STALE on exactly this design for the October minutes because no intraday read owner materialized; this revival names the owner upfront: the 2h thesis-watch cron's Nov 18 cycles — NOT this daily cron.)
- **Test:** anchor Nov 18 2pm ET minutes release (11am PT). Reads owned by the 2h thesis watch: Nov 18 1:12pm PT (+2h), 3:12pm PT (+4h), Nov 19 9am PT (next morning) — Kalshi Dec-hike YES mid vs FedWatch December hike probability (S-003 fedwatch_pull.py). Metric: dev = Kalshi − FedWatch. Predicts |dev| ≥ 3c at +2h with sign matching the minutes tone, converging to |dev| < 1.5c by next morning. REJECT if |dev| < 1.5c at every timestamp. Free (Kalshi + S-003). Falsifiability caveat stated upfront: the +15min read is unownable (release 11am PT, watch cycles at :12) — the design tests +2h/+4h, a weaker lag claim than H-009's. If the watch owner does not confirm the Nov 18 reads by Nov 17, this proposal does not advance to TESTING (the H-009 failure mode, enforced as a gate).
- **Counterparty:** Kalshi retail minutes-readers. **Why-it-survives:** minutes text is long and ambiguous; retail digests headlines, professionals digest the full text; the lag window is hours, not days. **Economics:** December hike legs are cheap (~20–25c), so the $13.29 cap buys ~55–65 contracts; a 3c lag edge ≈ $1.65–1.95 per event, and the design repeats for every minutes release (Nov 18, then Jan).
- **Result:** —
- **Verdict:** —

---

### H-042 — House control vs House seats implied majority (Kalshi-internal)
- **Proposed:** 2026-10-26
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi CONTROLH-2026-D vs KXRHOUSESEATS-27 buckets
- **Hypothesis:** |P_D(control) − P(R seats ≤217 from buckets)| ≥ 2c persistently, daily Oct 27–Nov 2.
- **Mechanism:** the control market and the seats buckets are quoted by different maker sets on the same venue; nobody enforces the distribution→binary consistency (P(D majority) is exactly P(R≤217)); retail control flow moves the binary while bucket makers quote the distribution.
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 27–Nov 2: implied = sum of bucket mids entirely ≤217 (Below 193 through 213-217); dev = CONTROLH-2026-D mid − implied. Metric: mean |dev|. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only). DAY-1 GATES (before the first read counts): (1) reconcile the control-mid convention (the s17 row's 90.35 vs the order-book bid/ask convention) and (2) read both contracts' settlement rules for definition divergence (vacancies, independents caucusing, speaker-vote rules) — if the rules differ materially, the test is INCONCLUSIVE, not confirmed. Day-0 spot check Oct 26 (unreconciled): control D ~90.0–90.35 vs implied 84.0 → gap ~6.0–6.35c.
- **Counterparty:** the control book's retail flow / bucket makers. **Why-it-survives:** same-venue cross-book consistency is unmeasured; the two books have different maker sets and no arbitrage link forces convergence except by trading both sides. **Economics:** control legs liquid (1c spreads); at the $13.29 cap on a ~90c leg (~14 contracts), a 2c gap ≈ $0.28/trade, a 6c gap ≈ $0.89/trade; rapid resolution Nov 3. (Different cut from H-027's Senate control-vs-ladder interval, H-028's House control vs PMUS, and H-039's Kalshi buckets vs PMUS thresholds: this is Kalshi-INTERNAL House control vs House seats distribution.)
- **Result:** 2026-10-27 (day-1, this cron): DAY-1 GATES RESOLVED. (1) Control-mid convention: the plain order-book mid for CONTROLH-2026-D (bid 0.91 / no-bid 0.09 → mid 90.75c) is IDENTICAL to today's s17 row mid (90.75c) — no convention discrepancy; the Oct 26 '90.35 vs order-book' worry was a different day's read, not a convention gap. (2) Settlement rules read: CONTROLH-2026-D resolves 'If the Democratic Party has won control of the House in 2026'; the seats buckets resolve on seats held Feb 1, 2027 (e.g. 213-217 bucket: 'If the Republican Party has between 213-217 House seats on Feb 1, 2027'). The definitions DO differ in count date (election outcome vs Feb-1 seats) — carried as a caveat, not a kill: the majority mapping (R≤217 ⟺ D control) holds absent post-election seat changes, and the observed gap (~4c) is far larger than any vacancy-timing bias term; the verdict will weigh the divergence before claiming a mispricing. DAY-1 READ: implied P(R≤217) from bucket mids = Below 193: 36.5 + 193-197: 15.5 + 198-202: 15.5 + 203-207: 8.55 + 208-212: 6.7 + 213-217: 3.85 = 86.6c; CONTROLH-2026-D mid 90.75c → dev = +4.15c — ABOVE the ≥2c predict bar on day 1. Daily reads Oct 27–Nov 2. Stays TESTING.Daily reads Oct 27–Nov 2. Stays TESTING.
  2026-10-28 (day-2, this cron): implied P(R≤217) from bucket mids = Below 193: 36.5 + 193-197: 15.5 + 198-202: 15.5 + 203-207: 9.55 + 208-212: 6.85 + 213-217: 3.45 = 87.35c; CONTROLH-2026-D mid 91.05c (bid 0.91 / no-bid 0.09; matches today's s17 row mid 91.05c — convention reconciled again) → dev = +3.70c — ABOVE the ≥2c predict bar again (panel mean (n=2) = 3.93c). Settlement-definition divergence caveat stands (election outcome vs Feb-1 seats); the gap (~3.7c) remains far larger than any vacancy-timing bias term. Daily reads Oct 27–Nov 2. Stays TESTING.
  2026-10-29 (day-3, this cron): implied P(R≤217) from bucket mids = Below 193: 39.5 + 193-197: 15.5 + 198-202: 15.5 + 203-207: 8.85 + 208-212: 6.4 + 213-217: 3.35 = 89.1c; CONTROLH-2026-D mid 91.25c (bid 0.91 / no-bid 0.09; matches today's s17 row) → dev = +2.15c — ABOVE the ≥2c bar (panel +4.15 / +3.70 / +2.15, mean 3.33c). GRADUATION PACKAGE (overdue since Oct 28, delivered Oct 29): thesis draft T-014 in theses.md (DRAFT, NOT live-armed) + bayes_arm plan results/h42_bayes_plan.json (3 net observations 3.15/2.70/1.15, portfolio $260.01, 65 contracts at the $6.50 probationary cap; --brief PROBATIONARY_ARM: true, mechanical gates pass) + Argon red-team transcript gemini_logs/2026-10-29_160355_redteam-T-014.md — VERDICT: EXIT, not clean (1.85c bucket-ladder mid vig artifact: normalizing 89.1/1.0185 = 87.48c; executable single leg only ~0.9c net with median total loss of stake; dev decaying 4.15→3.70→2.15 toward the 1c invalidation bar; Feb-1 settlement divergence). Red-team flags hold until resolved in writing, so T-014 does NOT arm; thesis stays DRAFT. H-042 stays TESTING to Nov 2; if dev hits ≤1c at two consecutive reads the invalidation fires.
- **Verdict:** —

---

### H-043 — WS series legs vs game-implied series probability (Kalshi-internal)
- **Proposed:** 2026-10-26
- **Status:** INCONCLUSIVE (2026-10-29 — zero panel points, series over) (promoted 2026-10-27 — collection active; Flash-triage winner #2, 2026-10-26: ranked 2nd in both triage runs — tight internal execution mechanics, imminent catalyst; red-team flags the game-independence assumption and the unquoted-future-games problem — carried as model-risk notes, not kills)
- **Market(s):** Kalshi KXMLB-26 vs KXMLBGAME G3–G7
- **Hypothesis:** |series leg mid − game-implied series win prob| ≥ 2c systematically across game-days Oct 27–31 (WS G3–G7, MIL leads 2-0).
- **Mechanism:** series legs reprice on game outcomes via retail flow; game markets reprice continuously on matchup info; the series leg lags the game-implied probability because series makers quote the leg, not the model.
- **Test:** anchor the World Series (G3 Oct 26 at TB, G4 Oct 27, G5* Oct 28, G6* Oct 30, G7* Oct 31). Each morning Oct 27–31 (after each game): compute series win prob from that day's remaining-game moneylines (game win probs from KXMLBGAME mids, independence across remaining games, series state from S-016 finals; future games not yet listed use the most recent listed game's moneyline as the placeholder, stated upfront) vs the KXMLB-26 series leg mid. Metric: mean |dev| over ~5 game-days × 2 teams. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only). MODEL-RISK NOTE: a persistent gap could be path-dependency pricing (bullpen/rotation effects the independence model misses), not a lag — the verdict must weigh that before claiming a series-leg edge.
- **Counterparty:** series-leg retail flow. **Why-it-survives:** computing series prob from game legs requires wiring two Kalshi books together; series makers quote on flow, not on the game-implied model. **Economics:** series legs 1c spreads; a 2c gap ≈ $0.28/trade on an 84c leg (~14 contracts) to ~$1.66/trade on a 16c leg (~83 contracts) at the $13.29 cap. (Different cut from H-032's cross-venue series levels, H-038's cross-venue move sizes, and H-019's game moneylines vs books: this is Kalshi-INTERNAL series vs game-implied probability.)
- **Result:** —
  2026-10-29 (day-3, this cron): 0 open KXMLBGAME markets on enumeration — no game markets listed at the morning read, and the series is over (MIL 4-1, Oct 28), so no future games exist. Zero panel points across Oct 27–29. VERDICT below.
- **Verdict:** INCONCLUSIVE — zero panel points across Oct 27–29 (game markets never listed at the morning reads; Kalshi lists WS game events later in the day) and the series is over, so the design cannot produce a read. The failure is listing timing, not market behavior; a rerun needs an evening read owner (the 2h watch) or a same-day listing check.
- **Result:** 2026-10-27 (day-1, this cron): NO READ — the morning KXMLBGAME enumeration returned zero open markets: the G4 game market is not listed yet at the 8:46am PT read (the same listing lag H-019 hit on ALCS Game 5, Oct 18 — Kalshi lists WS game events later in the day). Series state after G3: MIL 3-0 (G3 10-1, Oct 26). Series leg mids this morning: MIL 96.0 / TB 4.5 (from the --h14 read). The game-implied dev cannot be computed without game moneylines, so day-1 contributes no panel point; the first computable read is the post-G4 morning (Oct 28) if G5+ markets list, or the pre-G4 evening read via the 2h watch. The design's placeholder rule (most recent listed game as proxy for unlisted future games) cannot fire with zero listed games. Daily reads Oct 27–31. Stays TESTING.The design's placeholder rule (most recent listed game as proxy for unlisted future games) cannot fire with zero listed games. Daily reads Oct 27–31. Stays TESTING.
  2026-10-28 (day-2, this cron): NO READ again — the morning KXMLBGAME enumeration returned zero open markets: the G5 game market is not listed yet at the 8:46am PT read (the same listing lag as day-1; Kalshi lists WS game events later in the day). Series state after G4: MIL 3-1 (G4 TB 4-3/12, Oct 27). Series leg mids this morning: MIL 91.0 / TB 8.5 (from the --h14 read). The game-implied dev cannot be computed without game moneylines, so day-2 contributes no panel point; the first computable read is the post-G5 morning (Oct 29) if G6+ markets list, or a pre-G5 evening read via the 2h watch. The placeholder rule cannot fire with zero listed games. Daily reads Oct 27–31. Stays TESTING.
- **Verdict:** —

### H-044 — Weather ladder width vs Open-Meteo ensemble sigma (volatility, not level)
- **Proposed:** 2026-10-27
- **Status:** TESTING (hard window: collection to Nov 3, 2026)
- **Market(s):** KXHIGHNY / KXHIGHCHI / KXHIGHLAX (daily high-temperature ladders); Open-Meteo ensemble API (icon_seamless, S-028 TRIAL)
- **Hypothesis:** the Kalshi ladder's implied distribution width systematically differs from the Open-Meteo ensemble forecast width by ≥1.0°F (mean, consistent sign).
- **Mechanism:** retail weather money bets on point outcomes ("will it hit 70?"), not on distribution width — the same vol logic as H-011's BTC ATM-vol test, on a market whose settlement is a verifiable NWS station reading. Ladder makers quote leg-by-leg for point flow and never price the width; the ensemble (39 members) gives an independent width the lab can measure daily.
- **Test:** daily ~9am PT Oct 28–Nov 3: ladder-implied sigma (normal-CDF fit to the two-sided legs of that morning's KXHIGHNY/CHI/LAX ladders; same completeness gate as the H-004 warmth-bias read: ≥4 two-sided legs) vs ensemble sigma (std across the 39 icon_seamless members' daily max for the settlement stations: Central Park 40.78,-73.97 / Midway 41.79,-87.75 / LAX 33.94,-118.41). Metric: mean(ladder sigma − ensemble sigma) in °F over city-days. Predicts |mean| ≥ 1.0°F. REJECT if |mean| ≤ 0.3°F. Sample: up to 18 city-days (3 cities × 6 days).
- **Counterparty:** weather-ladder makers and retail point-bettors.
- **Why-it-survives:** nobody prices distribution width on weather ladders; the width is invisible to point bettors, and weather is deeply neglected by institutional quants relative to macro/politics.
- **Economics:** ladder legs trade at 1c spreads; a systematic 1°F+ width gap misprices ATM-adjacent legs by 1–3c; at the $13.29 cap that is ~$0.20–0.40/trade per city-day, daily, with next-day settlement (no lockup).
- **Result:** 2026-10-28 (day-1, this cron): CHI ladder-implied sigma 0.75°F (normal-CDF fit to 4 CDF points from two-sided legs, mu 75.50°F) vs Open-Meteo ensemble sigma 0.88°F (icon_seamless, Oct 27 3-day forecast for Oct 28, S-028) → diff −0.13°F — far below the ≥1.0°F bar on day 1, and the sign is negative (ladder NARROWER than ensemble). NYC no sigma (only 2 CDF points — completeness gate failed, same as the H-004 read); LAX no sigma (3 CDF points). NOTE: today's direct ensemble fetch returned ensemble MEANS, not members (endpoint shape differs from S-028's Oct 27 pull) — the ensemble side here reuses S-028's Oct 27 forecast sigmas for Oct 28, stated upfront; a same-day ensemble pull must be validated before it replaces the forecast vintage. S-028 trial consumed by this read (first ladder-vs-ensemble width comparison). Daily reads Oct 28–Nov 3.
  2026-10-29 (day-2, this cron): LAX ladder-implied sigma 1.25°F (normal-CDF fit, mu 72.25°F; fit includes 4 bucket legs plus the >75 tail as CDF point (76.0, 0.975); <68 tail zero-bid, 0 mass; refit sse 0.0028) vs Open-Meteo ensemble sigma 1.20°F (S-028 Oct 27 forecast vintage for Oct 29) → diff +0.05°F, far below the ≥1.0°F bar. Panel: day-1 CHI −0.13°F, day-2 LAX +0.05°F, mean −0.04°F. Row in results/h44_weather_width.jsonl. Window to Nov 3. Stays TESTING.
- **Verdict:** —
- **Note:** Flash red-team flag carried forward: makers may price off HRRR/ECMWF regional models rather than DWD ICON — a systematic gap could be a model difference (ICON physics vs HRRR urban heat-island adjustment at Central Park/Midway), not a market mispricing. If the gap is large and persistent, the verdict must check it against a second ensemble model (e.g. GFS ensemble) before claiming an edge. Cost: free (Kalshi + NWS + Open-Meteo keyless). Depends on S-028 (TRIAL, endpoint validated 2026-10-27).

---

### H-045 — October CPI ladder implied mu vs Cleveland Fed nowcast (relational model)
- **Proposed:** 2026-10-27
- **Status:** TESTING (hard window: collection to Nov 9, 2026)
- **Market(s):** KXCPI-26OCT (October CPI monthly ladder); Cleveland Fed nowcast (keyless nowcast_month.json, S-015 ACTIVE)
- **Hypothesis:** the October ladder's fitted implied mu persistently deviates from the Cleveland Fed October nowcast m/m into the Nov 10 print.
- **Mechanism:** the monthly ladder is a thin book (4–6 of 14 legs two-sided on past reads) priced off retail flow, while the nowcast is a mechanical model (core = trailing average, headline driven by gasoline). Nobody wires the nowcast into a daily ladder fair value, so a stale ladder can sit away from the nowcast for days.
- **Test:** daily ~9am PT Oct 28–Nov 9: fit a normal CDF to the October ladder's two-sided interior legs → implied mu (in % points); compare to the Cleveland Fed October nowcast m/m. Metric: mean(mu_ladder − nowcast) over ~10 days. Predicts |mean| ≥ 0.05pp with consistent sign. REJECT if |mean| ≤ 0.02pp. Fit noise from the thin book is the known confound — the bar (0.05pp) sits above the observed fit-noise band (~±0.03pp from the September ladder's fits).
- **Counterparty:** October ladder makers and retail flow.
- **Why-it-survives:** thin book, no daily nowcast→ladder screen exists in the lab or (to our knowledge) in retail tooling; the nowcast is public but unmonitored as a ladder fair.
- **Economics:** October ladder legs trade at 1c spreads; a 0.05pp mu gap moves at-the-money legs by several cents; at the $13.29 cap on an ATM leg that is roughly $0.50–1.00 per trade, with a Nov 10 print resolving in 14 days (no lockup).
- **Result:** 2026-10-28 (day-1, this cron): 7/12 October ladder legs two-sided; normal-CDF fit → implied mu 0.225% (sigma 0.085, sse 0.0053) vs Cleveland Fed October nowcast m/m 0.2421% (results/nowcast_state.json, Oct 28 watch check) → dev −0.0171pp — inside the ≤0.02pp reject band on day 1 (the test metric is the MEAN over ~10 days, so no verdict from one read). Thin-book fit noise is the known confound; the bar (0.05pp) sits above the September ladder's fit-noise band (~±0.03pp). Row in results/h45_cpi_mu.jsonl. Daily reads Oct 28–Nov 9.
  2026-10-29 (day-2, this cron): 11 two-sided October ladder legs; normal-CDF fit mu 0.220%, sigma 0.09, sse 0.0017; Cleveland Fed October nowcast m/m 0.2421% (results/nowcast_state.json, checked 2026-10-29T15:12Z by the watch, unchanged) → dev −0.0221pp. Panel mean (n=2): −0.0196pp, just inside the ≤0.02pp reject band; the metric is the mean over ~10 days, so no verdict yet. Row in results/h45_cpi_mu.jsonl. Window to Nov 9; catalyst Oct CPI print Nov 10, 8:30am ET. Stays TESTING.
- **Verdict:** —
- **Note:** Flash red-team flag carried forward: the Cleveland Fed nowcast is itself biased vs private consensus (post-pandemic residual seasonality, energy passthrough lags) — a persistent gap could be nowcast error, not market error. The verdict must note this confound; a ladder-vs-survey-consensus check would separate the two if a consensus input is available. Cost: free (Kalshi + Cleveland Fed keyless feed). Catalyst: October CPI print, Nov 10, 8:30am ET.

---

### H-046 — Weather ladder as forecaster: ladder mean vs NWS point forecast, scored against ASOS actuals
- **Proposed:** 2026-10-28
- **Status:** TESTING (hard window: collection to Nov 10, 2026, verdict by Nov 11, 2026 after final actuals)
  the no-waiting-room rule; backfill prior recorded Oct 28, first
  forward skill points land Oct 29 when Oct 28 actuals finalize;
  Flash-triage winner #1, 2026-10-28, ranked 1st, 22/30)
- **Market(s):** KXHIGHNY / KXHIGHCHI / KXHIGHLAX (daily high-temperature ladders); NWS point forecast (S-002); IEM ASOS actuals (S-030, TRIAL from today)
- **Hypothesis:** over Oct 28–Nov 10, the Kalshi ladder's probability-weighted mean is a WORSE predictor of the ASOS station actual high than the NWS point forecast (higher MAE by ≥0.5°F on the panel).
- **Mechanism:** retail point-betting distorts the ladder's mean (H-004's warmth bias, panel mean +1.55°F through Oct 28) while the NWS forecast is a professional model; if the ladder's mean beats the forecast, the "retail distorts weather prices" story inverts — that result falsifies the bias-as-edge reading of H-004. (Different cut from H-004's bias-vs-forecast and H-044's width-vs-ensemble: this is forecast SKILL against actuals.)
- **Test:** anchor the daily ladder settlements (next-day actuals). Daily Oct 28–Nov 10: NWS forecast high (S-002), Kalshi ladder mean (h4 read), ASOS actual high (S-030 IEM feed, one-day lag — actuals are partial at the morning read and only final the next day, so each day's skill point lands on a one-day lag, stated upfront). Metric: MAE(ladder mean) − MAE(NWS forecast) over ~30 city-days. Predicts ≥ +0.5°F (ladder worse). REJECT (inverts) if ladder MAE ≤ forecast MAE. Free (Kalshi + NWS + IEM keyless). Collection starts Oct 29 (this cron; Oct 28's skill points land Oct 29 when today's actuals finalize).
- **Counterparty:** weather-ladder point bettors (the flow that would have to be wrong for the ladder to lose to the forecast).
- **Why-it-survives:** nobody scores the weather ladder as a forecaster — it is traded as a betting book, not evaluated as a model, and settlement actuals are public but unwired into the lab's reads until S-030.
- **Economics:** thin as a standalone trade (~$0.20–0.40/trade per city-day) — its value is as the model-validation leg for H-004: if the ladder loses to the forecast by ≥0.5°F, the warmth bias is a real edge input; if it wins, H-004's bias is forecast error, not market error, and the lab stops trading it. Daily settlement, no lockup.
- **Result:** —
  2026-10-29 (day-1 forward points; Oct 28 actuals finalized Oct 29): ASOS Oct 28 actuals via IEM daily API — Central Park (NYC) 61.0°F, Midway (MDW) 76.0°F, LAX 74.0°F. Oct 28 h4 rows: CHI NWS 74 / ladder mean 75.93; LAX NWS 72 / ladder mean 74.27; NYC gate-failed (no mean). Skill: CHI ladder err |75.93−76| = 0.07 vs NWS err 2.0; LAX ladder err 0.27 vs NWS err 2.0. Day-1 panel: MAE ladder 0.17°F vs MAE NWS 2.0°F, ladder-minus-NWS −1.83°F — AGAINST H-046's prediction (ladder worse by ≥0.5°F), consistent with the Oct 28 backfill prior (ladder MAE 0.78 vs NWS 1.94 on Oct 20–27, n=16). No dedicated h46 results file yet — day-1 points recorded in this ledger note; a results/h46_weather_skill.jsonl file is queued for the next run's writer. Stays TESTING (window to Nov 10).
- **Verdict:** —
- **Note:** BACKFILL PRIOR (2026-10-28, S-030 first dataset, results/s30_asos_first.json): on completed H-004 panel days Oct 20–27 (n=16), the ladder BEAT the forecast against actuals (MAE 0.78°F vs 1.94°F, ladder-minus-NWS −1.16°F), driven by LAX days where NWS underforecast by 4–6°F while the ladder tracked actuals. This backfill is a design-validation, NOT the forward test panel — but it means H-046 starts against its own prediction, and a forward confirm would be a genuine inversion of the H-004 edge story. Flash red-team flag carried forward: the Kalshi contract settles on the ASOS maximum calendar-day temperature in the daily climate report — which is exactly what S-030 pulls, so the test is apples-to-apples on settlement; the NWS point forecast predicts the meteorological daytime peak and can miss midnight/pre-frontal spikes, which is a forecast-side confound to note, not a ladder-side excuse. Cost: free. Depends on S-030 (TRIAL).

---

### H-047 — Decision-day December-leg cross-venue speed gap (Kalshi Dec-H0 vs PMUS Dec no-change)
- **Proposed:** 2026-10-28
- **Status:** INCONCLUSIVE (2026-10-29 — +4h read missing) (entered 2026-10-28, same run as triage, per
  the no-waiting-room rule; baseline already recorded Oct 28;
  Flash-triage winner #2, 2026-10-28, ranked 2nd, 21/30)
- **Market(s):** Kalshi KXFEDDECISION-26DEC-H0 vs PMUS rdc-usfed-fomc-2026-12-09-nochng
- **Hypothesis:** in the hours after the Oct 28 2pm ET FOMC decision, PMUS's December no-change leg reprices first and Kalshi's Dec-H0 leg lags, widening |dev| to ≥3.5c at the +4h read before converging by next morning.
- **Mechanism:** PMUS's macro book is rebate-backed and deeper; Kalshi's December back-month book has fewer makers quoting it, so retail flow moves it with a lag. (Different cut from H-037's December LEVEL gap on daily mornings and H-033's Kalshi-Dec-vs-FedWatch overreaction: this is intraday SPEED, cross-venue.)
- **Test:** anchor the Oct 28 2pm ET decision + 2:30pm ET presser. Baseline this morning Oct 28 (this cron, via the H-037 read): Kalshi Dec-H0 20.5c vs PMUS Dec no-change 22.5c → dev −2.0c. Post-decision read ~3pm PT (+4h, owned by the 2h thesis-watch afternoon cycle — flagged handoff; if the watch misses it, the test is INCONCLUSIVE, not confirmed, per the H-009 lesson) and next-morning read Oct 29 9am PT (this cron). Metric: dev = Kalshi Dec-H0 mid − PMUS Dec no-change mid. Predicts |dev| ≥ 3.5c at the +4h read (widened from the −2.0c baseline in the same direction) converging toward baseline by next morning. REJECT if |dev| stays within 1c of baseline at both reads. Free (Kalshi + PMUS gateway).
- **Counterparty:** Kalshi December retail flow and slow back-month makers.
- **Why-it-survives:** back-month books get less quoting attention; the decision-afternoon repricing window is hours, and the two venues' books are not fungible.
- **Economics:** Dec-H0 ~20c, 1.5–2c lag edge, ~65 contracts at the $13.29 cap ≈ $1.00–1.30/trade, repeating for the Dec 9 meeting and Nov 18 minutes — BUT Flash's fee flag is carried honestly: the taker fee on a 20c contract is ceil(0.07×1×0.20×0.80) = 2c, so a 1.5–2c gross lag is fee-marginal as a taker trade and only executable via passive limit orders (maker) or on a ≥3.5c widening. The test measures the lag; execution needs the maker route.
- **Result:** baseline 2026-10-28 (this cron): Kalshi Dec-H0 20.5c vs PMUS 22.5c → dev −2.0c. Post-decision +4h read pending (watch afternoon cycle); next-morning read Oct 29 (this cron).
  2026-10-29 (next-morning read, this cron): today's h37 read (dev −1.0c) is within 1c of the −2.0c baseline, but the +4h read is MISSING — the 2h watch wrote no Oct 28 afternoon h37 row. VERDICT below.
- **Verdict:** INCONCLUSIVE — REJECT requires BOTH the +4h and next-morning reads within 1c of baseline (the test's own H-009-lesson note), and the +4h read never landed (the watch wrote no Oct 28 afternoon row). The next-morning read alone (dev −1.0c vs −2.0c baseline, within 1c) is consistent with fast convergence but cannot confirm it; the speed claim is unproven, not disproven.
- **Note:** Flash red-team flag carried forward: a 4-hour lag on a decision afternoon is generous — cross-market arb bots reprice in seconds when the gap is executable, so a persistent +4h gap likely means wide spreads, stale unhittable quotes, or a structural basis difference (e.g. settlement/cut-off divergence) rather than a tradeable lag. The verdict must report spreads alongside mids at the +4h read; a gap inside the spread is not an edge. Cost: free.

### H-048 — Senate tail legs vs ladder-implied correlation (Kalshi-internal)
- **Proposed:** 2026-10-29
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi RSENATESEATS-27 (15 legs)
- **Hypothesis:** the tail legs (B45 = R≤44, A57 = R≥58) are mispriced relative to the correlation the ladder's own interior legs imply — i.e., fitting rho to the interior legs (E46–E54) predicts tail masses that differ from the traded tail mids by ≥2c.
- **Mechanism:** interior legs are quoted by ladder makers tracking the ladder's own shape; tail legs are thin and retail-driven, priced off stale polling-error correlation (the lab's imported rho=0.65 vs the market-implied ~0.15–0.25 from the T-002 recalibration lesson). If the tails are priced off a different (fatter) rho than the interior, the ladder is internally inconsistent — a within-venue consistency gap, not a model-vs-market gap. If the interior-fitted rho predicts the tails within 1c, the ladder is consistent and the story dies.
- **Test:** anchor Nov 3 midterms. Daily Oct 29–Nov 2: fit rho via senate_model.simulate() with live race probs (Kalshi race quotes), choosing the rho whose simulated interior-leg distribution best matches the traded interior mids; predict B45/A57 from the fitted rho; compare to traded tail mids. Metric: mean |fitted tail − traded tail| over days. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only).
- **Counterparty:** tail-leg makers pricing off stale correlation. **Why-it-survives:** fitting rho to 15 interior legs and checking tails is work nobody does on a 5-day fuse; the tails are thin and retail-driven. **Economics:** B45 bid 10 / ask 11 (spread 1c, live Oct 29), taker fee at 11c = 1c; if fitted-rho fair is ≥2c above the ask, edge net of fee ~1c+; probationary cap $6.50 max loss (2.5% of ~$260) → ~59 contracts → ~$0.60–1.20/trade; resolves Nov 3. Leg/side: BUY B45 YES at 11c ask, marketable (contingent on the fitted gap clearing 2c).
- **Result:** 2026-10-29 (day-1, this cron): FIRST READ PARTIAL — the copula-rho fit needs live race probs (senate_model.assemble_probs fetches Kalshi race quotes), blocked this run by the Kalshi 429 hard stop on bulk pulls (see S-034 note: no further Kalshi API calls this run). Offline baseline instead: normal fit to interior legs E45–E54 (mass 92.0c, mean 48.65, sd 2.45) predicts B45 4.49c vs actual 10.5c (normalized 9.63c on the 109.0c ladder sum) → gap +5.14pp; A57 predicted 0.01c vs actual 1.5c (normalized 1.38c) → gap +1.36pp. CONFOUND STATED UPFRONT: the single-factor copula mixture is leptokurtic, so the normal null OVERSTATES any dislocation — the normal baseline is not evidence of a tradeable gap. The real test (rho fitted to live race probs) is the day-2 read (next run, when Kalshi pulls resume). Row in results/h48_tail_rho.jsonl. Daily reads Oct 29–Nov 2. Stays TESTING.
- **Verdict:** —
- **Note:** Flash red-team flag carried forward: tail pricing may be longshot bias / inventory premium for un-hedgeable jump risk, not a correlation misfit — the fitted-rho test separates the two only if the interior fit is tight (if interior legs themselves deviate from the fitted copula by >1c, the model, not the tails, is wrong). Cost: free. Depends on senate_model.py + live race quotes.

### H-049 — H-039 X=215 robustness: non-uniform split sensitivity (validation-track)
- **Proposed:** 2026-10-29
- **Status:** TESTING (hard window: collection to Nov 2, 2026)
- **Market(s):** Kalshi KXRHOUSESEATS-27 buckets vs PMUS scc-hrep-rep-2026-11-03-gte215 (feeds off H-039's reads; no new collection)
- **Hypothesis:** H-039's X=215 dev (Kalshi-implied P(R≥215) above PMUS gte215, 5-day uniform-split mean +3.05c) is a uniform-split artifact — it collapses below 1c under plausible non-uniform within-bucket shapes.
- **Mechanism:** the 213-217 bucket's mass need not be uniform; the straddle assumption (0.6 × bucket mid) manufactures the gap if the true mass skews low (toward 213). If the dev survives all plausible splits, H-039's X=215 leg stands; if it collapses under the low-split bound, the leg is a mapping artifact, not an edge. (Different cut from H-039's cross-venue test: this is the mapping's internal validity.)
- **Test:** anchor Nov 3 midterms. Daily Oct 29–Nov 2: recompute X=215 dev under non-uniform splits (mass concentrated at 213, low-center f=0.2, triangular-centered f=0.5, uniform f=0.6, mass at 217 f=1.0) using H-039's bucket mids. Metric: dev range across splits. Predicts the dev collapses below 1c under the low-split bound (artifact). CONFIRM-AS-REAL if the dev stays ≥2c under ALL splits. Free (offline recomputation on H-039's rows).
- **Counterparty:** n/a (validation). **Why-it-survives:** n/a — this decides whether H-039's strongest leg is real before any trade-shaped work. **Economics:** no trade; the value is killing or confirming a ~$0.50/trade candidate before the Nov 3 window closes.
- **Result:** 2026-10-29 (day-1, this cron): today's buckets — 213-217 mid 3.35c, buckets ≥218 sum 13.0c, PMUS gte215 13.5c. X=215 dev by split: mass-at-213 −0.50c; low-center (f=0.2) +0.17c; triangular-center (f=0.5) +1.17c; uniform (f=0.6) +1.51c; mass-at-217 +2.85c. Dev range [−0.50c, +2.85c] SPANS ZERO — today's X=215 dev is NOT robust to the low-split bound; the uniform panel mean (+3.05c) sits mid-range, not at a robust bound. Note the smooth-fit direction amplifies the dev (neighbors 208-212: 6.4 and 218-222: 6.25 both exceed 213-217's 3.35, so a smooth interpolation puts MORE mass in 213-217) — the dev's sign depends on the assumed within-bucket shape, which is exactly what this test measures. Row in results/h49_x215_robust.jsonl. Day-2 read adds the panel-mean sensitivity (needs bucket-mid history stored per day — the h39 writer should store bucket mids going forward). Daily reads Oct 29–Nov 2. Stays TESTING.
- **Verdict:** —
- **Note:** Flash red-team flag carried forward: the counter-argument IS the hypothesis (the uniform split was naive) — if historical House seat distributions cluster binomially around model means, uniform splitting almost certainly fabricated part of the gap. The verdict must report the full split range, not a single number. Cost: free. Depends on H-039's reads.

---

### H-050 — Maker rebate + spread: resting orders on PMUS beat taker execution on Kalshi (validation-track, quoting direction)
- **Proposed:** 2026-10-29
- **Status:** TESTING (validation-track, hard window: collection to Nov 10, 2026, verdict by Nov 11, 2026; does not count toward trade-track WIP cap)
- **Market(s):** PMUS Senate/House control (gateway BBO) vs Kalshi CONTROLS-2026 / CONTROLH-2026
- **Hypothesis:** resting paper orders at the BBO on PMUS earn spread + maker rebate net of adverse selection, beating taker execution on Kalshi by >=1c per share over the paper panel.
- **Mechanism:** PMUS pays makers a rebate of -0.0125*p*(1-p) per share (about 0.3c at 60c), while Kalshi charges takers about 2c at 60c; retail marketable flow hits resting orders, so the maker captures spread plus rebate, and adverse selection is limited on liquid control books where fair value moves slowly except on news days, which are measured separately.
- **Test:** daily Oct 30-Nov 10: paper-rest at PMUS BBO, simulate a fill when the BBO moves through the order, record spread capture, rebate, and the adverse move in the next hour from snapshot/trade data. Metric: mean net per filled share = spread/2 + rebate - adverse move. Predicts >= +1.0c. REJECT if <=0c. Sample: ~10 days x 2 books, target >=20 paper fills. Free (PMUS gateway + Kalshi snapshot). First read Oct 30: baseline spreads and rebate math.
- **Counterparty:** marketable retail flow hitting resting orders. **Why-it-survives:** nobody in the lab has measured maker economics, only taker fees; the quoting template exists but no test has ever been run in this direction. **Economics:** validation only, no trade; if paper net >=1c, next step is a quoting plan plus the fill-tracking prerequisite and a probationary live test; if <=0c, kill quoting as a standalone edge.
- **Result:** 2026-10-29 (baseline, this chat, not a panel read): control books are tight in recent snapshots (1c spreads), PMUS maker rebate at 60c is about 0.3c/share, Kalshi taker fee at 60c is about 2c, so the maker-vs-taker swing is about 2.3c/share before adverse selection. That swing is the thing to measure, not a result. Panel starts Oct 30 (hypothesis job).
- **Verdict:** —

---

### H-051 — Kalshi Liquidity program pools pay resting liquidity enough to matter (validation-track, quoting direction)
- **Proposed:** 2026-10-29
- **Status:** TESTING (validation-track, hard window: collection to Nov 10, 2026, verdict by Nov 11, 2026; does not count toward trade-track WIP cap)
- **Market(s):** Kalshi CONTROLS-2026 / CONTROLH-2026 (liquid control books, for pool measurement)
- **Hypothesis:** Kalshi Liquidity program daily pools pay resting liquidity enough that resting paper orders earn >=1c per resting contract per day on at least one liquid market, even when spread capture alone is about zero.
- **Mechanism:** Kalshi pays per-market daily pools ($1-$1,000/market/day, pro-rata by qualifying resting-liquidity share, US members eligible, makers not excluded, program ends Jan 1, 2027). The lab has cited this as an edge for weeks but has never measured a per-market pool, a resting share, or the qualifying criteria, so the edge is unmeasured, not disproven.
- **Test:** daily Oct 30-Nov 10: (1) document pool size and qualifying rules per market from Kalshi program docs/API, (2) paper-rest on CONTROLS-2026 and CONTROLH-2026 at BBO, measure time-at-BBO and hypothetical share of the resting book, (3) estimate pool earnings per resting contract per day = pool * share / resting contracts. Predicts >=1c/contract/day on at least one liquid market. REJECT if <0.2c on all measured markets. Sample: 10 days x 2 markets. Free (Kalshi docs + snapshot). First read Oct 30: pool discovery.
- **Counterparty:** Kalshi's liquidity program, not another trader. **Why-it-survives:** the pool is a subsidy, not a mispricing that other makers arbitrage away instantly, and the lab has never wired it into a read. **Economics:** validation only; if pools are material, next step is a quoting plan with fill-tracking; if pools are $1-5/day on liquid books, kill liquidity as an edge and stop citing it.
- **Result:** 2026-10-29 (baseline, this chat, not a panel read): program ends Jan 1, 2027, pools $1-$1,000/market/day per MEMORY, and no per-market pool measurement exists in the repo yet. That absence is the laziness Vinny flagged Oct 29. Panel starts Oct 30 (hypothesis job).
- **Verdict:** —
