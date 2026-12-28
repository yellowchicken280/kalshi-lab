# 2026-12-28 Gemini proposals (Neon role-swap) — BLOCKED

## Prompt
You are the proposer in a prediction-market research lab (Kalshi + Polymarket US "PMUS"). Propose TWO new hypotheses, trade-track, PMUS-routable preferred (70% PMUS API taker rebate through Dec 31, 2026, net fee coefficient 0.02085 vs Kalshi 0.07 — score fees at rebated rate for PMUS legs). Prefer catalysts that trigger/settle before Dec 31, verdict windows in days.

Live context Dec 28, 2026 morning PT:
- PMUS Fed: Jan hike25 88/89 nochng 10/11; Mar 62/63 nochng 34/35; Apr 25/26 nochng 60/62 cut25 8/9; Jun 30/31 nochng 62/63 cut25 5/6 hike50 1/2. Kalshi: Jan 88/89 H0 10/11, Mar 61/62 H0 36/37, Apr 26/28 H0 61/64, Jun H25 31/33 H0 60/64. ZQ strip last close Dec 23 (Jan hike 85.0, Mar direct 73.6, Apr bucket 22.8); Dec 28 close publishes Dec 29.
- Kalshi Dec CPI: headline T-0.1 43/44, T0.0 9/10; core T0.2 20/21, T0.3 2/3. Nowcast headline 0.0216%, core 0.2407% unchanged. Print Jan 13.
- BTC spot ~$48,518. PMUS wk Jan1 digitals 45k 85/86, 48k 56/57, 51k 20/21, 54k 4/5 — all within +0.8c of Deribit 1JAN27 smile fair today (richness collapsed). Kalshi BTC daily ladder sigma dev -8.6% vs Deribit today (Monday).
- Sports: PMUS tracked book consensus within ~1.3c on every Dec 27 NFL/NBA leg and Dec 28 bowl/MNF leg (Duke 22/23 vs 23.7, Army 68/69 vs 67.5, NYG 26/27 vs 26.7). One exception: SMU Dec 31 bowl 26/27 vs consensus 29.1.
- Catalysts: bowls Dec 28-31, FOMC minutes Dec 30 14:00 ET, jobless claims Dec 31, Week 18 Jan 2-3, JOLTS Jan 5, payrolls Jan 8, Dec CPI Jan 13, Jan FOMC Jan 27.
- Top live families by yield: cross-venue, cpi-ladder, btc-vol, fed-term-structure, weather, print-response. Dead, do not generalize: sums/definitional identities, attention, lottery tails/longshot bias, sportsbook-consensus level gaps, flow triggers, quoting/liquidity pools, CPI headline-core wedge, cross-venue drift gaps (venues agree to the cent).
- Already entered today / live, do not duplicate: H-209 Mar basis convergence, H-211 Apr NO fade, H-212 Jan nochng re-strike, H-213 Jun reopen lag, H-190 minutes->Mar, H-180 claims->Apr hike25, H-203 Dec28-29 bowls, H-204 Week18 rest panel, H-201 payrolls->Jan nochng, H-206 outer-tenor print pass-through, plus today's triage winners BTC weekend compression retest and NHL Dec29-31 panel. Triage losers today (do not recycle): Dec30-31 bowl SMU panel, claims->Apr nochng mirror, minutes->Jun nochng. Last 3 days' losers included: Jan nochng 10c dupe, CPI cross-venue basis, MNF NYG stale consensus, claims->Jun, minutes->Mar first-difference, BTC daily impulse lag, Apr hike25 NO fade (entered next day), minutes->Apr nochng, BTC $50.5k kink.
- Untested generalization slots: CPI component -> headline ladder (needs component market), Jan/Mar tail legs vs ZQ buckets, IV-rise days without index move (clean test), FOMC minutes -> Jan/Mar legs.

Each pitch must include: mechanism (who misprices and why), Counterparty, Why-it-survives, Economics (expected edge vs fees+spread in cents, dollars at probationary size ~$2.50 max loss), catalyst within 1-4 weeks (prefer before Dec 31), exact leg ticker/slug and side with current bid/ask from context above (do not invent prices — if you need a leg not quoted above, say the read is owed and give the slug pattern), hard window end date, verdict bar (CONFIRM/REJECT/INCONCLUSIVE), sample size, pre-arm bar. Presume the market is efficient; a candidate whose edge is inside the fee floor dies. Be concise: one paragraph per pitch plus the required lines.

## Result
gemini_ask.py --model gemini-4-neon exited 1: Gemini estimated spend $9.01 hit the ~$9 budget gate, Meta Model API fallback failed egress 403 (known unverified, AGENTS.md Nov 21). No proposals generated; no retry (budget rule). Fix-or-kill: budget resets Jan 1, 2027; fallback egress is a platform allowlist issue, owner Vinny/platform.
FALLBACK FAILED: meta-model-api: <urlopen error Tunnel connection failed: 403 Forbidden>
