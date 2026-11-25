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


12. **Bias for action, autonomous inputs, supporting sources (2026-10-29, Vinny).** If the red-team is clean and the numeric gates pass, even if borderline (small n, one gate marginal), ARM probationary — do not hold for more evidence. Hold only if the red-team is EXIT or flags are unresolved, or a gate fails mechanically. This replaces the old "ambiguous calls stay PAPER" default for clean-red-team cases; T-014 is still blocked because its red-team was EXIT, not clean. Senate model inputs are autonomous: expand senate_model.py to consume polling, ratings, fundraising, or spending sources without Vinny's permission, and tell him only if an external API, key, or account action is needed. Supporting sources that feed a current TESTING hypothesis or LIVE-ARMED thesis are always eligible, bypass the PROPOSED cap of 5, and are added immediately; two new exploration directions per day is the daily FLOOR, not a cap (2026-11-02, Vinny) — find two every day, more when the material allows. If a supporting source needs Vinny, name the exact action and time estimate that same run. Nov 4 deadline stands, no extension assumed.


13. **WIP cap lifted (2026-10-30, Vinny).** No cap on trade-track TESTING entries — the 10-entry cap from 2026-10-28 was arbitrary and is removed. Hard windows with a verdict at close, same-day graduation, and fix-or-kill are the discipline, not a count.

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
- **Status:** INCONCLUSIVE (2026-11-04 — window closed, <2h bucket n=7 vs ~30 bar; see Verdict)
- **Market(s):** KXATPMATCH, KXWTAMATCH
- **Hypothesis:** Kalshi tour-level underdogs systematically shorten (their YES
  price rises) in the final 2 hours before a match relative to book consensus.
- **Mechanism:** recreational money chases longshots late; Kalshi's retail-heavy
  book absorbs it while sharper books hold the line.
- **Test:** tennis_clv.py snapshots every 2h; compare dev_c (consensus minus
  Kalshi mid) at >4h vs <2h before commence, per underdog leg. Need ~30
  underdog-leg snapshots. ~3 Odds API credits/snapshot while tournaments active.
- **Result:** 2026-10-31: NULL (expected quota outage) — tennis_clv.py fails loud as designed: Odds API OUT_OF_USAGE_CREDITS, 0 credits spent, file unchanged at 205 rows, last snapshot Oct 18. Panel unchanged (205 rows, 67 underdog legs, mean dev_c +1.12c). Stays TESTING; kill Nov 4 if no new snapshot or <2h bucket still empty (quota resets Nov 1).
  2026-10-31 (midday-1412): no change — quota still resets Nov 1; kill Nov 4 if no new snapshot or <2h bucket still empty.
  2026-11-01 (day-14, via tennis_clv.py): QUOTA RESET CONFIRMED — snapshot landed (16 legs, 1 credit, Paris R1 matches commencing Nov 2 10:00Z). File now 221 rows; underdog-leg rows 110, mean dev_c +0.86c (was 67 legs / +1.12c at 205 rows — the count here is rows, not distinct legs). <2h bucket still has only 1 row EVER (dev 2.49c): today's rows are 17–19h out, and the 08:46 PT run can never catch a 02:00 PT commence inside 2h. FIX TASK (owner: 2h watch, due Nov 3): run tennis_clv.py on the 00:12 PT cycle Nov 2–3 so the Paris R1/R2 <2h bucket fills; if the bucket is still empty at Nov 4, the test closes per its kill condition (INCONCLUSIVE/STALE with writeoff) — the morning run alone cannot collect the key bucket. Stays TESTING.
  2026-11-02 (day-15, via tennis_clv.py): snapshot landed (18 legs, 17 events, 1 credit, Paris R1). File now 239 rows. <2h bucket FILLING: 2 pre-match <2h underdog legs today (Droguet 0.22h out dev -0.3c; Shapovalov 1.22h out dev +0.82c). Bucket now 3 rows, mean dev_c +1.00c vs >4h +0.85c (n=108) — against the shortening prediction on tiny n. Underdog rows total 119, mean dev_c +0.90c. JACMAC row is in-play (commence -0.95h, Jacquet dev +4.94c) — excluded from the pre-match bucket. The 00:12 PT fix task for Nov 2–3 is moot for Nov 2 (the morning run caught <2h rows: Paris R1 commences 17:00Z = 09:00 PT). Kill Nov 4 if the <2h bucket stalls. Stays TESTING.
  2026-11-03 (day-16, via tennis_clv.py): snapshot landed (20 legs, 14 events, 1 credit, Paris R2 + R1 evening matches). File now 259 rows. <2h bucket: 2 new pre-match <2h underdog legs (Norrie 1.23h out dev +1.12c; Struff 0.73h out dev -0.06c). Bucket now 4 rows, mean dev_c +0.40c vs >4h n=113 mean +0.86c — direction matches the shortening prediction (dev_c = consensus − Kalshi falls as the Kalshi price shortens) but n=4 is far below the ~30-leg bar and the gap is 0.46c. Underdog rows total 125, mean dev_c +0.85c. In-play rows excluded (BONFRI/MICLEH, commence in the past). Verdict Nov 4 (window closes). Stays TESTING.
  2026-11-03 (midday-1412): NO tennis snapshot this run — the morning read already captured the day's pre-match <2h legs (Norrie, Struff); a 14:12 PT snapshot would catch the Paris evening matches in-play, not pre-match <2h, so it cannot add to the bucket. The 00:12 PT cycle + Nov 4 morning read own the remaining collection before the Nov 4 verdict. Bucket stands at 4 rows vs the ~30-leg bar — the verdict turns on the 4-row panel as recorded. Stays TESTING.
  2026-11-04 (day-17, VERDICT DAY, via tennis_clv.py): snapshot landed (20 legs, 10 events, 1 credit, Paris R2). File now 279 rows. <2h bucket: 3 new pre-match <2h underdog legs (Tirante 0.21h out dev +0.52c; Michelsen 1.21h out dev +1.18c; Berrettini 0.21h out dev +0.51c). Bucket FINAL n=7, mean dev_c +0.54c vs >4h n=116 mean +0.85c — direction matches the shortening prediction (dev_c falls 0.31c as the Kalshi price shortens) but n=7 is far below the ~30-leg bar and the 0.31c gap is ~1.5 standard errors, indistinguishable from noise. Underdog rows total 132, mean dev_c +0.83c. The 00:12 PT fix-task cycle (owner 2h watch) NEVER ran — the bucket filled only because Paris R2 commences 17:00Z = 09:00 PT, inside 2h of the 08:47 PT run. Window closes today per the kill condition.
- **Verdict:** INCONCLUSIVE (2026-11-04) — the <2h bucket reached only n=7 of the ~30-leg bar at window close; the 0.31c dev_c fall (<2h +0.54c vs >4h +0.85c) is in the predicted direction but statistically indistinguishable from noise, and the collection fix (00:12 PT cycle) never ran. The shortening question is unanswered, not rejected — a rerun would need the overnight cycle owned and confirmed before the window opens.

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
- **Status:** REJECTED (2026-10-30, Vinny's explicit call in main chat — keep as REJECTED, do not keep the Jan 8 schedule)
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
  2026-10-30: FIX DONE — subagent verified wide-release dates for all 14 mapped films via web search (no files edited). 13/14 have a dated commercial release; only Artificial lacks a firm date (limited Dec 25, wider expansion January 2027 TBD). Only 5/14 have a confirmed WIDE release: I Love Boosters (May 22, 2026 — already released), Fjord (Oct 9, 2026 — already released), Wild Horse Nine (Nov 6, 2026), Paper Tiger (Nov 20, 2026), Elsinore (US wide Dec 24, 2026). The other 8 are dated LIMITED/platform releases. (c) READ SCHEDULE: Nov 6 — Being Heumann (limited), Club Kid (limited), Wild Horse Nine (wide); Nov 20 — Paper Tiger (wide), Minotaur (US); Dec 4 — Behemoth! (nationwide), Tender Loving Care; Dec 11 — The Debut, Ink (limited); Dec 24 — Elsinore (wide); Dec 25 — Artificial (limited). (d) +14d READS: Nov 20, Dec 4, Dec 18, Dec 25, Jan 7–8; Artificial's (d) unschedulable until Neon names the January expansion date. I Love Boosters / Fjord (c) and (d) reads are already past (May 22 / Jun 5; Oct 9 / Oct 23) — not schedulable, recorded as missed. Full (c)/(d) panel completes ~Jan 8, 2027. Design note: phase 1 printed flat (13/14 no repricing), so the give-back phase is moot for most legs, but the reads stand as scheduled. Back to TESTING.
- **Verdict:** REJECTED (2026-10-30, Vinny's explicit call in main chat) — phase 1 was flat on 13/14 legs, no repricing, so the give-back phase is moot; the Jan 8, 2027 (c)/(d) read schedule is dropped, not kept. Argon's case stands. Original verdict history follows. 2026-10-06: LFF lineup mapping DONE — the (a)->(b) festival-buzz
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
- **Status:** CONFIRMED (2026-11-03 — panel mean +1.66°F over 24 city-days; see Verdict)
- **Market(s):** KXHIGHNY (and other KXHIGH* city dailies)
- **Hypothesis:** the full ladder of 1-day high-temp buckets prices ~2°F warmer
  than the NWS forecast implies.
- **Mechanism:** observed 2026-10-01: whole KXHIGHNY ladder sat ~2°F warmer
  than NWS; retail anchors on "feels like" / yesterday's temp, not the forecast
  distribution.
- **Test:** each morning, record NWS forecast high vs the probability-weighted
  mean of the Kalshi ladder; track the bias across ~14 days x several cities.
  Free (Kalshi + NWS).
- **Result:** 2026-10-31 (day-12, via h4_weather_read.py): CHI only computable, bias -1.6F (NWS 63, Kalshi mean 61.4, 6 two-sided); NYC/LAX gate-failed (3 two-sided each, need >=4). Panel n=21 city-days, mean +1.60F (was n=20, +1.76F). Row in results/h4_weather_bias.jsonl. Verdict by Nov 4.
  2026-10-31 (midday-1412, afternoon-tail check on today's ladders; ASOS max-so-far via IEM daily API, NWS via h4 import): NYC ASOS 58.0 / NWS 59 — T59 ("<59F") mid 94.0c and B59.5 mid 4.5c are mechanical near-settlement prints (day essentially done at 17:12 ET, max 58), not a mispricing; CHI ASOS 63.0 / NWS 63 — all tails 0.5c, no tails >=5c; LAX ASOS 71.0 (partial, afternoon) / NWS 65 — all tails 0.5c, T70 one-sided, no tails >=5c. NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). TWC-feed gap stands: no direct TWC feed is wired in the lab; the ASOS station max is the settlement-relevant observation (TWC's recorded max is the same station reading). Provisional H-046 note: Oct 31 CHI ASOS 63.0 = NWS 63, ladder mean 61.4 -> ladder err 1.6F vs NWS 0.0F; the skill point lands tomorrow when the actual finalizes. Rows in results/h4_weather_bias.jsonl (run=midday-1412, type=evening-tail).
  2026-10-31 (evening-2012, evening-tail check on today's ladders): NYC ASOS 58.0 (unchanged from midday, essentially final) — T59 one-sided (live YES bid, no NO levels; mid uncomputable, was 94c at midday), all other legs 0.5c; LAX ASOS 72.0 (final, +1.0 from midday 71.0) — T70 one-sided (live YES bid, no NO levels), all other legs 0.5c. NO tail leg priced >=5c with a computable mid in either city; the two one-sided winner legs are the mechanical near-settlement state, not a dislocation. CHI: NO READ — Kalshi 429 on the market-list fetch (see H-053 note for the hard stop). NWS forecast highs unavailable this evening (fetch failed — no daytime period left for Oct 31); ASOS is the anchor. NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). Nov 1 ladder listing NOT verified tonight (429 stop) — the Nov 1 morning run owns that check. Rows in results/h4_weather_bias.jsonl (run=evening-2012, type=evening-tail).
  2026-11-01 (day-13, via h4_weather_read.py): Nov 1 ladders VERIFIED LISTED for all three cities (KXHIGHNY/CHI/LAX-26NOV01) — the Oct 31 open check is closed. All three cities GATE-FAILED: only 3 two-sided legs each (need >=4), 3 zero-bid, total prob 0.99–1.03. Error rows only, no bias computed. Panel unchanged n=21 city-days, mean +1.60F. Collection to Nov 3, verdict by Nov 4. NOTE: the rows were produced when the reader ran `h4_weather_read.py --help` to check its CLI — the script has no argparse, so it executed normally; the rows are valid.
  2026-11-01 (midday-1412, afternoon-tail check on today's ladders; ASOS max-so-far via IEM daily API, NWS via h4 import): NYC ASOS 59.0 / NWS 61 — T60 one-sided (live YES bid, no NO levels; the winner leg, mid uncomputable), all other legs 0.5c; CHI ASOS 62.0 / NWS 63 — T64 one-sided (winner leg), all other legs 0.5c; LAX ASOS 71.0 (partial, afternoon) / NWS 67 — T70 one-sided (live YES bid; LAX max already 71 > 70, the winner leg), all other legs 0.5c. NO tail leg priced >=5c with a computable mid in any city; the three one-sided winner legs are the mechanical near-settlement state, not a dislocation. NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). Rows in results/h4_weather_bias.jsonl (run=midday-1412, type=evening-tail).
  2026-11-01 (evening-2012, evening-tail check on today's ladders; ASOS max-so-far via IEM daily API, range params year1/month1/day1/year2/month2/day2 — the year/month/day form now errors "Missing required start time information", see learnings.md): NYC ASOS 59.0 (unchanged, final) — T60 one-sided (winner leg), all other legs 0.5c; CHI ASOS 62.0 (unchanged, final) — T64 one-sided (winner leg), all other legs 0.5c; LAX ASOS 71.0 (unchanged from midday — no further rise by 20:35 PT) — T70 one-sided (winner leg), all other legs 0.5c. NO tail leg priced >=5c with a computable mid in any city. NWS forecast highs unavailable this evening (no daytime period left, same as Oct 31). NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). Rows in results/h4_weather_bias.jsonl (run=evening-2012, type=evening-tail).
  2026-11-02 (day-14, via h4_weather_read.py): NYC/CHI gate-failed (3 two-sided each); LAX computable, bias +3.29F (NWS 71, Kalshi mean 74.29). Panel n=22 city-days, mean +1.68F (was n=21, +1.60F). Collection to Nov 3, verdict Nov 4. Rows in results/h4_weather_bias.jsonl.
  2026-11-02 (midday-1412, afternoon-tail check on today's ladders; ASOS max-so-far via IEM daily API, range params): NYC ASOS 66.0 — all legs 0.5c except B65.5 (65-66, the winner leg) one-sided-live (live YES bid, no NO levels), mechanical near-settlement state; CHI ASOS 60.0 (verified at BOTH airports: MDW 60.0, ORD 60.0; NWS latest KMDW obs 59F at 21:25Z, falling) — T64 ('<64') 92.5c two-sided (mechanical, max already 60) BUT B64.5 (64-65 bucket) trades 6/7, mid 6.5-7.0c, 407 contracts bid at 6c — a stale-ladder tail quote ~6c above its ~0c fair value (needs +4F after sunset; both airports already at their max). First >=5c non-mechanical tail leg in the midday checks since Oct 31. NO trade: H-004 is TESTING with no armed thesis and no written trigger (T-011 rule); single-leg observation, not a panel graduation — logged for the evening run to re-check; the leg settles tonight. LAX ASOS 73.0 — all legs 0.5c except B73.5 (73-74, the winner leg) one-sided-live, mechanical. Rows in results/h4_weather_bias.jsonl (run=midday-1412, type=evening-tail).
  2026-11-02 (evening-2012, evening-tail check on today's ladders; ASOS max-so-far via IEM daily API, range params): NYC ASOS 66.0 (unchanged from midday, final) — B65.5 one-sided (winner leg), all other legs 0.5c; CHI ASOS 61.0 (+1.0 from midday 60.0) — B64.5 (64-65 bucket) fell 7.0 -> 2.0c, below the 5c tail bar (the midday ~6c stale quote decayed as the day ended); T64 one-sided (winner leg), all other legs 0.5c; LAX ASOS 73.0 (unchanged) — B73.5 one-sided (winner leg), all other legs 0.5c. NO tail leg priced >=5c with a computable mid in any city; the three one-sided winner legs are the mechanical near-settlement state, not a dislocation. NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). Rows in results/h4_weather_bias.jsonl (run=evening-2012, type=evening-tail).
  2026-11-03 (day-15, FINAL collection day, via h4_weather_read.py): CHI bias +1.02F (NWS 73, Kalshi mean 74.02, 4 two-sided); LAX bias +1.92F (NWS 72, Kalshi mean 73.92); NYC gate-failed (3 two-sided). Panel FINAL n=24 city-days, mean +1.66F (was n=22, +1.68F). Rows in results/h4_weather_bias.jsonl. Verdict below.
  2026-11-03 (midday-1412, afternoon-tail check on today's ladders; ASOS max-so-far via IEM daily API, range params): NYC ASOS 68.0 — B68.5 (68-69, the winner leg) one-sided-live, all other legs 0.5c; CHI ASOS 73.0 — B73.5 (73-74, the winner leg) one-sided-live, all other legs 0.5c; LAX ASOS 73.0 (partial, afternoon) — B73.5 (73-74, the winner leg) one-sided-live, all other legs 0.5c. NO tail leg priced >=5c with a computable mid in any city; the three one-sided winner legs are the mechanical near-settlement state, not a dislocation. NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). Rows in results/h4_weather_bias.jsonl (run=midday-1412, type=evening-tail).
  2026-11-03 (evening-2012, evening-tail check on today's ladders; ASOS via IEM daily API, range params): NYC ASOS 68.0 (final) — B68.5 one-sided-live (winner leg), other 5 legs 0.5c zero-bid; CHI ASOS 73.0 — B73.5 one-sided-live (winner leg), other 5 legs 0.5c zero-bid; LAX ASOS 73.0 — B73.5 one-sided-live (winner leg), other 5 legs 0.5c zero-bid. Only 6 legs still listed per city (near-settlement book). NO tail leg priced >=5c with a computable mid in any city; the three one-sided winner legs are the mechanical near-settlement state, matching the ASOS maxes exactly (NYC 68, CHI 73, LAX 73). NO weather trade: no TWC-anchored edge and no written trigger (T-011 rule). Rows in results/h4_weather_bias.jsonl (run=evening-2012, type=evening-tail).
- **Verdict:** CONFIRMED (2026-11-03) — the ladder prices warmer than the NWS forecast by +1.66°F on average over 24 city-days (stable across the panel: +1.76 at n=20, +1.60 at n=21, +1.68 at n=22, +1.66 at n=24), in the direction and roughly the magnitude the hypothesis predicted (~2°F). INTERPRETATION CAVEAT (H-046): the ladder BEATS the NWS forecast against ASOS actuals (forward panel MAE 0.81°F vs 2.17°F, n=6) — the +1.66°F gap is largely NWS underforecasting (worst on LAX, where NWS missed by 4–6°F on multiple days while the ladder tracked actuals), not a market mispricing. The bias as a vs-forecast gap is real; as a tradeable edge it inverts — do not trade the warmth bias without the H-046 skill read. Lesson in learnings.md.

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
- **Status:** REJECTED (2026-11-02 — panel below the predicted premium on both tails; see Verdict)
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
- **Result:** 2026-10-31 (day-13, via h26_tail_read.py): B45 model 15.02c vs Kalshi mid 14.5c -> premium -0.52c; A57 model 1.73c vs 1.5c -> premium -0.23c. Panel n=14: B45 mean -3.58c, A57 mean -0.60c — against the predicted >=+3c on both. Window closes Nov 2.
  2026-11-01 (day-14, via h26_tail_read.py): model tails (rho 0.65, 40k sims, true sim totals) B45 14.32c vs Kalshi mid 12.5c -> premium -1.82c; A57 model 1.63c vs Kalshi 0.5c (zero YES bid, ask 1.0 -> zero-path mid) -> premium -1.13c. Panel n=15: B45 mean -3.46c, A57 mean -0.64c — still against the predicted >=+3c on both. Window closes Nov 2; verdict tomorrow.
  2026-11-02 (day-15, FINAL, via h26_tail_read.py): model tails (rho 0.65, 40k sims, true sim totals) B45 17.00c vs Kalshi mid 15.5c -> premium -1.50c; A57 model 1.21c vs Kalshi 0.5c (zero YES bid, ask 1.0 -> zero-path mid) -> premium -0.71c. Final panel n=16: B45 mean -3.34c, A57 mean -0.64c — both ≤0 vs the predicted ≥+3c on both. Row in results/h26_tail_reads.jsonl.
- **Verdict:** REJECTED (2026-11-02) — the tail legs trade BELOW the copula model's true sim tails on both tails across the full panel (B45 mean premium −3.34c, A57 −0.64c, n=16), the opposite of the predicted ≥+3c lottery premium. Kalshi prices the Senate tails at or below the model, not above it — the lottery-premium story is dead on this ladder (extends H-005's finding from CPI tails to Senate tails).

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
- **Status:** REJECTED (2026-11-02 — control sits inside the ladder-implied interval; see Verdict)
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
- **Result:** 2026-10-31 (day-12, via h27_control_read.py): ladder interval [24.0c, 32.5c], CONTROLS-2026-R mid 28.5c -> violation 0.0c. Panel n=13, mean |violation| 0.39c — far below the >=2c bar. Window closes Nov 2.
  2026-11-01 (day-13, via h27_control_read.py): ladder interval [24.0c, 32.5c] (E56/E57/A57 all zero-bid -> 0.5c each), CONTROLS-2026-R mid 29.5c -> violation 0.0c. Panel n=17 rows, mean |violation| 0.29c — still far below the >=2c bar. Window closes Nov 2; verdict tomorrow.
  2026-11-02 (day-14, FINAL, via h27_control_read.py): ladder interval [17.5c, 26.0c], CONTROLS-2026-R mid 26.5c -> violation +0.5c (control just above the band). Final panel n=18, mean |violation| 0.30c — far below the >=2c bar (reject ≤1c). Row in results/h27_control_reads.jsonl.
- **Verdict:** REJECTED (2026-11-02) — the Senate control price sits inside (or within 0.5c of) the ladder-implied interval on every read; the mean |violation| is 0.30c (n=18) against a ≥2c predict bar. Control-vs-ladder parity holds — the segmentation story is dead.

---

### H-028 — House control: Kalshi lags PMUS daily moves
- **Proposed:** 2026-10-19
- **Status:** INCONCLUSIVE (2026-11-02 — 1 trigger day cannot carry the ≥70% bar; see Verdict)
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
- **Result:** 2026-10-31 (day-12, via s17_control_compare.py): devs House D -0.15c, House R -0.85c, Senate R -0.5c, Senate D +0.5c. TRIGGER RESOLVED: Kalshi House D 92.55 -> 93.85 (+1.30c) vs PMUS's Oct 30 +2.0c move -> CONCORDANT, 1/1 trigger days. PMUS House D 94.0 on Oct 31 (+1.0c, below the >=2c trigger — no new trigger). Window closes Nov 2.
  2026-11-01 (day-13, via s17_control_compare.py): devs Kalshi−PMUS: House D -0.55c, House R +0.45c, Senate R +0.5c, Senate D -0.5c. PMUS House D flat at 94.0 (0.0c move vs Oct 31) — NO new >=2c trigger day; Kalshi House D 93.85 -> 93.45 (-0.4c). Prior trigger stays 1/1 concordant. Window closes Nov 2; verdict tomorrow (1 trigger day cannot carry the >=70% concordance bar — expect INCONCLUSIVE on sample, not a lag confirm).
  2026-11-02 (day-14, FINAL, via s17_control_compare.py): devs Kalshi−PMUS: House D -1.05c, House R +0.15c, Senate R -0.5c, Senate D -0.5c. PMUS House D 94.0 -> 95.0 (+1.0c, below the >=2c trigger — no new trigger); Kalshi House D 93.45 -> 93.95 (+0.5c). Final tally: 1 trigger day, 1/1 concordant — the sample is too small to carry the >=70% concordance bar. Row in results/s17_control_compare.jsonl.
- **Verdict:** INCONCLUSIVE (2026-11-02) — only 1 trigger day (PMUS ≥2c move) in 14 days, 1/1 concordant; the ≥70% bar needs a sample that never materialized. The lag question is unanswered, not disproven — a lag test needs a news-rich window, and the final week was quiet on the House control books.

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
- **Status:** INCONCLUSIVE (2026-11-02 — panel between bars at window close; see Verdict)
- **Market(s):** Kalshi RSENATESEATS-27 (E46–E52) vs PMUS scc-senate-gop-2026-11-03-{46…52} (event 59842)
- **Hypothesis:** matched exact-seat legs show mean |Kalshi mid − PMUS mid| ≥2c, daily Oct 23–Nov 2.
- **Mechanism:** venue segmentation on thin ladders; different maker sets; the seats ladder is NOT in T-003's pair registry (verified today — grep for 59842/scc-senate-gop/RSENATESEATS in results/pmus_pairs.jsonl returns 0), so this cross-venue leg is unmeasured. If |dev| ≤1c, the segmentation story dies — that tight read falsifies it. (Different cut from H-026's Kalshi-vs-model tails and H-027's Kalshi-internal control-vs-ladder: this is cross-venue leg-level.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 23–Nov 2: dev = Kalshi E-leg YES mid − PMUS leg BBO mid on matched strikes 46–52 (both venues verified listed today via the market index: Kalshi RSENATESEATS-27 E-series, PMUS event 59842 legs 46/47/48/49/50/51/52). Metric: mean |dev|. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi + PMUS keyless gateway). Feeds T-003's pair backfill. Collection starts tomorrow (this cron).
- **Counterparty:** the other venue's maker set. **Why-it-survives:** not fungible; thin ladders get less maker attention; unmeasured. **Economics:** the 48 leg quoted 20/21 (1c spread); 2c devs → pair trades via T-003's paired harness; multi-leg capacity.
- **Result:** 2026-10-31 (day-9, via h35_seats_xvenue.py): E46 0.0, E47 0.0, E48 0.0, E49 -1.0, E50 0.0, E51 -2.0, E52 -3.0 -> day mean |dev| 0.86c. Panel mean n=9 mornings = 1.01c — between the <=1c reject bar and >=2c predict bar; verdict at window close Nov 2. Settlement-rules equivalence still UNVERIFIED — and H-054 (entered today) found the Kalshi/PMUS seats contracts differ materially (Feb 1 snapshot vs election attribution), which bears on this panel's devs. Row in results/h35_seats_xvenue.jsonl.
  2026-10-31 (midday-1412, snapshot 14:12 PT + fresh PMUS BBOs): E46 0.0, E47 0.0, E48 0.0, E49 -2.0, E50 0.0, E51 -2.0, E52 -3.0 -> midday mean |dev| 1.0c. E52 still -3.0c (Kalshi 5.5 vs PMUS 8.5, re-verified by a second PMUS pull) — the H-054 rules spread, not a new mispricing. Midday is a separate run-tagged observation; morning panel mean 1.01c unchanged. Row in results/h35_seats_xvenue.jsonl (run=midday-1412).
  2026-10-31 (evening-2012, snapshot 20:12 PT + fresh PMUS BBOs): E46 -1.0, E47 -1.0, E48 -1.0, E49 -2.0, E50 0.0, E51 -2.0, E52 -3.0 -> evening mean |dev| 1.43c. PMUS Senate legs firmed +1c across 46-48 (second-pull verified: 12.5/14.5/14.5); E52 still -3.0c (Kalshi 5.5 vs PMUS 8.5) — the H-054 rules spread. Evening is a separate run-tagged observation; morning panel mean 1.01c unchanged, still between the bars. Row in results/h35_seats_xvenue.jsonl (run=evening-2012).
  2026-11-01 (day-10, via h35_seats_xvenue.py): E46 -1.0, E47 -2.0, E48 -2.0, E49 -2.0, E50 0.0, E51 -1.0, E52 -2.0 -> day mean |dev| 1.43c. Kalshi below PMUS on every leg except E50. Morning panel n=10, mean 1.05c — still between the <=1c reject bar and >=2c predict bar; verdict at window close Nov 2. Settlement-rules equivalence still UNVERIFIED (H-054 caveat stands). Row in results/h35_seats_xvenue.jsonl.
  2026-11-01 (midday-1412, snapshot 14:12 PT + fresh PMUS BBOs): E46 -1.0, E47 -2.0, E48 -2.0, E49 -2.0, E50 0.0, E51 -2.0, E52 -2.0 -> midday mean |dev| 1.57c. PMUS Senate legs flat intraday except 46 (+1c); Kalshi E46 rose 12.5 -> 13.5, E51 fell 6.5 -> 5.5. Midday is a separate run-tagged observation; morning panel mean 1.05c unchanged, still between the bars. Row in results/h35_seats_xvenue.jsonl (run=midday-1412).
  2026-11-01 (evening-2012, snapshot 20:15 PT + fresh PMUS BBOs): E46 +1.0, E47 -1.0, E48 -2.0, E49 -2.0, E50 0.0, E51 -2.0, E52 -2.0 -> evening mean |dev| 1.43c. Kalshi E46 jumped 13.5 -> 16.5 and PMUS 46 firmed 14.5 -> 15.5; E52 still -2.0c (Kalshi 5.5 vs PMUS 7.5) — the H-054 rules spread. Evening is a separate run-tagged observation; morning panel mean 1.05c unchanged, still between the bars. Window closes Nov 2; verdict tomorrow. Row in results/h35_seats_xvenue.jsonl (run=evening-2012).
  2026-11-02 (day-11, FINAL, via h35_seats_xvenue.py): E46 0.0, E47 -2.0, E48 -2.0, E49 -3.0, E50 0.0, E51 -2.0, E52 -2.0 -> day mean |dev| 1.57c. Morning panel n=11, mean 1.10c — between the ≤1c reject bar and the ≥2c predict bar. Row in results/h35_seats_xvenue.jsonl.
- **Verdict:** INCONCLUSIVE (2026-11-02) — the morning panel mean |dev| is 1.10c (n=11), between the ≤1c reject bar and the ≥2c predict bar at window close. The persistent E52 −2c and E49 −3c legs are at least partly the H-054 rules spread (Kalshi Feb 1 snapshot vs PMUS election attribution), so the panel cannot separate segmentation from rules spread — the test closes between the bars, not as a confirm.

---

### H-036 — Kalshi Senate seats ladder internal sum-to-100
- **Proposed:** 2026-10-23
- **Status:** CONFIRMED (2026-11-02 — structural observation only, NOT a trade; see Verdict)
- **Market(s):** RSENATESEATS-27 (B45 + E45–E57 + A57 — 15 legs partitioning the seat count, verified 2026-10-23 via the Kalshi API)
- **Hypothesis:** Σ(leg YES mids) deviates ≥3c from 100c persistently, daily Oct 23–Nov 2.
- **Mechanism:** 15 legs quoted leg-by-leg to harvest retail flow; nobody enforces the cross-leg Σ=100 constraint; the full package needs 15 taker fills. If Σ stays 98–102c, the adding-up holds — that contained read falsifies it. (Different cut from H-027's control-vs-ladder interval, H-026's tails-vs-model, and H-035's cross-venue leg-level: this is the ladder's INTERNAL sum.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 23–Nov 2: |Σ(15 leg YES mids) − 100c| via the order-book mid convention (h27 leg-read rules; deep-OTM zero-YES-bid legs via the explicit zero path). Sample ~11 daily reads. Predicts persistent deviation ≥3c. REJECT if Σ stays 98–102c. Free (Kalshi only). Collection starts tomorrow (this cron).
- **Counterparty:** the ladder's maker sets. **Why-it-survives:** the 15-leg package is awkward to execute; deep-OTM legs get thin quoting; H-016's MLB ladder stayed 98–102c but the Senate ladder is thinner and more retail-driven. **Economics:** E48 is 20/21 (1c spread); a 3c+ violation concentrated in 3–4 legs is executable; the full 15-leg basket is fee-negative (Flash). A confirmed persistent violation maps to a concentrated-subset overlay, not the full basket.
- **Result:** 2026-10-31 (day-8, from snapshot 08:12 PT): Sigma = 105.5c, dev +5.5c. Trajectory: 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 / 109.0 / 104.5 / 105.5. Row in results/h36_seats_sum.jsonl. Window closes Nov 2. NOT graduated as a thesis (sum control per Vinny 2026-10-25 direction).
  2026-10-31 (midday-1412, snapshot 14:12 PT): Sigma = 104.5c, dev +4.5c (E53 3.5 -> 5.5, E49 9.5 -> 8.5 intraday). Separate run-tagged observation; morning trajectory unchanged. Row in results/h36_seats_sum.jsonl (run=midday-1412).
  2026-10-31 (evening-2012, snapshot 20:12 PT): Sigma = 102.5c, dev +2.5c (B45 12.5, E45 9.5, E46 11.5, E47 13.5, E48 13.5, E49 8.5, E50 8.5, E51 6.5, E52 5.5, E53 5.5, E54 3.5, E55 1.5, E56 0.5, E57 0.5, A57 1.5). Down 3.0c vs the morning 105.5c: B45 -2.0, E45 -1.0, E49 -1.0, E56/E57 -1.0 each (deep-OTM YES bids withdrawn; zero-path mids 0.5c per the h27 rule, E57 live-verified this run), partly offset by E53 +2.0 and E54 +1.0. Separate run-tagged observation; morning trajectory unchanged. Row in results/h36_seats_sum.jsonl (run=evening-2012).
  2026-11-01 (day-9, from snapshot 08:02 PT): Sigma = 103.5c, dev +3.5c (B45 12.5, E45 10.5, E46 12.5, E47 13.5, E48 13.5, E49 8.5, E50 8.5, E51 6.5, E52 5.5, E53 5.5, E54 3.5, E55 1.5, E56 0.5, E57 0.5, A57 0.5). Morning trajectory: 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 / 109.0 / 104.5 / 105.5 / 103.5. Window closes Nov 2. NOT graduated as a thesis (sum control per Vinny 2026-10-25 direction). Row in results/h36_seats_sum.jsonl.
  2026-11-01 (midday-1412, snapshot 14:12 PT): Sigma = 101.5c, dev +1.5c (B45 11.5, E45 10.5, E46 13.5, E47 13.5, E48 13.5, E49 8.5, E50 8.5, E51 5.5, E52 5.5, E53 5.5, E54 2.5, E55 1.5, E56 0.5, E57 0.5, A57 0.5). Down 2.0c vs the morning 103.5c: B45 -1.0, E51 -1.0, E54 -1.0, partly offset by E46 +1.0. Separate run-tagged observation; morning trajectory unchanged. Row in results/h36_seats_sum.jsonl (run=midday-1412).
  2026-11-01 (evening-2012, snapshot 20:15 PT): Sigma = 107.5c, dev +7.5c (B45 13.5, E45 11.5, E46 16.5, E47 13.5, E48 13.5, E49 8.5, E50 8.5, E51 5.5, E52 5.5, E53 5.5, E54 2.5, E55 1.5, E56 0.5, E57 0.5, A57 0.5). Up 6.0c vs midday: E46 +3.0, B45 +2.0, E45 +1.0 — the ladder's Σ is now at its widest since Oct 30 (109.0c). Separate run-tagged observation; morning trajectory unchanged. Window closes Nov 2. NOT graduated as a thesis (sum control per Vinny 2026-10-25 direction). Row in results/h36_seats_sum.jsonl (run=evening-2012).
  2026-11-02 (day-10, FINAL, from snapshot 08:02 PT): Sigma = 107.5c, dev +7.5c (B45 14.5, E45 12.5, E46 20.5, E47 12.5, E48 13.5, E49 7.5, E50 8.5, E51 5.5, E52 4.5, E53 3.5, E54 1.5, E55 1.5, E56 0.5, E57 0.5, A57 0.5). Morning panel n=11, mean dev +4.77c; trajectory 105.5 / 104.0 / 102.5 / 100.5 / 104.5 / 105.5 / 109.0 / 104.5 / 105.5 / 103.5 / 107.5 — 10 of 11 mornings outside 98–102c. Row in results/h36_seats_sum.jsonl.
- **Verdict:** CONFIRMED (2026-11-02) — the Senate ladder's Σ sits persistently above 100c (morning panel mean dev +4.77c, n=11; 10 of 11 mornings outside 98–102c). STRUCTURAL OBSERVATION ONLY: per Vinny's 2026-10-25 sum control, this is not a trade and does not graduate — the full 15-leg basket is fee-negative and the dev is spread across thin legs. The over-round is a standing property of the ladder's quoting, not a tradeable edge.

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
- **Status:** CONFIRMED (2026-11-02 — panel above the ≥2c bar; NO arming, T-015 Argon EXIT stands; see Verdict)
- **Market(s):** Kalshi KXRHOUSESEATS-27 (R-seat buckets) vs PMUS scc-hrep-rep-2026-11-03-gte* (event 59841)
- **Hypothesis:** Kalshi bucket-implied P(R seats ≥ X) deviates ≥ 2c (mean) from PMUS gte-X mids daily Oct 25–Nov 2.
- **Mechanism:** venue segmentation on the House seats ladder, unmeasured (the T-003 pair registry has no House seats pair; H-035 covers Senate seats only). Kalshi lists R-seat buckets (Below 193, 193-197, 198-202, 203-207, 208-212, 213-217, 218-222, 223-227, ... — verified Oct 24 via market_find on the fresh index); PMUS lists thresholds (gte180/185/190/195/200/205/210/215/220, event 59841) — the bucket/threshold format mismatch deters anyone from wiring the comparison. If |dev| ≤ 1c, the segmentation story dies — that tight read falsifies it. (Different cut from H-035's Senate exact-seat legs and H-028's House CONTROL lag: this is House SEATS levels, bucket-vs-threshold.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 25–Nov 2: Kalshi-implied P(R≥X) = Σ buckets entirely ≥ X plus a uniform-within-bucket split for the straddling bucket (assumption stated upfront; if the assumption drives the result — i.e., the dev collapses under a non-uniform split sensitivity — the test is INCONCLUSIVE, not confirmed). Thresholds X in {195, 200, 205, 210, 215, 220} or at bucket boundaries as the mapping requires. Metric: mean |dev| over thresholds × days. Predicts ≥ 2c. REJECT if ≤ 1c. Free (Kalshi + PMUS keyless gateway). Settlement caveat (standing T-012 rule): Kalshi settles 2027-02-01, PMUS ends 2027-01-15 — a persistent dev may be rules spread, not segmentation; check equivalence before any paired execution. Collection starts Oct 25 (this cron).
- **Counterparty:** the other venue's maker set; paired execution via the existing paired harness IF equivalence clears, else a Kalshi-side fade. **Why-it-survives:** unmeasured pair + format mismatch; nobody's CDF-mapping code wires buckets to thresholds. **Economics:** PMUS threshold legs liquid (Senate 48 leg quoted 20/21); 2c dev → ~$0.50/trade at the $13.29 cap, daily panel through Nov 3 with rapid resolution (election Nov 3, not an 8-month lockup).
- **Result:** 2026-10-31 (day-7): X=195 -3.3, X=200 -2.8, X=205 -0.52, X=210 -1.23, X=215 +1.29, X=220 -0.2 -> day mean |dev| 1.56c. Panel mean n=7 mornings = 1.95c — now just UNDER the >=2c bar (was 2.01c). T-015 already graduated 2026-10-30 (gates FAIL, Argon EXIT, DRAFT not armed) — closes not armed Nov 2 with H-039. Settlement-rules equivalence still UNVERIFIED. Row in results/h39_house_xvenue.jsonl.
  2026-10-31 (midday-1412, snapshot 14:12 PT + fresh PMUS BBOs): X=195 +3.15, X=200 +2.65, X=205 +0.53, X=210 -0.88, X=215 +1.60, X=220 -0.11 -> midday mean |dev| 1.49c. The low-threshold devs FLIPPED SIGN intraday on a sharp PMUS move — gte195 51.5 -> 44.5 (-7c), gte200 36.5 -> 31.5 (-5c), re-verified by a second PMUS pull — while Kalshi buckets barely moved (implied 48.2 -> 47.65 / 33.7 -> 34.15). PMUS repriced through Kalshi, not away from it. X=215 split range from the midday row: [-0.95, +3.3], low-center -0.10c — still NOT robust to the low-split bound, 5th straight read (H-049 stays closed). Midday is a separate run-tagged observation; morning panel mean 1.95c unchanged. Row in results/h39_house_xvenue.jsonl (run=midday-1412).
  2026-10-31 (evening-2012, snapshot 20:12 PT + fresh PMUS BBOs, second-pull verified): X=195 +8.25, X=200 +13.15, X=205 +14.33, X=210 +9.76, X=215 +6.30, X=220 +3.03 -> evening mean |dev| 9.14c. PMUS House thresholds COLLAPSED this evening — gte195 44.5 -> 40.5, gte200 31.5 -> 22.5 (-9c), gte205 ~22 -> 11.0 (spread widened to 2c, 10/12), gte210 18.5 -> 9.5 (-9c), gte215 10.5 -> 8.5, gte220 7.5 -> 6.5 — while Kalshi implieds ROSE slightly (48.75 / 35.65 / 25.33 / 19.26 / 14.80 / 9.53). X=215 split range from the evening row: [+3.75, +8.0], low-center +4.6c — ROBUST to the low-split bound for the first time (driven by the PMUS collapse, not the split; H-049 stays closed). CORRECTION: this run's first H-039 write used a buggy implied helper that counted the straddling 5-seat bucket whole instead of (hi-x+1)/5 — caught against the Oct 30 verified 12.12c check, rows deleted and rewritten from second-pull BBOs (see learnings.md). No single news trigger found in a quick search; the direction is consistent with forecaster consensus (D House ~235 seats) but Kalshi did not move — the venue divergence is the finding, cause unverified. Evening is a separate run-tagged observation; morning panel mean 1.95c unchanged. T-015 already graduated (gates FAIL, Argon EXIT, closes not armed Nov 2) — the evening blowout does not clear the red-team flags (settlement equivalence still UNVERIFIED) and does not re-open arming. Row in results/h39_house_xvenue.jsonl (run=evening-2012).
  2026-11-01 (day-8, via corrected (hi-x+1)/5 split + fresh PMUS BBOs): X=195 +9.3, X=200 +12.2, X=205 +11.02, X=210 +12.06, X=215 +8.31, X=220 +5.21 -> day mean |dev| 9.68c. The Oct 31 evening blowout PERSISTS into the morning (PMUS thresholds partly recovered — gte205 11.0 -> 16.5 — while Kalshi implieds rose). X=215 split range [+5.55, +10.15], uniform-split +8.31 — robust above 2c under EVERY split (H-049's artifact finding was read-specific: it held Oct 29–31 when PMUS sat higher, and fails when PMUS collapses — see learnings.md correction). Morning panel n=8, mean 2.92c — now ABOVE the >=2c bar. GRADUATION CHECK: panel crossed its bar with catalyst Nov 3 inside 14 days, but T-015 already graduated with gates FAIL and Argon EXIT — bias for action does NOT override a red-team EXIT, and settlement equivalence is still UNVERIFIED, so NO arming and no new draft; the panel crossing is reported here, not actioned. Window closes Nov 2. Row in results/h39_house_xvenue.jsonl; split row in results/h49_x215_robust.jsonl.
  2026-11-01 (midday-1412, snapshot 14:12 PT + fresh PMUS BBOs): X=195 +8.65, X=200 +4.55, X=205 +7.97, X=210 +11.08, X=215 +9.15, X=220 +4.82 -> midday mean |dev| 7.7c. PMUS thresholds moved mixed intraday — gte200 recovered 25.5 -> 32.0 (+6.5c, but on a 4c spread: a second pull minutes later printed 27/34, mid 30.5, so the X=200 dev is 4.55–6.05c and the panel mean 7.7–7.95c either way, still far above the >=2c bar; see learnings.md PMUS-flicker note), gte205 16.5 -> 18.5, gte215 8.5 -> 6.5 — while Kalshi implieds fell slightly (X=200 37.7 -> 36.55, X=215 16.81 -> 15.65). X=215 split range from the midday row: [+6.3, +11.05], robust above 2c under EVERY split for the second straight read. Midday is a separate run-tagged observation; morning panel mean 2.92c unchanged, still above the >=2c bar. T-015 already graduated (gates FAIL, Argon EXIT) — the midday blowout does not clear the red-team flags (settlement equivalence still UNVERIFIED) and does not re-open arming. Row in results/h39_house_xvenue.jsonl (run=midday-1412); split row in results/h49_x215_robust.jsonl.
  2026-11-01 (evening-2012, snapshot 20:15 PT + fresh PMUS BBOs): X=195 +10.75, X=200 +10.65, X=205 +8.77, X=210 +2.31, X=215 +9.14, X=220 +4.92 -> evening mean |dev| 7.76c. The blowout persists but is now UNEVEN and FLICKERING: PMUS gte210 printed 20/21 on the first evening pull (~20:20 PT, above gte205's 18/19 — an inverted pair, confirmed on a second pull 30s later) and had fallen back to 18/19 by a re-pull ~12 min later (duplicate-row cleanup re-read), so the X=210 dev moved +0.31 -> +2.31 between pulls; gte195 widened to a 4c spread (38/42) and gte200 to a 12c spread (21/33, mid 27.0 unchanged, second pull identical). The inversion was a transient book state, not a persistent mispricing (see learnings.md). Kalshi implieds rose slightly (X=200 36.55 -> 37.65, X=215 15.65 -> 15.64). X=215 split range from the evening row: [+6.2, +11.1], robust above 2c under EVERY split for the third straight read. Evening is a separate run-tagged observation; morning panel mean 2.92c unchanged, still above the >=2c bar. T-015 already graduated (gates FAIL, Argon EXIT) — the evening blowout does not clear the red-team flags (settlement equivalence still UNVERIFIED) and does not re-open arming. Row in results/h39_house_xvenue.jsonl (run=evening-2012); split row in results/h49_x215_robust.jsonl.
  2026-11-02 (day-9, FINAL, via corrected (hi-x+1)/5 split + fresh PMUS BBOs): X=195 +6.05, X=200 +4.45, X=205 +4.01, X=210 +4.94, X=215 +3.80, X=220 +2.77 -> day mean |dev| 4.34c. Morning panel n=9, mean 3.08c — above the >=2c bar. H-049 split check today: X=215 dev by split [mass-at-213 0.95, low-center 1.90, triangular 3.32, uniform 3.80, mass-at-217 5.70] — NOT robust to the low bound (supports the learnings correction that the artifact finding is read-specific). T-015 already graduated (gates FAIL, Argon EXIT); settlement equivalence still UNVERIFIED — NO arming. Row in results/h39_house_xvenue.jsonl; split row in results/h49_x215_robust.jsonl.
- **Verdict:** CONFIRMED (2026-11-02) — the morning panel mean |dev| is 3.08c (n=9), above the ≥2c bar, driven by the Oct 31 evening PMUS threshold collapse that persists into Nov 2 (PMUS gte thresholds sit well below Kalshi's bucket-implied probabilities on every threshold). NO ARMING: T-015's Argon red-team is EXIT and settlement equivalence (Kalshi Feb 1 vs PMUS Jan 15) is still UNVERIFIED, so the dev is confirmed as a measurement, not a trade. The X=215 leg is not robust to the low-split bound today — the artifact finding is read-specific, not a standing property.

---

### H-040 — Senate ladder sum-to-100, cross-venue: Kalshi Σ vs PMUS Σ
- **Proposed:** 2026-10-25
- **Status:** CONFIRMED (2026-11-02 — cheap control only, NOT a trade; see Verdict)
- **Market(s):** Kalshi RSENATESEATS-27 (15 legs) vs PMUS senate-gop-2026-11-03 (13 legs: lte45, 46–56, gte57 — verified 2026-10-25 via the gateway slug endpoint)
- **Hypothesis:** |Σ(Kalshi 15 leg YES mids) − Σ(PMUS 13 leg BBO mids)| ≥ 2c persistently, daily Oct 26–Nov 2.
- **Mechanism:** the two venues' ladder books are quoted by different maker sets and nobody enforces cross-venue adding-up; the partitions are mappable (Kalshi B45→PMUS lte45, E46–E56→PMUS 46–56, E57+A57→PMUS gte57), so the Σ comparison is apples-to-apples despite different leg counts. If |Σ_K − Σ_P| ≤ 1c, the segmentation story dies — that tight read falsifies it. (Different cut from H-036's Kalshi-INTERNAL Σ, H-035's leg-level devs, and H-027's control-vs-ladder interval: this is Σ-vs-Σ, the venue-level adding-up gap.)
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 26–Nov 2: Σ(Kalshi 15 mids, h27 leg-read rules) vs Σ(PMUS 13 BBO mids). Metric: mean |Σ_K − Σ_P| over ~8 days. Predicts ≥ 2c. REJECT if ≤ 1c. Free (Kalshi + PMUS keyless gateway). Caveat (standing T-012 rule): settlement-rules equivalence is UNVERIFIED — Kalshi settles seats held 2027-02-01, PMUS resolves on election-night attribution; a persistent Σ gap may be rules spread, not segmentation, and must be checked before any paired execution. Collection starts Oct 26 (this cron).
- **Counterparty:** the other venue's ladder maker set. **Why-it-survives:** not fungible; ladder Σ is an unmeasured aggregate (everyone measures legs, nobody sums both venues); H-035 already shows leg-level devs averaging 1.21c with a consistent Kalshi-below-PMUS sign, which predicts a Σ gap in the same direction. **Economics:** E48 20/21 liquid; a 2c Σ gap concentrated in 3–4 legs → ~$0.50/trade at the $13.29 cap, daily panel through Nov 3 with rapid resolution (election Nov 3, not a lockup).
- **Result:** 2026-10-31 (day-6): Kalshi Sigma 105.5c vs PMUS Sigma 111.5c (13 legs; gte57 quotable today at 1.5c) -> gap +6.0c. Panel gaps 9.0 / 6.0 / 6.0 / 3.0 / 3.5 / 6.0, mean 5.58c, above the >=2c bar. PMUS-side over-round, not directly executable; settlement equivalence UNVERIFIED. Row in results/h40_senate_sum_xvenue.jsonl. Window closes Nov 2. NOT graduated as a thesis (cheap control only).
  2026-10-31 (midday-1412, snapshot 14:12 PT + fresh PMUS BBOs): Kalshi Sigma 104.5c vs PMUS Sigma 111.5c (13/13 legs quotable) -> gap +7.0c. PMUS Sigma unchanged intraday; the gap widened because the Kalshi Sigma fell 1c. Separate run-tagged observation; morning panel mean 5.58c unchanged. Row in results/h40_senate_sum_xvenue.jsonl (run=midday-1412).
  2026-10-31 (evening-2012, snapshot 20:12 PT + fresh PMUS BBOs): Kalshi Sigma 102.5c vs PMUS Sigma 112.5c (13/13 legs quotable) -> gap +10.0c. PMUS Sigma +1.0c (lte45 23.5 -> 21.5, 46/47/48 +1.0c each, re-verified on second pull); Kalshi Sigma -2.0c vs midday (B45 -1.0, E56/E57 to zero-path 0.5c). Separate run-tagged observation; morning panel mean 5.58c unchanged. Row in results/h40_senate_sum_xvenue.jsonl (run=evening-2012).
  2026-11-01 (day-7, via snapshot + fresh PMUS BBOs): Kalshi Sigma 103.5c vs PMUS Sigma 111.5c (13/13 legs) -> gap +8.0c. Panel gaps (mornings) 9.0 / 6.0 / 6.0 / 3.0 / 3.5 / 6.0 / 8.0, mean 5.93c, above the >=2c bar. PMUS-side over-round, not directly executable; settlement equivalence UNVERIFIED. NOTE: the first H-040 write this run used 110.5/+7.0 — corrected after a pmus_bbo crash on the null-bestBid Senate 56/gte57 legs (both zero YES bid, ask 1.0, mid 0.5c via the zero-bid path); pmus_bbo needs a null-bestBid guard like the Kalshi zero path (fix task, next run). Window closes Nov 2. NOT graduated as a thesis (cheap control only). Row in results/h40_senate_sum_xvenue.jsonl.
  2026-11-01 (midday-1412, snapshot 14:12 PT + fresh PMUS BBOs): Kalshi Sigma 101.5c vs PMUS Sigma 112.0c (13/13 legs) -> gap +10.5c. PMUS Sigma +0.5c intraday (56/gte57 zero-bid 0.5c via pmus_bbo, no crash this run); Kalshi Sigma -2.0c vs morning. Separate run-tagged observation; morning panel mean 5.93c unchanged. Row in results/h40_senate_sum_xvenue.jsonl (run=midday-1412).
  2026-11-01 (evening-2012, snapshot 20:15 PT + fresh PMUS BBOs): Kalshi Sigma 107.5c vs PMUS Sigma 111.0c (13/13 legs) -> gap -3.5c. SIGN FLIP vs the morning +8.0c: Kalshi Sigma rose 4.0c (E46 +3.0, B45 +2.0) while PMUS Sigma fell 0.5c (lte45 20.0 -> 18.5, gte57 0.5 -> 1.0). Separate run-tagged observation; morning panel mean 5.93c unchanged. Window closes Nov 2. NOT graduated as a thesis (cheap control only). Row in results/h40_senate_sum_xvenue.jsonl (run=evening-2012).
  2026-11-02 (day-8, FINAL, via snapshot + fresh PMUS BBOs): Kalshi Sigma 107.5c vs PMUS Sigma 112.0c (13/13 legs: lte45 20.0, 46 20.5, 47 15.5, 48 15.5, 49 10.5, 50 8.5, 51 6.5, 52 6.5, 53 5.5, 54 1.5, 55 0.5, 56 0.5, gte57 0.5) -> gap -4.5c (sign flip vs the Nov 1 morning +8.0c; PMUS Sigma rose, Kalshi Sigma rose on E46 +4.0c). Morning panel gaps 9.0 / 6.0 / 6.0 / 3.0 / 3.5 / 6.0 / 8.0 / -4.5, mean |gap| 5.75c — above the >=2c bar. Row in results/h40_senate_sum_xvenue.jsonl.
- **Verdict:** CONFIRMED (2026-11-02) — the cross-venue Σ gap persists at mean |gap| 5.75c (n=8 mornings) against a ≥2c bar. CHEAP CONTROL ONLY, not a trade: the gap SIGN-FLIPS (Nov 1 evening −3.5c, Nov 2 morning −4.5c after a week of +3 to +9c) — the PMUS-side over-round is volatile and the gap is a property of two independently over-rounding ladders, not a tradeable spread. Settlement equivalence still UNVERIFIED.

---

### H-041 — FOMC minutes repricing lag, revival with a named read owner
- **Proposed:** 2026-10-25
- **Status:** STALE (2026-11-17 — confirmation gate failed: the 2h watch owner never confirmed the Nov 18 reads by the Nov 17 deadline; see Result)
- **Market(s):** KXFEDDECISION-26DEC (December meeting legs) vs CME FedWatch December probabilities (S-003)
- **Hypothesis:** Kalshi's December decision legs take hours to fully reprice the Oct 27–28 meeting's minutes (released Nov 18 2pm ET), while CME FedWatch moves within the day — leaving a measurable Kalshi-vs-FedWatch gap in the first hours after release.
- **Mechanism:** Kalshi's retail-heavy book digests minutes text slowly and overweights hawkish/dovish soundbites; the professional rates market reprices on the full text immediately. (H-009 went STALE on exactly this design for the October minutes because no intraday read owner materialized; this revival names the owner upfront: the 2h thesis-watch cron's Nov 18 cycles — NOT this daily cron.)
- **Test:** anchor Nov 18 2pm ET minutes release (11am PT). Reads owned by the 2h thesis watch: Nov 18 1:12pm PT (+2h), 3:12pm PT (+4h), Nov 19 9am PT (next morning) — Kalshi Dec-hike YES mid vs FedWatch December hike probability (S-003 fedwatch_pull.py). Metric: dev = Kalshi − FedWatch. Predicts |dev| ≥ 3c at +2h with sign matching the minutes tone, converging to |dev| < 1.5c by next morning. REJECT if |dev| < 1.5c at every timestamp. Free (Kalshi + S-003). Falsifiability caveat stated upfront: the +15min read is unownable (release 11am PT, watch cycles at :12) — the design tests +2h/+4h, a weaker lag claim than H-009's. If the watch owner does not confirm the Nov 18 reads by Nov 17, this proposal does not advance to TESTING (the H-009 failure mode, enforced as a gate).
- **Counterparty:** Kalshi retail minutes-readers. **Why-it-survives:** minutes text is long and ambiguous; retail digests headlines, professionals digest the full text; the lag window is hours, not days. **Economics:** December hike legs are cheap (~20–25c), so the $13.29 cap buys ~55–65 contracts; a 3c lag edge ≈ $1.65–1.95 per event, and the design repeats for every minutes release (Nov 18, then Jan).
- **Result:** 2026-11-17 (CONFIRMATION GATE, FAILED): no confirmation exists anywhere — checked the lab repo (no H-041 note in results/ or hypotheses.md since Oct 29) AND the GCP thesis-watch VM over SSH (~/kalshi/scanner/price_watch.py has no H-041/minutes read wiring; its results/ hold only h69/h70/h71 + heartbeat rows; no minutes read was ever scheduled). The 2h watch owner never confirmed the Nov 18 reads, so per the entry's own gate H-041 does not advance to TESTING. The H-009 failure mode repeated exactly: a minutes test with a named owner that never materialized. The Nov 18 minutes window is NOT lost to the lab: H-070/H-082's second vol window is the same release, same design (minutes tone → Dec/Jan legs vs futures), owned by this job — the H-070/H-082 reads tomorrow are the minutes test. S-044 (minutes tone) stays PROPOSED to Nov 19 with its consumer shifted to H-070/H-082.
- **Verdict:** STALE (2026-11-17) — the confirmation gate is the test: a QUEUED entry whose owner never confirms by the deadline is dead, not delayed. No reads were ever collected, so there is no panel to score. Lesson in learnings.md.

---

## H-042 — House control vs House seats implied majority (Kalshi-internal)
- **Proposed:** 2026-10-26
- **Status:** CONFIRMED (2026-11-02 — panel above the ≥2c bar; NO arming, T-014 Argon EXIT stands; see Verdict)
- **Market(s):** Kalshi CONTROLH-2026-D vs KXRHOUSESEATS-27 buckets
- **Hypothesis:** |P_D(control) − P(R seats ≤217 from buckets)| ≥ 2c persistently, daily Oct 27–Nov 2.
- **Mechanism:** the control market and the seats buckets are quoted by different maker sets on the same venue; nobody enforces the distribution→binary consistency (P(D majority) is exactly P(R≤217)); retail control flow moves the binary while bucket makers quote the distribution.
- **Test:** anchor Nov 3 midterms. Daily ~9am PT Oct 27–Nov 2: implied = sum of bucket mids entirely ≤217 (Below 193 through 213-217); dev = CONTROLH-2026-D mid − implied. Metric: mean |dev|. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only). DAY-1 GATES (before the first read counts): (1) reconcile the control-mid convention (the s17 row's 90.35 vs the order-book bid/ask convention) and (2) read both contracts' settlement rules for definition divergence (vacancies, independents caucusing, speaker-vote rules) — if the rules differ materially, the test is INCONCLUSIVE, not confirmed. Day-0 spot check Oct 26 (unreconciled): control D ~90.0–90.35 vs implied 84.0 → gap ~6.0–6.35c.
- **Counterparty:** the control book's retail flow / bucket makers. **Why-it-survives:** same-venue cross-book consistency is unmeasured; the two books have different maker sets and no arbitrage link forces convergence except by trading both sides. **Economics:** control legs liquid (1c spreads); at the $13.29 cap on a ~90c leg (~14 contracts), a 2c gap ≈ $0.28/trade, a 6c gap ≈ $0.89/trade; rapid resolution Nov 3. (Different cut from H-027's Senate control-vs-ladder interval, H-028's House control vs PMUS, and H-039's Kalshi buckets vs PMUS thresholds: this is Kalshi-INTERNAL House control vs House seats distribution.)
- **Result:** 2026-10-31 (day-5, from snapshot): buckets Sigma <=217 = 89.9c, CONTROLH-2026-D 93.85c -> dev +3.95c. Panel +4.15 / +3.70 / +2.15 / +1.55 / +3.95, mean 3.10c — above the >=2c bar; invalidation line (two consecutive reads <=1c) not fired. T-014 thesis draft exists (DRAFT, NOT live-armed, Argon EXIT 2026-10-29); red-team flags hold until resolved in writing. Window closes Nov 2.
  2026-10-31 (midday-1412, snapshot 14:12 PT): buckets Sigma <=217 = 88.0c (Below-193 45.5 -> 44.5, 193-197 14.5 -> 13.5, 198-202 14.5 -> 13.5), CONTROLH-2026-D flat at 93.85c -> dev +5.85c — widened intraday as the buckets fell and control held. No new graduation: T-014's draft already exists and stays blocked on its Argon EXIT (red-team flags hold until resolved in writing); bias for action does not override a red-team EXIT. Ledger-only read (no h42 results file exists).
  2026-10-31 (evening-2012, snapshot 20:12 PT): buckets Sigma <=217 = 86.4c (Below-193 44.5, 193-197 13.5, 198-202 12.5, 203-207 7.05, 208-212 4.6, 213-217 4.25), CONTROLH-2026-D 93.15c -> dev +6.75c — widened again as the buckets fell 1.6c and control fell 0.7c. Panel (mornings + midday + evening): +4.15 / +3.70 / +2.15 / +1.55 / +3.95 / +5.85 (midday) / +6.75 (evening), mean 4.01c — above the >=2c bar; the invalidation line (two consecutive reads <=1c) has not fired. No new graduation; T-014's red-team flags hold until resolved in writing. Window closes Nov 2.
  2026-11-01 (day-6, from snapshot 08:02 PT): buckets Sigma <=217 = 86.65c (Below-193 44.5 + 193-197 13.5 + 198-202 12.5 + 203-207 6.7 + 208-212 4.85 + 213-217 4.6), CONTROLH-2026-D 93.45c -> dev +6.80c — widened again; buckets flat, control held. Morning panel n=6, mean 3.72c — above the >=2c bar; invalidation line not fired. GRADUATION CHECK: panel above its bar with catalyst Nov 3 inside 14 days, but T-014's draft already exists and its Argon red-team is EXIT — bias for action does NOT override a red-team EXIT, so NO arming; reported here, not actioned. Window closes Nov 2. Row in results/h42_house_control.jsonl (new file — no h42 results file existed before today).
  2026-11-01 (midday-1412, snapshot 14:12 PT): buckets Sigma <=217 = 86.75c (Below-193 44.5 + 193-197 13.5 + 198-202 12.5 + 203-207 6.45 + 208-212 5.05 + 213-217 4.75), CONTROLH-2026-D 93.05c -> dev +6.30c — narrowed 0.5c as control eased 93.45 -> 93.05. Panel (mornings + midday + evening): +4.15 / +3.70 / +2.15 / +1.55 / +3.95 / +5.85 (midday Oct 31) / +6.75 (evening Oct 31) / +6.80 (morning) / +6.30 (midday) — above the >=2c bar; the invalidation line (two consecutive reads <=1c) has not fired. No new graduation; T-014's red-team flags hold until resolved in writing. Window closes Nov 2. Row in results/h42_house_control.jsonl (run=midday-1412).
  2026-11-01 (evening-2012, snapshot 20:15 PT): buckets Sigma <=217 = 87.95c (Below-193 44.5 + 193-197 13.5 + 198-202 12.5 + 203-207 7.2 + 208-212 5.35 + 213-217 4.9), CONTROLH-2026-D 93.55c -> dev +5.60c — narrowed 0.7c as the buckets rose 1.2c and control rose 0.5c. Panel (mornings + midday + evening): +4.15 / +3.70 / +2.15 / +1.55 / +3.95 / +5.85 (midday Oct 31) / +6.75 (evening Oct 31) / +6.80 (morning) / +6.30 (midday) / +5.60 (evening), mean 4.68c — above the >=2c bar; the invalidation line (two consecutive reads <=1c) has not fired. No new graduation; T-014's red-team flags hold until resolved in writing. Window closes Nov 2. Row in results/h42_house_control.jsonl (run=evening-2012).
  2026-11-02 (day-7, FINAL, from snapshot 08:02 PT): buckets Sigma <=217 = 88.0c (Below-193 44.5, 193-197 13.5, 198-202 12.5, 203-207 7.35, 208-212 5.4, 213-217 4.75), CONTROLH-2026-D 94.25c -> dev +6.25c. Morning panel n=7, mean 4.08c (4.15 / 3.70 / 2.15 / 1.55 / 3.95 / 6.80 / 6.25); invalidation line never fired. DAY-1 GATE (2) RESOLVED this run via client().get_market: CONTROLH-2026-D rules — "If the Democratic Party has won control of the House in 2026"; may close early on media-call consensus, otherwise Speaker's party Feb 1, 2027; can_close_early True; expiration 2027-02-01T15:00Z. KXRHOUSESEATS-27-215 rules — seats held Feb 1, 2027; caucusing individuals included. Judgment: the rules differ in timing but the divergence is immaterial to a 4.08c gap (a post-election seat change moves P(R≤217) by ~1c at ~1–2% probability, i.e. ~0.1c expected), so CONFIRM with the gate documented. H-057 corroborates Kalshi-localized: PMUS's own dev is +0.1c while Kalshi sits +6.25c. T-014's draft already exists and its Argon red-team is EXIT — NO arming. Row in results/h42_house_control.jsonl.
- **Verdict:** CONFIRMED (2026-11-02) — Kalshi's House control price sits persistently above its own seats buckets' implied majority probability (morning panel mean dev +4.08c, n=7, ≥2c bar; invalidation line never fired). NO ARMING: T-014's Argon red-team is EXIT. The day-1 rules gate is resolved in writing (timing divergence quantified as ~0.1c expected, immaterial), and H-057 shows PMUS's own books are consistent (+0.1c) — the inconsistency is Kalshi-localized.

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
- **Status:** REJECTED (2026-11-03 — panel mean +0.22°F, inside the ≤0.3°F reject bar; see Verdict)
- **Market(s):** KXHIGHNY / KXHIGHCHI / KXHIGHLAX (daily high-temperature ladders); Open-Meteo ensemble API (icon_seamless, S-028 TRIAL)
- **Hypothesis:** the Kalshi ladder's implied distribution width systematically differs from the Open-Meteo ensemble forecast width by ≥1.0°F (mean, consistent sign).
- **Mechanism:** retail weather money bets on point outcomes ("will it hit 70?"), not on distribution width — the same vol logic as H-011's BTC ATM-vol test, on a market whose settlement is a verifiable NWS station reading. Ladder makers quote leg-by-leg for point flow and never price the width; the ensemble (39 members) gives an independent width the lab can measure daily.
- **Test:** daily ~9am PT Oct 28–Nov 3: ladder-implied sigma (normal-CDF fit to the two-sided legs of that morning's KXHIGHNY/CHI/LAX ladders; same completeness gate as the H-004 warmth-bias read: ≥4 two-sided legs) vs ensemble sigma (std across the 39 icon_seamless members' daily max for the settlement stations: Central Park 40.78,-73.97 / Midway 41.79,-87.75 / LAX 33.94,-118.41). Metric: mean(ladder sigma − ensemble sigma) in °F over city-days. Predicts |mean| ≥ 1.0°F. REJECT if |mean| ≤ 0.3°F. Sample: up to 18 city-days (3 cities × 6 days).
- **Counterparty:** weather-ladder makers and retail point-bettors.
- **Why-it-survives:** nobody prices distribution width on weather ladders; the width is invisible to point bettors, and weather is deeply neglected by institutional quants relative to macro/politics.
- **Economics:** ladder legs trade at 1c spreads; a systematic 1°F+ width gap misprices ATM-adjacent legs by 1–3c; at the $13.29 cap that is ~$0.20–0.40/trade per city-day, daily, with next-day settlement (no lockup).
- **Result:** 2026-10-31 (day-4): CHI ladder sigma 0.55F (mu 60.90, sse 0.0050) vs ensemble 1.37F -> diff -0.82F. Panel n=4, mean -0.18F — far below the >=1.0F bar. Ensemble fix: api.open-meteo.com/v1/ensemble 404s; correct host is ensemble-api.open-meteo.com/v1/ensemble (39 members, temperature_2m_max_memberNN keys, degC x1.8). Oct 31 ensemble: NYC mean 58.63/sigma 0.89; CHI 58.52/1.37; LAX 69.85/1.16, saved to results/s28_ensemble_oct31.json. Row in results/h44_weather_width.jsonl. Window to Nov 3.
  2026-11-01 (day-5, fits to 3 two-sided legs + tail points per city, all flagged THIN — H-004's gate failed; indicative only): NYC ladder sigma 0.90, mu 58.85, SSE 0.0013 vs ensemble sigma 0.60 -> diff +0.30; CHI ladder sigma 2.30, mu 61.35, SSE 0.0001 vs ensemble sigma 1.41 -> diff +0.89 (leg-by-leg: lower tail "<64" priced 76c, mu matches the ensemble mean 61.33 almost exactly — same center, fatter ladder tails); LAX ladder sigma 2.05, mu 70.30, SSE 0.0309 vs ensemble sigma 0.81 -> diff +1.24, weakest fit (tail ">70" at 45.5c vs bucket-implied CDF(70)=0.57). Panel n=7, mean diff +0.24F — far below the >=1.0F bar. Ensemble = same-day Open-Meteo pull, saved to results/s28_ensemble_nov01.json. Window to Nov 3.
  2026-11-02 (day-6, corrected construction — see note below): NYC ladder sigma 0.80, mu 65.50 vs ensemble sigma 1.18 -> diff -0.38; CHI ladder sigma 1.05, mu 63.10 vs ensemble sigma 0.67 -> diff +0.38; LAX ladder sigma 1.00, mu 74.30 vs ensemble sigma 0.82 -> diff +0.18. File panel n=9, mean diff +0.22F — far below the >=1.0F bar. (Ledger's prior n=7 baseline was +0.24F; one early row ~-0.12 to -0.15 never landed in the untracked results/h44_weather_width.jsonl — file holds 6 rows summing +1.83, mean +0.305. Reconciliation gap flagged.) Ensemble saved to results/s28_ensemble_nov02.json (NYC mean 65.31/sigma 1.18; CHI 61.36/0.67; LAX 72.55/0.82; 39 members each). Window to Nov 3, verdict Nov 3.
  CONSTRUCTION CORRECTION (2026-11-02): the first H-044 construction dropped a straddling bucket's whole mass when its lower edge sat below T, pegging CHI at sigma 5.0 / mu 53.5. Those 3 rows were deleted from results/h44_weather_width.jsonl (file 9 -> 6 rows) and recomputed with the straddle-fraction construction (buckets contribute (hi−T)/2 of mass above T; tails are point masses at centers). Recomputed values are sane (CHI mu 63.1 vs NWS 63; LAX mu 74.30 matches the h4 mean 74.29). See learnings.md.
- **Verdict:** REJECTED (2026-11-03) — final panel n=9 city-days (file-verified), mean ladder-minus-ensemble diff +0.22°F, inside the ≤0.3°F reject bar and far below the ≥1.0°F predict bar (mean |diff| 0.49°F). The ladder's implied width tracks the Open-Meteo ensemble width to within a fraction of a degree; no systematic width mispricing. SENSITIVITY: the Nov 3 read was not taken (window closes today; the H-044 construction needs a dedicated leg-level fit the morning run did not save) — but even the largest observed single day (+1.24°F × 3 city-days) would move the 12-city-day mean only to ~0.48°F, still far below the ≥1.0°F bar, so the verdict is robust to the missing day. OPEN FLAG (carried to H-060, Flash winner #1 today): the verdict rests on ONE ensemble model (DWD ICON) — the Nov 4 ICON-vs-GFS sigma comparison already shows the models disagree by up to 0.98°F (NYC: ICON 1.47 vs GFS 0.49), so the width question is model-sensitive and H-060 adjudicates whether this reject is model-robust. Lesson in learnings.md.
- **Note:** Flash red-team flag carried forward: makers may price off HRRR/ECMWF regional models rather than DWD ICON — a systematic gap could be a model difference (ICON physics vs HRRR urban heat-island adjustment at Central Park/Midway), not a market mispricing. If the gap is large and persistent, the verdict must check it against a second ensemble model (e.g. GFS ensemble) before claiming an edge. Cost: free (Kalshi + NWS + Open-Meteo keyless). Depends on S-028 (TRIAL, endpoint validated 2026-10-27).

---

### H-045 — October CPI ladder implied mu vs Cleveland Fed nowcast (relational model)
- **Proposed:** 2026-10-27
- **Status:** INCONCLUSIVE (2026-11-10 — panel between bars; the print adjudicates the nowcast closer; see Verdict)
- **Market(s):** KXCPI-26OCT (October CPI monthly ladder); Cleveland Fed nowcast (keyless nowcast_month.json, S-015 ACTIVE)
- **Hypothesis:** the October ladder's fitted implied mu persistently deviates from the Cleveland Fed October nowcast m/m into the Nov 10 print.
- **Mechanism:** the monthly ladder is a thin book (4–6 of 14 legs two-sided on past reads) priced off retail flow, while the nowcast is a mechanical model (core = trailing average, headline driven by gasoline). Nobody wires the nowcast into a daily ladder fair value, so a stale ladder can sit away from the nowcast for days.
- **Test:** daily ~9am PT Oct 28–Nov 9: fit a normal CDF to the October ladder's two-sided interior legs → implied mu (in % points); compare to the Cleveland Fed October nowcast m/m. Metric: mean(mu_ladder − nowcast) over ~10 days. Predicts |mean| ≥ 0.05pp with consistent sign. REJECT if |mean| ≤ 0.02pp. Fit noise from the thin book is the known confound — the bar (0.05pp) sits above the observed fit-noise band (~±0.03pp from the September ladder's fits).
- **Counterparty:** October ladder makers and retail flow.
- **Why-it-survives:** thin book, no daily nowcast→ladder screen exists in the lab or (to our knowledge) in retail tooling; the nowcast is public but unmonitored as a ladder fair.
- **Economics:** October ladder legs trade at 1c spreads; a 0.05pp mu gap moves at-the-money legs by several cents; at the $13.29 cap on an ATM leg that is roughly $0.50–1.00 per trade, with a Nov 10 print resolving in 14 days (no lockup).
- **Result:** 2026-11-09 (day-13, FINAL collection day): 4/12 legs two-sided, mu 0.21%, sigma 0.07, SSE 0.0002 vs October nowcast 0.2421% -> dev -0.0321pp — the second -0.0321 print (Nov 5 was the other); the mu has sat at 0.21-0.22% all 13 days. Panel FINAL n=13, mean -0.0233pp — between the <=0.02pp reject and >=0.05pp confirm bars. Row in results/h45_cpi_mu.jsonl. Verdict Nov 10 with the print (the print adjudicates whether the frozen 0.21% mu or the 0.2421% nowcast was right; the panel mean alone is between bars).
  2026-11-08 (day-12): 4/12 legs two-sided, mu 0.22%, sigma 0.08, sse 0.0005, frozen Oct nowcast 0.2421% -> dev -0.0221pp. Panel n=12 mean -0.0225pp — just outside the <=0.02pp reject band. Row in results/h45_cpi_mu.jsonl. Window to Nov 9, verdict Nov 10.
  2026-11-01 (day-5, 7 two-sided legs — down from 9 on Oct 31): implied mu 0.22%, sigma 0.10, SSE 0.0038 vs Cleveland Fed nowcast 0.2421% (unchanged in nowcast_state.json) -> dev -0.0221pp, same as the last three days. Panel n=5, mean -0.0211pp — just outside the <=0.02pp reject band. Row in results/h45_cpi_mu.jsonl. Window to Nov 9.
  2026-11-02 (day-6, 7/12 legs two-sided): implied mu 0.2200%, sigma 0.09, SSE 0.0024 vs October nowcast 0.2421% -> dev -0.0221pp, same as the last three days. Panel n=6, mean -0.0213pp — just outside the ≤0.02pp reject band. NOWCAST ROLL NOTE: the Cleveland Fed nowcast has rolled to November (results/nowcast_state.json: month 2026-11, cpi_mom 0.5415, core_mom 0.2041, checked 2026-11-02T15:12Z). The OCTOBER nowcast is unchanged and was verified live via nowcast_watch.py check --month 2026-10 (2026-11-02T16:55:48Z): headline 0.2421%, core 0.2114%. H-045 uses these FROZEN October values. Row in results/h45_cpi_mu.jsonl. Window to Nov 9.
  2026-11-03 (day-7, 5/12 legs two-sided — down from 7; T-0.1 one-sided, T0.5+ zero-bid): implied mu 0.2200%, sigma 0.08, SSE 0.0039 vs October nowcast 0.2421% -> dev -0.0221pp, same as the last four days. Panel n=7, mean -0.0214pp — just outside the ≤0.02pp reject band. The ladder's mu has not moved in a week (0.22% on every read Oct 31–Nov 3) while the book thins — the print (Nov 10) adjudicates whether the frozen mu or the frozen nowcast is right. Row in results/h45_cpi_mu.jsonl. Window to Nov 9.
  2026-11-04 (day-8, 6/12 legs two-sided): implied mu 0.2200%, sigma 0.09, SSE 0.0033 vs October nowcast 0.2421% -> dev -0.0221pp, same as the last five days. Panel n=8, mean -0.0215pp — just outside the ≤0.02pp reject band. The ladder's mu has now been frozen at 0.22% for 8 straight days. Row in results/h45_cpi_mu.jsonl. Window to Nov 9.
  2026-11-05 (day-9, 4/12 legs two-sided — thinnest fit yet): implied mu 0.2100%, sigma 0.08, SSE 0.0016 vs October nowcast 0.2421% (verified live via nowcast_watch.py check --month 2026-10) -> dev -0.0321pp — the FIRST move in 9 days (mu frozen at 0.22% Oct 31–Nov 4). Panel n=9, mean -0.0227pp — still just outside the ≤0.02pp reject band, now slightly further out. S-038 note: the dev is not revision noise (0.0000pp) but is smaller than the 0.063pp FRED-vs-BLS SA gap — the verdict must cite the print, not the dev alone. Row in results/h45_cpi_mu.jsonl. Window to Nov 9.
  2026-11-06 (day-10, 4/12 legs two-sided): implied mu 0.2200%, sigma 0.08, SSE 0.0014 vs October nowcast 0.2421% -> dev -0.0221pp — mu back up one grid step from 0.21% on Nov 5, dev back to the frozen -0.0221pp level of Oct 31–Nov 4. Panel n=10, mean -0.0226pp — still just outside the ≤0.02pp reject band. The Nov 5 move looks like fit noise on a 4-leg fit, not a level shift. Row in results/h45_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-07 (day-11, 4/12 legs two-sided): implied mu 0.2200%, sigma 0.08, SSE 0.0010 vs October nowcast 0.2421% -> dev -0.0221pp — mu frozen at 0.22% on 10 of 11 days (Nov 5's 0.21% remains the only move). Panel n=11, mean -0.0226pp — still just outside the ≤0.02pp reject band. Row in results/h45_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
- **Verdict:** INCONCLUSIVE (2026-11-10) — the panel mean is −0.0233pp (n=13), between the ≤0.02pp reject bar and the ≥0.05pp confirm bar, so the test cannot confirm a persistent ladder-vs-nowcast dev. The print adjudicates the direction: Oct CPI printed +0.4% m/m vs the ladder's frozen mu 0.21% and the nowcast 0.2421% — the nowcast was closer (error 0.158pp vs 0.19pp), so the ladder's persistent −0.023pp dev was in the wrong direction (the market sat BELOW the nowcast while the print came in ABOVE both). The frozen-mu staleness is real as a level (the mu did not move for 9 days) but it was not a mispricing against the nowcast — both were far below the print, and the nowcast was the better anchor. The survey consensus (S-049) was 0.3% headline — the print beat it by 0.1pp too, so the miss was shared, not ladder-specific. Lesson in learnings.md.
- **Note:** Flash red-team flag carried forward: the Cleveland Fed nowcast is itself biased vs private consensus (post-pandemic residual seasonality, energy passthrough lags) — a persistent gap could be nowcast error, not market error. The verdict must note this confound; a ladder-vs-survey-consensus check would separate the two if a consensus input is available. Cost: free (Kalshi + Cleveland Fed keyless feed). Catalyst: October CPI print, Nov 10, 8:30am ET.

---

### H-046 — Weather ladder as forecaster: ladder mean vs NWS point forecast, scored against ASOS actuals
- **Proposed:** 2026-10-28
- **Status:** REJECTED (2026-11-11 — inverts; ladder beats NWS by 1.05°F; see Verdict)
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
- **Result:** 2026-11-11 (day-13, FINAL): Nov 10 skill points LAND (CHI + LAX — NYC gate-failed Nov 10, no ladder mean): CHI NWS 64, ladder mean 64.75, ASOS final 66.0 -> ladder err 1.25F vs NWS err 2.0F; LAX NWS 87, ladder mean 85.14, ASOS final 83.0 -> ladder err 2.14F vs NWS err 4.0F — the ladder wins both points. FINAL panel n=16: MAE ladder 0.89F vs NWS 1.94F, diff -1.05F; ladder wins 13 of 16 points. VERDICT below. Rows in results/h46_weather_skill.jsonl.
  2026-11-09 (day-11): Nov 8 skill points LAND (CHI + LAX — NYC gate-failed Nov 8, no ladder mean): CHI NWS 59, ladder mean 60.36, ASOS final 60.0 -> ladder err 0.36F vs NWS err 1.0F; LAX NWS 86, ladder mean 87.17, ASOS final 88.0 -> ladder err 0.83F vs NWS err 2.0F — the ladder wins both points. Panel n=13: MAE ladder 0.74F vs NWS 1.85F, ladder-minus-NWS -1.11F — still strongly AGAINST the prediction (ladder beats NWS by >0.5F). Today's Nov 9 h4 read: LAX only computable (NWS 84, Kalshi mean 86.25, bias +2.25F); NYC/CHI gate-failed (3 two-sided each) — that LAX mean is for tomorrow's skill point. Collection to Nov 10, verdict by Nov 11. Rows in results/h46_weather_skill.jsonl.
  2026-11-10 (day-12, FINAL collection day): Nov 9 skill point LANDS (LAX only — NYC/CHI gate-failed Nov 9, no ladder means): NWS 84, ladder mean 86.25, ASOS final 85.0 -> ladder err 1.25F vs NWS err 1.0F — the ladder LOSES the point. Panel n=14: MAE ladder 0.78F vs NWS 1.79F, diff -1.01F — still strongly AGAINST the prediction (ladder beats NWS by >0.5F). Today's Nov 10 h4 read (CHI mean 64.75, LAX 85.14; NYC gate-failed) is for tomorrow's skill points. Verdict by Nov 11. Row in results/h46_weather_skill.jsonl.
  2026-11-07 (skill point, LAX only): NWS 83, ladder mean 84.68, ASOS actual 84.0 -> ladder err 0.68F vs NWS err 1.0F — the ladder wins the point again. Panel n=11: MAE ladder 0.77F vs NWS 1.91F, diff -1.14F — still strongly against the prediction (ladder beats NWS by >0.5F). Nov 8 h4 read: NYC gate-failed (3 two-sided); CHI NWS 59, mean 60.36, bias +1.36F; LAX NWS 86, mean 87.17, bias +1.17F. Row in results/h46_weather_skill.jsonl. Verdict by Nov 11.
  2026-11-01 (day-4): only CHI computable for Oct 31 — NYC/LAX had no Oct 31 morning ladder mean (H-004 gate failed both). CHI: NWS 63, ladder mean 61.4, ASOS final 63.0 -> ladder err 1.6F, NWS err 0.0F — the FIRST forward skill point AGAINST the ladder. CORRECTION: the Oct 30 LAX ASOS final is 71.0, not the 72.0 evening-tail max-so-far used Oct 31 — so the Oct 30 LAX point revises to ladder err 1.02 (was 0.02), NWS err 4.0 (was 5.0). Corrected panel n=5: MAE ladder 0.72F vs NWS 2.20F, ladder-minus-NWS -1.48F — still strongly AGAINST the prediction, but the margin narrowed from -2.75 to -1.48. Collection to Nov 10, verdict by Nov 11. Row in results/h46_weather_skill.jsonl.
  2026-11-02 (day-5): NO new skill point (NULL, gate failed) — Nov 1 h4 rows: all three cities gate-failed (3 two-sided each), so no Nov 1 ladder means exist and no Nov 1 skill point can be computed. Panel unchanged (n=5, MAE ladder 0.72F vs NWS 2.20F, ladder-minus-NWS -1.48F). Collection to Nov 10, verdict by Nov 11.
  2026-11-03 (day-6): Nov 2 skill point LANDS (LAX only — NYC/CHI gate-failed Nov 2, no ladder means): NWS 71, ladder mean 74.29, ASOS final 73.0 -> ladder err 1.29F, NWS err 2.0F — the ladder still wins the point. CORRECTION: the Oct 30 LAX row in results/h46_weather_skill.jsonl still carried the uncorrected evening max-so-far (ladder err 0.02, NWS err 5.0); fixed this run per the Nov 1 ledger note (ASOS final 71.0 -> ladder err 1.02, NWS err 4.0). CORRECTED panel n=6: MAE ladder 0.81F vs NWS 2.17F, ladder-minus-NWS -1.35F — still strongly AGAINST the prediction (ladder worse by >=0.5F), but the margin narrowed from the file's uncorrected -1.68F. Collection to Nov 10, verdict by Nov 11. Row in results/h46_weather_skill.jsonl.
  2026-11-04 (day-7): Nov 3 skill points LAND (CHI + LAX — NYC gate-failed Nov 3, no ladder mean): CHI NWS 73, ladder mean 74.02, ASOS final 73.0 -> ladder err 1.02F, NWS err 0.0F; LAX NWS 72, ladder mean 73.92, ASOS final 73.0 -> ladder err 0.92F, NWS err 1.0F. Panel n=8: MAE ladder 0.85F vs NWS 1.75F, ladder-minus-NWS -0.90F — still strongly AGAINST the prediction (ladder worse by >=0.5F). ASOS finals via IEM range form (NYC 67.0 — the Nov 3 evening-tail max-so-far 68.0 was 1F high; no NYC skill point, no panel impact). Nov 4 ladders all gate-failed/aborted in the h4 read (3 two-sided each; CHI aborted on a one-sided-live leg) — no Nov 4 ladder means, so no Nov 4 skill point can land tomorrow. Collection to Nov 10, verdict by Nov 11. Rows in results/h46_weather_skill.jsonl.
  2026-11-05 (day-8): NO new skill point (NULL) — the Nov 4 h4 read gate-failed in all three cities, so no Nov 4 ladder means exist (verified from results/h4_weather_bias.jsonl: 0 rows with a Nov 4 kalshi_mean_f). Panel unchanged (n=8, MAE ladder 0.85F vs NWS 1.75F, ladder-minus-NWS -0.90F). Today's Nov 5 h4 read: NYC/CHI gate-failed again (3 and 2 two-sided legs); LAX computable (NWS 76, Kalshi mean 78.04, bias +2.04F) — that LAX mean is for tomorrow's skill point. Collection to Nov 10, verdict by Nov 11.
  2026-11-06 (day-9): Nov 5 skill point LANDS (LAX only — NYC/CHI gate-failed Nov 5, no ladder means): NWS 76, ladder mean 78.04, ASOS final 78.0 -> ladder err 0.04F, NWS err 2.0F — the ladder was essentially exact; NWS was 2°F low. Panel n=9: MAE ladder 0.76F vs NWS 1.78F, ladder-minus-NWS -1.02F — still strongly AGAINST the prediction (ladder worse by >=0.5F). Today's Nov 6 h4 read: LAX only computable again (NWS 79, Kalshi mean 82.12, bias +3.12F); NYC/CHI gate-failed (2 and 3 two-sided legs) — that LAX mean is for tomorrow's skill point. Collection to Nov 10, verdict by Nov 11. Row in results/h46_weather_skill.jsonl.
  2026-11-07 (day-10): Nov 6 skill point LANDS (LAX only — NYC/CHI gate-failed Nov 6, no ladder means): NWS 79, ladder mean 82.12, ASOS final 83.0 -> ladder err 0.88F, NWS err 4.0F — the ladder wins the point again. Panel n=10: MAE ladder 0.77F vs NWS 2.00F, ladder-minus-NWS -1.23F — still strongly AGAINST the prediction (ladder worse by >=0.5F). Today's Nov 7 h4 read: LAX only computable again (NWS 83, Kalshi mean 84.68, bias +1.68F); NYC/CHI gate-failed (2 and 3 two-sided legs) — that LAX mean is for tomorrow's skill point. Collection to Nov 10, verdict by Nov 11. Row in results/h46_weather_skill.jsonl.
- **Verdict:** REJECTED (2026-11-11 — inverts) — the prediction was that the ladder's mean would be a WORSE predictor than the NWS point forecast by ≥0.5°F; the opposite held on the full forward panel (n=16 city-days): ladder MAE 0.89°F vs NWS 1.94°F, diff −1.05°F, ladder wins 13 of 16 points. The ladder beats the forecast because the NWS point forecast underforecasts — worst on LAX (missed by 4–6°F on multiple days while the ladder tracked actuals) — not because the ladder is a good forecaster in absolute terms. The H-004 warmth bias (+1.66°F vs forecast) is therefore largely forecast error, not market error: the ladder is warm vs the forecast AND closer to the actuals. Do not trade the warmth bias as an edge without a skill read. Lesson in learnings.md.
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
- **Status:** INCONCLUSIVE (2026-11-02 — panel between bars and the final fit's interior is broken; see Verdict)
- **Market(s):** Kalshi RSENATESEATS-27 (15 legs)
- **Hypothesis:** the tail legs (B45 = R≤44, A57 = R≥58) are mispriced relative to the correlation the ladder's own interior legs imply — i.e., fitting rho to the interior legs (E46–E54) predicts tail masses that differ from the traded tail mids by ≥2c.
- **Mechanism:** interior legs are quoted by ladder makers tracking the ladder's own shape; tail legs are thin and retail-driven, priced off stale polling-error correlation (the lab's imported rho=0.65 vs the market-implied ~0.15–0.25 from the T-002 recalibration lesson). If the tails are priced off a different (fatter) rho than the interior, the ladder is internally inconsistent — a within-venue consistency gap, not a model-vs-market gap. If the interior-fitted rho predicts the tails within 1c, the ladder is consistent and the story dies.
- **Test:** anchor Nov 3 midterms. Daily Oct 29–Nov 2: fit rho via senate_model.simulate() with live race probs (Kalshi race quotes), choosing the rho whose simulated interior-leg distribution best matches the traded interior mids; predict B45/A57 from the fitted rho; compare to traded tail mids. Metric: mean |fitted tail − traded tail| over days. Predicts ≥2c. REJECT if ≤1c. Free (Kalshi only).
- **Counterparty:** tail-leg makers pricing off stale correlation. **Why-it-survives:** fitting rho to 15 interior legs and checking tails is work nobody does on a 5-day fuse; the tails are thin and retail-driven. **Economics:** B45 bid 10 / ask 11 (spread 1c, live Oct 29), taker fee at 11c = 1c; if fitted-rho fair is ≥2c above the ask, edge net of fee ~1c+; probationary cap $6.50 max loss (2.5% of ~$260) → ~59 contracts → ~$0.60–1.20/trade; resolves Nov 3. Leg/side: BUY B45 YES at 11c ask, marketable (contingent on the fitted gap clearing 2c).
- **Result:** 2026-10-31 (day-3, 4th rho fit): senate_model.assemble_probs() 35 race probs, missing competitive []. rho_fit = 0.48, interior SSE 6.41. B45 fitted 13.54c vs traded 14.5c -> gap -0.96c; A57 fitted 0.80c vs traded 1.5c -> gap -0.70c. Mean |gap| 0.83c. Rho panel n=4 mean |gap| 1.00c (1.30 / 1.08 / 0.80 / 0.83) — exactly AT the <=1c reject bar; tails trade ABOVE the fitted-rho prediction for the 4th straight read. Row in results/h48_tail_rho.jsonl. Window closes Nov 2. Does NOT clear its >=2c bar — no graduation.
  2026-10-31 (midday-1412, 5th rho fit; live race probs + snapshot 14:12 PT interior): rho_fit = 0.58, interior SSE 12.13 (worst fit yet — E53 jumped 3.5 -> 5.5c and E49 fell 9.5 -> 8.5c intraday). B45 fitted 14.54c vs traded 13.5c -> gap +1.04c (SIGN FLIP — first positive B45 gap; the "tails trade above fitted" streak breaks on B45); A57 fitted 1.21c vs traded 1.5c -> gap -0.29c. Mean |gap| 0.67c. Rho panel n=5 mean |gap| 0.93c (1.30 / 1.08 / 0.80 / 0.83 / 0.67) — still at/below the <=1c reject bar. Does NOT clear its >=2c bar — no graduation. Row in results/h48_tail_rho.jsonl (run=midday-1412).
  2026-10-31 (evening-2012, 6th rho fit; live race probs + snapshot 20:12 PT interior): rho_fit = 0.54, interior SSE 12.46. B45 fitted 14.01c vs traded 12.5c -> gap +1.51c (second straight positive B45 gap — the fitted tail now sits ABOVE the traded tail as the traded B45 fell 13.5 -> 12.5); A57 fitted 1.10c vs traded 1.5c -> gap -0.40c. Mean |gap| 0.96c. Rho panel n=6 mean |gap| 0.94c (1.30 / 1.08 / 0.80 / 0.83 / 0.67 / 0.96) — still at/below the <=1c reject bar. Interior fit still loose (E48 fitted 11.68 vs traded 13.5, E53 3.99 vs 5.5) — the Flash model-risk flag stands (if the interior deviates >1c, the model, not the tails, is wrong). Does NOT clear its >=2c bar — no graduation. Row in results/h48_tail_rho.jsonl (run=evening-2012). Window closes Nov 2.
  2026-11-01 (day-4, 7th rho fit, via h48_tail_rho.py): rho_fit 0.56, interior SSE 13.78 (worst fit yet — E48 fitted ~11.7 vs traded 13.5, E53 fitted ~4 vs traded 5.5). B45 fitted 13.55 vs traded 12.5 -> gap +1.05c; A57 fitted 1.20 vs traded 0.5 -> gap +0.70c; mean |gap| 0.88c. Rho panel n=7 mean |gap| 0.93c (1.30 / 1.08 / 0.80 / 0.83 / 0.67 / 0.96 / 0.88) — at/below the <=1c reject bar; third straight positive B45 gap. The Flash model-risk flag stands. Window closes Nov 2; verdict tomorrow (likely REJECT).
  2026-11-01 (midday-1412, 8th rho fit; live race probs + snapshot 14:12 PT interior): rho_fit = 0.58, interior SSE 17.76 (worst fit yet — E48 fitted 11.17 vs traded 13.5, E53 fitted 4.22 vs traded 5.5). B45 fitted 13.31c vs traded 11.5c -> gap +1.81c (fourth straight positive B45 gap, largest yet — the fitted tail now sits well ABOVE the traded tail as the traded B45 fell 12.5 -> 11.5); A57 fitted 1.12c vs traded 0.5c -> gap +0.62c. Mean |gap| 1.22c. Rho panel n=8 mean |gap| 0.97c (1.30 / 1.08 / 0.80 / 0.83 / 0.67 / 0.96 / 0.88 / 1.22) — still at/below the <=1c reject bar, barely. The Flash model-risk flag stands (interior fit still loose). Does NOT clear its >=2c bar — no graduation. Row in results/h48_tail_rho.jsonl (run=midday-1412). Window closes Nov 2; verdict tomorrow (likely REJECT).
  2026-11-01 (evening-2012, 9th rho fit; live race probs + snapshot 20:15 PT interior): rho_fit = 0.50, interior SSE 33.11 (worst fit yet — E46 fitted ~11 vs traded 16.5 after the evening jump). B45 fitted 15.05c vs traded 13.5c -> gap +1.55c (fifth straight positive B45 gap); A57 fitted 0.72c vs traded 0.5c -> gap +0.22c. Mean |gap| 0.89c. Rho panel n=9 mean |gap| 0.96c (1.30 / 1.08 / 0.80 / 0.83 / 0.67 / 0.96 / 0.88 / 1.22 / 0.89) — still at/below the <=1c reject bar. The Flash model-risk flag stands (interior fit still loose). Does NOT clear its >=2c bar — no graduation. Row in results/h48_tail_rho.jsonl (run=evening-2012). Window closes Nov 2; verdict tomorrow (likely REJECT).
  2026-11-02 (day-5, FINAL, 10th rho fit; live race probs + snapshot 08:02 PT interior): rho_fit = 0.70, interior SSE 69.27 (worst yet — E46 fitted 13.43 vs traded 20.5 after the +4c overnight jump). B45 fitted 17.25c vs traded 14.5c -> gap +2.75c; A57 fitted 1.48c vs traded 0.5c -> gap +0.98c; mean |gap| 1.87c. Final panel n=10, mean |gap| 1.05c — between the ≤1c reject bar and the ≥2c predict bar. Row in results/h48_tail_rho.jsonl.
- **Verdict:** INCONCLUSIVE (2026-11-02) — the panel mean |gap| is 1.05c (n=10), between the bars, and the final fit's interior is broken (SSE 69.27; E46 fitted 13.43 vs traded 20.5) — the Flash model-risk flag fired in full: when a leg jumps 4c overnight, the fitted rho chases it and the tail gaps become model noise, not tail signal. The test cannot separate a tail mispricing from a broken interior fit, so it closes between the bars rather than as a reject.
- **Note:** Flash red-team flag carried forward: tail pricing may be longshot bias / inventory premium for un-hedgeable jump risk, not a correlation misfit — the fitted-rho test separates the two only if the interior fit is tight (if interior legs themselves deviate from the fitted copula by >1c, the model, not the tails, is wrong). Cost: free. Depends on senate_model.py + live race quotes.

### H-049 — H-039 X=215 robustness: non-uniform split sensitivity (validation-track)
- **Proposed:** 2026-10-29
- **Status:** CONFIRMED (2026-10-30 — artifact confirmed, folded into H-039, closed Oct 30 per the adopted Argon reconciliation item; no Nov 2 slot held)
- **Market(s):** Kalshi KXRHOUSESEATS-27 buckets vs PMUS scc-hrep-rep-2026-11-03-gte215 (feeds off H-039's reads; no new collection)
- **Hypothesis:** H-039's X=215 dev (Kalshi-implied P(R≥215) above PMUS gte215, 5-day uniform-split mean +3.05c) is a uniform-split artifact — it collapses below 1c under plausible non-uniform within-bucket shapes.
- **Mechanism:** the 213-217 bucket's mass need not be uniform; the straddle assumption (0.6 × bucket mid) manufactures the gap if the true mass skews low (toward 213). If the dev survives all plausible splits, H-039's X=215 leg stands; if it collapses under the low-split bound, the leg is a mapping artifact, not an edge. (Different cut from H-039's cross-venue test: this is the mapping's internal validity.)
- **Test:** anchor Nov 3 midterms. Daily Oct 29–Nov 2: recompute X=215 dev under non-uniform splits (mass concentrated at 213, low-center f=0.2, triangular-centered f=0.5, uniform f=0.6, mass at 217 f=1.0) using H-039's bucket mids. Metric: dev range across splits. Predicts the dev collapses below 1c under the low-split bound (artifact). CONFIRM-AS-REAL if the dev stays ≥2c under ALL splits. Free (offline recomputation on H-039's rows).
- **Counterparty:** n/a (validation). **Why-it-survives:** n/a — this decides whether H-039's strongest leg is real before any trade-shaped work. **Economics:** no trade; the value is killing or confirming a ~$0.50/trade candidate before the Nov 3 window closes.
- **Result:** 2026-10-30 (day-2): bucket 213-217 = 3.9c, buckets
  >=218 = 9.9c, PMUS gte215 = 11.5c. Dev by split: mass-at-213 -1.6c;
  low-center (f=0.2) -0.82c; triangular (f=0.5) +0.35c; uniform (f=0.6)
  +0.74c; mass-at-217 +2.3c. Range [-1.6, +2.3] spans zero again —
  X=215 dev NOT robust to the low-split bound, second straight day.
  Row in results/h49_x215_robust.jsonl. Window closes Nov 2. Carried
  into T-015's red-team (Argon EXIT cited it).
  2026-10-30 (midday): bucket 213-217 = 4.2c, buckets >=218 = 10.5c,
  PMUS gte215 = 10.5c. Dev by split: mass-at-213 0.0c; low-center
  (f=0.2) +0.84c; triangular (f=0.5) +2.1c; uniform (f=0.6) +2.52c;
  mass-at-217 +4.2c. Range [0.0, +4.2] touches zero at the low bound
  — X=215 dev NOT robust to the low-split bound, third straight day.
  Row in results/h49_x215_robust.jsonl (run=midday-1412).
  2026-10-30 (evening): bucket 213-217 = 3.7c, buckets >=218 = 9.9c,
  PMUS gte215 = 10.5c. Dev by split: mass-at-213 -0.6c; low-center
  (f=0.2) +0.14c; triangular (f=0.5) +1.25c; uniform (f=0.6) +1.62c;
  mass-at-217 +3.1c. Range [-0.6, +3.1] spans zero — X=215 dev NOT
  robust to the low-split bound, fourth straight day (Oct 29 + all
  three Oct 30 reads). Row in results/h49_x215_robust.jsonl
  (run=evening-2012).
- **Verdict:** CONFIRMED (2026-10-30) — the X=215 dev IS a uniform-split
  artifact: the low-split bound sat below 1c on all four reads (low-center
  +0.17 / -0.82 / +0.84 / +0.14c; mass-at-213 -0.5 / -1.6 / 0.0 / -0.6c), so the
  uniform-split leg never stood on its own. Folded into H-039 (its T-015
  red-team already cited this); H-039's remaining devs are read on the
  uniform split with this caveat attached, not as a standalone X=215 edge.
- **Note:** Flash red-team flag carried forward: the counter-argument IS the hypothesis (the uniform split was naive) — if historical House seat distributions cluster binomially around model means, uniform splitting almost certainly fabricated part of the gap. The verdict must report the full split range, not a single number. Cost: free. Depends on H-039's reads.

---

### H-050 — Maker rebate + spread: resting orders on PMUS beat taker execution on Kalshi (validation-track, quoting direction)
- **Proposed:** 2026-10-29
- **Status:** REJECTED (2026-11-04 — design panel complete at n=28, mean net -0.39c; books settled, no further clean observations possible; see Verdict)
- **Market(s):** PMUS Senate/House control (gateway BBO) vs Kalshi CONTROLS-2026 / CONTROLH-2026
- **Hypothesis:** resting paper orders at the BBO on PMUS earn spread + maker rebate net of adverse selection, beating taker execution on Kalshi by >=1c per share over the paper panel.
- **Mechanism:** PMUS pays makers a rebate of -0.0125*p*(1-p) per share (about 0.3c at 60c), while Kalshi charges takers about 2c at 60c; retail marketable flow hits resting orders, so the maker captures spread plus rebate, and adverse selection is limited on liquid control books where fair value moves slowly except on news days, which are measured separately.
- **Test:** daily Oct 30-Nov 10: paper-rest at PMUS BBO, simulate a fill when the BBO moves through the order, record spread capture, rebate, and the adverse move in the next hour from snapshot/trade data. Metric: mean net per filled share = spread/2 + rebate - adverse move. Predicts >= +1.0c. REJECT if <=0c. Sample: ~10 days x 2 books, target >=20 paper fills. Free (PMUS gateway + Kalshi snapshot). First read Oct 30: baseline spreads and rebate math.
- **Counterparty:** marketable retail flow hitting resting orders. **Why-it-survives:** nobody in the lab has measured maker economics, only taker fees; the quoting template exists but no test has ever been run in this direction. **Economics:** validation only, no trade; if paper net >=1c, next step is a quoting plan plus the fill-tracking prerequisite and a probationary live test; if <=0c, kill quoting as a standalone edge.
- **Result:** 2026-10-31 (day-2, first design fill observation, results/h50_maker_panel.jsonl): 5 of 8 paper rests filled, mean net -0.65c per filled share (fills: -0.92, +0.08, +0.08, -1.73, -0.74) — against the >=+1.0c bar; adverse selection swamping the rebate, consistent with Oct 30 intraday checks. Oct 31 PMUS BBOs: House D 94/94, House R 7/7, Senate R 29/29, Senate D 71/71. Window to Nov 10, verdict by Nov 11.
  2026-10-31 (midday-1412, midday BBO check vs the Oct 31 morning rest at the morning PMUS BBOs): PMUS BBOs House D 94/94, House R 6/6, Senate R 28/29, Senate D 72/72. 5 of 8 rests filled (House D both, House R buy, Senate R buy, Senate D sell); adverse moves 0.0 / 1.0 / 0.5 / 1.0c — again adverse selection on every filled leg except the flat House D. Rest prices are the Oct 31 morning BBOs; the morning run's fill-observation row evaluated the Oct 30 rest and did not separately record the Oct 31 rest placement, so the rest is stated as an assumption in the row. Row in results/h50_maker_panel.jsonl (run=midday-1412, type=midday).
  2026-10-31 (evening-2012, evening BBO check vs the Oct 31 morning rest): PMUS BBOs House D 94/94, House R 6/6, Senate R 29/29, Senate D 71/72. 6 of 8 rests filled by evening (Senate R sell filled since midday; House D both, House R buy, Senate R both, Senate D sell); adverse moves 0.0 / 1.0 / 0.0 / 0.5c; mean net -0.09c per filled share (rebate - adverse: House D +0.07/+0.07, House R buy -0.93, Senate R +0.26/+0.26, Senate D sell -0.25) — still against the >=+1.0c bar; adverse selection persists on the House R buy and Senate D sell. Row in results/h50_maker_panel.jsonl (run=evening-2012, type=evening).
  2026-11-01 (morning, run=2026-11-01-morning): second design fill observation — the Oct 31 morning rest vs Nov 1 PMUS BBOs (House D 94/94, House R 6/6, Senate R 29/29, Senate D 72/72) and Kalshi BBOs from the 08:02 PT snapshot. 6 of 8 rests filled; mean net -0.17c per filled share (fills +0.07 / +0.07 / -0.92 / +0.26 / +0.26 / -0.74) vs the >=+1.0c bar — adverse selection again on the House R buy (-0.92) and Senate D sell (-0.74). Cumulative design observations: 11 fills, mean net ~-0.38c per filled share (first obs 5 fills at -0.65c, this obs 6 fills at -0.17c); sample bar >=20 fills unmet. Window to Nov 10, verdict by Nov 11. Rest-price assumption: Oct 31 morning BBOs (House D 94, House R 7, Senate R 29, Senate D 71); no separate rest-placement row exists. Row in results/h50_maker_panel.jsonl.
  2026-11-01 (midday-1412, midday BBO check vs the Nov 1 morning rest at the morning PMUS BBOs): PMUS BBOs House D 94/94, House R 6/7, Senate R 29/29, Senate D 71/71. 7 of 8 rests filled by midday (only the Senate D sell unfilled — rest 72, ask 71); adverse moves: House R buy/sell 0.5c each, Senate D buy 1.0c, House D and Senate R 0.0c — adverse selection again on the House R and Senate D legs. Rest prices are the Nov 1 morning BBOs (House D 94, House R 6, Senate R 29, Senate D 72) from the morning fill-observation row; the morning run's fill-observation row evaluated the Oct 31 rest and did not separately record the Nov 1 rest placement, so the rest is stated as an assumption. Row in results/h50_maker_panel.jsonl (run=midday-1412, type=midday).
  2026-11-01 (evening-2012, evening BBO check vs the Nov 1 morning rest): PMUS BBOs House D 94/94, House R 6/6, Senate R 28/28, Senate D 72/72. 7 of 8 rests filled by evening (only the Senate R sell unfilled — rest 29, ask 28); adverse moves: Senate R buy 1.0c, all other filled legs 0.0c; mean net +0.01c per filled share (fills +0.07 / +0.07 / +0.07 / +0.07 / -0.74 / +0.25 / +0.25) — the first non-negative evening read, still far below the >=+1.0c bar. Cumulative design observations: 18 fills, mean net ~-0.23c per filled share; sample bar >=20 fills unmet. Window to Nov 10, verdict by Nov 11. Row in results/h50_maker_panel.jsonl (run=evening-2012, type=evening).
  2026-11-02 (morning, third design fill observation — the Nov 1 rest vs Nov 2 BBOs from the s17 fresh read 16:50Z, PMUS House D 95/95, House R 6/6, Senate R 27/27, Senate D 74/74; Kalshi BBOs from the snapshot): 5 of 8 filled, fills [-0.93, +0.07, +0.07, -1.74, -1.75], mean net -0.86c per filled share. Cumulative design observations: 23 fills (sample bar >=20 MET), mean net ~-0.37c per filled share — solidly below the >=+1.0c bar, trending to REJECT at window close. Do NOT verdict early; window closes Nov 10, verdict Nov 11. Row in results/h50_maker_panel.jsonl.
  2026-11-02 (midday-1412, midday BBO check vs the Nov 2 morning rest at the morning PMUS BBOs): PMUS BBOs House D 94/94, House R 6/6, Senate R 25/25, Senate D 75/75. 5 of 8 rests filled by midday (House D buy, House R both, Senate R buy, Senate D sell); adverse moves: House D buy 1.0c, Senate R buy 2.0c, Senate D sell 1.0c, House R 0.0c — adverse selection again on the Senate legs and the House D buy. Mean net -0.66c per filled share on the interim check (fills -0.94 / +0.07 / +0.07 / -1.75 / -0.76). Interim only: the evening run does the day's final read; cumulative design observations stay at 23 fills, mean net -0.37c. Rest prices are the Nov 2 morning BBOs (House D 95, House R 6, Senate R 27, Senate D 74) from the morning fill-observation row; the morning run's fill-observation row evaluated the Nov 1 rest and did not separately record the Nov 2 rest placement, so the rest is stated as an assumption. Row in results/h50_maker_panel.jsonl (run=midday-1412, type=midday).
  2026-11-02 (evening-2012, evening BBO check vs the Nov 2 morning rest): PMUS BBOs House D 94/94, House R 6/6, Senate R 24/24, Senate D 76/76. 5 of 8 rests filled by evening (House D buy, House R both, Senate R buy, Senate D sell); adverse moves: Senate R buy 3.0c (Senate R fell 27 -> 24 intraday), Senate D sell 2.0c (Senate D rose 74 -> 76), House D buy 1.0c, House R 0.0c — adverse selection again, worst on the Senate legs. Mean net -1.06c per filled share (fills -0.94 / +0.07 / +0.07 / -2.75 / -1.76) — the worst evening read yet, still far below the >=+1.0c bar. Interim only: cumulative design observations stay at 23 fills, mean net -0.37c. Rest prices are the Nov 2 morning BBOs (House D 95, House R 6, Senate R 27, Senate D 74) from the morning fill-observation row; the morning run's fill-observation row evaluated the Nov 1 rest and did not separately record the Nov 2 rest placement, so the rest is stated as an assumption. Row in results/h50_maker_panel.jsonl (run=evening-2012, type=evening).
  2026-11-03 (morning, 4th design fill observation — the Nov 2 rest vs Nov 3 PMUS BBOs: House D 94/94, House R 6/6, Senate R 26/26, Senate D 75/75): 5 of 8 filled, fills [-0.94, +0.07, +0.07, -0.75, -0.76], mean net -0.46c per filled share. Cumulative design observations: 28 fills (sample bar >=20 MET), mean net ~-0.39c per filled share — solidly below the >=+1.0c bar, trending to REJECT at window close. Do NOT verdict early; window closes Nov 10, verdict Nov 11. Row in results/h50_maker_panel.jsonl.
  2026-11-03 (midday-1412, midday BBO check vs the Nov 3 morning rest at the morning PMUS BBOs): PMUS BBOs House D 94/94, House R 7/7, Senate R 26/26, Senate D 73/74. 6 of 8 rests filled by midday (only the House R buy unfilled — rest 6, bid 7 — and the Senate D sell unfilled — rest 75, ask 74); adverse moves: House R sell 1.0c, Senate D buy 1.5c (Senate D fell 75 -> 73.5 mid), House D and Senate R 0.0c — adverse selection again on the House R and Senate D legs. Mean net -0.26c per filled share on the interim check (fills +0.07 / +0.07 / -0.93 / +0.24 / +0.24 / -1.27). Interim only: the evening run does the day's final read; cumulative design observations stay at 28 fills, mean net -0.39c. Rest prices are the Nov 3 morning BBOs (House D 94, House R 6, Senate R 26, Senate D 75) from the morning fill-observation row; the morning run's fill-observation row evaluated the Nov 2 rest and did not separately record the Nov 3 rest placement, so the rest is stated as an assumption. Row in results/h50_maker_panel.jsonl (run=midday-1412, type=midday).
  2026-11-03 (evening-2012, evening BBO check vs the Nov 3 morning rest — RESOLUTION-CONTAMINATED, do NOT fold into the design panel): PMUS control books have effectively SETTLED to the outcome — House D 100/100, House R 0/0, Senate D 100/100, Senate R 0/0 on the gateway BBO (Kalshi CONTROLH-2026-D 99.6/99.7, CONTROLS-2026-D 99.3/99.4 in the 20:13 PT snapshot). 4 of 8 rests filled by evening (House D sell, House R buy, Senate R buy, Senate D sell); the "adverse" moves are the election resolution, not adverse selection: House D sell 6.0c (94 -> 100), House R buy 6.0c (6 -> 0), Senate R buy 26.0c (26 -> 0), Senate D sell 25.0c (75 -> 100). Mean net -15.6c per filled share (fills -5.93 / -5.93 / -25.75 / -24.76) — the worst interim read by far, and it measures the D-sweep resolution, not quoting economics. Interim only: cumulative DESIGN observations stay at 28 fills, mean net -0.39c; the design panel (morning-to-morning) is unaffected. Window to Nov 10, verdict by Nov 11. Row in results/h50_maker_panel.jsonl (run=evening-2012, type=evening).
  2026-11-04 (morning): NO design observation — the Nov 3 morning rest cannot be evaluated against Nov 4 morning BBOs: PMUS control legs return no BBO (settled/closed) and Kalshi control legs are null in the 08:02 PT snapshot. Same resolution-contamination as the Nov 3 evening read, which was NOT folded into the design panel. The design panel therefore freezes at 28 fills, mean net -0.39c per filled share — the sample bar (>=20) is met and the mean sits below the <=0c REJECT bar, with no further clean observations possible (the books are settled; every remaining Nov 4-10 read would measure the resolution, not quoting economics). Verdict below — this is a verdict on a complete panel, not an early verdict on thin data.
- **Verdict:** REJECTED (2026-11-04) — resting paper orders at the PMUS BBO earn -0.39c per filled share on average (28 fills, design panel), below the <=0c REJECT bar and far below the >=+1.0c prediction: the ~0.3c maker rebate is swamped by adverse selection on every filled leg except the flat House D. The election settled the control books Nov 3 evening, so no further clean observations could land; the window's remaining days are dead by design, not by collection failure. Quoting on liquid control books is not a standalone edge — the maker direction needs a book where adverse selection is measurably smaller (thin books are worse, not better, on that axis). Lesson in learnings.md.

---

### H-051 — Kalshi Liquidity program pools pay resting liquidity enough to matter (validation-track, quoting direction)
- **Proposed:** 2026-10-29
- **Status:** REJECTED (2026-10-30 — see Verdict)
- **Market(s):** Kalshi CONTROLS-2026 / CONTROLH-2026 (liquid control books, for pool measurement)
- **Hypothesis:** Kalshi Liquidity program daily pools pay resting liquidity enough that resting paper orders earn >=1c per resting contract per day on at least one liquid market, even when spread capture alone is about zero.
- **Mechanism:** Kalshi pays per-market daily pools ($1-$1,000/market/day, pro-rata by qualifying resting-liquidity share, US members eligible, makers not excluded, program ends Jan 1, 2027). The lab has cited this as an edge for weeks but has never measured a per-market pool, a resting share, or the qualifying criteria, so the edge is unmeasured, not disproven.
- **Test:** daily Oct 30-Nov 10: (1) document pool size and qualifying rules per market from Kalshi program docs/API, (2) paper-rest on CONTROLS-2026 and CONTROLH-2026 at BBO, measure time-at-BBO and hypothetical share of the resting book, (3) estimate pool earnings per resting contract per day = pool * share / resting contracts. Predicts >=1c/contract/day on at least one liquid market. REJECT if <0.2c on all measured markets. Sample: 10 days x 2 markets. Free (Kalshi docs + snapshot). First read Oct 30: pool discovery.
- **Counterparty:** Kalshi's liquidity program, not another trader. **Why-it-survives:** the pool is a subsidy, not a mispricing that other makers arbitrage away instantly, and the lab has never wired it into a read. **Economics:** validation only; if pools are material, next step is a quoting plan with fill-tracking; if pools are $1-5/day on liquid books, kill liquidity as an edge and stop citing it.
- **Result:** 2026-10-30 (day-1 pool discovery, results/
  h51_liquidity_panel.jsonl): program ends 2027-01-01, open to most
  regular US members, pays resting orders even if unfilled, reward =
  pool x final score share x qualifying-snapshot fraction, $1 minimum,
  Target Size 100-20000 contracts. Per-market pool is NOT API-visible
  (public /markets response has no reward/liquidity/incentive field —
  verified on CONTROLS-2026-D). Pool shown only in-app via the market
  Rewards badge (Menu -> Rewards). Upper-bound math (100-contract paper
  rest, yes-side resting as share denominator): CONTROLS-2026-D resting
  101,669 -> share 0.098% -> at the $1,000/market/day cap $0.98/day =
  0.98c/contract/day (just UNDER the 1c bar even at the cap);
  CONTROLH-2026-D resting 4,721 -> share 2.12% -> at cap $21.18/day =
  21.2c/contract/day. Actual pool likely far below cap — the test
  hinges on it. NEEDS a 2-min in-app Rewards-badge check by Vinny for
  CONTROLS-2026/CONTROLH-2026, or proceed on the cap upper bound.
  Window to Nov 10, verdict by Nov 11.
  2026-10-30 (day-2, Vinny in-app check): no Rewards badge / no pool
  shown for CONTROLH-2026 in the Kalshi app, so pool = $0 for House
  control, earnings 0c/contract/day. Senate control cannot clear the
  bar even at the $1,000/day program cap: resting 101,669 -> max
  $0.98/day for 100 contracts = 0.98c/contract/day, just under the
  1c bar. So the >=1c-on-at-least-one-market prediction is
  impossible on both measured markets, regardless of the Senate
  pool's actual size. Verdict below.
- **Verdict:** REJECTED (2026-10-30) — House control has no liquidity
  pool (Vinny in-app check, no Rewards shown), Senate control cannot
  clear 1c/contract/day even at the $1,000/day program cap. Liquidity
  pools are not an edge on the liquid control books; stop citing
  pools as an edge without a per-market pool check (in-app Rewards
  badge is the only source, the API has no pool field).

---

### H-052 — Core CPI ladder implied mu vs Cleveland Fed core nowcast (relational model, H-045 sibling)
- **Proposed:** 2026-10-30
- **Status:** INCONCLUSIVE (2026-11-10 — panel between bars; the print adjudicates the nowcast closer; see Verdict)
- **Market(s):** KXCPICORE-26OCT (11 legs T0.0-T1.0); Cleveland Fed core nowcast (results/nowcast_state.json core_mom)
- **Hypothesis:** the core CPI ladder's implied mu deviates from the Cleveland Fed core nowcast by >=0.05pp on the panel mean — the same relational design as H-045 on the headline leg, applied to the core series.
- **Mechanism:** makers quote headline and core off the same nowcast vintage; the core nowcast is a separate Cleveland Fed series (0.2114% for October vs headline 0.2421%) that nobody cross-checks against the core ladder. If the core ladder's mu tracks the core nowcast differently than the headline leg tracks headline, the pair of devs identifies whether the market misprices core or headline — a non-1-1 relation, not a sum. (Different cut from H-045's headline leg: this is the core series, with its own nowcast and its own ladder.)
- **Test:** daily Oct 30-Nov 9: normal-CDF fit to the two-sided core legs (same fit_normal as H-045; thresholds 0.0-1.0, 0.1 steps); metric mean(mu - core nowcast) in pp. Predicts |mean| >= 0.05pp. REJECT if |mean| <= 0.02pp. Sample: ~10 daily reads. Free (Kalshi + Cleveland Fed nowcast). First read Oct 30: day-1 fit.
- **Counterparty:** CPI-ladder makers who quote headline and core off the same stale nowcast vintage. **Why-it-survives:** the core ladder is a separate book from the headline ladder with its own maker set, and the core nowcast is a separate series — the cross-check is unwired on both sides. **Economics:** central leg KXCPICORE-26OCT-T0.2 at 45c ask, fee 2c; a 0.05pp mu dev moves the T0.2 leg by ~25c (normal-CDF slope at sigma ~0.08pp), so at the 0.05pp bar the 13-contract probationary position (13 x 47c = $6.11 max loss) expects ~$3.25. Catalyst: Oct CPI print Nov 10.
- **Trade shape:** leg KXCPICORE-26OCT-T0.2, side YES if fitted mu sits below the core nowcast by >= 0.05pp (NO if above), spread 1c (bid 44/ask 45, verified Oct 30), fee 2c at 45c, size 13 contracts, route marketable via the CA-egress prod client (Economics category).
- **Result:** 2026-11-09 (day-11, FINAL collection day): 4/11 legs two-sided, mu 0.18%, sigma 0.09, SSE 0.0017 vs core nowcast 0.2114% -> dev -0.0314pp — the third straight -0.0314 print at mu 0.18% (Nov 5-6, Nov 9). Panel FINAL n=10, mean -0.0264pp — between the <=0.02pp reject and >=0.05pp confirm bars (5x -0.0314, 5x -0.0214). Row in results/h52_core_cpi_mu.jsonl. Verdict Nov 10 with the print.
  2026-11-08 (day-10): NULL — only 3/11 legs two-sided, fit not computed (needs >=4). Panel stays n=9, mean -0.0258pp (between bars). Row: none today (results/h52_core_cpi_mu.jsonl unchanged). Window to Nov 9, verdict Nov 10.
  2026-11-01 (day-3, 6 two-sided legs — down from 7): implied mu 0.19% (was 0.18%), sigma 0.09, SSE 0.0042 vs core nowcast 0.2114% (unchanged) -> dev -0.0214pp (was -0.0314pp). Panel n=3, mean -0.0281pp — between bars. Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-02 (day-4, 6/11 legs two-sided): implied mu 0.1900%, sigma 0.11, SSE 0.0012 vs core nowcast 0.2114% -> dev -0.0214pp, same as day-3. Panel n=4, mean -0.0264pp — between bars. October core nowcast FROZEN (0.2114%, verified live 2026-11-02T16:55Z via nowcast_watch --month 2026-10; the source has rolled to November, core_mom 0.2041). Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-03 (day-5, 6/11 legs two-sided): implied mu 0.1900%, sigma 0.09, SSE 0.0024 vs core nowcast 0.2114% -> dev -0.0214pp, same as day-3/4. Panel n=5, mean -0.0254pp — between bars. Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-04 (day-6, 6/11 legs two-sided): implied mu 0.1900%, sigma 0.08, SSE 0.0053 vs core nowcast 0.2114% -> dev -0.0214pp, same as day-3/4/5. Panel n=6, mean -0.0247pp — between bars. The core mu has now been frozen at 0.19% for 4 straight days. Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-05 (day-7, 5/11 legs two-sided): implied mu 0.1800%, sigma 0.11, SSE 0.0015 vs core nowcast 0.2114% -> dev -0.0314pp — the FIRST move in 5 days (mu frozen at 0.19% Nov 1–4). Panel n=7, mean -0.0257pp — between bars. S-038 note: same as H-045 — not revision noise, but inside the cross-source SA gap. Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-06 (day-8, 5/11 legs two-sided): implied mu 0.1800%, sigma 0.09, SSE 0.0005 vs core nowcast 0.2114% -> dev -0.0314pp, unchanged from Nov 5. Panel n=8, mean -0.0264pp — between bars. Core mu has now sat at 0.18–0.19% for 8 days. Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
  2026-11-07 (day-9, 5/11 legs two-sided): implied mu 0.1900%, sigma 0.08, SSE 0.0025 vs core nowcast 0.2114% -> dev -0.0214pp — mu back up one grid step from 0.18% (Nov 5–6), dev back to the frozen -0.0214pp level of Nov 1–4. Panel n=9, mean -0.0258pp — between bars. Core mu has now sat at 0.18–0.19% for 9 days. Row in results/h52_core_cpi_mu.jsonl. Window to Nov 9, verdict by Nov 10.
- **Verdict:** INCONCLUSIVE (2026-11-10) — the panel mean is −0.0264pp (n=10), between the ≤0.02pp reject bar and the ≥0.05pp confirm bar, so the test cannot confirm a persistent core-ladder-vs-nowcast dev. The print adjudicates the direction: Oct core CPI printed +0.3% m/m vs the core ladder's mu 0.18–0.19% and the core nowcast 0.2114% — the nowcast was closer (error 0.089pp vs ~0.11pp), so the core ladder's persistent −0.026pp dev was in the wrong direction, same as the headline leg (H-045). The core mu sat frozen at 0.18–0.19% for 9 days while the print came in above both anchors. The survey consensus (S-049) was 0.2% core — the print beat it by 0.1pp too. Lesson in learnings.md.

---

### H-053 — December FOMC hike leg vs FedWatch (revival on December legs)
- **Proposed:** 2026-10-30
- **Status:** REJECTED (2026-11-01 — fresh fallback benchmark collapses the dev; see Verdict)
- **Market(s):** KXFEDDECISION-26DEC-H25; CME FedWatch Dec 9 meeting (cme-fedwatch package)
- **Hypothesis:** Kalshi's December hike leg sits >=5c below the FedWatch-implied hike probability on the panel mean — Kalshi lags the futures consensus on the back-month book.
- **Mechanism:** the December back-month book gets less maker attention than the front month; makers quote October tight and leave December to drift, while FedWatch is a futures-implied consensus nobody wires into Kalshi's back month daily. Revival of H-033's mechanism (INCONCLUSIVE on a missing FedWatch leg, not a failed dev) on December legs, with FedWatch recovered (consecutive_failures 0, last good Oct 29) and the failure cache in place. (Different cut from H-033's October legs and H-030's October cross-venue parity: this is December vs FedWatch.) Flash flag carried forward: FedWatch derives from monthly-average Fed funds futures, so translating it to a specific meeting outcome needs path/timing assumptions — the dev is a screen, not an arb.
- **Test:** daily Oct 30-Nov 20: FedWatch Dec 9 hike prob (fedwatch_pull.py, rolled to December Oct 30, Argon CLEAN) vs Kalshi Dec-H25 mid. Metric: mean dev = FedWatch hike prob - Kalshi mid, in cents. Predicts >= 5c. REJECT if <= 2c. Sample: 15 daily reads. Free (Kalshi + FedWatch). First read Oct 30: day-1 dev.
- **Counterparty:** December-leg retail flow and the thin back-month maker set. **Why-it-survives:** the December legs are a different book from October's; the back-month lag is a book-structure effect, not a single mispricing anyone arbitrages — and the clean arb (futures vs Kalshi) is not executable from the lab's seat. **Economics:** BUY YES Dec-H25 at ask 72c, fee 2c; executable gross edge 79.9-72 = 7.9c, net 5.9c. Probationary cap $6.50 -> 8 contracts x 74c = $5.92 max loss; expected +$0.47 at the 5.9c net edge if the gap is real. Catalyst Dec 9 (test window is the dev persistence, Nov 1-20).
- **Trade shape:** leg KXFEDDECISION-26DEC-H25, side BUY YES, spread 1.0c (bid 71/ask 72, Oct 30 snapshot), fee 2c at 72c, size 8 contracts, route marketable via the CA-egress prod client (Economics category).
- **Result:** 2026-10-31 (day-2): FedWatch STALE (last good Oct 29, hike 79.9% — pull attempted, CME HTTP/2 stream reset; fedwatch_status.json shows 1 consecutive failure from the 08:02 PT attempt, treat as 2 in substance); Kalshi Dec-H25 mid 69.5c (bid 69/ask 70) -> dev -10.4c — 4th observation above the >=5c bar; panel mean |dev| 10.15c (8.4 / 11.4 / 10.4 / 10.4). Catalyst Dec 9 is 39 days out, outside the 14-day graduation window — NO thesis draft. Row in results/h53_dec_fedwatch.jsonl. Window to Nov 20, verdict by Nov 21.
  2026-10-31 (midday-1412): Kalshi Dec-H25 mid 70.5c (bid 70/ask 71, snapshot 14:12 PT) -> dev -9.4c vs the stale Oct 29 FedWatch hike 79.9% — 5th observation above the >=5c bar; panel mean |dev| now 10.0c over 5 observations (8.4 / 11.4 / 10.4 / 10.4 / 9.4). FedWatch retry attempted once this run (fedwatch_pull.py, venv python) and failed identically — CME HTTP/2 stream reset, curl 92 — the 3rd failed FedWatch attempt today (08:02 PT snapshot, morning direct pull, midday direct pull); last good settle remains Oct 29. No further retries today. FLAG: one more failed attempt and the 3-consecutive-failure benchmark-fallback trigger fires (fallback build due within 48h per the H-020 lesson) — the Dec 9 catalyst is 39 days out, so the window has room, but the benchmark must be fixed or replaced before the Nov 20 verdict. Catalyst still outside the 14-day graduation window — NO thesis draft. Row in results/h53_dec_fedwatch.jsonl (run=midday-1412).
  2026-10-31 (evening-2012): Kalshi Dec-H25 mid 69.5c (bid 69/ask 70, snapshot 20:12 PT) -> dev -10.4c vs the stale Oct 29 FedWatch hike 79.9% — 6th observation above the >=5c bar; panel mean |dev| now 10.07c over 6 observations (8.4 / 11.4 / 10.4 / 10.4 / 9.4 / 10.4). FedWatch: evening CME-only check failed identically (HTTP/2 stream reset, curl 92) — 4th failed FedWatch attempt today; NO full fedwatch_pull.py retry — its Kalshi leg is blocked by the Kalshi 429 hard stop below. FLAG FIRED: per the midday flag, one more failed attempt fires the 3-consecutive-failure benchmark-fallback trigger — it has now fired. Fallback build due within 48h (by Nov 2 20:12 PT), owner hypothesis-daily cron (Nov 1 morning run to pick it up); the fallback is the futures-settlements route per the SPR-003 prep memo, Argon review required before commit. H-053 stays TESTING (Kalshi leg reads fine; devs vs the last-good benchmark continue, flagged stale) — the BLOCKED item is the benchmark feed, not the test. KALSHI 429 HARD STOP (this run): the CHI weather market-list fetch returned HTTP 429 during the direct-API burst (~45 calls in ~2 min: 35 race probs + E57 + weather lists). Per the rule, ALL further Kalshi API calls stopped that run: no fresh T-003 screen (the 2h watch's 20:14 PT screen is cited in H-055 instead), no fedwatch_pull.py retry, no CHI re-read. Sequencing gap, owned: the LAX weather list fetch that followed CHI's 429 in the same loop returned normally — the inline script had no per-call 429 gate; future multi-read scripts must abort remaining Kalshi calls immediately on a 429. Catalyst Dec 9 still 39 days out — NO thesis draft. Row in results/h53_dec_fedwatch.jsonl (run=evening-2012).
  2026-11-01 (day-3, morning-0846): Kalshi Dec-H25 mid 70.5c (bid 70/ask 71, snapshot 08:02 PT) -> dev -9.4c vs the stale Oct 29 FedWatch hike 79.9% — 7th observation above the >=5c bar; panel mean |dev| vs the STALE benchmark 9.97c over 7 observations. FedWatch NOT retried per the cached-failure rule (status showed 2 consecutive failures, last <24h old). BENCHMARK FALLBACK DELIVERED TODAY (scanner/fedwatch_fallback.py, Argon v4 CLEAN): CME IP-blocks every lab egress (VM proxy pool AND the GCP kalshi-egress-1 SOCKS tunnel, exit 34.102.110.135 — both get the Akamai "suspected web scraping" 403); the fallback routes Yahoo Finance ZQ daily closes through the package's own calc.calculate and reproduces the Oct 29 CME numbers EXACTLY (hold 20.1 / hike 79.9). Fresh read: trade_date Oct 30 (newest possible on a Sunday) — Dec 9 hold 29.3 / hike 70.7, a 9.2pp move toward hold since Oct 29. RECOMPUTED PANEL vs the fresh benchmark (all 7 observations vs 70.7%): devs +0.8 / -2.2 / -1.2 / -1.2 / -0.2 / -1.2 / -0.2 -> mean |dev| 1.0c. The ~10c "gap" was the benchmark's staleness — futures moved 9.2pp on Oct 30 while Kalshi's leg sat ~70c; Kalshi was tracking the (unobserved) futures move all along. Row in results/fedwatch_fallback.jsonl; fedwatch_status.json last_good_* advanced to Oct 30 (consecutive_failures left at 2 — only a package success clears it). IMPLICATION for T-013 (Dec-leg thesis): any dev it keys on vs the stale benchmark was benchmark staleness, not a tradeable gap — flagged for the thesis-watch owner. Row in results/h53_dec_fedwatch.jsonl (run=morning-0846).
  2026-11-01 (midday-1412, standing leg check): Kalshi Dec-H25 mid 70.5c (bid 70/ask 71, snapshot 14:12 PT) vs the fallback benchmark hike 70.7% (Oct 30 trade date; no new ZQ close on a Sunday) -> dev -0.2c — consistent with the morning recomputation (panel mean |dev| 1.0c vs the fresh benchmark). H-053 stays REJECTED; this is a standing leg check, not a panel observation. Row in results/h53_dec_fedwatch.jsonl (run=midday-1412).
  2026-11-01 (evening-2012, standing leg check): Kalshi Dec-H25 mid 70.5c (bid 70/ask 71, snapshot 20:15 PT) vs the fallback benchmark hike 70.7% (Oct 30 trade date; no new ZQ close on a Sunday) -> dev -0.2c — consistent with the morning recomputation (panel mean |dev| 1.0c vs the fresh benchmark). H-053 stays REJECTED; this is a standing leg check, not a panel observation. Row in results/h53_dec_fedwatch.jsonl (run=evening-2012).
  2026-11-02 (midday-1412, standing leg check): Kalshi Dec-H25 mid 72.5c (bid 72/ask 73, snapshot 13:12 PT) vs the fallback benchmark hike 70.7% (Oct 30 trade date) -> dev +1.8c — the leg drifted UP 2c since Nov 1 evening (70.5 -> 72.5) while the benchmark is frozen; dev still inside the ≤2c reject band, barely. Fallback pull this run: already_recorded (Monday's ZQ bar is today's intraday bar, excluded by design) — the Nov 2 close becomes the newest settle day on Nov 3. H-053 stays REJECTED; this is a standing leg check, not a panel observation. Row in results/h53_dec_fedwatch.jsonl (run=midday-1412).
  2026-11-02 (evening-2012, standing leg check): Kalshi Dec-H25 mid 72.5c (bid 72/ask 73, snapshot 20:13 PT) vs the fallback benchmark hike 70.7% (Oct 30 trade date) -> dev +1.8c — unchanged from midday, still inside the ≤2c reject band. H-053 stays REJECTED; this is a standing leg check, not a panel observation. No fallback pull tonight (the Nov 2 ZQ close becomes the newest settle day on Nov 3). Row in results/h53_dec_fedwatch.jsonl (run=evening-2012).
  2026-11-03 (midday-1412, standing leg check): Kalshi Dec-H25 mid 74.5c (bid 74/ask 75, snapshot 13:13 PT) vs the fallback benchmark hike 74.4% (Nov 2 trade date, recorded by this morning's run) -> dev +0.1c — the benchmark moved 70.7 -> 74.4 since Oct 30 while the leg moved 72.5 -> 74.5, tracking the futures move toward hike; dev inside the ≤2c reject band. H-053 stays REJECTED; this is a standing leg check, not a panel observation. No new ZQ close today (the Nov 3 close becomes the newest settle tomorrow). Row in results/h53_dec_fedwatch.jsonl (run=midday-1412). NOTE: the CA egress tunnel was down at run start (live_trade refused the direct path); egress_ensure.sh restored it before this screen — the T-003 screen below ran over the restored tunnel.
  2026-11-03 (evening-2012, standing leg check): Kalshi Dec-H25 mid 74.0c (bid 73/ask 75, snapshot 20:13 PT) vs the fallback benchmark hike 74.4% (Nov 2 trade date) -> dev -0.4c — inside the ≤2c reject band. H-053 stays REJECTED; this is a standing leg check, not a panel observation. No new ZQ close today (the Nov 3 close becomes the newest settle tomorrow). Row in results/h53_dec_fedwatch.jsonl (run=evening-2012).
- **Verdict:** REJECTED (2026-11-01) — recomputed against the first fresh benchmark (Oct 30 fallback settle, hike 70.7%), the panel mean |dev| is 1.0c (n=7), inside the <=2c reject bar; the hypothesis (Kalshi sits >=5c below FedWatch) is falsified. The 10c panel was a stale-benchmark artifact: the futures market moved 9.2pp toward hold on Oct 30 while the lab's benchmark stayed frozen at Oct 29. Lesson in learnings.md: a persistent gap against a broken benchmark measures the benchmark, not the market — when a benchmark feed fails, the gap series is suspect until the feed is restored or replaced, and a fallback must be built before the panel is read as evidence. The fallback (fedwatch_fallback.py) now serves as the benchmark source while consecutive_failures persists.

---

### H-054 — Senate seats E52 leg: persistent cross-venue discount (concentrated subset of H-035)
- **Proposed:** 2026-10-31
- **Status:** INCONCLUSIVE (2026-10-31 — day-1 settlement-rules gate: Kalshi Feb 1 snapshot vs PMUS election attribution; see Verdict)
- **Market(s):** Kalshi RSENATESEATS-27-E52 vs PMUS scc-senate-gop-2026-11-03-52
- **Hypothesis:** the E52 leg (P(R=52)) is discounted >=2c on Kalshi vs PMUS while neighboring legs agree — a leg-specific mispricing, not a ladder-wide gap.
- **Mechanism:** PMUS's deeper book prices a fatter mass at 52; Kalshi's thin leg gets less maker attention. (As written; the day-1 rules audit found the contracts differ, so the mechanism as stated does not hold — see Result.)
- **Test:** anchor Nov 3 midterms. Day-1 gate (Oct 31, this cron): read both contracts' settlement rules before any panel point counts; if the rules differ materially the test is INCONCLUSIVE, not confirmed. Panel (had the gate passed): daily Oct 31–Nov 2, mean E52 dev <= -2c -> CONFIRM; closes to >= -1c -> REJECT. Free (Kalshi + PMUS gateway).
- **Counterparty:** PMUS's deeper seats book vs Kalshi's thin E52 leg. **Why-it-survives:** H-035 measures the ladder mean and misses leg-level persistence; E52 printed -2.0 / -2.0 / -2.0 / -3.0c on Oct 30–31 while E46–E48 sat at 0.0c. **Economics:** E52 Kalshi 5.5c mid (bid 5/ask 6), fee 1c; PMUS 8.5c mid; gross gap 3.0c, net 2.0c after the Kalshi taker fee. Probationary cap $6.50 max loss at 6c/contract = ~108 contracts -> ~$2.16 if the gap converges by Nov 2. Catalyst Nov 3.
- **Trade shape:** leg RSENATESEATS-27-E52, side BUY YES at 6c ask, spread 1c, fee 1c, size ~108 contracts, route marketable via CA egress. (Paired execution via the T-003 harness only if settlement equivalence clears AND the FLAG reaches 5c net; at 2-3c gross this is a Kalshi-side convergence bet, not a pair.)
- **Result:** 2026-10-31 (day-1, rules audit, this cron): Kalshi E52 — "If the Republican party has exactly 52 Senate seats on Feb 1, 2027, then the market resolves to Yes." PMUS 52 — settles Yes if the Republican seat count is exactly 52 "as a result of the 2026 United States midterm election", with election-attribution rules: contested seats attributed to the party under which the member was ELECTED (party switches/vacancies between election day and formal organization of Congress do not change attribution); non-contested seats to the party holding the seat as of election day; independents who caucus or announce intent to caucus with Republicans count, with a Jan 4, 11:59 PM ET cutoff after which an unannounced independent counts for no party. GATE FAILS: the contracts differ materially — Kalshi is a Feb 1, 2027 snapshot, PMUS is an election-attribution rule frozen at the election. The observed discount runs in the direction the rules spread predicts (a post-election vacancy or party switch drops Kalshi's count but not PMUS's), so the dev cannot be read as a mispricing. Panel point today (E52 dev -3.0c, Kalshi 5.5 vs PMUS 8.5) is recorded in results/h35_seats_xvenue.jsonl but does not count toward a verdict. Flash-triage winner #1, 2026-10-31, ranked 1st (26/35).
- **Verdict:** INCONCLUSIVE (2026-10-31) — settlement-rules equivalence fails: Kalshi's Feb 1 snapshot vs PMUS's election-attribution rule are different contracts. The 2-3c E52 discount is at least partly the price of post-election vacancy/party-switch risk, which Kalshi's snapshot bears and PMUS's attribution rule does not. Magnitude caveat: a naive vacancy/switch probability (~1-2%) prices well under 3c, so a residual gap remains unexplained — but the test as designed cannot separate a mispricing from the rules spread, so it closes here rather than continuing to Nov 2. Lesson in learnings.md. The H-035 ladder-mean panel inherits the same caveat: its devs are partly a rules spread, not pure cross-venue mispricing.
  CORRECTION (2026-10-31, Vinny): Feb 1 is the LATEST date / fallback, not the expected settlement date for most election markets — in a clear result Kalshi settles early on media consensus (control markets: media consensus, fallback Speaker / president pro tempore on Feb 1). For the seats ladder specifically this is unverified: rules_primary tests seats ON Feb 1 with no media-consensus clause, the API flags can_close_early=true, and one settlement guide notes seats markets may not settle Nov 3 even when reporting is clear, because composition is measured Feb 1. So the rules spread is real on the written rules but its magnitude shrinks if Kalshi closes seats ladders on certification — a Jan switch/vacancy is ~1-2% over 3 months, less over a few weeks, so it prices well under the 3c discount either way. Verdict stays INCONCLUSIVE (we cannot separate mispricing from rules spread without Kalshi's actual early-close practice for this ladder), but the discount is less explained by the rules than the original verdict implied. Reopen only if that practice is verified (e.g. a 2024 seats ladder settled on certification, not Feb 1).

---

### H-055 — FEC fundraising residuals vs Kalshi Senate race prices
- **Proposed:** 2026-10-31
- **Status:** REJECTED (2026-11-03 — price moved away from the fundraising-implied value on both reads; see Verdict)
- **Market(s):** Kalshi Senate race markets SENATE<ST>-26-D (MN: SENATEMN-26-D); FEC campaign finance API (S-020)
- **Hypothesis:** after nominee-aware mapping, >=1 competitive Senate race shows |DEM fundraising share - Kalshi P(DEM win)| >= 20pp, and the Kalshi race price moves >=5pp toward the fundraising-implied value by Nov 2.
- **Mechanism:** fundraising is a slow-moving fundamental; Kalshi's per-race books price off polls and headlines. A >=20pp divergence persisting into the final 72 hours is a fundamentals-vs-market gap.
- **Test:** anchor Nov 3 midterms. Day-1 (Oct 31, this cron): nominee-aware fixed screen of the S-020 dataset (results/s20_fec_fixed.json) — the top-fundraiser heuristic misidentified the nominee in 8 of 14 races (AK Diener vs Peltola; ME Bellows vs Jackson; NC Tillis vs Whatley; IA Norris vs Turek; MI Heurtebise vs Rogers; MN Craig/Hann vs Flanagan/Tafoya; NH Shaheen/Brown vs Pappas/Sununu; TX Allred/Cornyn vs Talarico/Paxton). Fixed residuals: MN -0.43 (only race >=20pp), NC -0.19, IA +0.19, TX +0.16, ME -0.14, NH -0.11, AK +0.07, MI -0.06. Daily Nov 1-2: re-read the Kalshi MN race price (SENATEMN-26-D, P(DEM) 0.91 on Oct 31) — moves >=5pp toward fundraising-implied (<=0.86) -> CONFIRM direction. If the fix had collapsed all residuals <20pp, the hypothesis would have REJECTED day-1. Free (FEC DEMO_KEY + Kalshi). Sample: 14 races screened, 1 candidate race (MN), 2 convergence reads.
- **Counterparty:** retail race bettors pricing the headline race, not the money race. **Why-it-survives:** FEC filings are public but nobody wires them into a daily race screen; the nominee-mapping friction is the moat, and the market has 3 days to close the gap. **Economics:** race legs ~30-70c, 1c spreads, 1-2c fees; a 20pp divergence closing halfway = ~10c x ~15 contracts at the probationary cap = ~$1.50/trade. Flash-triage: ranked 3rd (17/35) 2026-10-31; entered as the second TESTING slot over Flash's #2 (SPF, P5) because P5's CONFIRM bar is invalid — the SPF Q4 survey releases after the Nov 10 print, so a ladder-vs-SPF deviation measures SPF staleness, not market error (see gemini_logs/2026-10-31_brainstorm-triage.md, operator decision note). Flash's P1 red-team (fundraising != win prob; McGrath/Harrison; partisan gravity; stale/lumpy filings) is carried as the standing objection — the Nov 1-2 price-move test is what adjudicates it.
- **Trade shape:** leg SENATEMN-26-D, side SELL YES at ~91c bid (or BUY SENATEMN-26-R YES at ~10c ask), spread 1c, fee 1c, size at probationary cap (~72 contracts selling D YES at 91c, max loss 9c/contract), route marketable via CA egress (Economics category). Contingent on the Nov 1 read still showing the MN residual >=20pp and the price not already having moved.
- **Result:** 2026-10-31 (day-1 fixed screen, this cron): nominee-aware mapping via FEC API (DEMO_KEY; calibration: Ossoff totals receipts $115.9M vs file's $122.2M contributions — different field, shares computed internally consistently from the totals endpoint, coverage Oct 14). Fixed residuals: MN -0.43 (Flanagan $11.6M vs Tafoya $12.5M, DEM share 0.48 vs Kalshi P(DEM) 0.91) — the only race clearing the 20pp bar; NC -0.19, IA +0.19, TX +0.16 (Talarico $146.3M vs Paxton $22.3M — a 6.5:1 money advantage the market prices at only 0.705, the partisan-gravity case Flash warned about), ME -0.14, NH -0.11, AK +0.07, MI -0.06. The three largest raw residuals were mapping artifacts (AK -0.69 -> +0.07, ME -0.67 -> -0.14, NC -0.25 -> -0.19). MN race leg SENATEMN-26-D P(DEM) 0.91 on Oct 31. Convergence reads Nov 1-2. Row in results/s20_fec_fixed.json.
  2026-10-31 (midday-1412): no convergence read today (reads Nov 1-2 per design). T-003 screen note: the 2h watch's 14:15 PT pair screen (13 pairs) shows best edge -2c, worst -8c — no NOTE (>=2c), no FLAG (>=5c), no arming.
  2026-10-31 (evening-2012): no convergence read today (reads Nov 1-2 per design). T-003 screen note: the 2h watch's 20:14 PT pair screen (13 pairs, 11 quotable, 2 SKIP — Oct FOMC legs settled/one-sided) shows best edge -2c (GA), worst -8c (IA) — no NOTE (>=2c), no FLAG (>=5c), no arming. No fresh screen this run (Kalshi 429 hard stop, see H-053 note).
  2026-11-01 (day-2, convergence read 1 of 2): SENATEMN-26-D P(DEM) 91.0c — UNCHANGED from the Oct 31 baseline 91.0c, move +0.00pp toward the fundraising-implied ceiling (<=86c); converged false. The money signal (Flanagan $11.6M vs Tafoya $12.5M, DEM share 0.48) has not moved the price at all on day 1. Second and final read Nov 2; verdict Nov 3. Row in results/h55_mn_convergence.jsonl (new file).
  2026-11-01 (midday-1412): no convergence read today (reads Nov 1-2 per design; morning did read 1 of 2). T-003 screen note: the 2h watch's 14:15 PT pair screen (13 pairs, 11 quotable, 2 SKIP — Oct FOMC legs one-sided/settled) shows best edge -2c (GA/MN/CA), worst -5c — no NOTE (>=2c), no FLAG (>=5c), no arming. No fresh screen this run (citing the watch's screen per the Oct 31 practice).
  2026-11-01 (evening-2012): no convergence read today (reads Nov 1-2 per design; morning did read 1 of 2; final read Nov 2, verdict Nov 3). T-003 screen note: fresh screen this run (pmus_pairs.py, ~20:22 PT, 13 pairs, 11 quotable, 2 SKIP — Oct FOMC legs one-sided/settled) shows best edge -2c (GA/MN/NH/CA), worst -6c (IA) — no NOTE (>=2c), no FLAG (>=5c), no arming.
  2026-11-02 (day-3, convergence read 2 of 2, FINAL): SENATEMN-26-D P(DEM) 92.45c (bid 92.4 / ask 92.5) vs the Oct 31 baseline 91.0c — moved +1.45pp AWAY from the fundraising-implied ceiling (≤86c). Convergence FALSE on both reads (Nov 1: 91.0 unchanged; Nov 2: 92.45). Verdict lands Nov 3 (expected REJECT — the money signal has not moved the price at all in 48h). Row in results/h55_mn_convergence.jsonl.
  2026-11-02 (midday-1412): no convergence read today (final read landed this morning; verdict Nov 3). T-003 screen note: fresh screen this run (pmus_pairs.py, ~14:27 PT, 13 pairs, 11 quotable, 2 SKIP — Oct FOMC legs one-sided/settled) shows best edge -2c (GA/MN/NH/CA), worst -6c — no NOTE (>=2c), no FLAG (>=5c), no arming. Egress note: the CA tunnel was down at run start (systemd unit inactive, /etc/kalshi-egress/ gone after a VM replacement); egress_ensure.sh reinstalled it and the tunnel came up, and the screen then ran clean with no 429 — see learnings.md.
  2026-11-02 (evening-2012): no convergence read today (final read landed this morning; verdict Nov 3). T-003 screen note: fresh screen this run (pmus_pairs.py, ~20:20 PT, 13 pairs, 11 quotable, 2 SKIP — Oct FOMC legs one-sided/settled) shows best edge -2c (MN/NH/CA), worst -6c (OH) — no NOTE (>=2c), no FLAG (>=5c), no arming. Egress tunnel up at run start (SOCKS 127.0.0.1:11080 -> 34.102.110.135), no 429.
  2026-11-03 (evening-2012): H-055 verdict REJECTED this morning (see Verdict). T-003 screen note: fresh screen this run (pmus_pairs.py, ~20:30 PT, 13 pairs, only 5 quotable, 8 SKIP — Kalshi book one-sided: the called Senate race legs TX/IA/OH/GA/NH + CA Governor + both Oct FOMC legs, all halted/settled after the calls) shows best edge -1c (US Senate control, K 100/100 vs P 100/100), worst -4c (MI) — no NOTE (>=2c), no FLAG (>=5c), no arming. Egress tunnel up (egress_ensure.sh ran at run start), no 429.
- **Verdict:** REJECTED (2026-11-03) — the MN price did not move toward the fundraising-implied value on either convergence read: Nov 1 SENATEMN-26-D 91.0c, unchanged from the Oct 31 baseline; Nov 2 92.45c, +1.45pp AWAY from the ≤86c ceiling. The ≥20pp fundraising residual (DEM share 0.48 vs P(DEM) 0.91) persisted into the final 24 hours without moving the price at all. Fundraising share is not a win-probability input the race book prices — the Flash objection (fundraising != win prob; McGrath/Harrison; partisan gravity; stale/lumpy filings) stands, and the TX case in the same screen (Talarico's 6.5:1 money advantage priced at only 0.705) is the same story on the other side. The nominee-aware mapping fix itself was valuable (8 of 14 races misidentified by the top-fundraiser heuristic) and stays as S-020 method. Lesson in learnings.md.

---

### H-056 — NFL injury-news amplification: Kalshi NFL moneylines overreact to headline injuries (Flash winner #2, 2026-11-01)
- **Proposed:** 2026-11-01
- **Status:** REJECTED (2026-11-10 — both bars missed; see Verdict)
- **Market(s):** Kalshi NFL moneylines (Week 9–10, via clv_tracker.py snapshot) vs devigged multi-book consensus (Odds API, S-008)
- **Hypothesis:** Kalshi NFL moneylines misprice games with headline injury news in the 24h before kickoff — the market overweights the news, so the injured team's leg trades BELOW the sportsbook consensus and the opponent ABOVE it, by more than the clean-game noise.
- **Mechanism:** retail Kalshi flow reacts to headlines (ESPN injury alerts, IR placements) faster and harder than the sportsbook consensus, which prices the same news through injury-adjusted power ratings; the gap is a behavioral overreaction, not information.
- **Test:** daily on NFL game days Nov 1–9: snapshot Kalshi moneyline mids vs the devigged consensus for every game; split games into INJURY (a headline injury story for either team in the prior 24h, ESPN team feed, headline-only match) vs CLEAN. Metric: mean |dev| (Kalshi − consensus, in cents) on injury games vs clean games. Predicts injury mean |dev| ≥ 1.5c AND ≥ 1c above clean. REJECT if injury ≤ 0.5c or the injury−clean gap ≤ 0. Sample: ≥6 injury games and ≥10 clean games. Trade rule (amended per Flash): fade only on |dev| ≥ 3.5c (1c spread + ~1.7c taker fee at 50c), not the 1.5c test bar — the test bar is a detection threshold, not a trade threshold.
- **Counterparty:** retail Kalshi NFL flow trading headlines. **Why-it-survives:** the consensus is a multi-book average that already prices the injury; Kalshi's retail flow overweights the headline because it has no injury-adjusted model, and the gap persists until kickoff because the books don't arbitrage a 1–2c moneyline gap after fees. **Economics:** NFL moneylines are 1c spreads; a 3.5c+ dislocation at the $13.29 cap is ~$0.45/trade, with ~2 game days/week in the window.
- **Result:** 2026-11-09 (day-9, FINAL collection day): MNF BUF@MIN snapshot (clv_tracker.py, 1 credit, 28 legs; TB@CHI is NOT tonight — it kicked Sun Nov 8 17:23 PT, finalized, already counted in the Nov 8 panel as INJURY; the Nov 7 catalysts note mislabeled it as Monday — corrected in catalysts.md). BUF@MIN legs: MIN 38/39 (mid 38.5, dev -0.33), BUF 62/63 (mid 62.5, dev -0.67), 9 books. Classification INJURY (Vikings QB Kyler Murray OUT, Grade 2 hamstring, ruled out Thu Nov 5; Bills WR Joshua Palmer OUT). Panel FINAL: injury n=24 legs (11 games) mean |dev| 0.78c vs clean n=30 (16 games) 0.38c, gap 0.40c — BOTH bars missed (need injury >=1.5c AND gap >=1c); sample bars met. Direction: injured team below consensus in only 2.5/7 games. Classification in results/h56_injury_news_2026-11-09.json. Verdict Nov 10: REJECT per the bars.
  2026-11-08 (day-8, clv_tracker.py snapshot 16:51Z, 32 legs, 1 Odds credit): 12 games within 24h pre-kickoff (CIN@ATL kicked 2.3h before, in-play devs -4.19/+4.19 — excluded; BUF@MIN +32.4h — excluded). Injury games (6): NYJ@KC, LAR@WAS, NYG@PHI, DAL@IND, ARI@SEA, TB@CHI (Monangai ruled out Nov 8 per Rapoport; Stevenson ruled out in pregame warmup; Diaby ruled out Fri Nov 6). Injury mean |dev| 1.05c (12 legs), clean 0.24c (12 legs). Cumulative: injury n=22 mean 0.81c (10 games); clean n=30 mean 0.38c (16 games); gap 0.43c — still below both bars (injury >=1.5c AND gap >=1c). Direction: injured team below consensus only 2.5/6 games (DAL, SEA, CHI above consensus — opposite). Row in results/h56_injury_news_2026-11-08.json. Verdict Nov 10.
  2026-11-02 (day-2, fresh clv_tracker.py snapshot, 1 Odds API credit, 26 legs, 2026-11-02T16:54:52Z): only CHISEA kicks within 24h (MNF tonight); Week 10 games are 6 days out and outside the 24h injury window — NOT counted. CHISEA is INJURY (web-search verified 2026-11-02): SEA LT Charles Cross (ankle) ruled out Oct 31; SEA WR Rashid Shaheed (knee) ruled out Nov 2; SEA RB Zach Charbonnet returning after ACL rehab Nov 1; CHI RB Kyle Monangai (thumb/toe) out 4th straight game Nov 1; CHI TE Colston Loveland active after neck scare, Cole Kmet out for season. Devs: SEA -0.49c, CHI +0.49c -> injury mean |dev| 0.49c. Panel: injury n=8 legs mean 0.44c (was 0.42c, n=6) vs clean 0.51c (n=16, unchanged) — against the hypothesis. Headlines file: results/h56_injury_news_2026-11-02.json (only the 13 games in today's snapshot listed). Window to Nov 9, verdict by Nov 10.
  2026-11-03 (day-3, NULL — no NFL game day): the 2h watch's CLV snapshot (2026-11-03T01:20:31Z, 28 legs) covers CHISEA (already kicked) and Week 10 games Nov 8–9 (5+ days out) — no game kicks within 24h of the snapshot, so no injury/clean split can be scored today. Next window: TNF Nov 5. Panel unchanged (injury n=8, mean 0.44c vs clean 0.51c). Window to Nov 9, verdict by Nov 10.
  2026-11-04 (day-4, NULL — no NFL game day): no game kicks within 24h (TNF Nov 5 JAX@BAL is the next window; Week 10 slate Sun Nov 8). Panel unchanged (injury n=8, mean 0.44c vs clean 0.51c). Window to Nov 9, verdict by Nov 10.
  2026-11-05 (day-5, TNF JAX@BAL — results/h56_injury_news_2026-11-05.json; snapshot + 4-leg supplement in results/clv_snapshots.jsonl): INJURY (only game within 24h; Week 10 games Nov 8–9 out of window, not counted): Ravens down to their No. 3 QB (Lamar Jackson thumb surgery/IR Nov 2, Huntley turf toe out for season; Brissett stabilizing/QB trade stories Nov 4–5). Devs: JAX -0.80c, BAL +0.80c — direction matches the hypothesis (injured BAL below consensus, JAX above) but magnitude is only 0.80c (n=2 legs). Panel: injury n=10 mean |dev| 0.51c vs clean n=16 mean 0.51c — DEAD EVEN, still against the hypothesis (prior panel n=8 0.44c vs 0.51c; today's 2 legs at 0.80c lift injury to 0.51c). TOOLING BUG FLAGGED: clv_tracker.py's kalshi_legs() silently dropped JAX@BAL and LAR@WSH from the snapshot (Kalshi codes Jacksonville JAC / Washington WAS, missing from the TEAMS dict — same team-code-variant class as the AZ/ARI lesson); the read was salvaged with a manual 4-leg supplement (1 extra Odds credit; quota 472 remaining). Every future snapshot will miss those two teams' games until the mapping is fixed (add JAC/WAS or match on yes_sub_title) — fix + Argon review needed, deadline Nov 8. Window to Nov 9, verdict by Nov 10.
  2026-11-06 (day-6, NULL — no NFL game day): no game kicks within 24h (TNF JAX@BAL Nov 5 played; earliest kick Sun Nov 8 14:30 UTC CIN@ATL, 45.5h out — verified via Odds API /events, free). Panel unchanged (injury n=10 mean 0.51c vs clean n=16 0.51c — DEAD EVEN). Next window: Week 10 slate Sun Nov 8. Window to Nov 9, verdict by Nov 10.
  2026-11-07 (day-7, Week 10 slate — clv_tracker.py snapshot, 1 Odds API credit, 30 legs; JAC/WAS alias fix VERIFIED live — LAR@WAS and WAS@NYG now included): strict 24h-from-snapshot rule (Nov 2 precedent): only CIN@ATL (14:30Z Nov 8, 21.4h out) counts today — 2 clean legs (|dev| 0.11 each). The 18:00Z Sunday games are 24.9h out (54 min outside the window); 21:05/21:25Z ~28h out. 11 games DEFERRED to the Nov 8 morning read (08:46 PT = 16:46Z, 1.2h before the 18:00Z kickoffs) — injury classification pre-researched today and saved in results/h56_injury_news_2026-11-07.json: 5 INJURY (NYJ@KC — Garrett Wilson out; LAR@WAS — Ferguson/Burks/Brown out, Myles Garrett returning; NYG@PHI — DeVonta Smith out, Skattebo doubtful; DAL@IND — Pickens/Ferguson questionable, Turpin/Lawrence out; ARI@SEA — Quenton Nelson knee surgery, caveat: the story says SEA's Week 10 opponent is LV but the slate is ARI@SEA) and 6 CLEAN (DET@MIA, DEN@CAR, CLE@NO, LV@SF, HOU@LAC, GB@NE). Panel: injury n=10 legs (4 games: LACLAR, NEMIA, CHISEA, JAX@BAL) mean 0.51c vs clean n=18 mean 0.47c, gap 0.04c — still against. Sample bar needs ≥6 injury GAMES — the Nov 8 read adds 5 deferred injury games (panel to 9), which clears it. TB@CHI (Nov 9 01:20Z, 32h), BUF@MIN (Nov 10), WAS@NYG (Nov 13) excluded as outside 24h. Window to Nov 9, verdict by Nov 10.
- **Verdict:** REJECTED (2026-11-10) — final panel injury n=24 legs (11 games) mean |dev| 0.78c vs clean n=30 (16 games) 0.38c, gap 0.40c — BOTH bars missed (need injury ≥1.5c AND gap ≥1c); sample bars met. The injured team sat below consensus in only 2.5/7 games — no systematic overreaction direction. Kalshi NFL moneylines track the sportsbook consensus within ~0.8c even on headline-injury games; the headline does not move the Kalshi book beyond clean-game noise. The clv_tracker.py JAC/WAS alias fix (verified live Nov 7) and the 24h-window discipline are the durable tooling wins. Lesson in learnings.md.

---

### H-057 — PMUS House control vs seats: Kalshi-localized inconsistency or shared view? (Flash winner #1, 2026-11-01; validation-track)
- **Proposed:** 2026-11-01
- **Status:** INCONCLUSIVE (2026-11-03 — morning panel mean +1.37c between bars; PMUS dev unstable intraday; see Verdict)
- **Market(s):** PMUS House control (House D/R) and House seats thresholds (gte215/gte220); Kalshi CONTROLH-2026-D and House seats buckets (H-042)
- **Hypothesis:** the PMUS House seats thresholds imply a P(R ≥ 218) that is inconsistent with PMUS's own House control price — and the same inconsistency, if present on Kalshi (H-042), is a Kalshi-localized mispricing rather than a shared view.
- **Mechanism:** nobody cross-checks a venue's own control price against its own seats ladder; the seats ladder is thin and the control leg is deep, so the two can drift apart without anyone arbitraging the identity P(R ≥ 218) = 1 − P(D control) (modulo the R=217 tie, which the 215/220 interpolation brackets).
- **Test:** daily Nov 1–3: PMUS House D mid (control) and seats thresholds gte215/gte220 mids; interpolate P(R ≥ 218) = gte220 + (3/5)×(gte215 − gte220) (uniform interpolation across 215–220, stated assumption); dev = P(R ≥ 218) − (100 − P(D control)). Bar: |dev| ≤ 1c → Kalshi-localized (H-042's dev is the anomaly); |dev| ≥ 2c same direction as H-042 → shared view (both venues agree, no Kalshi-localized edge). Sample: 3 daily reads. Validation-track only — no trade.
- **Counterparty:** n/a (validation-track). **Why-it-survives:** the identity is exact only under the uniform interpolation assumption; the test's value is adjudicating H-042's +6.8c dev, not trading it. **Economics:** n/a (validation-track).
- **Result:** 2026-11-01 (day-1): PMUS House D 94/94 -> mid 94.0c; thresholds gte215 mid 8.5c, gte220 mid 6.0c (2c spread). P(R ≥ 218) = 6.0 + (3/5)×(8.5 − 6.0) = 7.5c; P(R ≤ 217) = 92.5c; dev = +1.5c — between the ≤1c Kalshi-localized bar and the ≥2c shared-view bar. Row in results/h57_pmus_house_consistency.jsonl (new file).
  2026-11-01 (midday-1412, midday observation): PMUS House D 94/94 -> mid 94.0c; thresholds gte215 mid 6.5c, gte220 mid 5.5c (1c spreads). P(R ≥ 218) = 5.5 + (3/5)×(6.5 − 5.5) = 6.1c; P(R ≤ 217) = 93.9c; dev = +0.1c — now INSIDE the ≤1c Kalshi-localized bar (morning +1.5c was between the bars). PMUS's own control-vs-seats is consistent at midday while Kalshi's H-042 dev sits at +6.3c — the inconsistency is Kalshi-localized on this read. Midday is a separate run-tagged observation; verdict Nov 3. Row in results/h57_pmus_house_consistency.jsonl (run=midday-1412).
  2026-11-01 (evening-2012, evening observation): PMUS House D 94/94 -> mid 94.0c; thresholds gte215 mid 6.5c, gte220 mid 5.5c (unchanged from midday). P(R ≥ 218) = 5.5 + (3/5)×(6.5 − 5.5) = 6.1c; P(R ≤ 217) = 93.9c; dev = +0.1c — inside the ≤1c Kalshi-localized bar for the second straight read. PMUS's own control-vs-seats is consistent while Kalshi's H-042 dev sits at +5.6c — the inconsistency is Kalshi-localized on this read. Evening is a separate run-tagged observation; verdict Nov 3. Row in results/h57_pmus_house_consistency.jsonl (run=evening-2012).
  2026-11-02 (day-2): PMUS House D 95/95 -> mid 95.0c; thresholds gte215 mid 8.5c, gte220 mid 4.5c. P(R ≥ 218) = 4.5 + (3/5)×(8.5 − 4.5) = 6.9c; P(R ≤ 217) = 93.1c; dev = +1.9c — between the ≤1c Kalshi-localized bar and the ≥2c shared-view bar. Morning panel: day-1 +1.5, day-2 +1.9, mean 1.7c. Verdict Nov 3. Row in results/h57_pmus_house_consistency.jsonl.
  2026-11-02 (midday-1412, midday observation): PMUS House D 94/94 -> mid 94.0c; thresholds gte215 mid 10.5c (10/11), gte220 mid 6.5c (6/7) — both 1c spreads, no second pull needed. P(R ≥ 218) = 6.5 + (3/5)×(10.5 − 6.5) = 8.9c; P(R ≤ 217) = 91.1c; dev = +2.9c — the FIRST read above the ≥2c shared-view bar (morning panel mean 1.7c still between bars). Both legs moved: seats-implied R≥218 rose 2.0c (6.9 -> 8.9) while control-implied R rose 1.0c (5.0 -> 6.0). Midday is a separate run-tagged observation; the verdict lands Nov 3 on the morning panel. Row in results/h57_pmus_house_consistency.jsonl (run=midday-1412).
  2026-11-02 (evening-2012, evening observation): PMUS House D 94/94 -> mid 94.0c; thresholds gte215 mid 11.0c (10/12, 2c spread), gte220 mid 6.5c (6/7). P(R ≥ 218) = 6.5 + (3/5)×(11.0 − 6.5) = 9.2c; P(R ≤ 217) = 90.8c; dev = +3.2c — the SECOND straight read above the ≥2c shared-view bar (midday +2.9c, evening +3.2c). Seats-implied R≥218 rose 0.3c (8.9 -> 9.2) while control-implied R held at 6.0c. Evening is a separate run-tagged observation; the verdict lands Nov 3 on the morning panel (day-1 +1.5, day-2 +1.9, mean 1.7c, still between the bars). Row in results/h57_pmus_house_consistency.jsonl (run=evening-2012).
  2026-11-03 (day-3, morning read): PMUS House D 94/94 -> mid 94.0c; thresholds gte215 mid 7.5c (7/8), gte220 mid 5.5c (5/6). P(R ≥ 218) = 5.5 + (3/5)×(7.5 − 5.5) = 6.7c; P(R ≤ 217) = 93.3c; dev = +0.7c — inside the ≤1c Kalshi-localized bar. Morning panel FINAL: day-1 +1.5, day-2 +1.9, day-3 +0.7, mean +1.37c — between the bars. Row in results/h57_pmus_house_consistency.jsonl. Verdict below.
- **Verdict:** INCONCLUSIVE (2026-11-03) — the morning panel mean is +1.37c (n=3), between the ≤1c Kalshi-localized bar and the ≥2c shared-view bar, so it adjudicates H-042 neither way on its own test. The intraday reads make it worse, not better: PMUS's own dev wandered from +0.1c (Nov 1 midday/evening) to +3.2c (Nov 2 evening) within 36 hours, spanning both bars — PMUS's control-vs-seats consistency is itself unstable intraday, so a 3-morning panel cannot separate "Kalshi-localized" from "shared view" with the bars as written. H-042's +4.08c Kalshi dev stands as the anomaly, but H-057 cannot say whether it is Kalshi-localized: the test's bars assumed a stable PMUS dev, and PMUS's dev is not stable. Lesson in learnings.md.

---

### H-058 — CPI headline-core wedge vs energy news (Flash winner #1, 2026-11-02; validation-track)
- **Proposed:** 2026-11-02
- **Status:** REJECTED (2026-11-10 — wedge glued throughout; see Verdict)
- **Market(s):** KXCPI-26OCT (headline ladder) / KXCPICORE-26OCT (core ladder); Cleveland Fed nowcast (S-015)
- **Hypothesis:** the ladder-implied headline-core wedge (headline mu − core mu) breaks from the nowcast wedge (0.2421% − 0.2114% = 0.0307pp) by ≥0.05pp persisting 3+ days, daily Nov 2–9.
- **Mechanism:** makers quote the headline and core ladders off the same nowcast vintage; gasoline moves headline only. If the wedge doesn't move when gasoline news lands, one ladder is stale. Flash triage 2026-11-02 ranked this #1: "zero-cost validation check on automated maker co-integration that lays the groundwork for high-conviction relative-value pair trades." Flash red-team carried as falsification pressure: makers likely quote both ladders via correlated pricing kernels, so a ≥0.05pp divergence persisting 3+ days is structurally unlikely unless energy reverses within that window — the test's bar is deliberately hard. (Different cut from H-045's headline leg and H-052's core leg: this is the RELATION between the two ladders, not either leg vs its nowcast.)
- **Test:** anchor the Oct CPI print Nov 10. Daily ~9am PT Nov 2–9: wedge_ladder = headline mu (H-045 fit) − core mu (H-052 fit); wedge_nowcast = 0.0307pp (frozen October values, verified live Nov 2). On EIA gasoline-release days (Wednesdays) check the wedge move vs the gasoline move. Metric: dev = wedge_ladder − wedge_nowcast. Predicts |dev| ≥ 0.05pp persisting 3+ days → CONFIRM as a real divergence. REJECT if |dev| ≤ 0.02pp throughout (glued). Sample: 7 daily reads. Free (piggybacks H-045/H-052 reads).
- **Counterparty:** n/a (validation-track). **Why-it-survives:** nobody wires the wedge; the two ladders have separate maker sets. **Economics:** n/a (validation-track; its value is as the model-validation leg for H-045/H-052 — if the wedge breaks on energy news, one ladder is mispriced and the pair becomes a trade).
- **Result:** 2026-11-09 (day-8, FINAL collection day): from the H-045/H-052 fits — headline mu 0.21%, core mu 0.18% -> wedge_ladder 0.03pp vs wedge_nowcast 0.0307pp -> dev -0.0007pp — glued for the 6th of 7 scored reads (the Nov 6 +0.0093pp was fit noise, as flagged; Nov 8 was NULL, H-052 thin). Panel FINAL n=7, mean +0.0007pp; |dev| <=0.02pp on ALL 7 reads. Row in results/h58_cpi_wedge.jsonl. Verdict Nov 10: REJECT per the bar (glued throughout).
  2026-11-08 (day-7): NULL — needs both H-045+H-052 fits; H-052 NULL today (3/11 two-sided). Panel stays 6 reads, devs -0.0007pp except Nov 6 +0.0093pp; all inside the <=0.02pp reject band — trending REJECT (glued). Window to Nov 9, verdict Nov 10.
  2026-11-03 (day-2, from the H-045/H-052 fits): headline mu 0.22%, core mu 0.19% -> wedge_ladder 0.03pp vs wedge_nowcast 0.0307pp -> dev -0.0007pp — glued again, identical to day 1. Neither ladder's mu has moved in two days (headline 0.22% / core 0.19% on every read Oct 31–Nov 3). The wedge test needs an energy trigger to move: the Nov 4 EIA release read (H-061's sibling direction, S-037 proposed today) is the next adjudicator. Row in results/h58_cpi_wedge.jsonl. Window to Nov 9, verdict Nov 10.
  2026-11-04 (day-3, from the H-045/H-052 fits): headline mu 0.22%, core mu 0.19% -> wedge_ladder 0.03pp vs wedge_nowcast 0.0307pp -> dev -0.0007pp — glued for the third straight day. S-037 day-1 (results/s37_eia_first.json): retail gasoline fell -2.6% w/w ($4.405 -> $4.29, week ending Nov 2, Monday release) — a real energy move — and the wedge did NOT respond; the headline mu has now been frozen at 0.22% for 8 days. The Nov 4 WPSR gasoline-stocks release has not landed in the EIA API yet (latest period still Oct 23) — re-check Nov 5. First S-037 observation: the wedge is co-integrated to a frozen nowcast vintage, not stale to energy news. Row in results/h58_cpi_wedge.jsonl. Window to Nov 9, verdict Nov 10.
  2026-11-05 (day-4, from the H-045/H-052 fits): headline mu 0.21%, core mu 0.18% -> wedge_ladder 0.03pp vs wedge_nowcast 0.0307pp -> dev -0.0007pp — glued for the fourth straight day; both mus moved down 1bp together, so the wedge didn't budge. S-037 day-2: the Nov 4 WPSR gasoline-stocks release has landed (week ending Oct 30: 208,958 MBBL vs 209,180 Oct 23, a 222 MBBL draw) and the wedge STILL did not respond — the co-integration to a frozen nowcast vintage holds through a second energy observation. Row in results/h58_cpi_wedge.jsonl. Window to Nov 9, verdict Nov 10.
  2026-11-06 (day-5, from the H-045/H-052 fits): headline mu 0.22%, core mu 0.18% -> wedge_ladder 0.04pp vs wedge_nowcast 0.0307pp -> dev +0.0093pp — the FIRST positive wedge dev in the series (Nov 2–5 all -0.0007pp). The widening comes entirely from the headline mu ticking up one grid step (0.21→0.22) while core held at 0.18 — fit noise on a 4-leg fit, not an energy move. Still |dev| ≤0.02pp on all 5 reads, so the reject bar (glued throughout) still holds; the 4-day -0.0007 streak is broken but the wedge has not diverged. Row in results/h58_cpi_wedge.jsonl. Window to Nov 9, verdict Nov 10.
  2026-11-07 (day-6, from the H-045/H-052 fits): headline mu 0.22%, core mu 0.19% -> wedge_ladder 0.03pp vs wedge_nowcast 0.0307pp -> dev -0.0007pp — glued again (the 6th read at -0.0007pp; Nov 6's +0.0093pp was fit noise, as flagged). The wedge has never left the ≤0.02pp reject band in 6 reads. S-037 day-3: no new EIA release today (next retail-gasoline release Nov 9; next WPSR Nov 11) — the Nov 10 CPI print is the next energy-adjacent adjudicator. Row in results/h58_cpi_wedge.jsonl. Window to Nov 9, verdict Nov 10.
- **Verdict:** REJECTED (2026-11-10) — final panel n=7, mean +0.0007pp; |dev| ≤0.02pp on ALL 7 reads — the wedge is glued to the nowcast wedge throughout, including through two real energy moves (retail gasoline −2.6% w/w Nov 4; WPSR 222 MBBL draw Nov 4). The headline and core ladders are co-integrated to the same frozen nowcast vintage; neither ladder is stale to energy news. The validation finding stands: the two ladders move as one, so a relative-value pair on the wedge has no signal — and H-045/H-052's between-bars closes are consistent with this (both ladders frozen together). Lesson in learnings.md.

---

### H-059 — Post-election seats + control convergence speed (Flash winner #2, 2026-11-02; validation-track)
- **Proposed:** 2026-11-02
- **Status:** INCONCLUSIVE (2026-11-06 — panel between bars; no laggard, no clean no-lag read; see Verdict) (window Nov 3–5, owner kalshi-hypothesis-daily 14:12/20:12 PT cycles Nov 3 + morning runs Nov 4–5 — first read LANDED Nov 3 20:12 PT, confirmation satisfied; Flash-triage winner #2, 2026-11-02, ranked 2nd)
- **Market(s):** Kalshi CONTROLH-2026-D / KXRHOUSESEATS-27 vs PMUS House control / House seats thresholds (gte215/gte220)
- **Hypothesis:** after the Nov 3 election is called, one venue's seats/control books converge to the called outcome measurably slower than the other's.
- **Mechanism:** PMUS's rebate-backed book should reprice to a called result faster than Kalshi's retail book. Flash red-team carried as falsification pressure: fast money reprices called races in seconds/minutes, so a ~6-hour snapshot cadence will mostly show both venues at 100/0 — a visible lag on this cadence would have to be settlement-rule or caching, not latency. Reads owned by this job's 3x/day cycles (08:46/14:12/20:12 PT Nov 3) + Nov 4–5 morning runs — the H-047 ownership failure is fixed by naming this job's cycles as owner upfront. (Different cut from H-047's decision-day December-leg speed test: this is seats+control convergence on election night, not a single back-month leg.)
- **Test:** anchor the Nov 3 midterms. At each read Nov 3 20:12 PT, Nov 4 08:46/14:12/20:12, Nov 5 08:46: Kalshi-implied P(R≥218) and PMUS-implied P(R≥218) vs the called outcome (100 if D House called, 0 if R; same for Senate control). Metric: dev = venue-implied P(R≥218) − called outcome (0 or 100). Predicts one venue's dev stays ≥2c while the other's is ≤0.5c at the same read → laggard identified. Both ≤0.5c by Nov 4 20:12 → no lag. INCONCLUSIVE if the House isn't called by Nov 5. Hard window Nov 3–5, verdict Nov 6. Sample: 5 reads × 2 venues. Free.
- **Counterparty:** n/a (validation-track). **Why-it-survives:** n/a — measures repricing speed; value is adjudicating whether Kalshi's seats/control books lag PMUS after a called result (bears on T-001/T-002 execution timing). **Economics:** n/a (validation-track).
- **Result:** —
  2026-11-03 (morning): window opens tonight — first read at the 20:12 PT cycle today (owner: this job's 20:12 cycle; confirmation due Nov 3 20:12 PT). Kalshi CONTROLH-2026-D mid 93.55c and PMUS House D 94.0c at the 08:02 PT snapshot (both venues' control books already near the called outcome hours before polls close — the convergence question is about the seats books, which move after the call). No read attempted this run; the 20:12 cycle owns it.
  2026-11-03 (midday-1412): no read due — first read still owned by the 20:12 PT cycle today (confirmation due Nov 3 20:12 PT). T-003 screen this run (separate item): all 11 quotable pairs edge -2c to -6c, no NOTE >=2c, no FLAG >=5c; the 2 FOMC Oct pairs skipped (Kalshi book one-sided, October books settled). No pair graduation.
  2026-11-03 (evening-2012, FIRST READ — confirmation due 20:12 PT: LANDED, H-059 advances QUEUED -> TESTING): Kalshi-implied P(R≥218) = 1.95c (direct sum of snapshot House buckets ≥218: 218-222 0.45 + 223-227 0.6 + 228-232 0.45 + 233-237 0.2 + above-237 0.25; complement check 100 − Σ≤217 = 1.55c, brackets 1.55–1.95c); PMUS-implied P(R≥218) = 1.1c (gte215 1.5 / gte220 0.5, uniform interpolation). Called outcome: House NOT called by AP as of 20:12 PT — NBC News (10:08pm ET), CNBC Election Desk and MS NOW project Democrats win the House (~244 seats per NBC), so the provisional outcome is 0 for P(R≥218): provisional devs Kalshi +1.95c, PMUS +1.1c — BOTH under the ≥2c laggard bar, no laggard identified at this read; both venues have converged to the projected outcome. PMUS control books have effectively settled (House D 100/100, Senate D 100/100 on the gateway BBO); Kalshi CONTROLH-2026-D 99.65c, CONTROLS-2026-D 99.35c in the 20:13 PT snapshot. Final scoring against the AP call on the Nov 4 reads. Row in results/h59_convergence.jsonl (new file).
  2026-11-04 (morning-0846, read #2 of 5): Kalshi-implied P(R≥218) ~0c (all five ≥218 buckets bid-less with 0.1c asks in the 08:02 PT snapshot; 215 bucket mid 0.15c); PMUS-implied P(R≥218) = 1.1c (gte215 mid 1.5c, gte220 mid 0.5c — unchanged from Nov 3 evening); PredictIt-implied P(R≥218) ~0.05c (third venue, S-027 second consumption: House R-seats market id 7589, '192 or fewer' last 0.99, every ≥218 bucket last 0.01). Called outcome 0: AP called the House for Democrats ~1:28am ET Nov 4 (222 called, 41 leading) and the Senate for Democrats overnight. Devs: Kalshi ~0.0c, PMUS +1.1c, PredictIt ~+0.05c — no venue ≥2c, so no laggard at this read; PMUS sits above the ≤0.5c both-converged bar but below the ≥2c laggard bar. PMUS control legs return no BBO (settled/closed). Next reads Nov 4 14:12/20:12, Nov 5 08:46; verdict Nov 6. Row in results/h59_convergence.jsonl.
  2026-11-05 (morning-0846, read #3 of 5 — FINAL read, window closes today): Kalshi-implied P(R≥218) ~0c (all five ≥218 buckets bid-less with 0.1c asks in the 08:02 PT snapshot, same as read #2; 215 bucket now bid-less too, was 0.15c mid; complement 100 − (99.05+0.4) = 0.55c, all estimates <0.6c); PMUS NULL — both thresholds (gte215/gte220) return no BBO, markets settled/closed after the call, recorded null with reason not 0.0; PredictIt-implied P(R≥218) 0.05c (market 7589 still Open; all five ≥218 buckets last 0.01, unchanged from read #2). Called outcome 0 (AP called House for D ~1:28am ET Nov 4). Devs: Kalshi 0.0, PMUS null, PredictIt 0.05 — no venue ≥2c, no laggard. PMUS drops out of the panel from here on (settled). Verdict Nov 6 on the 3-read panel (read #1: Kalshi +1.95, PMUS +1.1; read #2: Kalshi 0.0, PMUS +1.1, PredictIt +0.05; read #3: Kalshi 0.0, PMUS null, PredictIt +0.05 — no read ever produced a ≥2c laggard). Row in results/h59_convergence.jsonl.
  2026-11-06 (VERDICT — window Nov 3–5 closed; panel from the 3 reads that landed): no read ever produced a ≥2c laggard (max dev +1.95c, read #1), so the lag prediction fails; but the no-lag bar (both ≤0.5c by Nov 4 20:12) also fails — PMUS sat at +1.1c on both quotable post-call reads. The +1.1c is a near-zero-threshold interpolation artifact (gte215 1.5 / gte220 0.5), not a live price lag: PMUS's control books had already settled to 100/0 by Nov 3 evening. Both venues converged to the called outcome (AP: House D ~1:28am ET Nov 4) within ~1–2c within hours of the call. The Nov 4 14:12/20:12 reads never landed (no ledger rows), so the panel is 3 reads, not the planned 5.
- **Verdict:** INCONCLUSIVE (2026-11-06) — the panel falls between the test's bars: no venue ever reached the ≥2c laggard bar (max dev +1.95c), and the no-lag bar (both ≤0.5c by Nov 4 20:12) was never cleanly observed (PMUS +1.1c on both quotable post-call reads, then settled). The +1.1c PMUS residual is a near-zero-threshold interpolation artifact, not a live lag — both venues converged to the called outcome within ~1–2c within hours of the call, so the 6-hour cadence could not separate a minutes-scale lag from a settled residual. Not a market finding about repricing speed; the learnings entry carries the live-quote-gate fix for the next convergence test.

---

### H-060 — Weather ladder width, second-model check: GFS ensemble vs ICON (validation-track)
- **Proposed:** 2026-11-03
- **Status:** CONFIRMED (2026-11-07 — Nov 6 LAX metric 1.17°F clears the ≥1.0°F bar; see Verdict) (validation-track, hard window: collection to Nov 6, 2026, verdict Nov 7, 2026; does not count toward trade-track WIP cap) — Flash-triage winner #1, 2026-11-03, ranked 1st, 29/35
- **Market(s):** KXHIGHNY / KXHIGHCHI / KXHIGHLAX (daily high-temperature ladders); Open-Meteo ensemble API, models=gfs_seamless (30 members) vs icon_seamless (39 members, S-028)
- **Hypothesis:** the ladder-vs-ensemble width gap is model-dependent — the GFS-ensemble sigma differs from the ICON-ensemble sigma by ≥1.0°F on at least one city-day, so H-044's REJECT (mean +0.22°F vs ICON) cannot be read as model-robust.
- **Mechanism:** H-044's verdict rests on ONE ensemble model (DWD ICON). ICON and GFS are different physics with different dispersion; if the benchmark itself moves ~1°F between models, a sub-1°F ladder-vs-ICON gap is model noise, not a market finding. Flash red-team carried as falsification pressure: Kalshi makers use MOS-corrected proprietary blends, not raw NWP output — a raw-GFS-vs-ladder gap may show the ladder is tighter/smarter than raw ensembles, which would CONFIRM the width framework is dead rather than reopen it.
- **Test:** daily Nov 4–6: ladder-implied sigma (same H-044 construction: normal-CDF fit to the two-sided legs + tail points, straddle-fraction rule) vs GFS ensemble sigma (30 members, settlement stations) and vs ICON sigma (same forecast vintage). Metric: |GFS-vs-ladder diff − ICON-vs-ladder diff| per city-day. Predicts ≥1.0°F on ≥1 city-day → the H-044 reject is model-sensitive (validation CONFIRMS the sensitivity). If the two models' diffs agree within 0.3°F on ≥4 of 6 city-days → the H-044 reject is model-robust (validation REJECTS the sensitivity claim). Sample: 6 city-days. Free (Open-Meteo keyless).
- **Counterparty:** n/a (validation-track). **Why-it-survives:** the H-044 Flash flag is explicit in the ledger and nobody has run the second model; it adjudicates whether the width verdict is model-robust. **Economics:** n/a (validation-track).
- **Result:** 2026-11-03 (day-0, first read — model-vs-model for the Nov 4 forecast vintage, no ladder legs yet): ICON sigmas NYC 1.47 / CHI 1.01 / LAX 1.03°F (39 members, results/s28_ensemble_nov03.json) vs GFS sigmas NYC 0.49 / CHI 0.96 / LAX 0.55°F (30 members, results/s28_gfs_ensemble_nov03.json). |ICON − GFS| = NYC 0.98°F, CHI 0.05°F, LAX 0.48°F. The NYC model disagreement alone is ~1°F — the same order as H-044's ≥1.0°F bar — before any ladder read lands. First ladder-vs-both-models read Nov 4 (this cron). Window to Nov 6, verdict Nov 7.
  2026-11-04 (day-1, NULL — thin book): the h4 read gate-failed/aborted in all three cities (NYC/LAX 3 two-sided legs each; CHI aborted on a one-sided-live B69.5 leg) — no ladder sigma is computable today, so no ladder-vs-both-models read lands. The Nov 3 model-vs-model read stands (NYC |ICON-GFS| 0.98°F). Window to Nov 6, verdict Nov 7.
  2026-11-05 (day-2, results/h60_gfs_icon.jsonl): LAX only computable — ladder sigma 1.25°F (mu 77.95, SSE 0.0001; h4 mean 78.04, construction check passes) vs ICON sigma 1.28 (diff -0.03) vs GFS sigma 0.38 (diff +0.87); model disagreement |ICON-GFS| = 0.90°F; metric |gfs_diff - icon_diff| = 0.90°F — below the ≥1.0°F predict bar but far above the 0.3°F model-robustness bar. NYC/CHI NULL (thin book: 3 and 2 two-sided legs; h4 gate failed). Panel: 1 computable city-day of 6 so far; window closes Nov 6, verdict Nov 7. Ensembles saved to results/s28_ensemble_nov05.json (ICON) and results/s28_gfs_ensemble_nov05.json (GFS).
  2026-11-06 (day-3, LAST collection day, results/h60_gfs_icon.jsonl): LAX only computable — ladder sigma 1.26°F (mu 82.13, SSE 0.0001; h4 mean 82.12, construction check passes) vs ICON sigma 1.42 (diff -0.16) vs GFS sigma 0.25 (diff +1.01); model disagreement |ICON-GFS| = 1.17°F; metric |gfs_diff - icon_diff| = 1.17°F — ABOVE the ≥1.0°F predict bar, the first city-day to clear it (Nov 5 was 0.90). NYC/CHI NULL (thin book: 2 and 3 two-sided legs; h4 gate failed). Panel: 2 computable city-days of 6 (Nov 5 LAX 0.90, Nov 6 LAX 1.17); the model-robustness bar (diffs agree within 0.3°F on ≥4 of 6) is unreachable at n=2. DESIGN NOTE for the verdict: the metric is algebraically |ICON − GFS| (the ladder cancels: gfs_diff − icon_diff = ICON − GFS), so the test as written measures model disagreement, not ladder-vs-model sensitivity — the 1.17°F is driven by GFS being far tighter than ICON on LAX today (0.25 vs 1.42), not by the ladder. Ensembles saved to results/s28_ensemble_nov06.json (ICON) and results/s28_gfs_ensemble_nov06.json (GFS). Window closed Nov 6, verdict Nov 7.
- **Verdict:** CONFIRMED (2026-11-07) — the Nov 6 LAX metric (1.17°F) clears the ≥1.0°F predict bar on ≥1 city-day, so the H-044 reject is model-sensitive by the test's literal bar. The confirmation is narrow and carries two caveats that the verdict bar itself records: (1) n=2 computable city-days of 6 — NYC/CHI never produced a ladder sigma (thin book: 2–3 two-sided legs on every read), so the panel is LAX-only; (2) the metric collapses algebraically to |ICON − GFS|, so what confirmed is that the two ensemble models disagree by >1°F on LAX, not that the ladder is sensitive to the model choice — the ladder cancels out of the metric entirely. The honest reading: H-044's width verdict (mean +0.22°F vs ICON) cannot be read as model-robust, because the benchmark itself moves ~1°F between GFS and ICON on the same city-day. A rerun needs a metric that does NOT cancel the ladder (e.g. ladder-vs-GFS diff vs ladder-vs-ICON diff as separate series, or a fixed-ladder sigma against both models) and a thicker book (LAX-only is a selection effect: only the city whose book is thick enough to fit a sigma ever enters the panel). Lesson in learnings.md.

---

### H-061 — Election-night Senate race-leg repricing lag (Flash winner #2, 2026-11-03)
- **Proposed:** 2026-11-03
- **Status:** INCONCLUSIVE (2026-11-05 — window closed, both reads NULL; see Verdict)
- **Market(s):** Kalshi Senate race markets SENATE<ST>-26-D/R (14 competitive races); AP/Decision Desk HQ calls as the called-outcome source
- **Hypothesis:** after a Senate race is called tonight, its Kalshi race leg still sits ≥5c off the called outcome at the 20:12 PT read while the control leg is already within 1c — a race-leg repricing lag.
- **Mechanism:** race legs are thinner than the control leg and get less quoting attention; the call propagates to control first (H-059 covers seats+control convergence; this is the 14 competitive RACE legs). Flash red-team carried as falsification pressure: latency arbitrageurs sweep marketable orders within milliseconds of a call, so a leg sitting ≥5c off at 20:12 either already had its liquidity swept (missed fill) or is not definitively resolved (recount/pause risk) — a fill at the lag price is adverse selection until proven otherwise. The test measures the lag; execution needs the maker route or a same-second read.
- **Test:** anchor the Nov 3 midterms. At the Nov 3 20:12 PT read (owner: this job's 20:12 cycle) and the Nov 4 08:46 PT read: for each called race, race-leg mid vs the called outcome (100 if the leg's party won, 0 if lost); control-leg dev at the same read. Metric: max |race dev| across called races. Predicts ≥1 race leg ≥5c off while control ≤1c → CONFIRM. All called race legs ≤1c → REJECT. INCONCLUSIVE if no race is called by Nov 4 08:46. Hard window Nov 3–4, verdict Nov 5. Sample: 14 competitive races. Free.
- **Counterparty:** thin race-book makers + retail flow. **Why-it-survives:** race legs are quoted by fewer makers and the call-to-race-leg repricing path is unwired in the lab. **Economics:** race legs ~30-70c, 1c spreads, 1-2c fees; a 5c+ lag at the probationary cap (~$6.50 max loss) is ~$0.30–0.50/trade.
- **Trade shape:** leg SENATE<ST>-26-D/R (whichever called race lags), side BUY the called winner's leg if it sits ≥5c below 100 (or SELL the loser's leg), spread 1c, fee 1-2c, size at probationary cap, route marketable via CA egress (Economics category). Contingent on the 20:12 read showing the lag AND the quote still being hittable (a swept book voids the trade even if the test confirms).
- **Result:** —
  2026-11-03 (midday-1412): no read due — first read owned by the 20:12 PT cycle today (confirmation due Nov 3 20:12 PT). The 20:12 cycle owns the race-leg vs called-outcome read; this run attempted no H-061 read.
  2026-11-03 (evening-2012, FIRST READ — confirmation due 20:12 PT: LANDED, H-061 advances QUEUED -> TESTING): AP-called competitive races (senate_model.COMPETITIVE): CO (Hickenlooper D), FL (Moody R), GA (Ossoff D), NC (Cooper D), NH (Pappas D), NM (Luján D), TX (Talarico D), VA (Warner D), OH (Brown D). Not called: AK, ME, MN, IA, MI. BUT the metric is UNCOMPUTABLE at this read: all 9 called race D-legs return EMPTY order books on Kalshi (no YES bid, no NO bid — verified independently on the public API for SENATETX-26-D, whose market close_time is 2026-11-04T04:05:16Z = 20:05 PT, ~7 min before the read) — the race books close once the race is called, so no race-leg mid exists to compare against the called outcome at the 20:12 cadence. max |race dev| is NULL, not 0.0. Senate control NOT called by AP or any network (DDHQ live model favors D 69.2% at 8:45pm ET); CONTROLS-2026-D mid 99.35c in the 20:13 PT snapshot — the market prices D Senate control at ~99c. DESIGN RISK FLAGGED: if books close on call, the Nov 4 08:46 read can only score races called close to that read with the book still live; otherwise H-061 closes INCONCLUSIVE (no observable lag at this cadence — the Flash red-team's swept-book point in the extreme). SC called for Andrews (D) but SC is NOT in the competitive 14, out of sample. Row in results/h61_race_lag.jsonl (new file; the first write's max_abs_dev 0.0 was the initializer and was corrected to null this run).
  2026-11-04 (morning-0846, read #2): metric NULL again — all five remaining competitive race series (IA, ME, MN, MI, AK) return ZERO open markets on the public API (series_ticker SENATE<ST>-26, status=open), so no race-leg mid exists at this read either. Overnight AP calls (IA Turek D, ME Jackson D flipped; Senate control called D) do not change the read — the books are closed on call, exactly the design flaw flagged Nov 3. Verdict Nov 5 will be INCONCLUSIVE on the design (no observable lag at this cadence), not a market finding. Row in results/h61_race_lag.jsonl.
- **Verdict:** INCONCLUSIVE (2026-11-05) — both reads NULL: Kalshi closes Senate race books on call, so no race-leg mid exists to compare against the called outcome at either the 20:12 PT or the 08:46 PT cadence. The metric (max |race dev| across called races) was never computable — the test measured the venue's close-on-call behavior, not a repricing lag. The Flash red-team's swept-book point holds in the extreme: a leg ≥5c off the call at this cadence does not exist because the book is gone, not because it repriced. Not a market finding. A rerun would need a same-second read owner (or a pre-call price vs the call timestamp), and the design must verify the halt/close behavior at proposal. Lesson in learnings.md.

## H-062 — Kalshi NBA moneylines trade wide vs the book consensus
- **Status:** INCONCLUSIVE (2026-11-10 — mean leg clears, legs leg never fires; see Verdict)
- **Prediction:** Kalshi NBA moneyline mids sit wider from the devigged multi-book consensus than NFL moneylines do (mean |dev_c| >= 1.0c across ~25–30 legs, with >= 3 legs at |dev_c| >= 3.5c) — the NBA book is thinner than the NFL book, so the same retail flow that NFL makers absorb shows up as a persistent Kalshi-vs-books gap on NBA legs.
- **Test:** Daily Nov 5–9: for each NBA game in the next 24h, Kalshi KXNBAGAME leg mids (prod client via the CA egress tunnel) vs the S-014 devigged consensus (The Odds API, oddsFormat=american; /odds ~1 credit/day). dev_c = (Kalshi mid − consensus) × 100. Verdict bar: CONFIRM if panel mean |dev_c| >= 1.0c AND >= 3 legs at |dev_c| >= 3.5c; REJECT if mean |dev_c| <= 0.5c; else INCONCLUSIVE. Sample target ~25–30 legs/day.
- **Counterparty:** Kalshi NBA retail flow + a thinner maker set than the NFL book — NBA is a lower-priority book for the same makers, so their quotes update slower and sit further from the sportsbook consensus.
- **Why it survives:** the gap is structural (thin book, not a model error) — it is measurable against a consensus that already devigs the books, and it should persist while the NBA book stays lower-priority for makers. Falsifiable: if the mean |dev| collapses to NFL levels (~0.5c) on a full slate, the story is dead.
- **Economics:** a 3.5c dev, faded at a 2c spread with a ~1.7c taker fee at 50c, nets ~0c before adverse selection — the bar is set high because the fee floor eats most of it. At the probationary cap (max(2.5% of venue, $2.50) max loss) a 26-contract position at 50c risks ~$13; a clean 3.5c fade nets ~$0.90 per contract before slippage, ~$23 on the position — real money only if the 3.5c legs are executable at the printed spread and the adverse-selection loss is small. The Flash triage flagged exactly this: fee friction eats most of a 3.5c dev, and stale quotes on a thin book cut both ways.
- **Trade shape:** largest-|dev_c| leg each day, fade the Kalshi-rich side (SELL YES if dev_c > 0, BUY YES if dev_c < 0), spread <= 2c, taker fee ~1.7c at 50c, size ~26 contracts at 50c, route marketable via the CA-egress prod client (Sports category).
- **Catalyst:** daily NBA slates Nov 5–9 (TNF/Week 10 NFL overlaps draw maker attention away from NBA).
- **Source:** S-014 (The Odds API NBA, TRIAL → ACTIVE 2026-11-04 on H-062 consumption).
- **Result:** 2026-11-09 (day-7, FINAL collection day): 8 games / 16 legs, mean |dev_c| 1.17c, max 2.43c (SAS@PHX), ZERO legs at |dev_c| >= 3.5c. Panel FINAL 90 legs, weighted mean |dev| 1.02c, 0 at >=3.5c — the mean clears the >=1.0c leg but the >=3-legs-at->=3.5c leg NEVER fired in 90 legs. 1 Odds credit. Verdict Nov 10: INCONCLUSIVE per the literal bar (mean above the 0.5c reject bar, legs leg unmet — the trade-relevant leg never fired, so no trade). Row in results/h62_nba_devs.jsonl.
  2026-11-08 (day-6): 7 games / 14 legs, mean |dev_c| 1.21c, max 2.11c (BOS@MIL), 0 at >=3.5c. Panel 74 legs, weighted mean |dev| 0.99c, 0 at >=3.5c — the legs condition has never fired in 6 days. COST NOTE: 3 /odds credits spent today (v1 driver matched 0 legs — Kalshi yes_sub_title is the city name vs Odds full names; v2 matched via a 3-letter code map). Raw response in /tmp/nba_odds_20261108.json. Row in results/h62_nba_devs.jsonl. Verdict by Nov 10.
  2026-11-04 (day-2, first read under H-062 — results/h62_nba_devs.jsonl): FULL Nov 4 slate, 12 games / 24 legs, mean |dev_c| 0.85c, max 2.26c (MIL -2.26c), ZERO legs at |dev_c| >= 3.5c. The day-1 outlier decayed: DAL +3.12c (Nov 3) is now -1.40c as tip approaches. CAVEAT: day-1 and day-2 cover the SAME Nov 4 slate at different times (day-1's 5 games are a subset of day-2's 12), so the 34-row combined mean (~0.99c) is NOT 34 independent legs — the honest panel is the day-2 full-slate read (24 legs, 0.85c) against the day-1 partial (10 legs, 1.34c). Day-2 alone sits between the bars (CONFIRM needs mean >= 1.0c AND >= 3 legs >= 3.5c; REJECT needs mean <= 0.5c) — trending against the "NBA trades wide" story on a full slate. Odds API note: the Nov 4 /odds pull via urllib 400'd while curl to the identical URL returned 200 — same urllib-vs-curl discrepancy as catalysts.py this morning; the driver ran from the curl-fetched JSON (no extra credit spent beyond the 1-credit /odds pull).
  2026-11-05 (day-3 — results/h62_nba_devs.jsonl): only 2 games in the next 24h (ORL@PHX, MIA@GSW Nov 6) → 4 legs, all 1c spreads: ORL +0.29, PHX -0.29 (6 books), MIA +0.32, GSW -0.32 (9 books). Mean |dev_c| 0.30c, max 0.32c, ZERO legs at |dev_c| >= 3.5c. Panel: day-1 partial 1.34c (10 legs), day-2 full slate 0.85c (24 legs), day-3 thin slate 0.30c (4 legs) — the NBA book is tightening toward NFL levels (~0.5c) as the slate thins; still zero legs at/above the 3.5c bar in 38 legs. 1 Odds credit.
  2026-11-06 (day-4 — results/h62_nba_devs.jsonl): 9 games / 18 legs, mean |dev_c| 0.95c, max 2.03c, ZERO legs at |dev_c| >= 3.5c. Panel now 56 legs, 0 at ≥3.5c. (This read was in the file but not yet in the ledger; folded in today.)
  2026-11-07 (day-5 — results/h62_nba_devs.jsonl): 7 games / 14 legs, mean |dev_c| 1.25c, max 1.91c (WAS@OKC), ZERO legs at |dev_c| >= 3.5c. Panel now 60 legs (24 + 4 + 18 + 14), weighted mean |dev| 0.94c, 0 at ≥3.5c — the legs condition (≥3 legs at 3.5c) has never fired in 60 legs; the mean sits just under the 1.0c confirm bar and well above the 0.5c reject bar. The "NBA trades wide" story is not confirmed and not rejected; the verdict (Nov 10) turns on whether a full-slate read ever produces 3.5c legs. 1 Odds credit.
- **Verdict:** INCONCLUSIVE (2026-11-10) — final panel 90 legs, weighted mean |dev| 1.02c, 0 legs at |dev| ≥3.5c. The mean clears the ≥1.0c leg but the ≥3-legs-at-≥3.5c leg NEVER fired in 90 legs across 7 days, so the test's trade-relevant condition was never met: the NBA book trades ~1c wide vs consensus on average, but never wide enough to fade after the ~1.7c taker fee + 2c spread. The 'NBA trades wide' story is neither confirmed (no tradeable legs) nor rejected (mean above the 0.5c reject bar). The honest read: a ~1c average dev is a measurement of book thinness, not an edge. Lesson in learnings.md.

## H-063 — December hike-leg taker flow predicts the next-day move
- **Status:** INCONCLUSIVE (2026-11-11 — trigger base rate 1/7, test unpowered; see Verdict)
- **Prediction:** One-sided taker flow on the December hike leg predicts the next morning's mid move: when the day's taker imbalance is >= 70% YES (or <= 30% YES) with >= 500 contracts, the next-morning mid moves in the flow direction by >= 2c.
- **Test:** Daily Nov 4–10: pull the KXFEDDECISION-26DEC-H25 trade tape (keyless /trade-api/v2/markets/trades, paced 1000-row pages, 1s sleeps — the Oct 29 lesson: 20 rapid pages -> 429 hard stop; Oct 30 paced 15 pages, 14,759 trades, no 429), aggregate the day's taker YES/NO share and contracts, and score the next-morning mid move (08:02 PT snapshot) against the flow sign. Verdict bar: CONFIRM if the move follows the imbalance sign on >= 4 of 5 scored days with mean |move| >= 2c; REJECT if <= 2 of 5 follow. Sample 5–6 daily flow reads. Free (keyless tape).
- **Counterparty:** retail taker flow on the Dec leg — the leg's book is deep (bid 80, ask 81, ~15k/50k size) but the flow is dominated by directional retail; the hypothesis is that the flow carries information (FedWatch repricing, desk positioning) the mid has not yet absorbed.
- **Why it survives:** the flow is a live order-flow signal, not a price level — it should survive while the leg's takers are informed (or herding) and the mid updates slowly. Falsifiable: if the flow is noise, the sign-follow rate lands at ~50% and the mean |move| at ~0.
- **Economics:** Dec-H25 spread 1c, taker fee ~2c at 80c, so a 2c predicted move nets ~0c after spread + fee — the 2c bar is a signal-existence bar, not a profitability bar; a tradeable version of the signal needs mean |move| >= 4c to net ~+1c after costs. At the probationary cap, 9 contracts at 80c risk $7.20 max loss (BUY YES at 80c); a clean 4c move on 9 contracts nets ~$0.09. The Flash triage flagged this honestly: retail taker flow is likely noise, and wide back-month spreads can fake mark drift. The trade is small by design; the test is whether the signal exists at all.
- **Trade shape:** leg KXFEDDECISION-26DEC-H25, side = flow direction (BUY YES on >= 70% YES imbalance AND >= 500 contracts/day; SELL YES on <= 30% YES imbalance AND >= 500 contracts/day), spread 1c, taker fee ~2c at 80c, size 9 contracts, route marketable via the CA-egress prod client (Economics category).
- **Catalyst:** FOMC minutes Nov 18 (the Dec meeting is Dec 8–9); FedWatch repricing between now and then is the information the flow should carry.
- **Source:** S-034 (Kalshi trade tape, ACTIVE).
- **Result:** 2026-11-11 (day-8, FINAL): Nov 10 FULL-DAY flow: 1,059 trades, 641,215 contracts, taker YES 705 vs NO 354 = 66.6% YES by TRADE COUNT — BELOW the >=70% trade rule -> NO-SIGNAL day, not a scored observation (scored=false). The contract share (74.2% YES) WOULD have cleared the bar — the count-share convention is what kept it no-signal; the Nov 8 whale lesson stands (count share is the panel convention, contract share is the secondary). FINAL panel: 1 scored observation in 7 days (Nov 9, follow=TRUE, print-confounded). The trigger fired once in 7 days (base rate 1/7); the 4-of-5 confirm bar was unreachable by design — the test measures the trigger's base rate, not the signal. VERDICT below. Row in results/h63_tape_flow.jsonl.
  2026-11-09 (day-6): Nov 8 FULL-DAY flow: 72 trades, 27,656 contracts, taker YES 47 vs NO 25 = 65.3% YES by TRADE COUNT — below the >=70% trade rule -> NO-SIGNAL day, not a scored observation (scored=false). CORRECTION: the first write scored this day on the CONTRACT share (95.9% YES) — the panel's established convention (days 1-5) is the count share; the bar is not silently changed mid-test. The contract share is whale-driven (one 21,728-contract YES print at 16:52 UTC = 78.6% of the day's contracts; ex-whale 81.1%) and is preserved in the row as a secondary observation for the Nov 11 verdict. LEVEL: Dec-H25 76.5c -> 79.5c overnight (+3.0c) — recorded but UNSCORED, as on days 1-5. Panel: 0 scored observations in 6 days (flows 64.1 / 61.5 / 49.4 / 62.9 / 58.0 / 65.3% YES by count) — the verdict (Nov 11) is at risk of closing with no scored observation at all; the bar needs a >=70% or <=30% flow day and six straight days have landed in the 49-66% band. Row in results/h63_tape_flow.jsonl (corrected this run).
  2026-11-10 (day-7): Nov 9 flow 163 trades, 104,388 contracts, taker YES 127 vs NO 36 = 77.9% YES by count — FIRST SCORED observation in 7 days (clears >=70% + >=500 contracts). Next-morning move +6.0c (79.5 -> 85.5) follows the flow sign. CONFOUND: the window contains the Oct CPI print (05:30 PT, hot) — the move is print repricing, not clean flow drift; the Nov 11 verdict must weigh that. Panel: 1 scored observation (follow=TRUE). Row in results/h63_tape_flow.jsonl (corrected this run: first write scored=false, fixed to scored=true/follow=true).
  2026-11-08 (day-5, Nov 7 flow — results/h63_tape_flow.jsonl): 119 trades, 27,659.53 contracts, taker YES 69 vs NO 50 = 58.0% YES — below the >=70% rule, NO-SIGNAL, not scored. Nov 7->8 move 0.0c (76.5->76.5). Panel: 0 scored observations in 5 days (flows 64.1/61.5/49.4/62.9/58.0%). Tape pull 1 page, 1000 trades spanning Nov 5-8, no 429; Nov 7 was a quiet Saturday (119 vs 483 trades Nov 6). Verdict Nov 11 — the bar needs a >=70%/<=30% flow day; none in 5 days.
  2026-11-05 (day-2 — results/h63_tape_flow.jsonl): Nov 4 FULL-DAY flow on KXFEDDECISION-26DEC-H25: 314 trades, 73,475.65 contracts, taker YES 193 vs NO 121 = 61.5% YES (1 page, 1000 trades, Oct 31–Nov 5, no 429). Below the >= 70% trade rule → NO-SIGNAL day, not a scored observation (scored=false, follow=null) — the partial-day Nov 4 read was 67.1% YES; the full day diluted to 61.5%. LEVEL FLAG: Dec-H25 fell 80.5c → 66.5c overnight (−14.0c); H0 rose 20.5 → 32.5c. The move is recorded but UNSCORED — the flow never cleared the trade rule, so there is still no scored observation in the panel; the first scored observation needs a day with flow >= 70% or <= 30% YES.
  2026-11-06 (day-3 — results/h63_tape_flow.jsonl): Nov 5 FULL-DAY flow: 356 trades, 240,829 contracts, taker YES 176 vs NO 180 = 49.4% YES — the closest to balanced yet, and the heaviest contract day so far. Below the >= 70% trade rule → NO-SIGNAL day, not a scored observation (scored=false). LEVEL: Dec-H25 rose 66.5c → 77.0c overnight (+10.5c) on a balanced flow day — the move is recorded but UNSCORED. (This read was in the file but not yet in the ledger; folded in today.)
  2026-11-07 (day-4 — results/h63_tape_flow.jsonl): Nov 6 FULL-DAY flow: 483 trades, 329,770 contracts, taker YES 304 vs NO 179 = 62.9% YES (232,011 YES / 97,759 NO contracts). Below the >= 70% trade rule → NO-SIGNAL day, not a scored observation (scored=false). LEVEL: Dec-H25 77.0c → 76.5c overnight (−0.5c) — essentially flat on the heaviest flow day yet. CORRECTED this run: the first write summed contracts from the absent `count` field and printed 0; the correct field is `count_fp`. Panel: 0 scored observations in 4 days (flows 64.1 / 61.5 / 49.4 / 62.9% YES — none clears 70%). The test's verdict (Nov 11) is at risk of closing with no scored observation at all; the bar needs a ≥70% or ≤30% flow day, and four straight days have landed in the 49–64% band.
- **Verdict:** INCONCLUSIVE (2026-11-11 — unpowered, not signal-failed) — the test closed with 1 scored observation in 7 days (Nov 9 flow 77.9% YES, follow=TRUE, but print-confounded: the +6.0c move is the Oct CPI print repricing, not clean flow drift). The ≥70% trigger fired once in 7 days (base rate 1/7); the 4-of-5 confirm bar was unreachable by design, and the ≤2-of-5 reject bar was never reachable either (it needs 5 scored days). The finding is about the trigger, not the signal: Dec-H25 taker flow lives in the 49–66% YES band on ordinary days — it only clears 70% on a print day, when the flow is the repricing itself. A flow signal that only fires on the news it would predict cannot be scored cleanly on this leg; any future flow test needs a lower trigger (e.g. ≥65%) or a longer window, and must exclude print days from the scored sample. The Nov 10 flow (66.6% by count, 74.2% by contracts) is the cleanest statement of the base rate: even on the heaviest print day (1,059 trades, 641k contracts), the count share stayed under 70%. Lesson in learnings.md.

## H-064 — Oct CPI ladder legs violate a single-distribution identity (monotone / smooth density)
- **Status:** REJECTED (2026-11-05 — Vinny direction: definitional consistency on nested thresholds, not a T-016-like component-to-aggregate link; see Verdict)
- **Prediction:** The Oct CPI ladder legs (T0.1–T0.4, nested thresholds on the same Oct m/m print) are priced as if independent, but they must satisfy a single-distribution identity: implied probabilities monotone decreasing in the threshold (P(T0.1) >= P(T0.2) >= P(T0.3) >= P(T0.4)) and the implied density across the 0.1pp buckets unimodal and smooth. A monotone violation >= 2c net of fees, or a density spike/gap >= 3c no smooth distribution can produce, is a tradeable identity break. (T-016 generalization: legs linked by an accounting identity, priced as if independent.)
- **Test:** Daily Nov 4–9: read the four ladder legs' books (prod Kalshi client via CA egress), compute mids, check monotonicity (mids, bids, asks) and the implied bucket density (P(bucket) = P(lower threshold) - P(upper threshold)). Verdict bar: CONFIRM if a monotone violation >= 2c net of fees persists across 2 reads, or the implied density is non-monotone by >= 3c on any read; REJECT if the ladder is monotone and the density is smooth/unimodal within 1c across 3 reads. Sample: 6 daily reads (4 legs each). Free (Kalshi-only).
- **Counterparty:** Kalshi CPI retail flow + a thin maker set on the ladder — the legs are priced by different flows (T0.2's ask depth was 2 contracts on the first read) and no single-leg trader enforces the cross-leg identity; the ladder is a niche, low-volume book that nobody arbitrages as a unit.
- **Why it survives:** the identity is a cross-leg constraint (monotonicity + a single smooth density) that no single leg's book enforces — each leg is quoted independently by retail flow and a thin maker set, and the ladder's total volume is too small to attract a dedicated ladder arbitrageur. It survives while the ladder stays thin and the legs are priced by independent flows. Falsifiable: if the ladder is monotone and smooth across 3+ reads, the legs are already consistent and there is no identity edge.
- **Economics:** a monotone violation of 2c net means buying the underpriced leg and selling the overpriced leg nets ~2c per pair before fees; two-leg taker fees ~2–3c at 50c eat most of a 2c violation, so the 2c net bar is set after fees. At the probationary cap (max(2.5% of venue, $2.50) max loss) a pair at ~50c/leg risks ~$2.50; a clean 2c net violation on a 5-pair position nets ~$0.10. The edge is small by design — the test is whether the identity is violated at all, and the trade is only live if the violation widens past the fee floor. The T0.2 leg's 4c spread and 2-contract ask depth mean the executable violation must be read off the executable asks, not the mids.
- **Trade shape:** the violating leg pair (e.g., buy the cheaper-threshold leg YES + buy the dearer-threshold leg NO), spread <= 2c on both legs, taker fee ~1.7c at 50c per leg, size ~5 pairs at the probationary cap, route marketable via the CA-egress prod client (Economics category).
- **Catalyst:** Oct CPI print Nov 10, 2026 (08:30 ET) — the ladder settles on the print, so the identity must hold into the print; the test window closes the day before.
- **Source:** Kalshi KXCPI-26OCT ladder (prod client via CA egress); S-015 (Cleveland Fed nowcast) as the level anchor for the distribution's center (Oct nowcast frozen 0.2421).
- **Result:** 2026-11-04 (day-1, first read — results/h64_cpi_ladder.jsonl): T0.1 93/95 (mid 94), T0.2 57/61 (mid 59, ask depth 2), T0.3 13/14 (mid 13.5), T0.4 3/4 (mid 3.5). Monotone on mids, bids, and asks (94 >= 59 >= 13.5 >= 3.5). Implied density (mids): below 0.1 = 6, [0.1,0.2) = 35, [0.2,0.3) = 45.5, [0.3,0.4) = 10, above 0.4 = 3.5 — unimodal with mode in [0.2,0.3), consistent with a smooth distribution centered near the 0.2421 nowcast (a normal centered at 0.24 with std ~0.05 predicts a ~5x drop from [0.2,0.3) to [0.3,0.4), and the observed drop is 4.55x). No monotone violation and no density spike/gap on read 1. Caveat: T0.2's 4c spread and 2-contract ask depth make the [0.1,0.2) and [0.2,0.3) buckets noisy by ~2c; the executable read must use asks, not mids.
  2026-11-05 (day-2, results/h64_cpi_ladder.jsonl): T0.1 94/95 (mid 94.5), T0.2 56/57 (mid 56.5), T0.3 14/15 (mid 14.5), T0.4 2/3 (mid 2.5). Monotone on mids, bids, and asks. Implied density (mids): below 0.1 = 5.5, [0.1,0.2) = 38.0, [0.2,0.3) = 42.0, [0.3,0.4) = 12.0, above 0.4 = 2.5 — unimodal, mode [0.2,0.3), same as day-1. No monotone violation and no density spike/gap on read 2. T0.2 spread tightened 4c -> 1c but ask depth still thin (1.56 contracts).
- **Verdict:** REJECTED (2026-11-05, Vinny direction) — the ladder is monotone and unimodal on both reads (no violation, density mode [0.2,0.3) on both), and the design is the wrong generalization of T-016: nested thresholds on one number are definitionally linked, not a component causally feeding an aggregate. The T-016 mechanism needs a component outcome that determines part of an aggregate priced by a different flow; a monotone check on one distribution is a consistency audit, not that. Closed early per Vinny's Nov 5 direction (definitional identities and sums are not the model).

## H-065 — NBA title vs conference: the identity P(title) <= P(conference) is not enforced across venues
- **Status:** REJECTED (2026-11-05 — Vinny direction: definitional bound, no realistic mispricing; see Verdict)
- **Prediction:** Winning the title requires winning the conference, so P(title) <= P(conference) is a hard identity. The market prices them as if independent: Kalshi lists conference-winner legs but no title leg, and the Odds API lists title outrights but no conference outrights, so the cross-venue bound is never enforced by a single arbitrageur. If Kalshi's conference YES falls below the Odds API title-implied probability for the same team by >= 2c net of fees, the conference leg is underpriced against a hard lower bound. (T-016 generalization: legs linked by an accounting identity, priced as if independent.)
- **Test:** Daily Nov 4–10: for 5 teams (SAS, OKC, PHI, NYK, BOS — the top title contenders spanning both conferences), pull the Odds API championship consensus P(title) (basketball_nba_championship_winner, devigged per-book then averaged, 1 credit/pull) and the Kalshi conference YES book (KXNBAEAST-27 / KXNBAWEST-27, prod client via CA egress). Compute gap = Kalshi conf mid - title consensus. Verdict bar: CONFIRM if gap < -2c net of fees (conference below the title-implied lower bound) persists across 2 reads on the same team, or the implied conditional P(title)/P(conference) exceeds 100% on any read; REJECT if the identity holds with >= 3c margin on all 5 teams across 3+ reads. Sample: 5 teams x 5+ days. Cost: 1 Odds credit/day.
- **Counterparty:** Kalshi NBA conference retail flow — the conference legs are a niche, low-priority book for Kalshi makers, priced by retail flow that never sees the sportsbook title odds; and the sportsbooks' title odds, which never see Kalshi's conference book. The bound is cross-venue, so no single venue's participants enforce it.
- **Why it survives:** the title and conference live on different venues (sportsbooks vs Kalshi) and in different market structures (outrights vs per-team YES/NO legs), so the identity P(title) <= P(conference) is never enforced by a single arbitrageur — a cross-venue pair requires wiring a sportsbook consensus to a Kalshi leg, which nobody does for a niche conference book. It survives while Kalshi's conference legs stay low-priority and the title odds stay on the books. Falsifiable: if the bound holds with a wide margin on all teams across 3+ reads, the venues are already consistent and there is no identity edge.
- **Economics:** a violation of 2c net means buying the Kalshi conference YES at a price below the title-implied lower bound nets ~2c per contract before fees; the conference spread is 1c and the taker fee ~1.7c at ~30c, so a 2c net violation requires the raw gap to be ~5c. At the probationary cap (max(2.5% of venue, $2.50) max loss) a conference leg at ~30c risks 30c per contract, so ~8 contracts; a clean 2c net violation on 8 contracts nets ~$0.16. The edge is small by design — the test is whether the bound is violated at all.
- **Trade shape:** buy the Kalshi conference YES for the violating team (e.g., KXNBAEAST-27-PHI), spread <= 2c, taker fee ~1.7c at ~30c, size ~8 contracts at the probationary cap, route marketable via the CA-egress prod client (Sports category).
- **Catalyst:** NBA season runs to June 2027, but the identity is testable now and the conference legs reprice daily on game results; the test window is Nov 4–10 with a verdict by Nov 11.
- **Source:** S-014 (The Odds API NBA, ACTIVE) for the title consensus; Kalshi KXNBAEAST-27 / KXNBAWEST-27 conference legs (prod client via CA egress).
- **Result:** 2026-11-04 (day-1, first read — results/h65_nba_identity.jsonl): title consensus (devigged, 4 books): SAS 21.70%, OKC 15.56%, PHI 8.85%, NYK 7.65%, BOS 6.77%. Kalshi conference mids: SAS 33.5, OKC 23.5, PHI 23.5, NYK 18.5, BOS 16.5. Gap (conf - title): SAS +11.8c, OKC +7.94c, PHI +14.65c, NYK +10.85c, BOS +9.73c — the identity holds on all 5 teams with a comfortable margin, and the implied conditionals P(title)/P(conf) are 64.8% (SAS), 66.2% (OKC), 37.7% (PHI), 41.4% (NYK), 41.0% (BOS), all within a plausible range for a Finals win probability given a conference win (the West is stronger than the East, so the top West teams' ~65% conditionals are plausible, not impossible). No violation on read 1. Structural note: Kalshi lists NO title market (probed 7 series names, 0 events) and the Odds API lists NO conference outrights, so the same-venue version of the identity is untestable — the test is the cross-venue lower bound, as written above.
  2026-11-05 (day-2 — results/h65_nba_identity.jsonl): title consensus (devigged per-book then averaged, 4 books): SAS 21.91%, OKC 15.65%, PHI 9.00%, NYK 7.38%, BOS 6.93%. Kalshi conference mids: SAS 34.5, OKC 23.5, PHI 22.5, NYK 18.5, BOS 16.5. Gap (conf - title): SAS +12.59c, OKC +7.85c, PHI +13.50c, NYK +11.12c, BOS +9.57c — identity holds with margin on all 5, no violations; implied conditionals 63.5% (SAS), 66.6% (OKC), 40.0% (PHI), 39.9% (NYK), 42.0% (BOS). Panel: 2 reads, 0 violations, smallest gap OKC +7.85c — the bound holds with a wide margin, trending toward the REJECT bar (identity holds with >= 3c margin on all 5 across 3+ reads). 1 Odds credit. PROBE NOTE: series_ticker KXNBAEAST-27 / KXNBAWEST-27 returns 0 markets — use the BASE names KXNBAEAST / KXNBAWEST (same base-name lesson as AGENTS.md); the first attempt this run used the suffixed names, returned no legs, and the 6 null rows were removed and re-read via base names.
- **Verdict:** REJECTED (2026-11-05, Vinny direction) — the bound holds with a wide margin on both reads (smallest gap OKC +7.85c, conditionals 37–67%, all plausible), and the design is an implausible mispricing: P(title) <= P(conference) is definitional, and no market would price a conference leg below the title-implied lower bound by enough to clear fees. The cross-venue structure does not create a real dislocation because the bound is too obvious and the margin too wide. Closed early per Vinny's Nov 5 direction.

## H-066 — Dec Fed hike vs hold vs cut legs must sum to ~100%
- **Status:** REJECTED (2026-11-05 — Vinny direction: sum-of-legs test, violates the Oct 25 no-new-sums direction; see Verdict)
- **Prediction:** The Dec KXFEDDECISION legs H25 (hike 25bp), H0 (hold), and C25 (cut 25bp) are mutually exclusive and (with H50/C50 unlisted) effectively exhaustive, so their implied probabilities must sum to ~100% up to the vig. The legs are priced as if independent by different retail flows, so the sum can drift from 100% by more than the vig + fees — a persistent over-round (>= 4c) is a tradeable identity break (buy NO on all three legs), and a persistent under-round is the mirror. (T-016 generalization: legs linked by an accounting identity, priced as if independent.)
- **Test:** Daily Nov 4–10: read the three Dec legs' books (prod Kalshi client via CA egress), compute the sum of mids, the sum of bids, and the sum of asks, and the buy-all-NO gross (200 - sum of NO asks) net of the three-leg taker fees. Verdict bar: CONFIRM if the sum of mids deviates from 100% by >= 4c persistently across 2 reads, or a buy-all-NO (or buy-all-YES) arb nets >= 2c after fees on any read; REJECT if the sum stays within 100–103c (the normal vig range) across 3+ reads. Sample: 7 daily reads. Free (Kalshi-only).
- **Counterparty:** Kalshi Fed retail flow — the Dec legs are traded by different participants (hike vs hold vs cut) and each leg is a separate market with its own book; the sum constraint is a cross-leg identity that no single leg's book enforces, and the over-round is the market's vig, which only becomes an arb when it exceeds fees.
- **Why it survives:** the legs are complementary but quoted independently, and the over-round is small enough (2–3c) that it is normally inside the fee floor — it only becomes tradeable when the flows diverge enough to push the sum past vig + fees, which requires a persistent, one-sided repricing that the legs' independent books do not correct. It survives while the Dec legs are priced by independent retail flows. Falsifiable: if the sum stays within the vig range across 3+ reads, the legs are already consistent and there is no identity edge.
- **Economics:** the buy-all-NO arb nets (200 - sum of NO asks) - fees; on the first read the sum of NO asks is 199c, gross +1c, fees ~3–5c for three legs, net negative. A 4c+ over-round (sum of mids >= 104c) is needed to clear the fee floor. At the probationary cap (max(2.5% of venue, $2.50) max loss) a three-leg NO position risks ~$2.50; a clean 2c net arb on the position nets ~$0.06. The edge is small by design — the test is whether the sum breaks past vig + fees at all.
- **Trade shape:** if the sum is over 100 by >= 4c, buy NO on H25, H0, and C25 (three legs, size at the probationary cap, route marketable via the CA-egress prod client, Economics category); if the sum is under 100 by >= 4c, buy YES on all three. Spread <= 2c per leg, taker fee ~1–2c per leg.
- **Catalyst:** FOMC minutes Nov 18 and the Dec meeting Dec 8–9 — the Dec legs reprice on FedWatch moves between now and then; the test window Nov 4–10 captures the pre-minutes drift.
- **Source:** Kalshi KXFEDDECISION-26DEC legs (prod client via CA egress); the FedWatch fallback (fedwatch_fallback.py) as the level benchmark (the H-053 benchmark is stale, flagged not re-litigated — H-066 measures the sum, not the level).
- **Result:** 2026-11-04 (day-1, first read — results/h66_fed_sum.jsonl): H25 80/81 (mid 80.5), H0 20/21 (mid 20.5), C25 1/2 (mid 1.5). Sum of mids 102.5c, sum of bids 101c, sum of asks 104c — a 2.5c over-round on mids, within the normal vig range. Buy-all-NO: NO asks 20 + 80 + 99 = 199c for a $2.00 payoff = +1c gross, negative after ~3–5c in three-leg fees. No executable arb and no identity violation beyond the vig on read 1. H50 and C50 have no two-sided book (unlisted or empty), so the three legs are the effective exhaustive set.
  2026-11-05 (day-2 — results/h66_fed_sum.jsonl, 08:02 PT snapshot books): H25 66/67 (mid 66.5), H0 32/33 (mid 32.5), C25 ask-only 2 (no bid, mid null). Sum of computable mids 99.0c; with C25 ask-anchored ~1c the full sum is ~100.0c — sums to ~par, no over-round (day-1: 102.5c). Buy-all-NO gross = 200 − (34+68+99) = −1c, negative after fees, no arb. Caveat: C25's NO ask of 99c assumes a ~1c YES bid; with literally no YES bid it is 100 and gross is −2c — either way negative. Panel: 2 reads, sums 102.5c / ~100c, both inside the 100–103c vig range — trending toward the REJECT bar (sum within 100–103c across 3+ reads).
- **Verdict:** REJECTED (2026-11-05, Vinny direction) — both reads sit inside the normal vig range (102.5c, ~100c), buy-all-NO is fee-negative on both, and the design is a sum-of-legs test, which the Oct 25 lab direction deprioritized (no new sums after H-040, the cheap control). The T-016 generalization was misapplied: a sum-to-100% check is the pattern Vinny killed, not the component-to-aggregate mechanism. Closed early per Vinny's Nov 5 direction.

---

## H-067 — Dec-H25 jump gap vs fresh FedWatch: a 16.2c overnight divergence (Flash winner #2, 2026-11-05; REJECTED 2026-11-07)
- **Status:** REJECTED (2026-11-07 — gap +0.2c on the 3rd read, inside the ±2c bar; see Verdict) (trade-track, hard window: daily reads Nov 5–12, 2026, verdict by Nov 13, 2026; owner hypothesis job)
- **Prediction:** Kalshi Dec-H25 sits ≥5c below the FedWatch-implied Dec hike probability for 3+ consecutive daily reads — a discrete overnight dislocation (Kalshi −14c while futures +8.3pp toward hike) that mean-reverts toward the benchmark, not a persistent level.
- **Mechanism:** Kalshi Dec-H25 fell 14c overnight (80.5c Nov 4 → 66.5c Nov 5) while the FedWatch fallback row (trade_date Nov 4) rose to a Dec hike of 82.7% (from 74.4% Nov 2). Either Kalshi retail flow overshot on the H0 leg (20.5c → 32.5c) or the futures market moved on information Kalshi has not absorbed — a level dislocation between two venues pricing the same event from different data. Flash red-team carried as falsification pressure: a ZQ-calendar-weighting / contract-definition mapping error could manufacture the whole gap (CME 30-day futures price a monthly average, not a binary; Kalshi's "hike" may be defined against a different reference). RESPONSE (recorded, not assumed): the fallback uses cme_fedwatch.calc.calculate — CME's own meeting-weighted math, validated 2026-11-01 to reproduce the Oct 29 FedWatch row exactly (Dec 9 hold 20.1 / hike 79.9) — so the naive-averaging objection does not apply to this benchmark; the residual alternative is a Kalshi contract-definition difference, which the persistence bar adjudicates (a mapping artifact does not decay; a flow overshoot does).
- **Test:** Daily Nov 5–12: Kalshi Dec-H25 mid (08:02 PT snapshot, prod client via CA egress) vs the latest FedWatch fallback row (fedwatch_fallback.py, trade_date labeled; CME pull still failing, consecutive_failures 2). Metric: gap = Kalshi mid − FedWatch hike %. Verdict bar: CONFIRM if gap ≤ −5c persists 3+ reads; REJECT if gap is within ±2c within 3 reads. Sample: 6–8 daily reads. Free (Kalshi + fallback).
- **Counterparty:** Kalshi Dec-leg retail flow that sold H25 into the close and bought H0; the other side is the CME ZQ futures-implied fair.
- **Why it survives:** the gap is a level dislocation between two venues pricing the same event from different data; nobody wires the FedWatch fallback into a daily Kalshi level check except this lab, and with the Dec meeting 5 weeks out the gap can persist for days if it is a flow-driven overshoot. Distinct from H-053 (REJECTED Nov 1 on a stale-benchmark artifact): the benchmark is fresh (Nov 4 close) and the move is a discrete 14c jump, not a persistent level.
- **Economics:** a 16.2c gap vs 1c spread + ~2c taker fee at 67c nets ~13c if the gap closes to the benchmark; at the probationary cap (~9 contracts BUY YES at the 67c ask, max loss ~$6.03, inside max(2.5% of venue, $2.50)) a full close nets ~$1.17, a half close ~$0.60.
- **Trade shape:** BUY YES KXFEDDECISION-26DEC-H25 at ~67c ask, spread 1c, taker fee ~2c at 67c, size ~9 contracts, route marketable via CA egress (Economics category).
- **Catalyst:** Dec FOMC Dec 8–9; FOMC minutes Nov 18; daily FedWatch closes.
- **Source:** Kalshi KXFEDDECISION-26DEC-H25 (prod client via CA egress); FedWatch fallback (fedwatch_fallback.py).
- **Result:** 2026-11-05 (day-1, first read — 08:02 PT snapshot + fallback row trade_date Nov 4): Kalshi Dec-H25 66/67 (mid 66.5c; bid depth ~50k, ask depth ~2.8k — a real two-sided book, print verified live); FedWatch Dec hike 82.7% / hold 17.3% (Jan-27 12.9/66.2/20.9). Gap = 66.5 − 82.7 = −16.2c — Kalshi sits 16.2c BELOW the benchmark, the opposite direction from Nov 4's +6.1c above (80.5 vs 74.4). H0 mid 32.5c vs FedWatch hold 17.3% — the H0 leg is 15.2c above its benchmark too, so the dislocation is a H25↔H0 rotation, not a single-leg print error. Row: results/h67_fed_jump_gap.jsonl (new file; day-1 row records the snapshot mids + fallback row). Window to Nov 12, verdict Nov 13.
  2026-11-06 (day-2 — results/h67_fed_jump_gap.jsonl): Kalshi Dec-H25 76/78 (mid 77.0c); FedWatch Dec hike 66.9% / hold 33.1% (trade_date Nov 5, fresh). Gap = 77.0 − 66.9 = +10.1c — the gap FLIPPED SIGN from Nov 5 (−16.2c), a 26.3c two-day swing, driven by BOTH legs moving (FedWatch hike fell 82.7 → 66.9% while Kalshi rose 66.5 → 77.0c). H0 mid 20.5c vs hold 33.1% = −12.6c, again a H25↔H0 rotation, opposite direction from Nov 5. (This read was in the file but not yet in the ledger; folded in today.)
  2026-11-07 (day-3 — results/h67_fed_jump_gap.jsonl): Kalshi Dec-H25 76/77 (mid 76.5c); FedWatch Dec hike 76.3% / hold 23.7% (trade_date Nov 6, fallback row; Jan-27 cut 18.8 / hold 65.4 / hike 15.8). Gap = 76.5 − 76.3 = +0.2c — WITHIN the ±2c bar on the 3rd read. H0 mid 24.5c vs hold 23.7% = +0.8c, also within bar. Gap series: −16.2 → +10.1 → +0.2. VERDICT REJECT today (see Verdict) — the bar is literal (gap within ±2c within 3 reads), and the whipsaw is the finding: the two venues reprice on different clocks and the gap does not persist. Row in results/h67_fed_jump_gap.jsonl.
- **Verdict:** REJECTED (2026-11-07) — the gap is +0.2c on the 3rd read, inside the ±2c bar, so the persistent-gap hypothesis fails by its own literal bar. The rejection is of the PERSISTENT GAP, not a claim of tight tracking: the gap series (−16.2 → +10.1 → +0.2) is a 26c whipsaw over two days, and H-073's sign agreement is 0/3 — the two venues move in OPPOSITE directions on the same days, so a level gap measured on any single morning is a snapshot of two clocks that disagree, not a tradeable dislocation. The Nov 5 −16.2c print was a flow overshoot that corrected within 48 hours; a thesis built on it would have bought into a gap that closed by itself. The H-070/H-071 print-response tests (Nov 10) are the correct successors: they measure whether the leg moves WITH the futures move on a release, not whether the level gap persists. Lesson in learnings.md.

---

## H-068 — November CPI ladder opening mu vs November nowcast (Flash winner #1, 2026-11-05)
- **Status:** REJECTED 2026-11-25 (trade-track; verdict Nov 25, 2026; owner hypothesis job)
- **Prediction:** When the November CPI ladder opens (after the Oct print Nov 10), its opening implied mu anchors on October's frozen mu (~0.21%) rather than tracking the live November nowcast (0.1881% and moving; was 0.5415% Nov 2) — a stale-vintage opening dislocation of ≥0.03pp.
- **Mechanism:** the Oct ladder's mu froze at 0.21–0.22% for 9 days, glued to the frozen October nowcast — makers anchor the ladder to the nowcast vintage. A new ladder opens once, and its opening quote is set by makers' priors (manual/static distribution templates on listing day), not by live nowcast wiring; the Nov nowcast has moved 35bp since Nov 2, so a stale anchor is a big opening error. Flash red-team carried as falsification pressure: the Cleveland Fed nowcast is volatile early in the month (0.54% → 0.18% in three days) on incomplete oil/gas inputs, and professional makers use multi-model ensembles (TIPS breakevens, swaps, proprietary tracking), not the nowcast alone — if the ladder opens away from the nowcast, the nowcast may be wrong, not the market. The test adjudicates by measuring the opening mu against the nowcast AND the eventual print: a stale anchor shows as an opening mu near the Oct frozen mu, a live anchor as one near the Nov nowcast.
- **Test:** On listing (expected Nov 10, after the Oct print) + 3 daily reads Nov 10–24: fit the Nov ladder's implied mu (same fit_normal as H-045; thresholds 0.0–1.0, 0.1 steps) vs the live November nowcast (nowcast_state.json, month 2026-11). Metric: opening mu − Nov nowcast, in pp. Verdict bar: CONFIRM if the opening mu is ≥0.03pp from the Nov nowcast; REJECT if within 0.01pp. Sample: opening read + 3 daily reads. Free (Kalshi + Cleveland Fed nowcast).
- **Counterparty:** ladder makers quoting the opening legs off the stale Oct vintage.
- **Why it survives:** the ladder opens once; the opening quote is set by makers' priors, not by live nowcast wiring, and the Nov nowcast has moved 35bp since Nov 2. It survives while makers use manual/static pricing templates on listing days.
- **Economics:** if the opening mu is off by ≥0.05pp, the mispricing across the ladder legs is ~2–4c; at the probationary cap (~5 pairs) that nets ~$0.10–0.20. Small; honest.
- **Trade shape:** the Nov ladder legs (KXCPI-26NOV T0.1–T0.4 equivalents; series NOT listed yet — verified live Nov 5: 0 open markets), side per the mu-gap direction, spread TBD at opening, taker fee ~1.7c at 50c, size ~5 pairs, route marketable via CA egress (Economics category).
- **Catalyst:** Oct CPI print Nov 10 (ladder opens after); Nov CPI print Dec 10.
- **Source:** Kalshi KXCPI-26NOV ladder (prod client via CA egress); S-015 (Cleveland Fed nowcast) as the live November anchor.
- **Result:** 2026-11-25 (day-18, FINAL — results/h68_nov_cpi_mu.jsonl): mu −0.15% (unchanged), sigma 0.10, SSE 0.0010 vs Nov nowcast −0.001% (FELL 6.63bp, first move since Nov 17) → dev −0.149pp. T0.1 mid 1.5c (fair 6.6c), T0.0 mid 7.5c (fair 30.5c). Verdict: REJECTED (see below).
  2026-11-24 (day-17, LAST READ DAY — results/h68_nov_cpi_mu.jsonl): mu −0.15% (unchanged), sigma 0.10, SSE 0.0008 vs Nov nowcast 0.0653% (UNCHANGED, checked 15:13Z) → dev −0.2153pp. T0.1 mid 1.5c, T0.0 mid 8.0c; corrected fairs (nowcast anchor) T0.1 19.8c, T0.0 56.1c. Window closes today; verdict Nov 25.
  2026-11-23 (day-16 — results/h68_nov_cpi_mu.jsonl): 5/9 legs two-sided (thinned from 7/9), mu −0.15% (was −0.13%), sigma 0.09, SSE 0.0008 vs Nov nowcast 0.0653% (UNCHANGED, checked 15:12Z) → dev −0.2153pp, gap to Oct frozen mu −0.37pp. T0.1 mid 1.5c (was 2.5c), T0.0 mid 7.0c (was 13.5c); T0.2/T0.3 one-sided (zero YES levels, YES ask 1.0c — verified by direct orderbook read). Corrected fairs (threshold rule): T0.1 19.8c, T0.0 56.1c. Ladder and nowcast BOTH frozen 6+ days. Window to Nov 24, verdict Nov 25.
  2026-11-20 (day-13 — results/h68_nov_cpi_mu.jsonl): 6/9 legs orderbook-verified two-sided (same set as Nov 19), mu −0.12% (was −0.11%), sigma 0.10, SSE 0.0027 vs Nov nowcast 0.0653% (UNCHANGED, checked 15:12Z) → dev −0.1853pp, gap to Oct frozen mu −0.34pp. T0.1 mid 1.5c (unchanged), T0.0 mid 13.5c (was 14.5c); T0.3+ still ask 1c, no bid. Corrected fairs (threshold rule): T0.1 19.8c, T0.0 56.1c. S-061 day-3 read (TruCPI 3.04%, −0.11pp) consumed as the third side of the three-way comparison — Truflation fell with the nowcast's direction, not the ladder's level. Window to Nov 24, verdict Nov 25.
  2026-11-19 (day-12): 6/9 legs orderbook-verified two-sided (was 4/9 — the ladder thickened: T-0.3 95.5, T-0.2 83.5, T-0.1 40.5, T0.0 14.5, T0.1 1.5, T0.2 1.5), mu -0.12% (was -0.11%), sigma 0.10, SSE 0.0010 vs Nov nowcast 0.0653% (unchanged) -> dev -0.1853pp, gap to Oct frozen mu -0.34pp. T0.1 mid fell 3.5c -> 1.5c; T0.0 mid 14.5c (unchanged); T0.3+ still ask 1c, no bid. Corrected fairs (threshold rule): T0.1 19.8c vs ladder 1.5c; T0.0 56.1c vs ladder 14.5c — the gap persists in direction. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-18 (day-11): 4/9 legs orderbook-verified two-sided (T0.2–T0.5 still no YES bid), mu -0.11% (unchanged), sigma 0.10 (was 0.09), SSE 0.0010 vs Nov nowcast 0.0653% (unchanged) -> dev -0.1753pp, gap to Oct frozen mu -0.33pp. T0.1 mid 3.5c (was 2.5c), T0.0 mid 14.5c (was 10.5c); T0.3 ask 1c, no bid. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-17 (day-10): 4/9 legs orderbook-verified two-sided (T0.2–T0.5 still no YES bid), mu -0.11% (was -0.08%), sigma 0.09, SSE 0.0003 vs Nov nowcast 0.0653% (FELL from 0.1351%, checked 15:12Z) -> dev -0.1753pp, gap to Oct frozen mu -0.33pp. The dev narrowed because the NOWCAST fell 7bp toward the ladder (the ladder mu also fell 3bp) — the benchmark moved, not the market (the H-077 lesson). T0.1 mid 2.5c (was 4.0c), T0.0 mid 10.5c (was 22.5c). Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-16 (day-9): 4/9 legs orderbook-verified two-sided (was 7), mu -0.08% (was -0.05%), sigma 0.10, SSE 0.0022 vs Nov nowcast 0.1351% (UNCHANGED, checked 15:12Z) -> dev -0.2151pp, gap to Oct frozen mu -0.30pp. T0.3 lost its YES bid (ask 1c only, was 1/2c); upper-tail legs T0.2–T0.5 all lost YES bids (ask 1c only); T-0.3 lost its NO side. Fit rests on the four middle legs only (T-0.2 89.5, T-0.1 53.5, T0.0 22.5, T0.1 4.0). The ladder mu is frozen low and drifting DOWN, away from both anchors. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-13 (day-6): 8/9 legs orderbook-verified two-sided, mu -0.04% (unchanged, third straight day), sigma 0.11, SSE 0.0013 vs Nov nowcast 0.1351% (UNCHANGED, checked 15:12Z) -> dev -0.1751pp, gap to Oct frozen mu -0.26pp. The ladder mu is frozen at -0.04% while the nowcast sits at 0.1351% — anchored low, not converging up. T0.3 still 1/2c. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-15 (day-8): 7/9 legs orderbook-verified two-sided (was 8/9), mu -0.05% (unchanged), sigma 0.09 (was 0.11), SSE 0.0037 vs Nov nowcast 0.1351% (UNCHANGED, checked 15:12Z) -> dev -0.1851pp, gap to Oct frozen mu -0.27pp. Ladder mu frozen at -0.05% a second straight day; T0.3 still 1/2c. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-14 (day-7): 8/9 legs orderbook-verified two-sided, mu -0.05% (was -0.04%), sigma 0.11, SSE 0.0014 vs Nov nowcast 0.1351% (UNCHANGED, checked 15:12Z) -> dev -0.1851pp, gap to Oct frozen mu -0.27pp. The ladder mu moved DOWN slightly, still anchored low and not converging up. T0.3 still 1/2c. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-12 (day-5): 8/9 legs orderbook-verified two-sided (T-0.3 at 99/100 is a stub — its NO side is empty), mu -0.04% (was -0.03%), sigma 0.11, SSE 0.0078 vs Nov nowcast 0.1351% (UNCHANGED, checked 15:12Z) -> dev -0.1751pp, gap to Oct frozen mu -0.26pp. The ladder mu is still anchored near -0.04% while the nowcast sits at 0.1351%. T0.3 still 1/2c. METHOD CORRECTION this run: the first write fitted market-object BBOs, which are stubs on most ladder legs (see learnings.md 2026-11-12) — refit on orderbook-verified legs; the fit is unchanged without the stub leg. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-11 (day-4): 9/9 legs two-sided, mu -0.03% (was -0.02%), sigma 0.10 (was 0.14), SSE 0.0049 vs Nov nowcast 0.1351% (FELL from 0.1881%, checked 07:12 PT today) -> dev -0.1651pp, gap to Oct frozen mu -0.25pp. The ladder did NOT follow the nowcast down (mu moved 0.01pp while the nowcast moved 0.053pp), so the dev narrowed only because the nowcast fell toward the sticky ladder. T0.3 now 1/2c (was 2/5). Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-09 (day-2): 9/9 listed legs two-sided (ladder lists only T-0.3..T0.5), mu -0.02% (was +0.03%), sigma 0.18, SSE 0.0188 (worse than 0.0124) vs Nov nowcast 0.1881% -> dev -0.2081pp, gap to Oct frozen mu -0.24pp. The ladder moved AWAY from both anchors (T0.0 mid 65c -> 35c, T-0.1 72.5c -> 67.5c); the non-normal shape persists. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-10 (day-3): 9/9 legs two-sided, mu -0.02% (unchanged, third straight day at/below 0.03%), sigma 0.14 (was 0.18), SSE 0.0044 (fit improved as spreads tightened) vs Nov nowcast 0.1881% -> dev -0.2081pp, gap to Oct frozen mu -0.24pp. The ladder is still far below BOTH anchors and the mu is not converging up. Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  CONFIRMATION SATISFIED 2026-11-08 (a day early): the Nov ladder IS listed (market_find.py on the fresh index, rebuilt 15:56Z — KXCPI-26NOV, 107 matches, live books) AND the Nov nowcast is live (0.1881%). NOTE: the public series_ticker=KXCPI-26NOV probe returns 0 markets — but it also returns 0 for the live KXCPI-26OCT ladder, so the probe is NOT an existence test for this series; use market_find.py. OPENING read Nov 8: 9/14 legs two-sided, mu 0.03%, sigma 0.18, SSE 0.0124 (poor fit — the ladder is not normal-shaped; T0.2 spread 7c). Opening mu sits -0.158pp BELOW the nowcast AND -0.19pp BELOW the Oct frozen mu 0.22% — far from BOTH anchors, so the Oct-anchor prediction fails on the opening read (the literal >=0.03pp-from-nowcast bar is met but on the wrong side for the stated mechanism; flagged for the Nov 25 verdict). Row in results/h68_nov_cpi_mu.jsonl. Window to Nov 24, verdict Nov 25.
  2026-11-07 (probe): KXCPI-26NOV open markets = 0 — the Nov ladder is NOT listed yet (checked via series_ticker probe, prod client). Nov nowcast live: results/nowcast_state.json month 2026-11, cpi_mom 0.1881, core_mom 0.2041 (checked 2026-11-07T15:12Z). Confirmation still due Nov 9.
- **Verdict:** REJECTED 2026-11-25 — the mechanism (opening mu anchors on the Oct frozen mu ~0.21%) did not occur. Opening mu 0.03% (Nov 8) was 0.19pp BELOW the Oct frozen mu and 0.158pp below the Nov nowcast; the literal ≥0.03pp-from-nowcast bar was met but on the wrong side for the stated mechanism. The ladder then drifted further down to −0.15% while the nowcast fell to −0.001% (dev −0.149pp Nov 25). The dislocation vs the nowcast is real but is a different phenomenon — the center-leg fade already tested by H-092 — not the Oct-vintage anchor this entry predicted. M-06's Nov-ladder slot closes; the Dec ladder (H-088) is the next anchor test.

## H-069 — Live Senate race → seats ladder: the race-implied joint vs the ladder leg (the T-016 mechanism, standing test)
- **Status:** INCONCLUSIVE (2026-11-12 — window closed, no vol window ever fired; MS book closed on the call; see Verdict)
- **Prediction:** The seats-ladder legs (B45, E45, E46) lag the race-implied joint probabilities when a live race (MS, AK) moves on news or a call — the ladder reprices by less than the race move implies, or with a delay, because the race book and the ladder book are priced by different flows and nobody enforces the joint consistency in real time.
- **Mechanism:** R seats = 44 + (AK red? 1:0) + (MS red? 1:0), so P(R≤44) = P(AK blue AND MS blue), P(R=45) = P(AK red, MS blue) + P(AK blue, MS red), P(R=46) = P(AK red AND MS red). The race legs are thin retail books that move on news/calls; the ladder is a separate book. When the race moves, the ladder should move by the amount the joint arithmetic implies, but the ladder's makers don't wire the race books into their quotes. This is exactly the T-016 structure (a specific race + the seats total) as a standing test instead of a one-night trade.
- **Test:** Read the MS and AK race legs (SENATEMS-26-R/D, SENATEAK-26-R/D) and the ladder legs (B45, E45, E46) at each 2h watch + immediately after any race-leg move ≥5c (on vote counts, county results, or material race news). Compute the race-implied joint (independence baseline; a positive correlation between the races raises the B45 implied value further, so independence is the conservative lower bound). Metric: ladder leg mid − race-implied joint, in cents. Verdict bar: CONFIRM if |B45 dev| ≥5c persists across 2 reads during a vol window (a race-leg move ≥5c) or the ladder fails to move within 2h of a race-leg move ≥5c; REJECT if the ladder tracks the race-implied joint within 2c across 3+ reads including ≥1 vol window. Sample: daily reads + event reads. Free (Kalshi-only). NOTE (Vinny, 2026-11-05): the race CALL lags Kalshi — the market moves on vote counts/news before AP/DDHQ calls it, so the call is a lagging confirmation, not the event. The vol window is the race leg moving, not the call; by the call the race leg is already at ~100/0 and the race book is closing (H-061). The call feed (S-042) is the settlement confirmation, not the lag-test trigger.
- **Counterparty:** the ladder makers who quote B45/E45/E46 off the seats model, not the live race books; the race books are thin retail flow that moves on news the ladder makers don't track in real time.
- **Why it survives:** the joint consistency (race → seats) is a cross-book constraint that no single book enforces — the race books and the ladder book have different makers, different flows, and different update speeds. It survives while the races stay live and the ladder book stays slower than the race books. Falsifiable: if the ladder tracks the race-implied joint within 2c through a race call, the books are already consistent.
- **Economics:** a 5c dev on B45 (spread 2c, taker fee ~1.7c at 90c) nets ~1–2c after fees; at the probationary cap the position is small. The edge is the lag, not the level — the trade buys the ladder leg when the race move implies it should be higher, before the ladder catches up. Honest: this is a small, fast edge; the value is the mechanism, and the size is capped by the ladder's depth (B45 ask depth 24 contracts on read 1).
- **Trade shape:** BUY YES RSENATESEATS-27-B45 (or the deviating leg) at the executable ask when the race-implied joint exceeds the ladder mid by ≥5c net of fees, spread ≤3c, size at the probationary cap, route marketable via CA egress (Economics category). Or the mirror (buy NO) if the ladder sits above the race-implied value.
- **Catalyst:** the MS and AK race legs moving on vote counts, county results, or material race news (recount, affidavit ruling); the official call lags the market and is a confirmation, not the event.
- **Source:** Kalshi SENATEMS-26-R/D, SENATEAK-26-R/D, RSENATESEATS-27-B45/E45/E46 (prod client via CA egress). S-042 (race-call feed) as the event trigger.
- **Result:** 2026-11-12 (day-8, FINAL READ — NULL, window closes): MS RACE CALLED Nov 11 (AP 17:58 ET; NBC/CNN/DDHQ same evening; Hyde-Smith conceded; Colom +4,669, 49.2% vs 48.7%) and Kalshi FINALIZED SENATEMS-26-R/D Nov 11 23:04Z (R=no, D=yes; expiration_value "Scott Colom") — both MS books EMPTY this morning, no quotable legs. AK still active (R 0.7/0.8, D 99.2/99.3; R+D 100.0). Ladder (08:02 PT snapshot): B45 95.5, E45 3.5, E46 ask-only 1.0. The joint is UNCOMPUTABLE from live legs → NULL read (the H-061 pattern: the book closes on the call). Settlement-anchored MEMO only (not a scored read): MS D won ⇒ P(MS blue)=1; with AK D 99.25, implied B45 99.25 vs ladder 95.5 (memo dev -3.75c), E45 memo dev +2.75c. S-042/S-046 day-6 polls: AK still uncalled (Division Nov 12 report: Peltola 121,487 vs Sullivan 117,512, lead 3,975, 401/401 precincts; RCV tabulation Nov 18; certification Nov 25). NO vol window ever fired in 8 days (largest race-leg move 1.05c). Row in results/h69_race_seats.jsonl (signal null_ms_closed). VERDICT below.
  2026-11-11 (day-7, prod client): MS R 0.65 / D 99.3, AK R 0.95 / D 98.85 (both R+D sums ~99.9). Ladder (08:02 PT snapshot): B45 93.5, E45 2.5, E46 ask-only 1.0 (mid null). Race-implied (independence): P(R<=44) = 98.41, P(R=45) = 1.59, P(R=46) = 0.01. Deviations: B45 -4.91c, E45 +0.91c — the B45 dev is 0.09c inside the 5c bar, the closest the panel has come. The ladder FELL 95.5 -> 93.5 while the race-implied ROSE 96.53 -> 98.41 — the ladder is moving AWAY from the race-implied joint as the races converge to D. No >=5c race-leg move (largest move 1.05c, AK R); the vol window is STILL not triggered. S-042/S-046 day-5 polls: AK Peltola lead 637 -> 2,517 (Mon) -> 4,250 (Tue, 118,926 vs 114,676, ~87% counted, 401/403 precincts); ranked-choice analysis gives Peltola ~50.7% in the final round. MS Colom lead 2,536 -> 2,851 (Tue night); affidavit deadline passed 5pm Nov 10; counties certify Nov 13. Row in results/h69_race_seats.jsonl. Window to Nov 12, verdict Nov 13.
  2026-11-09 (day-5, prod client): MS R 1.5 / D 98.45, AK R 2.65 / D 97.25 (both R+D sums ~99.9). Ladder (08:02 PT snapshot): B45 93.5, E45 4.5, E46 ask-only 1.0 (mid null). Race-implied (independence): P(R<=44) = 95.74, P(R=45) = 4.07, P(R=46) = 0.04. Deviations: B45 -2.24c, E45 +0.43c — within the 5c bar (B45 dev widened from -0.56c as the ladder fell 94.5 -> 93.5 while the implied rose). No >=5c race-leg move (MS R -0.5c, AK R -0.35c); the vol window is STILL not triggered. S-042/S-046 day-3 polls (results/s42_race_calls.json, results/s46_vote_counts.json): NEITHER race called; counts frozen a third straight day (MS +2,574 / 97.36%, AK +637 / 74%). Next updates: AK batch Tue Nov 10, MS affidavit/mail deadline Tue Nov 10 5pm. S-048 trial day-1 (PARTIAL, results/s48_county_remaining.json): MS county affidavit splits recorded (Lafayette 142-60 Colom, Oktibbeha 401-96 Colom — the remaining affidavit pile leans strongly D); AK county decomposition unavailable until the Nov 10 update. Row in results/h69_race_seats.jsonl. Window to Nov 12, verdict Nov 13.
  2026-11-10 (day-6, prod client): MS R 1.0 / D 98.5, AK R 2.0 / D 98.0 (both R+D sums ~99.9). Ladder (08:02 PT snapshot): B45 95.5, E45 3.5, E46 ask-only 1.0 (mid null). Race-implied (independence): P(R<=44) = 96.53, P(R=45) = 2.95, P(R=46) = 0.02. Deviations: B45 -1.03c, E45 +0.55c — within the 5c bar. No >=5c race-leg move (MS R -0.5c, AK R -0.65c); the vol window is STILL not triggered. S-042/S-046 day-4 polls: NEITHER race called; MS Colom +2,536 (was +2,574), AK Peltola +637 unchanged; AK Nov 10 batch pending, MS affidavit deadline 5pm today. Row in results/h69_race_seats.jsonl. Window to Nov 12, verdict Nov 13.
  2026-11-08 (day-4, prod client): MS R 2.0 / D 98.0, AK R 3.0 / D 97.0. Ladder (08:02 PT snapshot): B45 94.5, E45 4.5, E46 ask-only 1.0 (mid null). Race-implied (independence): P(R<=44) = 95.06, P(R=45) = 4.88, P(R=46) = 0.06. Deviations (ladder - implied): B45 -0.56c, E45 -0.38c, E46 null — the tightest tracking yet. No >=5c race-leg move (MS R +1.0c since Nov 7); the vol window is still not triggered. S-042/S-046 day-2 polls: neither race called; counts frozen (MS +2,574 / 96.9%, AK +637 / 74%). Row in results/h69_race_seats.jsonl. Window to Nov 12, verdict Nov 13.
  2026-11-06 (day-2, morning read — prod client, ~09:06 PT, reusing price_watch.py eval_h069): MS R 1.75 / D 98.15; AK R 2.65 / D 97.15. Ladder: B45 93.5, E45 4.5, E46 1.5. Race-implied (independence, direct from each leg's own mid): P(R≤44) = 95.35c; P(R=45) = 4.30c; P(R=46) = 0.05c. Deviations (ladder − implied): B45 −1.85c, E45 +0.20c, E46 +1.45c — all within the 5c bar, no trade. Race legs moved DOWN since Nov 5 13:48 PT (MS R −1.0c, AK R −2.2c — D more likely in both), lifting the race-implied B45 to 95.35c; the ladder followed (92.5 → 93.5) but not fully. No ≥5c race-leg move, so the vol-window trigger has NOT fired. NOTE: the lab-VM h69 file was frozen at Nov 5 21:48 UTC because the hibernation watcher (price_watch.py) moved to the GCP VM Nov 5 23:32 UTC — its live log is on the GCP VM, not here; this manual read is the day-2 panel row. Row in results/h69_race_seats.jsonl (run morning-0846).
  2026-11-07 (day-3, morning read — 08:00 PT snapshot): MS R 1.0 / D 99.0; AK R 3.0 / D 97.0. Ladder: B45 95.5 (bid 95/ask 96), E45 2.5 (bid 2/ask 4), E46 ask-only 1.0 (no bid → mid/dev null). Race-implied (independence): P(R≤44) = 96.03c; P(R=45) = 3.94c; P(R=46) = 0.03c. Deviations: B45 −0.53c, E45 −1.44c — the ladder is now tracking the race-implied joint within ~1.5c on both legs, the tightest read yet. No ≥5c race-leg move, so the vol window has STILL not triggered. S-042 day-1 poll (results/s42_race_calls.json): NEITHER race called as of Nov 7 06:30 ET — MS Colom (D) leads Hyde-Smith (R) by 2,574 (49.1% vs 48.8%, 96.9% counted, 12–20k affidavit ballots out, affidavit ID deadline Nov 10, counties certify Nov 13); AK Peltola (D) leads Sullivan (R) by 637 (48.0% vs 47.7%, ~74% counted, ~60k ballots out, next count Nov 9–10, ranked-choice tabulation Nov 18). WINDOW NOTE: the AK ranked-choice tabulation (Nov 18) and MS certification (Nov 13) both fall AFTER H-069's Nov 12 window close — the vol window may close before either race is called; the verdict (Nov 13) will rest on the race-leg moves, not the calls, per Vinny's Nov 5 correction. Row in results/h69_race_seats.jsonl (run morning-0846).
- **Verdict:** INCONCLUSIVE (2026-11-12) — the test was unpowered by design: the vol window (a race-leg move ≥5c) never fired in 8 days, so neither bar could be scored. The CONFIRM bar needed |B45 dev| ≥5c across 2 reads DURING a vol window; the REJECT bar needed tracking within 2c across 3+ reads INCLUDING ≥1 vol window. The panel tracked tightly when it could be scored (5 of 7 reads within 2c on B45; E45 within ±1.5c throughout; the closest approach was -4.91c on Nov 11, 0.09c inside the bar) — but a lag test with no trigger is a test of the trigger's base rate, not of the lag (the H-028/H-063 lesson, third instance). The MS call landed Nov 11 after the morning read and the book closed before the window's final read, so the settlement move itself is unobservable at this cadence — the call lagged the market by days (race legs sat at 0.65/0.95 on Nov 11 morning, pricing D at ~99% before the call), consistent with Vinny's Nov 5 correction. The T-016 mechanism stands as a one-night trade, not as a standing test: a standing version needs a live race whose legs actually move ≥5c, i.e. a closer race with real count volatility, not a frozen count. Lesson in learnings.md.

## H-070 — Oct CPI print → Dec hike leg: does the policy leg reprice on the data (vol = Nov 10 print)
- **Status:** INCONCLUSIVE (2026-11-20 — one scored release, straddling the bar; the minutes window unscored; see Verdict)
- **Prediction:** The Dec hike leg (KXFEDDECISION-26DEC-H25) under-reacts to the Oct CPI print on Nov 10 — the CPI ladder reprices immediately on the print (it's the print's own market), but the Fed leg moves less, or with a delay, because the Fed book's makers don't wire the CPI print into the hike probability in real time. The print is a component (inflation data) that causally feeds the policy decision (the aggregate), and the two books are priced by different flows.
- **Mechanism:** The Oct CPI m/m print (Nov 10, 08:30 ET) is the last inflation data before the Dec FOMC (Dec 8–9). A hotter print raises the hike probability; a cooler print lowers it. The CPI ladder is the print's own market — it settles on the print, so it reprices instantly and completely. The Fed hike leg is a different book with different makers; it should move on the print, but the move requires the Fed makers to map the print into a hike probability, which they do more slowly and less completely than the CPI book. The gap between the CPI-implied hike move and the Fed leg's actual move is the edge. This is the T-016 mechanism applied to data → policy: a component (the print) causally feeds an aggregate (the hike decision), and the two are priced by different flows.
- **Test:** Baseline (Nov 5): CPI ladder T0.1 94.5, T0.2 56.5, T0.3 14.5, T0.4 2.5; Dec H25 66.5c, H0 32.5c; FedWatch hike 82.7% (Nov 4 fallback row). On Nov 10: read the CPI ladder + the Dec hike leg immediately after the print (05:35 PT one-time read) and at the 07:12 PT watch, plus the fresh FedWatch row. Compute ΔKalshi (post-print H25 − pre-print H25) and ΔFedWatch (post-print hike % − pre-print hike %). Metric: the Kalshi move as a fraction of the futures move. Verdict bar: CONFIRM if |ΔKalshi| < 50% of |ΔFedWatch| while |ΔFedWatch| ≥5c (Kalshi under-reacts to the print vs futures), or if ΔKalshi has the opposite sign to ΔFedWatch; REJECT if |ΔKalshi| ≥80% of |ΔFedWatch| (Kalshi tracks futures on the print). Second vol window: FOMC minutes Nov 18, 14:00 ET, same design (minutes tone → hike leg vs futures). Sample: 2 releases. Free (Kalshi-only).
- **Counterparty:** the Fed-book makers who price the hike leg off the FedWatch/futures consensus, not the live CPI print; the CPI book is the print's own market and reprices instantly.
- **Why it survives:** the CPI print and the Fed decision are priced by different books with different makers and different update speeds — the Fed book doesn't reprice on the print in real time because its makers wait for the futures market to move first. It survives while the Fed book stays slower than the CPI book around prints. Falsifiable: if the Fed leg moves ≥80% of the futures move within 2h of the print, the books are already linked.
- **Economics:** a lag of 5c+ on the Dec hike leg (spread 1c, taker fee ~2c at 67c) nets ~2–3c after fees; at the probationary cap (~9 contracts) that's ~$0.20–0.30. The edge is the lag window (minutes to 2h), so the trade must fire fast. Honest: this is a small-sample test by design (2 releases); the value is the mechanism, and a confirm here justifies a standing release-day screen.
- **Trade shape:** BUY YES KXFEDDECISION-26DEC-H25 (if the print is hot and the leg hasn't moved) or BUY YES H0 (if the print is cool and the leg hasn't moved), at the executable ask, spread ≤2c, size at the probationary cap, route marketable via CA egress (Economics category). Fires only if the Fed leg is ≥5c behind the futures-implied move within 2h of the print.
- **Catalyst:** Oct CPI print Nov 10, 08:30 ET; FOMC minutes Nov 18, 14:00 ET.
- **Source:** Kalshi KXCPI-26OCT ladder + KXFEDDECISION-26DEC-H25/H0 (prod client via CA egress); S-015 (Cleveland Fed nowcast) as the print anchor (Oct nowcast frozen 0.2421).
- **Result:** 2026-11-20 (VERDICT DAY, final levels — results/h70_cpi_fed_baseline.jsonl): Dec H25 90.5c (bid 90/ask 91, 08:03 PT snapshot; −1.0c vs Nov 19 91.5c), H0 6.5c (was 3.5c — up 3.0c as H25 fell), Jan H25 58.5c (was 61.5c), Mar H25 50.0c (was 61.0c, 6c spread). ZQ Dec hike 93.5% (last_good Nov 18, stale — FedWatch pull skipped, 6 consecutive failures). No new ratio observation; the panel closes with ONE scored release (CPI, below). Verdict below.
  2026-11-19 (progress note, post-minutes drift): Dec H25 91.5c (bid 91/ask 92, spread 1c, 08:03 PT snapshot; -1.0c vs Nov 18 pre-minutes 92.5c), H0 3.5c (was 2.5c); Jan H25 61.5c (was 60.5c), Mar H25 61.0c (unchanged, direct prod reads). ZQ Dec hike 93.5% (FRESH Nov 18 close, pulled this run — was 95.5% Nov 16). MINUTES WINDOW (scored from the 2h snapshots, results/h70_cpi_fed_baseline.jsonl): Dec H25 fell 1.0c in 13 min post-release (92.5 → 91.5) and 2.0c by +2h (90.5); ZQ fell 2.0pp over the 2-day window containing the minutes — direction agrees, ratio UNSCORED (2-day ZQ window vs 2h Kalshi window, a basis mismatch). Does not count toward the 2-print confirm bar. Window to Nov 19, verdict Nov 20.
  2026-11-18 (progress note, no release): Dec H25 92.5c (bid 92/ask 93, spread 1c, 08:03 PT snapshot; +3.0c vs Nov 17 89.5c), H0 2.5c (was 5.5c); Jan H25 60.5c (was 61.0c), Mar H25 61.0c (was 63.5c, direct prod reads). ZQ Dec hike 95.5% (Nov 16 close, stale — FedWatch cached-failure rule, 5 consecutive failures, pull skipped). No new ratio observation; FOMC minutes TODAY 2pm ET / 11am PT — pre-minutes levels only. Window to Nov 19, verdict Nov 20.
  2026-11-17 (progress note, no release): Dec H25 89.5c (bid 89/ask 90, spread 1c, 08:02 PT snapshot; +1.0c vs Nov 16 88.5c), H0 5.5c; Jan H25 61.0c, Mar H25 63.5c (direct prod reads). ZQ Dec hike 95.5% (Nov 16 close, FRESH — the S-047 row was pulled by the GCP watcher and copied into the lab file). No new ratio observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-16 (progress note, no release): Dec H25 88.5c (bid 88/ask 89, spread 1c, 08:03 PT snapshot; +1.5c vs Nov 15 87.0c), H0 4.5c; Jan H25 61.0c, Mar H25 60.0c (direct prod reads). ZQ Dec hike 88.5% (Nov 13 close, STALE — FedWatch cached-failure rule, skip the pull). No new ratio observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-13 (progress note, no release): Dec H25 91.5c (bid 91/ask 92, 08:03 PT snapshot; +2.0c vs the Nov 12 close 89.5c), H0 2.5c; Jan H25 58.5c, Mar H25 58.0c (direct prod reads — the back legs keep climbing toward Dec). No new ratio observation; the PPI print is H-082's window, not this test's. Next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-15 (progress note, no release): Dec H25 87.0c (bid 86/ask 88, spread 2c — widened from 1c; was 88.5c Nov 14), H0 3.5c; ZQ Dec hike 88.5% (Nov 13 close, stale — FedWatch cached-failure rule, skip the pull). No new ratio observation; next release = FOMC minutes Nov 18, 2pm ET (verified via web search today). Window to Nov 19, verdict Nov 20.
  2026-11-14 (progress note, no release): Dec H25 88.5c (bid 88/ask 89, 08:03 PT snapshot; -3.0c vs Nov 13 91.5c), H0 3.5c; Jan H25 58.0c, Mar H25 59.5c (direct prod reads). ZQ Dec hike 88.5% (Nov 13 close, S-047). No new ratio observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-12 (progress note, no release): Dec H25 89.5c (bid 89/ask 90, 08:02 PT snapshot; +4.0c vs Nov 11), H0 4.5c; Jan H25 58.0c (bid 57/ask 59 — up from 35.5c post-print and 20.0c pre-print), Mar H25 57.5c (bid 57/ask 58). No new ratio observation; the term structure keeps compressing (Jan was 23.5c on Nov 5). FedWatch Nov 11 close: Dec hike 87.3% / 12.7% in the 4.25–4.50% bucket. Next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-11 (SCORED observation — results/h70_cpi_fed_baseline.jsonl): Nov 10 ZQ close landed (fedwatch_fallback.py, S-047 day-3 pull): FedWatch Dec hike 84.0 -> 92.0% (+8.0pp); Kalshi Dec H25 79.5 -> 86.0c at the 05:36 PT one-time read (+6.5c) and 85.5c at the 07:59 PT snapshot (+6.0c) — 81% / 75% of the futures move vs the >=80% REJECT bar. MARGINAL: the 05:36 read clears the bar by 1pp, the 07:59 read misses it by 5pp. Recorded honestly; no verdict forced on a 1pp margin. Window to Nov 19, verdict Nov 20; second release = FOMC minutes Nov 18.
  2026-11-09 (pre-print levels, no scored read until the Nov 10 print): Dec H25 79.5c (+13.0c vs the Nov 5 baseline 66.5c), H0 19.5c; FedWatch STALE at Nov 6 (hike 76.3%, -6.4pp vs the Nov 4 fallback 82.7% — no fresh pull, cached-failure rule, 3 consecutive failures). CPI ladder: T0.1 94.5 (flat), T0.2 56.0 (-0.5c), T0.3 9.5 (-5.0c), T0.4 ask-only 1c (mid null). Row in results/h70_cpi_fed_baseline.jsonl. First post-print read: the 05:35 PT one-time read + the 07:12 PT watch, Nov 10.
  2026-11-10 (PRINT DAY): Oct CPI printed HOT — headline +0.4% m/m (forecast 0.3%), core +0.3% (forecast 0.2%), BLS 8:30 ET; surprise +0.1pp both legs (S-049). Pre-print Dec H25 79.5c -> post-print 86.0c (05:36 PT one-time read) / 85.5c (07:59 PT snapshot): dKalshi +6.5c / +6.0c in the hike direction. dFedWatch PENDING: pre-print 84.0% (Nov 9 fallback row); the Nov 10 ZQ close lands Nov 11 — the ratio and the verdict-bar check score tomorrow. The 13:36Z row's ratio 15.0 is vs the Nov 5 baseline, not the print window — superseded by the print-window row. CPI ladder settled on the print (T0.3 YES = 100, print 0.4% >= 0.3%). Row in results/h70_cpi_fed_baseline.jsonl.
  2026-11-05 (baseline, pre-print): CPI ladder T0.1 94/95 (mid 94.5), T0.2 56/57 (mid 56.5), T0.3 14/15 (mid 14.5), T0.4 2/3 (mid 2.5) — H-064 day-2 read. Dec H25 66/67 (mid 66.5), H0 32/33 (mid 32.5) — H-067 day-1 read. FedWatch hike 82.7% (Nov 4 fallback row). The print lands Nov 10 08:30 ET; the first post-print read is the 05:35 PT one-time read + the 07:12 PT watch.
- **Verdict:** INCONCLUSIVE (2026-11-20) — the panel holds ONE scored release: the Nov 10 CPI print moved FedWatch +8.0pp and Kalshi +6.5c (05:36 read, 81% of the futures move — clears the ≥80% REJECT bar by 1pp) / +6.0c (07:59 read, 75% — misses it by 5pp). The two timestamps of the single release straddle the bar, so no verdict is forced on a 1pp margin; the second release (FOMC minutes Nov 18) is UNSCORED — the ZQ benchmark moves on a 2-day window while the Kalshi read is 2h, a basis mismatch, and the minutes window was never wired with a post-release Jan/Mar read (the Nov 19 learnings lesson). CONFIRM needs |ΔKalshi| <50% of |ΔFedWatch|; REJECT needs ≥80% — neither is met on a one-release panel. The print-response mechanism is unpowered as designed here, not disproved: the family needs an intraday ZQ benchmark (or a same-window close) and a wired post-release read that names its legs before the next release (Core PCE Nov 25, payrolls Dec 4). Lesson in learnings.md.

## H-071 — Fed term structure: the Jan hike leg lags the Dec leg on a release (vol = CPI print + FOMC minutes)
- **Status:** INCONCLUSIVE (2026-11-20 — one scored release, beta 2.38 against the lag; the minutes beta unscorable; see Verdict)
- **Prediction:** When the Dec hike leg moves on a scheduled release (CPI print Nov 10, FOMC minutes Nov 18), the Jan hike leg moves by less than the Dec move implies — the back leg lags the front leg because the Jan book is thinner and its makers wait for the Dec book to settle before repricing. The Dec and Jan legs are linked by the Fed's path (a Dec hike changes the Jan hike probability), and the two are priced by different flows.
- **Mechanism:** The Fed's path links the meetings: if Dec hikes, Jan is less likely to hike again (the Fed rarely hikes two meetings in a row), so a Dec hike move should move Jan in a specific direction (down if Dec hikes, up if Dec holds). The Dec leg is the liquid front book (66.5c, 1c spread, deep); the Jan leg is thinner (23.5c, 1c spread). When a release moves Dec, the Jan makers should reprice by the path-implied amount, but they lag because they wait for Dec to settle. The Jan-on-Dec beta (ΔJan / ΔDec) measures the lag: a beta near 0 means the back leg doesn't move; a beta near the path-implied value means it's linked.
- **Test:** Baseline (Nov 5): Dec H25 66.5c, Jan H25 23.5c, Mar H25 48.5c. On Nov 10 (CPI print) and Nov 18 (FOMC minutes): read Dec/Jan/Mar hike legs before the release and after (05:35 PT one-time read + 07:12 PT watch for the print; 14:00 ET minutes + next watch). Compute the Jan-on-Dec beta (ΔJan / ΔDec) and the Mar-on-Dec beta. Verdict bar: CONFIRM if the Jan beta is <0.3 on 2 releases while Dec moves ≥5c (the back leg lags); REJECT if the Jan beta is 0.5–1.0 on both releases (the back leg tracks). Sample: 2 releases. Free (Kalshi-only).
- **Counterparty:** the Jan-book makers who price off the Dec book with a delay; the Dec book is the liquid front leg that moves first.
- **Why it survives:** the Dec and Jan books have different makers and different liquidity — the Jan book is thinner and its makers wait for the Dec book to settle, so the back leg lags the front leg around releases. It survives while the Jan book stays thinner than the Dec book. Falsifiable: if the Jan beta is 0.5–1.0 on both releases, the books are already linked.
- **Economics:** a Jan lag of 5c+ (spread 1c, taker fee ~1.7c at 24c) nets ~2–3c after fees; at the probationary cap the position is small. The edge is the lag window. Honest: two releases is a small sample; the test is a pilot for a standing term-structure screen.
- **Trade shape:** BUY YES KXFEDDECISION-27JAN-H25 (if Dec moves toward hike and Jan hasn't) or BUY YES H0, at the executable ask, spread ≤2c, size at the probationary cap, route marketable via CA egress (Economics category). Fires only if the Jan leg is ≥5c behind the Dec-implied move within 2h of a release.
- **Catalyst:** Oct CPI print Nov 10, 08:30 ET; FOMC minutes Nov 18, 14:00 ET.
- **Source:** Kalshi KXFEDDECISION-26DEC-H25, -27JAN-H25, -27MAR-H25 (prod client via CA egress).
- **Result:** 2026-11-20 (VERDICT DAY, final levels — results/h71_fed_term.jsonl): Dec H25 90.5c (bid 90/ask 91, 08:03 PT snapshot; −1.0c vs Nov 19 91.5c), Jan H25 58.5c (bid 58/ask 59; −3.0c vs Nov 19 61.5c), Mar H25 50.0c (bid 47/ask 53, 6c spread; −11.0c vs Nov 19 61.0c). No new beta observation; the panel closes with ONE scored release (CPI, below) and the minutes beta unscorable. Verdict below.
  2026-11-19 (progress note, post-minutes drift): Dec H25 91.5c (-1.0c vs Nov 18 pre-minutes), Jan H25 61.5c (+1.0c), Mar H25 61.0c (unchanged, direct prod reads) — the back legs diverged from Dec again on drift (Jan +1.0c while Dec -1.0c; drift betas unscored). MINUTES BETA UNSCORABLE: no Jan/Mar read exists within the Nov 18 minutes window — the 2h snapshots carry Dec legs only and the 2h watch-reads carry no Fed legs. The M-05 falsification slot (Jan beta <1.0 on minutes revives the lag) remains UNTESTED. Window to Nov 19, verdict Nov 20.
  2026-11-18 (progress note, no release): Dec H25 92.5c (+3.0c vs Nov 17), Jan H25 60.5c (-0.5c), Mar H25 61.0c (-2.5c, direct prod reads) — the back legs did NOT follow Dec's +3.0c jump (Jan/Mar flat-to-down on drift, unscored). No new beta observation; FOMC minutes TODAY 2pm ET / 11am PT — pre-minutes levels only. Window to Nov 19, verdict Nov 20.
  2026-11-17 (progress note, no release): Dec H25 89.5c, Jan H25 61.0c (bid 60/ask 62, unchanged), Mar H25 63.5c (bid 62/ask 65, +3.5c vs Nov 16 60.0c; direct prod reads) — the back legs diverged from Dec today (Jan 0.0c, Mar +3.5c while Dec +1.0c; drift betas unscored). No new beta observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-16 (progress note, no release): Dec H25 88.5c, Jan H25 61.0c, Mar H25 60.0c (direct prod reads) — the back legs moved with Dec today (Jan +1.0c, Mar +0.5c while Dec +1.5c; drift betas Jan-on-Dec 0.67, Mar-on-Dec 0.33, unscored). No new beta observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-13 (progress note, no release): Dec H25 91.5c, Jan H25 58.5c, Mar H25 58.0c (direct prod reads) — the back legs keep climbing toward Dec (Jan +0.5c, Mar +0.5c while Dec +2.0c). No new beta observation; next release = FOMC minutes Nov 18. PPI PRINT BETA (unscored observation, not in this test's windows): on the Nov 13 PPI print Dec +2.0c (89.5 → 91.5) vs Jan +0.5c (58.0 → 58.5) → Jan beta 0.25 — the Jan leg UNDER-moved Dec on PPI, the opposite of the CPI print's over-move (beta 2.38). M-05's falsification note: a beta <1.0 on a second print revives the lag as stated; the minutes window (Nov 18) is the designed second observation. Window to Nov 19, verdict Nov 20.
  2026-11-15 (progress note, no release): Dec H25 87.0c, Jan H25 60.0c (was 58.0c), Mar H25 59.5c (unchanged, direct prod reads) — the back legs diverged from Dec today (Jan +2.0c, Mar 0.0c while Dec -1.5c; drift betas unscored). No new beta observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-14 (progress note, no release): Dec H25 88.5c, Jan H25 58.0c, Mar H25 59.5c (direct prod reads) — the back legs diverged from Dec today (Jan -0.5c, Mar +1.5c while Dec -3.0c; drift betas unscored). No new beta observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-12 (progress note, no release): Dec H25 89.5c, Jan H25 58.0c, Mar H25 57.5c — the back legs keep climbing toward Dec (Jan +22.5c since the post-print read, Mar +19.5c) while Dec eased +4.0c. No new beta observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-11 (progress note, no release): Dec H25 85.5c, unchanged from the Nov 10 morning snapshot. No new beta observation; next release = FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-09 (pre-print levels, no scored release read until Nov 10): Dec H25 79.5c, Jan H25 20.0c (19/21, 2c spread), Mar H25 36.0c (35/37, 2c spread). Deltas vs the Nov 5 baseline: Dec +13.0c, Jan -3.5c, Mar -12.5c — the back legs moved OPPOSITE to Dec pre-print (betas -0.27 / -0.96), the 'a Dec hike makes later hikes less likely' term-structure logic playing out as drift. The verdict-bar betas apply only on release days (Nov 10 CPI, Nov 18 minutes); today's betas are drift, not a scored observation. Row in results/h71_fed_term.jsonl.
  2026-11-10 (PRINT DAY): print-window betas (Nov 9 pre-print Dec 79.5 / Jan 20.0 / Mar 36.0 -> 05:36 PT post-print Dec 86.0 / Jan 35.5 / Mar 38.0): Jan beta 2.38, Mar beta 0.31 — the back leg OVER-moved (Jan +15.5c vs Dec +6.5c), not a lag; the hot print repriced a second hike. The 13:36Z row's 0.62/-0.54 betas are vs the Nov 5 baseline and are superseded. Follow-up 08:51 PT: Dec 85.5 / Jan 48.0 / Mar 53.0 — betas vs pre-print Jan 4.67 / Mar 2.83; the back legs KEPT rising while Dec eased -0.5c. No lag at either timestamp. Row in results/h71_fed_term.jsonl. Second release: FOMC minutes Nov 18.
  2026-11-05 (baseline, prod client ~10:00 PT): Dec H25 66/67 (mid 66.5), Jan H25 23/24 (mid 23.5), Mar H25 46/51 (mid 48.5, 5c spread). The term structure is sensible: Jan low (a Dec hike makes a Jan hike less likely), Mar higher (more time). The first release test is the Nov 10 CPI print.
- **Verdict:** INCONCLUSIVE (2026-11-20) — the panel holds ONE scored release: the Nov 10 CPI print's Jan beta is 2.38 (Jan +15.5c vs Dec +6.5c) — the back leg OVER-moved, the opposite of the lag prediction — and the follow-up read (08:51 PT) is worse (Jan beta 4.67, Mar 2.83; the back legs kept rising while Dec eased). The second release (FOMC minutes Nov 18) is UNSCORABLE: no Jan/Mar read exists in the window, so the M-05 falsification slot (Jan beta <1.0 on minutes revives the lag) stays untested. CONFIRM needs beta <0.3 on 2 releases; REJECT needs 0.5–1.0 on both — neither bar is met on a one-release panel, and the one scored beta argues AGAINST the lag (it over-moved). The PPI observation (Nov 13, unscored: Jan beta 0.25, Dec +2.0c vs Jan +0.5c) points the other way but sits outside this test's windows. The verdict is INCONCLUSIVE (unpowered + one release against), not a lag confirmation: the term-structure question moves to H-101 (drift independence, live) and H-096 (Jan print-response, live), both of which score the back legs on the PCE/payrolls prints with the reads wired. Lesson in learnings.md.

---

## H-072 — BTC daily close ladder vs Deribit options-implied distribution (Flash winner #1, 2026-11-06; trade-track)
- **Proposed:** 2026-11-06
- **Status:** CONFIRMED (2026-11-14 — literal bar met: 3 of 7 days |sigma dev| ≥20% with a tail leg ≥5c; the mechanism splits — 2 weekend compressions + 1 crash-day expansion; see Verdict)
- **Market(s):** KXBTCD daily-close ladder (14:00 ET close); Deribit BTC options (S-041)
- **Hypothesis:** the Kalshi BTC daily-close ladder's implied sigma deviates from the Deribit IV-implied (time-scaled) sigma by ≥20% on ≥3 of 7 days, with ≥1 tail leg ≥5c from its Deribit-implied probability — the two venues disagree on BTC vol.
- **Mechanism:** Deribit's options IV is the institutional vol benchmark; Kalshi's daily ladder is a retail binary book. The options vol surface determines the distribution of the daily close; the ladder's legs are binaries on that close. If the venues disagree on vol, the tail legs are mispriced. (Component: Deribit options-implied distribution; aggregate: Kalshi daily-close ladder; vol window: each day's 14:00 ET close.) Flash red-team carried as falsification pressure: Deribit IV is a continuous lognormal terminal price while Kalshi settles on a discrete 14:00 ET print — jump/pin risk and the discrete settlement may explain a sigma gap; the test measures the gap, not the cause.
- **Test:** daily Nov 7–13, read at a FIXED time (morning, ~09:00 PT — the time-scaling needs a consistent T). Fit a normal to the $100-step two-sided legs near the ATM (fit_normal; the $500-interval legs are one-sided except the ATM leg). Benchmark: the Deribit IV-implied daily move for the expiry after the close (7NOV26 for the Nov 6 close), time-scaled by sqrt(T/24h) where T is the hours from the read to the 14:00 ET close. Metric: sigma_dev_pct = (Kalshi sigma − scaled Deribit sigma)/scaled Deribit sigma. Verdict bar: CONFIRM if |sigma_dev_pct| ≥20% on ≥3 of 7 days AND ≥1 tail leg sits ≥5c from its Deribit-implied probability on those days; REJECT if |sigma_dev_pct| ≤10% on ≥5 of 7 days. Sample: 7 daily closes. Free (Kalshi + S-041 Deribit).
- **Counterparty:** Kalshi BTC daily retail flow + a thin maker set on the daily ladder; the other side is the Deribit institutional vol market. **Why-it-survives:** the Deribit IV surface is professional vol pricing that nobody wires into a Kalshi daily binary; the two venues price the same underlying from different data (options vol vs retail binary flow). **Economics:** a 5c dev on a tail leg at ~20c, spread 1c, taker fee ~1c at 20c; at the probationary cap (~32 contracts, $6.50 max loss) a clean 5c move nets ~$0.96 after fees and spread.
- **Trade shape:** anchor leg KXBTCD-26NOV0614-T75799.99 (bid 47/ask 48, spread 1c, verified Nov 6 — note the mid moved 47.5 → 28.5 → 48.5 intraday as BTC moved; the ATM leg tracks the index); trade the tail leg whose implied probability deviates ≥5c from its Deribit-implied probability, side per the dev direction, route marketable via the CA-egress prod client. (Category check at first read — crypto is not in the restricted list, but verify before any order.)
- **Catalyst:** daily 14:00 ET BTC close; Deribit IV updates intraday.
- **Source:** S-041 (Deribit, TRIAL — this is its consumption; trial bar is a KXBTCD leg-vs-implied-distribution read).
- **Result:** 2026-11-13 (day-7, FINAL READ — results/h72_btc_deribit.jsonl): Deribit pull: index $68,557.75 (crashed -$3,133 overnight); 14NOV26 ATM IV 33.15% (was 41.62%, -8.47pp — an IV-crush day). Event KXBTCD-26NOV1317 (closes 17:00 ET, verified from the market object). 14 orderbook-verified two-sided legs; fit mu $68,557.75, sigma $750, SSE 0.0056. T=4.917h, time-scaled Deribit move $538.4, sigma dev +39.3% — the ladder runs WIDER than Deribit, the OPPOSITE sign to the weekend compressions. Max tail dev vs Deribit +6.93c at T68999.99 (>=5c ✓). Panel: -35.6, -39.5, +2.1, +8.6, -0.5, -1.6, +39.3 → 3 of 7 days above the >=20% bar AND a tail leg >=5c — the LITERAL confirm bar is met, but the day-7 dev is an expansion, not a compression, so the mechanism the hypothesis names (the ladder compresses vs Deribit) is NOT what day 7 shows. VERDICT Nov 14 must adjudicate: literal CONFIRM vs sign-flipped reading (the H-078 split already explains days 1–2 as a weekend artifact; day 7 is a Friday crush day). T-017 draft stays DRAFT (Argon EXIT).
  2026-11-12 (day-6, SCORED — results/h72_btc_deribit.jsonl; CORRECTED fit): Deribit pull: index $71,690.96 (crashed -$2,430 overnight); 13NOV26 ATM IV 41.62% (was 37.67%). Event KXBTCD-26NOV1217 (closes 17:00 ET, verified from the market object). 19 orderbook-verified two-sided legs; fit mu $71,700, sigma $700, SSE 0.0043. T=4.976h, time-scaled Deribit move $711.1, sigma dev -1.6% — inside the tracking band. Max tail dev +2.52c at T71249.99. NEITHER confirm-bar part met on day 6. Panel: 2 of 6 days above bar (needs >=3 of 7 — one day left, Nov 13). METHOD CORRECTION: the first write fitted market-object BBOs (stubs on 61/80 legs — see learnings.md 2026-11-12); refit on orderbook-verified legs. T-017 draft stays DRAFT (Argon EXIT).
  2026-11-11 (day-5, SCORED — results/h72_btc_deribit.jsonl): Deribit pull: index $74,121.15 (bounced +$1,262 overnight); 12NOV26 ATM IV 34.38% (was 42.67% for 11NOV26). Event KXBTCD-26NOV1117 (closes 17:00 ET, verified from the market object). 14 two-sided $250-step legs; fit mu $74,200, sigma $600, SSE 0.0029. T=4.907h, time-scaled Deribit move $603.1, sigma dev -0.5% — essentially no gap, the closest read yet. Max tail dev +5.54c at T73999.99 (the ATM leg — a fit residual, not a tail dislocation). NEITHER confirm-bar part met on day 5. Panel: 2 of 5 days above bar (needs >=3 of 7 — still reachable, 2 days left). T-017 draft stays DRAFT (Argon EXIT); the day-3/4/5 misses show the compression is not persistent.
  2026-11-09 (day-3, SCORED — results/h72_btc_deribit.jsonl): Deribit pull #4 (S-041): index $74,979.23; 10NOV26 ATM IV 36.09% (strike 75000; C/P agree — parity exact). Event KXBTCD-26NOV0917 (closes 17:00 ET, verified from the market object; the 0912 event closed 12:00 ET). 12 two-sided $100/$250-step legs, 1c spreads; fit mu $75,000, sigma $660, SSE 0.0019. T=5.001h, time-scaled Deribit move $646.5, sigma dev +2.1% (essentially no gap — vs -35.6% day-1, -39.5% day-2), max tail dev +2.65c at T74749.99. NEITHER confirm-bar part met on day 3. Panel: 2 of 3 days above bar (needs >=3 of 7 — still reachable, 4 days left). T-017 NOTE: the day-3 miss shows the compression is not persistent — the draft stays DRAFT (Argon EXIT already); the full-text re-run remains Vinny's call. Window to Nov 13, verdict Nov 14.
  2026-11-10 (day-4, SCORED): Deribit pull #6: index $72,859.52 (fell ~$2,045 overnight on the hot print); 11NOV26 ATM IV 42.67% (was 36.09%). Event KXBTCD-26NOV1017 (closes 17:00 ET, verified; 1012 closed 12:00 ET, not used). 16 two-sided $250-step legs, fit mu $72,884.52, sigma $800, SSE 0.0031. T=4.917h, time-scaled Deribit move $736.5, sigma dev +8.6% (essentially no gap — vs -35.6%/-39.5% weekend, +2.1% Mon), max tail dev +3.42c at T73999.99. NEITHER confirm-bar part met on day 4. Panel: 2 of 4 days above bar (needs >=3 of 7 — still reachable, 3 days left). Row in results/h72_btc_deribit.jsonl. T-017 draft stays DRAFT (Argon EXIT); the day-3/day-4 misses show the compression is not persistent.
  2026-11-08 (day-2, SCORED — results/h72_btc_deribit.jsonl): Deribit pull #3 (S-041): index $75,673.73; 9NOV26 ATM 75500, IV 34.15%; daily move $1,352.7. Event switch 0812->0817 (0812 closed 12:00 ET; close_time verified from the market object). 5 two-sided $100-step legs, fit mu $75,673.73, sigma $375, SSE 0.0029. T=5.03h, time-scaled Deribit move $619.3, sigma dev -39.5% (>=20% ✓). Tail devs vs the TIME-SCALED move: max +12.19c at T75249.99 (>=5c ✓). BOTH confirm-bar parts met day 2 (day-1 also met: -35.6%, +7.69c) — 2 of 7 days toward >=3. GRADUATION: 2 above-bar observations + a daily catalyst -> thesis draft T-017 + bayes_arm plan + Argon red-team queued this run (see theses.md).
  2026-11-07 (day-1 SCORED read — results/h72_btc_deribit.jsonl): Deribit BTC index $75,694.19; 8NOV26 ATM IV 19.43% (strike 75500; surface verified real — smooth smile, put/call parity exact; 9NOV26 ATM ~26.8%). Event KXBTCD-26NOV0713 (188 legs, closes 13:00 ET = 18:00Z — NO 14:00 ET event listed today; 0717 closes 17:00 ET, 12 legs). 9 two-sided $100-step legs; fit mu $75,694, sigma $100, sse 0.0063. CORRECTED this run: the first write used the wrong close (14:00 ET, T=1.98h, scaled $221, sigma dev −54.7%, max tail +13.99c) — the event actually closes 13:00 ET, so T=0.975h, scaled Deribit move $155.2, sigma dev −35.6%, max tail dev +7.69c at T75599.99. BOTH confirm-bar parts met on day 1 (|sigma dev| ≥20% AND a tail leg ≥5c from its Deribit-implied probability) — 1 of the ≥3-of-7 days needed. Deribit note: the short-dated IV has crushed from ~40–48% (Nov 5 vintage) to 19.43% (8NOV26) — the options market prices far less vol into the weekend than the Kalshi ladder implies even after the crush; the ladder's sigma ($100) is still 36% below the time-scaled options sigma ($155). S-041 chain pull #2 of 3 landed today; one more pull by Nov 12 promotes it to ACTIVE.
- **Verdict:** CONFIRMED (2026-11-14 — literal bar met) — the panel is −35.6, −39.5, +2.1, +8.6, −0.5, −1.6, +39.3: 3 of 7 days |sigma dev| ≥20% AND a tail leg ≥5c from its Deribit-implied probability on those days (+7.69c, +12.19c, +6.93c), so the pre-registered bar is met. But the confirm is of a vol GAP, not of the named mechanism: the three above-bar days are two weekend compressions (H-078's calendar artifact) and one Friday crash-day EXPANSION (+39.3% — the ladder ran wider than Deribit as BTC crashed −$3,133 and IV crushed −8.47pp). There is no single persistent compression to trade. T-017 stays DRAFT on the Argon EXIT (Deribit 08:00 UTC expiry vs Kalshi 17:00 ET close basis risk, unanswered in writing); the full-text red-team re-run is Vinny's call. Lesson in learnings.md.

---

## H-073 — FedWatch move correlation: does Kalshi's Dec leg track futures moves at all (Flash winner #2, 2026-11-06; validation-track)
- **Proposed:** 2026-11-06
- **Status:** REJECTED (2026-11-10 — sign agreement 1 of 4, max possible 2 of 5; see Verdict)
- **Market(s):** KXFEDDECISION-26DEC-H25; CME FedWatch Dec 9 meeting (S-003 / fedwatch_fallback.py)
- **Hypothesis:** Kalshi's Dec hike leg does NOT track FedWatch moves same-day — on days when FedWatch's Dec hike moves ≥5pp, the Kalshi Dec-H25 move has the opposite sign (or no move), so the H-067 level gap is independent flow, not a lag.
- **Mechanism:** H-067 measures the LEVEL gap (Kalshi vs FedWatch). The level gap cannot distinguish a lag (Kalshi follows futures with a delay) from independent flow (Kalshi moves on its own information). The move-correlation test compares the DAILY MOVES: on FedWatch-move days, does Kalshi move the same direction the same day? (Component: FedWatch daily settle move; aggregate: Kalshi Dec-H25 daily move; vol window: any day FedWatch moves ≥5pp.) Flash red-team carried as falsification pressure: FedWatch derives from ZQ monthly-average futures while Kalshi settles on a discrete meeting outcome — the basis difference (not a lag) could produce zero/negative correlation; a REJECT here means the books are independent OR the basis is unbridgeable, and the entry must say which.
- **Test:** daily Nov 6–13, on each day FedWatch's Dec hike moves ≥5pp, record ΔFedWatch (hike pp) and ΔKalshi (H25 mid, cents) and the sign agreement. Verdict bar: CONFIRM if the signs agree on ≥4 of 5 FedWatch-move days (Kalshi tracks futures moves same-day); REJECT if they agree on ≤2 of 5 (Kalshi moves independently of futures). Sample: 5 FedWatch-move days. Free (uses the H-067 panel + fedwatch_status).
- **Counterparty:** n/a (validation-track). **Why-it-survives:** it adjudicates the H-067 gap's nature (lag vs independent flow) — the level gap alone cannot. **Economics:** n/a (validation-track).
- **Result:** 2026-11-09: NULL — no fresh FedWatch move (CME pull failed again, consecutive_failures 3, last failure Nov 9 16:02Z; the pull was SKIPPED under the cached-failure rule, not retried). Last-good FedWatch stays Nov 6 (Dec hike 76.3%, stale). Kalshi H25 rose 76.5c -> 79.5c (+3.0c) but there is no benchmark move to score it against. S-047 trial day-1: NO FRESH DATA — the fedwatch_fallback.py ZQ strip's latest completed session is Fri Nov 6 (weekend; the Nov 9 session is incomplete) and that row is already recorded, so no s47 row was created and none was invented. The trial's first fresh pull lands Nov 10 (Nov 9 session completes overnight). Sign agreement still 0 of 3; the REJECT bar (<=2 of 5) is reachable only if BOTH remaining reads agree — trending REJECT at the Nov 14 window close. Window to Nov 13, verdict Nov 14.
  2026-11-08: NULL — no new FedWatch move day (Sunday, no ZQ settle; fallback last good trade_date Nov 6, hike 76.3%; direct pull attempted, failed identically — curl 92 HTTP/2 stream reset, fedwatch_status.json now 2 consecutive failures; do not retry today). Sign agreement 0 of 3 stands; trending toward REJECT (<=2 of 5). The next observation lands on the next >=5pp FedWatch move (FOMC minutes Nov 18 is inside the window). Window to Nov 13, verdict Nov 14.
  2026-11-07 (obs #3 — results/h73_fedwatch_moves.jsonl): FedWatch +9.4pp (66.9→76.3, trade_date Nov 5→6), Kalshi −0.5c (77.0→76.5) — OPPOSITE. Sign agreement 0 of 3; the REJECT bar (≤2 of 5) is now reachable only if BOTH remaining reads agree — the hypothesis is trending to REJECT at the Nov 14 window close. S-043 day-1 (results/s43_cot_fedfunds.jsonl): speculators slashed their net LONG in 30-day Fed funds futures by 381,747 contracts in the week to Nov 3 (net long +410,981 → +29,234; OI −25%) — the Nov 2→4 FedWatch move toward hike coincided with a massive unwind of dovish positioning, so the move classifies as POSITIONING-DRIVEN by the S-043 rule. That reframes the 0/3: the futures moves Kalshi "fails to track" are themselves positioning unwinds, not information — Kalshi's independence from them is less damning than a pure lag story would imply. Caveat: COT is weekly/lagged (positions as of Tue, released Fri).
- **Verdict:** REJECTED (2026-11-10) — sign agreement 1 of 4 with a maximum possible 2 of 5 by window close, which meets the ≤2-of-5 REJECT bar regardless of the last read. The four scored FedWatch-move days: +8.3pp/−14.0c (opposite), −15.8pp/+10.5c (opposite), +9.4pp/−0.5c (opposite), +7.7pp/+2.5c (agree). Kalshi's Dec leg does not track FedWatch moves same-day — and the S-043 COT read reframes the 0/3 start: the futures moves Kalshi 'fails to track' were positioning unwinds (speculators slashed net longs 381,747 contracts in the week to Nov 3), not information. The verdict is arithmetically forced four days early; the window's last read (Nov 13) can only move the count to 2/5 at best. Lesson in learnings.md.

---

## H-074 — BTC ladder IV-sensitivity: the ladder's sigma under-responds to Deribit IV moves (Flash winner #1, 2026-11-07; trade-track)
- **Proposed:** 2026-11-07
- **Status:** INCONCLUSIVE (2026-11-14 — both bars unreachable: 0 of 3 IV-move days <50%, 2 of 6 days in the 80–120% band; the ladder over-responds; see Verdict)
- **Market(s):** KXBTCD daily-close ladder (13:00 ET close); Deribit BTC options (S-041)
- **Hypothesis:** the Kalshi BTC daily-close ladder's fitted sigma under-responds to Deribit ATM IV moves — on days the IV-implied daily move changes by ≥5pp in vol terms, the ladder's sigma moves by less than 50% of the IV-implied move, so the tail legs are mispriced in the direction of the IV move.
- **Mechanism:** Deribit's options IV is the institutional vol benchmark; the Kalshi ladder's makers update on the index, not the vol surface. When IV jumps, the ladder's tails are underpriced (too tight); when IV crushes, the tails are overpriced (too wide). The component is the Deribit IV move; the aggregate is the Kalshi ladder's fitted sigma; the vol window is an IV-move day. Distinct from H-072 (which tests the LEVEL gap between the ladder's sigma and the time-scaled Deribit sigma): this tests the SENSITIVITY — the ladder's response function, not its gap. Same feed and legs as H-072, different metric.
- **Test:** daily Nov 7–13, at the fixed morning read time with a fresh Deribit IV (same construction as H-072: normal fit to the $100-step two-sided legs near the ATM; event close_time verified from the market object — the Nov 7 correction). Metric: response ratio = (ΔKalshi sigma %) / (ΔDeribit IV-implied daily move %) on IV-move days (≥5pp IV change). Verdict bar: CONFIRM if the ratio is <50% on ≥3 IV-move days AND ≥1 tail leg sits ≥5c from its Deribit-implied probability on those days; REJECT if the ratio is 80–120% on ≥4 days. Sample: 7 daily reads (IV-move days subset). Free (Kalshi + S-041 Deribit).
- **Counterparty:** Kalshi BTC daily retail flow + a thin maker set that doesn't watch the Deribit surface; the other side is the Deribit institutional vol market. **Why-it-survives:** nobody wires a Deribit IV surface into a Kalshi daily binary screen (H-072 wires the level; this wires the sensitivity); the two venues price the same underlying from different data. **Economics:** a tail leg ≥5c from its Deribit-implied probability (H-072 day-1: +7.69c at T75599.99) at ~20c, spread 1c, taker fee ~1c at 20c; at the probationary cap (~32 contracts, $6.50 max loss) a clean 5c move nets ~$0.96 after fees and spread.
- **Trade shape:** the tail leg whose implied probability deviates ≥5c from its Deribit-implied probability on an IV-move day, side per the dev direction, spread ≤2c, taker fee ~1c, size ~32 contracts, route marketable via CA egress (verify crypto category before any order).
- **Catalyst:** daily Deribit IV closes + the 13:00 ET BTC close, Nov 7–13.
- **Source:** S-041 (Deribit, TRIAL — chain pull #2 of 3 landed Nov 7; one more pull by Nov 12 promotes it to ACTIVE).
- **Result:** 2026-11-13 (obs 6, FINAL READ, THIRD IV-move day — results/h74_btc_iv_sensitivity.jsonl): Deribit ATM IV FELL -8.47pp (41.62% -> 33.15%), above the >=5pp threshold — this obs COUNTS toward the >=3 IV-move-day confirm bar. IV-implied daily move -23.8% ($1,561.8 -> $1,189.6) while Kalshi daily-equiv sigma ROSE +7.8% ($1,537.3 -> $1,657.0) — T-corrected ratio -32.7%: a NEGATIVE response — the ladder's sigma moved UP while the IV-implied move fell. IV-move days: Nov 10 +149.7%, Nov 11 +138.2%, Nov 13 -32.7% — none <50%, none in 80–120%. Tracking-band days: Nov 8 (86.0%), Nov 12 (92.8%) = 2 of 6. BOTH bars unreachable (confirm 0/3 IV-move days <50%; reject max 2/6 in band). Verdict Nov 14 will be INCONCLUSIVE with the over-response finding — now with a third IV-move day that responds in the WRONG direction (the ladder reprices on the index crash / realized vol, not on IV). Window to Nov 13, verdict Nov 14.
  2026-11-12 (obs 5, NOT an IV-move day — results/h74_btc_iv_sensitivity.jsonl; CORRECTED): Deribit ATM IV rose +3.95pp (37.67% -> 41.62%), below the >=5pp IV-move-day threshold, so this does NOT count toward the >=3 IV-move-day confirm bar. IV-implied daily move +17.1% ($1,333.8 -> $1,561.8) while Kalshi daily-equiv sigma +15.9% ($1,326.9 -> $1,537.3) — T-corrected ratio 92.8%: INSIDE the 80-120% tracking band (the second tracking-band day; Nov 8 was 86.0%). CORRECTION: the first write used the stub-BBO sigma $750 (ratio 141.2%); the orderbook-verified sigma $700 gives 92.8% — the third straight over-response reading becomes a tracking reading, and the over-response story now rests on the two IV-move days only (Nov 10: 149.7%, Nov 11: 138.2%). Both bars still unreachable (confirm 0/2 IV-move days <50%; reject max 3/6 in band by Nov 13). Verdict Nov 14 will be INCONCLUSIVE with the over-response finding. Window to Nov 13, verdict Nov 14.
  2026-11-11 (obs 4, SECOND IV-move day — results/h74_btc_iv_sensitivity.jsonl): Deribit ATM IV fell -8.29pp (42.67% -> 34.38%), above the >=5pp threshold — this obs COUNTS toward the >=3 IV-move-day confirm bar. IV-implied daily move -18.0% ($1,627.3 -> $1,333.8) while Kalshi daily-equiv sigma -24.9% ($1,767.4 -> $1,327.0) — T-corrected ratio 138.2% (literal 138.6%): the ladder OVER-responded to the IV crush, as on Nov 10 (T-corrected 149.7%). Both IV-move-day ratios sit OUTSIDE both bars (confirm <50%, reject 80-120%): the ladder over-responds to IV crushes by ~40%. Both bars now unreachable (confirm needs 3 IV-move days <50% — 0 of 2; reject needs 4 days 80-120% — 1 of 5 scored, only Nov 8 at 86.0%). Verdict Nov 14 will be INCONCLUSIVE with the over-response finding. Window to Nov 13, verdict Nov 14.
  2026-11-09 (obs 2, NOT an IV-move day — results/h74_btc_iv_sensitivity.jsonl): Deribit ATM IV moved only +1.94pp (34.15% -> 36.09%), below the >=5pp IV-move-day threshold, so this does NOT count toward the >=3 IV-move-day confirm bar. IV-implied daily move +4.7% ($1,352.7 -> $1,416.4) while Kalshi sigma jumped +76.0% ($375 -> $660; daily-equiv $819 -> $1,446, +76.5%) — the ladder repriced on the index move ($75,674 -> $74,979, -$695) / realized vol, not on IV. Literal ratio 1614.3%, T-corrected 1625.6% — both denominator artifacts (T nearly identical both days, 5.03h -> 5.00h, so literal and T-corrected agree here). Panel: 1 scored obs of 7 (Nov 8, T-corrected 86.0%, tracking band). Window to Nov 13, verdict Nov 14.
  2026-11-10 (obs 3, FIRST IV-move day): Deribit ATM IV moved +6.58pp (36.09% -> 42.67%), above the >=5pp IV-move-day threshold — this obs COUNTS toward the >=3 IV-move-day confirm bar. IV-implied daily move +14.9% ($1,416.4 -> $1,627.3) while Kalshi sigma +21.2% ($660 -> $800; T-corrected daily-equiv +22.3%) — literal ratio 142.3% / T-corrected 149.7%: the ladder OVER-responded, repricing on the index crash (BTC -$2,045) / realized vol, not just IV. Not in the <50% confirm band and above the 80-120% tracking band. Panel: 1 scored obs of 7 (Nov 8, T-corrected 86.0%, tracking band) + 1 IV-move-day obs (over-response). Row in results/h74_btc_iv_sensitivity.jsonl (corrected this run: first write's ratios were decimals 1.4/1.5, fixed to percent 142.3/149.7). Window to Nov 13, verdict Nov 14.
  2026-11-08 (first SCORED observation, Nov 7->8 — results/h74_btc_iv_sensitivity.jsonl): LITERAL ratio 363.4% (sigma +275% vs IV move +75.7%) — contaminated: the reads are on different events with different T (Nov 7: 0713 event, T=0.975h, sigma $100; Nov 8: 0817 event, T=5.03h, sigma $375); ladder sigma scales with sqrt(T). T-CORRECTED (daily-equivalent sigma $496->$819, +65.1% vs IV +75.7%) ratio 86.0% — inside the 80-120% TRACKING band, not the <50% confirm band. DESIGN FLAW FLAGGED: the test as written does not time-scale the Kalshi sigma — the honest read is the T-corrected ratio; the bar is not silently changed. 1 scored obs of 7. Window to Nov 13, verdict Nov 14.
- **Verdict:** INCONCLUSIVE (2026-11-14) — the three IV-move days (≥5pp IV change) responded at +149.7% (Nov 10, IV rise), +138.2% (Nov 11, IV crush), and −32.7% (Nov 13, IV crush — the ladder's sigma ROSE while the IV-implied move fell): 0 of 3 in the <50% confirm band, 0 of 3 in the 80–120% tracking band. The two non-IV-move scored days (Nov 8: 86.0%, Nov 12: 92.8%) sit in the tracking band, so the reject bar (4 days in band) is also unreachable (2 of 6). The finding is over-response, not under-response: the ladder reprices on the overnight index move and realized vol (~1.4x the IV move on crush days), and on the Nov 13 crush day it moved the wrong way entirely. A sensitivity test whose clean days (IV move without an index move) never arrive cannot separate IV-response from realized-vol repricing — the mechanism as stated is untestable on this panel, and the over-response reading is the durable datum. Lesson in learnings.md.

---

## H-075 — Kalshi Dec-H25 vs PMUS Dec decision: a cross-venue Fed gap with no ZQ basis objection (Flash winner #2, 2026-11-07; trade-track)
- **Proposed:** 2026-11-07
- **Status:** REJECTED (2026-11-14 — panel mean |gap| 0.86c both legs, inside the ≤2c bar; see Verdict)
- **Market(s):** Kalshi KXFEDDECISION-26DEC-H25/H0; PMUS usfed-fomc-2026-12-09 hike25/nochng (S-021)
- **Hypothesis:** Kalshi's Dec hike leg sits ≥5c from PMUS's Dec decision hike leg on the panel mean — a cross-venue gap on the SAME discrete outcome, with no ZQ-futures basis objection (unlike the H-067/H-073 FedWatch comparisons).
- **Mechanism:** H-073 shows Kalshi's Dec leg does NOT track FedWatch moves (0/3 sign agreement) — but FedWatch is a ZQ-futures mapping with a basis objection (monthly-average futures vs a discrete meeting outcome). PMUS's Dec decision market is a prediction market on the same discrete outcome, so a Kalshi-vs-PMUS gap has no basis objection: if Kalshi H25 sits ≥5c from PMUS's hike-implied price, one venue is wrong on the same contract, and PMUS's deeper book (rebate-backed makers) is the likelier fair.
- **Test:** daily Nov 7–13: Kalshi H25/H0 mids (08:00 PT snapshot, prod client via CA egress) vs PMUS hike25/nochng BBO mids (pmus_client.py bbo, slug form — numeric IDs 404 on the endpoint). Metric: gap = Kalshi mid − PMUS mid, in cents, on both legs. Verdict bar: CONFIRM if mean |gap| ≥5c over 5+ reads; REJECT if ≤2c. Sample: 7 daily reads. Free (Kalshi + PMUS gateway keyless). SETTLEMENT-DEFINITION GATE (day 1, PASSED — see Result): both legs must be exactly-25bp before any panel point counts.
- **Counterparty:** Kalshi's Dec-leg retail flow vs PMUS's rebate-backed makers. **Why-it-survives:** nobody wires a PMUS Fed decision price into a daily Kalshi level check (the lab's Fed cluster keys on FedWatch, not PMUS); the two venues' Fed books have different maker sets and different flows. **Economics:** H25 at 76.5c (bid 76/ask 77, 1c spread); a 5c gap vs ~2c taker fee nets ~+2c after spread+fee; probationary cap ~9 contracts at 77c → ~$0.18–0.27 if the gap closes. Small but real; the value is the benchmark — a PMUS-based Fed fair with no ZQ basis.
- **Trade shape:** BUY YES KXFEDDECISION-26DEC-H25 if Kalshi sits ≥5c BELOW PMUS's Dec hike-implied price (or BUY YES H0 if Kalshi sits ≥5c above), spread 1c, fee ~2c at 77c, size ~9 contracts, route marketable via CA egress (Economics category). Paired execution via the T-003 harness only if the gap reaches 5c net AND settlement equivalence holds (verified day 1).
- **Catalyst:** daily PMUS/Kalshi closes Nov 7–13; CPI print Nov 10; FOMC minutes Nov 18 (outside window).
- **Source:** S-021 (Polymarket international Gamma API — here the PMUS US gateway, usfed-fomc-2026-12-09; the event was found by gateway enumeration, offset 1000).
- **Result:** 2026-11-13 (day-7, FINAL READ): PMUS hike25 92/93 (mid 92.5c); nochng 2/3 (mid 2.5c). Kalshi H25 91.5, H0 2.5. Gaps: H25 -1.0c, H0 0.0c. Panel mean |gap| over 7 days: H25 0.86c, H0 0.86c — both inside the <=2c REJECT bar. Verdict Nov 14: REJECT (the two venues track to the cent on 4 of 7 days). Row in results/h75_pmus_fed.jsonl. Window to Nov 13, verdict Nov 14.
  2026-11-12 (day-6): PMUS hike25 89/90 (mid 89.5c; OI 82,898; shares 1,325,058); nochng 4/5 (mid 4.5c; OI 64,504; shares 2,180,913). Kalshi H25 89.5, H0 4.5. Gaps: H25 0.0c, H0 0.0c — third straight 0.0c day on H25. Panel mean |gap| over 6 days: H25 0.83c, H0 1.0c — both inside the <=2c REJECT bar; trending REJECT. Row in results/h75_pmus_fed.jsonl. Window to Nov 13, verdict Nov 14.
  2026-11-11 (day-5): PMUS hike25 85/86 (mid 85.5c; OI 32,034; shares 1,184,279); nochng 4/5 (mid 4.5c; OI 57,662; shares 2,044,024). Kalshi H25 85.5, H0 3.5. Gaps: H25 0.0c, H0 -1.0c. Panel mean |gap| over 5 days: H25 1.0c, H0 1.2c — both inside the <=2c REJECT bar; trending REJECT. Row in results/h75_pmus_fed.jsonl. Window to Nov 13, verdict Nov 14.
  2026-11-09 (day-3, results/h75_pmus_fed.jsonl): PMUS hike25 77/78 (mid 77.5c; OI 25,901; shares 1,012,140); nochng 22/23 (mid 22.5c; OI 31,142; shares 1,803,706). Kalshi H25 79.5, H0 19.5. Gaps: H25 +2.0c (first positive day; sign flipped from -1.0/-2.0), H0 -3.0c (first day outside the <=2c reject bar). Panel mean |gap| over 3 days: H25 1.67c, H0 1.67c — both still inside the <=2c REJECT bar; trending REJECT. Settlement gate: Kalshi legs re-verified live today (exactly-25bp); PMUS re-verification BLOCKED on transport (the gateway's /v1/events and /v1/search both truncate mid-response from this VM — IncompleteRead on every attempt) — gate CARRIED from the day-1/day-2 verification (same event/slugs, still OPEN); re-verify when the gateway serves full pages again. Window to Nov 13, verdict Nov 14.
  2026-11-10 (day-4): PMUS hike25 85/86 (mid 85.5c; OI 29,226; shares 1,095,952); nochng 3/4 (mid 3.5c; OI 51,883; shares 1,918,196). Kalshi H25 85.5, H0 3.5. Gaps: H25 0.0c, H0 0.0c — BOTH venues repriced the hot print together (PMUS hike25 +8.0c, nochng -19.0c; Kalshi +6.0c/-16.0c) and agree to the cent. Panel mean |gap| over 4 days: H25 1.25c, H0 1.25c — both inside the <=2c REJECT bar; trending REJECT. Slugs need the rdc- prefix (bare usfed- slugs 404). Row in results/h75_pmus_fed.jsonl. Window to Nov 13, verdict Nov 14.
  2026-11-08 (day-2, results/h75_pmus_fed.jsonl): PMUS hike25 78/79 (mid 78.5c; OI 24,580; shares 947,452); nochng 22/23 (mid 22.5c; OI 27,742; shares 1,718,705). Kalshi H25 76.5, H0 22.5. Gaps: H25 -2.0c (at the reject-bar boundary), H0 0.0c. Panel mean |gap|: H25 1.5c, H0 1.0c — trending REJECT. Settlement gate passes day 2 (both legs exactly-25bp). Window to Nov 13, verdict Nov 14.
- **Verdict:** REJECTED (2026-11-14) — panel mean |gap| over 7 days: H25 0.86c, H0 0.86c, both inside the ≤2c reject bar; the two venues agreed to the cent on 4 of 7 days, including the hot CPI print day (both repriced together: PMUS hike25 +8.0c, Kalshi H25 +6.0c). The drift gap does not exist either — the same-outcome pair tracks on drift days AND print days, so M-08's drift-vs-print distinction collapses for this pair. With H-030/H-032, the cross-venue agreement family now covers hold legs, series legs, AND the Dec decision legs: liquid same-outcome books agree to the cent. Lesson in learnings.md.

## H-076 — BTC 5-day ladder sigma vs Deribit: does the vol gap persist at 5 days? (Flash winner #1, 2026-11-08; validation-track)
- **Status:** INCONCLUSIVE (2026-11-14 — literal bar met but horizon-contaminated: the benchmark was the full 5-day move while the ladder closed in 4.9h; horizon-corrected the dev is +30.0%, wide not compressed; see Verdict)
- **Prediction:** The daily BTC close ladder's sigma runs compressed vs Deribit (-39.5% on H-072 day-2), but the 5-day ladder (KXBTCD-26NOV1317, closes Nov 13 17:00 ET) does NOT show the same compression — if the 5-day sigma tracks Deribit (within ±10%), the daily compression is a short-horizon artifact (jump risk / discrete-close compression), not a tradeable vol edge, and the T-017 thesis dies; if the 5-day sigma is ALSO compressed ≥20%, the vol gap is horizon-independent and T-017 strengthens. This directly answers Argon's substantive basis-risk point on T-017 (red-team 2026-11-08: the Deribit 08:00 UTC expiry vs the Kalshi 17:00 ET close, and binary payoff capping justifying a lower apparent sigma).
- **Test:** Daily morning reads Nov 9–13: fit the 26NOV1317 ladder's $500-step legs (9 legs, 1c spreads) to a normal (mu, sigma); pull the fresh 13NOV26 Deribit ATM IV; compute the Deribit 5-day move (index × IV × sqrt(5/365)) and the sigma dev + the max tail-leg dev vs the Deribit-implied distribution. Verdict bar: CONFIRM (gap persists at 5 days) if |sigma dev| ≥ 20% on ≥3 of 5 reads; REJECT (tracks Deribit) if |sigma dev| ≤ 10% on ≥3 of 5 reads. NOTE: fit_normal's default grids are CPI-scale — pass dollar-scale mu_lo/mu_hi/sig_lo/sig_hi for BTC ladders (the Nov 8 fit used a manual grid: mu $75,800, sigma $3,600).
- **Source:** S-041 (Deribit) for the 13NOV26 IV; Kalshi prod client for the ladder.
- **Result:** 2026-11-13 (fifth SCORED read, FINAL — results/h76_btc_5day_sigma.jsonl): FRESH 14NOV26 ATM IV 33.15% (crush day). Deribit 5-day move $2,660.0. 26NOV1317 ladder: 14 orderbook-verified two-sided $500-step legs, fit mu $68,557.75, sigma $700, SSE 0.0057. Sigma dev -73.7% — the THIRD read in the >=20% confirm band (panel: -10.5%, -17.5%, -32.7%, -51.3%, -73.7% → 3 of 5), so the LITERAL confirm bar is met. HORIZON-CONTAMINATION FLAG: the benchmark is the FULL 5-day move ($2,660) while the ladder closes in 4.9h — the horizon-corrected dev is +30.0% (ladder sigma $700 vs time-scaled move $538.4), i.e. the ladder is WIDE, not compressed, against the remaining-horizon benchmark. The -73.7% is mechanically driven by the unscaled benchmark as the close approached (the day-4 -51.3% and day-5 -73.7% deepened as the remaining horizon shrank). Max tail dev +27.04c at T67499.99 is vs the same unscaled 5-day distribution. VERDICT Nov 14 must adjudicate: literal CONFIRM vs horizon-corrected reading (the test's benchmark should have been time-scaled to the remaining horizon, per the H-074 lesson). Window to Nov 13, verdict Nov 14.
  2026-11-12 (fourth SCORED read — results/h76_btc_5day_sigma.jsonl; CORRECTED fit): FRESH 13NOV26 ATM IV 41.62%. Deribit 5-day move $3,492.2. 26NOV1317 ladder: 20 orderbook-verified two-sided legs, fit mu $71,800, sigma $1,700, SSE 0.0027. Sigma dev -51.3% — the SECOND read in the >=20% confirm band (and the deepest compression yet). Max tail dev -2.23c at T67999.99 — the +11c tail richness of Nov 9–11 is GONE: the crash repriced the whole ladder and the tail now tracks the fit. Panel (scored reads): -10.5%, -17.5%, -32.7%, -51.3% — 2 of 4 in the confirm band, 0 in the reject band. CONFIRM needs the Nov 13 read >=20% too. METHOD CORRECTION: the first write fitted market-object BBOs (stubs); refit on orderbook-verified legs (see learnings.md 2026-11-12). S-051 day-1 (results/s51_deribit_smile.jsonl): the 72000-strike put IV is 39.45% vs ATM 41.62% — the smile-implied P(>=72000) is 46.3% vs ATM-implied 46.5%, so the smile does NOT explain the Nov 9–11 richness at this strike (0.2pp). S-052 day-1 (results/s52_btc_tape.jsonl): Nov 11 tape on the tail legs — T71999.99 taker YES 50.0% by count (4.5% by contracts — one large NO block), T71499.99 55.1% / 54.1%, T72499.99 56.2% / 17.9% — no taker-YES imbalance by count, so the richness was not protection buying. GRADUATION NOTE: 2 above-bar reads + a Nov 13 catalyst, but the verdict bar is 3-of-5 and the trade vehicle (T-017) is already drafted (Argon EXIT) — no new thesis draft; the Nov 13 read decides, and the T-017 full-text re-run is Vinny's call. Window to Nov 13, verdict Nov 14.
  2026-11-11 (third SCORED read — results/h76_btc_5day_sigma.jsonl): FRESH 13NOV26 ATM IV 37.67%. Deribit 5-day move $3,268.0. 26NOV1317 ladder: 25 two-sided $500-step legs, fit mu $74,200, sigma $2,200, SSE 0.0059. Sigma dev -32.7% — the FIRST read in the >=20% confirm band (and the first same-direction as the daily ladder's compression). Max tail dev +11.31c at T71999.99 (downside tail leg rich vs the lognormal fit — the same pattern as Nov 9 +10.9c / Nov 10 +13.7c: the 5-day ladder's left tail is systematically fatter than the fit). Panel (scored reads): -10.5%, -17.5%, -32.7% — 1 of 3 in the confirm band, 0 in the reject band. REJECT bar now DEAD (max 2 of 5 <=10%); CONFIRM needs BOTH remaining reads >=20%. Window to Nov 13, verdict Nov 14.
  2026-11-09 (first SCORED read — results/h76_btc_5day_sigma.jsonl): FRESH 13NOV26 ATM IV 40.74% (ATM 75000, C/P agree; no proxy today). Deribit 5-day move $3,575.2. 26NOV1317 ladder: 12 two-sided $500-step legs, 1c spreads; fit mu $75,000, sigma $3,200, SSE 0.0003. Sigma dev -10.5% (vs +19.0% baseline on the proxy IV) — just outside the +/-10% REJECT bar, far from the >=20% confirm bar. Max tail dev +2.90c at T72499.99 (below 5c). Panel so far points toward REJECT (tracks Deribit within ~10%), not toward the daily ladder's compression story. Window to Nov 13, verdict Nov 14.
  2026-11-10 (second SCORED read): FRESH 13NOV26 ATM IV 41.24% (ATM 73000). Deribit 5-day move $3,516.8. 26NOV1317 ladder: 31 two-sided $500-step legs, fit mu $72,859.52, sigma $2,900, SSE 0.0034. Sigma dev -17.5% (vs -10.5% Nov 9, +19.0% Nov 8 baseline on the proxy IV) — inside neither bar (confirm >=20%, reject <=10%). Max tail dev +6.31c at T69999.99 (>=5c tail leg, but the sigma leg is unmet). Panel: 0 of 3 reads in either band. Window to Nov 13, verdict Nov 14. Row in results/h76_btc_5day_sigma.jsonl.
  2026-11-08 (first read, baseline — results/h76_btc_5day_sigma.jsonl): 9/9 legs two-sided, 1c spreads; fit mu $75,800, sigma $3,600, SSE 0.0001 (an excellent fit — the 5-day ladder IS normal-shaped, just wide). Deribit 5-day move $3,025 (IV 34.15% — the 9NOV26 IV as a PROXY; the 13NOV26 IV must be pulled fresh for the first scored read Nov 9). Sigma dev +19.0% — WIDE, the opposite sign to the daily ladder's -39.5% compression, but just inside the 20% bar. Tail devs grow monotonically with distance from ATM (max +4.20c at T77499.99, below the 5c bar). Window to Nov 13, verdict Nov 14.
- **Verdict:** INCONCLUSIVE (2026-11-14) — the literal confirm bar is met (3 of 5 reads ≥20%: −32.7%, −51.3%, −73.7%), but the measurement is horizon-contaminated: the benchmark was the FULL 5-day Deribit move ($2,660–$3,575) while the ladder's remaining horizon shrank to 4.9h, so the dev mechanically deepened as the close approached (−10.5 → −17.5 → −32.7 → −51.3 → −73.7). Horizon-corrected (time-scaled to the remaining horizon, per the H-074 lesson) the day-5 dev is +30.0% — the ladder is WIDE, not compressed, against the remaining-horizon benchmark — and the +27.04c max tail dev is vs the same unscaled distribution. The test as written cannot adjudicate the hypothesis; the corrected test is H-087 (already TESTING, window Nov 14–19). The S-051/S-052 adjudication stands as recorded: the smile does not explain the Nov 9–11 richness (0.2pp at the 72000 strike) and the tape shows no taker-YES imbalance — but both readings inherit the same unscaled benchmark, so they adjudicate the literal panel, not the corrected one. Lesson in learnings.md.

## H-077 — Nov CPI ladder T0.3: buy the cheap tail on nowcast convergence (Flash winner #2, 2026-11-08; trade-track)
- **Status:** REJECTED (2026-11-15 — both reject conditions held 4 straight days; see Verdict)
- **Prediction:** The Nov CPI ladder opened Nov 8 with mu 0.03% — 0.158pp below the live Nov nowcast (0.1881%) and 0.19pp below October's frozen mu (0.22%) — for no data-driven reason. The T0.3 leg (P(Nov CPI ≥ 0.3%)) trades at bid 6 / ask 7 (mid 6.5c), underpriced by +6.6c (sigma 0.10) to +20.2c (sigma 0.18) vs the nowcast-implied distribution. As November data arrives and the nowcast firms, the ladder's mu converges UP toward the nowcast and the T0.3 leg reprices higher. Trade: BUY YES KXCPI-26NOV-T0.3 at the 7c ask (spread 1c, taker fee 1c, max loss 8c/contract; probationary cap $6.74 → 84 contracts; expected dollars ~$4.20–$16.00 at full probationary size if the mu converges).
- **Test:** Daily reads Nov 9–14: refit the Nov ladder's mu (H-068's read) and reprice the T0.3 leg vs the live nowcast. Verdict bar: CONFIRM if the Nov ladder's mu converges to within 0.05pp of the nowcast by Nov 14 OR the T0.3 mid rises ≥5c; REJECT if the mu stays ≥0.10pp below the nowcast through Nov 14 AND the T0.3 mid stays ≤8c. Flash red-team carried as falsification pressure: the 0.03% mu fit may be a wide-spread artifact (SSE 0.0124; T0.1/T0.2 spreads 7–8c) and the early-month nowcast is volatile (0.54% → 0.19% in 3 days) — if the nowcast falls to ~0.03%, the leg is fairly priced and the 7c is lost. Sibling of H-068 (which tests whether the opening mu anchors on Oct's mu — the opening read says NO, it opened low); this tests whether the mu CONVERGES UP to the nowcast, a different prediction with a trade attached.
- **Source:** S-006 (Cleveland Fed nowcast) + Kalshi prod client for the ladder.
- **Result:** 2026-11-13 (day-6 — results/h77_nov_cpi_t03.jsonl): T0.3 bid 1 / ask 2 / mid 1.5c (unchanged, fourth straight day at/below 3.5c) as the nowcast sits at 0.1351% (unchanged). The T0.3 1/2c BBO is orderbook-verified real; the 8-leg verified fit gives the same mu -0.04% / sigma 0.11. Nowcast-implied P(>=0.3%): 5.0% (sigma 0.10) to 18.0% (sigma 0.18) — dev +3.5c to +16.5c vs the mid, unchanged. Ladder mu -0.04% vs nowcast 0.1351% (gap 0.175pp, >=0.10pp REJECT direction) AND T0.3 mid 1.5c (<=8c REJECT direction) — both REJECT-direction conditions hold for the third straight day. If they hold through Nov 14, the verdict is REJECT. Window to Nov 14, verdict Nov 15.
  2026-11-14 (day-7, FINAL READ — results/h77_nov_cpi_t03.jsonl): T0.3 bid 1 / ask 2 / mid 1.5c (unchanged, 5th straight day at/below 3.5c) as the nowcast sits at 0.1351% (unchanged). Nowcast-implied P(>=0.3%): 5.0% (sigma 0.10) to 18.0% (sigma 0.18) — dev +3.5c to +16.5c vs the mid, unchanged. Ladder mu -0.05% vs nowcast 0.1351% (gap 0.185pp, >=0.10pp REJECT direction) AND T0.3 mid 1.5c (<=8c REJECT direction) — both REJECT-direction conditions hold a 4th straight day. Window closes today; verdict Nov 15.
  2026-11-15 (VERDICT DAY): window closed Nov 14; panel final — ladder mu -0.05% vs nowcast 0.1351% (gap 0.185pp) AND T0.3 mid 1.5c, both REJECT-direction conditions held Nov 11–14, 4 straight days. The mu never rose toward the nowcast (it fell 0.03% → -0.05%); the dev narrowed only because the nowcast fell 0.1881% → 0.1351% toward the frozen ladder. The nowcast-implied T0.3 dev (+3.5c at sigma 0.10 to +16.5c at sigma 0.18) persisted while the leg sat at 1.5c — a dev whose size depends 5x on an unmeasured sigma is a model artifact, not a tradeable edge. VERDICT below.
  2026-11-12 (day-5 — results/h77_nov_cpi_t03.jsonl; CORRECTED fit check): T0.3 bid 1 / ask 2 / mid 1.5c (unchanged, third straight day at/below 3.5c) as the nowcast sits at 0.1351% (unchanged). The T0.3 1/2c BBO is orderbook-verified real; the 8-leg verified fit gives the same mu -0.04% / sigma 0.11. Nowcast-implied P(>=0.3%): 5.0% (sigma 0.10) to 18.0% (sigma 0.18) — dev +3.5c to +16.5c vs the mid, unchanged. Ladder mu -0.04% vs nowcast 0.1351% (gap 0.175pp, >=0.10pp REJECT direction) AND T0.3 mid 1.5c (<=8c REJECT direction) — both REJECT-direction conditions hold for the second straight day. If they hold through Nov 14, the verdict is REJECT. Window to Nov 14, verdict Nov 15.
  2026-11-11 (day-4 — results/h77_nov_cpi_t03.jsonl): T0.3 bid 1 / ask 2 / mid 1.5c (was 3.5c) as the nowcast fell 0.1881 -> 0.1351% — the Flash flag is LIVE: the nowcast is falling toward the ladder, and the leg's fall tracks the nowcast, not a ladder repricing. Nowcast-implied P(>=0.3%): 5.0% (sigma 0.10) to 18.0% (sigma 0.18) — dev +3.5c to +16.5c vs the mid, narrowed sharply from +9.7/+23.2. Ladder mu -0.03% vs nowcast 0.1351% (gap 0.165pp, >=0.10pp REJECT direction) AND T0.3 mid 1.5c (<=8c REJECT direction) — both REJECT-direction conditions hold today. If they hold through Nov 14, the verdict is REJECT. Window to Nov 14, verdict Nov 15.
  2026-11-09 (day-2 — results/h77_nov_cpi_t03.jsonl): T0.3 bid 5 / ask 7 / mid 6.0c (was 6/7/6.5). Ladder mu -0.02% (H-068 day-2 fit; was +0.03%), sigma 0.18; nowcast 0.1881%. Nowcast-implied P(>=0.3%): 13.2% (sigma 0.10) to 26.7% (sigma 0.18) — dev +7.2c to +20.7c vs the mid, up slightly from +6.6/+20.2 — the leg is still underpriced vs the nowcast-implied distribution, BUT the ladder mu moved further FROM the nowcast, so the convergence leg of the verdict bar is going the wrong way. Context legs: T-0.1 66/69, T0.0 30/40, T0.1 25/32, T0.2 9/14. Window to Nov 14, verdict Nov 15.
  2026-11-10 (day-3): T0.3 bid 2 / ask 5 / mid 3.5c (was 6.0c). Ladder mu -0.02% (unchanged), sigma 0.14; nowcast 0.1881%. Nowcast-implied P(>=0.3%): 13.2% (sigma 0.10) to 26.7% (sigma 0.18) — dev +9.7c to +23.2c vs the mid, up from +7.2/+20.7 — the leg is cheaper, but the convergence leg of the bar is going the wrong way (mu not rising toward the nowcast). Context legs: T-0.1 70/78, T0.0 43/45, T0.1 17/20, T0.2 5/7. Window to Nov 14, verdict Nov 15. Row in results/h77_nov_cpi_t03.jsonl.
  2026-11-08 (first read — results/h77_nov_cpi_t03.jsonl): T0.3 bid 6 / ask 7 / mid 6.5c; ladder mu 0.03% (H-068 opening fit); nowcast 0.1881%; nowcast-implied P(≥0.3%) 13.1% (sigma 0.10) to 26.7% (sigma 0.18) — dev +6.6c to +20.2c vs the mid. Context legs: T-0.1 72/73, T0.0 64/66, T0.1 28/36, T0.2 10/17. Window to Nov 14, verdict Nov 15.
- **Verdict:** REJECTED (2026-11-15) — the Nov ladder's mu never converged to the nowcast (gap 0.185pp at window close, ≥0.10pp reject direction) and the T0.3 mid never rose (1.5c, ≤8c reject direction); both reject conditions held 4 straight days (Nov 11–14). The opening mu was not a stale-vintage dislocation to converge — the ladder sat frozen at -0.05% while the nowcast fell toward it, and the print-month nowcast is not a ground truth the ladder must track (the Oct precedent: the nowcast was the better anchor, but both anchors were far below the print). The T0.3 leg at 1/2c is fairly priced against the ladder's own distribution; the nowcast-implied +3.5 to +16.5c dev is a sigma-assumption artifact (sigma 0.10 vs 0.18 spans 5x), not an edge. Lesson in learnings.md.

---

## H-078 — BTC daily ladder weekend-vs-weekday compression split (Flash winner #1, 2026-11-09; validation-track)
- **Proposed:** 2026-11-09
- **Status:** INCONCLUSIVE (2026-11-14 — confirm bar missed by 0.42pp: weekday mean |dev| 10.42% vs the ≤10% bar; weekend 37.6% met; see Verdict)
- **Prediction:** The BTC daily ladder's sigma compression vs Deribit is a weekend-close artifact: weekend closes compress ≥20% while weekday closes track within ±10%.
- **Mechanism:** Deribit short-dated IV crushes into the weekend (19.43% on Nov 7 vs 34–36% on weekdays) — the options market prices far less vol into the weekend close — while Kalshi's ladder either fails to replicate the weekend IV crush (retail doesn't price the calendar effect) or the Deribit short-dated smile is too noisy/kurtotic on weekends to be the benchmark. H-072's panel splits cleanly by close day (weekend −35.6%/−39.5%, weekday +2.1%), and the test separates the two stories with the weekday reads.
- **Test:** Daily Nov 10–13 weekday closes (piggybacks the H-072 reads) + the 2 weekend reads on file (Nov 7 −35.6%, Nov 8 −39.5%). Metric: mean |sigma dev| for weekday closes vs weekend closes. Verdict bar: CONFIRM (weekend artifact) if weekday closes' mean |sigma dev| ≤10% AND weekend closes' mean |sigma dev| ≥20%; REJECT (compression is general) if weekday closes also compress ≥20% on ≥2 of 4 days. Sample: 4 weekday reads + 2 weekend reads on file. Free (piggybacks H-072 reads + S-041 Deribit).
- **Counterparty:** n/a (validation-track). **Why-it-survives:** nobody splits the H-072 panel by close day; the Deribit weekend IV term structure is a known microstructure feature that a daily ladder test averages away. **Economics:** n/a (validation-track); its value is adjudicating T-017 (thesis draft, $6.72 max loss, Argon EXIT, NOT armed).
- **Source:** S-041 (Deribit) + the H-072 reads (results/h72_btc_deribit.jsonl).
- **Result:** 2026-11-13 (day-5 weekday read, FINAL — from the H-072 day-7 read, results/h78_btc_weekday.jsonl): Friday close (KXBTCD-26NOV1317, 17:00 ET, T=4.917h), Deribit 14NOV26 ATM IV 33.15%, sigma dev +39.3% — OUTSIDE the ±10% tracking band. The ladder did NOT compress with the Deribit IV crush (-8.47pp); it widened vs the time-scaled Deribit move. Weekday panel: 4 of 5 within band, mean |dev| 10.42% (Nov 9 +2.1%, Nov 10 +8.6%, Nov 11 -0.5%, Nov 12 -1.6%, Nov 13 +39.3%). Weekend reads on file: Nov 7 -35.6%, Nov 8 -39.5% (mean |dev| 37.6%). The split survives in magnitude (weekday 10.42% vs weekend 37.6%) but day 5 breaks the tracking band — VERDICT Nov 14 must adjudicate: the confirm bar needs weekday mean |dev| ≤10% (it is 10.42%, just above) AND weekend ≥20% (met). BACKFILL: the Nov 9/10 weekday rows were recorded only in h72 on those days; copied to results/h78_btc_weekday.jsonl today so the panel file matches the ledger. Window to Nov 13, verdict Nov 14.
  2026-11-12 (day-4 weekday read, from the CORRECTED H-072 day-6 read — results/h78_btc_weekday.jsonl): Thursday close (KXBTCD-26NOV1217, 17:00 ET, T=4.976h), Deribit 13NOV26 ATM IV 41.62%, sigma dev -1.6% — WITHIN the ±10% tracking band. Weekday panel: 4 of 4 reads, mean |dev| 3.2% (Nov 9 +2.1%, Nov 10 +8.6%, Nov 11 -0.5%, Nov 12 -1.6%). Weekend reads on file: Nov 7 -35.6%, Nov 8 -39.5% (mean |dev| 37.6%). The split holds on all 4 weekday reads. CORRECTION: the first write used the stub-BBO sigma dev (+5.5%); the orderbook-verified dev is -1.6% (see learnings.md 2026-11-12). Window to Nov 13, verdict Nov 14.
  2026-11-11 (day-3 weekday read, from the H-072 day-5 read — results/h78_btc_weekday.jsonl): Wednesday close (KXBTCD-26NOV1117, 17:00 ET, T=4.907h), Deribit 12NOV26 ATM IV 34.38%, sigma dev -0.5% — WITHIN the ±10% tracking band. Weekday panel: 3 of 4 reads, mean |dev| 3.73% (Nov 9 +2.1%, Nov 10 +8.6%, Nov 11 -0.5%). Weekend reads on file: Nov 7 -35.6%, Nov 8 -39.5% (mean |dev| 37.6%). The split holds on day 3. Window to Nov 13, verdict Nov 14.
  2026-11-09 (day-1, first read — from the H-072 day-3 read, results/h72_btc_deribit.jsonl): Monday close (KXBTCD-26NOV0917, 17:00 ET, T=5.001h), Deribit 10NOV26 ATM IV 36.09%, sigma dev +2.1% — WITHIN the ±10% tracking band. Weekday panel so far: 1 of 4 reads, mean |dev| 2.1%. Weekend reads on file: Nov 7 −35.6%, Nov 8 −39.5% (mean |dev| 37.6%). The split holds on day 1 but n=1 weekday is thin — Flash red-team flag: the diagnosis rests on N=2 weekend + N=1 weekday; the 4 weekday reads decide it. Window to Nov 13, verdict Nov 14.
  2026-11-10 (day-2, from the H-072 day-4 read): Tuesday close (KXBTCD-26NOV1017, 17:00 ET, T=4.917h), Deribit 11NOV26 ATM IV 42.67%, sigma dev +8.6% — WITHIN the ±10% tracking band. Weekday panel so far: 2 of 4 reads, mean |dev| 5.35% (Nov 9 +2.1%, Nov 10 +8.6%). Weekend reads on file: Nov 7 −35.6%, Nov 8 −39.5% (mean |dev| 37.6%). The split holds on day 2. Window to Nov 13, verdict Nov 14.
- **Verdict:** INCONCLUSIVE (2026-11-14) — the split survives in magnitude (weekday mean |dev| 10.42% vs weekend 37.6%) but the pre-registered confirm bar is missed by 0.42pp: weekday mean |dev| 10.42% vs the ≤10% bar, because the Friday Nov 13 read (+39.3%) broke the tracking band — the ladder WIDENED vs Deribit on the crash day instead of tracking. The reject bar is also unmet (0 weekday compressions ≥20% on any day; the Friday read is an expansion, not a compression). The weekend artifact story is supported in magnitude but not confirmed on the bar, and the Friday expansion shows a third regime (crash-day) the weekend/weekday split does not capture. H-086 (Deribit-side weekend IV, TESTING to Nov 17) adjudicates whether the benchmark itself carries the weekend pattern. Lesson in learnings.md.
- **Note:** Flash triage winner #1, 2026-11-09, ranked 1st (29/35) — "directly isolates a potential calendar artifact in T-017 with high falsifiability, zero financial risk". Red-team flags carried as falsification pressure: Deribit trades 24/7 so the weekend IV crush is a theta/realized-vol effect, not a market closure; the Nov 7–8 deviation could be a strike-interpolation/smile-fitting error on a kurtotic weekend smile rather than a Kalshi mispricing — if the weekday reads also compress, the artifact story dies and the compression is general.

---

## H-079 — Weather ladder width vs model-average sigma (Flash winner #2, 2026-11-09; validation-track)
- **Proposed:** 2026-11-09
- **Status:** REJECTED (2026-11-14 — panel mean diff +0.286°F, inside the ≤0.3°F bar by 0.014°F; see Verdict)
- **Prediction:** The weather ladder's width tracks the mean of the ICON and GFS ensemble sigmas — the ladder is priced off a model-average-like spread, not off either model alone.
- **Mechanism:** H-044's reject (ladder sigma vs one model) was model-dependent — H-060 showed ICON vs GFS disagree by ~1°F on the same city-day (Nov 5: |ICON − GFS| = 0.90°F; Nov 6: 1.17°F), so a single-model benchmark is the wrong yardstick; the ladder's width vs the model-average is the robust test. The ladder tracks ICON almost exactly (Nov 9: diff +0.01) while GFS runs far tighter — the average splits the difference, so the test adjudicates whether the ladder's width is model-driven at all.
- **Test:** Daily Nov 10–13: ladder-implied sigma (H-044 construction: normal-CDF fit to the two-sided legs + tail points, straddle-fraction rule) vs mean(ICON, GFS) ensemble sigma (S-028, 3 settlement stations). Verdict bar: CONFIRM if |mean diff| ≥1.0°F (the ladder width is NOT tracking the model-average — it is set by something else, e.g. book flow); REJECT if |mean diff| ≤0.3°F (the ladder tracks the model-average — the width is model-driven). Sample: up to 12 city-days (3 cities × 4 days), realistically ~4–6 given thin books. Free (Open-Meteo keyless + prod ladder reads).
- **Counterparty:** n/a (validation-track). **Why-it-survives:** nobody benchmarks a weather ladder against an ensemble average; the two models disagree by ~1°F and the ladder has to pick one. **Economics:** n/a (validation-track); its value is adjudicating the H-044/H-060 model-sensitivity question and setting the benchmark for any future weather-width thesis.
- **Source:** S-028 (Open-Meteo ensembles: ICON 39 members + GFS 30 members) + S-050 (ECMWF IFS, proposed — would extend the average to 3 models if it trials).
- **Result:** 2026-11-13 (day-5, FINAL READ — results/h79_weather_modelavg.jsonl): LAX only computable — ladder sigma 0.95°F (mu 69.45, SSE 0.0002; h4 mean 69.48, construction check +0.03) vs model-average 1.02°F (ICON 1.05 / GFS 0.99) → diff -0.07°F — the tightest read yet. NYC/CHI NULL (thin book: 3 two-sided legs each, need ≥4). Ensemble sigmas pulled for the record (results/s28_ensemble_nov13.json): NYC ICON 0.74 / GFS 0.56 (avg 0.65); CHI ICON 1.03 / GFS 1.19 (avg 1.11); LAX ICON 1.05 / GFS 0.99 (avg 1.02). Panel: 5 city-days, mean diff +0.286°F — inside the ≤0.3°F REJECT bar by 0.014°F (razor-thin; the sample is 5 city-days with 2 NULL days). VERDICT Nov 14 must adjudicate the thin margin. METHOD FIXES this run: the first two LAX fits were broken (unnormalized CDF points exceeding 1.0 pegged sigma at the 5.0 grid edge, mu 78; fit_normal models the SURVIVAL function, so CDF points must be converted to 1−p) — corrected: cumprobs normalized by total mass (1.01) + survival conversion; final fit mu 69.45, sigma 0.95, SSE 0.0002. S-050 route VERIFIED (ECMWF HTTPS portal, stream `enfo` — see sources.md); first pull due Nov 14. Window to Nov 13, verdict Nov 14.
  2026-11-12 (day-4, NULL — results/h79_weather_modelavg.jsonl): all three cities NULL — thin books, NYC 2 / CHI 2 / LAX 3 two-sided legs (need >=4 for the width fit, per the Nov 11 rule). Ensemble sigmas still pulled for the record (results/s28_ensemble_nov12.json): NYC ICON 1.05 / GFS 0.67 (avg 0.86); CHI ICON 0.48 / GFS 0.52 (avg 0.50); LAX ICON 0.76 / GFS 0.37 (avg 0.565). Panel stays 4 city-days, mean diff +0.375F — between the bars (confirm >=1.0, reject <=0.3). S-050 ECMWF trial still BLOCKED (fix-or-kill Nov 14; S3 global endpoint returns NoSuchBucket for ecmwf-opendata — region-specific check still open). Window to Nov 13, verdict Nov 14.
  2026-11-11 (day-3, NULL — results/h79_weather_modelavg.jsonl): all three cities NULL — thin books, 3 two-sided legs each (need >=4 for the width fit). CHI decayed intraday: 4 two-sided at the 08:58 PT h4 read, 3 by the 09:15 PT fit (a YES bid was pulled). Ensemble sigmas still pulled for the record: CHI ICON 1.41 / GFS 1.48 (avg 1.445); NYC ICON 0.91 / GFS 1.31 (avg 1.11); LAX ICON 0.92 / GFS 0.31 (avg 0.615). Panel stays 4 city-days, mean diff +0.375F — between the bars (confirm >=1.0, reject <=0.3). S-050 ECMWF trial BLOCKED again: the models=ecmwf_ifs param variant returns the deterministic temperature_2m_max only (no member keys) — 2-model average only. Fix-or-kill deadline Nov 14; the ECMWF open-data S3 route is the last remaining path. Window to Nov 13, verdict Nov 14.
  2026-11-09 (day-1, first read — results/h79_weather_modelavg.jsonl): LAX only computable — ladder sigma 1.13°F (mu 86.30, SSE 0.0011; h4 mean 86.25, construction check +0.05) vs ICON 1.12 (diff +0.01) vs GFS 0.24 (diff +0.89); model-average 0.68, diff +0.45°F — between the bars (above the ≤0.3°F reject bar, below the ≥1.0°F confirm bar). NYC/CHI NULL (thin book: 3 two-sided legs each, need ≥4; ensemble sigmas still pulled for the record: NYC ICON 0.60 / GFS 1.11; CHI ICON 0.47 / GFS 0.84). Panel: 1 of up to 12 city-days; the ladder tracks ICON almost exactly while GFS runs far tighter — the same pattern as Nov 5/6 — so the model-average diff is driven by the GFS–ICON disagreement, not the ladder. Window to Nov 13, verdict Nov 14.
  2026-11-10 (day-2): all three cities computable — NYC ladder sigma 0.65 (mu 61.5, SSE 0.0004; THIN: 3 two-sided legs, h4 gate failed) vs model-avg 0.74 -> diff -0.09; CHI sigma 1.55 (mu 65.35, SSE 0.0085; mu-check +0.60 vs h4 mean 64.75 — weakest fit, treat as indicative) vs model-avg 0.79 -> diff +0.76; LAX sigma 1.00 (mu 85.15, SSE 0.0006; mu-check +0.01 vs h4 mean 85.14) vs model-avg 0.62 -> diff +0.38. Panel: 4 city-days, mean diff +0.375F — between the bars (confirm >=1.0, reject <=0.3). S-050 ECMWF trial BLOCKED: the ensemble API serves no ecmwf_ifs data (nulls, no member keys) — 2-model average only. Rows in results/h79_weather_modelavg.jsonl. Window to Nov 13, verdict Nov 14.
- **Verdict:** REJECTED (2026-11-14) — panel mean diff +0.286°F over 5 city-days, inside the ≤0.3°F reject bar by 0.014°F: the ladder's width tracks the model-average sigma. The margin is razor-thin and the sample is thin (5 city-days, LAX-only on 3 of 5 days; 2 NULL days on thin books), so this is a weak reject — a bar-meeting rejection on a minimal, LAX-heavy sample, not strong evidence. The model-sensitivity question (H-060's open flag) is not fully closed: the ladder tracks ICON almost exactly on most days while GFS runs tighter, so the 2-model average inherits the GFS–ICON disagreement; S-050 (ECMWF, third model) would adjudicate which model is the outlier. Lesson in learnings.md.
- **Note:** Flash triage winner #2, 2026-11-09, ranked 2nd (23/35) — "addresses the H-060 model-sensitivity finding directly, with a clean falsifiable bar and free data". Red-team flags carried as falsification pressure: averaging sigmas of two distinct NWP models is statistically suspect (different biases and physics; the average can be a worse forecast than either) — if the ladder tracks ICON within 0.3°F on most days and GFS is the persistent outlier, the 2-model average is the wrong benchmark and the test's diff is model noise, not ladder signal. S-050 (ECMWF IFS) would adjudicate which model is the outlier. Method note: ensemble sigma uses population std (pstdev) across members; prior s28 files don't record which std was used, but pstdev-vs-sample differs by ~1.3% relative (~0.01–0.02°F) — immaterial to the metric.

## H-080 — Dec H0 YES: the no-hike tail leg over-fell on the hot CPI print (conditional on the Nov 11 ZQ close)
- **Proposed:** 2026-11-10 (Flash triage winner #1, 2026-11-10)
- **Status:** REJECTED (2026-11-11 — gate: Nov 10 ZQ close hold 0.0% < 8%; see Verdict)
- **Catalyst:** The Nov 10 ZQ close lands Nov 11 (the gate); the Dec FOMC meeting Dec 8–9.
- **Prediction:** The Dec H0 leg (no Dec hike) at 3.5c is priced below the futures-implied hold probability — the hot Oct CPI print repriced the Dec legs asymmetrically (H25 +6.5c, H0 −16c) and the tail leg over-fell; it should reprice up toward the ZQ-implied hold if the Nov 10 close confirms the hold at ≥8%.
- **Mechanism:** The print repriced the Dec legs asymmetrically — H25 rose only +6.5c (79.5 → 86.0) while H0 collapsed −16c (19.5 → 3.5). Two independent benchmarks priced the hold far higher than 3.5c: FedWatch hold 16.0% (Nov 9 row) and offshore Polymarket no-change 11.5% (Tue morning). The H0 leg is the least-traded Dec leg, and the H25+H0 sum fell from 99c to 89c on the print — the missing 10c is the over-reaction. The test is CONDITIONAL: it only trades if the Nov 10 ZQ close (Nov 11) confirms the hold at ≥8%; if the close shows the hold collapsed to ~3–4%, the leg is fairly priced and the candidate dies at the gate.
- **Test:** Nov 11: read the Nov 10 ZQ close (fedwatch_fallback.py) — the gate. If hold ≥8%, buy H0 YES at ≤5c and score the leg daily Nov 11–13. Verdict bar: CONFIRM if H0 mid ≥8c by Nov 13 (with the ZQ hold ≥8%); REJECT if H0 mid ≤5c or the ZQ hold <8% (the leg is fairly priced — the gate kills it); else INCONCLUSIVE. Sample: the Nov 11 ZQ close + 3 daily H0 reads. Free (ZQ fallback + prod ladder reads).
- **Counterparty:** the H0 leg's thin maker set + momentum flow selling the tail after the print. **Why-it-survives:** the tail leg is the least-traded Dec leg; the print's repricing was one-sided and the H25+H0 sum fell 10c — the leg's makers priced the print's hike-ward move into the tail at full force while the H25 leg moved only +6.5c. **Economics:** entry 3.5–5c (ask ~4c), taker fee ~1c, spread ~1c. If the ZQ hold confirms ≥8%, the leg should reprice to ≥8c (+4c); if ≥12%, to ≥12c (+8c). Probationary size: max loss $6.50 / 0.05 = ~130 contracts; a 5c move = $6.50.
- **Trade shape:** marketable buy KXFEDDECISION-26DEC-H0 YES at the ask (≤5c), ~130 contracts probationary ($6.50 max loss), prod client via CA egress, marketable only. Buy ONLY if the Nov 11 ZQ close shows hold ≥8% — no entry before the gate.
- **Source:** S-047 (CME ZQ direct read — the gate) + S-006 (Cleveland Fed nowcast, the print context).
- **Result:** 2026-11-11 (GATE READ — results/h80_dec_h0.jsonl): Nov 10 ZQ close landed via fedwatch_fallback.py (S-047 day-3 pull): Dec 9 meeting hold 0.0% / hike 92.0% (4.00–4.25%), 8.0% in the 4.25–4.50% bucket; Jan-27: 35.0/60.1/5.0. Settlements: DEC 26: 95.925. The gate (hold ≥8%) FAILS — the hold collapsed to 0.0%, exactly the prior the Nov 10 note flagged (the hot print shattered the pause thesis). H0 mid 3.5c is fairly priced — ABOVE the futures-implied hold (0.0%). Kalshi any-hike = H25 85.5 + H26 11.5 = 97.0c vs futures any-hike 92.0 + 8.0 = 100.0c. The test worked as designed: the conditional gate killed the candidate before capital, and the missing 10c in H25+H0 was H26 all along, not an over-reaction. VERDICT below.
  2026-11-10 (read 1, first read — results/h80_dec_h0.jsonl): Dec legs (prod client): H25 bid 84 / ask 85 / mid 84.5 (eased 1c from the 07:59 snapshot 85.5); H0 bid 3 / ask 4 / mid 3.5 (unchanged); H26 bid 12 / ask 13 / mid 12.5; C25 ask-only 1c; C26 ask-only 1c. The missing 10c from H25+H0 (89c) is EXPLAINED: H26 (the larger-hike leg, >25bp) sits at 12.5c — Flash's triage point confirmed live. Kalshi any-hike (H25+H26) = 97.0c matches offshore Polymarket's combined 97.7% (25bp 85% + larger 12.7%), NOT the FedWatch Nov 9 row (hike 84.0% / hold 16.0%). The prior is now that the Nov 10 ZQ close (Nov 11) will show the hold collapsing toward ~3–4% and the candidate will REJECT at the gate — the gate is doing its job. The gate read (Nov 11 ZQ close) is the verdict-relevant observation.
- **Verdict:** REJECTED (2026-11-11 — gate) — the Nov 10 ZQ close shows the Dec hold at 0.0%, below the 8% gate, so the H0 leg at 3.5c is fairly priced (above the futures-implied hold) and the candidate dies at the gate, exactly as designed. The test's conditional structure worked: the stale-benchmark risk (the pre-print FedWatch hold of 16.0%) was eliminated before any capital, and the "missing 10c" was H26 all along. No trade, no loss. Lesson in learnings.md.
- **Note:** Flash triage winner #1, 2026-11-10, ranked 1st — "best design because the conditional gate strictly eliminates proposer error (stale benchmark risk) before committing capital". Red-team flags carried as falsification pressure: the FedWatch 16.0% was pre-print (Nov 9) and the hot print shattered the pause thesis — the Nov 10 ZQ close will likely collapse toward 3–4%, i.e. toward Kalshi, not the other way around; and the missing 10c in H25+H0 is capital moving into H26 (confirmed live this run: H26 at 12.5c), not an over-reaction in H0. If the gate fires REJECT on Nov 11, that is the test working as designed, not a failure.

## H-081 — Kalshi vs PMUS Nov CPI ladder pair (cross-venue CPI basis)
- **Proposed:** 2026-11-10 (Flash triage winner #2, 2026-11-10)
- **Status:** TESTING (trade-track, hard window: Nov 21–Dec 9, 2026, verdict Dec 10, 2026; owner hypothesis job)
- **Catalyst:** Nov CPI print Dec 10; the PMUS Nov CPI market listing ~Nov 25 (the October PMUS CPI markets end Nov 25).
- **Prediction:** Kalshi's Nov CPI ladder prices mu −0.02% (T0.2 at 6c) while PMUS's Nov CPI market prices the modal outcome near the nowcast (~0.2%) — the cross-venue gap on the T0.2-equivalent leg is ≥10c, a pair trade (buy Kalshi T0.2 YES, take the PMUS equivalent the other way).
- **Mechanism:** Polymarket lists US CPI monthly markets (the October "October Inflation US - Monthly" market exists — 0.3% at 44% — and the Core CPI MoM market exists), so a November CPI monthly market very likely exists or will list on PMUS. Kalshi's Nov ladder prices mu −0.02% while the nowcast says +0.1881%; if PMUS's Nov CPI market prices near the nowcast, the two venues' CPI books disagree by ~15–40c on the same print. The two venues' CPI books are priced by different flows (Kalshi's thin CPI makers vs PMUS's crypto-native CPI traders) that never enforce joint consistency — the T-016 component-to-aggregate mechanism on a new market family (CPI, not Senate/Fed).
- **Test:** Nov 25: confirm the PMUS Nov CPI market has listed (market_find.py + PMUS gateway); read its BBO + settlement text. Nov 25–Dec 9: 5 reads of the cross-venue gap on the T0.2-equivalent leg (Kalshi T0.2 mid vs the PMUS ≥0.2% outcome mid). Verdict bar: CONFIRM if the gap is ≥10c on ≥3 of 5 reads; REJECT if the gap is ≤3c on all reads; INCONCLUSIVE if the market never lists in-window (re-propose at listing). Sample: 5 reads. Free (PMUS gateway + prod ladder reads).
- **Counterparty:** the two venues' different flows (Kalshi's thin CPI makers vs PMUS's crypto-native CPI traders) pricing the same print. **Why-it-survives:** nobody wires a Kalshi CPI ladder against a PMUS CPI market (the T-003 registry is Senate/Fed only); the two venues' CPI books are priced by different flows that never enforce joint consistency. **Economics:** if the PMUS-equivalent leg prices ≥20c vs Kalshi's 6c, the pair edge is ~14c gross; the Kalshi leg at 6c allows ~90 contracts probationary; a 10c convergence = $9.00.
- **Trade shape:** marketable buy Kalshi KXCPI-26NOV-T0.2 YES at the ask (≤7c) + the PMUS leg via the paired harness (T-003 rules: settlement-equivalence screen first — the CPI settlement (BLS m/m) is the same on both venues, but the rules text must be verified pair-by-pair per S-039). Paired execution only, never legged alone.
- **Source:** S-049 (survey consensus — the print context) + the T-003 pair harness (scanner/pair_trade.py).
- **Result:** 2026-11-25 (read 4, SCORED — results/h81_pmus_cpi_pair.jsonl): gap 0.0c, dead heat (PMUS 1/2 mid 1.5c, last trade 1.0c, OI 62.27; Kalshi T0.2 1/2 mid 1.5c). Scored reads 2 of 5 at 0.0c. Settlement-basis flag stands (PMUS >0.2% unrounded vs Kalshi ≥0.25%). Verdict Dec 10.
  2026-11-24 (read 3, SCORED — results/h81_pmus_cpi_pair.jsonl): gap 0.0c, dead heat (PMUS 1/2 mid 1.5c; Kalshi T0.2 1/2 mid 1.5c, two-sided today after Nov 23's one-sided NULL). Settlement-basis flag stands: PMUS pays on unrounded >0.2%, Kalshi T0.2 on unrounded ≥0.25% — not exactly equivalent. Verdict Dec 10.
  2026-11-23 (read 2 of 5 — results/h81_pmus_cpi.jsonl): NULL (not 0.0c) — Kalshi T0.2 has no quotable mid (one-sided, zero YES levels); PMUS cpic-uscpi-nov-mom-2026-12-10-gt0pt2pct bid 1/ask 2, mid 1.5c, last trade 1.0c, OI 62.27 — unchanged from Nov 21. Settlement-basis flag carried: PMUS pays on unrounded >0.2%, Kalshi T0.2 on unrounded ≥0.25% — not exactly equivalent; S-039 pair verification still open. Verdict Dec 10.
  2026-11-10 (read 1, first read — results/h81_pmus_cpi_pair.jsonl): market_find.py "November CPI" --venue pmus --live (index built 2026-11-10T15:56:48Z; pmus=26,664 mkts) — PMUS Nov CPI NOT FOUND: 29 matches, ALL October CPI markets (event 165138 YoY, 165229 MoM, 165230 Core MoM; ends 2026-11-25T04:00:00Z). Targeted "cpic november" query returns the same October matches. Kalshi KXCPI-26NOV exists (61 matches); T0.2 live book confirmed (5/7c per the H-077 day-3 read). The pair is untestable until the PMUS Nov CPI market lists (~Nov 25) — entry is QUEUED with a Nov 25 confirmation deadline. If it lists by Nov 25, the test runs Nov 25–Dec 9; if it never lists in-window, INCONCLUSIVE (untestable — re-propose at listing).
- **Verdict:** —
- **Note:** Flash triage winner #2, 2026-11-10, ranked 2nd — "genuine cross-venue structural basis with high convexity, though gating on PMUS market existence is required". Red-team flags carried as falsification pressure: PMUS CPI contracts may settle on unrounded BLS figures, core indices, or specific bracket definitions that differ slightly from Kalshi's strict m/m rounded-headline rules — the settlement text must be verified pair-by-pair (S-039) before any gap is scored; and PMUS liquidity in non-current-month CPI ladders is notoriously thin (wide 10c/30c books) — crossing the spread on BOTH venues to lock in the arbitrage destroys the edge, so the first scored read must verify the book depth on both legs, not just the mids.

---

## H-082 — PPI print-response: does the Dec hike leg move on the Nov 13 PPI (Flash winner #1, 2026-11-11; trade-track)
- **Proposed:** 2026-11-11 (Flash triage winner #1, 2026-11-11, ranked 1st)
- **Status:** INCONCLUSIVE (2026-11-20 — ZERO scored ratios; unpowered by design; see Verdict)
- **Market(s):** KXFEDDECISION-26DEC-H25/H0; CME ZQ Dec-2026 (S-047 fallback)
- **Hypothesis:** The Dec hike leg under-reacts to the Oct PPI print (Nov 13) the way H-070 tests for CPI — the Fed book's makers don't wire the PPI print into the hike probability in real time, so the leg moves less than the futures-implied move (or with a delay). The print is a component (producer-price inflation data) that causally feeds the policy decision (the aggregate), and the two books are priced by different flows.
- **Mechanism:** The Oct CPI print (Nov 10) moved the Dec hike leg +6.5c vs a +8.0pp futures move (81% of the futures move) — the Fed book reprices on inflation prints. The Oct PPI prints Fri Nov 13, 8:30 ET — the last pre-Dec-FOMC inflation print after CPI. If the hike leg responds to PPI the way it responded to CPI, the print-response is a general mechanism (two tradeable prints, not one); if it does not respond, the CPI response was print-specific. The PPI surprise is actual vs the S-049 survey consensus (already being pulled).
- **Counterparty:** the Fed-book makers who price the hike leg off the futures consensus, not the live PPI print. **Why-it-survives:** same as H-070 — the PPI print and the Fed decision are priced by different books with different makers and different update speeds; the Fed book doesn't reprice on PPI in real time because its makers wait for the futures market to move first. Falsifiable: if the Fed leg moves ≥80% of the futures move within 2h of the PPI print, the books are already linked.
- **Economics:** a lag of 5c+ on the Dec hike leg (spread 1c, taker fee ~2c at 85c) nets ~2–3c after fees; at the probationary cap (~9 contracts) that's ~$0.20–0.30. The edge is the lag window (minutes to 2h), so the trade must fire fast. Honest: this is a small-sample test by design (2 releases); the value is the mechanism, and a confirm here justifies a standing release-day screen.
- **Trade shape:** BUY YES KXFEDDECISION-26DEC-H25 (if PPI is hot and the leg hasn't moved) or BUY YES H0 (if PPI is cool and the leg hasn't moved), at the executable ask, spread ≤2c, size ~9 contracts, route marketable via CA egress (Economics category). Fires only if the Fed leg is ≥5c behind the futures-implied move within 2h of the print.
- **Test:** Baseline (Nov 11): Dec H25 85.5c, H0 3.5c; ZQ Dec hike 92.0% (Nov 10 close). On Nov 13: read the Dec hike leg immediately after the PPI print (05:35 PT one-time read) and at the 07:12 PT watch, plus the fresh ZQ close (Nov 13 session lands Nov 14 — the ratio scores on the Nov 13 ZQ strip's implied move, or the Nov 14 close). Compute ΔKalshi (post-print H25 − pre-print H25) and ΔFedWatch (post-print hike % − pre-print hike %). Metric: the Kalshi move as a fraction of the futures move. Verdict bar: CONFIRM if |ΔKalshi| < 50% of |ΔFedWatch| while |ΔFedWatch| ≥5pp (Kalshi under-reacts to the print vs futures); REJECT if |ΔKalshi| ≥80% of |ΔFedWatch| (Kalshi tracks futures on the print). Second vol window: FOMC minutes Nov 18, 14:00 ET, same design. Sample: 2 releases. Free (Kalshi + S-047 ZQ fallback + S-049 consensus).
- **Catalyst:** Oct PPI Nov 13, 8:30 ET; FOMC minutes Nov 18, 14:00 ET.
- **Source:** Kalshi KXFEDDECISION-26DEC-H25/H0 (prod client via CA egress); S-047 (CME ZQ direct read) as the futures benchmark; S-049 (survey consensus — the PPI surprise).
- **Result:** 2026-11-20 (VERDICT DAY, final levels — results/h82_ppi_fed_response.jsonl): Dec H25 90.5c (bid 90/ask 91, 08:03 PT snapshot; −1.0c vs Nov 19 91.5c), H0 6.5c (was 3.5c). ZQ Dec hike 93.5% (last_good Nov 18, stale — FedWatch pull skipped, 6 consecutive failures). No new ratio observation; the panel closes with ZERO scored ratios. Verdict below.
  2026-11-19 (progress note, post-minutes drift): Dec H25 91.5c (was 92.5c Nov 18 pre-minutes), H0 3.5c (was 2.5c); ZQ Dec hike 93.5% (FRESH Nov 18 close, pulled this run — was 95.5% Nov 16). MINUTES WINDOW = second vol window (scored from the 2h snapshots, results/h82_ppi_fed_response.jsonl): Kalshi Dec H25 -1.0c in 13 min, -2.0c by +2h; ZQ -2.0pp over the 2-day window containing the minutes — direction agrees, ratio UNSCORED on window mismatch. Panel still holds ZERO scored ratios — verdict Nov 20 must adjudicate on that basis (likely INCONCLUSIVE, unpowered). Window to Nov 19, verdict Nov 20.
  2026-11-18 (progress note, no release): Dec H25 92.5c (was 89.5c Nov 17), H0 2.5c (was 5.5c); ZQ Dec hike 95.5% (Nov 16 close, stale). No new ratio observation; second vol window = FOMC minutes TODAY 2pm ET / 11am PT — pre-minutes levels only. Window to Nov 19, verdict Nov 20.
  2026-11-17 (progress note, no release): Dec H25 89.5c (was 88.5c Nov 16), H0 5.5c; ZQ Dec hike 95.5% (Nov 16 close, fresh). No new ratio observation; second vol window = FOMC minutes Nov 18, 2pm ET. Window to Nov 19, verdict Nov 20.
  2026-11-16 (progress note, no release): Dec H25 88.5c (was 87.0c Nov 15), H0 4.5c; ZQ Dec hike 88.5% (Nov 13 close, stale). No new ratio observation; second vol window = FOMC minutes Nov 18, 2pm ET. Window to Nov 19, verdict Nov 20.
  2026-11-13 (PRINT DAY, first read — results/h82_ppi_fed_response.jsonl): Oct PPI printed COOLER — headline +0.3% m/m vs +0.4% Reuters/DJ consensus (surprise −0.1pp), core +0.3% vs 0.3% (surprise 0.0pp); 12-mo 6.5% vs 6.6% forecast (BLS 08:30 ET). Post-print read from the 08:03 PT snapshot: Dec H25 91.5c (bid 91/ask 92) vs the Nov 12 close 89.5c (+2.0c); H0 2.5c, H26 5.5c. The leg ROSE +2.0c on a cooler print — the wrong direction vs the surprise — but the ratio CANNOT score yet: the Nov 13 ZQ close lands Nov 14 (the futures move is unknown), and a small futures move (<5pp) is unscored, not a confirm. READ GAP (honest): the design's 05:35 PT one-time read and 07:12 PT watch did NOT land in results/h82_ppi_fed_response.jsonl — the snapshot read is the only post-print observation; recorded as missing reads, not as data. S-049 part 2 consumed (PPI consensus + surprise). Second vol window: FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-15 (progress note, no release): Dec H25 87.0c (was 88.5c Nov 14), H0 3.5c; ZQ Dec hike 88.5% (Nov 13 close, stale). No new ratio observation; second vol window = FOMC minutes Nov 18, 2pm ET (verified via web search today). Window to Nov 19, verdict Nov 20.
  2026-11-14 (PPI ratio scored — results/h82_ppi_fed_response.jsonl): Nov 13 ZQ close (S-047 fallback) Dec hike 88.5% vs Nov 12 close 85.5% -> +3.0pp; Kalshi Dec H25 89.5 -> 91.5c (+2.0c), ratio 67%. |dFedWatch| 3.0pp < 5pp threshold, so per the design note this is UNSCORED, not a confirm — the leg tracked futures at 67% on a small move, in the same direction as futures (both rose on a cooler print). Second vol window: FOMC minutes Nov 18. Window to Nov 19, verdict Nov 20.
  2026-11-11 (baseline, first read — results/h82_ppi_fed_response.jsonl): pre-print levels: Dec H25 85.5c (bid 85/ask 86, 08:02 PT snapshot), H0 3.5c (bid 3/ask 4), H26 11.5c (bid 11/ask 12); ZQ Dec hike 92.0% / hold 0.0% (Nov 10 close, S-047 day-3 pull). PPI consensus not yet pulled (S-049 part 2, due Nov 13 morning). First post-print read: the 05:35 PT one-time read + the 07:12 PT watch, Nov 13.
- **Verdict:** INCONCLUSIVE (2026-11-20) — ZERO scored ratios on a two-release design. The PPI window: the print was cooler (headline +0.3% vs +0.4% consensus, surprise −0.1pp), the leg ROSE +2.0c (wrong direction vs the surprise), but the ZQ move was +3.0pp — below the 5pp threshold, so per design it is UNSCORED, not a confirm (the leg tracked futures at 67% on a small move). The 05:35 PT one-time read and the 07:12 PT watch never landed — a read gap recorded honestly, not as data. The minutes window: the leg moved −1.0c in 13 min and −2.0c by +2h while ZQ fell 2.0pp over the 2-day window containing the minutes — direction agrees, ratio UNSCORED on the window mismatch. CONFIRM needs a <50% ratio on a ≥5pp move; REJECT needs ≥80% — neither bar has a single scored observation. The mechanism is unpowered as designed here, not disproved; the same two lessons as H-070 apply (intraday ZQ benchmark, wired post-release read naming its legs) before the next release (Core PCE Nov 25, payrolls Dec 4). Lesson in learnings.md.
- **Note:** Flash triage winner #1, 2026-11-11, ranked 1st — "fast, clean, high-conviction test of venue update-lag that exploits proven slow-maker mechanics on a hard catalyst (Nov 13 8:30 ET)". Red-team flags carried as falsification pressure: PPI carries vastly less incremental weight for the FOMC than CPI, especially with Oct CPI already printed 3 days prior — if ZQ futures twitch on low-liquidity noise at 8:30 ET and Kalshi does not reprice, Kalshi is likely correctly fading the noise rather than lagging the signal; the test must score the move against the PPI SURPRISE (actual vs consensus), not the raw print, and a small futures move (<5pp) is unscored, not a confirm.

---

## H-083 — Dec H26 (larger-hike leg) vs the ZQ >25bp bucket (Flash winner #2, 2026-11-11; validation-track)
- **Proposed:** 2026-11-11 (Flash triage winner #2, 2026-11-11, ranked 2nd)
- **Status:** REJECTED (2026-11-20 — reject bar met on count, 5 of 9 reads ≤2c; confirm unreachable; sign unstable all 9 reads; see Verdict)
- **Market(s):** KXFEDDECISION-26DEC-H26; CME ZQ Dec-2026 (S-047 fallback)
- **Hypothesis:** Kalshi's H26 leg (a >25bp Dec hike) sits ≥5c from the ZQ-implied >25bp probability on the panel mean — a cross-venue level gap on the same outcome, on the least-traded Dec leg, with no ZQ-futures basis objection (the ZQ bucket IS the futures-implied probability of the same rate outcome).
- **Mechanism:** The Nov 10 ZQ close puts 8.0% in the 4.25–4.50% bucket (a >25bp Dec hike) while Kalshi's H26 leg sits at 11.5c — a 3.5c gap on the same outcome. The H-080 gate lesson applies: use the fresh ZQ close as the benchmark, not the stale pre-print FedWatch. The H26 leg is the least-traded Dec leg; the print's repricing was one-sided and the H25+H0 sum fell 10c while H26 absorbed it.
- **Counterparty:** H26's thin maker set + momentum flow that bought the larger-hike leg on the hot print. **Why-it-survives:** nobody wires the ZQ bucket probabilities into the H26 leg — the Dec legs are priced by different retail flows and the >25bp bucket is a futures construct, not a prediction-market price. Falsifiable: if the H26 mid tracks the ZQ bucket within 2c on ≥3 reads, the legs are already linked and there is no dislocation.
- **Economics:** n/a (validation-track); its value is adjudicating whether the Dec legs' tail pricing is consistent with futures, and setting the benchmark for any future H26 trade.
- **Test:** Daily Nov 12–19: Kalshi H26 mid (08:02 PT snapshot, prod client via CA egress) vs the latest ZQ 4.25–4.50% bucket % (fedwatch_fallback.py, trade_date labeled). Metric: gap = Kalshi H26 mid − ZQ bucket %. Verdict bar: CONFIRM if the gap is ≥5c on ≥3 of 5 reads (a persistent level dislocation); REJECT if ≤2c on ≥3 reads. Sample: 5 daily reads. Free (ZQ fallback + prod ladder reads).
- **Catalyst:** FOMC minutes Nov 18; Dec meeting Dec 8–9.
- **Source:** Kalshi KXFEDDECISION-26DEC-H26 (prod client via CA egress); S-047 (CME ZQ direct read) as the futures benchmark.
- **Result:** 2026-11-20 (VERDICT DAY, POST-WINDOW read — results/h83_dec_h26_zq.jsonl): H26 bid 2 / ask 3 / mid 2.5c (08:03 PT snapshot; was 6.5c) vs ZQ >25bp bucket 6.5% (last_good Nov 18, stale) -> gap **−4.0c**. OUT-OF-WINDOW: the test window closed Nov 19, so this read does NOT enter the panel — the verdict scores the Nov 12–19 panel (9 reads). Recorded for the record: the gap flipped sign again (−4.0c), the 10th straight read with an unstable sign.
  2026-11-19 (day-9 — results/h83_dec_h26_zq.jsonl): H26 bid 6 / ask 7 / mid 6.5c (08:03 PT snapshot; unchanged) vs FRESH Nov 18 ZQ >25bp bucket 6.5% (fedwatch_fallback.py run this run — was 4.5% on the stale Nov 16 close) -> gap **0.0c** — dead center in the ≤2c reject bar. (The +2.0c gap in the first write of this note used the stale benchmark.) Panel vs fresh benchmarks where available: +3.5, -5.2, -9.0, -2.0, -2.0, -3.0, +1.0, +2.0, 0.0. The reject bar (≤2c on ≥3 reads) is met on count; the confirm bar (≥+5c on ≥3 of 5) is unreachable. Verdict Nov 20.
  2026-11-18 (day-8 — results/h83_dec_h26_zq.jsonl): H26 bid 6 / ask 7 / mid 6.5c (08:03 PT snapshot; was 5.5c) vs ZQ 4.25–4.50% bucket 4.5% (Nov 16 close, stale) -> gap +2.0c — AT the ≤2c reject-bar boundary. Panel: +3.5, -5.2, -9.0, -2.0, -2.0, -3.0, +1.0, +2.0 — the sign is unstable an 8th straight read; confirm bar (gap ≥+5c on ≥3 of 5) unreachable. Window to Nov 19, verdict Nov 20.
  2026-11-17 (day-7 — results/h83_dec_h26_zq.jsonl): H26 bid 5 / ask 6 / mid 5.5c (08:02 PT snapshot; was 8.5c) vs ZQ 4.25–4.50% bucket 4.5% (Nov 16 close, FRESH — was 11.5% Nov 13) -> gap +1.0c — INSIDE the <=2c reject bar. Panel: +3.5, -5.2, -9.0, -2.0, -2.0, -3.0 (stale bench), +1.0 — the sign is unstable a 7th straight read. Window to Nov 19, verdict Nov 20.
  2026-11-16 (day-6 — results/h83_dec_h26_zq.jsonl): H26 bid 8 / ask 9 / mid 8.5c (08:03 PT snapshot; was 9.5c) vs ZQ 4.25–4.50% bucket 11.5% (Nov 13 close, stale) -> gap -3.0c — the |gap| breaks the ≤2c streak (Nov 14–15 were -2.0c). Panel: +3.5, -5.2, -9.0, -2.0, -2.0, -3.0 — only 2 of 6 reads inside the ≤2c reject bar, so the reject bar (3 of 5) is not met; confirm bar still unreachable (0 of 6 in the confirm direction). Window to Nov 19, verdict Nov 20.
  2026-11-13 (day-3, third read — results/h83_dec_h26_zq.jsonl): H26 bid 5 / ask 6 / mid 5.5c (08:03 PT snapshot; was 7.5c); ZQ 4.25–4.50% bucket 14.5% (Nov 12 close, S-047; was 12.7%). Gap = -9.0c — the sign is UNSTABLE a third straight read (panel: +3.5, -5.2, -9.0): the ZQ tail bucket keeps rising while H26 keeps falling. A persistent |gap| with an unstable sign is two clocks disagreeing, not a dislocation (the H-040/H-067 template). Window to Nov 19, verdict Nov 20.
  2026-11-15 (day-5 — results/h83_dec_h26_zq.jsonl): H26 bid 9 / ask 10 / mid 9.5c (08:03 PT snapshot; unchanged) vs ZQ 4.25–4.50% bucket 11.5% (Nov 13 close, stale — Saturday, no new ZQ session) -> gap -2.0c, INSIDE the <=2c reject bar a 2nd straight read. Panel: +3.5, -5.2, -9.0, -2.0, -2.0 — sign unstable all 5 reads; confirm bar unreachable (0 of 5 in the confirm direction); reject bar needs the last read also <=2c for 3 of 5. Window to Nov 19, verdict Nov 20.
  2026-11-14 (day-4 — results/h83_dec_h26_zq.jsonl): H26 bid 9 / ask 10 / mid 9.5c (08:03 PT snapshot; was 5.5c); ZQ 4.25-4.50% bucket 11.5% (Nov 13 close, S-047; was 14.5%). Gap = -2.0c — INSIDE the <=2c reject bar (boundary). Panel: +3.5, -5.2, -9.0, -2.0 — sign unstable a 4th straight read; confirm bar unreachable (0 of 4 in the confirm direction); reject bar needs 2 more <=2c reads in the last read. Window to Nov 19, verdict Nov 20.
  2026-11-12 (day-2, second read — results/h83_dec_h26_zq.jsonl): H26 bid 7 / ask 8 / mid 7.5c (08:02 PT snapshot; was 11.5c); ZQ 4.25–4.50% bucket 12.7% (Nov 11 close, S-047; was 8.0%). Gap = -5.2c — the sign FLIPPED from day-1 (+3.5c): the ZQ tail bucket rose 4.7pp while H26 fell 4.0c. The gap is now |5.2c| but in the OPPOSITE direction from the hypothesis (H26 cheap vs futures, not rich). Panel: +3.5, -5.2. The confirm bar ("gap ≥5c on ≥3 of 5 reads") needs the direction adjudicated at verdict — a persistent |gap| with an unstable sign is two clocks disagreeing, not a dislocation (the H-040/H-067 template). Window to Nov 19, verdict Nov 20.
  2026-11-11 (day-1, first read — results/h83_dec_h26_zq.jsonl): H26 bid 11 / ask 12 / mid 11.5c (prod client, verified live today); ZQ 4.25–4.50% bucket 8.0% (Nov 10 close, S-047 day-3 pull). Gap = +3.5c — between the bars (confirm ≥5c, reject ≤2c). Panel: 1 of 5 reads. Window to Nov 19, verdict Nov 20.
- **Verdict:** REJECTED (2026-11-20) — panel of 9 reads vs fresh benchmarks where available: +3.5, −5.2, −9.0, −2.0, −2.0, −3.0, +1.0, +2.0, 0.0. The REJECT bar (gap ≤2c on ≥3 reads) is met on count — 5 reads inside, including 0.0c on the final day against the fresh Nov 18 ZQ bucket. The CONFIRM bar (gap ≥+5c on ≥3 of 5) is unreachable — 0 of 9 reads in the confirm direction. The sign flipped 4 times across the panel (the gap was +3.5c on day 1, −9.0c on day 3, 0.0c on day 9) — a persistent |gap| with an unstable sign is two clocks disagreeing, not a dislocation (the H-040/H-067 template, confirmed a third time). The Dec H26 tail leg tracks the ZQ >25bp bucket within 2c on a majority of reads; there is no persistent level dislocation on this leg. The M-10 Jan/Mar tail-leg slot remains untested (the Jan H26 leg is a different book with a different benchmark bucket). Lesson in learnings.md.
- **Note:** Flash triage winner #2, 2026-11-11, ranked 2nd — "solid, zero-cost validation study that fixes H-080's stale-data flaw and tests whether low-probability macro tails are structurally unanchored". Red-team flags carried as falsification pressure: the 3.5c gap is within the combined bid/ask bands and settlement basis of the two instruments (H26 spread 1c on an 11c contract is a 9% spread; the ZQ tail bucket involves term-premium assumptions and low tick resolution at the boundary) — the gap may be pure bid/ask friction and rounding noise, not a dislocation; the test must score the gap against the executable ask, not the mid, and a gap inside the spread is not an edge.

---

## H-084 — The daily ladder's ATM leg vs the Deribit smile: is the richness real or a fit artifact? (Flash winner #1, 2026-11-12; validation-track)
- **Proposed:** 2026-11-12 (Flash triage winner #1, 2026-11-12, ranked 1st)
- **Status:** INCONCLUSIVE (2026-11-20 — panel +3.95, +3.38, +2.46, +1.16, +1.15; both bars unreachable; see Verdict)
- **Hypothesis:** The daily ladder's ATM leg is genuinely rich vs the correct (smile) benchmark — the +2.5c to +5.5c dev vs the symmetric lognormal fit is NOT a fit artifact of forcing a symmetric curve onto a put-skewed smile.
- **Mechanism:** The H-072 fit is a symmetric lognormal; the Deribit smile is put-skewed (IV 89.21% at strike 66000 vs ATM 41.62%). Flash's skepticism is that the ATM "richness" is 100% model error — a symmetric fit mechanically misprices the center of a skewed distribution. The adjudication recomputes the ATM leg's dev against the smile-implied probability (S-051). Day 1 already cuts against Flash: the Nov 12 ATM leg's dev vs the smile is +3.95c, LARGER than vs the fit (+2.52c) — the put skew lowers the smile-implied P(≥71250) below the fit-implied, so the leg looks richer, not cheaper.
- **Counterparty:** none (validation-track). **Why-it-survives:** n/a — the value is adjudicating whether the ATM residual is a trade or a fit artifact before anyone trades it.
- **Economics:** n/a (validation-track); if the richness is real at ≥4c, the ATM leg is a fade candidate for a later trade-track test.
- **Test:** Daily Nov 12–19: the daily ladder's ATM leg mid vs the smile-implied probability (S-051 extraction, interpolated smile IV at the strike, Black d2). Metric: dev_smile = leg mid − smile-implied P. Verdict bar: CONFIRM (ATM leg genuinely rich) if dev_smile ≥4c on ≥3 of 5 reads; REJECT (fit artifact) if dev_smile ≤2c on ≥4 of 5 reads. Sample: 5 daily reads. Free (reuses the H-072 fit + S-051 smile).
- **Catalyst:** daily.
- **Source:** H-072 fit (results/h72_btc_deribit.jsonl); S-051 smile (results/s51_deribit_smile.jsonl).
- **Result:** 2026-11-20 (VERDICT DAY — no new read; panel complete at 5 reads, Nov 12–16): panel +3.95, +3.38, +2.46, +1.16, +1.15 — 0 of 5 at the ≥4c confirm threshold, 2 of 5 at the ≤2c reject threshold. Both bars unreachable. Verdict below. (The Nov 18 panel-external read, dev_smile +1.25c, is a 3rd sub-2c read outside the panel; it does not change the arithmetic.)
  2026-11-19: no read — panel complete at 5 reads (Nov 12–16); verdict Nov 20. (Panel-external read Nov 18, btc_daily_read.py 11:50 PT, recorded in results/h84_atm_smile.jsonl: dev_smile +1.25c, sigma dev −7.0% — a 3rd sub-2c read, but outside the 5-read panel; it does not change the verdict arithmetic.)
  2026-11-17: no read — panel complete at 5 reads (Nov 12–16); both bars unreachable, trending INCONCLUSIVE. Verdict Nov 20.
  2026-11-16 (day-5, FINAL PANEL POINT — results/h84_atm_smile.jsonl): BTC index $64,570.42 (flat overnight, +0.05%); 17NOV26 ATM IV 49.99% (expiry-roll-confounded vs 16NOV26 62.65%). Event KXBTCD-26NOV1617 (closes 17:00 ET, T=5.13h): 20 orderbook-verified two-sided legs, fit mu $64,595.42, sigma $825, SSE 0.0034, sigma dev +5.6% vs time-scaled Deribit. ATM leg T64499.99 mid 54.5c; fit-implied 54.6c (dev_fit -0.1c); smile-implied 53.35c -> dev_smile +1.15c — INSIDE the ≤2c reject bar (2nd sub-2c read). Panel COMPLETE: +3.95, +3.38, +2.46, +1.16, +1.15 — 0 of 5 at the ≥4c confirm threshold, 2 of 5 at the ≤2c reject threshold; BOTH bars unreachable. Verdict Nov 20 (trending INCONCLUSIVE). Window to Nov 19, verdict Nov 20.
  2026-11-13 (day-2, second read — results/h84_atm_smile.jsonl): ATM leg T68499.99 mid 57.5c (the strike moved with the crash: index $68,558); lognormal-fit-implied 53.07c (dev_fit +4.43c); smile-implied 54.12c (smile IV interpolated at the strike; index $68,557.75; T=4.917h) → dev_smile +3.38c — between the bars again (confirm ≥4c, reject ≤2c). Panel: day-1 +3.95c, day-2 +3.38c — 0 of 2 at the ≥4c confirm threshold, 0 of 2 at the ≤2c reject threshold. The richness is real-ish but sub-threshold both days. Window to Nov 19, verdict Nov 20.
  2026-11-15 (day-4 — results/h84_atm_smile.jsonl): BTC index $64,540 (crashed again, -1.27% overnight); 16NOV26 ATM IV 62.65% (spike). Event KXBTCD-26NOV1517 (closes 17:00 ET, T=5.168h): 20 orderbook-verified two-sided legs, fit mu $64,540, sigma $850, SSE 0.0033, sigma dev -13.4% vs time-scaled Deribit. ATM leg T64499.99 mid 52.5c; fit-implied 51.89c (dev_fit +0.61c); smile-implied 51.34c -> dev_smile +1.16c — INSIDE the <=2c reject bar (first sub-2c read). Panel: +3.95, +3.38, +2.46, +1.16 — 0 of 4 at the >=4c confirm threshold, 1 of 4 at the <=2c reject threshold; BOTH bars unreachable with one read left (confirm needs 3 of 5 >=4c, reject needs 4 of 5 <=2c) — trending INCONCLUSIVE at the Nov 20 verdict. Window to Nov 19, verdict Nov 20.
  2026-11-14 (day-3 — results/h84_atm_smile.jsonl): BTC crashed again (index $65,368, -8.47pp IV day was yesterday; today 15NOV26 ATM IV 57.69%, spike). Event KXBTCD-26NOV1417 (closes 17:00 ET, T=5.073h): 20 orderbook-verified two-sided legs, fit mu $65,418, sigma $1,000, SSE 0.0039, sigma dev +10.2% vs time-scaled Deribit. ATM leg T65249.99 mid 57.5c; fit-implied 56.68c (dev_fit +0.82c); smile-implied 55.04c (smile IV 56.38% interpolated) -> dev_smile +2.46c — between the bars again (confirm >=4c, reject <=2c). Panel: +3.95, +3.38, +2.46 — 0 of 3 at either bar; the richness is real-ish but sub-threshold and falling. Window to Nov 19, verdict Nov 20.
  2026-11-12 (day-1, first read — results/h84_atm_smile.jsonl): ATM leg T71249.99 mid 76.50c; lognormal-fit-implied 73.98c (dev_fit +2.52c); smile-implied 72.55c (smile IV 42.85% interpolated at the strike; index $71,690.96; T=4.976h) → dev_smile +3.95c — a hair below the 4c CONFIRM threshold, and LARGER than the fit dev: the smile does NOT explain the richness on day 1; it deepens it. The two upside tail legs show the same pattern (T72999.99: dev_smile +3.21c vs fit +2.34c; T73249.99: +2.56c vs +2.16c). Method caveat: single-strike Black delta with the interpolated smile IV, not the full RND integration — the full Breeden-Litzenberger density is the S-051 refinement; the direction is robust (the smile slopes down through the ATM strike, so the RND puts more mass below it than the lognormal fit). Panel: 1 of 5 reads, 1 at the ≥4c boundary. Window to Nov 19, verdict Nov 20.
- **Verdict:** INCONCLUSIVE (2026-11-20) — panel +3.95, +3.38, +2.46, +1.16, +1.15. CONFIRM needs dev_smile ≥4c on ≥3 of 5 (0 of 5 — day 1 came 0.05c short); REJECT needs ≤2c on ≥4 of 5 (2 of 5). Both bars unreachable. The richness is real-ish but sub-threshold and FALLING — the first two reads (3.95, 3.38) came on the crash-repricing days Nov 12–13, the last two (1.16, 1.15) on the quieter Nov 15–16 ladder — and the smile does NOT explain it (dev_smile > dev_fit on day 1), so Flash's "100% fit artifact" claim is itself rejected even though the confirm bar is not met. The panel-external Nov 18 read (+1.25c) agrees with the decay. The ATM leg carries a ~1–3c residual that is neither a 4c trade nor a 0c artifact — a small, decaying richness, not a live edge at this size. Any future ATM fade needs the full RND integration (S-051 refinement) and a fresh panel, not this one. Lesson in learnings.md.
- **Note:** Flash triage winner #1, 2026-11-12, ranked 1st — "essential model validation... prevents deploying capital into illusions". Red-team flags carried as falsification pressure: Flash argued the richness is 100% fit error — day 1 already contradicts that (dev_smile +3.95c > dev_fit +2.52c). The single-strike delta is an approximation; the full RND integration could move the number, and the ATM leg's dev is partly a fit residual by construction (the fit is pulled by the tails).

---

## H-085 — IV-crush over-response fade on the daily BTC ladder (Flash winner #2, 2026-11-12; trade-track)
- **Proposed:** 2026-11-12 (Flash triage winner #2, 2026-11-12, ranked 2nd)
- **Status:** REJECTED (2026-11-17 — crush days 2 of 2 at ≤0c; the REJECT bar is met arithmetically, see Verdict)
- **Market(s):** KXBTCD daily ladder deep tail legs; Deribit ATM IV (S-041)
- **Hypothesis:** After an overnight Deribit ATM IV fall ≥5pp (an IV-crush day), the Kalshi daily ladder's sigma over-responds (~1.4x on the two crush days so far) and its deep tail legs are underpriced vs the Deribit-implied distribution — buying them at the morning read and exiting at the 17:00 ET close captures the intraday reversal of the over-compression.
- **Mechanism:** On Nov 10 (IV +6.58pp) and Nov 11 (IV −8.29pp) the ladder's sigma moved 149.7% and 138.2% of the IV-implied move (T-corrected) — the makers reprice the ladder off the overnight index move and realized vol, not just IV. On a crush day the ladder is over-compressed in the morning; the tails are too cheap. The trade is the morning-after reversal, not the ratio itself.
- **Counterparty:** the ladder's makers, who reprice the whole ladder off the overnight move instead of the IV change. **Why-it-survives:** the over-response is a repricing-rule artifact; nobody trades the morning-after reversal on a 5-hour ladder.
- **Economics:** deep tail legs ~2-5c, spread 1-2c, taker fee ~0.3c; a 2-3c intraday reversal at probationary size (~80 contracts at 3c, $2.40 max loss) is ~$2.00. Honest: probationary size only — the tail book is thin, and there is no systematic depth feed (S-040 deprecated).
- **Trade shape:** On the morning after an overnight Deribit ATM IV fall ≥5pp, BUY YES on the daily ladder's deep tail legs (strikes ~$1,500 from the index, ~2-5c) at the morning read; exit at the 17:00 ET close. Size ~80 contracts at the probationary cap; route marketable via the prod client (Economics category). Fires only on a crush day.
- **Test:** On each IV-crush day (trigger: overnight Deribit ATM IV fall ≥5pp), record the tail legs' morning mid and close value (settlement: 100c if the strike is hit, 0c otherwise — or the 17:00 ET ladder read if the leg is still live). Metric: mean tail-leg P&L per crush day. Verdict bar: CONFIRM if mean P&L ≥ +2c on ≥2 of 3 crush days; REJECT if ≤0c on ≥2 of 3. Sample: 3 IV-crush days. Free (reuses the H-072/H-074 reads).
- **Catalyst:** conditional — the next IV-crush day within 14 days (two such days in the last three).
- **Source:** Deribit ATM IV (S-041 chain); Kalshi daily ladder (H-072 fit + orderbook reads).
- **Result:** 2026-11-17 (EXIT SCORED, crush day 2 of 3 — results/h85_iv_crush_fade.jsonl): KXBTCD-26NOV1617 settled at $65,279.23 (expiration_value) — BELOW all four fade strikes, so all four legs settle 0. Mean P&L -3.0c/leg (T65999.99 -5.5c, T66499.99 -3.5c, others -1.5c) — REJECT direction. The index ROSE $709 into the close (morning $64,570 -> close $65,279) but stayed below the lowest fade strike ($65,999.99): the morning-after reversal did not reach the strikes. Crush days scored: 2 of 3, both <=0c — the REJECT bar (<=0c on >=2 of 3) is met arithmetically and the CONFIRM bar (>=+2c on >=2 of 3) is unreachable, so the verdict is given today, 10 days early (the H-073 precedent). VERDICT below.
  2026-11-16 (day-5, TRIGGER FIRED — crush day 2 of 3 — results/h85_iv_crush_fade.jsonl): Deribit ATM IV FELL -12.66pp overnight (16NOV26 62.65% → 17NOV26 49.99%) — the ≥5pp-fall trigger FIRES; the overnight index move is +0.05% (FLAT), so unlike Nov 13 this crush day has NO crash skew — a cleaner fade observation (caveat: the IV change is expiry-roll-confounded, same construction as Nov 13). Fade legs recorded at the morning read: T65999.99 5.5c (bid 5/ask 6 — just above the 2–5c band), T66499.99 3.5c, T67499.99 1.5c, T67999.99 1.5c. Exit = the 17:00 ET close today; the day-5 P&L scores when the close lands. Crush days scored: 1 of 3 (Nov 13, -2.0c/leg, reject direction). Window to Nov 26, verdict Nov 27.
  2026-11-13 (day-2, TRIGGER FIRED — results/h85_iv_crush_fade.jsonl): Deribit ATM IV FELL -8.47pp overnight (41.62% → 33.15%) — the ≥5pp-fall trigger FIRES, the first crush day in the window (trigger base rate now 3 crush days in the last 5 sessions). Fade legs recorded at the morning read: T69999.99 3.5c, T70499.99 1.5c, T71499.99 1.5c, T71999.99 1.5c. Exit = the 17:00 ET close value; the day-2 P&L scores when the close lands. NOTE: the crush coincided with a -$3,133 index crash — the H-085 red-team flag (crash skew confounds the ratio) is live on this observation; the test scores realized P&L, not the ratio.
  2026-11-15 (day-4, NULL — results/h85_iv_crush_fade.jsonl): NO trigger day — Deribit ATM IV ROSE overnight (15NOV26 57.69% -> 16NOV26 62.65%, +4.96pp, expiry-roll-confounded and below the >=5pp threshold), so the >=5pp-fall trigger did not fire. Crush days scored: 1 of 3 (Nov 13, -2.0c/leg, reject direction). S-052 day-2 attribution (Nov 13 tape, count_fp): takers WERE buying the fade legs by count (49.4–71.6% YES share) into the crash — the fade caught taker flow, not maker thin quotes, and still lost. Window to Nov 26, verdict Nov 27.
  2026-11-14 (EXIT SCORED, crush day 1 of 3 — results/h85_iv_crush_fade.jsonl): KXBTCD-26NOV1317 settled at $68,332.67 (expiration_value, market objects finalized) — BELOW all four fade strikes, so all four legs settle 0. Mean P&L -2.0c/leg (T69999.99 -3.5c, others -1.5c) — REJECT direction (1 of 3 crush days <=0c). The crash kept falling into the close (morning index $68,558 -> close $68,333); the morning-after fade caught a falling knife, as the red-team flag warned. Window to Nov 26, verdict Nov 27.
  2026-11-12 (day-1, NULL — results/h85_iv_crush_fade.jsonl): NO trigger day — Deribit ATM IV ROSE +3.95pp (37.67% → 41.62%), so the ≥5pp-fall trigger did not fire. Stays TESTING with a one-line note. Trigger base rate so far: 2 crush days in the last 4 sessions (Nov 10, Nov 11); the 14-day window needs 3.
- **Verdict:** —
- **Verdict:** REJECTED (2026-11-17) — two crush days scored, both at ≤0c/leg (Nov 13: −2.0c/leg; Nov 16: −3.0c/leg), so the REJECT bar (≤0c on ≥2 of 3) is met and the CONFIRM bar (≥+2c on ≥2 of 3) is unreachable with one crush day left. The morning-after fade loses on both crash shapes: Nov 13 the index kept falling into the close; Nov 16 it rose $709 but stayed below the lowest fade strike. The over-response (H-074's ~1.4x) does not reverse intraday into the tails — the ladder's morning sigma is a repricing of the overnight move, not a mispricing that mean-reverts by the close, and the S-052 tape (takers buying the fade legs into the crash) shows the flow was with the fade and still lost. Lesson in learnings.md.
- **Note:** Flash triage winner #2, 2026-11-12, ranked 2nd — "the only trade-track pitch with live listings, active volatility, immediate intraday turnover". Red-team flags carried as falsification pressure: the 1.4x over-response is confounded by crash skew (both crush days were big index-crash days; the lognormal fit misreads jump-diffusion as sigma); buying deep tails morning-after is catching a falling knife (a further 2% intraday trend burns the OTM legs to zero); and crossing a 1-2c spread on a 2-5c leg needs a ~50% move just to scratch fees. The test must score realized P&L, not the ratio — the ratio alone is not a trade.

---

## H-086 — Deribit weekend IV benchmark-side test: is the weekend IV crush a Deribit calendar effect? (Flash winner #1, 2026-11-13; validation-track)
- **Proposed:** 2026-11-13 (Flash triage winner #1, 2026-11-13, ranked 1st, 31/35)
- **Status:** INCONCLUSIVE (2026-11-17 — 1 of 3 weekends counted, both bars unreachable; see Verdict)
- **Market(s):** Deribit BTC options ATM IV (S-041)
- **Hypothesis:** Deribit's own short-dated ATM IV has a weekend calendar effect — the weekend IV is ≥10pp below the adjacent weekday IV — so H-072's weekend sigma devs are partly benchmark error, not ladder mispricing.
- **Mechanism:** H-072's weekend devs (−35.6%, −39.5%) assume Deribit's ATM IV is the right benchmark on weekends. But Deribit's short-dated IV crushed into the weekend (19.43% Sat Nov 7 vs 34–42% on weekdays) — if the Deribit IV term structure itself has a weekend calendar effect (theta crush on 1-day expiries, low weekend realized vol), the ladder's weekend "compression" is benchmark error. This test measures the benchmark's own weekend behavior and adjudicates T-017's basis risk in writing (the one substantive Argon EXIT reason on T-017).
- **Counterparty:** n/a (validation-track). **Why-it-survives:** adjudicates the one substantive Argon EXIT reason on T-017; nobody has measured the Deribit-side weekend IV pattern. **Economics:** n/a (validation-track); its value is the T-017 basis-risk answer.
- **Test:** Retrospective panel (Nov 7–8 weekend + Nov 9–13 weekday IVs, from the H-072/H-074 rows on file) + the live weekend Nov 14–15 (track a FIXED expiry, 16NOV26, Fri→Sat→Sun→Mon to remove the expiry roll). Metric: weekend-mean ATM IV − adjacent weekday-mean ATM IV, in pp. Verdict bar: CONFIRM (benchmark-side artifact) if the weekend IV is ≥10pp below the adjacent weekday IV on ≥2 of 3 weekends; REJECT if the weekend IV is within 5pp of the adjacent weekday IV on ≥2 of 3 weekends (no weekend pattern in the benchmark — the ladder's compression is real). Sample: 3 weekends. Free (S-041 Deribit, retrospective + 1 live pull).
- **Catalyst:** the Nov 14–15 weekend; the Nov 7–8 weekend on file.
- **Source:** S-041 (Deribit ATM IV).
- **Result:** 2026-11-16 (day-4, LIVE WEEKEND — Mon leg NULL — results/h86_deribit_weekend_iv.jsonl): 16NOV26 EXPIRED 08:00 UTC today — no Mon ATM IV exists for the fixed expiry, so the weekend-2 fixed-expiry comparison (Sat 57.22% / Sun 62.65% vs Mon) is UNSCORABLE. Context only: next expiry 17NOV26 prints 49.99% — not a Mon print for 16NOV26, not comparable. Panel: 1 of 3 weekends counted (weekend 1, -12.59pp); weekend 2 unscorable; no third weekend exists in the window. BOTH bars unreachable (confirm needs ≥2 of 3 weekends ≥10pp below; reject needs ≥2 of 3 within 5pp). Verdict Nov 17 (trending INCONCLUSIVE). Window to Nov 16, verdict Nov 17.
  2026-11-13 (day-1, retrospective panel — results/h86_deribit_weekend_iv.jsonl): IVs on file: Sat Nov 7 19.43% (8NOV26), Sun Nov 8 34.15% (9NOV26), Mon Nov 9 36.09%, Tue Nov 10 42.67%, Wed Nov 11 34.38%, Thu Nov 12 41.62%, Fri Nov 13 33.15%. Weekend 1 mean 26.79% vs adjacent weekday-mean (Mon + Tue) 39.38% → −12.59pp — weekend 1 COUNTS toward the bar (≥10pp). Day-level: Sat −16.66pp vs Mon, Sun −1.94pp — the crush is Sat-only. CAVEAT: each day's IV is for a different expiry (the expiry after the close), so the expiry roll confounds the weekend pattern; the live weekend tracks a fixed expiry (16NOV26). Ladder context: H-072 weekend sigma devs −35.6% / −39.5% — the ladder compressed on BOTH weekend days while Deribit crushed only on Sat, so the benchmark-side story explains Sat partially at best. Panel: 1 of 3 weekends counted. Window to Nov 16, verdict Nov 17.
  2026-11-15 (day-3, LIVE WEEKEND — results/h86_deribit_weekend_iv.jsonl): 16NOV26 ATM IV 62.65% (Sun; index $64,540 — crash day, IV spiked; Sat was 57.22%). Fixed-expiry track: Sat 57.22% / Sun 62.65% vs Mon Nov 16 to come; NO Fri Nov 13 16NOV26 baseline was captured, so the fixed-expiry comparison is Sat/Sun vs Mon. Weekend-1 retrospective still counts (-12.59pp). Panel: 1 of 3 weekends counted. Window to Nov 16, verdict Nov 17.
  2026-11-14 (day-2, LIVE WEEKEND — results/h86_deribit_weekend_iv.jsonl): 16NOV26 ATM IV 57.22% (Sat; Deribit index $65,368 — crash day, IV spiked; the 33.15% Fri print was the 14NOV26 expiry, a different expiry, so it is NOT a baseline). Fixed-expiry track: Sat 57.22% vs Mon Nov 16 to come; NO Fri Nov 13 16NOV26 baseline was captured, so the fixed-expiry comparison is Sat/Sun vs Mon. Weekend-1 retrospective still counts (-12.59pp). Panel: 1 of 3 weekends counted. Window to Nov 16, verdict Nov 17.
- **Verdict:** INCONCLUSIVE (2026-11-17) — the panel is 1 of 3 weekends counted (weekend 1, −12.59pp: weekend mean IV 26.79% vs adjacent weekday mean 39.38%). Weekend 2 is unscorable: the fixed-expiry track (16NOV26) has no Monday print — the expiry left the chain at 08:00 UTC Nov 16 — and no Friday Nov 13 16NOV26 baseline was captured, so the Sat/Sun (57.22%/62.65%) vs Mon comparison cannot be built; the Nov 16 17NOV26 print (49.99%) is a different expiry, not a Monday leg. No third weekend exists in the window. Both bars are unreachable (confirm needs ≥2 of 3 weekends ≥10pp below; reject needs ≥2 of 3 within 5pp). The weekend-1 crush is Sat-only (Sat −16.66pp vs Mon, Sun −1.94pp) and the ladder compressed on BOTH weekend days (H-072: −35.6%/−39.5%), so the benchmark-side story explains Saturday partially at best — and the live Nov 14–15 weekend ran the OTHER way (IV spiked 57–63% on the crash), so a weekend IV crush is not a stable calendar effect. T-017's basis risk is NOT answered by this test: the Deribit-side weekend pattern is itself regime-dependent (crush on a quiet weekend, spike on a crash weekend). Lesson in learnings.md.
- **Note:** Flash triage winner #1, 2026-11-13, ranked 1st (31/35) — "essential calibration hygiene that diagnoses whether prior 'alpha' was an artifact of baseline calendar crush, settling basis risk on active strategies before deploying capital". Red-team flags carried as falsification pressure: Flash argued the "mispricing" in H-072 was simply failure to account for the weekend theta crush and low weekend realized vol — Deribit market makers routinely mark down 24–48h weekend IV; the test must show the IV crush is a Deribit-side calendar effect, not just that weekend IV is low (weekend realized vol IS lower, so a lower weekend IV may be correctly priced, not an artifact).

---

## H-087 — 5-day ladder IV-response with a time-scaled benchmark (Flash winner #2, 2026-11-13; trade-track)
- **Proposed:** 2026-11-13 (Flash triage winner #2, 2026-11-13, ranked 2nd, 20/35)
- **Status:** INCONCLUSIVE (2026-11-20 — 3 scored reads (+7.3%, +6.1%, +10.8%), both bars unreachable; see Verdict)
- **Hypothesis:** The 5-day ladder's sigma responds to Deribit IV moves when the benchmark is time-scaled to the REMAINING horizon — H-076's literal confirm (−73.7% on day 5) is horizon-contaminated (the benchmark was the full 5-day move while the ladder closed in 4.9h; horizon-corrected the dev is +30.0%, wide not compressed), and the corrected test is the real question.
- **Mechanism:** H-076's flaw was the benchmark, not the venue pair: the Deribit 5-day move must be scaled by sqrt(remaining hours / 120h) before comparing to the ladder's fitted sigma, the same time-scaling H-074 applies on the daily ladder. If the horizon-corrected dev is ≥20% on ≥3 of 5 reads, the 5-day vol gap is real; if it tracks within ±10%, H-076's confirm was a benchmark artifact and the 5-day gap dies.
- **Counterparty:** the 5-day ladder's makers, who reprice off the index/realized vol, not the IV surface. **Why-it-survives:** nobody wires a time-scaled Deribit IV into a 5-day Kalshi ladder screen; H-076's flaw was the benchmark, not the venue pair. **Economics:** 5-day tail legs ~2–5c, spread 1–2c, taker fee ~0.3c; a 5c dev at probationary size (~80 contracts, $2.40 max loss) nets ~$2.00 on a clean move.
- **Trade shape:** the tail leg ≥5c from its Deribit-implied probability (horizon-corrected), side per the dev, spread ≤2c, taker fee ~0.3c, size ~80 contracts, route marketable via CA egress (verify crypto category).
- **Test:** Daily Nov 14–19: fit the next 5-day ladder's $500-step legs to a normal (mu, sigma); pull the fresh Deribit ATM IV for the expiry after the close; compute the Deribit move time-scaled to the REMAINING horizon (index × IV × sqrt(remaining hours / 8760) — NOT the full 5-day move) and the sigma dev + the max tail-leg dev vs the Deribit-implied distribution. Verdict bar: CONFIRM if |sigma dev| ≥20% (horizon-corrected) on ≥3 of 5 reads AND ≥1 tail leg ≥5c from its Deribit-implied probability; REJECT if |sigma dev| ≤10% on ≥3 of 5 reads. Sample: 5 daily reads. Free (Kalshi + S-041 Deribit).
- **Catalyst:** the ~Nov 19 close + daily IV moves.
- **Source:** S-041 (Deribit) for the ATM IV; Kalshi prod client for the ladder.
- **Result:** 2026-11-20 (VERDICT DAY, post-window read — results/h87_5day_sigma.jsonl + h97_5day_iv_response.jsonl): the 5-day ladder KXBTCD-26NOV2017 closes today 17:00 ET. The horizon-corrected read on the close day: Deribit 21NOV26 ATM IV 73.8% (index $59,158.25 — crash day, IV +20.27pp overnight), horizon-corrected Deribit move $1,034.4 (4.927h remaining); fit mu $59,208.25, sigma $1,250, SSE 0.0032 (15 two-sided legs) → sigma dev **+20.8%** — the first read above the ≥20% confirm threshold. OUT-OF-WINDOW: the test window closed Nov 19, so this read does NOT enter the panel (it would make 1 of 4 above-bar, still short of 3 of 5). Recorded for the record: the crash day pushed the corrected dev over the bar, and the max tail dev (+4.6c at T60999.99, in h95_crash_expansion_fade.jsonl) stayed below the 5c tail bar. Verdict below.
  2026-11-19 (day-6, third scored read — results/h87_5day_sigma.jsonl): Deribit 21NOV26 ATM IV 53.53% (index $62,369.83); horizon-corrected Deribit move $1,918.7 (28.93h remaining). Event KXBTCD-26NOV2017: 22 orderbook-verified two-sided legs, fit mu $62,444.83, sigma $2,125 (was $2,775), SSE 0.0025. Sigma dev +10.8% (was +6.1%) — JUST outside the ±10% reject band (2 of 3 scored reads in band; the reject bar needs 3 of 5, and only 3 scored reads exist before the Nov 20 close). Max tail dev +5.55c at T63999.99 (above the 5c bar, but the confirm bar needs the sigma leg too). Panel: +7.3%, +6.1%, +10.8%. Window Nov 14–19, verdict Nov 20.
  2026-11-18 (day-5, second scored read — results/h87_5day_sigma.jsonl): Deribit 21NOV26 ATM IV 53.86% (index $62,395.31); horizon-corrected Deribit move $2,615.5 (53.06h remaining). Event KXBTCD-26NOV2017: 28 orderbook-verified two-sided legs, fit mu $62,395.31, sigma $2,775 (was $3,300), SSE 0.0071. Sigma dev +6.1% (was +7.3%) — INSIDE the ±10% reject band (2 of 5 toward the reject bar). Max tail dev +4.0c at T62499.99. Window Nov 14–19, verdict Nov 20.
  2026-11-17 (day-4, FIRST SCORED READ — results/h87_5day_sigma.jsonl): Deribit 21NOV26 ATM IV 51.57% (index $63,565.12); horizon-corrected Deribit move $3,075.5 (77.1h remaining of 120h). Event KXBTCD-26NOV2017: 20 orderbook-verified two-sided legs, fit mu $63,565.12, sigma $3,300, SSE 0.0014. Sigma dev +7.3% — INSIDE the ±10% reject band (1 of 5 toward the ≥3 reject bar). Max tail dev −3.19c at T59499.99 (below the 5c bar). The corrected test tracks on day 1 — the H-076 artifact (−73.7% on the unscaled benchmark) is gone. Window Nov 14–19, verdict Nov 20.
  2026-11-16 (day-3, listing check — FOUND — results/h87_listing_check.jsonl): the next 5-day ladder IS listed — event KXBTCD-26NOV2017, 50 markets, close_time 2026-11-20T22:00:00Z (Fri Nov 20, 17:00 ET), verified live via prod client (market_find.py on the fresh index, kalshi=167,717 mkts, 1.0h old). The 18/19 queries miss because the ladder is a single event closing Nov 20 (suffix 17 = 17:00 ET), same pattern as the prior ladder KXBTCD-26NOV1317. Daily reads start Nov 17. Window Nov 14–19, verdict Nov 20.
  2026-11-13 (day-0, listing check — first read attempted this run): the next 5-day ladder is NOT yet listed — market_find.py "KXBTCD-26NOV18" and "KXBTCD-26NOV19" both NOT FOUND in the index (kalshi=206,318 mkts, 1.6h old). The current 5-day ladder (26NOV1317) closes today 17:00 ET; the next one is expected to list Nov 14. Daily reads start when it lists. Window Nov 14–19, verdict Nov 20.
  2026-11-15 (day-2, listing check — results/h87_listing_check.jsonl): next 5-day ladder STILL NOT listed — market_find.py on the fresh index (kalshi=193,748 mkts, 0.9h old) returns NOT FOUND for KXBTCD-26NOV18 and KXBTCD-26NOV19. The 5-day ladder that closed Nov 13 has no successor listed yet; daily reads start when it lists. Window Nov 14–19, verdict Nov 20.
  2026-11-14 (day-1, listing check — results/h87_listing_check.jsonl): next 5-day ladder STILL NOT listed — market_find.py on the fresh index (kalshi=205,721 mkts, 1.0h old) returns NOT FOUND for KXBTCD-26NOV18 and KXBTCD-26NOV19. The current 5-day ladder (26NOV1317) closed Nov 13 17:00 ET; the next one is expected to list Nov 14-15. Daily reads start when it lists. Window Nov 14-19, verdict Nov 20.
- **Verdict:** INCONCLUSIVE (2026-11-20) — 3 scored reads: +7.3%, +6.1%, +10.8%. CONFIRM needs |sigma dev| ≥20% on ≥3 of 5 (0 of 3); REJECT needs ≤10% on ≥3 of 5 (2 of 3 — the third read landed 0.8pp outside the band). Both bars unreachable — the panel is short because the ladder listed late (Nov 16, not Nov 14), so only 3 reads exist in a 5-read design. The corrected test TRACKS: 2 of 3 reads inside ±10%, and the H-076 artifact (−73.7% on the unscaled benchmark) is gone — the benchmark bug was real, and the corrected 5-day dev is a small positive (7–11%), not a −70% compression. The Nov 20 close-day read (+20.8%, crash day) sits outside the window and would still leave the confirm bar short (1 of 4); the crash-day dev is the same regime as the H-095/H-097 crash reads, not a clean confirm. The 5-day gap as a level trade is dead on this evidence — a successor test needs a full 5-read panel starting at listing, and should separate crash days from clean days the way H-089 does for the daily ladder. Lesson in learnings.md.
- **Note:** Flash triage winner #2, 2026-11-13, ranked 2nd (20/35) — "clean, falsifiable bug-fix to H-076 that tests multi-day binary implied vol against time-decayed Deribit surfaces, though fee drag on tail legs remains brutal". Red-team flags carried as falsification pressure: a 5-day discrete binary ladder does not scale with standard sqrt(t) Black-Scholes diffusion due to weekend/overnight liquidity dynamics and the term structure of volatility; repricing off realized drift instead of Deribit ATM IV is often the rational maker strategy during low-volatility regimes — the test must show the horizon-corrected dev is a mispricing, not a rational realized-vol repricing.

---

## H-088 — Dec CPI ladder opening mu vs Dec nowcast (Flash winner #1, 2026-11-14; trade-track, QUEUED)
- **Proposed:** 2026-11-14 (Flash triage winner #1, 2026-11-14, ranked 1st, 23/35)
- **Status:** QUEUED (trade-track; window opens when the December nowcast goes live, expected Dec 1, 2026; confirmation deadline Dec 1, 2026; test window Dec 1–10, 2026, verdict Dec 11, 2026; owner hypothesis job)
- **Market(s):** KXCPI-26DEC (Dec CPI ladder); Cleveland Fed nowcast (S-006)
- **Hypothesis:** The Nov ladder opened 0.158pp below the nowcast and never converged (H-068/H-077) — if the opening dislocation repeats on the Dec ladder, it is a standing listing-day pattern, not a one-off.
- **Mechanism:** When a new prediction-market ladder opens, makers seed it via crude templates or stale monthly models, failing to wire real-time nowcasts to the legs until active flow forces price discovery. A new ladder opens once, and its opening quote is set by makers' priors, not by live nowcast wiring.
- **Counterparty:** ladder makers quoting the opening legs off the stale Nov vintage. **Why-it-survives:** a new ladder opens once, and its opening quote is set by makers' priors, not by live nowcast wiring. **Economics:** if the opening mu is off by ≥0.05pp, the mispricing across the legs is ~2–4c; at the probationary cap (~5 pairs) ~$0.10–0.20.
- **Trade shape:** KXCPI-26DEC T0.2/T0.3 equivalents, side per the mu-gap direction, spread TBD at opening, taker fee ~1.7c at 50c, size ~5 pairs, route marketable via CA egress.
- **Test:** Opening read (baseline taken 2026-11-14 — see Result) + 3 daily reads once the Dec nowcast is live (~Dec 1). Metric: fitted mu vs the live Dec nowcast. Verdict bar: CONFIRM if opening mu ≥0.03pp from the Dec nowcast; REJECT if within 0.01pp. Sample: opening read + 3 daily reads. Free (Kalshi + S-006 nowcast).
- **Pre-arm bar (SPR-004, 2026-11-21):** Dec 1 opening read shows the fitted mu ≥0.03pp from the live Dec nowcast AND the gap persists on the Dec 2 read (same direction, ≥0.03pp) → same-day thesis draft + bayes_arm plan + red-team (trade shape per the entry: center legs, hold to the Dec 10 print). Arming still requires the bayes gates + a fresh red-team PASS at arming; the bar changes WHEN the thesis can be drafted, not what it must clear.
- **Catalyst:** Nov CPI print Dec 10; Dec nowcast live ~Dec 1.
- **Source:** S-006 (Cleveland Fed nowcast) for the Dec nowcast; Kalshi prod client for the ladder.
- **Result:** 2026-11-14 (entry read, BASELINE — results/h88_dec_cpi_opening.jsonl): CORRECTION to the pitch — the Dec ladder is ALREADY listed (market_find.py "KXCPI-26DEC": 104 matches; event KXCPI-26DEC, ends 2027-04-14; 11 markets, all 11 two-sided on an orderbook-verified fit). The pitch's assumption (ladder lists after the Nov print Dec 10) was WRONG; listing date unknown, so today's mu is a baseline, not a verified opening read. Baseline: mu 0.11%, sigma 0.22, SSE 0.0174 (poor fit — the ladder is not normal-shaped; T0.8 mid 4.5c > T0.7 mid 3.5c, a 1c non-monotone inversion inside the 1c spreads, not tradeable). Mu sits 0.025pp below the Nov nowcast (0.1351%) — the WRONG-month reference; the Dec nowcast is not live until December. Window opens when the Dec nowcast goes live; confirmation deadline Dec 1 (confirm the Dec nowcast is live in nowcast_state.json; if not live by Dec 1, move to BLOCKED with kill date Dec 8). Window Dec 1–10, verdict Dec 11.
- **Verdict:** —
- **Note:** Flash triage winner #1, 2026-11-14, ranked 1st (23/35) — "clean structural inefficiency with institutional precedent". Red-team flags carried as falsification pressure: the Cleveland/Kalshi nowcast divergence may be a model-risk discount (the market prices private survey aggregates / Bloomberg median, not the Cleveland Fed nowcast, which has known bias around seasonal adjustments and energy swings); opening liquidity is thin, and crossing wide opening spreads can devour the edge unless maker limit orders are placed immediately post-listing.

---

## H-089 — Clean-day IV-response (Flash winner #2, 2026-11-14; validation-track)
- **Proposed:** 2026-11-14 (Flash triage winner #2, 2026-11-14, ranked 2nd, 19/35)
- **Status:** TESTING (validation-track, hard window: Nov 14–28, 2026, verdict Nov 29, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXBTCD daily ladder; Deribit BTC options (S-041)
- **Hypothesis:** H-074's ~140% over-response was measured on three crash days, so the ratio measured realized vol, not IV-response. Score the T-corrected response ratio ONLY on IV-move days (≥5pp IV change) where the overnight index move is <1% (clean days).
- **Mechanism:** Conditioning on clean days isolates vega from delta/realized crash vol — the question H-074 could not answer. If the ladder under-responds on clean days, the over-response is a crash artifact; if it tracks, the IV-response is real.
- **Counterparty:** n/a (validation-track). **Why-it-survives:** adjudicates whether the over-response is an IV phenomenon or a crash artifact — the question H-074 could not answer. **Economics:** n/a (validation-track); its value is deciding whether the over-response is tradeable.
- **Test:** Daily Nov 14–28: on days where Deribit ATM IV (expiry after close) moved ≥5pp vs the prior day AND the overnight index move is <1%, compute the T-corrected response ratio (ladder sigma change / Deribit-implied move change, same construction as H-074). Verdict bar: CONFIRM (under-responds on clean days) if ratio <50% on ≥2 clean days; REJECT (tracks) if ratio 80–120% on ≥2 clean days; INCONCLUSIVE if 0 clean days fire (trigger base rate). Sample: 2+ clean IV-move days. Free (Kalshi + S-041 Deribit).
- **Catalyst:** next clean IV-move day within 14 days (base rate honestly unproven: 3 IV-move days in the last 7, all confounded).
- **Source:** S-041 (Deribit) for the ATM IV; Kalshi prod client for the ladder.
- **Result:** 2026-11-25 (day-12, NULL — results/h89_clean_iv_response.jsonl): IV +4.94pp (58.13%→63.07%) is 0.06pp below the ≥5pp bar AND index −1.94% fails the <1% clean gate. Clean days stay 1 of 2. Verdict Nov 29.
  2026-11-24 (day-11, NULL — results/h89_clean_iv_response.jsonl): IV +1.39pp (58.13% vs 56.74%, expiry-rolled 24NOV26→25NOV26, below the ≥5pp threshold) and index −4.25% overnight (>$1% clean gate) — NOT clean. Clean days 1 of 2. Verdict Nov 29.
  2026-11-23 (day-10 — results/h89_clean_iv.jsonl): NULL (not clean — IV −6.29pp is expiry-roll-confounded 23→24NOV26, and index +1.55% > 1% clean gate). Clean days scored: 1 of 2 (Nov 16, ratio +12.6%). Verdict Nov 29.
  2026-11-20 (day-7, NULL — results/h89_clean_iv_response.jsonl): CRASH DAY — Deribit ATM IV ROSE +20.27pp overnight (20NOV26 53.53% → 21NOV26 73.8%) — above the ≥5pp threshold — BUT the overnight index move is −5.15% (>$1% clean gate), so the day is NOT clean. Kalshi daily sigma $1,225 on the coarse-grid fit (the Friday 5-day ladder's $500-step legs at the 17:00 ET close — the fine-step daily ladder does not list on Fridays when the 5-day ladder takes the slot; the noon-close ladder KXBTCD-26NOV2012 is the fine-step one today). Clean days scored: 1 of 2 needed (Nov 16, ratio +12.6%). Window Nov 14–28, verdict Nov 29.
  2026-11-19 (day-6, NULL — results/h89_clean_iv_response.jsonl): Deribit ATM IV ROSE +3.10pp overnight (19NOV26 56.79% → 20NOV26 59.89%, expiry-roll-confounded) — below the ≥5pp threshold — while the overnight index move is −0.04% (passes the <1% clean gate on that side). Kalshi daily sigma $900 (was $925), daily-equiv $1,985.6 (was $2,014.5). Clean days scored: 1 of 2 needed (Nov 16, ratio +12.6%). Window Nov 14–28, verdict Nov 29.
  2026-11-18 (day-5, NULL — results/h89_clean_iv_response.jsonl): Deribit ATM IV ROSE +4.65pp overnight (18NOV26 52.14% → 19NOV26 56.79%, expiry-roll-confounded) — below the ≥5pp threshold — AND the overnight index move is -1.84% (>1% clean gate), so the day is not clean. Clean days scored: 1 of 2 needed (Nov 16, ratio +12.6%). Kalshi daily sigma $925 (unchanged). Window Nov 14–28, verdict Nov 29.
  2026-11-17 (day-4, NULL — results/h89_clean_iv_response.jsonl): Deribit ATM IV ROSE +2.15pp overnight (17NOV26 49.99% → 18NOV26 52.14%, expiry-roll-confounded) — below the ≥5pp threshold — AND the overnight index move is −1.56% (>$1% clean gate, crash day), so the ≥5pp-fall trigger did not fire and the day is not clean. Clean days scored: 1 of 2 needed (Nov 16, ratio +12.6%). Window Nov 14–28, verdict Nov 29.
  2026-11-16 (day-3 — FIRST CLEAN DAY — results/h89_clean_iv_response.jsonl): Deribit ATM IV FELL -12.66pp overnight (16NOV26 62.65% → 17NOV26 49.99%, expiry-roll-confounded) AND the overnight index move is +0.05% (<1% clean gate) — the FIRST clean IV-move day of the window. T-corrected response ratio +12.6% (daily-equiv sigma $1,831.7 → $1,784.6, -2.57%, vs Deribit-implied move $982.1 → $781.1, -20.47%; literal ratio 14.4%) — UNDER-RESPONSE, in the <50% CONFIRM band (1 of 2 clean days needed). Caveat: the IV change mixes term-structure roll with genuine vol change; the day scores under the test's pre-registered expiry-after-close construction, but the verdict run should weigh the roll. Window Nov 14–28, verdict Nov 29.
  2026-11-14 (day-1, first read attempted this run — results/h89_clean_iv_response.jsonl): NULL for the clean-day panel — the overnight index move is −4.65% (>$1% clean gate, crash day) and the IV change (+24.54pp, 33.15%→57.69%) is expiry-roll-confounded (14NOV26 vs 15NOV26). 0 clean IV-move days so far. Window Nov 14–28, verdict Nov 29.
  2026-11-15 (day-2 — results/h89_clean_iv_response.jsonl): NULL for the clean-day panel — the overnight index move is -1.27% (>$1% clean gate, crash day) and the IV change (+4.96pp, 57.69% -> 62.65%) is below the >=5pp threshold AND expiry-roll-confounded (15NOV26 vs 16NOV26). 0 clean IV-move days so far. Window Nov 14–28, verdict Nov 29.
- **Verdict:** —
- **Note:** Flash triage winner #2, 2026-11-14, ranked 2nd (19/35) — "essential model hygiene; cleanly isolates the realized-vs-implied confounder from H-074, provided market conditions supply the triggers". Red-team flags carried as falsification pressure: finding days with ΔIV ≥5pp alongside an overnight spot move <1% inside a 14-day window is a severe base-rate filter — high risk of scoring INCONCLUSIVE again due to base-rate drought; Deribit IV moves on clean days are often liquidity noise or micro-term-structure adjustments that Kalshi's coarse daily strike grid cannot and should not reprice.

---

## H-090 — Payrolls Dec 4 → Dec hike leg (Flash winner #1, 2026-11-15; trade-track)
- **Proposed:** 2026-11-15 (Flash triage winner #1, 2026-11-15, ranked 1st, 24/35)
- **Status:** QUEUED (trade-track; window opens Dec 1, 2026; confirmation deadline Dec 1, 2026 — confirm the payrolls date + the ZQ strip is live; test window Dec 1–5, 2026, verdict Dec 6, 2026; owner hypothesis job)
- **Market(s):** KXFEDDECISION-26DEC-H25 / H0 (Dec hike legs); CME FedWatch / ZQ strip (S-047); payrolls consensus (S-049)
- **Hypothesis:** CPI moved the Dec hike leg 81% of the futures move (H-070) and PPI 67% on a small move (H-082, unscored). The Nov jobs report (Dec 4, 8:30 ET) is the last employment data before the Dec 8–9 FOMC — if the leg under-reacts to payrolls the way it marginally did to CPI, the print-response is a general mechanism with a third tradeable release; if it tracks ≥80%, the CPI read was print-specific.
- **Mechanism:** M-01 untested slot "Jobs report / other data prints → Dec leg". The payrolls print and the Fed decision are priced by different books with different makers and update speeds; the Dec meeting is 4 days after the print, so the mapping from payrolls to hike probability is live and contested.
- **Counterparty:** the Fed-book makers who price the hike leg off the futures consensus, not the live payrolls print — same flow as H-070/H-082. **Why-it-survives:** the payrolls print and the Fed decision are priced by different books with different makers and update speeds. **Economics:** a lag of 5c+ on Dec H25 (spread 1–2c, taker fee ~2c at 87c) nets ~2–3c after fees; at the probationary cap (~7 contracts at 87c, $6.50 max loss) ~$0.15–0.20. Small; honest — the value is the third print in the mechanism, and a confirm justifies a standing release-day screen.
- **Trade shape:** BUY YES KXFEDDECISION-26DEC-H25 (if payrolls hot and the leg hasn't moved) or BUY YES H0 (if cool), at the executable ask, spread ≤2c, size ~7 contracts, route marketable via CA egress.
- **Test:** One release (Dec 4, 8:30 ET): compare |ΔKalshi Dec H25| vs |ΔFedWatch Dec hike %| (S-047) from the pre-print (08:29 ET) to the post-print read (2h watch + next morning), with the consensus surprise from S-049. Verdict bar: CONFIRM if |ΔKalshi| <50% of |ΔFedWatch| while |ΔFedWatch| ≥5pp; REJECT if |ΔKalshi| ≥80% of |ΔFedWatch|; INCONCLUSIVE if |ΔFedWatch| <5pp (small move, unscored). Sample: 1 release (+ the Nov 18 minutes as the second observation in the family). Free (Kalshi + S-047 ZQ + S-049 consensus).
- **Pre-arm bar (SPR-004, 2026-11-21):** contingent thesis — draft BEFORE Dec 4 (by Dec 3) with the pre-registered trigger: at the Dec 4 8:30 ET print, |ΔZQ Dec| ≥5pp AND |ΔKalshi Dec H25| <50% of it at the print-time read (T+2m, print_time_read.py) → trade fires per the entry's trade shape (BUY YES H25 if hot / H0 if cool). Arming still requires the bayes gates + a fresh red-team PASS at the print; the contingent draft is the design red-team before the catalyst, not an arming.
- **Catalyst:** Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8–9.
- **Source:** S-047 (ZQ direct read) for the FedWatch benchmark; S-049 (consensus surprises) for the payrolls surprise; Kalshi prod client for the leg.
- **Result:** 2026-11-15 (entry baseline — results/h90_payrolls_fed.jsonl): QUEUED — window opens Dec 1. Baseline: Dec H25 87.0c (bid 86/ask 88), H0 3.5c (08:03 PT snapshot); ZQ Dec hike 88.5% (Nov 13 close, stale). S-049 payrolls consensus due ~Dec 1 (part 3 of the S-049 trial bar is the Nov CPI consensus Dec 10; the payrolls consensus is a separate pull). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ strip is live). Window Dec 1–5, verdict Dec 6.
- **Verdict:** —
- **Note:** Flash triage winner #1, 2026-11-15, ranked 1st (24/35) — "the only high-probability, high-beta catalyst in the cohort with an existing, functional data pipeline". Red-team flags carried as falsification pressure: Kalshi's book is tightly coupled to the same liquidity providers via automated hedging/API quoting, so a coarse minute-interval "lag" may be quote withdrawal at the print second, not exploitable delay; a taker fee of ~2c on an 87c contract leaves virtually zero buffer on a 3c dislocation unless the move is massive (>10pp).

---

## H-091 — AK RCV tabulation Nov 18 → B45 convergence (Flash winner #2, 2026-11-15; trade-track)
- **Proposed:** 2026-11-15 (Flash triage winner #2, 2026-11-15, ranked 2nd, 24/35)
- **Status:** INCONCLUSIVE (2026-11-19 — morning mid 97.5c, between the bars; see Verdict)
- **Market(s):** RSENATESEATS-27-B45 (R≤44 seats); SENATEAK-26-R/D (AK race legs); SENATEMS-26 (MS race legs, CLOSED on the Nov 11 call)
- **Hypothesis:** The AK ranked-choice tabulation (Nov 18) resolves the last live Senate race: Peltola (D) leads Sullivan (R) by ~4,000 with the RCV tabulation expected to confirm her (~50.7% final round). The race-implied B45 (P(R≤44) = P(AK blue AND MS blue)) is 99.75c (MS D won, AK D 99.75) while the ladder sits at 95.0c — the ladder lags the race resolution. H-069 tracked the joint within ~0.5c most days but never got a vol window; the tabulation is the final resolution event.
- **Mechanism:** M-02 (component-to-aggregate). The RCV tabulation is a scheduled resolution; the ladder book is slower than the race book, and the joint consistency (race → seats) is a cross-book constraint no single book enforces.
- **Counterparty:** the ladder makers who quote B45 off the seats model, not the live race books; the race book (AK D 99.75) has already priced the tabulation. **Why-it-survives:** the RCV tabulation is a scheduled resolution; the ladder book is slower than the race book. **Economics:** B45 at ~95.0c (bid 94/ask 96, spread 2c, taker fee ~1.7c at 95c); a 3.5c convergence at the probationary cap (~6 contracts, $6.50 max loss) nets ~$0.21. Small; honest — the value is the mechanism's last live instance, not the dollars.
- **Trade shape:** BUY YES RSENATESEATS-27-B45 at the executable ask (≤96c) if the tabulation confirms Peltola AND B45 sits ≥3c below the race-implied joint; spread ≤2c, size ~6 contracts, route marketable via CA egress (Economics category).
- **Test:** Daily reads Nov 16–19: B45 (snapshot) vs the race-implied joint (AK D × MS D, prod orderbook-verified). Verdict bar: CONFIRM if B45 ≥98c by the Nov 19 morning read (converged to the race-implied joint within ~1.25c); REJECT if B45 ≤96c (still ≥3c below the joint after the tabulation). Sample: 1 resolution event + 2 daily reads. Free (Kalshi-only).
- **Catalyst:** AK RCV tabulation Nov 18; certification Nov 25.
- **Source:** Kalshi prod client (AK race legs) + snapshot_latest.json (B45).
- **Result:** 2026-11-19 (day-4, VERDICT DAY, morning read — results/h91_ak_rcv_b45.jsonl): B45 bid 97 / ask 98 / mid 97.5c (was 94.5c) — the ladder converged +3.0c overnight after the race finalized, but the morning mid stops 0.5c short of the 98c confirm bar (ask exactly 98.0c) and above the 96c reject bar. Race-implied B45 = 100 (MS D won; AK Peltola won 50.1% first choice, no RCV tabulation), dev −2.5c mid / −2.0c ask-basis. E45 mid 1.5 (dev +1.5c vs implied 0.0, noted not scored). Window closes today.
  2026-11-18 (day-3, RACE SETTLED — results/h91_ak_rcv_b45.jsonl + s59_ak_rcv.jsonl): the AK race market FINALIZED overnight (close 2026-11-18T03:29:12Z = Nov 17 19:29 PT) with expiration_value 'Democratic party' — Peltola 50.1% first choice (144,302) vs Sullivan 45.8% (131,844), cleared 50% outright, NO RCV tabulation for the Senate race; AP called Nov 17 22:19 ET; FairVote hypothetical RCV 52.0–48.0. Race-implied B45 = 100 (MS D won) vs ladder 94.5 (bid 93/ask 96, spread widened to 3c), dev -5.5c (ask-basis -4.0c), WIDER than Nov 17's -4.5c. E45 mid 1.5 (dev +1.5c vs implied 0.0, noted not scored). Verdict bar (B45 ≥98c by Nov 19 morning read) now looks unreachable with the ladder at 94.5. Window Nov 16–19, verdict Nov 19.
  2026-11-17 (day-2 — results/h91_ak_rcv_b45.jsonl): AK R 0/0 (YES bid 0, NO bid 100), AK D bid 100 / ask-side empty — the race book has resolved ahead of the tabulation; race-implied B45 ≈ 100 (MS D won, P(MS blue)=1) vs ladder 95.5 (bid 95/ask 96, spread tightened to 1c), dev −4.5c (ask-basis −4.0c). E45 mid 1.5 (dev +1.5c vs implied 0.0, noted not scored). The tabulation (Nov 18) is the resolution event; the trade fires only on the tabulation. Window Nov 16–19, verdict Nov 19.
  2026-11-16 (day-1 — results/h91_ak_rcv_b45.jsonl): AK R 0.1/0.2 (mid 0.15), AK D 99.7/99.8 (mid 99.75, unchanged); MS books EMPTY (closed on the call — MS D won, P(MS blue)=1). Race-implied B45 99.75 vs ladder 95.0 (dev -4.75c, ask-basis -3.75c) — UNCHANGED from the baseline; B45 spread still 2c (94/96). E45 mid 2.0c (dev +1.75c vs race-implied 0.25c — noted, not scored; the 2c spread on a 2c leg is the H-091 liquidity trap, not a trade). The tabulation (Nov 18) is the resolution event; the trade fires only on the tabulation. Window Nov 16–19, verdict Nov 19.
  2026-11-15 (day-0, baseline, first read attempted this run — results/h91_ak_rcv_b45.jsonl): AK R 0.2/0.3 (mid 0.25), AK D 99.7/99.8 (mid 99.75); MS books EMPTY (closed on the call — MS D won, P(MS blue)=1). Race-implied B45 99.75 vs ladder 95.0 (dev −4.75c, ask-basis −3.75c) — the dev WIDENED from the Nov 12 memo −3.75c (ladder fell 95.5 → 95.0 while the implied rose 99.25 → 99.75); B45 spread widened to 2c (94/96). The tabulation (Nov 18) is the resolution event; the trade fires only on the tabulation. Window Nov 16–19, verdict Nov 19.
- **Verdict:** INCONCLUSIVE (2026-11-19) — the Nov 19 morning read is B45 97.5c (bid 97 / ask 98), between the pre-registered bars: CONFIRM needed ≥98c, REJECT needed ≤96c. The ladder DID converge +3.0c overnight once the race finalized (94.5 → 97.5), closing most of the −5.5c gap to the race-implied 100, but it stopped 0.5c short of the confirm bar on the mid (2.5c short of the joint; the parenthetical "within ~1.25c" fails on both mid and ask). The mechanism is partially vindicated — the lag closed most of the way on finalization, not intraday — but the bar as written is unmet, and the resolution event was the count/finalization, not the RCV tabulation the entry was built around (Peltola cleared 50% first choice, so no tabulation happened). A future race→seats test should score the overnight convergence after finalization, not a morning-read level, and should set the bar on the ask (the executable price) rather than the mid on a 1c-spread 97c leg. Lesson in learnings.md.
- **Note:** Flash triage winner #2, 2026-11-15, ranked 2nd (24/35) — "real cross-market structural mispricing (M-02) with guaranteed near-term resolution, dragged down only by fee drag at the 96c boundary". CORRECTION (2026-11-15, FairVote/Alaska News): Peltola may cross 50% of first choices, which would NEGATE the RCV tally entirely — the Nov 18 resolution is the count (RCV or first-choice majority), not necessarily a tabulation; the verdict bar (B45 ≥98c by Nov 19) is unchanged since the Nov 18 count resolves the race either way. FairVote's preliminary CVR tally (Nov 13): Peltola leads the final round 51.5%-48.5% (by 8,034 votes); Alaska News (Nov 10 count): ~50.7% final round. Red-team flags carried as falsification pressure: the 3.75c spread is a liquidity trap, not market ignorance — capital lockup in a 96c asset until state certification plus tail risk (litigation, tabulator failure, cure-period anomalies) and the ~1.7c taker fee leave the net edge functionally zero; the mechanism's own prior (H-069) says the AK leg never moved ≥5c in 8 days, so the tabulation may not move B45 at all.

---

## H-092 — Nov CPI ladder center-leg fade: buy T0.1 at 4c vs the nowcast (Flash winner #1, 2026-11-16; trade-track)
- **Proposed:** 2026-11-16 (Flash triage winner #1, 2026-11-16, ranked 1st, 24/35)
- **Status:** TESTING (trade-track, hard window: Nov 17–Dec 9, 2026, verdict Dec 10, 2026; owner hypothesis job)
- **Market(s):** KXCPI-26NOV (Nov CPI ladder); Cleveland Fed nowcast (S-015)
- **Hypothesis:** The Nov ladder's center legs are mispriced against the nowcast — T0.1 at 4c implies P(print ≥0.1%) ≈ 4% while the Cleveland nowcast (0.1351%, sigma 0.10) implies ≈64%, and T0.0 at 22.5c implies ≈22% vs a nowcast-implied ≈91% — so buying the center legs at the ladder's frozen prices and holding to the Dec 10 print captures the nowcast-vs-ladder gap.
- **Mechanism:** M-06 anchoring, trade form. The Nov ladder's mu has been frozen at -0.05% to -0.08% for 9 days while the nowcast sits at 0.1351% — the ladder prices a NEGATIVE November m/m while the nowcast centers at +0.1351%. The nowcast beat the ladder on the Oct print (nowcast 0.2421% vs ladder mu 0.21% vs print 0.4%). The center legs are priced off the frozen ladder, not the nowcast. Distinct from H-068 (which tests whether the ladder OPENED stale) and H-077 (which bought the T0.3 TAIL and was REJECTED Nov 15 on non-convergence): this trades the CENTER distribution into the print, not the opening anchor and not the tail.
- **Counterparty:** ladder makers quoting off the stale Oct vintage / static templates. **Why-it-survives:** the ladder opens once and its makers never rewire to the live nowcast — 9 days of freeze is the evidence; nobody wires the Cleveland nowcast into the ladder legs.
- **Economics:** T0.1 at the 5c ask vs ~64% nowcast-implied → EV ≈ +55c/contract at the nowcast; at 50 contracts (depth-limited, $2.50 max loss) ~$27 if the nowcast is right, -$2.50 if wrong. Even at P=30% (nowcast half-wrong) the EV is +25c/contract. Honest: the nowcast was 0.16pp low on Oct; the ladder has not converged in 9 days; the print is Dec 10, 24 days out, and the nowcast will move. The trade is a hold-to-print, not a convergence trade.
- **Trade shape:** BUY YES KXCPI-26NOV-T0.1 at the executable ask (≤5c), size ~50 contracts depth-limited, route marketable via CA egress (Economics category); T0.0 at ≤23c as the secondary leg (mid 22.5c, spread 1c, taker fee ~2c at 22.5c).
- **Test:** Daily reads Nov 17–Dec 9: the ladder's fitted mu (same orderbook-verified fit as H-068) vs the live Nov nowcast (S-015), plus the T0.0/T0.1 mids. Metric: the print vs the two anchors. Verdict bar: CONFIRM if the Dec 10 print lands within 0.05pp of the Nov nowcast (0.1351%) while the ladder's final mu sits ≥0.10pp below the print (the nowcast was right and the ladder was wrong); REJECT if the print lands within 0.05pp of the ladder's mu (the ladder was right) or the ladder converges to the nowcast (mu within 0.02pp) before the print. Sample: 1 print + ~20 daily mu reads. Free (Kalshi + S-015 nowcast).
- **Catalyst:** Nov CPI print Dec 10, 8:30 ET.
- **Source:** Kalshi KXCPI-26NOV ladder (prod client via CA egress); S-015 (Cleveland Fed nowcast) as the anchor. S-061 (Truflation, PROPOSED today) is the triangulation source if its trial lands.
- **Result:** 2026-11-25 (day-9 — results/h92_nov_cpi_center.jsonl): ladder mu −0.15%; T0.1 mid 1.5c vs fair 6.6c, T0.0 mid 7.5c vs fair 30.5c; nowcast FELL to −0.001% (first move since Nov 17) → dev −0.149pp. The gap persists in direction while the nowcast falls toward the ladder. Verdict Dec 10.
  2026-11-24 (day-8 — results/h92_nov_cpi_center.jsonl): ladder mu −0.15%; T0.1 mid 1.5c, T0.0 mid 8.0c; nowcast 0.0653% (UNCHANGED). Corrected fairs (nowcast anchor) T0.1 19.8c, T0.0 56.1c. Verdict Dec 10.
  2026-11-23 (day-7 — results/h92_cpi_fade.jsonl): gap widened in direction; ladder mu −0.15%, T0.1 mid 1.5c vs corrected fair 19.8c; nowcast 0.0653% unchanged. T-018 thesis was KILLED Nov 18 — no graduation from this panel. Verdict Dec 10.
  2026-11-20 (day-4 — results/h92_nov_cpi_center.jsonl): ladder mu −0.12% (was −0.11%), sigma 0.10; T0.1 mid 1.5c (unchanged), T0.0 mid 13.5c (was 14.5c); Nov nowcast 0.0653% (UNCHANGED). Corrected fairs (threshold rule): T0.1 19.8c, T0.0 56.1c — vs the ladder's 1.5c / 13.5c. The gap persists in direction; the ladder's centre fell further while the nowcast stood still. Window Nov 17–Dec 9, verdict Dec 10.
  2026-11-19 (day-3 — results/h92_nov_cpi_center.jsonl): ladder mu -0.12% (was -0.11%), sigma 0.10; T0.1 mid 1.5c (was 3.5c), T0.0 mid 14.5c (unchanged); Nov nowcast 0.0653% (UNCHANGED). Corrected fairs (threshold rule): T0.1 19.8c, T0.0 56.1c — vs the ladder's 1.5c / 14.5c. The gap persists in direction; the ladder's centre fell further while the nowcast stood still. Window Nov 17–Dec 9, verdict Dec 10.
  2026-11-18 (day-2 — results/h92_nov_cpi_center.jsonl): ladder mu -0.11% (unchanged), sigma 0.10; T0.1 mid 3.5c (was 2.5c), T0.0 mid 14.5c (was 10.5c); Nov nowcast 0.0653% (UNCHANGED). Nowcast-implied P(print ≥0.1%) ≈ 36% (unchanged), P(print ≥0.0%) ≈ 74% (unchanged) — vs the ladder's 3.5c / 14.5c. The gap persists in direction; the ladder firmed 1–4c at the centre while the nowcast stood still. Window Nov 17–Dec 9, verdict Dec 10.
  2026-11-17 (day-1, first scored read — results/h92_nov_cpi_center.jsonl): ladder mu −0.11%, sigma 0.09; T0.1 mid 2.5c (was 4.0c), T0.0 mid 10.5c (was 22.5c); Nov nowcast 0.0653% (FELL from 0.1351%). Nowcast-implied (mu 0.0653%, sigma 0.10): P(print ≥0.1%) ≈ 36% (was 64%), P(print ≥0.0%) ≈ 74% (was 91%) — vs the ladder's 2.5c / 10.5c. The gap persists in direction but the nowcast fell 7bp toward the ladder — the benchmark moved, not the market (the H-077 pattern). Window Nov 17–Dec 9, verdict Dec 10.
  2026-11-16 (day-0, baseline, first read attempted this run — today's H-068 read): ladder mu -0.08%, sigma 0.10; T0.1 bid 3 / ask 5 / mid 4.0c, T0.0 bid 22 / ask 23 / mid 22.5c; Nov nowcast 0.1351% (unchanged). Nowcast-implied (mu 0.1351%, sigma 0.10): P(print ≥0.1%) ≈ 64% (z=-0.35), P(print ≥0.0%) ≈ 91% (z=-1.35) — vs the ladder's 4c / 22.5c. The gap is live on the entry read. Window Nov 17–Dec 9, verdict Dec 10.
- **CORRECTION (2026-11-18, found during the T-018 assessment):** the nowcast-implied figures above use the WRONG threshold. The market rule is "more than X%" on the single-decimal print, and Oct settlement proves it (KXCPI-26OCT-T0.4 YES settled 0c on a 0.4% print; T0.3 YES settled 100c). So T0.1 pays iff the rounded print is ≥0.2% (unrounded ≥0.15%) and T0.0 pays iff the rounded print is ≥0.1% (unrounded ≥0.05%). Corrected fairs (sigma 0.10): at nowcast 0.1351% — T0.1 ≈ 44.1c, T0.0 ≈ 80.3c; at nowcast 0.0653% — T0.1 ≈ 19.9c, T0.0 ≈ 56.1c. The gap persists in direction at the corrected fairs (T0.1 3.5c vs 19.9c; T0.0 14.5c vs 56.1c) but the 64%/91%/36%/74% figures must not be cited. The Hypothesis and Economics lines above still carry the old figures — read them as superseded by this correction. T-018 (graduated from H-092) carries the corrected fair.
- **Verdict:** —
- **Note:** Flash triage winner #1, 2026-11-16, ranked 1st (24/35) — "the only pitch with massive asymmetric payoff (5c ask vs >60% model EV), an identifiable un-hedged maker counterparty, and high dollar return relative to fee hurdles". Red-team flags carried as falsification pressure: the Cleveland nowcast has well-documented mid-month instability (it missed October by 16bp) and is not an arbitrageur's precise fair value; the trade buys 24 days before the print with zero intermediate liquidity (no YES bid on T0.3 confirms total book abandonment in the tails) and full exposure to commodity swings and seasonal-factor revisions; the 3/5 spread on a 4c mid is a 50% bid-ask toll. The test adjudicates at the print, not by convergence — H-077's non-convergence is the known failure mode, not a surprise.

---

## H-093 — 5-day ladder weekend split (Flash winner #2, 2026-11-16; trade-track, QUEUED)
- **Proposed:** 2026-11-16 (Flash triage winner #2, 2026-11-16, ranked 2nd, 21/35)
- **Status:** REJECTED (2026-11-24; verdict given a day early — panel complete Nov 23, bar met arithmetically)
- **Market(s):** KXBTCD 5-day ladder (next listing ~Nov 20, closes ~Nov 25); Deribit BTC options (S-041)
- **Hypothesis:** The 5-day ladder's sigma compresses over the Nov 21–22 weekend vs the adjacent weekdays — the same weekend compression H-078 found on the daily ladder (weekend mean |dev| 37.6% vs weekday 10.42%), at the 5-day horizon where H-076's level gap was horizon-contaminated.
- **Mechanism:** M-03 weekend compression, 5-day horizon. Deribit's short-dated ATM IV has a weekend calendar effect (H-086: Sat -16.66pp vs Mon; the 16NOV26 fixed-expiry weekend track) — the options market marks down weekend IV on theta crush and low weekend realized vol. The 5-day ladder's makers reprice off the index/realized vol, not the Deribit weekend theta crush, so the ladder's sigma should compress relative to the time-scaled Deribit benchmark over the weekend. Distinct from H-078 (daily ladder) and H-076 (5-day LEVEL gap, not the split).
- **Counterparty:** the 5-day ladder's makers, who reprice off the index/realized vol, not the Deribit weekend theta crush. **Why-it-survives:** nobody wires a weekend-aware Deribit IV into a 5-day Kalshi ladder screen.
- **Economics:** tail legs 2–5c, spread 1–2c, taker fee ~0.3c; a 5c weekend dev at ~80 contracts nets ~$2.00 on a clean move.
- **Trade shape:** the tail leg ≥5c from its horizon-corrected Deribit-implied probability on the weekend read, side per the dev, spread ≤2c, size ~80 contracts, route marketable via CA egress (verify crypto category).
- **Test:** On listing (~Nov 20) + Fri Nov 20 (pre-weekend), Sat Nov 21, Sun Nov 22, Mon Nov 23 (post-weekend): fit the 5-day ladder's sigma (same horizon-corrected construction as H-087: Deribit move time-scaled to the REMAINING horizon) and compute the sigma dev each day. Metric: weekend sigma dev − adjacent weekday sigma dev, in pp. Verdict bar: CONFIRM if the weekend sigma dev is ≥20pp more compressed than the adjacent weekday devs; REJECT if within 10pp. Sample: 1 weekend + 2 weekday reads. Free (Kalshi + S-041 Deribit).
- **Catalyst:** the Nov 21–22 weekend inside the Nov 20–25 ladder.
- **Source:** S-041 (Deribit) for the ATM IV; Kalshi prod client for the ladder.
- **Result:** 2026-11-24 (VERDICT — results/h93_5day_weekend_split.jsonl): panel complete Nov 23 — weekend mean +2.05% (Sat +0.2%, Sun +3.9%) vs Mon +3.9% → diff −1.80pp, inside the ±10pp REJECT bar; CONFIRM (≥20pp) unreachable. No weekend compression on the 5-day BTC ladder on any read.
  2026-11-23 (Mon read — results/h93_5day_weekend.jsonl): BTC 5-day dev +3.9%; weekend mean +2.05% vs Mon +3.9% → diff −1.80pp, inside the ±10pp REJECT bar. Panel complete (Fri NULL — ladder not listed Nov 20). Verdict Nov 26.
  2026-11-20 (BLOCKED — confirmation deadline Nov 20 passed, ladder not listed): direct API probe returns 0 open markets for KXBTCD-26NOV2517 (the expected Nov 25-close listing) and KXBTCD-26NOV2717; market_find.py on the fresh index (1.0h old, 206,338 Kalshi mkts) also NOT FOUND for KXBTCD-26NOV25. The current 5-day ladder KXBTCD-26NOV2017 closes today and does not span a weekend. Precedent (Nov 16): the prior 5-day ladder listed 4 days before its close, so a Nov 21 listing for a ~Nov 25 close is the expected pattern — the ladder may still list Nov 21–22. KILL DATE Nov 23: if it lists Nov 21–22 spanning the Nov 21–22 weekend, back to TESTING with the listing-day read as the pre-weekend baseline (window Nov 21–25, verdict Nov 26); if not listed by Nov 23, or lists without the Nov 21–22 weekend inside, INCONCLUSIVE. Owner: hypothesis job (listing check).
  2026-11-16 (entry — QUEUED, no read yet): the current 5-day ladder KXBTCD-26NOV2017 closes Nov 20 and does not span a weekend; the next ladder is expected to list ~Nov 20 (closes ~Nov 25). Confirmation deadline Nov 20 (confirm the ladder lists and spans the Nov 21–22 weekend; if it lists without a weekend inside, move to BLOCKED with a kill date of Nov 23 or INCONCLUSIVE). Window Nov 20–25, verdict Nov 26.
- **Verdict:** REJECTED (2026-11-24) — weekend mean +2.05% vs Mon +3.9%, diff −1.80pp inside the ±10pp REJECT bar. The 5-day BTC ladder tracks Deribit through the weekend; no weekend compression at the 5-day horizon.
- **Note:** Flash triage winner #2, 2026-11-16, ranked 2nd (21/35) — "mechanically sound calendar anomaly test that avoids single-day duration noise, though bounded by retail book depth". Red-team flags carried as falsification pressure: the weekend IV crush may be a Deribit trading-convention artifact (24/7 continuous IV quoting vs a discrete 5-day binary settlement), not a Kalshi mispricing — weekend spot realized vol IS structurally lower, so a lower weekend IV may be correctly priced; the test must show the ladder compresses MORE than the Deribit benchmark implies, not just that weekend IV is low. The tail legs trade at 2–5c with 1–2c spreads — crossing a 2c spread on a 3c contract leaves zero expected edge after fees unless the dev is ≥5c.

---

## H-094 — ETH daily ladder weekend split (Flash winner #1, 2026-11-17; trade-track)
- **Proposed:** 2026-11-17 (Flash triage winner #1, 2026-11-17, ranked 1st, 20/35)
- **Status:** REJECTED (2026-11-24; window closed today, verdict per the hard-window rule)
- **Market(s):** KXETHD daily ladder (17:00 ET close); Deribit ETH options (S-055)
- **Hypothesis:** The ETH daily ladder's sigma compresses on weekend closes vs the Deribit ETH IV-implied move, while tracking it on weekdays — the BTC weekend split (H-072/H-078) generalizes to ETH.
- **Mechanism:** M-03 untested slot (other crypto ladders). Deribit's ETH IV has its own weekend theta crush; the ETH ladder's makers reprice off the ETH index/realized vol, not the Deribit ETH surface, so the ladder's sigma should compress relative to the time-scaled Deribit benchmark over the weekend. Distinct from H-078 (daily BTC ladder) and H-093 (5-day BTC ladder weekend split).
- **Counterparty:** the ETH ladder's makers, who reprice off the ETH index, not the Deribit ETH surface. **Why-it-survives:** nobody wires Deribit's ETH surface into a Kalshi ETH screen — the lab's own smile helper was BTC-hardcoded until today (S-055 day-1), which is evidence the wiring did not exist anywhere. **Economics:** tail legs 2–5c, spread 1–2c, taker fee ~0.3c; a 5c weekend dev at ~80 contracts nets ~$2.00 on a clean move.
- **Trade shape:** the tail leg ≥5c from its Deribit-implied probability on the weekend read, side per the dev, spread ≤2c, size ~80 contracts, route marketable via CA egress (verify crypto category).
- **Test:** Daily Nov 17–24: fit the ETH daily ladder's $40-step legs to a normal (mu, sigma); pull the fresh Deribit ETH ATM IV for the expiry after the close (18NOV26 for the Nov 17 close); compute the Deribit move time-scaled to the REMAINING horizon and the sigma dev each day. Metric: weekend sigma dev − adjacent weekday sigma dev, in pp. Verdict bar: CONFIRM if the weekend mean |dev| ≥20% AND the weekday mean ≤10%; REJECT if the weekend mean ≤10%. Sample: 2 weekend + 5 weekday reads. Free (Deribit keyless + prod ladder reads).
- **Catalyst:** the Nov 21–22 weekend inside the Nov 20–25 ladders; daily 17:00 ET closes.
- **Source:** S-055 (Deribit ETH options chain — day-1 pull landed Nov 17, trial to Nov 20) for the ATM IV; Kalshi prod client for the ladder.
- **Result:** 2026-11-24 (day-8, FINAL READ — results/s55_deribit_eth_chain.jsonl): ETH daily dev +11.6% (sigma $30, IV 68.28%, index $1,671.71). Panel: weekend mean −8.75% (Sat −2.2%, Sun −15.3%) vs weekday mean +11.3% (6 days) — |weekend mean| 8.75% ≤ 10% REJECT bar. No weekend compression on the ETH daily ladder; the ladder tracks Deribit on weekdays and compresses only mildly on the weekend.
  2026-11-23 (Mon read — results/h94_eth_weekend.jsonl): ETH daily dev +17.3% (last read per Nov 22 ledger note); weekend mean −8.75% vs weekday mean +11.21% (5 days) — reject direction (|8.75%| ≤ 10% bar). Verdict Nov 25.
  2026-11-20 (day-4 — results/s55_deribit_eth_chain.jsonl): CRASH DAY — ETH index $1,626.82 (was $1,756.22, −7.4% overnight), Deribit 21NOV26 ATM IV 94.96% at $1,640 (was 75.53% on 20NOV26 — expiry-roll-confounded AND a crash spike; extracted directly from the chain with the ETH- prefix, because btc_daily_read.py:call_smile hardcodes BTC-). Event KXETHD-26NOV2017 (the 5-day ETH ladder, $40 steps, closes 17:00 ET, T=4.915h): 9 orderbook-verified two-sided legs, fit mu $1,626.82, sigma $40, SSE 0.0048. Time-scaled Deribit move $36.59, sigma dev **+9.3%** (was +11.2%) — back INSIDE the ±10% tracking band (weekday, tracks). S-055 day-4 — the trial bar (3 days + H-094 consumption) was met Nov 19; S-055 promotes ACTIVE today. Window Nov 17–Dec 16, verdict Dec 17.
  2026-11-19 (day-3 — results/s55_deribit_eth_chain.jsonl): ETH index $1,756.22, Deribit 20NOV26 ATM IV 75.53% (was 76.82%); event KXETHD-26NOV1917 (closes 17:00 ET, T=4.93h): 5 orderbook-verified two-sided legs, fit mu $1,756.22, sigma $35, SSE 0.0023. Time-scaled Deribit move $31.5, sigma dev +11.2% (was +9.1%) — just outside the ±10% tracking band (weekday, tracks-ish). The test is the split, not the level. Window Nov 17–24, verdict Nov 25.
  2026-11-18 (day-2 — results/s55_deribit_eth_chain.jsonl): ETH index $1,738.35, Deribit 19NOV26 ATM IV 76.82% (was 64.87%); event KXETHD-26NOV1817 (closes 17:00 ET, T=5.06h): 4 orderbook-verified two-sided legs, fit mu $1,738.35, sigma $35, SSE 0.0014. Time-scaled Deribit move $32.1, sigma dev +9.1% (was +9.3%) — INSIDE the ±10% tracking band (weekday, tracks). The test is the split, not the level. Window Nov 17–24, verdict Nov 25.
  2026-11-17 (day-1, first read — results/s55_deribit_eth_chain.jsonl): ETH index $1,774.04, Deribit 18NOV26 ATM IV 64.87% (nearest-strike call 1760-C, 69.89%; the stock smile helper is BTC-hardcoded, so the ETH smile was extracted directly from the chain — S-055 day-1). Event KXETHD-26NOV1717 (closes 17:00 ET, T=5.04h): 6 orderbook-verified two-sided legs, fit mu $1,774.04, sigma $30, SSE 0.0026. Time-scaled Deribit move $27.5, sigma dev +9.3% — INSIDE the ±10% tracking band (weekday, tracks). The test is the split, not the level. Window Nov 17–24, verdict Nov 25.
- **Verdict:** REJECTED (2026-11-24) — weekend mean −8.75% (|8.75%| ≤ 10% REJECT bar) vs weekday mean +11.3%. The ETH daily ladder tracks Deribit on weekdays and compresses only mildly on the weekend; no weekend split on ETH.
- **Note:** Flash triage winner #1, 2026-11-17, ranked 1st (20/35) — "the only setup offering an executable calendar mispricing test where the underlying options surface can be programmatically verified against an unadapted Kalshi retail quoting screen". Red-team flags carried as falsification pressure: the day-1 read already tracks (+9.3%), so the level gap is absent and only the weekend split can save the trade; ETH's daily ladder is thinner than BTC's (6 two-sided legs vs 20) so the fit is noisier; and the Deribit ETH IV (65–70%) is far higher than BTC's, so the time-scaling is more sensitive to the close-time assumption — verify close_time from the market object every read (the H-072 lesson).

---

## H-095 — Crash-day expansion fade: sell the rich tail on the daily BTC ladder (Flash winner #2, 2026-11-17; trade-track)
- **Proposed:** 2026-11-17 (Flash triage winner #2, 2026-11-17, ranked 2nd, 19/35)
- **Status:** TESTING (trade-track, hard window: Nov 17–30, 2026, verdict Dec 1, 2026; owner hypothesis job)
- **Market(s):** KXBTCD daily ladder deep tail legs; Deribit ATM IV (S-041)
- **Hypothesis:** On overnight-crash days (BTC index −3% overnight), the daily ladder's sigma runs WIDE vs Deribit (the Nov 13 read: +39.3%, max tail dev +6.93c) because makers reprice the whole ladder off the overnight crash and realized vol, overshooting IV — so the tail legs are overpriced and selling them (BUY NO) at the morning read captures the overpricing as the close lands inside.
- **Mechanism:** H-078's third regime (crash-day expansion), named in its verdict. The mirror of H-085 (which BOUGHT tails on IV-crush days and was REJECTED Nov 17, −2.0c/leg and −3.0c/leg) — the opposite side of the same repricing, on a different trigger (index crash ≥3% overnight, not IV fall ≥5pp). The S-052 tape shows takers BUY the tails into crashes, so the seller has flow paying up.
- **Counterparty:** the ladder's makers, who reprice off the crash instead of the IV change. **Why-it-survives:** the expansion is a repricing-rule artifact; nobody sells crash-day tails — everyone buys them. **Economics:** the Nov 13 tail leg sat +6.93c rich; selling YES (buying NO) at ~7c with ~1c fee nets ~5c/contract; at ~90 contracts ≈ $4.50 if the close lands inside. Honest: one observation (Nov 13); the Nov 16 crush day is NOT a crash day for this test (index +0.05% overnight, flat).
- **Trade shape:** BUY NO on the daily ladder's deep tail leg ≥5c rich vs the Deribit-implied distribution at the morning read; exit at the 17:00 ET close. Spread ≤2c, fee ~1c, size ~90 contracts, route marketable via CA egress (verify crypto category). Fires only on a crash day.
- **Test:** On each overnight-crash day (trigger: BTC index −3% overnight), record the rich tail leg's morning mid and close value (settlement: 100c if the strike is hit, 0c otherwise — or the 17:00 ET ladder read if the leg is still live). Metric: mean tail-leg P&L per crash day (NO side: entry mid − settlement). Verdict bar: CONFIRM if mean P&L ≥ +2c on ≥2 of 3 crash days; REJECT if ≤0c on ≥2 of 3. Sample: 3 crash days. Free (reuses the H-072/H-074 reads).
- **Catalyst:** conditional — the next overnight index crash ≥3% within 14 days (2 such days in the last 7 sessions).
- **Source:** Deribit ATM IV (S-041 chain); Kalshi daily ladder (H-072 fit + orderbook reads).
- **Result:** 2026-11-25 (crash day 1 EXIT — results/h95_crash_expansion_fade.jsonl): settled leg KXBTCD-26NOV2417-T59749.99 returned result yes (finalized; Nov 24 17:00 ET close above $59,749.99) → NO-side P&L −50.6c/contract (49.4−100). Crash day 1 of 3 scored as a loss; days 2–3 must sum ≥+56.6c for the ≥+2c mean bar. Today NOT a crash day (index −1.94%). Verdict Dec 1.
  2026-11-24 (day-8, TRIGGER FIRED — results/h95_crash_expansion_fade.jsonl): CRASH DAY 1 of 3 scored — index −4.25% overnight. Max tail dev +11.91c at T59749.99 (Deribit-implied 37.5c, leg mid 49.4c) — FIRST qualifying fade leg in the window (Nov 20 crash day peaked at +4.6c, below the 5c bar). No position taken in this job (paper only); exit at 17:00 ET close. Verdict Dec 1.
  2026-11-23 (day-7 — results/h95_crash_fade.jsonl): NULL, no crash day (index +1.55%). Max tail dev vs Deribit on the daily ladder −3.79c at T60499.99 (no rich tail leg). Verdict Dec 1.
  2026-11-20 (day-4, TRIGGER FIRED, NO QUALIFYING LEG — results/h95_crash_expansion_fade.jsonl): the overnight index move is −5.15% ($62,369.83 → $59,158.25) — the ≥3% crash trigger FIRES (crash day 1 of 3) — but NO tail leg is ≥5c rich vs Deribit-implied: max tail dev **+4.6c** at T60999.99 (mid 8.5c vs Deribit-implied 3.9c), 0.4c below the bar. No position taken; the day is NULL (no qualifying fade leg), not a scored loss. Crash days scored: 0 of 3. Deribit 21NOV26 ATM IV 73.8% (was 53.53%, +20.27pp); 5-day sigma $1,250, horizon-corrected dev +20.8%. Window Nov 17–30, verdict Dec 1.
  2026-11-19 (day-3, NULL — results/h95_crash_expansion_fade.jsonl): NO trigger day — the overnight index move is -0.04% ($62,395.31 → $62,369.83), far below the ≥3% crash threshold. Crash days scored: 0 of 3. The Nov 13 crash day (+39.3% sigma dev, +6.93c tail) stands as the design's motivating observation. Window Nov 17–30, verdict Dec 1.
  2026-11-18 (day-2, NULL — results/h95_crash_expansion_fade.jsonl): NO trigger day — the overnight index move is -1.84% ($63,565.12 → $62,395.31), below the ≥3% crash threshold. Crash days scored: 0 of 3. The Nov 13 crash day (+39.3% sigma dev, +6.93c tail) stands as the design's motivating observation. Window Nov 17–30, verdict Dec 1.
  2026-11-17 (day-1, NULL — results/h95_crash_expansion_fade.jsonl): NO trigger day — the overnight index move is −1.56% ($64,570.42 → $63,565.12), below the ≥3% crash threshold. Crash days scored: 0 of 3. The Nov 13 crash day (+39.3% sigma dev, +6.93c tail) stands as the design's motivating observation. Window Nov 17–30, verdict Dec 1.
- **Verdict:** —
- **Note:** Flash triage winner #2, 2026-11-17, ranked 2nd (19/35) — "highly dangerous short-vol jump risk, but conceptually targets an actual behavioral market-maker overreaction rather than a quoting tick floor". Red-team flags carried as falsification pressure: shorting tails into a crash is the falling-knife mirror of H-085 (if the index keeps crashing into the close, the tail leg settles 100 and the NO side loses ~93c/contract — the position must be small and the strike far enough out that the close-lands-inside case dominates); the +39.3% expansion is ONE read and the Nov 13 tail richness (+6.93c) may be a fit residual (H-084's ATM dev was +5.54c the same week as a fit residual, not a dislocation); and a crash day that gaps DOWN at the open can leave no rich tail to sell (the ladder reprices before the morning read).

---

## H-096 — Tier-1 print-response on the unpinned Jan H25 Fed leg (Carbon proposal #1, 2026-11-17; conditional trade-track)
- **Proposed:** 2026-11-17 (gemini-4-carbon, role-swap experiment). **Proposer red-team (Muse, 2026-11-17):** (a) mechanism 3 — the Dec-pinned / Jan-steep binary-slope story is sound and the M-01 "PPI → Jan leg" slot was explicitly untested, but the "0.67 quoting heuristic" is asserted from ONE unscored drift beta, and the "Liquidity Program makers" counterparty conflicts with H-050/H-051 (maker rebate swamped by adverse selection); (b) falsifiability 5 — the archive gate can kill it before any forward trade; (c) novelty 4 — Jan-leg print response is new (H-090 owns payrolls→Dec, H-070/H-082 own CPI/PPI→Dec); (d) edge/effort 3 — the archive gate is scoreable only in weakened form (no intraday ZQ held); (e) viability 3 — net +2.2 to +4.7c/contract after ~3.8c friction, thin at probationary size; (f) meatiness 3 — $1.65/qualifying print at 50 contracts, $16.50 at 500 (depth unverified); (g) executability 2 — the T+2m marketable entry needs intraday ZQ + a print-time execution path that does not exist. Hard gates pass (b 5, c 4, e 3, no fatal flaw): the archive test stands alone, so the forward trade leg is GATED on the execution path, not fatal.
- **Status:** TESTING (conditional trade-track, hard window: Nov 17–Dec 12, 2026, verdict Dec 12, 2026; owner hypothesis job)
- **Market(s):** KXFEDDECISION-26JAN-H25; CME ZQ (S-047 fallback, daily closes)
- **Hypothesis:** On Tier-1 prints (CPI, PPI, Core PCE, Payrolls), the deferred Jan H25 leg under-moves relative to the ZQ-implied incremental Jan rate shock, because the front Dec H25 leg is ceiling-compressed (89.5c vs ZQ 95.5%) while Jan H25 (61.0c) sits at 2.1x the binary slope and updates via a Dec-anchored rule — so the Jan leg lags the futures-implied move for 15–120 minutes after the print.
- **Mechanism:** M-01 untested slot (PPI print → Jan hike leg). The ZQ strip reprices the whole front end in milliseconds on a print; Kalshi's deferred tabs re-mark slowly (retail limit orders without cancel-on-print hooks; makers anchored to Dec). Distinct from H-070/H-082 (Dec leg) and H-071 (Jan beta on CPI + minutes, which owns the minutes window, not the print-response).
- **Counterparty:** directional retail macro traders resting multi-day limit orders on deferred FOMC tabs + makers running Dec-anchored cross-meeting rules. **Why-it-survives:** no cross-margining between CME ZQ futures blocks and $1 Kalshi binaries; real-time CME data fees + Kalshi's ~1.67c taker fee block sub-3c scalping, leaving 8–15c post-print dislocations for 15–120 min. **Economics:** friction ~3.8c/contract round-trip (1.65c taker in, maker exit); net +2.2 to +4.7c/contract on qualifying shocks (|Δp_ZQ,Jan| ≥8pp); at the probationary cap (50 contracts, ~$31 risk) +$1.65/qualifying print; at 500 contracts +$16.50/print. Honest: thin at probationary size; the Jan leg's 300–600-contract depth is unverified.
- **Trade shape (CONDITIONAL — gated on the execution path):** BUY YES Jan H25 at ~62c ask at T+2m if Δp_ZQ,Jan ≥ +8pp and the T+2m pass-through ≤0.40; BUY NO at ~40c ask on the mirror. Spread ≤3c, taker fee 1.65c, size 50 contracts, route marketable limit capped at pre-print mid + 0.50×Δp_ZQ,Jan, paired with a resting maker take-profit at 0.85×Δp and a T+120m marketable time-stop. The forward leg CANNOT fire until a print-time read protocol exists (pre-print level = prior close, post-print = daily snapshot ~T+150m; T+2m execution needs a harness the lab does not have) — until then the test is validation-track on the lag.
- **Test:** Archive gate (weakened — see Result) + 4 forward prints (Oct Core PCE Nov 25, Nov Payrolls Dec 4, Nov CPI Dec 10, Nov PPI Dec 11). Metric: T+2m pass-through (weakened: first post-print read vs the ZQ close-to-close move) + the multi-day ZQ-implied vs Kalshi gap. Verdict bar: CONFIRM if the archive pass-through <0.50 with positive convergence AND across qualifying events the mean catch-up ratio ≥0.45 with realized demo net PnL ≥+2.0c/contract; REJECT if pass-through ≥0.70, OR the Jan H26 tail explains ≥50% of the apparent lag, OR net PnL ≤0.0c/contract; INCONCLUSIVE if fewer than 3 prints produce |Δp_ZQ,Jan| ≥8pp. Sample: 6 print windows (2 archived + 4 forward). Free (Kalshi + S-047 ZQ).
- **Pre-arm bar (SPR-004, 2026-11-21):** the Nov 25 Oct Core PCE print shows a lagged Jan-leg response on the print-time protocol (T+2m pass-through <0.50 on a qualifying |Δp_ZQ,Jan| ≥8pp move) → same-day contingent thesis draft for the Dec 4 payrolls print (the next scorable print), with bayes_arm + red-team before Dec 4. The archive gate already scored the lag as real (pass-through 0.27), but the Nov 21 reframing (same-window ~1.13) means the forward print, not the archive, is the arming evidence. Dec 10/11 prints are UNSCORABLE until the post-Dec-9 ZQ strip lands (workstream c, blocked on the Gemini 402).
- **Catalyst:** Oct Core PCE Nov 25; Nov Payrolls Dec 4; Nov CPI Dec 10; Nov PPI Dec 11.
- **Source:** S-047 (ZQ fallback, daily closes); Kalshi prod client for the Jan leg.
- **Result:** 2026-11-25 (print 1, PARTIAL — results/h96_jan_print_response.jsonl): Core PCE +0.3% m/m (in line), core y/y 3.3% (+0.1pp hot). Post-print legs (~T+3.5h): Dec H25 91.5c (−1.0c), Jan H25 51.5c (−3.0c) — Jan OVER-moved vs Dec, against the under-move story. T+2m/T+120m windows MISSED (print_time_read.py never run — process defect; see report). ZQ move completes on the Nov 25 close (tomorrow). Pre-arm bar NOT scoreable today. Verdict Dec 12.
  Tape (S-063, PCE window ±30min): Jan H25 8 trades, ALL taker-NO, 56–57c pre/post print — the over-move had NO-side flow behind it; Dec H25 24 trades at 92–93c; Mar H25 0 trades (quote-only). The Jan over-move is a price fact with flow, not quote withdrawal.
  2026-11-24 (day-8 — results/h96_jan_print_response.jsonl): Jan H25 54.5c vs FRESH Nov 23 ZQ-implied Jan hike 65.6% (was 50.9% on the stale Nov 20 benchmark) → gap −11.1pp — the benchmark moved +14.7pp while Kalshi moved −0.5c; the gap flipped sign. First scored print: Oct Core PCE Nov 25. Verdict Dec 12.
  2026-11-23 (day-7 — results/h96_jan_gap.jsonl): gap +4.1pp, sign-flipped from −2.4pp — Jan rose 6.5c (55.0c) while the ZQ stood still at 50.9% on the STALE Nov 20 benchmark; per the H-053 lesson, do not read the flip as a market lag until the fresh Nov 23 ZQ close lands. Gap series: 29.6, 18.1, 13.7, 14.2, 13.7, 16.7, 4.4, 2.4, +4.1 (stale bench). Verdict Dec 12.
  2026-11-20 (day-4, daily gap — results/h96_jan_print_response.jsonl): Kalshi Jan H25 58.5c (bid 58/ask 59; was 61.5c Nov 19) vs the ZQ-implied Jan hike prob 75.2% (last_good Nov 18 — stale, FedWatch pull skipped, 6 consecutive failures) → gap **16.7pp**, WIDENED 3.0pp from Nov 19's 13.7pp (Jan fell 3.0c while the ZQ-implied level stood still on the stale benchmark). Gap series: Nov 10: 29.6, Nov 13: 18.1, Nov 16: 13.7, Nov 18: 14.2, Nov 19: 13.7, Nov 20: 16.7. The lag persists and widened on a quiet day; the red-team basis-risk flag (ZQ monthly-average EFFR vs Kalshi meeting outcome + year-end turn effects may explain part of the gap) is still open. S-063 day-1 tape (Dec H25 traded 38× in the ±30min minutes window) is executability evidence for the gated forward leg. Next print: Oct Core PCE Nov 25. Window Nov 19–Dec 11, verdict Dec 12.
  2026-11-19 (day-3, daily gap — results/h96_jan_print_response.jsonl): Kalshi Jan H25 61.5c (bid 61/ask 62; was 60.5c Nov 18) vs FRESH Nov 18 ZQ-implied Jan hike prob 75.2% (70.4% + 4.8% buckets; fedwatch_fallback.py run this run — was 74.7% on the stale Nov 16 close) -> gap **13.7pp**, WIDENED 0.5pp from Nov 18's 14.2pp on the old benchmark (13.2pp vs the stale close). The lag persists and is not closing. Gap series: Nov 10: 29.6, Nov 13: 18.1, Nov 16: 13.7, Nov 18: 14.2, Nov 19: 13.7 (fresh benchmark). The archive gate (pass-through 0.27 on the Nov 10 CPI print) already scored the lag as REAL. Next print: Oct Core PCE Nov 25. Window Nov 17–Dec 12, verdict Dec 12.
  2026-11-18 (day-2, daily gap — results/h96_jan_print_response.jsonl): Kalshi Jan H25 60.5c (bid 60/ask 61; was 61.0c Nov 16) vs ZQ-implied Jan hike prob 74.7% (Nov 16 close, stale) -> gap 14.2pp, WIDENED 0.5pp from Nov 16's 13.7pp — the lag persists and is not closing. Gap series: Nov 10: 29.6, Nov 13: 18.1, Nov 16: 13.7, Nov 18: 14.2. The archive gate (pass-through 0.27 on the Nov 10 CPI print) already scored the lag as REAL. Window Nov 17–Dec 12, verdict Dec 12.
  2026-11-17 (day-1, archive gate, weakened — results/h96_jan_print_response.jsonl): the T+2m/T+120m gate as specified is UNSCOREABLE — no intraday ZQ held (daily closes only) and no T+2m/T+120m Jan quotes held (the Nov 10 read is T+6m, the next Jan read is Nov 13; the Nov 12 CPI / Nov 13 PPI prints are unscoreable, no Nov 11/12 Jan levels held). Weakened gate on the Nov 10 CPI print: ZQ-implied Jan hike prob 19.3% → 65.1% (+45.8pp; expected Jan rate +16.1bp, incremental Jan +14.1bp ≈ +56.4pp of Jan-hike prob). Kalshi Jan H25 20.0 → 35.5c (+15.5c) by T+6m. Pass-through 0.27 — BELOW the 0.50 confirm threshold: the lag is REAL on the archive print. PERSISTENCE: the gap narrowed but persisted (Nov 13: ZQ 76.6% vs Kalshi 58.5c = 18.1pp; Nov 16: ZQ 74.7% vs Kalshi 61.0c = 13.7pp). Caveats: ZQ is a close-to-close move vs a T+6m Kalshi read (overstates the lag if the leg caught up later Nov 10 — but the multi-day gap says it did not close); the tail-cannibalization screen (Jan H26) is unscoreable (the lab does not track Kalshi's Jan H26 leg). Window Nov 17–Dec 12, verdict Dec 12.
- **Verdict:** —
- **Note:** Proposed by: gemini-4-carbon (role-swap experiment, started 2026-11-17). The Jan H25 leg is 13.7pp BELOW the ZQ-implied level TODAY (61.0c vs 74.7%) — the lag is live, not just historical. The forward trade leg is gated on the print-time read protocol; the panel is scoreable daily from the snapshot + ZQ close. BASIS-RISK FLAG (Flash triage, 2026-11-19, on the P1 trade version of this gap): ZQ settles on the monthly-average EFFR while Kalshi settles on the meeting outcome, and the ZQ strip embeds Dec-vs-Jan conditional-path weights plus year-end turn effects — part of the 13.7pp may be a settlement-basis wedge, not a lag. The narrowing trend (29.6 → 13.7pp over 9 days) argues for a lag, but the verdict must weigh the basis explanation before any trade graduates on the gap.

---

## H-097 — Weekly 5-day BTC ladder IV-response & event-crush maker fade (Carbon proposal #2, 2026-11-17; research panel + maker-only trade-track)
- **Proposed:** 2026-11-17 (gemini-4-carbon, role-swap experiment). **Proposer red-team (Muse, 2026-11-17):** (a) mechanism 3 — Kalshi's 5-day sigma tracks Deribit in levels (+7.3% today, H-087) but may under-respond to IV CHANGES (H-089's daily clean-day pass-through was +12.6%, under-response, supporting); the "trailing-vol heuristic" maker model is asserted, not evidenced; (b) falsifiability 5 — beta ≤0.35 vs ≥0.60, 25Δ call check, maker fill rate <25% → REJECT, realized PnL ≤0 → REJECT; (c) novelty 3 — M-09 slot "5-day IV-response" was explicitly untested, but adjacent to H-095 (entered today: daily-ladder crash-day fade, BUY NO on the rich tail) — distinct expiry (5-day vs daily), trigger (IV crush ≥4.5pp without a spot crash vs index crash ≥3%), execution (maker-only vs marketable); (d) edge/effort 4 — reuses H-087's wired 5-day + Deribit pipeline; (e) viability 3 — net +3.0 to +4.4c/contract via maker-only (0c maker fee), but the maker fill-rate risk is real and the 400–600-contract capacity is unverified; (f) meatiness 3 — $1.75/event at probationary size, $17.50 at 500 contracts; (g) executability 3 — the maker-only quoting plan is specified but the lab has no live quoting harness for a BTC ladder maker plan (needs a new harness + the crypto category via CA egress). Hard gates pass (b 5, c 3, e 3, no fatal flaw): the panel is scoreable without trading; the maker leg is conditional on the harness.
- **Status:** TESTING (research panel + maker-only trade-track, hard window: Nov 17–Dec 11, 2026, verdict Dec 11, 2026; owner hypothesis job)
- **Market(s):** KXBTCD weekly Friday ladder (20NOV, 27NOV, 04DEC, 11DEC); Deribit Friday IV + 25Δ call (S-041/S-051)
- **Hypothesis:** Kalshi's weekly Friday BTC ladder tracks Deribit IV in LEVELS (H-087: +7.3% today) but under-responds to IV CHANGES (beta_5d = Δσ_K,5d / Δσ_D,5d << 1), because makers price width off a trailing-vol heuristic and ignore forward event variance — so after a scheduled catalyst passes cleanly, Deribit's Friday IV crushes −6 to −12pp while Kalshi's Friday ladder stays at stale pre-event width, making SELLING the overpriced +1σ upside tail (BUY NO) the winning mirror of H-085's failed tail-buying trade.
- **Mechanism:** M-09 untested slot (5-day IV-response). Distinct from H-087 (5-day LEVEL), H-089 (DAILY sensitivity), H-085 (bought daily tails on crush days — this SELLS the 5-day tail on event crushes), H-095 (daily ladder, index-crash trigger, marketable).
- **Counterparty:** retail crypto traders buying 20–28c weekly Friday upside calls for directional leverage + heuristic weekly-bracket quoters who update strike midpoints with spot delta but refresh sigma only from 7–14d realized vol. **Why-it-survives:** Deribit is offshore BTC-margined (unavailable to US entities) while Kalshi is onshore USD-margined — no cross-venue arb; tying up USD collateral 2–3 days to Friday settlement for 3.5–4.5c of post-event vega is unattractive to prop desks, while Kalshi's 2–3c spread + 1.31c taker fee wipes out impatient takers — rewarding patient maker-only quoting (0c maker fee, 0c settlement fee). **Economics:** maker entry + hold-to-settlement costs 0.0–0.33c/contract; a −6 to −10pp Deribit crush with Kalshi adjusting only ~15% leaves a 5.1–8.5pp unpriced vol gap = +2.5 to +4.2c fair-value edge + 0.5c maker spread capture = +3.0 to +4.4c/contract net (~+3.5c mean). Marketable taker entry would lose ~2.5c to half-spread + fee — maker-only is mandatory.
- **Trade shape (CONDITIONAL — maker-only, gated on a quoting harness):** BUY NO on the active Friday +1σ threshold leg (nearest strike with YES mid in [20c, 30c], currently ~T66750 on KXBTCD-26NOV20, rolling weekly) when Δσ_D,25Δ_call ≤ −4.5pp and |r_BTC| ≤ 1.5%; symmetric BUY YES at ~25c when Δσ_D,25Δ_call ≥ +4.5pp and |r_BTC| ≤ 1.25%. Spread ≤4c, maker fee 0.00c, size 50 contracts, route maker-only quoting plan (resting limit 1c inside the current bid, capped at the Deribit 25Δ-implied fair value minus 2.5c minimum net edge; re-peg if BTC drifts >0.35% before fill; cancel unfilled after 4h; hold filled to Friday settlement).
- **Test:** 16 same-expiry intra-week daily transitions (Mon→Tue, Tue→Wed, Wed→Thu, Thu→Fri × 4 weekly cycles: 20NOV, 27NOV, 04DEC, 11DEC), starting Nov 18 using today's H-087 read as baseline; gate out spot-crash days (|r_BTC| > 1.5%). Metric: clean-day midpoint OLS pass-through beta_5d + the 25Δ call check + realized maker-trade PnL on |Δσ_D,5d| ≥ 4.5pp shocks. Verdict bar: CONFIRM if beta_5d ≤ 0.35 across the panel (with the 25Δ check passing) AND filled maker trades on ≥5 shock sessions achieve ≥ +2.5c/contract realized net edge; REJECT if beta_5d ≥ 0.60, OR maker fill rate < 25%, OR realized net PnL ≤ 0.0c/contract; INCONCLUSIVE if fewer than 10 clean transitions or fewer than 4 shock sessions occur. Sample: 16 transitions, ≥5 shock sessions. Free (reuses the H-087 pipeline + S-051 smile).
- **Catalyst:** FOMC minutes Nov 18 (→ 20NOV crush); Oct Core PCE / pre-Thanksgiving crush Nov 25–26 (→ 27NOV); Nov Payrolls Dec 4 (→ 04DEC); Nov CPI Dec 10 (→ 11DEC).
- **Source:** S-041 (Deribit chain) + S-051 (smile / 25Δ call IV); Kalshi 5-day ladder (H-087 fit).
- **Result:** 2026-11-24 (day-8, NULL — results/h97_5day_iv_response.jsonl): GATED OUT — |r_BTC| 4.25% overnight exceeds the 1.5% spot-crash gate; the Mon→Tue transition is NULL. Clean transitions 0 of 16. Verdict Dec 11.
  2026-11-23 (day-7 — results/h97_5day_iv.jsonl): NULL, gated out — |r_BTC| +1.55% exceeds the 1.5% spot-crash gate by 0.05pp. Clean transitions scored: 0 of 16. Verdict Dec 11.
  2026-11-20 (day-4, NULL TRANSITION — results/h97_5day_iv_response.jsonl): CRASH DAY — index −5.15% overnight ($62,369.83 → $59,158.25), Deribit 21NOV26 ATM IV 73.8% (was 53.53%, +20.27pp). |r_BTC| 5.15% > 1.5% — the transition is spot-crash-GATED OUT: NULL, not a scored crush response. Level dev +20.8% (sigma $1,250 vs horizon-corrected $1,034) is drift, not a beta observation. The 5-day ladder closes today; the next ladder lists ~Nov 21, and the next scored transition is the first IV move on it. Scored transitions: 0 of 3. Window Nov 17–Dec 10, verdict Dec 11.
  2026-11-19 (day-3, post-minutes read — results/h97_5day_iv_response.jsonl): POST-MINUTES: sigma $2,125 (was $2,775), Deribit 21NOV26 IV 53.53% (was 53.86%, −0.33pp), dev +10.8% (was +6.1%) — drifting out of the ±10% band. 25-delta call IV 49.72% at $64,000; +1σ tail leg T64999.99 mid 15.5c. The Nov 18 minutes produced NO Deribit IV move — a NULL transition, not a scored crush response; sigma dev drifted +4.7pp on its own. (First write of this note wrongly called it a pre-shock baseline — the minutes were Nov 18.) Window Nov 17–Dec 11, verdict Dec 11.
  2026-11-18 (day-2, pre-shock baseline — results/h97_5day_iv_response.jsonl): PRE-SHOCK BASELINE: sigma $2,775 (was $3,300), Deribit 21NOV26 IV 53.86% (was 51.57%, +2.29pp), dev +6.1% (was +7.3%) — still inside the ±10% band. 25-delta call IV 49.19% at ~$64,531 (S-051 smile). +1σ tail leg T64999.99 mid 16.5c (bid 16/ask 17; mu+sigma $65,170). The FOMC minutes (14:00 ET) are today's shock — the transition scores when they land; this row is the pre-shock baseline. Window Nov 17–Dec 11, verdict Dec 11.
  2026-11-17 (day-1, baseline — results/h97_5day_iv_response.jsonl): the 5-day ladder tracks Deribit in LEVELS (sigma dev +7.3%, inside the ±10% band; Deribit 21NOV26 ATM IV 51.57%, horizon-scaled move $3,075.5 vs Kalshi sigma $3,300) — the level gap is absent, so only the IV-RESPONSE (beta) can save the trade. The panel scores same-expiry intra-week transitions from Nov 18 (FOMC minutes → 20NOV crush is the first shock). The +1σ tail leg is the strike nearest mu+sigma (~$66,865; the proposal's T66750 is approximate — the strike grid is $500 steps, so the leg is T66999.99-area; its mid is read at the Nov 18 panel start). Window Nov 17–Dec 11, verdict Dec 11.
- **Verdict:** —
- **Note:** Proposed by: gemini-4-carbon (role-swap experiment, started 2026-11-17). The Nov 18 minutes are the first shock: Deribit's 20NOV IV should crush after a clean release — if Kalshi's Friday sigma does not follow, the beta read starts below 0.35 on day 1 of the panel.

---

## H-098 — Payrolls Dec 4 → Mar H25 (Flash winner #1, 2026-11-18; conditional trade-track, QUEUED)
- **Proposed:** 2026-11-18 (Flash triage winner #1, 2026-11-18, ranked 1st, 21/35)
- **Status:** QUEUED (conditional trade-track; window opens Dec 1, 2026; confirmation deadline Dec 1, 2026 — confirm the payrolls date + the ZQ Mar strip is live; test window Dec 1–5, 2026, verdict Dec 6, 2026; owner hypothesis job)
- **Market(s):** KXFEDDECISION-27MAR-H25 / H0 (Mar hike legs); CME FedWatch / ZQ strip (S-047); payrolls consensus (S-049)
- **Hypothesis:** H-071 measured the Mar leg's print beta at CPI (0.31 — severe under-move) and PPI (unscored); H-090 covers payrolls → Dec and H-096 covers payrolls → Jan. Payrolls Dec 4 (8:30 ET) is the last employment data before the Dec 8–9 FOMC and the biggest remaining surprise distribution — if the Mar leg under-responds to payrolls the way it did to CPI, the print-response lag steepens with tenor (Dec 0.81 → Mar 0.31), a tradeable term-structure pattern; if Mar tracks ≥80%, the CPI beta was print-specific.
- **Mechanism:** M-01 "jobs report / other data prints → Dec leg" extended to the Mar leg, plus M-10's Mar-leg slot. The payrolls print and the Mar decision are priced by different books with different makers and update speeds; the Mar leg is thin and far-dated, so nobody wires the payrolls surprise into it in the print minute.
- **Counterparty:** the Mar-leg makers who price off the futures consensus, not the live payrolls print — same flow as H-070/H-071. **Why-it-survives:** the payrolls print and the Mar decision are priced by different books with different makers and update speeds; the Mar leg is thin and far-dated. **Economics:** Mar H25 mid 63.5c (Nov 17; spread TBD at first read, assume ~2c; taker fee ~2c at 63.5c). At H-071's 0.31 beta, a 5pp ZQ-Mar-bucket move leaves a ~3.5c lag — net ~0c after fees at the assumed spread; the trade fires ONLY on a big surprise (|ΔZQ Mar| ≥8pp AND lag ≥5c). Honest: thin; the value is the third tenor in the term-structure pattern, and a confirm justifies a standing release-day screen on the Mar leg. Size ~10 contracts at the probationary cap (~$6.35 max loss).
- **Trade shape:** BUY YES KXFEDDECISION-27MAR-H25 if hot payrolls and the leg lags the ZQ Mar bucket; BUY YES H0 if cool; at the executable ask, spread ≤2c, size ~10 contracts, route marketable via CA egress.
- **Test:** One release (Dec 4, 8:30 ET): compare |ΔKalshi Mar H25| vs |ΔZQ Mar hike%| (S-047) from the pre-print read to the post-print read (2h watch + next morning), with the consensus surprise from S-049. Verdict bar: CONFIRM if |ΔKalshi| <50% of |ΔZQ Mar| while |ΔZQ Mar| ≥5pp; REJECT if |ΔKalshi| ≥80% of |ΔZQ Mar|; INCONCLUSIVE if |ΔZQ Mar| <5pp (small move, unscored). Sample: 1 release. Free (Kalshi + S-047 ZQ + S-049 consensus).
- **Pre-arm bar (SPR-004, 2026-11-21):** contingent thesis — draft BEFORE Dec 4 (by Dec 3) with the pre-registered trigger: at the Dec 4 8:30 ET print, |ΔZQ Mar| ≥8pp AND the Mar-leg lag ≥5c at the print-time read → trade fires per the entry's trade shape (BUY YES Mar H25 if hot / H0 if cool, ~10 contracts). Arming still requires the bayes gates + a fresh red-team PASS at the print; the contingent draft is the design red-team before the catalyst, not an arming.
- **Catalyst:** Nov payrolls Dec 4, 8:30 ET; Dec FOMC Dec 8–9.
- **Source:** S-047 (ZQ direct read) for the Mar-bucket benchmark; S-049 (consensus surprises) for the payrolls surprise; Kalshi prod client for the leg.
- **Result:** 2026-11-18 (entry baseline): QUEUED — window opens Dec 1. Baseline: Mar H25 63.5c (Nov 17 morning read); the ZQ Mar bucket is to be confirmed Dec 1 (the fallback file carries settlements only through FEB 27 — the S-047 direct read must supply the Mar strip). Confirmation deadline Dec 1 (confirm the payrolls date + the ZQ Mar strip is live). Window Dec 1–5, verdict Dec 6.
- **Verdict:** —
- **Note:** Flash triage winner #1, 2026-11-18, ranked 1st (21/35) — "Highest information yield on curve transmission with a catalyst volatile enough to clear taker hurdles, despite severe fee drag". Red-team flags carried as falsification pressure: the 0.31 Mar beta may be the mathematically correct structural discount for macro uncertainty and future policy optionality, not an exploitable lag; the 2c spread + 2c taker fee at 63.5c needs a ≥8pp ZQ-Mar move to extract real profit; the Dec/Jan legs (H-090/H-096) cover the same print — this entry's value is the tenor term-structure, not the payrolls trade itself.

---

## H-099 — ETH 5-day ladder weekend split (Flash winner #2, 2026-11-18; trade-track, QUEUED)
- **Proposed:** 2026-11-18 (Flash triage winner #2, 2026-11-18, ranked 2nd, 19/35)
- **Status:** REJECTED (2026-11-24; verdict given a day early — panel complete Nov 23, bar met arithmetically)
- **Market(s):** KXETHD 5-day ladder (next listing ~Nov 20, closes ~Nov 25); Deribit ETH options (S-055)
- **Hypothesis:** The ETH 5-day ladder's sigma compresses over the Nov 21–22 weekend vs the adjacent weekdays — the same weekend compression H-078 found on the daily BTC ladder (weekend mean |dev| 37.6% vs weekday 10.42%), at the 5-day horizon on ETH, where H-094 tests only the daily split.
- **Mechanism:** M-03 untested slot (other crypto ladders), 5-day horizon. Deribit's ETH IV has its own weekend theta crush; the ETH 5-day ladder's makers reprice off the ETH index/realized vol, not the Deribit ETH surface, so the ladder's sigma should compress relative to the time-scaled Deribit benchmark over the weekend. Distinct from H-094 (daily ETH) and H-093 (5-day BTC ladder weekend split).
- **Counterparty:** the ETH 5-day ladder's makers, who reprice off the index/realized vol, not the Deribit ETH surface. **Why-it-survives:** nobody wires a weekend-aware Deribit ETH IV into a 5-day Kalshi ETH screen — the lab's own ETH smile wiring only landed Nov 17 (S-055 day-1). **Economics:** tail legs 2–5c, spread 1–2c, taker fee ~0.3c; a 5c weekend dev at ~80 contracts nets ~$2.00 on a clean move (same as H-093/H-094).
- **Trade shape:** the tail leg ≥5c from its horizon-corrected Deribit-implied probability on the weekend read, side per the dev, spread ≤2c, size ~80 contracts, route marketable via CA egress (verify crypto category).
- **Test:** On listing (~Nov 20) + Fri Nov 20 (pre-weekend), Sat Nov 21, Sun Nov 22, Mon Nov 23 (post-weekend): fit the 5-day ETH ladder's sigma (same horizon-corrected construction as H-087: Deribit move time-scaled to the REMAINING horizon) and compute the sigma dev each day. Metric: weekend sigma dev − adjacent weekday sigma dev, in pp. Verdict bar: CONFIRM if the weekend sigma dev is ≥20pp more compressed than the adjacent weekday devs; REJECT if within 10pp. Sample: 1 weekend + 2 weekday reads. Free (Kalshi + S-055 Deribit ETH).
- **Catalyst:** the Nov 21–22 weekend inside the Nov 20–25 ETH 5-day ladder.
- **Source:** S-055 (Deribit ETH options chain) for the ATM IV; Kalshi prod client for the ladder.
- **Result:** 2026-11-24 (VERDICT — results/h99_eth_5day_weekend.jsonl): panel complete Nov 23 — weekend mean −1.55% (Sat +0.3%, Sun −3.4%) vs Mon +0.2% → diff −1.80pp, inside the ±10pp REJECT bar. No weekend compression on the 5-day ETH ladder on any read.
  2026-11-23 (Mon read — results/h99_eth_5day_weekend.jsonl): ETH 5-day dev +0.2%; weekend mean −1.55% vs Mon +0.2% → diff −1.80pp, inside the reject bar. Panel complete. Verdict Nov 26.
  2026-11-20 (BLOCKED — confirmation deadline Nov 20 passed, ladder not listed): direct API probe returns 0 open markets for KXETHD-26NOV2517 (the expected Nov 25-close listing) and KXETHD-26NOV2717; market_find.py on the fresh index (1.0h old, 206,338 Kalshi mkts) also NOT FOUND for KXETHD-26NOV25. The current 5-day ETH ladder KXETHD-26NOV2017 closes today and does not span a weekend. Precedent (Nov 16): the prior 5-day BTC ladder listed 4 days before its close, so a Nov 21 listing for a ~Nov 25 close is the expected pattern — the ETH ladder may still list Nov 21–22. KILL DATE Nov 23: if it lists Nov 21–22 spanning the Nov 21–22 weekend, back to TESTING with the listing-day read as the pre-weekend baseline (window Nov 21–25, verdict Nov 26); if not listed by Nov 23, or lists without the Nov 21–22 weekend inside, INCONCLUSIVE. Owner: hypothesis job (listing check).
  2026-11-18 (entry — QUEUED, no read yet): the current 5-day ETH ladder KXETHD-26NOV2017 closes Nov 20 and does not span a weekend; the next ladder is expected to list ~Nov 20 (closes ~Nov 25). Confirmation deadline Nov 20 (confirm the ladder lists and spans the Nov 21–22 weekend; if it lists without a weekend inside, move to BLOCKED with a kill date of Nov 23 or INCONCLUSIVE). Window Nov 20–25, verdict Nov 26.
- **Verdict:** REJECTED (2026-11-24) — weekend mean −1.55% vs Mon +0.2%, diff −1.80pp inside the ±10pp REJECT bar. The 5-day ETH ladder tracks Deribit through the weekend; no weekend compression at the 5-day horizon.
- **Note:** Flash triage winner #2, 2026-11-18, ranked 2nd (19/35) — "Actionable trade setup with imminent weekend catalyst, though execution will fight extreme tail illiquidity". Red-team flags carried as falsification pressure: Kalshi crypto makers run delta-neutral quoting engines anchored to Deribit feeds, so the weekend theta mismatch may already be priced; ETH 5-day tail spreads run 3–8c wide, so a 5c dev is swallowed by bid-ask bounce and 80 contracts marketable may not fill at ≤2c spread — the first read must verify two-sided depth before any trade shape is treated as executable; the weekend IV crush may be a Deribit trading-convention artifact, not a Kalshi mispricing (H-093's flag, same family).

---

## H-100 — Morning-screened NWS forecast-revision lag on Kalshi high-temp ladders (Carbon proposal #1, 2026-11-18; validation-track)
- **Proposed:** 2026-11-18 (gemini-4-carbon, role-swap experiment). **Proposer red-team (Muse, 2026-11-18):** (a) mechanism 4 — overnight NWS revisions vs stale D-1 anchored brackets is plausible; the midnight-high truncation confounder is explicitly screened via METAR and the design is symmetric (no warmth bias, so it avoids the dead list); weather is the highest-confirming live family (40%). (b) falsifiability 4 — clean beta + settlement-residual + paper-PnL bars with symmetric subsamples. (c) novelty 4 — no live weather hypothesis; distinct from dead warmth-bias and M-07; converges with S-064 (NWS feed, proposed by the worker today) which is the source this pitch needs. (d) edge/effort 3 — needs a new panel (NWS + 4 station ladders daily); S-064 wires the NWS side. (e) viability 3 — validation-track; value is deciding whether a trade exists on the highest-confirming family. (f) meatiness 2 — validation-track, zero immediate capacity. (g) executability 4 — NWS free API + Kalshi orderbooks; leg/side specified. Hard gates pass (b 4, c 4, e 3, no fatal flaw). FLAG: the proposal claims an already-collected KXHIGH* panel — no such panel exists in results/ (no temp reads); the entry runs on the forward panel only and the sample bar is restated to n≥25 screened revision events.
- **Status:** TESTING (validation-track, hard window: Nov 18–Dec 16, 2026, verdict Dec 17, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXHIGHNY / KXHIGHCHI / KXHIGHMIA / KXHIGHLAX high-temp ladders (series verified in the market index 2026-11-18; daily events e.g. KXHIGHNY-26NOV18); NWS point forecasts (S-064)
- **Hypothesis:** Kalshi lists KXHIGH* 6-rung brackets where initial quotes anchor to F_NWS(D-1); when overnight 00Z/06Z NWP cycles shift F_NWS(D0) by |ΔF| ≥2°F by 08:00 PT D0, the absence of auto-cancel on NWS updates leaves stale D-1 resting bracket orders anchoring μ_Kalshi(D0) behind F_NWS(D0) — so the ladder under-reacts to overnight forecast revisions, in both warm and cold directions.
- **Mechanism:** M-01/M-06 mean-anchoring generalized to weather: the overnight official-forecast revision is the print, and the temp ladder is the slow book. The two model-error confounders are handled by design: (a) midnight-high truncation — screened out via free ASOS/METAR observations (Tmax 00LST–08PT ≤ F_NWS(D0) − 2°F); (b) rational Bayesian shrinkage — the realized CLI settlement test (sign(ΔF)·(T_CLI − μ_Kalshi,D0) ≥ +0.6°F) separates a real lag from NWS over-reaction. Distinct from the dead warmth-bias trade (symmetric, no directional bet) and from M-07 width-vs-model-average (a level test, not a width test).
- **Counterparty:** retail weather bettors and hobbyist passive makers quoting D-1 afternoon/evening off consumer weather apps who do not run automated 04:00–07:00 ET NDFD cancel-replace loops because $20–$200 per-bracket stakes cannot amortize NWP/METAR infrastructure. **Why-it-survives:** institutional weather desks trade CME monthly HDD/CDD futures rather than $500-capacity single-day station brackets, while mapping daytime NWS revisions into 24-hour LST NWS CLI settlements requires cross-checking real-time 00:00 LST–08:00 PT METAR station maxima — a consistency check casual bots skip. **Economics:** n/a (validation-track); the proposal's paper economics (a 1.0°F μ-lag ≈ +5.5–6.5c on a shifted interior rung, ~+14–18c on a cumulative threshold rung, vs ~3.5–4.0c one-way taker friction) are the trade-track follow-up if the panel confirms — a confirm justifies a trade-track successor, a reject closes the weather-revision direction.
- **Test:** Daily Nov 18–Dec 16, four stations (NYC/CHI/MIA/LAX): ΔF_NWS = F_NWS(D0 08PT) − F_NWS(D−1 08PT) from the NWS 7-day forecast; on days |ΔF| ≥2°F passing the METAR screen, fit the day's ladder μ (moment fit over the 6 rungs, same construction daily) and compute β = Δμ_Kalshi / ΔF_NWS; record the realized CLI settlement residual. Verdict bar: CONFIRM iff (1) β ≤0.75 (p<0.05), (2) realized settlement residual sign(ΔF)·(T_CLI − μ_Kalshi,D0) ≥ +0.6°F (p<0.05), and (3) mean paper PnL buying at observed D0 08:00 PT ask + 2c taker fee held to CLI settlement is ≥ +2.0c/contract with positive sign in both +ΔF and −ΔF subsamples; REJECT otherwise. Sample: n≥25 morning-screened revision events, forward panel only (the proposal's archived-panel claim was not verified — no KXHIGH panel exists in results/). Free (NWS keyless + prod ladder reads).
- **Catalyst:** Thanksgiving-week continental frontal wave (Nov 24–29) and early-December polar outbreaks (Dec 1–15) driving frequent |ΔF| ≥2°F overnight revisions.
- **Source:** S-064 (NWS forecast feed — PROPOSED today) for F_NWS + the METAR screen; Kalshi prod client for the ladders.
- **Result:** 2026-11-25 (day-8 — results/h100_nws_temp_lag.jsonl): 1 revision event — LAX ΔF +2°F (72→74°F), Δμ +1.4 (73.5→74.9), β +0.70, METAR screen PASS (KLAX morning max 62.6°F ≤ 72°F). Revision events 5 of 25; panel mean β 1.00 (n=5; was 1.08, n=4). Settlement residual lands tonight. Verdict Dec 17.
  2026-11-24 (day-7 — results/h100_nws_temp_lag.jsonl): no revision events (|ΔF| ≤ 1 everywhere: NYC 0, CHI −1, LAX 0, MIA −1). Mus: CHI 41.17, LAX 73.5, MIA 79.4, NYC null (modal B49.5 51/49). Revision events 4 of 25; panel mean β 1.08. Verdict Dec 17.
  2026-11-23 (day-6 — results/h100_nws_revision.jsonl): 4th revision event scored — NYC ΔF +2 (65→67), Δμ +6.19 (61.53→67.72), β +3.09; METAR screen PASS (KNYC morning max 65.0°F, 05:00–16:00Z ASOS hourly, ≤ F(D0)−2 = 65°F, exactly at boundary). Caveat: ΔF=+2 is the minimum event size and day-to-day warming (+5°F) dominates the revision, so the construction is noisy at small ΔF. CHI ΔF −1, LAX 0, MIA 0 — no events; CHI/MIA ladder mu null. Panel mean β 1.08 (n=4). Verdict Dec 17.
  2026-11-20 (day-3, FIRST REVISION-SCORING DAY — results/h100_nws_temp_lag.jsonl): THREE revision events — NYC ΔF +9°F (D−1 61 → D0 70), ladder μ 68.18°F (was 63.70), β +0.50; CHI ΔF +5°F (D−1 64 → D0 69), μ 68.96°F (was 66.17), β +0.56; MIA ΔF +3°F (D−1 80 → D0 83), μ 81.57°F (was 81.12), β +0.15; LAX ΔF −1°F (D−1 66 → D0 65), μ 66.58°F (was 65.92), no event. All three βs ≤0.75 (inside the 0.25–0.75 band, partial response); all three METAR screens PASS via IEM ASOS (morning max 00LST–08PT: KNYC 61.0°F ≤ 68, KMDW 60.0°F ≤ 67, KMIA 76.0°F ≤ 81 — no midnight-high truncation). Revision events scored: 3 of 25 needed. Note: the NWS observations API returned only recent obs (start param ignored) — the IEM asos.py endpoint worked for the screens. S-064 day-2 pull consumed. Window Nov 18–Dec 16, verdict Dec 17.
  2026-11-19 (day-2, first revision-scoring day — results/h100_nws_temp_lag.jsonl): NYC F_NWS 61°F (unchanged from Nov 18) → ΔF = 0.0°F, NO revision event (needs |ΔF| ≥2°F); ladder μ 63.70°F (was 62.81°F, +0.89°F on no forecast change — drift, not a revision response). Baselines stored for the other stations (no D−1 forecast yet): CHI F_NWS 64°F, μ 66.17°F; MIA F_NWS 80°F, μ 81.12°F; LAX F_NWS 66°F, μ 65.92°F. Level devs (μ − F_NWS, NOT scored — the test scores revision β only): NYC +2.70, CHI +2.17, MIA +1.12, LAX −0.08. Revision events scored: 0 of 25 needed. Window Nov 18–Dec 16, verdict Dec 17.
  2026-11-18 (day-1, baseline — results/h100_nws_temp_lag.jsonl): NWS NYC forecast high 61°F (OKX 33,42 7-day forecast); KXHIGHNY-26NOV18 ladder (6 rungs, settlement = max temp at NYC (CLINYC) per The Weather Company): modal rung 62–63 at 84c (bid 83/ask 85), 60–61 at 1.5c, 64–65 at 17.5c; tails one-sided at 1c ask; moment μ 62.81°F, σ 0.8°F (3 two-sided rungs). Level dev μ − F_NWS = +1.81°F, NOT scored (the test scores revision β, not the level gap; the gap may be a Weather Company vs NWS definition difference or staleness — the revision panel adjudicates). KNYC morning max 55.0°F at 10:51 ET — METAR screen passes (≤ 59°F). No ΔF scoreable today (no D−1 forecast stored — baseline day); revision scoring starts Nov 19. Window Nov 18–Dec 16, verdict Dec 17.
- **Verdict:** —
- **Note:** Proposed by: gemini-4-carbon (role-swap experiment, started 2026-11-17). Converges with S-064 (NWS feed), proposed independently by the worker the same run — the source and the hypothesis arrive together; S-064's trial day-1 pull IS this read. The Nov 18 level dev (+1.81°F, market above forecast) is a baseline observation only — do not cite it as a revision lag until the β panel scores.

---

## H-101 — Back-month drift independence: do Jan/Mar Fed legs move with Dec on quiet days? (Flash winner #1, 2026-11-19; validation-track)
- **Proposed:** 2026-11-19 (Flash triage winner #1, ranked 1st, 26/35) — "High diagnostic utility that immediately stress-tests M-05/H-071 assumptions on non-event days at zero capital and zero API cost". **Flash scores:** (a) 4, (b) 4, (c) 4, (d) 4, (e) 3, (f) 2, (g) 5.
- **Status:** TESTING (validation-track, hard window: Nov 19–Dec 3, 2026, verdict Dec 3, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXFEDDECISION-26DEC-H25 / 27JAN-H25 / 27MAR-H25 (direct prod reads)
- **Hypothesis:** On non-release (quiet) days, the Jan/Mar Fed legs move independently of the Dec leg — the term structure is flow noise, not a lag. If the back months drift on their own, M-05's Jan-beta test is measuring microstructure, not a repricing lag, and no forward-beta trade can be built on it.
- **Mechanism:** M-05 diagnostic. H-071's drift reads already show the pattern (Nov 18: Dec +3.0c, Jan −0.5c, Mar −2.5c; Nov 19: Dec −1.0c, Jan +1.0c, Mar 0.0c) — the back legs diverge from Dec on drift days as often as they follow. This test scores the pattern instead of anecdoting it.
- **Counterparty:** none (validation-track; determines whether H-071's beta is meaningful before any capital is allocated to a term-structure thesis).
- **Test:** Daily Nov 19–Dec 3, morning reads (same panel as H-071): record the day-over-day moves of Dec/Jan/Mar H25 mids. A day counts only if |Dec move| ≥1c (flat-Dec days are NULL — a 0c Dec move carries no sign). Quiet days only: exclude release days (Core PCE Nov 25, payrolls Dec 4 is outside the window; any unscheduled Fed speaker day is flagged, not excluded). Verdict bar: CONFIRM (flow noise) iff sign agreement of Jan-vs-Dec daily moves <50% over the scored quiet days; REJECT (term structure co-moves) iff ≥70%. Sample: 10 quiet days. Free (the H-071 panel already runs daily).
- **Catalyst:** daily quiet-day reads; the Nov 25 PCE print is the window's one release day (excluded).
- **Source:** the H-071 daily panel (results/h71_fed_term.jsonl) + this test's own file results/h101_term_drift.jsonl.
- **Result:** 2026-11-25 (day-7, EXCLUDED — results/h101_backmonth_drift.jsonl): release day (Core PCE) — excluded from the quiet-day panel by design. Scored quiet days stay 4 of 10. Verdict Dec 3.
  2026-11-24 (day-6, SCORED quiet day — results/h101_backmonth_drift.jsonl): Dec −1.0c (93.5→92.5), Jan −0.5c (55.0→54.5), Mar +2.5c (49.5→52.0). Jan agrees with Dec (4/4 Jan-agreement); Mar DISAGREES for the first time — the 'all agree' streak breaks on the Mar leg. Scored quiet days 4 of 10. Verdict Dec 3.
  2026-11-23 (day-5 — results/h101_backmonth_drift.jsonl): SCORED quiet day — Dec +4.0, Jan +6.5, Mar +2.5, all agree in sign. Scored quiet days: 3 of 10 (all agree). Verdict Dec 3.
  2026-11-20 (day-2, FIRST SCORED QUIET DAY — results/h101_term_drift.jsonl): Nov 19→20 (quiet, no release): Dec −1.0c (91.5 → 90.5), Jan −3.0c (61.5 → 58.5), Mar −11.0c (61.0 → 50.0, 6c spread, thin) — Jan AND Mar agree with Dec in sign. Scored quiet days: 1 of 10. Caveat: the Mar mid is a 6c-spread midpoint; Jan is the scored leg. The drift test's first scored day agrees with the H-071 CPI observation that the back legs move MORE than Dec, not less — the next quiet days decide whether that is the drift norm. Window Nov 19–Dec 2, verdict Dec 3.
  2026-11-19 (day-1, minutes-contaminated, NOT scored — results/h101_term_drift.jsonl): Nov 18 morning → Nov 19 morning: Dec −1.0c, Jan +1.0c (sign DISAGREEMENT), Mar 0.0c. EXCLUDED from the scored sample: the window contains the Nov 18 FOMC minutes (14:00 ET), so it is not a quiet day. Scored quiet days: 0 of 10; the first scored day is the Nov 19 → Nov 20 move, recorded Nov 20. Window Nov 19–Dec 3, verdict Dec 3.
- **Verdict:** —
- **Note:** Flash red-team flags carried as falsification pressure: on quiet days the front month absorbs short-dated liquidity rebalancing while the back months have wider natural bid-ask bounce, so 1c discrete ticks can mechanically register pseudo-independence — the |Dec move| ≥1c counting rule and the 10-day sample are the guards, and a confirm on mostly ±1c moves is weak evidence (state the move-size distribution in the verdict). If H-101 confirms, H-071's beta framing is reframed as flow noise and no term-structure thesis graduates on it; if it rejects, H-071's beta is meaningful and the minutes-beta slot (M-05) stays live.

---

## H-102 — ETH weekend IV crush: Deribit ETH ATM IV, Sat vs Fri baseline (Flash winner #2, 2026-11-19; validation-track)
- **Proposed:** 2026-11-19 (Flash triage winner #2, ranked 2nd, 21/35) — "Low-effort benchmark baseline test that directly pairs with live candidate H-099 to determine if ETH ladder weekend pricing is a Deribit pass-through artifact". **Flash scores:** (a) 3, (b) 2, (c) 4, (d) 3, (e) 2, (f) 2, (g) 5.
- **Status:** TESTING (validation-track, hard window: Nov 20–Nov 30, 2026, verdict Nov 30, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** Deribit ETH options, 27NOV26 expiry (S-055 chain; the expiry spans the Nov 21–22 weekend; the 20NOV26 expiry dies Fri and cannot supply the weekend leg)
- **Hypothesis:** Deribit ETH ATM IV crushes on Saturday vs the Friday baseline — the M-03 benchmark-side slot for ETH (H-086 tested BTC: weekend-1 crush Sat-only −16.66pp vs Mon, INCONCLUSIVE). If the ETH IV crushes, H-099's ladder-side weekend split may be a Deribit pass-through, not a Kalshi mispricing; if it does not, a ladder-side split is Kalshi's own pricing.
- **Mechanism:** M-03 (BTC weekend compression) benchmark side, ETH generalization. Weekend theta bleed / lower weekend realized volume is the candidate driver; the test is whether it shows up in the ETH options surface on the same expiry.
- **Counterparty:** none (validation-track; supplies the missing benchmark counterweight for H-099).
- **Test:** Fri Nov 20 baseline + Sat Nov 21 + Sun Nov 22 + Mon Nov 23, then the same for the Nov 28–29 weekend, all on the 27NOV26 expiry (28NOV26 expiry for the second weekend if listed — same-expiry rule: the baseline and the weekend days must share one expiry, the H-086 lesson). Metric: Sat ATM IV − Fri baseline ATM IV, in pp. Verdict bar: CONFIRM (crush exists) iff Sat IV ≥10pp below the Fri baseline on ≥1 of 2 weekends; REJECT iff <5pp below on both weekends. Sample: 2 weekends — anecdotal by design; the verdict must state the sample limit. Free (S-055 Deribit ETH chain, already pulled daily).
- **Catalyst:** weekends Nov 21–22 and Nov 28–29.
- **Source:** S-055 (Deribit ETH options chain) for the ATM IV; results/h102_eth_weekend_iv.jsonl.
- **Result:** 2026-11-25: nothing today — weekday; weekend 2 is Nov 28–29. Verdict Nov 30.
  2026-11-24: nothing today — weekend 2 is Nov 28–29. Weekend 1: NO crush (Sat +6.52pp, Sun −0.45pp vs Fri 68.43%). Verdict Nov 30.
  2026-11-23 (Mon follow-up — results/h102_eth_iv_crush.jsonl): 27NOV26 IV 60.47% vs Fri baseline 68.43% → −7.96pp. Weekend 1: NO crush on any day (Sat +6.52pp, Sun −0.45pp). Second weekend Nov 28–29 decides. Verdict Nov 30.
  2026-11-20 (Fri Nov 20 BASELINE — results/h102_eth_weekend_iv.jsonl): ETH index $1,626.82 (crash day, −7.4% overnight); 27NOV26 ATM IV **68.43%** at $1,650 (expiry spans the Nov 21–22 weekend) — the Fri baseline. (Index $1,634.63 at the IV extraction minutes after the read — same ATM strike either way.) The 20NOV26 ATM IV (68.92% Nov 19) is recorded for reference only — it expires Fri. Scored sample starts with Sat Nov 21. Weekends scored: 0 of 2. Window Nov 20–30, verdict Nov 30.
  2026-11-19 (day-0 reference, pre-weekend — results/h102_eth_weekend_iv.jsonl): ETH index $1,777.28; 27NOV26 ATM IV 57.84% at $1,800 strike (expiry spans the Nov 21–22 weekend). The 20NOV26 ATM IV (68.92%) is recorded for reference only — it expires Fri. Scored sample starts with the Fri Nov 20 baseline on the 27NOV26 expiry. Weekends scored: 0 of 2. Window Nov 20–30, verdict Nov 30.
- **Verdict:** —
- **Note:** Flash red-team flags carried as falsification pressure: N=2 weekends is an anecdotal check, not an empirical test — a single crash weekend (like BTC Nov 14–15, when IV spiked instead of crushing) flips the sign, so the verdict must name the regime of each weekend, not average them; weekend theta bleed may already be priced into the term structure, so a crush here is a benchmark fact, not a trade. H-086's lesson is built into the design: the Friday baseline is captured on the SAME expiry before the weekend, or the test is unscorable.

---

## H-103 — Low-temp revision lag: does the KXLOW* ladder lag NWS low revisions like the high-temp ladder lags highs? (Flash winner #1, 2026-11-20; validation-track, QUEUED)
- **Proposed:** 2026-11-20 (Flash triage winner #1, ranked 1st) — "Expands our highest-performing family (weather, 40% confirm rate) into the winter season via a clean, zero-risk validation track that avoids execution/fee traps". **Flash scores:** (a) 4, (b) 5, (c) 4, (d) 4, (e) 3, (f) 3, (g) 4.
- **Status:** QUEUED (validation-track; window opens when the first KXLOW* low-temp ladder lists; confirmation deadline Nov 27, 2026 — confirm a low ladder is listed and the NWS low baseline is captured; test window Nov 21–Dec 17, 2026, verdict Dec 18, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXLOWNYC / KXLOWCHI / KXLOWMIA / KXLOWLAX (lowest-temperature daily ladders); NWS 7-day forecast lows (S-066)
- **Hypothesis:** The low-temp ladders lag NWS forecast-low revisions the way the high-temp ladders lag NWS high revisions (H-100: first revision day beta 0.50/0.56/0.15 — the ladder moves only ~50% of the revision on the day). If the low ladders also lag, the revision lag is a weather-family mechanism, not a high-temp quirk; if they track, the lag is high-temp-specific.
- **Mechanism:** M-06 low-temp generalization slot (S-066). Winter lows move fast in December polar outbreaks, so the catalyst is live. The low ladders resolve off nocturnal minimums, which carry higher forecast variance (radiational cooling, cloud-cover shifts) — the test must separate maker lag from a Bayesian discount for NWS forecast error (Flash's red-team flag: makers may shade low forecasts because raw NWS grids over/under-predict boundary-layer inversions by 2–4F).
- **Counterparty:** none (validation-track). **Why-it-survives:** the same reason H-100's does (nobody wires NWS revisions into a Kalshi temp screen), on the cold side where December produces the largest overnight revisions. **Economics:** n/a validation-track; a confirm justifies a low-temp trade-track follow-up (the P5 residual-convergence construction on lows).
- **Test:** On each NWS low revision >=2F at any of the 4 stations: record the forecast low (F_NWS, api.weather.gov 7-day forecast, same gridpoints as S-064: NYC OKX/34,45; CHI LOT/72,69; MIA MFL/106,51; LAX LOX/148,41) and the low ladder's fitted mu (same orderbook-verified fit as H-100, two-sided rungs only). Metric: beta = Δμ_Kalshi / ΔF_NWS. Verdict bar: CONFIRM if the low-temp beta panel mean is 0.25–0.75 on >=5 revision events (the same partial-response band as H-100); REJECT if beta >=0.9 or <=0.1. Sample: 5+ revision events. Free (S-066 NWS + Kalshi ladders).
- **Catalyst:** the next NWS low revision >=2F at any station (CHI Sunday-night low 34F is already a cold-snap candidate).
- **Source:** S-066 (NWS forecast lows) for the forecast; Kalshi prod client for the low ladders; results/h103_low_temp_lag.jsonl.
- **Result:** 2026-11-24 (day-5 listing check — results/h103_low_temp.jsonl): KXLOW* SERIES exist for all 4 stations in the fresh index but NO events listed for any — still QUEUED. New signal: a low-temp ladder IS listed for Trenton (KXLOWTTTN-26NOV25) — the series is activating, other cities first. Confirmation deadline Nov 27.
  2026-11-23 (day-4 — results/h103_low_temp.jsonl): still no low-temp ladder listed — market_find.py "KXLOWNYC-26NOV23" NOT FOUND in the fresh index (built 2026-11-23T15:56:51Z, 174,105 markets, 1.1h old). Confirmation deadline Nov 27; if none by then, move to BLOCKED with kill date Nov 30 or INCONCLUSIVE.
  2026-11-20 (day-1, SERIES VERIFIED, NO LADDER LISTED — results/s66_nws_low.jsonl): the KXLOW* series exist (KXLOWNYC/KXLOWCHI/KXLOWMIA/KXLOWLAX, "Lowest temperature in ..."), BUT no low-temp ladder is currently listed — market_find.py NOT FOUND for KXLOWNYC-26NOV20 and KXLOWNYC-26NOV, the /markets series_ticker probe returns 0 (the known-broken probe class), direct /events/KXLOWNYC-26NOV20 and -26NOV21 both 404, and zero Kalshi "Lowest temperature" markets exist in the fresh index (206,338 mkts) — the 393 matches are all PMUS. (The bare KXLOW prefix collides with Lowe's KPI — KXLOW is the Lowe's series, not temperature.) NWS forecast lows pulled for the baseline (S-066 day-1): NYC tonight 45F (Sat 49, Sun 56), CHI tonight 50F (Sat 53, Sun 34 — a cold snap Sunday night), MIA tonight 70F (Sat 70, Sun 69), LAX tonight 47F (Sat 49, Sun 53). The 7-day highs match the H-100 D0 values (NYC 70, CHI 69, MIA 83, LAX 65) — cross-check passes. Status QUEUED until the first low ladder lists; confirmation deadline Nov 27 (if no low ladder lists by Nov 27, move to BLOCKED with kill date Nov 30 or INCONCLUSIVE). Window Nov 21–Dec 17, verdict Dec 18.
- **Verdict:** —
- **Note:** Flash red-team flags carried as falsification pressure: high-temp and low-temp microstructure are not symmetric — low-temp markets resolve off nocturnal minimums with higher forecast variance, so a beta <1.0 may be a Bayesian discount for NWS forecast error, not maker inattention; the test must record the NWS forecast error against actuals alongside the beta (the H-046 construction) so a low beta can be adjudicated as lag vs discount. The S-066 trial starts with this entry (day-1 pull landed today).

---

## H-104 — Mar H25 crash-day beta: does the back leg's crash-day collapse mean-revert (spread artifact) or persist (repricing)? (Flash winner #2, 2026-11-20; validation-track)
- **Proposed:** 2026-11-20 (Flash triage winner #2, ranked 2nd) — "Formally resolves whether wild risk-off back-month Fed moves are exploitable term-structure anomalies or untradeable midpoint noise on wide spreads". **Flash scores:** (a) 3, (b) 4, (c) 4, (d) 3, (e) 1, (f) 1, (g) 2.
- **Status:** TESTING (validation-track, hard window: Nov 20–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXFEDDECISION-27MAR-H25 / KXFEDDECISION-26DEC-H25 (Mar vs Dec hike legs)
- **Hypothesis:** On risk-off days the Mar H25 leg moves far more than the Dec leg — today (BTC −5.15%, no Fed news) Mar fell −11.0c while Dec fell −1.0c and Jan −3.0c. Either the back months genuinely reprice 3–11x the front on risk-off days (a term-structure repricing the H-101 drift test excludes, because it scores quiet days only), or the Mar move is spread noise on a 6c-spread leg (bid 47/ask 53 — the mid is a 6c-spread midpoint, and a single 5-lot retail panic sell or maker quote pull can shift it). Score the move on the bid and the ask separately, and score whether it mean-reverts within 2 days.
- **Mechanism:** M-05 (Fed term structure), crash-day regime. The H-101 carve-out (quiet days only) and H-098 (payrolls print only) leave the crash-day regime untested. **Counterparty:** none (validation-track). **Why-it-survives:** adjudicates whether the back months' crash-day moves are signal or spread artifact — the question H-101 cannot answer and H-098 cannot answer. **Economics:** n/a validation-track; a confirm (spread artifact) kills any crash-day Mar fade before capital; a reject (real repricing) justifies one.
- **Test:** On each risk-off day (BTC −3%+ overnight or SPX −2%+), record the Mar and Dec H25 bid/ask (prod client, morning read) and the 2-day-later levels. Metric: the Mar move vs the Dec move, scored on the bid and the ask separately (not just the mid). Verdict bar: CONFIRM (spread artifact) if the Mar move mean-reverts >=80% within 2 days on >=2 of 3 crash days; REJECT (real repricing) if it persists (>=50% of the move still there after 2 days) on >=2 of 3. Sample: 3 crash days. Free (Kalshi prod reads; the H-071 panel already runs daily).
- **Catalyst:** the next risk-off day within 14 days (today is crash day 1).
- **Source:** Kalshi prod client for the Mar/Dec legs; results/h104_mar_crash_beta.jsonl.
- **Result:** 2026-11-25 (NULL — results/h104_mar_crash_beta.jsonl): not a crash day (BTC −1.94% overnight), no Fed news. Nov 24 crash day 2 scored (Mar +2.5c while Dec −1.0c). Verdict Dec 5.
  2026-11-24 (day-5, CRASH DAY 2 of 3 — results/h104_mar_crash_beta.jsonl): BTC −4.25% overnight, no Fed news. Mar 52.0c (bid 50/ask 54, 4c spread) vs Dec 92.5c (92/93): Mar +2.5c while Dec −1.0c — the back leg moved OPPOSITE to the front on a risk-off day; the day-1 collapse pattern (Mar −11.0c vs Dec −1.0c) did NOT repeat. Reversion window for day 2 closes Nov 26. Crash days 2 of 3. Verdict Dec 5.
  2026-11-23 (day-4 — results/h104_mar_beta.jsonl): NULL, no crash day. Reversion window for crash day 1 closed Nov 22 at 0% reverted (REJECT direction); today's Mar +2.5c is drift, not a scored reversion. Crash days scored: 1 of 3. Verdict Dec 5.
  2026-11-20 (day-1, CRASH DAY 1 of 3 — results/h104_mar_crash_beta.jsonl): BTC −5.15% overnight, no Fed news. Mar H25 fell −11.0c (61.0 → 50.0) vs Dec −1.0c (91.5 → 90.5) and Jan −3.0c (61.5 → 58.5) — the back leg moved 11x the front on a risk-off day. Mar spread 6c (bid 47/ask 53), Dec spread 1c (bid 90/ask 91). CAVEAT: the Nov 19 Mar bid/ask was NOT captured (the h71 panel stores mids only), so crash day 1 scores on the mid move; the bid/ask split scores from the Nov 20 baseline (Mar bid 47/ask 53) forward. Reversion check: the Nov 21–22 reads decide whether the −11.0c persists or mean-reverts. Crash days scored: 1 of 3. Window Nov 20–Dec 4, verdict Dec 5.
- **Verdict:** —
- **Note:** Flash red-team flags carried as falsification pressure: on a violent crash day Fed-fund market makers simply widen quotes on wide back-month markets — an 11c move on a 6c spread is likely a single retail panic sell or maker quote pull, not an institutional macro repricing; SOFR/ZQ barely moved, and the Mar leg has zero structural volume to support a trade. Even if the test confirms a real repricing, crossing a 6c spread eliminates any exploitable alpha — the test's value is diagnostic (sanitizing the back-month data), not a trade.

---

## H-105 — Overnight NWS forecast-whiplash sigma inelasticity: the modal 2°F bracket's hit rate on unstable vs calm days (Carbon proposal #1, 2026-11-20; trade-track)
- **Proposed:** 2026-11-20 (gemini-4-carbon, role-swap experiment, started 2026-11-17). **Worker red-team scores:** (a) 3, (b) 4, (c) 4, (d) 4, (e) 3, (f) 3, (g) 3. Hard gates pass (falsifiability 4, novelty 4, viability 3, no fatal flaw). **Carbon's response was TRUNCATED** — it ends mid-sentence at the verdict bar and Hypothesis 2 never arrived (see gemini_logs/2026-11-20_gemini-proposals.md); the verdict bar below was completed by the worker from the proposal's own stated hit-rate numbers, and the entry records the repairs.
- **Status:** TESTING (trade-track, hard window: Nov 21–Dec 17, 2026, verdict Dec 18, 2026; owner hypothesis job)
- **Market(s):** KXHIGH* daily high-temp ladders (NYC/CHI/MIA/LAX — the 4 tracked stations); NWS 7-day forecasts (S-064)
- **Hypothesis:** On mornings after a large overnight NWS high-temperature revision (|ΔF_D-1→D0| ≥3°F — a baroclinic frontal passage, cloud-clearing, or precipitation-onset uncertainty), the true same-day forecast RMSE roughly doubles (~2.7–3.5°F vs ~1.4–1.7°F on calm |ΔF| ≤1°F days), so the hit probability on any 2°F bracket drops to ~22–28%. But the Kalshi KXHIGH* makers re-center (or partially re-center) around F_D0 while keeping the modal bracket's dispersion (σ) at calm-day levels — they price the modal 2°F bracket at calm-day probabilities (YES 38–46c, NO 54–62c). The NO is underpriced by ~10–16c on unstable days — long gamma in both warm-bust and cold-bust directions. This is a SECOND-moment (σ) test, distinct from H-100's first-moment lag (β) and from H-079's width-vs-model-average test (REJECTED — the width tracks the model-average σ).
- **Mechanism:** Ensemble spread-skill: a large overnight NWS revision flags an active baroclinic boundary on which conditional same-day forecast RMSE doubles. Retail weather traders and template quoting bots treat the morning NWS integer high as a sufficient statistic with near-constant bracket dispersion. No liquid institutional weather-options surface exists from which bots can copy city-day implied temperature volatility (unlike KXBTC/Deribit or KXFED/ZQ). **Counterparty:** retail "forecast-pin" buyers who anchor on the single NWS point integer ("NWS says 46°F, buy the 45–46° bucket at 42c") and heuristic market-making scripts applying a static Gaussian template width around F_D0 without conditioning σ on run-to-run NWP instability. **Why-it-survives:** no weather-options hedge venue; the pre-heating window (informed ASOS/METAR snipers enter only in the afternoon once live temperatures near the peak, so the 08:30–09:30 ET pricing rests on retail orders and simple NWP bots — asserted, not evidenced, see Note); small per-bracket depth ($500–$2,000) deters institutional meteorological desks.
- **Economics:** typical qualifying quote: modal 2°F bracket YES 41c/44c (3c spread) → NO 56c/59c (57.5c mid; actionable NO ask = 59c). Entry taker fee = ceil(0.07×10×0.59×0.41) = 17c on a 10-lot (1.7c/contract); held to midnight LST NWS Daily Climate Report settlement → 0c exit spread and 0c exit fee. CORRECTION (worker): the proposal's +11.1–11.4c net edge is vs the MID (57.5c); vs the executable ask (59c) the gross edge is +13.1c (fair NO 72.1c at σ_realized 2.8°F) and the net is ~+10c/contract after the 1.5c half-spread + 1.7c taker fee — still meaty. At the probationary cap (~10 NO contracts at $0.59 = $5.90 max loss) that's ~$1.00 EV per ticket, ~$20 over 20 qualifying city-days. Even at σ_realized 2.4°F (fair NO 67.4c) the net is ~+5c/contract vs the ask.
- **Trade shape:** On any tracked KXHIGH* city-day where |F_NWS(D0) − F_NWS(D−1)| ≥3°F, select that ladder's single highest-midprice interior 2°F bracket at the morning poll; if YES bid ≥36c (NO ask ≤64c) and bracket spread ≤5c, BUY NO at the ask and hold to CLI settlement. Size ~10 contracts at the probationary cap; route marketable via CA egress.
- **Test:** Daily Nov 21–Dec 17: for each city-day, record the NWS revision |ΔF| (D−1 afternoon vs D0 morning), the modal bracket's quoted price (YES bid / NO ask) at the morning poll, and the realized hit (whether the actual high fell in the bracket, from the NWS Daily Climate Report). Metric: the realized hit rate on qualifying unstable days (|ΔF| ≥3°F, NO ask ≤64c gate met) vs calm days (|ΔF| ≤1°F). Verdict bar (COMPLETED BY THE WORKER from the proposal's stated hit rates — unstable ~22–28%, calm 38–46% YES): CONFIRM if the mean realized hit rate on qualifying unstable days is ≤30% AND ≥8pp below the calm-day hit rate, on ≥20 qualifying days; REJECT if the unstable-day hit rate is ≥38% (no different from calm) on ≥20 qualifying days. Sample: N≥20 qualifying unstable city-days within N≥80 total scored city-days (comparing unstable vs calm days across the 4 tracked stations, including already-collected Nov rows). Free (Kalshi + S-064 NWS).
- **Catalyst:** late-November to mid-December autumn-winter jet-stream transition (Nov 21–Dec 17), when baroclinic cold fronts sweep the tracked cities every 3–5 days.
- **Source:** S-064 (NWS forecasts) for F_NWS; Kalshi prod client for the KXHIGH* ladders; results/h105_whiplash_sigma.jsonl.
- **Result:** 2026-11-25 (day-5 — results/h105_whiplash_sigma.jsonl): morning cron (05:44 PT): 3/4 stations scored, 0 qualifying (max |ΔF| = 2°F); NYC error "mode censored in tail (tail mid 81.5c ≥ modal 15.5c)". Station ΔF: NYC −1, CHI 0, LAX +2, MIA −1. Cumulative qualifying 1 of 20, city-days 12 of 80. Verdict Dec 18.
  2026-11-24 (day-4 — results/h105_whiplash_sigma.jsonl): 0 qualifying unstable days (max |ΔF| = 1°F); cumulative qualifying 1 of 20, city-days 12 of 80. Morning cron (05:44 PT): NYC ΔF 0 (49→49), CHI −1, LAX 0, MIA −1; modal brackets NYC B49.5 51/49, CHI B40.5 59/41, LAX B74.5 46/54, MIA B79.5 44/56. Verdict Dec 18.
  2026-11-23 (day-3 — results/h105_whiplash.jsonl): 0 qualifying unstable days today; cumulative qualifying days 1 of 20 (Nov 21 NYC settled a HIT: actual high 65.0°F in the 64–65°F modal bracket, NO ask 21c); city-days 8 of 80. Morning cron (05:44 PT, run morning-0544): NYC ΔF +2, CHI −1, LAX 0, MIA 0; mus NYC 67.72, LAX 68.36, CHI/MIA null. Verdict Dec 18.
  2026-11-20 (day-0, qualifying-day identification — results/h105_whiplash_sigma.jsonl): THREE qualifying unstable city-days identified from the H-100 day-3 read (all |ΔF| ≥3°F: NYC +9°F, CHI +5°F, MIA +3°F; LAX −1°F does not qualify). ZERO scored: the H-100 rows store the fitted mu/sigma, not the modal bracket's quoted price (YES bid / NO ask) — the test scores the MARKET price of the modal 2°F bracket at the morning poll, and that capture starts with tomorrow's morning read. The modal bracket price is not reconstructible from mu/sigma (that would be the model-implied price, not the market quote). Qualifying days scored: 0 of 20 needed; total city-days scored: 0 of 80. Window Nov 21–Dec 17, verdict Dec 18.
- **Verdict:** —
- **Note:** Worker red-team flags carried as falsification pressure: (1) H-079 is direct counter-evidence — the ladder's width TRACKS the model-average σ (panel mean diff +0.286°F), so σ does respond to model uncertainty; the proposal's premise needs the NWS run-to-run revision |ΔF| to be a different instability measure from the model spread, and the test adjudicates exactly that — if the modal bracket's hit rate is the same on unstable and calm days, the premise dies. (2) SCOPE CORRECTION: Carbon listed CHI/NYC/DEN/AUS/PHI — DEN/AUS/PHI are NOT in our collected data; the entry scopes to the 4 tracked stations (NYC/CHI/MIA/LAX). (3) ENTRY-WINDOW CAVEAT: the proposal's 08:30–09:30 ET entry poll is BEFORE this job's ~11:00 ET morning read — the test scores hit rates from the morning poll (validation), but the trade leg as written cannot be entered on this job's cadence; a future thesis needs an earlier read owner. (4) The "pre-heating window" claim (snipers enter only in the afternoon) is asserted without evidence — the test does not depend on it. (5) Carbon's Hypothesis 2 never arrived (truncated response) — recorded as a miss in the final report; the step-3a winners (H-103/H-104) still stand.

---

## H-106 — T-017 basis-risk test: ladder sigma vs Deribit 08:00 UTC expiry IV vs 17:00 ET close IV (Flash winner #1, 2026-11-21; validation-track)
- **Proposed:** 2026-11-21 (Flash triage winner #1, ranked 1st) — "Directly resolves a documented, standing Argon blocker on an existing thesis using currently active data feeds". **Flash scores:** (a) 4, (b) 5, (c) 4, (d) 4, (e) 3, (f) 3, (g) 4.
- **Status:** CONFIRMED 2026-11-25 (validation-track; verdict Nov 25, 2026 — a day early, bar arithmetically locked at 5 closes; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXBTCD daily-close ladder; Deribit BTC options (S-041 chain)
- **Hypothesis:** T-017 sits DRAFT on an Argon EXIT whose one substantive reason stands: Deribit's 08:00 UTC expiry vs the Kalshi 17:00 ET close is a genuine basis risk, and binary payoff capping can justify a lower apparent sigma on Kalshi. The H-072 construction time-scales Deribit IV to the remaining horizon to the 17:00 ET close. Scoring the SAME ladder sigma against BOTH benchmarks (time-scaled to the close vs to the 08:00 UTC expiry) measures whether the benchmark choice dominates the signal — if it does, any T-017 edge sized off the close-scaled dev is fragile to the horizon assumption.
- **Mechanism:** M-03 (BTC vol gap). The 9-hour gap across peak US cash-session hours is structural jump-risk exposure, not a tradeable spread — the test adjudicates whether the measurement survives the horizon choice, not whether the market misprices vol.
- **Counterparty:** none (validation-track; unblocks or kills T-017's arming). **Why-it-survives:** the basis question is the single named blocker on the lab's only graduated vol thesis; answering it in writing is the documented precondition for arming.
- **Economics:** n/a validation-track; a confirm (basis dominates the measurement) keeps T-017 DRAFT until the horizon assumption is validated; a reject (benchmark choice immaterial) removes the Argon EXIT's substantive leg, leaving only the truncation artifact (Vinny's call to re-run).
- **Test:** Daily Nov 21–28, btc_daily_read.py panel: compute the ladder's fitted sigma dev under (a) the close-scaled benchmark (Deribit IV time-scaled to the 17:00 ET close — the H-072 construction) and (b) the expiry-scaled benchmark (same IV time-scaled to the 08:00 UTC expiry). Metric: |dev_a − dev_b| in pp. Verdict bar: CONFIRM (basis dominates the measurement) if the mean |dev_a − dev_b| ≥10pp over ≥5 closes; REJECT (benchmark choice immaterial) if <5pp. Sample: 5–6 closes. Free (Kalshi + S-041 Deribit).
- **Catalyst:** daily BTC closes Nov 21–28 (incl. the Nov 21–22 crash-weekend closes).
- **Source:** S-041 (Deribit BTC chain) for the IV; btc_daily_read.py for the ladder fit; results/h106_basis_risk.jsonl.
- **Result:** 2026-11-25 (day-5 — results/h106_basis_risk.jsonl): dev_a (close-scaled) +7.1%; dev_b (expiry-scaled, 15.089h to 08:00 UTC expiry) −37.8%; gap 44.9pp. Panel 44.0, 33.1, 46.0, 44.3, 44.9 (mean 42.5pp, 5 closes) — CONFIRM bar (mean ≥10pp over ≥5 closes) met; verdict given a day early (H-093 precedent). Verdict: CONFIRMED (see below).
  2026-11-24 (day-4 — results/h106_basis_risk.jsonl): dev_a (close-scaled) +7.1%; dev_b (expiry-scaled) −37.2%; gap 44.3pp. Panel 44.0, 33.1, 46.0, 44.3 (mean 41.9pp). Closes 4 of 5. Verdict Nov 29.
  2026-11-23 (day-3 — results/h106_basis_risk.jsonl): gap 46.0pp (44.0, 33.1, 46.0; mean 41.0pp). Closes scored: 3 of 5. Design caveat stands: verdict weighs gap stability + digital-payoff-capping caveat. Verdict Nov 29.
- **Verdict:** CONFIRMED 2026-11-25 — the benchmark choice dominates the measurement: mean gap 42.5pp (min 33.1pp) over 5 closes, vs the ≥10pp confirm bar. The Deribit 08:00 UTC expiry vs the Kalshi 17:00 ET close is a real basis risk, not a rounding choice: any T-017 edge sized off the close-scaled dev is fragile to the horizon assumption. Consequence: T-017 stays DRAFT. Design caveat stands (digital-payoff capping / sqrt-T variance assumption) — the confirm is of the measurement's fragility, not of a trade.
- **Note:** Flash red-team flags carried as falsification pressure: bounded binary options do not share Black-76 Greeks (digital pin risk and strike-delta collapse invalidate naive sigma mapping) — the sigma comparison is a measurement convention, not a Greeks identity; variance is assumed to accrue linearly (sqrt-T) in both benchmarks, which a crash weekend violates (front-loaded variance) — the Nov 21–22 closes are the stress case for that assumption.

---

## H-107 — BTC crash-weekend sigma split (Flash winner #2, 2026-11-21; validation-track)
- **Proposed:** 2026-11-21 (Flash triage winner #2, ranked 2nd) — "Live immediately, zero incremental harness build, cleanly gates crash regimes out of calendar-spread strategies". **Flash scores:** (a) 3, (b) 4, (c) 4, (d) 4, (e) 3, (f) 3, (g) 4.
- **Status:** INCONCLUSIVE (2026-11-24)
- **Market(s):** KXBTCD daily-close ladder; Deribit BTC options (S-041 chain)
- **Hypothesis:** H-072/H-078 tested the weekend split on CALM weekends (weekend dev −35.6%/−39.5% vs weekday ~3.7%). This weekend is a CRASH weekend (BTC −5.15% Fri, index ~$60k, Deribit ATM IV 63% and rising; ETH IV +6.52pp vs Fri — no crush, H-102). Either the weekend compression survives the crash (a calendar effect) or the crash regime dominates (H-074's ~1.4x over-response). A panel mixing calm and crash weekends averages two regimes — the split must be scored by regime (the H-078 lesson).
- **Mechanism:** M-03 (BTC weekend compression), crash regime. In a selloff, implied vol spikes and the ladder's sigma should expand or resist weekend decay — standard vol skew and jump pricing, not necessarily an inefficiency; the test classifies the regime, it does not assume a mispricing.
- **Counterparty:** none (validation-track). **Why-it-survives:** the Nov 21–22 weekend is live NOW and is the first crash weekend in the panel; the adjacent weekday reads bracket it cleanly.
- **Economics:** n/a validation-track; a confirm (compression survives) keeps the weekend-split trade alive for calm weekends; a reject (expansion dominates) names the crash weekend as a third regime and gates the split trade on calm-weekend filters.
- **Test:** BTC daily closes Sat Nov 21 + Sun Nov 22 (crash weekend) vs adjacent weekday sigma devs (Mon Nov 23; Fri Nov 20 is NULL — no btc_daily_read.py run since Nov 13, panel stale). Metric: weekend mean sigma dev − adjacent weekday devs, in pp (the H-072 construction, Deribit IV time-scaled to the remaining horizon). Verdict bar: CONFIRM (compression is a calendar effect) if the weekend mean sigma dev is ≥20pp more compressed than the adjacent weekday devs; REJECT if the weekend dev is ≥+20% (expansion) or within ±10% of the weekday devs. Sample: 2 weekend closes + 1–2 weekday reads — anecdotal by design; the verdict must state the sample limit (the H-102 rule). Free (Kalshi + S-041 Deribit).
- **Catalyst:** BTC daily closes Sat Nov 21 + Sun Nov 22, 17:00 ET.
- **Source:** S-041 (Deribit BTC chain); btc_daily_read.py for the ladder fit; results/h107_crash_weekend.jsonl.
- **Result:** 2026-11-24 (VERDICT — results/h107_crash_weekend.jsonl): panel complete — weekend mean −10.5% (Sat +0.5%, Sun −21.5%) vs Mon +9.3% → diff −19.8pp, 0.2pp inside the −20pp CONFIRM bar and outside the ±10pp REJECT band — neither bar met. The margin is smaller than the Deribit re-pull noise (±0.25pp IV ≈ ±0.4pp dev), and the 22/23NOV26 expiries have left the chain, so the IVs cannot be re-pulled to resolve it. Saturday tracked (+0.5%), Sunday compressed (−21.5%) — no clean calendar effect on a crash weekend. Sample: 2 weekend closes + 1 weekday read, anecdotal by design.
  2026-11-23 (Mon weekday read — results/h107_crash_weekend.jsonl): BTC daily dev +9.3%; weekend mean −10.5% vs Mon +9.3% → diff −19.8pp, 0.2pp inside the −20pp CONFIRM bar — within the Deribit re-pull noise (±0.25pp of IV flips the call). Panel complete; tomorrow's run must adjudicate the 0.2pp margin honestly (INCONCLUSIVE on the margin is the honest call if the re-pull noise cannot be resolved). Verdict Nov 24.
- **Verdict:** INCONCLUSIVE (2026-11-24) — weekend-vs-weekday diff −19.8pp, 0.2pp inside the −20pp CONFIRM bar and outside the ±10pp REJECT band; neither bar met. The margin is below Deribit re-pull noise and the expiries have left the chain, so it cannot be resolved. Saturday tracked, Sunday compressed — no clean calendar effect on a crash weekend; n=3 reads, anecdotal by design.
- **Note:** Flash red-team flags carried as falsification pressure: demanding a calendar decay effect during high-gamma liquidations may reflect an incomplete options model, not a market dislocation — if the weekend dev prints expansion, the test rejects the calendar effect for crash weekends rather than salvaging it with a regime exception; the Nov 22 close + Mon Nov 23 weekday read decide it.
## H-108 — 5-day ladder basis-risk control: is H-106's gap a horizon artifact? (Flash winner #1, 2026-11-22; validation-track)
- **Proposed:** 2026-11-22
- **Status:** TESTING — window Nov 23–27, verdict Nov 27
- **Market(s):** KXBTCD-26NOV2717 (5-day BTC ladder), KXETHD-26NOV2717 (5-day ETH ladder); Deribit 27NOV26 ATM IV (BTC + ETH)
- **Hypothesis:** H-106's 33.1pp close-vs-expiry gap is a horizon artifact, not real basis risk: on the 5-day ladder, where the close (125.03h) and the Deribit expiry (~110.5h) are nearly the same horizon (ratio ~0.94x, not 1.73x), the gap collapses to ≤5pp.
- **Mechanism:** the gap is the sqrt(T) scaling of a fixed horizon mismatch. On the daily ladder the close is 5.03h away and the expiry 15.03h away, so the expiry-scaled benchmark is 1.73x the close-scaled one by construction. On the 5-day ladder the two horizons nearly coincide, so the scaling nearly cancels — if the gap survives there, it is real basis risk; if it collapses, it was the horizon.
- **Test:** compute dev_close (sigma vs the close-scaled Deribit move) and dev_expiry (sigma vs the expiry-scaled Deribit move) for the 5-day BTC + ETH ladders on each close Nov 23–27 (5 closes). Verdict bar: mean |gap| ≤ 5pp → HORIZON-DRIVEN (H-106's gap is an artifact; REJECT basis risk as a tradeable dislocation). Mean |gap| ≥ 20pp → REAL BASIS RISK (CONFIRM — the gap survives a ~1.0x horizon ratio). Between 5pp and 20pp → INCONCLUSIVE. Sample size: 5 closes × 2 assets (10 gap observations).
- **Counterparty:** n/a (validation-track — adjudicates H-106).
- **Why-it-survives:** n/a.
- **Economics:** n/a — this decides whether H-106's gap is tradable at all; it protects book capital from being deployed on a mathematical artifact.
- **Trade shape:** n/a (validation-track).
- **Catalyst:** the 5-day ladder closes Nov 27; H-106 verdict Nov 29.
- **Source:** H-093/H-099 reads (already collected daily — zero marginal data cost).
- **Result:** 2026-11-24 (day-3 control read — results/h108_5day_basis_control.jsonl): BTC gap −11.2pp (dev_close +5.8%, dev_expiry +17.0%), ETH gap −10.5pp (dev_close −0.5%, dev_expiry +10.0%). Panel mean |gap| 8.38pp over 6 obs — still between the ≤5pp horizon-driven bar and the ≥20pp real-basis bar. Control closes 3 of 5. Verdict Nov 27.
  2026-11-23 (day-2 control reads — results/h108_5day_control.jsonl): BTC gap −8.0pp, ETH gap −7.8pp (vs the daily ladder's 46.0pp). Mean |gap| 7.15pp over 4 observations — between the ≤5pp horizon-driven bar and the ≥20pp real-basis bar. Control closes: 2 of 5. Verdict Nov 27.
- **Verdict:** —

## H-109 — Dec-leg payrolls response: does M-01 extend to the front leg? (Flash winner #2, 2026-11-22; validation-track)
- **Proposed:** 2026-11-22
- **Status:** TESTING — window Nov 23–Dec 5, verdict Dec 5
- **Market(s):** KXFEDDECISION-26DEC-H25, KXFEDDECISION-27JAN-H25, KXFEDDECISION-27MAR-H25; ZQ strip (S-047 fallback)
- **Hypothesis:** the print-response mechanism (M-01) extends to the FRONT (Dec) leg on jobs/other data prints — or the Dec leg is pinned near-decided (89.5c) and does not respond, which bounds M-01's scope to the back legs. The Dec leg's print-window move is within 2c of the ZQ-implied move.
- **Mechanism:** M-01 untested slot (jobs/other data prints → Dec leg). H-070 confirmed M-01 on the Dec leg for CPI (81% of the futures move) and H-082 tested PPI; no test has scored a JOBS print on the FRONT leg, where the near-certain outcome (89.5c) caps the response. If the front leg doesn't move on payrolls, the mechanism is delta-limited at the boundary, not broken.
- **Test:** score the Dec H25 leg's print-window move on the Nov 25 Oct Core PCE print and the Dec 4 payrolls print against the ZQ-implied move (same construction as H-070/H-082). Verdict bar: Dec leg within 2c of the ZQ-implied move on BOTH prints AND Jan/Mar consistent in sign → CONFIRM (M-01 extends to the front leg). Dec leg moves <1c on both prints while ZQ moves ≥3c → REJECT (front leg pinned; M-01 bounded to back legs). Anything else → INCONCLUSIVE. Sample size: 2 prints.
- **Counterparty:** n/a (validation-track — adjudicates H-090, the payrolls Dec 4 → Mar H25 trade, QUEUED).
- **Why-it-survives:** n/a.
- **Economics:** n/a — this calibrates H-090's design before its Dec 4 execution; it is risk control, not a trade.
- **Trade shape:** n/a (validation-track).
- **Catalyst:** Oct Core PCE Nov 25; payrolls Dec 4.
- **Source:** S-047 (ZQ fallback strip), S-049 (survey consensus for the prints).
- **Result:** 2026-11-24 (pre-print levels — results/h109_dec_leg_print_response.jsonl): Dec 92.5c vs FRESH Nov 23 ZQ hike 96.3% (was 93.5c vs stale 88.6%). First scored print: Oct Core PCE Nov 25. Verdict Dec 5.
  2026-11-23 (pre-print levels — results/h109_dec_pce.jsonl): Dec 93.5c vs ZQ 88.6% (stale Nov 20). First scored print: Oct Core PCE Nov 25; second: payrolls Dec 4. Dec leg near-decided so its response is capped and may be zero. Verdict Dec 5.
- **Verdict:** —

## H-110 — BTC daily ladder vol-beta lag on clean IV-rise days (Gemini proposal #2, 2026-11-22, REVISED; validation-track)
- **Proposed:** 2026-11-22 (Proposed by: gemini-4-neon (role-swap experiment, started 2026-11-17); revised once on the worker's repair list — window capped at Dec 6, sample rescaled to n ≥ 5)
- **Status:** TESTING — window Nov 23–Dec 6, verdict Dec 6
- **Market(s):** KXBTCD daily ladder (5:00 PM EST expiry); Deribit BTC 1D ATM IV; KXETHD daily ladder (robustness panel)
- **Hypothesis:** on clean IV-RISE sessions (Deribit 24h IV expands ≥ +2.0 vol pts or ≥ +4% relative while spot stays calm, |ΔBTC spot| < 2.5%), the Kalshi BTC daily ladder under-reacts (R_rise = Δσ_Kalshi / Δσ_Deribit < 0.70), leaving 1.0–1.5σ OTM wing YES strikes (12c–25c) temporarily underpriced vs Deribit-implied digital fair value.
- **Mechanism:** H-089 measures the ladder's repricing on clean sessions but its gate only covers IV falls. The symmetric opposite regime — clean IV rises — tests whether the lag is two-sided sticky quoting or one-sided IV-fall risk aversion. Retail wing-sellers anchor to quiet recent realized ranges and leave resting OTM YES offers stale until spot breaks out; spot-indexed quoters re-center on price ticks but refresh their vol input slowly on low-spot-move mornings.
- **Test:** log the 10:00 AM EST OTM wing YES asks (nearest 1.0–1.5σ upside + downside strikes, 12c–25c) and the whole-ladder ratio R_rise on each clean IV-rise day; hold the simulated execution to 5:00 PM EST settlement. Verdict bar: CONFIRM (promote to trade-track) if across n ≥ 5 clean IV-rise sessions (3 backfill: Nov 17, Nov 18, Nov 19 + ≥ 2 prospective Nov 23–Dec 6): (1) mean R_rise < 0.70 AND (2) simulated execution at live 10:00 AM EST asks to settlement yields ≥ +5.0c/contract mean net edge after fees and spread. REFUTE if R_rise ≥ 0.85 OR realized mean net edge < +5.0c/contract. Sample size: n ≥ 5 sessions, ≥ 10 OTM wing leg observations, plus the paired KXETHD panel. CAVEAT: the Nov 17/18/19 IV moves are day-over-day changes in the ATM IV for the expiry after the close, so each carries a 1-day expiry-roll component; the backfill must record each day's expiry and flag any roll-confounded move.
- **Counterparty:** retail "daily yield" wing-sellers (selling 12c–25c OTM YES on recent calm ranges without monitoring Deribit's vol surface) and spot-indexed automated quoters that refresh vol slowly on low-spot-move mornings. They persist because wing-selling wins ~80–85% of quiet days, reinforcing anchoring to stale vol levels when IV jumps quietly.
- **Why-it-survives:** Kalshi's US-regulated daily binary ladders are siloed from Deribit/CME crypto options (jurisdictional barriers, non-fungible margin, 1-day binary gamma mismatch prevent institutional vol desks from arbing $300–$1,500 retail daily wing clips).
- **Economics:** projected gross edge +6.0c to +9.0c/contract on 1.0–1.5σ OTM YES wings when ΔIV ≥ +4% and R_rise < 0.65; friction ~2.6c–3.5c (hold-to-settlement, 0c exit spread/fee) → projected net +3.0c to +5.5c/contract; validation must prove ≥ +5.0c net edge at live 10:00 AM asks before promotion to trade-track. At the $2.50 probationary cap: 13 contracts at ~18c YES ($2.34 + ~$0.14 fee); at the +5.0c floor, +$0.65 EV per qualifying session (~$2.00–$3.25/month at 3–5 sessions/month).
- **Trade shape:** n/a (validation-track; promotion pre-arm requires live 10:00 AM EST spread ≤ 4c, ΔIV ≥ +4%, |spot| < 2.5%, and Deribit-implied digital FV minus live ask minus fee ≥ +5.0c).
- **Catalyst:** immediate backfill (Nov 22–23) of the 3 clean IV-rise days; prospective triggers Nov 23 post-weekend re-expansion and pre-event IV build-up mornings ahead of Oct Core PCE (Nov 25) and Nov Payrolls (Dec 4).
- **Source:** H-089 panel (results/h89_clean_iv_response.jsonl) + the daily BTC/ETH ladder reads.
- **Result:** 2026-11-25 (day-4 — results/h110_iv_rise_lag.jsonl): clean IV-rise day #1 (prospective): IV +4.94pp (+8.5% rel), spot −1.94% (inside |2.5%|), R_rise = (950−900)/(1925.7−1810.3) = 0.433 (<0.70 band). The 10:00 AM ET wing-ask capture was MISSED a 3rd straight day (read ~11:54 ET) — verdict condition 2 unscored; needs a 07:00 PT read owner. Verdict Dec 6.
  2026-11-24 (day-3, NULL — results/h110_iv_rise_lag.jsonl): no clean IV-rise day — IV +1.39pp (expiry-rolled, below +2.0pt/+4%) and index −4.25% (>|2.5%| spot gate). R_rise UNSCORED. The 10:00 AM ET wing-ask capture was missed again (ladder read landed ~12:50 ET); the wing-ask leg still needs a 10:00 ET read owner. Scored sessions 0 of 5. Verdict Dec 6.
  2026-11-23 (day-2 — results/h110_vol_beta.jsonl): NULL — no clean IV-rise day (IV fell 6.29pp on the roll; index +1.55%). R_rise = 1.09 unscored. The 10:00 AM EST OTM wing YES-ask capture was MISSED (ladder read landed 11:55 ET); the wing-ask leg needs a 10:00 ET read owner. Scored sessions: 0 of 5. Verdict Dec 6.
- **Verdict:** —

## H-111 — Large-revision NWS beta: does the temp ladder track big forecast revisions? (Flash winner #1, 2026-11-23; validation-track)
- **Proposed:** 2026-11-23 (Flash triage winner #1, 26/35)
- **Status:** TESTING — window Nov 23–Dec 17, verdict Dec 17
- **Market(s):** KXHIGH* high-temp ladders (NYC/CHI/MIA/LAX); NWS forecast highs (api.weather.gov, S-064)
- **Hypothesis:** on NWS high-temp revisions with |ΔF| ≥ 3°F, the Kalshi high-temp ladder's revision beta (β = Δμ_Kalshi / ΔF_NWS) is < 0.75 — the ladder under-responds to large revisions, while small revisions (|ΔF| < 3°F) are noise-dominated (the Nov 23 NYC ΔF +2 event printed β +3.09 on day-to-day warming of +5°F).
- **Mechanism:** H-100's panel mean β is 1.08 (n=4) but the only large-revision events (Nov 20) all printed β ≤ 0.56; the small-ΔF events are dominated by the day-to-day temperature move, not the revision. Restricting to |ΔF| ≥ 3°F isolates the revision response from the weather noise.
- **Test:** score β on every METAR-screened revision event with |ΔF| ≥ 3°F from Nov 23–Dec 17 (the H-100 panel, filtered), plus the 3 backfilled Nov 20 events. Verdict bar: CONFIRM (under-response real) if the panel mean β < 0.75 on n ≥ 3 events; REJECT (tracks) if the mean is 0.75–1.25; over-response if > 1.25. Sample size: n ≥ 3 large-revision events (3 backfilled + prospective).
- **Counterparty:** n/a (validation-track; adjudicates H-105, the overnight-whiplash trade).
- **Why-it-survives:** if large-revision β < 0.75, H-105's whiplash premise (the ladder under-responds to NWS revisions) is confirmed on the cleanest events; if β ≈ 1, H-105's edge is a small-ΔF artifact and the trade's entry window narrows to large-revision days only.
- **Economics:** $0 direct (validation); adjudicates H-105 (the lab's best live path, SPR-004 p=0.16).
- **Trade shape:** n/a (validation-track; a confirmed β < 0.75 with n ≥ 3 strengthens H-105's pre-arm bar; it does not itself open a trade).
- **Catalyst:** daily NWS revisions through Dec 17.
- **Source:** H-100 panel (results/h100_nws_temp_lag.jsonl) + the daily NWS forecast feed (S-064).
- **Result:** 2026-11-25 (day-3 — results/h111_large_revision_beta.jsonl): 0 large events (max |ΔF| = 2°F, below the ≥3°F bar). Backfill mean β 0.40 (n=3) stands. Verdict Dec 17.
  2026-11-24 (day-2 — results/h111_large_revision_beta.jsonl): no large-revision events (max |ΔF| = 1°F). Backfill mean β 0.40 (n=3). Verdict Dec 17.
  2026-11-23 (day-1, backfill — results/h111_large_revision_beta.jsonl): 3 large-revision events from the H-100 panel (Nov 20 NYC ΔF +9 β 0.50, CHI ΔF +5 β 0.56, MIA ΔF +3 β 0.15), mean β **0.40** — below the 0.75 under-response bar on the backfill alone. Excluded: Nov 23 NYC ΔF +2 β 3.09 (below the |ΔF| ≥ 3 threshold) and Nov 21 NYC ΔF −9 β 0.42 (METAR screen failed, unscored per design). The bar is met at n=3, but the verdict waits for prospective events through Dec 17 (the backfill is a single day, 3 cities, one weather regime). Verdict Dec 17.
- **Verdict:** —

## H-112 — Jan vs Mar H25 relative value: does the pair spread track the ZQ-implied term structure? (Flash winner #2, 2026-11-23; validation-track)
- **Proposed:** 2026-11-23 (Flash triage winner #2, 19/35)
- **Status:** TESTING — window Nov 23–Dec 4, verdict Dec 4
- **Market(s):** KXFEDDECISION-27JAN-H25 (bid 54/ask 56); KXFEDDECISION-27MAR-H25 (bid 48/ask 51); ZQ strip via fedwatch_fallback.py (S-047)
- **Hypothesis:** the Jan H25 leg (55.0c) sits ~4c below its ZQ-implied fair (~59% via E[Jan]−E[Dec]=14.8bp) while Mar H25 (49.5c) sits ~4.5c above its fair (~45% via E[Mar]−E[Jan]=11.3bp); the Jan−Mar spread (+5.5c) is 8.5c narrower than the ZQ-implied spread (+14c). The test: does the spread converge toward the ZQ-implied spread, or does the ZQ drift to meet the legs (H-096's pattern)?
- **Mechanism:** a relative-value pair (long Jan, short Mar) is benchmark-neutral — it profits from term-structure convergence regardless of the level. H-096's panel says the gap closes by ZQ drift, not market convergence; this test adjudicates that directly on the pair spread.
- **Test:** read Jan H25 + Mar H25 mids daily Nov 23–Dec 4 against the fresh ZQ-implied spread (E[Jan]−E[Dec] and E[Mar]−E[Jan] from the fedwatch_fallback.py ZQ strip). Verdict bar: CONFIRM if the spread moves toward the ZQ-implied spread by ≥5c; REJECT if the spread widens or the ZQ drifts to meet the legs. Sample size: daily reads Nov 23–Dec 4.
- **Counterparty:** n/a (validation-track; adjudicates H-096).
- **Why-it-survives:** the pair isolates the term-structure slope from the level — the H-096 directional gap is confounded by the level (the whole curve moved +4.0/+6.5/+2.5c today); the spread is the cleaner test of whether Kalshi's back legs misprice the slope.
- **Economics:** $0 direct (validation); at current prices the pair's gross edge is ~+8.5c for the round trip, fees ~3.4c, net ~+5.1c IF both legs converge fully to the ZQ-implied fairs — but H-096's evidence says the ZQ does the converging, so the expected value is lower; this stays validation-track until the spread widens.
- **Trade shape:** n/a (validation-track; pre-arm bar: a ≥8c pair edge on fresh-ZQ fairs triggers a trade-track follow-up — long Jan H25 YES at the ask, short Mar H25 YES at the bid).
- **Catalyst:** fresh ZQ closes Nov 23–25 + Core PCE Nov 25 + payrolls Dec 4.
- **Source:** the daily Fed-leg reads (snapshot_latest.json + the morning driver) + fedwatch_fallback.py ZQ strip (S-047).
- **Result:** 2026-11-25 (day-3 — results/h112_jan_mar_rv.jsonl): spread 0.0c (Jan 51.5, Mar 51.5) vs ZQ-implied 6.1c (Jan fair 66.6%, Mar fair 60.5%) → gap −6.1c (was −7.1c). Gap narrowed 1.0c via ZQ drift, not leg convergence. Verdict Dec 4.
  2026-11-24 (day-2 — results/h112_jan_mar_rv.jsonl): spread +2.5c (Jan 54.5, Mar 52.0) vs FRESH ZQ-implied spread +9.6c (Jan fair 64.3%, Mar fair 54.7%) → gap −7.1c (was +5.5c vs +14c stale, gap −8.5c). Verdict Dec 4.
  2026-11-23 (day-1 — results/h112_jan_mar_rv.jsonl): Jan H25 55.0c (bid 54/ask 56), Mar H25 49.5c (bid 48/ask 51), spread +5.5c vs the ZQ-implied spread +14c (Jan fair ~59%, Mar fair ~45%) — the pair is 8.5c away from the implied spread. Benchmark is STALE (Nov 20 ZQ close); tonight's fresh close is the first real read. Verdict Dec 4.
- **Verdict:** —

## H-113 — KXHIGH intraday ASOS 1xxxx boundary repricing lag: buy NO on the invalidated lower bracket (Gemini proposal #1, 2026-11-23; trade-track)
- **Proposed:** 2026-11-23 (Proposed by: gemini-4-neon (role-swap experiment, started 2026-11-17))
- **Status:** TESTING — window Nov 23–Dec 14, verdict Dec 14
- **Market(s):** KXHIGHNY/KXHIGHCHI/KXHIGHAUS/KXHIGHDEN/KXHIGHMIA daily high-temp ladders (2°F brackets, e.g. KXHIGHNY-26NOV23-B66.5 = 66–67°F); IEM ASOS hourly METAR RMK 1xxxx groups
- **Hypothesis:** when the METAR RMK 1xxxx 6-hour maximum (0.1°C) breaches a KXHIGH ladder bracket's upper bound by ≥ +0.8°F inside a verified LST-only window (12Z/18Z for EST/CST cities; 18Z/00Z for MST Denver), the invalidated lower 2°F bracket's NO ask stays ≤ 75c for ≥ 60s — retail/app-based traders and slow makers misprice the bracket because whole-°C feeds never showed the breach — and buying NO at ≤ 75c wins at the CLI settlement ≥ 85% of the time.
- **Mechanism:** the ladder settles to the integer °F daily max in the NWS Daily Climate Report for the LST day, in 2°F brackets; the official hourly METAR RMK reports the 6-hour max to 0.1°C at 12Z/18Z, capturing inter-hour spikes and non-diurnal cold-front highs logged 00:00–06:00 LST before temps fall all afternoon. Whole-°C apps and headline METARs never show the breach, so the invalidated bracket stays bid for minutes-hours until the ~16:30 LST Daily Summary Message.
- **Test:** on each 12Z/18Z 1xxxx release Nov 23–Dec 14, check whether a lower bracket is invalidated (1xxxx ≥ upper bound + 0.8°F, LST-window verified) and record the NO ask at +60s; buy NO (paper, demo) at the ask if ≤ 75c and hold to CLI settlement. Verdict bar: PASS (promote to thesis/armed) if N ≥ 15 executable triggers (NO ask ≤ 75c persisting ≥ 60s post-1xxxx), CLI confirmation ≥ 85%, mean realized net edge ≥ +5.0c/contract after fill + taker fee, lower 90% bootstrap CI > 0c. KILL if < 5 executable triggers by Day 14, or CLI confirmation < 78%, or mean net edge < +3.0c at N ≥ 15. Sample size: N ≥ 20 qualifying city-day events across 105 city-days.
- **Counterparty:** retail weather traders checking consumer apps (Apple Weather/Weather.com) or daytime NWS point forecasts who post resting YES bids on the afternoon-forecast bracket during cold-front days, plus slower semi-manual makers whose quotes track headline whole-°C METARs rather than RMK 1xxxx remarks. They persist because they do not know the LST day already breached the bracket boundary overnight or between hourly obs.
- **Why-it-survives:** cross-checking official 0.1°C 1xxxx telemetry against Kalshi's exact 2°F integer cutoff — a data source nobody wires into a temp-ladder screen (the lab's own H-100 work reads ASOS tmpf, not the RMK 1xxxx group). Guarded by the +0.8°F buffer (above the rounding line) and strict LST-only windows. Efficient-market case (Neon's own): sharp bots may sweep clean breaches in <2s — the verdict bar tests this directly (<5 triggers by Day 14 kills); ASOS-vs-CLI QC edits are the residual risk (the 15% haircut + the 78% kill bar).
- **Economics:** buy NO at ~70c ask (fee 2c after ceil — corrected from Neon's 1.5c: ceil(0.07×0.70×0.30)=2c), total 72c; at an 85% CLI confirmation rate the net edge is +13c/contract (85 − 72); at the 75c cap (fee 2c) the net edge is +8c. Size 7 contracts at the $5 probationary cap ($4.90 + ~$0.14 fee); EV +$0.61–0.91/trade, +$12–18 across ~20 events.
- **Trade shape:** leg KXHIGH<CITY>-<YYMMMDD>-B<mid> (the invalidated lower 2°F bracket, e.g. B66.5 for 66–67°F), side buy NO, NO ask ≤ 75c (spread 3–5c typical), fee 2c at 70c (ceil), size 7 contracts (probationary cap $5), net edge +8c to +13c at execution, route IOC taker limit at the displayed NO ask within 60s of 12Z/18Z 1xxxx ingestion; if swept above 75c before fill, skip (no chasing). LIVE EXECUTION QUEUED behind a 10:00 PT (13:00 ET) KXHIGH read owner for the 18Z release — the morning read (~09:00 PT) cannot meet the 60s window; until that read exists, the entry scores triggers from the morning read + the retrospective back-score (no live fills).
- **Catalyst:** daily 12Z (07:00 EST/06:00 CST) and 18Z (13:00 EST/12:00 CST/11:00 MST) releases Nov 23–Dec 14, peak late-Nov/early-Dec Arctic cold-front season.
- **Source:** IEM ASOS hourly METARs (RMK 1xxxx) + the KXHIGH ladder orderbooks; H-100/H-105 quote logs for the retrospective back-score.
- **Result:** 2026-11-25 (day-3, 12Z screen — results/h113_asos_boundary.jsonl): 1xxxx 6h max: NYC 37.9°F, CHI 36.0°F, MIA 73.0°F, LAX 64.9°F — no bracket invalidated anywhere (MIA 73.0 sits at the bottom of the 73–74 bracket, below the 74.8°F line). 0 executable triggers. 18Z screen (17:51/17:53Z METARs) not yet issued, no read owner. Verdict Dec 14.
  2026-11-24 (day-2, 12Z screen — results/h113_asos_boundary.jsonl): 12Z 1xxxx: NYC 10.0°C = 50.0°F, CHI −1.1°C = 30.0°F, MIA 20.6°C = 69.1°F, LAX 17.2°C = 63.0°F. NYC running LST-day max 50.0°F sits at the top of the modal 49–50°F bracket and invalidates B48.5 (48–49°F) and below — 1 invalidation observed, but NO executable NO ask observed (no read within +60s of the 12Z release; morning poll captured modal brackets only). 18Z release (10:00 PT) has no read owner. Executable triggers 0 (needs ≥15). Verdict Dec 14.
  2026-11-23 (day-1 — results/h113_asos_boundary.jsonl): FEED VERIFIED — the 1xxxx group is present in today's IEM ASOS METARs for KNYC (05:51Z 10161 = +16.1°C; 11:51Z 10156 = +15.6°C; 17:51Z 10206 = +20.6°C = 69.1°F). SIGNAL PRESENT — the 18Z 1xxxx (20.6°C = 69.1°F) exceeds the NWS forecast high (67°F) and the morning ladder mu (67.72°F): the sub-69°F brackets are invalidated in fact. EXECUTION CHECK BLOCKED — the live KXHIGHNY ladder read 429'd (Kalshi hard stop; the event listing returned 6 markets, the first orderbook call 429'd — the listing + first orderbook were unpaced, a burst-limit trip). No executable price was observed, so today is NOT counted as an executable trigger. Process note: pace orderbook reads (sleep before the first one, not just between them). The retrospective back-score (archived midday KXHIGH snapshots vs archived 1xxxx) is the next step and needs no live reads. Verdict Dec 14.
- **Verdict:** —

## H-114 — M-05 cross-tenor Fed post-print transmission lag: Dec → Jan/Mar (Gemini proposal #2, 2026-11-23; validation-track)
- **Proposed:** 2026-11-23 (Proposed by: gemini-4-neon (role-swap experiment, started 2026-11-17))
- **Status:** TESTING — window Nov 23–Dec 10, verdict Dec 10
- **Market(s):** KXFEDDECISION-26DEC-H25 (93.5c), -27JAN-H25 (55.0c), -27MAR-H25 (49.5c); ZQ strip (S-047)
- **Hypothesis:** on scheduled macro prints and FOMC releases, the front-month KXFED leg reprices first and the back-month Jan/Mar legs lag 5–120 minutes (thinner books, slower manual quoters); the Jan-vs-Mar lag asymmetry generates the relative-value gaps H-112 measures.
- **Mechanism:** active trading and ZQ repricing hit the front month first; Jan/Mar carry thinner books, wider spreads, and slower manual order management. Scored strictly on executable bid/ask prices (eliminating spread-widening artifacts) and contrasting Jan (55.0c) vs Mar (49.5c) — two contracts at nearly identical ~50c convexity where Dec's 93.5c ceiling distortion disappears.
- **Test:** for each event (Nov 25 PCE, Dec 4 payrolls, Dec 9 FOMC, Dec 10 CPI), record the front-month impulse |ΔP| in [t0, t0+5m] and the back-month move in [t0+5m, t0+120m] on executable bid/ask prices; shadow-simulate (a) immediate taker cross vs (b) touch-joined passive limit (requiring actual trade-through for fill). Verdict bar: CONFIRM LAG if across ≥ 3 events with a front shock |ΔP| ≥ 3.0c, the back-month [t0+5m, t0+120m] move matches the impulse direction in ≥ 70% of leg-events, the maker simulation nets ≥ +3.5c/contract after removing spread normalization, AND the Jan-vs-Mar lag asymmetry accounts for ≥ 50% of H-112's post-print RV gaps. FALSIFY if ≥ 85% of the total 2-hour Jan/Mar adjustment completes inside t0+5m, or the [t0+5m, t0+120m] drift averages ≤ +1.5c / < 55% directional accuracy. Sample size: 4 events, ~6 leg-events + 3 Jan-vs-Mar pairs (REVISED from Neon's 5 events / N=8: the Nov 13 PPI and Nov 18 minutes retrospectives are unscorable — see Result).
- **Counterparty:** passive GTC limit-order holders (retail directional bettors and slow non-ZQ-automated makers) on the thinner Jan/Mar books who leave stale quotes resting across 08:30/10:00/14:00 ET releases, plus headline-driven retail traders who adjust front-month odds before rotating into back-month meetings.
- **Why-it-survives:** intra-venue timestamped tick cross-checks across three KXFED tenors we already record locally (bypassing the stale Nov 20 ZQ benchmark), scored on executable prices. Efficient-market case (Neon's own): a shared ZQ/SOFR pricer likely updates all three tenors within <2s — the test falsifies this directly (≥85% inside 5m kills the lag).
- **Economics:** $0 direct (validation); the taker route is inside the fee floor (round-trip ~6.5c friction vs a 3–6c lag → −2.5c to +1.5c net) — the test is whether the touch-joined maker route nets ≥ +3.5c, which would unlock H-112's maker-route arming (~$100–500 capacity/event; ~$0.40–0.55 EV per 10-contract $5 probationary clip).
- **Trade shape:** n/a (validation-track; shadow-scored at 10 contracts ≈ $5.00–5.50 notional; pre-arm bar: a confirmed ≥ +3.5c maker-route drift on ≥ 3 events triggers an H-112 maker-route thesis draft).
- **Catalyst:** Oct Core PCE Nov 25, Nov payrolls Dec 4, Dec FOMC Dec 9, Nov CPI Dec 10.
- **Source:** the KXFED leg reads (snapshot_latest.json + the morning driver + the S-063 Fed tape) + fedwatch_fallback.py ZQ strip (S-047).
- **Result:** 2026-11-25 (event 1, DEGRADED — results/h114_cross_tenor_lag.jsonl): Core PCE print; legs read ~T+3.5h (the [t0,t0+5m] vs [t0+5m,t0+120m] split is unscorable — print_time_read.py never run). Jan H25 −3.0c vs Dec −1.0c (Jan over-moved); Mar +1.5c. Verdict Dec 10.
  2026-11-24: nothing today — first scored read Nov 25 PCE. Verdict Dec 10.
  2026-11-23 (day-1, data audit — results/h114_fed_transmission.jsonl): RETROSPECTIVE UNSCORABLE — the Nov 13 PPI and Nov 18 minutes panels were never recorded at the needed timestamps: the H-071 Nov 13 row is a "no_release" progress note (Dec 91.5, Jan 58.5, Mar 58.0, no intraday levels); the H-071 Nov 18 minutes correction row has Dec pre 92.5 / post-13min 91.5 / post-2h 90.5 but Jan/Mar post values NULL ("no Jan/Mar read exists within the window"); the S-063 minutes tape has flow (Dec 38 trades, Jan 7 in ±30min) but not Jan/Mar price levels. Context: the Nov 18 morning row notes the back legs did NOT follow Dec's +3.0c jump (Jan/Mar flat-to-down on drift, unscored). Sample REVISED to prospective-only: 4 events (Nov 25 PCE, Dec 4 payrolls, Dec 9 FOMC, Dec 10 CPI), ~6 leg-events + 3 Jan-vs-Mar pairs. First scored read: Nov 25 PCE. Verdict Dec 10.
- **Verdict:** —

---

## H-115 — 5-day BTC level, full 5-read panel on the next ladder (Flash winner #1, 2026-11-24; trade-track, QUEUED)
- **Proposed:** 2026-11-24 (Flash triage winner #1, 2026-11-24, ranked 1st, 22/35) — "High falsifiability, completes a concrete queued learning from H-087, and targets a defined mispricing where execution friction leaves a thin but positive net margin."
- **Status:** QUEUED (trade-track; confirmation deadline Nov 27, 2026 — confirm the next 5-day ladder lists (expected KXBTCD-26DEC0217, closes Dec 2); if not listed by Nov 27, move to BLOCKED with kill date Nov 30; test window Nov 27–Dec 2, 2026, verdict Dec 3, 2026; owner hypothesis job)
- **Market(s):** KXBTCD 5-day ladder (next listing ~Nov 27, closes ~Dec 2); Deribit BTC options (S-041)
- **Hypothesis:** The 5-day ladder's horizon-corrected sigma dev is a real level gap, not a listing artifact — a full 5-read panel starting at listing (H-087's INCONCLUSIVE panel had only 3 reads because the ladder listed late) decides whether the corrected dev tracks (±10%) or gaps (≥20%).
- **Mechanism:** M-04/M-09 (5-day horizon-corrected level). H-087's corrected test tracked at +7.3%/+6.1%/+10.8% on 3 reads; the learnings explicitly call for a successor with a full 5-read panel starting at listing, separating crash days from clean days the way H-089 does for the daily ladder.
- **Counterparty:** the 5-day ladder's makers, repricing off index/realized vol, not the time-scaled Deribit IV. **Why-it-survives:** nobody wires a time-scaled Deribit IV into a 5-day Kalshi ladder screen; H-076's flaw was the benchmark, not the venue pair.
- **Economics:** tail legs 2–5c, spread 1–2c, taker fee ~0.3c; a 5c dev at ~80 contracts nets ~$2.00 on a clean move (H-087's numbers).
- **Trade shape:** the tail leg ≥5c from its horizon-corrected Deribit-implied probability on the listing-day read, side per the dev, spread ≤2c, taker fee ~0.3c, size ~80 contracts, route marketable via CA egress (verify crypto category). Leg ticker TBD at listing (KXBTCD-26DEC0217-T*).
- **Test:** Daily Nov 27–Dec 2: fit the next 5-day ladder's $500-step legs to a normal (mu, sigma); pull the fresh Deribit ATM IV for the expiry after the close; compute the Deribit move time-scaled to the REMAINING horizon and the sigma dev + the max tail-leg dev vs the Deribit-implied distribution. Crash days (index −3%+ overnight) are scored separately from clean days (H-089's construction). Verdict bar: CONFIRM if |sigma dev| ≥20% (horizon-corrected) on ≥3 of 5 reads AND ≥1 tail leg ≥5c from its Deribit-implied probability; REJECT if |sigma dev| ≤10% on ≥3 of 5 reads. Sample: 5 daily reads. Free (Kalshi + S-041 Deribit).
- **Catalyst:** the ~Dec 2 close + daily IV moves.
- **Source:** S-041 (Deribit) for the ATM IV; Kalshi prod client for the ladder.
- **Pre-arm bar (SPR-004):** 2+ reads with |dev| ≥20% and ≥1 tail leg ≥5c → same-day thesis draft + bayes_arm + red-team.
- **Result:** 2026-11-25 (day-1, listing check — results/h115_5day_level.jsonl): KXBTCD-26DEC0217 NOT FOUND in the fresh index (2026-11-25T15:56:58Z, 186,410 Kalshi mkts, 1.3h old) — still QUEUED. Confirmation deadline Nov 27.
  2026-11-24 (day-0, listing check — results/h115_5day_level.jsonl): the next 5-day ladder is NOT yet listed — market_find.py "KXBTCD-26DEC0217" NOT FOUND in the fresh index (1.6h old, 173,387 Kalshi mkts). The current ladder (KXBTCD-26NOV2717) closes Nov 27. Confirmation deadline Nov 27.
- **Verdict:** —

---

## H-116 — Jan H25 crash-day beta: does the Jan leg over-move like Mar, or track Dec? (Flash winner #2, 2026-11-24; validation-track)
- **Proposed:** 2026-11-24 (Flash triage winner #2, 2026-11-24, ranked 2nd, 21/35) — "Low-friction, high-clarity diagnostic that is 66% complete and definitively bounds the scope of live hypothesis H-104."
- **Status:** TESTING (validation-track, hard window: Nov 24–Dec 4, 2026, verdict Dec 5, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXFEDDECISION-27JAN-H25 / KXFEDDECISION-26DEC-H25 (Jan vs Dec hike legs)
- **Hypothesis:** On risk-off days the Jan H25 leg over-moves the Dec leg the way Mar does (H-104 day 1: Mar −11.0c vs Dec −1.0c) — or Jan tracks Dec and the Mar move is Mar-specific (thin-book artifact).
- **Mechanism:** M-05 (Fed term structure), crash-day regime. H-104 scores the Mar leg's crash-day collapse; the Jan leg's crash-day beta is unscored. If Jan over-moves like Mar, the crash-day over-move is term-structure-wide; if Jan tracks Dec, the Mar move is Mar-specific.
- **Counterparty:** none (validation-track; adjudicates H-104's scope).
- **Test:** On each risk-off day (BTC −3%+ overnight or SPX −2%+), record the Jan and Dec H25 bid/ask (prod client, morning read) and the 2-day-later levels. Metric: Jan beta = ΔJan/ΔDec, scored on the bid and the ask separately (not just the mid). Verdict bar: CONFIRM (Jan over-moves, term-structure-wide) if beta ≥2 on ≥2 of 3 crash days; REJECT (Jan tracks Dec) if beta ≤1 on ≥2 of 3. Sample: 3 crash days. Free (Kalshi prod reads; the H-071 panel already runs daily).
- **Catalyst:** the next risk-off day within 14 days (crash days Nov 20 and Nov 24 already scored).
- **Source:** Kalshi prod client for the Jan/Dec legs; results/h116_jan_crash_beta.jsonl.
- **Result:** 2026-11-25 (NULL — results/h116_jan_crash_beta.jsonl): not a crash day (BTC −1.94%), no Fed news. Nov 24 crash day 2 beta 0.5 mid-based — bid/ask were null, flag the mid-only beta. Verdict Dec 5.
  2026-11-24 (day-1, CRASH DAY 2 of 3 — results/h116_jan_crash_beta.jsonl): BTC −4.25% overnight, no Fed news. Jan 54.5c (bid/ask from the morning read) vs Dec 92.5c: Jan −0.5c while Dec −1.0c → beta 0.5 (TRACKS). Crash day 1 (Nov 20): Jan −3.0c vs Dec −1.0c → beta 3.0 (OVER-MOVES). The two crash days disagree — 1 of 3 scored, no pattern yet. Crash days 2 of 3. Verdict Dec 5.
- **Verdict:** —

---

## H-117 — Pre-revision midday ASOS-vs-NWS-hourly residual lead (Neon proposal 1, revised, 2026-11-24; validation-track, adjudicates H-100)
- **Proposed:** 2026-11-24 (gemini-4-neon, role-swap experiment; round-1 red-team REVISE (a)4 (b)4 (c)4 (d)3 (e)3 (f)2 (g)3 — 7-city scope vs 4 tracked stations, unevidenced 0.60–0.70 autocorrelation, no read owner, asserted priced-in fraction; round-2 re-score (a)4 (b)4 (c)4 (d)3 (e)4 (f)3 (g)3 — PASS)
- **Status:** TESTING (validation-track, hard window: Nov 25–Dec 15, 2026, verdict Dec 16, 2026; owner hypothesis job; adjudicates H-100; does not count toward trade-track WIP cap)
- **Market(s):** KXHIGHNY / KXHIGHMIA / KXHIGHCHI (live-scored); KXHIGHLAX (validation-only markout)
- **Hypothesis:** Between 11:00–13:00 LST, live ASOS METARs diverge from the prior-cycle NWS hourly forecast grid by |R_mid| ≥ 2.0°F; the residual leads the afternoon NWS point-forecast revision and the CLI daily-high settlement, while Kalshi brackets stay anchored to the stale morning NWS high — so the residual is a lead signal the morning NWS high does not yet price.
- **Mechanism:** weather family, the intraday lead version of H-100's overnight lag (NWS revision lag). Distinct from H-113 (synoptic 1xxxx 6-hour max boundary) and from H-100 (overnight revision): at 11:00–13:00 LST the daily peak has not yet occurred.
- **Counterparty:** retail weather bettors and NWS-point-forecast-anchored quoting bots. **Why-it-survives:** integrating real-time station-specific diurnal residual regressions is operationally heavier than scraping a single NWS daily-high integer; per-city daily capacity is too small for institutional weather desks.
- **Economics:** at weather spreads + fees of ~4–6c round-trip (~3c held to settlement), a ≥2.0°F residual at β ≥ 0.40 shifts the expected high by ≥0.8°F (~10–14c probability shift on a 2°F boundary bracket). Net positive expectancy (≥+3c/contract) requires f_priced < 0.65 at T_trigger + 10m. The β slope and f_priced are measured, not assumed — both are early kill gates.
- **Trade shape:** validation-track; the follow-up trade-track entry buys YES on the bracket above (warm residual) or below (cold residual) the stale morning NWS high at T_trigger + 10m ask. Leg tickers: KXHIGHNY / KXHIGHMIA / KXHIGHCHI brackets per the morning NWS high.
- **Test:** Daily Nov 25–Dec 15, 4 stations × 21 days = 84 city-days (63 live-read NYC/MIA/CHI + 21 LAX validation-only). At each 11:00–13:00 LST METAR with |R_mid| ≥ 2.0°F (R_mid = T_ASOS − T_NWS_hourly, same hour), record the Kalshi bracket midpoint at T_trigger + 10m and the post-revision / settlement markout. Read owners: NYC/MIA covered by the ~09:00 PT morning read (lands ~12:00 EST, inside the window); CHI marginal (~11:00 CST, the window's opening edge); LAX validation-only (no live read — the ~09:00 PT read is before the 11:00–13:00 PST window). Verdict bar: CONFIRM if both early kill gates pass (day-1 f_priced < 0.75; day-5 β ≥ 0.30), N ≥ 20 triggers (≥14 live-read), mean net markout ≥ +3.0c/contract at T_trigger + 3h and settlement, directional hit rate ≥ 58%. REJECT if either early kill gate fails, or mean net markout ≤ 0c, or average f_priced ≥ 0.75. INCONCLUSIVE if both gates pass with 0c to +3.0c net markout or N < 20. Sample: ~25 expected triggers at a 30% trigger rate. Free (IEM ASOS + NWS hourly grid + Kalshi prod reads).
- **Catalyst:** daily synoptic frontal passages across the Nov 25–Dec 15 winter transition window.
- **Source:** IEM ASOS METARs + NWS hourly grid (api.weather.gov, keyless) + Kalshi prod client; results/h117_asos_residual_lead.jsonl.
- **Result:** 2026-11-25 (day-1 — results/h117_asos_residual_lead.jsonl): 16:51/16:53Z METARs vs 16:00Z NWS hourly grids: NYC R −3.2°F COLD TRIGGER, MIA R −4.4°F COLD TRIGGER, CHI R −1.8°F (no trigger). Triggered "below" brackets UNQUOTABLE at the late read (~T+75m, not T+10m): NYC B45.5/B46.5 no book, MIA B74.5 no book; MIA modal B75.5 mid 48.0. f_priced gate (<0.75) UNSCORABLE today. Markout at T+3h + CLI settlement still scoreable. Verdict Dec 16.
  2026-11-24 (day-0 — results/h117_asos_residual_lead.jsonl): 16:53Z METARs (11:53 EST / 10:53 CST) vs the NWS hourly grid (16:00Z period): NYC R_mid +1.9°F (just below the +2.0°F trigger), MIA R_mid −5.0°F (COLD TRIGGER), CHI R_mid −2.1°F (COLD TRIGGER). Caveat: the hourly grid was pulled at 17:47Z, after the morning cycle — it may already include the afternoon revision, so these are lower bounds on the pre-revision residual. No leg prices captured today (no T_trigger read) — markout scoring starts Nov 25. First scored read Nov 25.
- **Verdict:** —

---

## H-118 — ZQ-to-tail-skew (H26 − H0) repricing lag on macro prints (Neon proposal 2, revised, 2026-11-24; validation-track, adjudicates H-096)
- **Proposed:** 2026-11-24 (gemini-4-neon, role-swap experiment; round-1 red-team REVISE (a)4 (b)3 (c)4 (d)3 (e)3 (f)2 (g)2 — unverified P(H0)/P(H26) example, no T+1m/T+60m read owner and an unscorable archived pool, C25 1c-stub unmeasurable, H-114 overlap unstated; round-2 re-score (a)4 (b)4 (c)4 (d)3 (e)4 (f)3 (g)3 — PASS)
- **Status:** TESTING (validation-track, hard window: Nov 25–Dec 23, 2026, verdict Dec 24, 2026; owner hypothesis job; adjudicates H-096; does not count toward trade-track WIP cap)
- **Market(s):** KXFEDDECISION-27JAN-H0 / -H26 / -C25 and KXFEDDECISION-27MAR-H0 / -H26 / -C25
- **Hypothesis:** The exact identity S_tail = P(H26) − P(H0) − 2·P(C25) = q_ZQ − 1 isolates wing-probability repricing with zero 50bp contamination (P(H25) cancels). After a macro surprise shifts q_ZQ in CME Fed Funds futures, Kalshi's thinner H0/H26 wing books lag Δq_ZQ for minutes — measurable at T+5m (05:35 PT) vs T+2h (07:30 PT) after the print.
- **Mechanism:** M-10 (Jan/Mar tail legs vs ZQ buckets) — fixes the Nov 16 mapping kill by scoring CHANGES (ΔS_tail vs Δq_ZQ, theoretical beta 1.00) instead of levels. Distinct from H-114, which scores the H25 (body) leg's transmission; this scores the H0/H26 (wing) legs only.
- **Counterparty:** Kalshi Fed-decision liquidity providers and retail traders who re-quote the focal H25 contract quickly after a print while leaving passive resting orders on the thinner H0/H26 wings stale. **Why-it-survives:** attention and quote-refresh bandwidth cluster on H25; repricing the wings requires mapping Δq_ZQ through the H26 − H0 identity; wide wing spreads deter small-size latency arbs unless |Δq_ZQ| ≥ 0.06.
- **Economics:** on a print where |Δq_ZQ| ≥ 0.06 and the T+5m H26 − H0 spread captures < 50% of Δq_ZQ (≥3.0c residual gap) and closes by T+2h, trading the lagging wing leg captures 3–6c gross vs ~2–3c spread + fee drag (+1c to +4c net per contract). Wing spreads logged from the Nov 25 morning read.
- **Trade shape:** validation-track; the follow-up trade-track entry buys YES on H26 and/or NO on H0 (hawkish surprise) or YES on H0 and/or NO on H26 (dovish surprise) at T+5m, exit passively at T+2h. Leg tickers: KXFEDDECISION-27JAN-H0/-H26, KXFEDDECISION-27MAR-H0/-H26.
- **Test:** 5 scheduled Tier-1 08:30 ET prints (PCE Nov 25, payrolls Dec 4, CPI Dec 10, PPI Dec 11, retail sales ~Dec 16) × Jan & Mar = 10 forward tenor-events. Read protocol (Nov 10 CPI precedent, owner: the hypothesis job): one-time reads at 05:35 PT (T+5m) and 07:30 PT (T+2h) per print, plus pre-print baseline quotes from the morning read. Operational signal: ΔS_tail_obs = ΔP(H26) − ΔP(H0) (the full −2·ΔP(C25) term re-enters wherever C25 quotes; the H26 − H0-only form is the fallback for a stub C25). Trigger: |Δq_ZQ(T+5m)| ≥ 0.06 and |Gap_T+5m| ≥ 0.03. Verdict bar: CONFIRM if across N ≥ 8 forward-only scored tenor-events the H26 − H0 lag closes ≥50% of Gap_T+5m by 07:30 PT with mean net P&L ≥ +1.5c/contract and directional hit rate ≥ 65%. REJECT if Gap_T+5m < 2c on ≥70% of |Δq_ZQ| ≥ 0.06 prints, or mean net P&L ≤ 0c, or the read protocol fails on >2 of the 5 prints. INCONCLUSIVE if convergence ≥50% but net P&L 0c to +1.5c, or <8 forward events meet the surprise threshold. Archived pool: the Nov 10 CPI event only (1 calibration point with partial T+5m/T+2h reads); all other Oct–Nov prints excluded as unscorable (H-070/H-071/H-082 lesson). Free (Kalshi prod reads + the S-047 ZQ strip).
- **Catalyst:** Oct Core PCE Nov 25, 08:30 ET (first scored print); payrolls Dec 4; CPI Dec 10; PPI Dec 11; retail sales ~Dec 16.
- **Source:** Kalshi prod client for the wing legs; S-047 (ZQ strip) for q_ZQ; results/h118_zq_tail_skew.jsonl.
- **Result:** 2026-11-25 (print 1, PROTOCOL FAILED — results/h118_zq_tail_skew.jsonl): Core PCE print; T+2m/T+120m windows missed (print_time_read.py never run). Jan S_tail now −47.5c vs baseline −43.0c (ΔS −4.5c, dovish); Mar H26 still a stub, unscorable. Protocol failure 1 of 5 (bar allows ≤2). Verdict Dec 24.
  2026-11-24 (day-0 baseline setup — results/h118_zq_tail_skew.jsonl): all 6 legs read. Jan fully quotable: H0 42.5c (42/43), H26 2.5c (2/3), C25 1.5c (1/2), H25 54.5c. Mar H26 is a STUB (one-sided, unquotable) — Mar unscorable until the H26 leg quotes. Mar C25 QUOTABLE at 4.5c mid (3/6) — the C25 term is not ~0 on Mar, so the full identity applies wherever C25 quotes. Jan Kalshi-implied q = 54.5 + 2×2.5 − 1.5 = 58.0% vs ZQ q 65.6% — a −7.6pp gap: the wings already price a q 7.6pp below ZQ. The Nov 25 morning read supplies the pre-PCE baseline (fresh ZQ strip + leg prices) for the first scored print.
- **Verdict:** —

---

## H-119 — Modal-bracket fade on H-117 cold-trigger days (Flash winner #1, 2026-11-25; trade-track, QUEUED behind 09:00 PT read build)
- **Proposed:** 2026-11-25 (Flash triage winner #1; scores (a)4 (b)4 (c)4 (d)4 (e)3 (f)3 (g)3 — 25/35)
- **Status:** QUEUED (trade-track; build: 09:00 PT T+10m read for the 16:51Z METARs, owner hypothesis job, build by Nov 27, 2026; hard window Nov 25–Dec 16, 2026, verdict Dec 16, 2026)
- **Market(s):** KXHIGHNY / KXHIGHMIA / KXHIGHCHI modal brackets
- **Hypothesis:** On H-117 cold-trigger days (ASOS residual ≤ −2°F vs the NWS hourly grid), the temp ladder does not reprice to the live residual within the hour: the modal bracket stays quoted at its forecast-anchored level while the "below" brackets do not even list. Fading the modal (BUY NO) captures the repricing the ladder has not yet done.
- **Mechanism:** weather family, the modal-bracket spillover of H-117's ASOS-vs-NWS residual lead (adjudicates H-117; distinct from H-113's synoptic 1xxxx boundary and from H-100's overnight revision lag).
- **Counterparty:** temp-ladder makers quoting off the NWS forecast grid, not the live ASOS obs. **Why-it-survives:** the ASOS METAR and the NWS hourly grid are different feeds; the ladder's makers key off the forecast, and the residual is only visible by comparing the two — H-117's own day-1 finding is that the triggered brackets don't quote at all, so the mispricing sits in the modal.
- **Economics:** MIA modal B75.5 mid 48.0 (bid 45/ask 51, 6c spread); the −4.4°F residual implies the modal's true prob is ~30–35%; BUY NO at 55c (NO ask = 100 − YES bid 45c) when the true P(below 75.5°F) is ~65–70% → gross edge ~10–15c, net ~+2–7c after ~2c taker fee + 6c spread; at the probationary cap (~4 contracts, ~$2.20 max loss) ≈ +$0.08–0.28 per trigger day, with ~2 trigger days in the window so far. Honest: modest per-day dollars; the edge is the recurring trigger rate.
- **Trade shape:** BUY NO on the modal bracket (ticker = the day's modal, e.g. KXHIGHMIA-26NOV25-B75.5); side BUY NO; live NO ask 55c; spread 6c; fee ~2c; size ~4 contracts at the probationary cap; net edge ~+2–7c; route marketable via CA egress.
- **Test:** On each H-117 cold-trigger day (residual ≤ −2°F), at T_trigger + 10m (09:00 PT read), record the modal bracket's NO ask and hold to T+3h markout + CLI settlement. Verdict bar: CONFIRM if the modal NO leg's markout at T+3h is ≥+5c on ≥2 of 3 trigger days; REJECT if ≤0c mean. Sample: ≥3 trigger days. Free (IEM ASOS + NWS hourly grid + Kalshi prod reads). Infrastructure: QUEUED behind the 09:00 PT read build — the 16:51Z METARs exist only after 08:51 PT and the morning job lands before them; the trade needs a T+10m capture (owner hypothesis job, build by Nov 27).
- **Catalyst:** recurring H-117 cold-trigger days (2 on day-1, Nov 25).
- **Source:** IEM ASOS METARs + NWS hourly grid (api.weather.gov, keyless) + Kalshi prod client; results/h119_modal_fade.jsonl.
- **Result:** 2026-11-25 (day-0, QUEUED): entered today (Flash winner #1). Baseline from H-117 day-1: 2 cold triggers (NYC R −3.2°F, MIA R −4.4°F); triggered below-brackets unquotable; MIA modal B75.5 mid 48.0 (45/51). First scored trigger day awaits the 09:00 PT read build (due Nov 27).
- **Verdict:** —
- **Note:** Flash red-team flags carried as falsification pressure: the METAR residual may revert as daytime solar heating hits the tarmac (NWS models anticipate the diurnal profile) — the T+3h markout scores that reversion, it does not assume it away; and the 6c modal spread makes marketable entry punishing, so the net edge depends on the NO ask, not the mid.

---

## H-120 — Clean-weekend daily BTC compression successor (Flash winner #2, 2026-11-25; trade-track, QUEUED to Nov 28)
- **Proposed:** 2026-11-25 (Flash triage winner #2; scores (a)3 (b)4 (c)2 (d)3 (e)3 (f)2 (g)4 — 21/35)
- **Status:** QUEUED (trade-track; confirmation deadline Nov 28, 2026 — confirm the Nov 28–29 weekend closes list (expected KXBTCD-26NOV2817 / KXBTCD-26NOV2917); owner hypothesis job; hard window Nov 28–29, 2026, verdict Nov 30, 2026)
- **Market(s):** KXBTCD daily-close ladder; Deribit BTC options (S-041 chain)
- **Hypothesis:** The daily BTC ladder's sigma compresses on weekend closes (H-072: −35.6%/−39.5%; H-078: weekend 37.6% vs weekday 10.42%) but H-078 closed INCONCLUSIVE because a Friday crash-day expansion broke the weekday band. Scoring ONLY clean weekends (exclude crash days — index move <2.5% gate, the H-089 construction) isolates the calendar compression from the crash-day expansion regime.
- **Mechanism:** M-03 (BTC weekend compression) — the clean-weekend refinement; the trade-shaped successor to H-072/H-078 with the T-017 construction.
- **Counterparty:** weekend makers quoting a thin weekend book off stale Friday IV. **Why-it-survives:** the weekend book is set before the weekend and makers don't reprice intraday on Sat/Sun; Deribit reprices continuously, so the gap is a calendar microstructure, not a view.
- **Economics:** if the Sat/Sun close compresses ≥20%, the T-017 construction (BUY NO on the upper near-strike leg, ~13c per the Nov 8 trade; leg fair ~20c+ on the Deribit-implied distribution) nets ~+5c after ~1c taker fee + 1c spread; at the probationary cap (~19 contracts, ~$2.47 max loss) ≈ +$0.95 expected per weekend. Honest: <$1.00 per weekend — the capacity is the probationary cap, not the edge.
- **Trade shape:** leg KXBTCD-26NOV2817/26NOV2917 upper near-strike NO leg (ticker at the Sat read; Nov 8 precedent T75249.99 NO @ 13c, 1c spread); side BUY NO; spread ~1c; fee ~1c at 13c; size ~19 contracts at the probationary cap; net edge ~+5c; route marketable via CA egress.
- **Test:** Sat Nov 28 + Sun Nov 29 closes, btc_daily_read.py panel + Deribit IV (same-expiry, horizon-scaled per H-087). Verdict bar: CONFIRM if both closes compress ≥20% with a tail leg ≥5c rich (the H-072 bar); REJECT if both track within ±10%. Sample: 2 closes. Free (Kalshi + S-041 Deribit).
- **Catalyst:** Nov 28–29 weekend closes.
- **Source:** S-041 (Deribit BTC chain) for the IV; btc_daily_read.py for the ladder fit; results/h120_clean_weekend.jsonl.
- **Result:** 2026-11-25 (day-0, QUEUED): entered today (Flash winner #2). Window opens Nov 28 (Sat close). Baseline: H-072 weekend devs −35.6%/−39.5%; H-078 weekend 37.6% vs weekday 10.42% (INCONCLUSIVE Nov 14 — Friday crash-day expansion broke the band). First read Nov 28.
- **Verdict:** —
- **Note:** Flash red-team flags carried as falsification pressure: the "clean days" gate is post-hoc regime selection — it selects the regime where shorting premium wins, so the confirm must be read as conditional on clean weekends, not as a general weekend edge; and weekend IV drops are partly a real realized-vol effect (variance-risk premium), so the compression may be fair compensation, not a mispricing — the tail-leg ≥5c condition is the guard against that reading. H-106 CONFIRMED Nov 25 that the benchmark choice dominates the measurement, so the thesis draft (on a Sat confirm) must carry the dual-horizon read in writing.

---

## H-121 — Nocturnal-high cold-front framing mismatch on T+0 weather ladders (Neon proposal 1, 2026-11-25; research-track)
- **Proposed:** 2026-11-25 (gemini-4-neon, role-swap experiment; red-team PASS (a)4 (b)5 (c)4 (d)4 (e)4 (f)4 (g)3)
- **Status:** TESTING (research-track, hard window: Nov 26–Dec 23, 2026, verdict Dec 23, 2026; owner hypothesis job; does not count toward trade-track WIP cap)
- **Market(s):** KXHIGHNY / KXHIGHCHI / KXHIGHDEN / KXHIGHAUS / KXHIGHPHI / KXHIGHMIA (T+0 daily high ladders)
- **Hypothesis:** On late-autumn/winter nocturnal-high cold-front passages, the official 00:00–23:59 LST NWS CLI maximum is already realized between 00:00 and 06:59 LST, after which cold-air advection drives temperatures steadily lower. Consumer weather apps and NWS daytime text headlines anchor retail traders on the lower daytime temperature rather than the full CLI window, so Kalshi underprices YES on the bracket containing the overnight peak at the 08:30–09:30 ET morning window.
- **Mechanism:** weather family — the CLI clock-window framing mismatch (distinct from H-100/H-105/H-111 intraday NWS forecast revisions, H-117/H-119 daytime ASOS-vs-NWS residual, and H-113 synoptic 1xxxx boundary). Not a warmth-bias trade (dead) and not M-07 width-vs-model-average (closed): the dislocation is the settlement window's clock, not a forecast bias or a width.
- **Counterparty:** retail weather traders and simplified NWS-forecast-scraping bots pricing the T+0 morning ladder off the displayed NWS daytime high rather than integrating realized 00:00–06:59 LST 5-minute ASOS peaks. **Why-it-survives:** nocturnal-high cold fronts are episodic (~8–12% of days per city, Nov–Mar), so generic forecast-centric bots do not maintain separate calendar-day midnight-floor logic or 5-minute ASOS ingestion; small per-bracket retail capacity ($100–$500 top-of-book) limits institutional engineering spend on niche CLI clock-window edge cases.
- **Economics:** at an illustrative mid P = 0.50, 2.0c half-spread → taker ask 52c; taker fee ~1.75c → all-in 54c. If qualifying brackets settle YES at 62% vs 50c mid (+12c gross), net edge +8.0c/contract; at the probationary cap (4 contracts, $2.16 max loss) +$0.32/trade; at $50 max loss (92 contracts) +$7.36/trade, ~+$110/month across ~15 winter frontal city-days. The 62% settlement rate is an assumption the test measures, not a datum.
- **Trade shape:** research-track; the follow-up trade-track entry buys YES on the single 2°F T+0 bracket containing round(T_00_07_5min_max) at 08:30 ET, gated on ask/mid ∈ [20c, 75c]. Leg tickers: KXHIGH{CITY}-{YYMMMDD}-B{mid}.
- **Test:** Daily Nov 26–Dec 23, 6 cities (NYC/CHI/DEN/AUS/PHI/MIA). Trigger: free 5-minute ASOS obs inside [00:00, 06:59] LST with T_00_07_5min_max ≥ T_NWS_daytime_fcst + 3°F AND T_0700_LST ≤ T_00_07_5min_max − 3°F (confirmed falling-temp advection), excluding boundary readings (T_00_07_5min_max ≥ 0.4°F from the .5°F cutoffs). Score the 08:30 ET ask on the bracket containing round(T_00_07_max) vs CLI settlement. Read owner: the H-105 morning cron (05:44 PT = 08:44 ET, inside the 08:30–09:30 ET window). Verdict bar: CONFIRM if realized CLI settlement rate minus 08:30 ET ask minus exact taker fee > +4.0c/contract, with gross mid-to-settlement edge ≥ +8.0c and positive net edge on ≥60% of qualifying city-days (or one-sided bootstrap p < 0.05); REJECT if ask+fee-adjusted net edge ≤ 0.0c, or fewer than 5 qualifying frontal city-days price inside [20c, 75c] at 08:30 ET; INCONCLUSIVE if fewer than 10 total qualifying frontal city-days occur by Dec 23. Sample: target N ≥ 15 qualifying city-days (pooling Nov 2026 history + prospective passages). Free (IEM ASOS + NWS CLI + Kalshi prod reads).
- **Catalyst:** peak late-November through December mid-latitude frontal season (3–5 major synoptic cold-front passages Nov 26–Dec 23, beginning with the late-Nov Thanksgiving trough).
- **Source:** IEM ASOS 5-min obs + NWS CLI (api.weather.gov, keyless) + Kalshi prod client; results/h121_nocturnal_high.jsonl.
- **Result:** 2026-11-25 (day-0, NULL — results/h121_nocturnal_high.jsonl): 0 qualifying city-days. Overnight 00:00–06:59 LST maxes (hourly :51 METAR proxy — DEGRADED vs the design 5-min obs; 5-min ingestion is the day-1 build note): NYC 38.0°F (KLGA) vs NWS daytime high 47, MIA 73.0°F vs 76, CHI 36.0°F vs 41, LAX 61.0°F vs 74 — all 3–13°F BELOW the daytime highs (normal diurnal pattern, not a frontal nocturnal-high day). The trigger is correctly selective. First scored day awaits a frontal passage; Nov 2026 history backfill is the day-1 task.
- **Verdict:** —
- **Note:** Red-team carried as falsification pressure: the 5-minute ASOS ingestion the design requires does not exist yet (day-0 used hourly :51 METARs) — the backfill + 5-min route is the day-1 deliverable, and a day scored on hourly METARs alone is a degraded read, not a scored observation. The 06Z 1sTTT prior-day bleed (19:00–23:59 LST of the prior CLI day) is excluded by construction (the window starts at 00:00 LST on 5-min obs, not the 06Z group).
