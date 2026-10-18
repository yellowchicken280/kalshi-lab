# T-007 Exit Economics: `KXUSCPIYEAR-29FEB01-T1.5` (+5 YES @ 68.6c)

**Date:** 2026-10-18 ~13:16 PT (`2026-10-18T20:16:15Z`)
**Thesis:** `T-007` (CPI cross-year term-structure consistency, `scanner/theses.md`)
**Standing Decision (2026-10-12):** NO NEW ENTRIES; hold +5 YES `KXUSCPIYEAR-29FEB01-T1.5` and exit only per invalidation rules (`mid(28) - mid(29) < 10c` or pair-average fair converges to entry).

---

## 1. Position Verification (`scanner/results/live_trades.jsonl` vs `scanner/theses.md`)

- **Journal file check:** `scanner/results/` is gitignored and resides on the primary runner (`~/workspace/kalshi/scanner/results/live_trades.jsonl`), not in this local checkout.
- **Ledger fill reconstruction (`scanner/theses.md` lines 527-571):**
  1. `2026-10-03 00:18 PT`: Bought 2x YES `KXUSCPIYEAR-29FEB01-T1.5` @ 69c (order `01a1009f-2480-7450-b338-79642211a79d`), cost 138c, taker fee `ceil(0.07 * 2 * 69 * 0.31) = 3c`.
  2. `2026-10-03 02:15 PT`: Bought 1x YES `KXUSCPIYEAR-29FEB01-T1.5` @ 67c (order `01a1010c-51b8`), cost 67c, taker fee `ceil(0.07 * 1 * 67 * 0.33) = 2c`.
  3. `2026-10-03 08:15 PT`: Bought 1x YES `KXUSCPIYEAR-29FEB01-T1.5` @ 69c (order `01a10257-09c8`), cost 69c, taker fee `ceil(0.07 * 1 * 69 * 0.31) = 2c`.
  4. `2026-10-03 10:15 PT`: Bought 1x YES `KXUSCPIYEAR-29FEB01-T1.5` @ 69c (order `01a102c3-44d0-730b-b1aa-fb992167677c`), cost 69c, taker fee `ceil(0.07 * 1 * 69 * 0.31) = 2c`.
- **Total position:** `+5 YES` contracts, gross entry cost `343c` (`$3.43`), average entry price `68.6c/contract`, cumulative entry taker fees `9c` (`$3.52` all-in cost basis, `70.4c/contract`).

---

## 2. Current Live Order Book & Unrealized P&L

Queried directly from `GET /trade-api/v2/markets/{ticker}/orderbook` at `2026-10-18T20:16:15Z` (two polls 6 minutes apart also captured the active quoting behavior on the `29FEB01` leg):

### `KXUSCPIYEAR-29FEB01-T1.5` (Dec 2028 CPI-U YoY > 1.5%, settles Feb 2029)
- **Resting YES bids (`yes_dollars`):**
  - Best YES bid: **52c x 5.00** (note: a 5.00-contract quote steps between 52c, 54c, 58c, and 59c across snapshots)
  - 2nd level: **51c x 99.15** (stepped between 51c, 53c, and 57c across snapshots)
  - Deeper levels: `50c x 14.00`, `45c x 1.00`, `31c x 100.00`
- **Resting NO bids (`no_dollars`) -> Implied YES asks (`100 - NO bid`):**
  - Best NO bid: **30c x 70.96** -> **Implied YES ask: 70c x 70.96**
  - Deeper NO bids: `16c x 86.85` (ask 84c), `15c x 131.00` (ask 85c), `11c x 156.00` (ask 89c), `10c x 673.00` (ask 90c)
- **Current top-of-book summary (`20:16:15Z`):**
  - **Executable YES bid:** `52c x 5.00` (sufficient size to absorb all 5 contracts at the top level; ranged `52c-59c` over a 6-minute window)
  - **Executable YES ask:** `70c x 70.96`
  - **Mid:** `61.0c` (spread `18c`; `64.5c` mid / `11c` spread when the 5-lot bid steps up to `59c`)

### Unrealized P&L on +5 YES (vs 68.6c average entry, 343c gross cost)
| Mark Basis | Price (c) | Gross Value (5x) | Gross Unrealized P&L | Exit Taker Fee (5x) | Net Proceeds | Net P&L (incl. 9c entry fee) |
|---|---:|---:|---:|---:|---:|---:|
| **Mid mark (at 52/70)** | 61.0c | 305.0c | **-38.0c (-$0.38)** | n/a | n/a | -47.0c (-$0.47) |
| **Executable exit (at 52c bid x 5)** | 52.0c | 260.0c | **-83.0c (-$0.83)** | 9c | 251.0c ($2.51) | **-92.0c (-$0.92)** (or -101c incl. 9c entry fee) |
| **Executable exit (when 5-lot bid steps to 59c)** | 59.0c | 295.0c | **-48.0c (-$0.48)** | 9c | 286.0c ($2.86) | **-57.0c (-$0.57)** (or -66c incl. 9c entry fee) |

*(Note: under the lab's `bought NO` convention, exiting +5 YES into the 52c YES bid is equivalent to buying 5 NO at the implied 48c NO ask for 240c + 9c fee, locking in `500c - 343c - 240c = -83c` gross / `-92c` net of exit fee / `-101c` net of both entry and exit fees.)*

---

## 3. Current 28/29 Term-Structure Gap vs Exit Trigger

### `KXUSCPIYEAR-28FEB01-T1.5` (Dec 2027 CPI-U YoY > 1.5%, settles Feb 2028)
- **Executable YES bid:** **81c x 20.00** (next levels: `80c x 20.00`, `79c x 4.00`, `75c x 35.00`)
- **Executable YES ask:** **94c x 5.00** (from NO bid `6c x 5.00`; next levels: `95c x 20.00`, `96c x 85.73`)
- **Mid:** **87.5c** (spread `13c`)

### 28/29 Pair Comparison
- **`28FEB01-T1.5` mid:** `87.5c` (81/94, spread 13c)
- **`29FEB01-T1.5` mid:** `61.0c` at 52/70 (spread 18c) — or `64.5c` when the 5-lot bid steps up to 59/70 (spread 11c)
- **Current 28/29 mid gap:** **`26.5c`** (at 52/70) to **`23.0c`** (at 59/70)
- **Current pair-average fair (`(mid_28 + mid_29) / 2`):** **`74.25c`** (at 52/70) to **`76.0c`** (at 59/70)
- **Is the exit trigger (`gap < 10c` or pair-average convergence) anywhere close?**
  - **No.** At `26.5c` (or `23.0c` at the high end of the stepping bid), the mid gap is still **2.3x to 2.65x above the 10c exit threshold**, and has actually widened slightly from the `18.5c-20.5c` range seen on Oct 15-17 because the `29FEB01` YES ask stepped down from `69-70c` while the YES bid dropped from `67c` into the `52-59c` range.

---

## 4. Hold-to-Settlement EV vs Exiting Now (with Fee Math)

### Fee Math (`ceil(0.07 * C * P * (1 - P))` in cents)
- **Entry fee (already sunk):** Paid `9c` across 4 fills (`3c + 2c + 2c + 2c` on `2 + 1 + 1 + 1` contracts).
- **Settlement fee (if held to Feb 2029 expiration):** **`0c`** (Kalshi charges no settlement fee).
- **Taker exit fee (if exited now on all `C = 5` contracts in one order):**
  - At `P = 0.52` (52c bid): `ceil(0.07 * 5 * 52 * 0.48) = ceil(8.736) = 9c` (`1.8c/contract`).
  - At `P = 0.59` (59c bid): `ceil(0.07 * 5 * 59 * 0.41) = ceil(8.4665) = 9c` (`1.8c/contract`).
  - At `P = 0.686` (breakeven price): `ceil(0.07 * 5 * 68.6 * 0.314) = ceil(7.539) = 8c` (`1.6c/contract`).

### Expected Terminal Value (Hold to Settlement in Feb 2029, ~2.30 years / ~840 days remaining)
Excluding the sunk `343c` entry cost + `9c` entry fee, the question is what the 5 contracts are worth today:
- **Immediate Taker Exit Cash Today:**
  - At 52c bid: `5 * 52c - 9c fee = 251c` (`$2.51` cash freed today; `50.2c/contract` net).
  - At 59c bid: `5 * 59c - 9c fee = 286c` (`$2.86` cash freed today; `57.2c/contract` net).
- **Hold-to-Settlement Expected Terminal Cash (`500c * p_fair`, zero exit fee):**
  1. **Under current pair-average fair (`p = 0.7425`):**
     - `EV_hold = 5 * 74.25c = 371.25c` (`$3.71`), or **`+28.25c` (`+19.25c` net of sunk entry fee)** vs entry.
     - **Gain from holding vs exiting now at 52c (`251c` net):** `+120.25c` (`+$1.20`) over 2.30 years = **+17.9% annualized return** on the `$2.51` exit value (still below the lab's 25% `hurdle.py` bar, which requires `2.51 * 0.25 * 2.30 = +144.3c` -> `p_fair >= 79.1%`).
     - **Gain from holding vs exiting now at 59c (`286c` net):** `+85.25c` (`+$0.85`) over 2.30 years = **+11.9% annualized return** on the `$2.86` exit value.
  2. **Under the standing-decision reference fair (`p = 0.7775`):**
     - `EV_hold = 5 * 77.75c = 388.75c` (`$3.89`), or **`+45.75c` (`+36.75c` net of sunk entry fee)** vs entry.
     - **Gain from holding vs exiting now at 52c (`251c` net):** `+137.75c` (`+$1.38`) over 2.30 years = **+20.9% annualized return**.
     - **Gain from holding vs exiting now at 59c (`286c` net):** `+102.75c` (`+$1.03`) over 2.30 years = **+14.3% annualized return**.
  3. **Under historical/TIPS base-rate fair (`p ~ 0.80-0.85`, given 10Y TIPS breakeven ~2.35% and the 2028 leg trading at 87.5c mid):**
     - At `p = 0.82`: `EV_hold = 410.0c` (`$4.10`), beating the 52c taker exit by `+159.0c` (+23.7% annualized) and the 59c exit by `+124.0c` (+17.0% annualized).

---

## 5. Recommendation

**HOLD — do not cross the 18c spread to dump into a 52c-59c stub bid, but replace the unreachable "hold to 2029" posture with a passive/opportunistic exit trigger at a `>= 67c` executable YES bid (implied NO ask `<= 33c`).** Exiting right now as a taker at 52c locks in a `-92c` loss (`$2.51` net proceeds vs `$3.43` cost) solely to pay a market-maker 9c of half-spread + 9c of taker fees on a contract whose fundamental probability of Dec 2028 CPI exceeding 1.5% is ~75-82%; even though the 2.3-year capital lockup fails the lab's 25% annualized hurdle for *new* trades, paying ~21c/contract of spread+fee slippage vs pair-average fair (`74.25c`) to free `$2.51` of idle cash is negative-EV punting unless the bankroll is actively cash-constrained. **The number that would change my mind is an executable YES bid of `>= 67c` for 5 contracts** (netting `>= 327c` after the 8c taker fee, or `>= 335c` if filled passively as a resting limit offer under a quoting plan), where the remaining ~37-54c of multi-year hold EV drops below ~10% annualized and freeing the `$3.35` of capital before 2029 is strictly worth it.
