# Walk-forward notes (8 Dec, written after the run)

Four observations Kiran asked to keep. They came after the run: none of them changes a rule or the pick (V1). Made by `python walkforward_notes.py` from dev rows and the committed `results/walkforward_*.csv`.

## 1. Follow-through (22) looked strong inside the windows, mostly in sample

- Inside a window, 22 is measured on the same targets it is then judged on. So in-window numbers flatter it.
- The check: sign(RET_1)'s accuracy on trend-like rows (22 in its top half) minus reverting rows (bottom half).

| fold | window | inside the window: gap, points (t) | on the fold: gap, points (t) |
| --- | --- | --- | --- |
| 0 | 596-1195 | 2.48 (6.6) | 0.25 (0.5) |
| 1 | 796-1395 | 2.24 (6.4) | 1.33 (2.7) |
| 2 | 996-1595 | 2.21 (6.5) | 0.32 (0.7) |
| 3 | 1196-1795 | 2.24 (6.5) | 0.63 (1.5) |

- Inside the windows the gap is 2.2 to 2.5 points. On the folds it is 0.25 to 1.33: 0.70 points pooled over the 813 fold days (t 2.6).
- So about 31% of the in-window gap was left on the folds. The rest came from measuring 22 on the same targets. What is left is small, but it is on the same side in all four folds.
- The big in-window gap is why the follow-through pairs came first in V2 and V3 in every window.

## 2. Why V2's Sharpe is above V1's while it earns less

- Per day, V2 earns less: mean daily P&L 0.0231 against V1's 0.0247.
- But its daily P&L swings less (sd 0.129 against 0.152), so its Sharpe is higher: 2.84 against 2.58.
- Its members vote only on part of the rows; where all of them are silent the call is 1. Silent: 50% of fold 0's rows, 50% of fold 1's rows, 31% of fold 2's rows, 50% of fold 3's rows.
- So each day V2 mixes two different bets: momentum on the voting rows and always 1 on the silent rows. Their daily P&Ls barely move together (correlation -0.01), and averaging two unrelated bets lowers the swings (sd 0.159 and 0.209 apart, 0.129 together).
- The price is market beta: V2's daily P&L correlates 0.64 with always 1 (V1: 0.04), so V2 fails the low-beta gate (under 0.4) on the fold days. It calls 1 on 73% of rows (V1: 51%).

| fold | rows where V2 is silent | voting rows: V2 / V1 right | silent rows: always 1 (V2) / momentum (V1) right |
| --- | --- | --- | --- |
| 0 | 50% | 51.36% / 51.36% | 50.93% / 51.11% |
| 1 | 50% | 50.85% / 51.18% | 52.02% / 49.85% |
| 2 | 31% | 51.73% / 51.95% | 49.93% / 51.42% |
| 3 | 50% | 51.50% / 51.50% | 50.35% / 50.86% |

- V2 was ahead of V1 only in fold 1, and that came from the silent rows: always 1 beat momentum there. On the voting rows V2 was not ahead.

## 3. Why the streak was often not in the book

- The streak (f12) makes the same calls as sign(RET_1). Alone, on all groups, in each window:

| window of fold | Sharpe in the window | what happened |
| --- | --- | --- |
| 0 | 5.32 | failed halves (Sharpe 7.28 in the first 300 days, 3.31 in the last 300) |
| 1 | 3.05 | passed, but did not join V2 or V3: correlation 0.49 with the book's first member, above the 0.4 cap |
| 2 | 2.64 | failed halves (Sharpe 3.79 in the first 300 days, 1.53 in the last 300) |
| 3 | 2.63 | passed, but did not join V2 or V3: correlation 0.59 with the book's first member, above the 0.4 cap |

- Where it failed the halves gate, momentum faded inside the window: the second 300 days were less than half as strong as the first.
- Where it passed, the first member of V2 and V3 was a follow-through pair, and the streak was too close to it.
- It was still in V2 and V3 in the fold 2 and 3 windows as "f12 if f22 in its top half": momentum on the trend-like half of the rows only.
- On its own (not as a pair) it was in a book in: fold 0 (V4, group 2); fold 2 (V4, group 1); fold 3 (V4, all groups).

## 4. Thursday's freeze when the pick is V1

- V1 is sign(RET_1) on every row: 1 when RET_1 is above 0, 0 when below, 1 when it is 0 or missing.
- Nothing is picked, so the frozen book has no members, lookbacks or follow-through values. Running it on `time` 1416-2015 has nothing to choose.
- Saturday's re-pick on `time` 1886-2485 also has nothing to choose for V1.
- The freeze still waits for Kiran (plan step 4).
